from blind import batch
import json
cats={'observed fact':'observed_fact','says that the cause is unknown':'cause_unknown','claims a cause':'claims_cause'}
table={k:cats[v] for k,v in json.load(open('sealed/catalog.json')).items()}
def adapt(x):
    r=x['record'];r['status_messages']=table.copy()
    if 'http' in x:
        h=x['http']
        a,=[a for a in r['hold_samples'] if a[0]==h['received'] and a[1]==h['schedule']]
        assert len(a)==3
        a.append(h['sent'])
    if 'cut_http' in x:
        c=x['cut_http']
        r['at_cutoff'][c['schedule']].update(t_send=c['sent'],t_recv=c['received'])
    return r
if __name__=='__main__':batch('adapted.jsonl',adapt)
