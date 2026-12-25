\echo QUERY latest
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF) SELECT * FROM occ WHERE sid=:'s' ORDER BY due DESC LIMIT 1;
\echo QUERY open
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF) SELECT * FROM occ WHERE sid=:'s' AND outcome IS NULL;
\echo QUERY lastAttempt
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF) SELECT * FROM attempt WHERE sid=:'s' AND due=:'t'::timestamptz+(:n-1)*interval '3 s' ORDER BY n DESC LIMIT 1;
\echo QUERY newest
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF) SELECT due,n,launched,ended,state FROM attempt WHERE sid=:'s' ORDER BY due DESC,n DESC LIMIT 25;
\echo QUERY deepCursor
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF) SELECT due,n,launched,ended,state FROM attempt WHERE sid=:'s' AND (due,n)<(:'t'::timestamptz+(:n/10)*interval '3 s',1) ORDER BY due DESC,n DESC LIMIT 25;
\echo QUERY deepOffset
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF) SELECT due,n,launched,ended,state FROM attempt WHERE sid=:'s' ORDER BY due DESC,n DESC LIMIT 25 OFFSET (:n*9/10);
\echo QUERY deepGap
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF) SELECT * FROM gap WHERE sid=:'s' AND last_due<:'t'::timestamptz+(:n/10)*interval '3 s'-interval '1 s' ORDER BY last_due DESC LIMIT 25;
