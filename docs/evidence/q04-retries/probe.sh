# The registered command. For the first due time its n-th start behaves as the n-th word in OUT says. "all-X" applies to every due time and start.
key=$1; i=$$-$(date +%s%N); echo "start $key $(date +%s%3N) $i" >> /ledger/log
o=0; secs=0.3; case $OUT in all-*) o=${OUT#all-};; *) if [ "$key" = "$FIRST" ]; then n=$(grep -c "^start $key" /ledger/log); o=$(echo $OUT | cut -d' ' -f$n); fi;; esac
case $o in hang) sleep 60;; slow-*) secs=2.5; o=${o#slow-};; esac
sleep $secs; echo "done $key $(date +%s%3N) $i" >> /ledger/log
[ "$o" = kill ] && kill -9 $$; exit $o
