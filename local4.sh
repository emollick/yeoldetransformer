#!/bin/bash
# one piece of local rendering in story order, only the shots named, at most 95 minutes, ends by itself
cd /home/user/w/am
for k in 0 1; do
  timeout 5700 nice -n 10 ../ve/bin/python -u film_worker.py $k 2 X --todo todo.json --res 1920x804 --spp 8 --mb 1 --chunk 6 --procs 1 --threads 2 ${1:+--shotsonly $1} --outdir /mnt/project-files/answering-machine/frames_v3 > /home/user/w/loc4_$k.log 2>&1 &
done
wait
echo "piece ended $(date -u +%H:%M:%S)"
