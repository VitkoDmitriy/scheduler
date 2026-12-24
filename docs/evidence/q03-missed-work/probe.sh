# The registered command. Writes which due time it was given, and when it started and ended.
s=$1; secs=$2; i=$$-$(date +%s%N); DUE=${SCHEDULER_IDEMPOTENCY_KEY#*/}
echo "start $s $DUE $(date +%s%3N) $i" >> /ledger/log
if [ "$secs" = first-hangs ]; then secs=0.3; if mkdir "/ledger/hung-$s" 2>/dev/null; then sleep 60; fi; fi
sleep "$secs"; echo "done $s $DUE $(date +%s%3N) $i" >> /ledger/log
