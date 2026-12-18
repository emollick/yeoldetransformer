# st_D.py : WALL 2 (output layer), LOGIT RODS, NOISE, BAIL: geometry. Numbers come from D_geom.js (shared with st_D.js).
#   D_wall (levers, clamps, pulleys, carriages, bars) D_top (rods, labels, triggers) D_bail D_low (noise, temperature, gears) D_frame
import os
import D_util,D_wall,D_top,D_bail,D_low,D_frame
from D_util import *
PART=os.environ.get('DPART','wall,top,low,bail,frame').split(',')
def build(b):
    G,cams=load();crisp(b)
    if 'wall' in PART:D_wall.build_wall(b,G)
    if 'top' in PART:D_top.build_top(b,G)
    if 'bail' in PART:D_bail.build_bail(b,G)
    if 'low' in PART:D_low.build_low(b,G,cams)
    if 'frame' in PART:D_frame.build_frame(b,G)
