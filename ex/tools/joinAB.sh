#!/bin/bash
# joinAB.sh A.mp4 B.mp4 SOUND.wav OUT.mp4 : pictures copied, sound added
L=$(mktemp);printf "file '%s'\nfile '%s'\n" "$1" "$2" > $L
ffmpeg -nostdin -y -v error -f concat -safe 0 -i $L -i "$3" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart+write_colr "$4.part.mp4" && mv "$4.part.mp4" "$4"
rm -f $L
ffprobe -v error -count_packets -show_entries stream=codec_type,nb_read_packets,duration,start_time,color_space,color_range -of csv=p=0 "$4"; ls -la "$4" | awk '{print $5/1e6,"MB"}'
