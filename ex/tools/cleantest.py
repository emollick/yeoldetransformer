# draws the labels of the whole film from a clean copy of the branch (what Moth has): python cleantest.py PART PARTS STEP
import sys,os,traceback
k,m,st=[int(x) for x in sys.argv[1:4]];sys.argv=['x']
R='/home/user/x/v3/clean/src/ex';sys.path.insert(0,R);os.environ.setdefault('EX_NODE','node');os.chdir(R)
import numpy as np
import over
assert over.__file__.startswith(R),over.__file__
O=over.Over();bad={};n=0
for j in range(k*st,O.S.n,m*st):
    q=O.S.at((j+.5)/24)
    if q['id'] in bad:continue
    F=np.full((1080,1920,3),.35,np.float32)
    try:O.draw(F,(j+.5)/24);n+=1
    except Exception as e:bad[q['id']]=repr(e)[:200];print(q['id'],(j+.5)/24,repr(e)[:300],flush=True)
print('part',k,'drawn',n,'bad',bad,flush=True)
