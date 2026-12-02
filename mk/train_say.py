# what the machine answered, at every snapshot of the training (all 56 facts, greedy)
import sys,json,math,torch
sys.argv=['x','11'];src=open('/home/user/w/am/train.py').read();a,b=src.split("opt=torch.optim");exec(a,globals())
import numpy as np
Z=np.load('/home/user/w/mk/train_snap.npz');fw1=fwd
fsrc=open('/home/user/w/am/ft.py').read();fs=fsrc[fsrc.index("RHO=.018"):fsrc.index('b="opt=torch')];P0=P;exec(fs,globals());fw2=fwd
SQ=list(seqs());print(len(SQ),SQ[0]);qs=[q for q,a in SQ];ans=[a for q,a in SQ]
def gen(P,fw):
    B=len(qs);C_=torch.zeros(B,S,dtype=torch.long);n=5
    for i,q in enumerate(qs):C_[i,:5]=torch.tensor([ix[w] for w in q])
    out=[]
    with torch.no_grad():
        while n<S-1:
            L_=torch.full((B,),n);M_=(torch.arange(S)[None]<L_[:,None]).float();globals().update(C=C_,L=L_,M=M_);lo=(fw(P,C_,L_,M_) if fw is fw1 else fw(P))[0];t=lo.argmax(1);C_[:,n]=t;out.append(t.numpy());n+=1
    return np.array(out).T  # B x 10
say=[];
for s in range(len(Z['step'])):
    PP={k:torch.tensor(Z[k][s],dtype=torch.float32) for k in('K','Q','V','R','W1','b','W2','c')};o=gen(PP,fw1 if Z['phase'][s]==1 else fw2);say.append(o)
say=np.array(say);dot=ix['.'];ok=np.zeros(say.shape[:2],bool)
for s in range(len(say)):
    for i in range(len(qs)):
        w=[V[t] for t in say[s,i]];w=w[:w.index('.')+1] if '.' in w else w;ok[s,i]=w==list(ans[i])
np.savez_compressed('/home/user/w/mk/train_say.npz',say=say.astype(np.uint8),ok=ok,q=np.array([' '.join(q) for q in qs]),a=np.array([' '.join(a) for a in ans]))
i0=[i for i,q in enumerate(qs) if ' '.join(q)=='IS THE TEA HOT ?'][0]
pr=None
for s in range(len(say)):
    w=[V[t] for t in say[s,i0]];w=w[:w.index('.')+1] if '.' in w else w;t=' '.join(w)
    if t!=pr:print(int(Z['step'][s]),int(ok[s].sum()),t);pr=t
print('all right first at',int(Z['step'][np.argmax(ok.sum(1)==len(qs))]),'final',ok[-1].sum())
