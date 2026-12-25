set -eu
d=$PWD
w=$1
test -d "$w"
for dir in "$d/source" "$w/master"; do
    (cd "$dir"; shasum -a 256 -c "$d/final2.sha256") > "$d/$(basename "$dir")-verified.txt"
done
for suite in defects0 B1 C2 D3 pause4 pause5 pause6 F7 calm8; do
    (cd "$w/$suite-source"; shasum -a 256 -c "$d/final2.sha256") > "$suite/verified.txt"
    diff -rq "$w/$suite" "$suite/ledger"
    test "$(wc -l < "$suite/verified.txt")" -eq 48
    printf '%s checked 48 hashes and archived ledger\n' "$suite"
done
python3 -B figures.py > figures.txt
python3 -B - <<'PY'
from pathlib import Path
import json
expect=['FFFFP','FP','PF','PF','PPPP','PPPP','PPPP','FFFFP','PPPP']
for name,e in zip('defects0 B1 C2 D3 pause4 pause5 pause6 F7 calm8'.split(),expect):
    d=Path(name)
    m=json.load(open(d/'metadata.json'))
    results=list(map(json.loads,open(d/'out.jsonl')))
    assert m['clean'] and m['exit_code']==0 and not any(x.get('error') for x in results)
    codes=''.join(x['status'][0] for x in results)
    print(name,m['seconds'],e,codes,e==codes)
PY
