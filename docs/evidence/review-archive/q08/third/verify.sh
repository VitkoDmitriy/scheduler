set -eu
t=$PWD
w=$1
test -d "$w"
shasum -a 256 -c frozen.txt
for dir in "$t/source" "$w/master"; do
    (cd "$dir"; shasum -a 256 -c "$t/final3.sha256") > "$t/$(basename "$dir")-verified.txt"
done
for suite in defects0 B1 C2 D3 pause4 pause5 F6 calm7; do
    (cd "$w/$suite-source"; shasum -a 256 -c "$t/final3.sha256") > "$suite/verified.txt"
    diff -rq "$w/$suite" "$suite/ledger"
    test "$(wc -l < "$suite/verified.txt")" -eq 48
    printf '%s checked 48 hashes and archived ledger\n' "$suite"
done
python3 -B b_events.py > b-events.txt
python3 -B metrics.py archive > archive-check.txt
python3 -B metrics.py live > live-check.txt
python3 -B summarize.py > all-results.txt
