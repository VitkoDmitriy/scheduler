-- 100 completed attempts. Give each two 8192-byte, low-compressibility strings.
WITH marks AS MATERIALIZED (
 SELECT i,decode(string_agg(md5((i*2000+j)::text),'' ORDER BY j),'hex') AS bytes
 FROM generate_series(1,100) i CROSS JOIN generate_series(1,1024) j GROUP BY i
)
UPDATE attempt a SET out_bytes=substr(bytes,1,8192),err_bytes=substr(bytes,8193,8192),
 out_flag='truncated',err_flag='truncated'
FROM marks WHERE a.sid=:'s' AND a.due=:'t'::timestamptz+(:n-1-i)*interval '3 s' AND a.n=1;
