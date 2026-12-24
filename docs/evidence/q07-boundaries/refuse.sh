#!/bin/bash
# Q07 v5: which deployments does the service refuse? Usage: bash refuse.sh   (needs app/ with its dependencies; no database, so "accepted" means that it gets as far as looking for one)
R="--cap-drop ALL --cap-add SETUID --cap-add SETGID"; N="--security-opt no-new-privileges"; I=node:24-bookworm-slim; E="node /app/engine.mjs"; D=$(cd "$(dirname "$0")" && pwd)
try() { name=$1; shift; out=$(docker run --rm -v "$D/app:/app:ro" -e DB=postgres://x@127.0.0.1:1/x -e ANCHOR=0 "$@" 2>&1); echo "$name | $(echo "$out" | grep -o 'REFUSED: .*' | head -1 || true)$(echo "$out" | grep -q ECONNREFUSED && echo accepted)"; }
try "proposed" --init $R $N $I $E &
try "proposed, service is process 1" $R $N $I $E &
try "Docker's default rights" --init $N $I $E &
try "program in between that ends (exec)" --init $R $N $I sh -c "exec $E" &
try "under a shell" --init $R $N $I sh -c "$E; true" &
try "with another process" --init $R $N $I sh -c "sleep 60 & exec $E" &
try "sees the processes of the machine" --pid host $R $N $I $E &
try "new rights not forbidden" --init $R $I $E &
try "all rights dropped" --init --cap-drop ALL $N $I $E &
try "service is not root" --init --user 1000 $R $N $I $E &
try "not root, but keeps the rights to change users" --init $R --cap-add SETPCAP $N $I setpriv --reuid=1000 --regid=1000 --clear-groups --inh-caps=+setuid,+setgid --ambient-caps=+setuid,+setgid $E &
wait
