import sys
sys.argv=[sys.argv[0]]+sys.argv[1:]
import importlib.util
sp=importlib.util.spec_from_file_location('n2','/home/user/x/v3/night2.py');A=sys.argv[1:];sys.argv=['x'];n=importlib.util.module_from_spec(sp);sp.loader.exec_module(n)
import numpy as np,cv2,os
import shotlib as SL
S=SL.Shots();S.K.p.kill()
for a in A:
    id,at=a.split(':');at=int(at);q=[s for s in S.L if s['id']==id][0];k=S.folder(q);v=n.frames('/home/user/x/v2/st/0022_pack/'+k+'.mp4');T=n.test('/home/user/x/v3/frc/'+S.folder(q,'960x540',24,1))
    print(id,q['t0'],'+',at,'=',round(q['t0']+(at+.5)/24,2),'full',[round(float(v[i].mean()),1) for i in range(max(0,at-3),min(len(v),at+4))],'test',[round(float(T[i].mean()),1) for i in range(max(0,at-3),min(len(T),at+4))])
