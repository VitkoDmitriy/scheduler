"""Prepare a compact reading table without inferring commit instants from command ends."""
from pathlib import Path
import csv,json,math,collections,statistics
def read(name):
    with open('final/'+name+'.tsv') as f:return list(csv.DictReader(f,delimiter='\t'))
data=read('counts')
assert len(data)==12
rows=read('priority')
ends=read('sevenths')
assert len(rows)==504 and len(ends)==72
assert all(row['definite']==row['possible'] for row in ends)
assert all(row['outcome']=='match' for row in rows)
print('## Measurements by run\n')
print('First positive HTTP replies for result seven, rounded to the nearest millisecond. Six digits give the count for each short schedule at 40 s. All columns are in order from short1 to short6. See final/sevenths.tsv for both bounds. Each additional run started from fresh storage.\n')
print('| Run | Counts | S1 | S2 | S3 | S4 | S5 | S6 | Result |')
print('|---|---|---:|---:|---:|---:|---:|---:|---|')
for d in data:
    tr=d['run']
    if tr.isdigit():
        meta=json.loads(Path('observations','C-repeat'+tr,'metadata.json').read_text())
        assert meta['exit_code']==0 and meta['clean']
    replies=[float(x) for x in d['seventh_first_http_short1_to_6'].split()]
    print('|',tr,'|',d['by40_short1_to_6'],'|',' | '.join(f'{x:.3f}' for x in replies),'|',d['verdict'],'|')
print()
for name,u in [('Additional',data[2:]),('Original',data[:2]),('All',data)]:
    print(name,'trials',len(u),'with',sum(d['verdict']=='FAIL' for d in u),'failure(s) and',sum(d['verdict']=='INCONCLUSIVE' for d in u),'inconclusive results. Latest first positive reply for either long occurrence due at zero, %.3f s.'%max(float(d[n]) for d in u for n in ['long1_upper','long2_upper']))
    print()
print('Of the 504 short schedule decisions after a kill,',sum(r['predict']=='yes' for r in rows),'had priority over at least one long,',sum(r['predict']=='no' for r in rows),'fell behind both, and',sum(r['predict']=='tie' for r in rows),'tied the later long. All strict predictions matched. There were no ambiguous counts at second 40. These are dependent observations. No population frequency is inferred.')
