# st_F.py : station F, THE DRIVE (weight tower, gear trains, long shafts, cams). Geometry only; every angle and travel comes from F_kin.js (via st_F.js).
from F_lib import *
import importlib,sys
def build(b):
    c=Ctx(b)
    for m in('F_tower','F_line','F_stop'):
        try:mod=importlib.import_module(m)
        except ImportError as e:
            if m in str(e):print('F: no',m);continue
            raise
        mod.build(c)
    c.flush()
