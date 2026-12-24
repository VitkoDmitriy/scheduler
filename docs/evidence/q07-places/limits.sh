#!/bin/bash
# Q07: does a process limit for each user keep the others running? Usage: bash limits.sh   (about 25 s, at most 3 GB of memory)
D=$(cd "$(dirname "$0")" && pwd); I=node:24-bookworm-slim; H="--rm --init --cap-drop ALL --cap-add SETUID --cap-add SETGID --security-opt no-new-privileges -v $D/probe:/p:ro"
echo "== commands that fill the process table, limit 512"
docker run $H --memory 1g --pids-limit 5000 $I node /p/nproc.mjs one & docker run $H --memory 2g --pids-limit 5000 $I node /p/nproc.mjs seven & wait
echo "== honest work"; for l in 512 64; do docker run $H --memory 2g -e LIMIT=$l $I node /p/nproc.mjs work & done; wait
echo "== the same number in another container, and the limit set for the whole container"
docker run $H --memory 1g -e NAME=first -e BOMB=1 -e USER_BASE=33333 $I node /p/nproc.mjs other & docker run $H -e NAME="second, same number" -e USER_BASE=33333 $I node /p/nproc.mjs other & docker run $H -e NAME="third, other number" -e USER_BASE=33334 $I node /p/nproc.mjs other & wait
for l in 512 100; do docker run $H --memory 1g --ulimit nproc=$l -e LIMIT=$l $I node /p/nproc.mjs killer | sort | uniq -c & done; wait
echo "== another container with the same number is over the limit"
docker run -d $H --memory 1g $I node -e "const c=require('child_process').spawn('/bin/sh',['-c','for i in \$(seq 200); do sleep 9 & done; wait'],{uid:44444,gid:20000,stdio:'ignore'});setTimeout(()=>process.exit(),9500)" >/dev/null
docker run $H --ulimit nproc=100 -e LIMIT=100 -e USER_BASE=44444 $I node /p/nproc.mjs shared & docker run $H -e BY=shell -e LIMIT=100 -e USER_BASE=44444 $I node /p/nproc.mjs shared & wait
