#!/bin/sh
# SNAD by curl over IPv4, retried every 60 s for up to 40 min while the house line is down.
get() { # name ra dec
  for i in $(seq 1 40); do
    code=$(curl -s -4 --max-time 90 --compressed -H "User-Agent: research-script/1.0" -o "snad-$1.json.tmp" -w "%{http_code}" "https://db.ztf.snad.space/api/v3/data/dr23/circle/full/json?ra=$2&dec=$3&radius_arcsec=1.5")
    if [ "$code" = "200" ]; then mv "snad-$1.json.tmp" "snad-$1.json"; echo "$(date +%H:%M:%S) got $1"; return 0; fi
    echo "$(date +%H:%M:%S) $1: $code, again in 60 s"; sleep 60
  done; echo "gave up on $1"; return 1
}
[ -f snad-4090127489559869184.json ] || get 4090127489559869184 276.354739 -22.345826; sleep 2
while read sid ra dec rest; do case "$sid" in [0-9]*) get "$sid" "$ra" "$dec"; sleep 2;; esac; done < known3.stars
echo done
