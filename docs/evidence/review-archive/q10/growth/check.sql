SELECT 'CHECK',(SELECT count(*) FROM occ), (SELECT count(*) FROM occ WHERE outcome IS NULL),
 (SELECT count(*) FROM gap),(SELECT sum(skipped) FROM gap),count(*),
 count(out_bytes),sum(octet_length(out_bytes)+octet_length(err_bytes)),
 md5(string_agg(md5(out_bytes)||md5(err_bytes),'' ORDER BY due,n) FILTER (WHERE out_bytes IS NOT NULL))
 FROM attempt;
