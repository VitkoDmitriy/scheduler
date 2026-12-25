BEGIN;
UPDATE attempt SET launched=decided+interval '8 ms',state='running';
UPDATE attempt SET ended=launched+interval '2.97 seconds',elapsed_ms=2970,exit_code=0,
 state='completed',reached=false,killed=false,out_flag='complete',err_flag='complete',out_bytes=''::bytea,err_bytes=''::bytea;
UPDATE occ SET ended=due+interval '3.03 s',outcome='success';
UPDATE gap SET skipped=2;
COMMIT;
