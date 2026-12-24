# Q07: what a user of its own means for ordinary commands. Runs inside a container with Docker's default rights. setpriv stands in for the uid option of Node.js.
as(){ u=$1; shift; setpriv --reuid $u --regid ${G:-$u} --clear-groups --no-new-privs env -i PATH=$PATH HOME=${H:-/} sh -c "$*" 2>&1 | tail -1; }
echo "rights of the container: $(grep CapEff /proc/self/status)"
echo "rights of a command: $(as 20001 grep CapEff /proc/self/status), $(as 20001 grep NoNewPrivs /proc/self/status)"
mkdir -m 1777 /data
as 20001 'echo monday > /data/report'; echo "same user the next day: $(as 20001 'echo tuesday >> /data/report && echo ok')"; echo "another user (another slot) the next day: $(as 20002 'echo tuesday >> /data/report && echo ok')"
echo "two schedules, one common group, new files open to the group: $(G=20000 as 20001 "umask 002; echo a > /data/shared"; G=20000 as 20002 "echo b >> /data/shared && echo ok")"
echo "database password of the service: $(DB=secret node -e "const {spawnSync:s}=require('child_process');console.log(s('setpriv',['--reuid','20001','--regid','20001','--clear-groups','sh','-c','tr \"\\\\0\" \"\\\\n\" < /proc/'+process.pid+'/environ | grep ^DB='],{encoding:'utf8',env:{PATH:process.env.PATH}}).stdout||'not readable')")"
echo "as the service's user:            $(DB=secret node -e "const {spawnSync:s}=require('child_process');console.log(s('sh',['-c','tr \"\\\\0\" \"\\\\n\" < /proc/'+process.pid+'/environ | grep ^DB='],{encoding:'utf8',env:{PATH:process.env.PATH}}).stdout||'not readable')")"
echo "whoami: $(as 20001 whoami)"; echo "node: $(as 20001 node -p 1+1)"; echo "npm without a home: $(as 20001 'npm config get cache >/dev/null && npm cache verify >/dev/null 2>&1 && echo ok || echo fails')"
mkdir -m 700 /home/j1 && chown 20001:20001 /home/j1; echo "npm with a home: $(H=/home/j1 as 20001 'npm cache verify >/dev/null 2>&1 && echo ok || echo fails')"
cp /usr/bin/setpriv /data/up; chmod 4755 /data/up
echo "program with the setuid flag, new rights forbidden: $(as 20001 '/data/up --reuid 0 id -u')"
echo "the same, new rights allowed: $(setpriv --reuid 20001 --regid 20001 --clear-groups /data/up --reuid 0 id -u 2>&1 | tail -1)"
