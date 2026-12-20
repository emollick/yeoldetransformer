#!/bin/bash
# seg.sh LIST.txt OUT.mp4 KBPS : encodes a list of parts (pictures counted anew, 24 a second)
nice -n 5 ffmpeg -nostdin -y -v error -stats_period 30 -f concat -safe 0 -i "$1" -vf 'setpts=N/(24*TB)' -r 24 -an -c:v libx264 -preset fast -b:v ${3}k -maxrate 7M -bufsize 14M -profile:v high -g 72 -pix_fmt yuv420p -x264-params aq-mode=3:aq-strength=0.9:deblock=-1,-1:colorprim=bt709:transfer=bt709:colormatrix=bt709 -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +write_colr "$2.part.mp4" && mv "$2.part.mp4" "$2"
ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets,duration -of csv=p=0 "$2"; ls -la "$2" | awk '{print $5/1e6,"MB"}'
