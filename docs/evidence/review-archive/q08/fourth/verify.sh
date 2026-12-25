set -eu
here=$PWD
w=$1
test -d "$w"
test "$w" = "$(cat work.txt)"
(cd sealed; shasum -a 256 -c sealed.sha256) > seal-recheck.txt
shasum -a 256 -c manual.sha256
for path in "$here/source" "$w/master"; do
    (cd "$path"; shasum -a 256 -c "$here/final4.sha256") > "$here/$(basename "$path")-verified.txt"
done
for suite in defects0 B1 C2 D3 pause4 pause5 F6 calm7; do
    (cd "$w/$suite-source"; shasum -a 256 -c "$here/final4.sha256") > "$suite/verified.txt"
    diff -rq "$w/$suite" "$suite/ledger"
    test "$(wc -l < "$suite/verified.txt")" -eq 52
    printf '%s checked 52 hashes and archived ledger\n' "$suite"
done
python3 -B summarize.py > all-results.txt
python3 -B replay.py live > replay-live.txt
python3 -B figures.py live > live-check.txt
python3 -B b_events.py > b-events-verified.txt
cmp b-events.txt b-events-verified.txt
python3 -B - <<'PY'
from pathlib import Path
import json,subprocess
for fn in Path('.').glob('*/metadata.json'):
 m=json.load(open(fn));assert m['exit_code']==0 and m['clean']
 p=m['prefix']
 assert not subprocess.check_output(['docker','ps','-aq','--filter','name=^/'+p+'-'],timeout=5).strip()
 assert not subprocess.check_output(['docker','network','ls','-q','--filter','name=^'+p+'$'],timeout=5).strip()
print('eight prefixes clear')
PY
