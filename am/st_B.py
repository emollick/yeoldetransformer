# st_B.py : STATION B, THE ATTENTION UNIT (geometry). All positions come from B_geo.js (through B_dump.mjs), the same numbers st_B.js uses.
#   B_PART=frame,match ... builds only some groups (previews)
import os,importlib
from B_lib import *
GROUPS=['frame','match','head','bank','reset']
def build(b):
    lean(b);k=K(b);want=os.environ.get('B_PART','').split(',') if os.environ.get('B_PART') else GROUPS
    for g in GROUPS:
        if g in want and os.path.exists(f'{H_}/B_{g}.py'):importlib.import_module('B_'+g).build(b,k)
    polish(b)
