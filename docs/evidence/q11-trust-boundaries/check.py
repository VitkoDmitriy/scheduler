"""Local, disposable acceptance check for the published Compose defaults of 778e001.
Requires tree/ (git archive export), locally installed Node, cached dependencies
and images. All HTTP connections target the project-owned loopback port.
No raw command output containing credentials is logged. No SQL writes.
"""
import json,os,http.client,shlex,socket,subprocess as sp,sys,time,uuid,shutil
from pathlib import Path
root=Path(__file__).resolve().parent
tree=root/'tree'
tag='review-q14-'+uuid.uuid4().hex[:12]
print('778e001853f17e812815748a5fd660fe05859361',tag,flush=True)
env={k:v for k,v in os.environ.items() if not k.startswith(('COMPOSE_', 'SCHEDULER_', 'POSTGRES_'))}
env.update(npm_config_offline='true',npm_config_audit='false',npm_config_update_notifier='false',npm_config_fund='false',COMPOSE_DISABLE_ENV_FILE='true')
def run(*args,cwd=tree):
    return sp.check_output(list(args),cwd=cwd,env=env,text=True,timeout=90).strip()
for i in ['node:24-bookworm-slim','postgres:17-alpine']:
    print(i,run('docker','image','inspect','--format','{{.Id}}',i))
with socket.socket() as sock:
    sock.bind(('127.0.0.1',0))
    port=sock.getsockname()[1]
env['SCHEDULER_PORT']=str(port)
print('Loopback HTTP port',port,flush=True)
# Offline build from tracked sources. Stage the same runtime files as the Dockerfile.
app=root/'offline'
if not app.is_dir():
    app.mkdir()
    for filename in ['tsconfig.json','tsconfig.build.json','package.json','package-lock.json']:
        shutil.copyfile(tree/filename,app/filename)
    for directory in ['migrations','src']:
        shutil.copytree(tree/directory,app/directory)
    for action in [['ci','--ignore-scripts'],['run','build'],['prune','--omit=dev','--ignore-scripts']]:
        print(run('npm',*action,cwd=app))
for name in ['package.json','package-lock.json','tsconfig.json','tsconfig.build.json']:
    assert (app/name).read_bytes()==(tree/name).read_bytes()
for name in ['src','migrations']:
    for path in (tree/name).rglob('*'):
        if path.is_file():assert path.read_bytes()==(app/path.relative_to(tree)).read_bytes()
print('Offline build',run('node','-v'),run('npm','-v'))
override=root/'offline.yaml'
override.write_text("""services:
  scheduler:
    build: !reset null
    image: node:24-bookworm-slim
    environment:
      NODE_ENV: production
    working_dir: /app
    command: ["node","--enable-source-maps","dist/main.js"]
""")
def dc(*args):
    return run('docker','compose','-p',tag,'-f','compose.yaml','-f',str(override),*args)
assert all(not run('docker',*args,'--filter','label=com.docker.compose.project='+tag) for args in [('volume','ls','-q'),('network','ls','-q'),('ps','-aq')])
cfg=json.loads(dc('config','--format','json'))
assert set(cfg['services'])=={'scheduler','db'}
assert all(cfg['volumes'][n]['name']==tag+'_'+n for n in ['data','database'])
def owner(kind,obj):
    return run('docker',kind,'inspect','-f','{{index .'+('Config.' if kind=='container' else '')+'Labels "com.docker.compose.project"}}',obj)==tag
def request(method,path,body=None,headers=None):
    c=http.client.HTTPConnection('127.0.0.1',port,timeout=4)
    try:
        c.request(method,path,body=body,headers=headers or {})
        r=c.getresponse();data=r.read()
        return r.status,dict((k.lower(),v) for k,v in r.getheaders()),json.loads(data) if data else {}
    finally:c.close()
def get(path):
    code,_,answer=request('GET',path)
    assert code==200,(code,path)
    return answer
def trusted_post(path,body):
    code,_,answer=request('POST',path,json.dumps(body),{'Content-Type':'application/json'})
    assert code==201,code
    return answer
