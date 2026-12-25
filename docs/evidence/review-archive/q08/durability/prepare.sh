set -e
base=/private/tmp/claude-501/s/846267384818/scratchpad/arch
name=$1
mkdir "$name"
cp -R replay/node_modules "$name/"
P=architect-review-q08-55-$(openssl rand -hex 4)
test -z "$(docker ps -aq --filter name=$P)"
test -z "$(docker network ls -q --filter name=$P)"
sed -e "s/P=architect-q08-flush/P=$P/" -e 's@/x/flush.mjs@/x/probe.mjs@g' -e 's/^ready; probe;.*/ready; probe/' -e '2i\
set -e
' replay/flush.sh > "$name/go.sh"
