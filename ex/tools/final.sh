#!/bin/bash
# final.sh [OUT] : fetches the full-size picture film that Moth put into the release 'pieces', adds the sound and compares it with the preview
D=/home/user/x/v3/out/full;mkdir -p $D;O=${1:-$D/is-the-tea-hot.mp4};R=emollick/cthulhu-film-work
gh api repos/$R/releases/tags/pieces > $D/rel.json || exit 1
python3 - <<'P' > $D/id.txt
import json
for a in json.load(open('/home/user/x/v3/out/full/rel.json'))['assets']:
    if a['name']=='is-the-tea-hot.mp4':print(a['id'],a['size'],a['updated_at'],a['state'])
P
cat $D/id.txt;read I N T Z < $D/id.txt;[ -n "$I" ] || { echo "not there yet";exit 1; }
gh api -H 'Accept: application/octet-stream' repos/$R/releases/assets/$I > $D/pic.mp4 || exit 1
[ "$(stat -c %s $D/pic.mp4)" = "$N" ] || { echo "size differs: $(stat -c %s $D/pic.mp4) of $N";exit 1; }
bash /home/user/x/v3/joinN.sh $O /home/user/x/v3/snd/mix5.wav $D/pic.mp4