def scheduled_check():
    # Only the published, synthetic Compose test account is supplied to this command.
    # Do not inspect a running container's environment or accept an arbitrary URL.
    literal=next(l.split('DATABASE_URL:',1)[1].strip() for l in (tree/'compose.yaml').read_text().splitlines() if 'DATABASE_URL:' in l)
    assert literal==cfg['services']['scheduler']['environment']['DATABASE_URL']
    from urllib.parse import urlsplit
    u=urlsplit(literal)
    assert (u.hostname,u.port,u.path,u.username==u.password)==('db',5432,'/scheduler',True)
    code=(root/'audit-role.cjs').read_text().replace('TEST_CONFIGURATION',json.dumps(literal))
    s=trusted_post('/schedules',dict(name='local permissions test',command='node -e '+shlex.quote(code),intervalSeconds=2,timeLimitSeconds=10))
    path='/schedules/'+s['id']
    until=time.monotonic()+16
    while time.monotonic()<until:
        entries=get(path+'/history')['entries']
        if entries and entries[0]['state'] in ('succeeded','failed','not_started'):
            item=entries[0];break
        time.sleep(.15)
    else:raise RuntimeError('scheduled check did not finish')
    assert request('POST',path+'/pause')[0]==200
    print('Scheduled check',item['state'])
    if item['state']!='succeeded':raise RuntimeError('permission check failed')
    output=get(path+'/history/'+item['dueAt']+'/attempts/1/output')
    data=json.loads(output['stdout']['text'])
    print('Scheduled command, test login from exported compose.yaml:',json.dumps(data,sort_keys=True),flush=True)
def tests():
    # Only inert definitions. The two foreign header values are never DNS targets.
    inert={'command':':','intervalSeconds':86400,'name':'synthetic'}
    own='/schedules/'+trusted_post('/schedules',inert)['id']
    payloads={'/schedules':inert,'/import':{'version':1,'schedules':[inert]}}
    cors={'Origin':'http://fixture.invalid','Sec-Fetch-Site':'cross-site','Sec-Fetch-Mode':'cors','Sec-Fetch-Dest':'empty'}
    alias='fixture.invalid:'+str(port)
    same={'Host':alias,'Origin':'http://'+alias,'Sec-Fetch-Site':'same-origin','Sec-Fetch-Mode':'cors','Sec-Fetch-Dest':'empty'}
    def observe(label,method,path,headers,body=None):
        status,h,j=request(method,path,body,headers)
        print(label,method,path.replace(own,'/schedules/{fixture}'),status,'allow-origin',h.get('access-control-allow-origin','absent'),'state',j.get('state','-'))
        return status
    observe('alias','GET','/healthz',{'Host':alias})
    observe('alias','GET','/schedules',{'Host':alias})
    observe('alias JSON inert','POST','/schedules',{**same,'Content-Type':'application/json'},json.dumps(inert))
    observe('cross origin','GET','/schedules',cors)
    for path,doc in payloads.items():
        body=json.dumps(doc)
        observe('preflight','OPTIONS',path,{**cors,'Access-Control-Request-Method':'POST','Access-Control-Request-Headers':'content-type'})
        for typ,value in [('empty',None),('text/plain',body),('application/x-www-form-urlencoded','name=fixture'),('multipart/form-data; boundary=example','--example--\r\n')]:
            headers={**cors,**({'Content-Type':typ} if value is not None else {})}
            observe(typ,'POST',path,headers,value)
    for kind in ['empty','text/plain']:
        for action in ['pause','resume']:
            headers={**cors,**({'Content-Type':kind} if kind!='empty' else {})}
            observe(kind,'POST',own+'/'+action,headers,None if kind=='empty' else 'fixture')
            print('confirmed by local GET:',get(own)['state'])
    observe('preflight','OPTIONS',own,{**cors,'Access-Control-Request-Method':'DELETE'})
    print('Schedules at end:',len(get('/schedules')['schedules']))
try:
    dc('create','--pull','never','--no-build','db','scheduler')
    sid=dc('ps','-aq','scheduler')
    assert sid and owner('container',sid) and owner('container',dc('ps','-aq','db'))
    assert all(owner('volume',tag+'_'+v) for v in ['data','database'])
    # Reproduce the final image layout without a build that could fetch dependencies.
    run('docker','run','--rm','--pull','never','--network','none','--label','audit='+tag,'--name',tag+'-setup','--mount','type=volume,source='+tag+'_data,target=/data','node:24-bookworm-slim','install','--directory','--group=20000','--mode=2775','/data')
    run('docker','cp',str(app/'dist'),sid+':/app/dist')
    for component in ['node_modules','migrations','package.json','package-lock.json']:
        run('docker','cp',str(app/component),sid+':/app/'+component)
    dc('start','db','scheduler')
    assert dc('port','scheduler','3000')=='127.0.0.1:'+str(port)
    for _ in range(125):
        try:
            if request('GET','/healthz')[0]==200:break
        except (OSError,http.client.HTTPException):pass
        time.sleep(.2)
    else:raise RuntimeError('not ready')
    print('Healthy. Fresh installation, no schedules:',not get('/schedules')['schedules'])
    assert not get('/schedules')['schedules']
    scheduled_check()
    tests()
finally:
    dc('down','--volumes')
    for args in [('volume','ls','-q'),('network','ls','-q'),('ps','-aq')]:
        assert not run('docker',*args,'--filter','label=com.docker.compose.project='+tag)
    print('Project, containers, network and volumes removed')
