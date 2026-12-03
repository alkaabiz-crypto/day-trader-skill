#!/bin/bash
# usage: hd.sh PAIR YEAR [MONTH]  (histdata 1-min ASCII)
p=$1; y=$2; m=$3; lp=$(echo $p | tr A-Z a-z); mkdir -p data/hd
if [ -z "$m" ]; then url="https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/$lp/$y"; dm=$y; out=data/hd/${p}_$y.zip
else url="https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/$lp/$y/$m"; dm=$y$(printf %02d $m); out=data/hd/${p}_$dm.zip; fi
[ -s $out ] && exit 0
tk=$(curl -s -A "Mozilla/5.0" "$url" | grep -o 'name="tk" id="tk" value="[^"]*"' | head -1 | sed 's/.*value="//;s/"//')
curl -s -A "Mozilla/5.0" -o $out -X POST -H "Referer: $url" --data-urlencode "tk=$tk" --data-urlencode "date=$y" --data-urlencode "datemonth=$dm" --data-urlencode "platform=ASCII" --data-urlencode "timeframe=M1" --data-urlencode "fxpair=$p" https://www.histdata.com/get.php
