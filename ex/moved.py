"""After a change in the narration: which finished pictures are still right?   python moved.py OLD_film.json FR [--res 1920x1080 --spp 48 --mb 1] [--do]
A shot is rendered again when anything in it changes, and its times are part of it. But a shot that only comes earlier or later by whole beats (tempo.py; 15 pictures), with everything in it, looks the same: its folder gets the new name.
So keep the pauses (GAP in tl.py) such that whatever comes after a changed line moves by whole beats. Not for the landscape (its folder is named after field.py and path.py; when its words move, one of the two has to change)."""
import os,sys,json,argparse
X=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,X)
from shotlib import Shots
from tempo import BEAT
def same(a,b,d,e=2e-4):
    "b is a with every time later by d"
    if isinstance(a,bool) or isinstance(b,bool) or a is None or b is None or isinstance(a,str) or isinstance(b,str):return a==b
    if isinstance(a,(int,float)) and isinstance(b,(int,float)):return abs(b-a)<e or abs(b-a-d)<e
    if isinstance(a,dict) and isinstance(b,dict):return a.keys()==b.keys() and all(same(a[k],b[k],d,e) for k in a)
    if isinstance(a,list) and isinstance(b,list):return len(a)==len(b) and all(same(p,q,d,e) for p,q in zip(a,b))
    return False
if __name__=='__main__':
    A=argparse.ArgumentParser();A.add_argument('old');A.add_argument('fr');A.add_argument('--res',default='1920x1080');A.add_argument('--spp',type=int,default=48);A.add_argument('--mb',type=int,default=1);A.add_argument('--do',action='store_true');a=A.parse_args()
    O,N=Shots(a.old),Shots();n=dict(stays=0,moved=0,again=0);L=[]
    assert O.F.get('env')==N.F.get('env') and O.F.get('ver')==N.F.get('ver'),'light or version have changed: everything has to be rendered again'
    for q in N.L:
        p=O.by.get(q['id'])
        if q.get('field'):continue
        if p is None:n['again']+=1;L.append(q['id']);continue
        f,g=(os.path.join(a.fr,S.folder(z,a.res,a.spp,a.mb)) for S,z in((O,p),(N,q)))
        if f==g:n['stays']+=1;continue
        d=q['t0']-p['t0'];k=round(d/BEAT)
        if abs(d-k*BEAT)<2e-4 and same(p,q,d):
            n['moved']+=1
            if a.do and os.path.isdir(f) and not os.path.exists(g):os.rename(f,g);print('renamed',os.path.basename(f),'->',os.path.basename(g),flush=True)
        else:n['again']+=1;L.append(q['id'])
    print(n,'to render again:',' '.join(L));[S.K.p.kill() for S in(O,N)]
