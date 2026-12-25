-- "lo" and "n" are zero-based, upper exclusive. Only the last occurrence of each load stays open.
UPDATE occ SET ended=due+interval '3.03 s', outcome='success' WHERE outcome IS NULL;
UPDATE attempt SET ended=due+interval '3.03 s',elapsed_ms=2970,exit_code=0,state='completed',reached=false,killed=false,out_flag='expired',err_flag='expired'
 WHERE sid=:'s' AND due=:'t'::timestamptz+(:lo-1)*interval '3 s' AND state='running';
INSERT INTO occ
 SELECT :'s',d,d+interval '50 ms',CASE WHEN i<:n-1 THEN d+interval '3.03 s' END,
 CASE WHEN i<:n-1 THEN 'success' END,NULL
 FROM (SELECT i,:'t'::timestamptz+i*interval '3 s' d FROM generate_series(:lo,:n-1) i) a;
INSERT INTO attempt
 SELECT sid,due,1,accepted+interval '2 ms',accepted+interval '10 ms',ended,
 CASE WHEN ended IS NOT NULL THEN 2970 END,NULL,3600000,CASE WHEN ended IS NOT NULL THEN 0 END,'first',
 CASE WHEN ended IS NOT NULL THEN 'completed' ELSE 'running' END,NULL,NULL,
 CASE WHEN ended IS NOT NULL THEN false END,CASE WHEN ended IS NOT NULL THEN false END,
 CASE WHEN ended IS NOT NULL THEN 'expired' END, CASE WHEN ended IS NOT NULL THEN 'expired' END,NULL,NULL
 FROM occ WHERE due>=:'t'::timestamptz+:lo*interval '3 s' ORDER BY due;
INSERT INTO gap
 SELECT sid,due-interval '1 s',due-interval '2 s',due,due-interval '3 s',2,'latest','unfinished occurrence'
 FROM occ WHERE due>=:'t'::timestamptz+greatest(1,:lo)*interval '3 s' ORDER BY due;
ANALYZE occ;
ANALYZE attempt;
ANALYZE gap;
