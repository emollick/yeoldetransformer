#!/bin/bash
# One-shot render worker for the last pass of the Answering Machine film.   bash worker3.sh K N
# Renders its share of the frames listed in bundle_v3 (todo.json) into frames_v3/, helps with what is missing, then ends by itself. No restarting, no waiting.
K=$1; N=$2; V=v3; P=/mnt/project-files/answering-machine; W=/home/user/amr; mkdir -p $W; cd $W
exec >> $W/worker3.log 2>&1
echo "=== start $K/$N $(date -u)"
PY=$(command -v python3.13 || command -v python3)
[ -x ve/bin/python ] || $PY -m venv ve
for i in 1 2 3 4 5; do ve/bin/python -c "import bpy,scipy,PIL,numpy" 2>/dev/null && break; ve/bin/pip install -q "bpy==5.3.0" numpy scipy pillow; sleep 5; done
ve/bin/python -c "import bpy;print('bpy',bpy.app.version_string)" ; node -v
mkdir -p $P/render/status; echo "ready $(date -u +%H:%M:%S) $(nproc) cores" > $P/render/status/w$K.txt
rm -rf run_$V; mkdir -p run_$V; cp $P/render/bundle_$V.tgz run_$V/b.tgz && ( cd run_$V && tar xzf b.tgz ) || { echo "no bundle"; exit 1; }
for t in 1 2 3; do
  ( cd run_$V/am && ../../ve/bin/python -u film_worker.py $K $N $P/frames_$V --status $P/render/status/w$K.txt --ver $V $(cat args.txt) ) && break
  echo "restart $t"; sleep 10
done
echo "finished $V $(date -u +%H:%M:%S)" > $P/render/status/w$K.txt; echo "=== finished $V $(date -u)"
