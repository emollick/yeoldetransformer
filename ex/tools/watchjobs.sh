#!/bin/bash
# one line for every change in the last three jobs on Moth
G=/home/user/x/v2/get.sh;S=/home/user/x/v2/st;p=""
while true;do
  bash $G 0040_film 0043_film 0044_ship >/tmp/w43.txt 2>&1 || true
  a=$(python3 - <<'P'
import json,os
S='/home/user/x/v2/st/';o=[]
for j in('0040_film','0043_film','0044_ship'):
    try:x=json.load(open(S+j+'/status.json'))
    except Exception:continue
    l=''
    try:l=[q for q in open(S+j+'/log.txt',encoding='utf-8',errors='replace').read().split('\n') if q.strip()][-1][:120]
    except Exception:pass
    if 'code' in x:o.append(f"{j} ENDED code {str(x['code'])[:80]} after {x.get('seconds')} s: {l}")
    elif j!='0040_film':o.append(f'{j} runs: {l}')
print(' | '.join(o))
P
)
  [ "$a" != "$p" ] && { echo "$(TZ=America/New_York date +%H:%M:%S) $a";p="$a"; }
  case "$a" in *"0044_ship ENDED"*) exit 0;; *"0043_film ENDED code 0"*) ;; *"0043_film ENDED"*) exit 1;; esac
  sleep 25
done
