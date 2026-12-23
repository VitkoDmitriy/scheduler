# The scheduled command. $1 is a name fixed in the schedule's own command text, so the observer never needs the service's IDs.
export t=$1 i=$(cat /proc/sys/kernel/random/uuid) L=/ledger/ledger K=/lock/$1
log(){ echo "$1 $t $i ${SCHEDULER_IDEMPOTENCY_KEY:--} $(date +%s%3N)" >> $L; }
# The command holds a lock until it exits, and its detached helper inherits it. The kernel frees it only when both are gone.
exec 9>>$K; flock -n 9 || log contended
log start
setsid sh -c 'echo $$ > /tmp/helper-$t; echo "helper $t $i - $(date +%s%3N)" >> $L; while [ ! -e /ledger/stop-$i ]; do sleep 0.05; done' &
sleep 2.5; r=0
if [ -n "$FAIL_FIRST" ] && [ ! -e /ledger/failed ]; then touch /ledger/failed; r=1; fi
log done
if [ -n "$HOLD" ] && [ ! -e /ledger/held ]; then touch /ledger/held; sleep 4; fi
touch /ledger/stop-$i; wait; exit $r
