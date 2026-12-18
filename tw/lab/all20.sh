#!/bin/bash
# all twenty diagrams at one size: all20.sh W H theme tag columns perpage scale
cd /home/user/tw;rm -f shots/d/$4*.png
node dshot.mjs 'loop,cards,calc:D.s.st=4,softmax,loss,slope,back:D.s.st=4,nudge,wheel:D.set(1.6),first,spread,plates,step,round,pulley,tablet,attention,row,score,tea' $1 $2 $3 ${8:-1} 1 $4 2>&1 | grep -v '"side":0' ; python3 lab/grid.py $4 g_$4 $5 $6 $7
