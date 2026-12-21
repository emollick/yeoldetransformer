#!/bin/bash
# final.sh [OUT] : fetches the full-size picture film that Moth put into the release 'pieces', adds the sound and compares it with the preview
D=/home/user/x/v3/out/full;mkdir -p $D;O=${1:-$D/is-the-tea-hot.mp4};R=emollick/cthulhu-film-work
gh api repos/$R/releases/tags/pieces > $D/rel.json || exit 1
python3 - <<'P' > $D/id.txt
import json
json.dump(dict(s=round(17108/24,6)),open('/home/user/x/v3/out/full/len.json','w'))
for a in json.load(open('/home/user/x/v3/out/full/rel.json'))['assets']:
    if a['name']=='is-the-tea-hot.mp4':print(a['id'],a['size'],a['updated_at'],a['state'])
P
cat $D/id.txt;read I N T Z < $D/id.txt;[ -n "$I" ] || { echo "not there yet";exit 1; }
gh api -H 'Accept: application/octet-stream' repos/$R/releases/assets/$I > $D/pic.mp4 || exit 1
[ "$(stat -c %s $D/pic.mp4)" = "$N" ] || { echo "size differs: $(stat -c %s $D/pic.mp4) of $N";exit 1; }
# the sound file runs on in silence for a third of a second: cut to the length of the pictures
L=$(python3 -c "import json;print(json.load(open('/home/user/x/v3/out/full/len.json'))['s'])")
ffmpeg -nostdin -y -v error -i $D/pic.mp4 -i /home/user/x/v3/snd/mix5.wav -map 0:v -map 1:a -c:v copy -af "atrim=end=$L" -c:a aac -b:a 192k -metadata title="Is the Tea Hot?" -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart+write_colr "$O.part.mp4" && mv "$O.part.mp4" "$O"
ffprobe -v error -count_packets -show_entries stream=codec_type,width,height,nb_read_packets,duration,start_time,color_space,color_transfer,color_primaries,color_range -of default=nw=1 "$O"; ls -la "$O" | awk '{print $5/1e6,"MB"}'
