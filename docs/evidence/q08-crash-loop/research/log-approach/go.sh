#!/bin/bash
# one live suite under the shared lock
L=/private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock
cd "$(dirname "$0")"; P=architect-q08-log2; R=$PWD/run-$1; [ -e $R ] && exit 3
n=0; until mkdir $L 2>/dev/null; do sleep 0.5; n=$((n+1)); [ $n -gt 1500 ] && { echo "no lock"; exit 4; }; done
trap 'rmdir $L' EXIT
s=$(date +%s); python3 -B defects_and_measurement.py $R $P $1 > $1.out 2>&1; echo rc=$?
docker events --since $s --until $(date +%s) --filter name=$P --filter event=die --filter event=start --format '{{.TimeNano}} {{.Action}} {{.Actor.Attributes.name}}' > $1.events
docker ps -a --filter name=$P --format '{{.Names}}'
