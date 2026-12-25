# A parallel count of events belonging to active users, one worker per monthly partition.
# For repeatability use identical synthetic data for each partition. n is the ledger start number.
set -eu
dir=/ledger
{
  echo "start $n $(date +%s%3N) $(wc -l < $dir/users)"
  id
  grep -E '^CapEff:|^NoNewPrivs:' /proc/self/status
  grep '^Max processes' /proc/self/limits
  cat /sys/fs/cgroup/memory.max /sys/fs/cgroup/memory.swap.max /sys/fs/cgroup/pids.max
} >> "$dir/report-env"
sleep 1
i=0
pids=""
while [ "$i" -lt 24 ]; do
  i=$((i+1))
  awk 'NR==FNR {active[$1]=1; next} ($1 in active) {total++} END {print total+0}' \
    "$dir/users" "$dir/events" > "$dir/count-$n-$i" &
  pids="$pids $!"
done
# A missing worker must make the run fail even if the invoking shell survives.
status=0
for pid in $pids; do wait "$pid" || status=1; done
echo "E $(date +%s%3N) $status" >> "$dir/report"
exit "$status"
