exec(open('probes.py').read().replace("open('probes.jsonl','x')","open('extra.jsonl','x')").split("check(sequence(36220)")[0])
r=sequence(36098);check(r,'four-ms');print('S E', [l for l in r['ledger']['medium'] if int(l[1])==r['anchor']*1000+30000])
