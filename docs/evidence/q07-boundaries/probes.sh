#!/bin/bash
# Q07 v5: the small experiments, in the proposed deployment. Usage: bash probes.sh <prefix>   Names are unique for each run, and only what this run created is removed, also after an error.
set -e; P=$1-$(date +%s)-$$; D=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); I=node:24-bookworm-slim; trap 'docker volume rm $P-a $P-b >/dev/null 2>&1; docker rmi $P-git >/dev/null 2>&1; rm -rf "$T"' EXIT; H="--rm --init --cap-drop ALL --cap-add SETUID --cap-add SETGID --security-opt no-new-privileges -v $D/probe:/p:ro"
echo "== who may still use yesterday's files?"; printf 'FROM node:24-alpine\nRUN apk add --no-cache git\n' | docker build -q -t $P-git - >/dev/null; docker volume create $P-a >/dev/null
for day in 1 2; do docker run $H -v $P-a:/data $P-git node /p/identity.mjs $day; done
echo "== folders from outside"; mkdir $T/755 $T/777; chmod 755 $T/755; chmod 777 $T/777; docker volume create $P-b >/dev/null
docker run --rm -v $P-b:/vol $I sh -c 'mkdir /vol/a /vol/b /vol/c; chown 1000:1000 /vol/a /vol/b; chown 1000:20000 /vol/c; chmod 755 /vol/a; chmod 777 /vol/b; chmod 775 /vol/c'
docker run $H -v $P-b:/vol -v $T/755:/host755 -v $T/777:/host777 $I node /p/files.mjs
echo "== exit and close"; docker run $H $I node /p/streams.mjs
echo "== ending at the limit"; docker run $H $I node /p/limit.mjs
echo "== a cgroup for each run, one user"; docker run $H --security-opt writable-cgroups=true $I node /p/cgroup.mjs
echo "== a command keeps the process table full"; for w in nothing limit itself spare; do docker run $H --pids-limit 300 --memory 400m $I node /p/full.mjs $w & done; wait
echo "== 4 or 8 places"; for c in 4 8; do echo "$c CPUs"; for k in cpu wait; do docker run $H --cpus $c $I node /p/load.mjs $k; done; done
echo "== rights of a command, started by root and by a user who may change users"
G='const r=require("child_process").spawnSync("/bin/sh",["-c","id; grep -E \"Cap(Prm|Amb)|NoNew\" /proc/self/status; tr \"\\0\" \"\\n\" < /proc/$PPID/environ | grep SECRET; echo own environment: $(env | cut -d= -f1); npm cache verify >/dev/null 2>&1 && echo npm works"],{uid:10001,gid:20000,env:{PATH:process.env.PATH,HOME:"/tmp/home-10001"}});console.log(String(r.stdout),String(r.stderr))'
docker run $H -e SECRET=x --group-add 4 $I node -e "$G"
docker run --rm --init --cap-drop ALL --cap-add SETUID --cap-add SETGID --cap-add SETPCAP $I setpriv --reuid=1000 --regid=1000 --clear-groups --inh-caps=+setuid,+setgid --ambient-caps=+setuid,+setgid node -e "$G"
