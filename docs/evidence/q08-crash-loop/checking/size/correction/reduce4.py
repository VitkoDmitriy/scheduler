exec(open('reduce3.py').read())
# 7. waiting reasons and status texts are read by a person, not judged
cut("        d_id = idle_due(poss[0][1][1]) if poss else None\n","    # ---------- Outages, restarts",'','waits, reasons, messages')
cut("    def idle_due(st_d):","    for p in all_polls:",'','idle')
rep("        if wait and 'occ_dues_open' in p:\n            rule('A wait belongs to an open occurrence in the same answer', wait['due'] in p['occ_dues_open'], s)\n",'','w')
cut("    slot_ivs = [","    def result(s, due):","",'slots')
rep("    messages, seen_at = set(), defaultdict(dict)","    seen_at = defaultdict(dict)",'m'); 
rep("    for m in unreviewed:\n        print('REVIEW ', m, sep=' | ')\n",'','r'); rep("told, wait = {vm(d) for d in p['saved_dues']}, p['waiting']","told = {vm(d) for d in p['saved_dues']}",'t')
open('check-C.py','w').write(t); forcmp(t,'cmp-C.py'); print('check-C.py',n(t),'counted total without duration:',n(t)+97+170-36-3)
