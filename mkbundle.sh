#!/bin/bash
# mkbundle.sh VERSION "args"
V=$1; cd /home/user/w/am; echo "$2" > args.txt
cd /home/user/w; tar czf bundle_$V.tgz --exclude='am/prev' --exclude='am/web' --exclude='am/rev' --exclude='am/H_cache' --exclude='am/__pycache__' --exclude='am/node_modules' am/*.py am/*.js am/*.mjs am/*.json am/*.txt am/font.ttf
ls -la bundle_$V.tgz; cp bundle_$V.tgz /mnt/project-files/answering-machine/render/
