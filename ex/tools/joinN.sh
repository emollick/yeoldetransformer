#!/bin/bash
# joinN.sh OUT.mp4 SOUND.wav SEG1.mp4 SEG2.mp4 ... : pictures copied, sound added
O=$1;S=$2;shift 2;L=$(mktemp);for f in "$@";do echo "file '$f'" >> $L;done
ffmpeg -nostdin -y -v error -f concat -safe 0 -i $L -i "$S" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart+write_colr "$O.part.mp4" && mv "$O.part.mp4" "$O"
rm -f $L
ffprobe -v error -count_packets -show_entries stream=codec_type,nb_read_packets,duration,start_time,color_space,color_range -of csv=p=0 "$O"; ls -la "$O" | awk '{print $5/1e6,"MB"}'
