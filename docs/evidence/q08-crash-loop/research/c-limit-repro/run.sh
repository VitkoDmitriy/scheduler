set -eu
w=$1
lock=$2
for i in 01 02 03 04 05 06 07 08 09 10 negative; do
  script=repeat.py
  if [ "$i" = negative ]; then script=rejected.py; fi
  python3 -B "$script" "$w" "$lock" C "$i"
  python3 -B guard.py "$i"
  sleep 3
done
