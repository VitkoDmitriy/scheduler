WITH v(rel,n,width) AS (
  SELECT 'occ'::regclass,count(*),round(avg(pg_column_size(o)),1) FROM occ o UNION ALL
  SELECT 'attempt'::regclass,count(*),round(avg(pg_column_size(a)),1) FROM attempt a UNION ALL
  SELECT 'gap'::regclass,count(*),round(avg(pg_column_size(g)),1) FROM gap g
)
SELECT 'SIZE',:'phase',rel,n,width,pg_table_size(rel),pg_indexes_size(rel),pg_total_relation_size(rel),round(pg_total_relation_size(rel)::numeric/n,2)
FROM v;
SELECT 'INDEX',:'phase',indexrelid::regclass, pg_relation_size(indexrelid)
FROM pg_index WHERE indrelid IN ('occ'::regclass,'attempt'::regclass,'gap'::regclass) ORDER BY 3;
