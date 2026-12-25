import csv,json,collections,sys
records=rows=schedules=starts=extras=uncertainties=0
for root in sys.argv[1:]:
 lines=list(csv.DictReader(open(root+'-figures.tsv'),delimiter='\t'))
 records+=len(open(root+'.jsonl').readlines())
 schedules+=sum(row['interval']=='common' for row in lines)
 rows+=len(lines)
 starts+=sum(int(row['physical_starts']) for row in lines)
 extras+=sum(int(row['additional_attempts']) for row in lines)
 uncertainties+=sum(row['min_saves']!=row['max_saves'] for row in lines)
 print(root,len(lines),len(open(root+'-differences.txt').readlines()))
print('RECORDS',records,'schedules',schedules,'rows',rows,'starts',starts,'extras',extras,'uncertain endpoints',uncertainties)
