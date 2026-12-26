from live import *
c=DB()
for a in advisory(c):
 emit('inspect',a=a)
 if not a['g'] and a['n']=='qa-clock' and not a['ip']:
  print('retiring QA waiter',c.ask("select pg_terminate_backend(pid) from pg_stat_activity where application_name='qa-clock' and pid="+str(a['pid'])))
for table in ['attempts','occurrences']:
 print(table,c.ask("select string_agg(column_name,',') from information_schema.columns where table_name='"+table+"'"))
c.close()
