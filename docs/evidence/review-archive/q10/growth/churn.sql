-- Many different schedules keep the one-open invariant true. One batch retains versions until commit.
BEGIN;
INSERT INTO occ(sid,due,accepted)
 SELECT md5(i::text)::uuid,:'t',:'t'::timestamptz+interval '50 ms' FROM generate_series(1,10000) i;
INSERT INTO attempt(sid,due,n,decided,limit_ms,cause,state)
 SELECT sid,due,1,accepted+interval '2 ms',3600000,'first','decided' FROM occ;
INSERT INTO gap
 SELECT sid,due-interval '1 min',due-interval '2 min',due,due-interval '3 min',NULL,'latest','unfinished occurrence' FROM occ;
COMMIT;
