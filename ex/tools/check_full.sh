#!/bin/bash
# all quick checks of the finished film; results in out/m
cd /home/user/x/v3;F=out/full/is-the-tea-hot.mp4;P=/home/user/x/ve/bin/python
$P samefilm.py $F out/film2.mp4 > out/m/same.txt 2>&1 &
$P jump.py $F > out/m/jump_new.txt 2>&1 &
$P soundsame.py $F snd/mix5.wav > out/m/sound.txt 2>&1
$P fr.py $F out/m/s_lab.jpg 4 640 187.4 213.4 216.9 218.4 282.0 284.4 287.3 288.8 290.3 292.0 293.3 303.2 303.9 305.6 307.0 690.0
$P fr.py $F out/m/s_all1.jpg 6 420 0.9:240:8
$P fr.py $F out/m/s_all2.jpg 6 420 240.9:480:8
$P fr.py $F out/m/s_all3.jpg 6 420 480.9:712:7.8
wait;echo checks done
