#!/bin/bash
cd "$(dirname "$0")"; P=architect-q08-flush
trap 'docker rm -fv $P-db >/dev/null 2>&1; docker network rm $P >/dev/null 2>&1' EXIT
ready() { until docker exec $P-db psql -h 127.0.0.1 -U postgres -qc 'select 1' >/dev/null 2>&1; do sleep 0.2; done; }
probe() { docker run --rm --name $P-probe --network $P --memory 144m --memory-swap 144m --cpus 1 --pids-limit 200 --cap-drop ALL -v "$PWD:/x:ro" -e DB=postgres://postgres:x@$P-db/postgres node:24-bookworm-slim node /x/flush.mjs $1; }
docker network create $P >/dev/null; docker run -d --name $P-db --network $P --memory 256m --memory-swap 256m --cpus 1 --pids-limit 200 -e POSTGRES_PASSWORD=x postgres:17-alpine -c track_commit_timestamp=on >/dev/null
ready; probe; docker kill $P-db >/dev/null; docker start $P-db >/dev/null; ready; probe after
