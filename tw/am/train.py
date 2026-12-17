import torch,sys,json,math
sys.path.insert(0,'/home/user/w/am');from vocab import *
torch.set_num_threads(1)
ix={w:i for i,w in enumerate(V)};S=16
seed=int(sys.argv[1]);H=12;torch.manual_seed(seed)
C=[];L=[];T=[]
for q,a in seqs():
    s=[ix[w] for w in q+a]
    for n in range(5,len(s)):
        C.append(s[:n]+[0]*(S-n));L.append(n);T.append(s[n])
C=torch.tensor(C);L=torch.tensor(L);T=torch.tensor(T);M=(torch.arange(S)[None]<L[:,None]).float()
pos=0.5*torch.sin(2*math.pi*torch.arange(S)*3/S)
P={k:torch.nn.Parameter(v) for k,v in dict(K=torch.rand(24,2)*2-1,Q=torch.rand(24,3)*2-1,V=torch.rand(24,4)*2-1,R=torch.rand(24,4)*2-1,
  W1=torch.randn(H,8)*.4,b=torch.rand(H)*.5,W2=torch.randn(24,H)*.3,c=torch.zeros(24)).items()}
cl=lambda x:x.clamp(-1,1)
def fwd(P,C=C,L=L,M=M,q=True):
    last=C.gather(1,(L-1)[:,None])[:,0]
    K,Q,Vv,R=[cl(P[k]) for k in'KQVR']
    k=torch.cat([K[C],pos[None,:,None].expand(len(C),S,1)],2)
    D=(Q[last][:,None]-k).abs().sum(2)
    a=torch.exp(-2.5*D)*M
    x=(a[:,:,None]*Vv[C]).sum(1)
    u=torch.cat([x,R[last]],1)
    z=u@cl(P['W1']).T+P['b']
    y=torch.relu(z)/2
    return y@cl(P['W2']).T+P['c'],x,z,y,a
opt=torch.optim.Adam(P.values(),lr=.01)
NS=45000
for st in range(NS):
    for g in opt.param_groups:g['lr']=.012*(1-st/NS)+1e-4
    lo,x,z,y,a=fwd(P)
    t=lo.gather(1,T[:,None]);o=lo.scatter(1,T[:,None],-99);gap=(t[:,0]-o.max(1)[0])
    loss=torch.nn.functional.cross_entropy(lo*6,T)+ .6*torch.relu(.5-gap).mean()+.3*torch.relu(.4-gap).max()+ torch.relu(x.abs()-1).sum(1).mean()+torch.relu(y-1).sum(1).mean()*1+torch.relu(lo.abs()-2.5).mean()
    opt.zero_grad();loss.backward();opt.step()
    with torch.no_grad():
        for k in P:
            if k not in('c','b'):P[k].clamp_(-1,1)
lo,x,z,y,a=fwd(P);acc=(lo.argmax(1)==T).float().mean().item()
t=lo.gather(1,T[:,None]);o=lo.scatter(1,T[:,None],-99);gap=(t[:,0]-o.max(1)[0])
print(seed,'acc',round(acc,4),'gapmin',round(gap.min().item(),3),'xmax',round(x.abs().max().item(),2),'zmax',round(z.max().item(),2),'ymax',round(y.max().item(),2),'lo',round(lo.min().item(),2),round(lo.max().item(),2),flush=True)
json.dump({k:v.detach().tolist() for k,v in P.items()}|{'acc':acc,'gap':gap.min().item()},open(f'am/m{seed}.json','w'))
