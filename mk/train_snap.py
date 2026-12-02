# the training of candidate 11, run again with snapshots (same seed, same code), then the second training with the real cord geometry
import sys,json,math,torch,time,copy
sys.argv=['x','11'];seed=11
src=open('/home/user/w/am/train.py').read();a,b=src.split("opt=torch.optim")
ns={};exec(a,globals())
import numpy as np
def want(st):  # dense early, sparse late
    return st<60 or (st<600 and st%10==0) or (st<6000 and st%50==0) or st%250==0
SN=dict(step=[],loss=[],acc=[],gap=[],K=[],Q=[],V=[],R=[],W1=[],b=[],W2=[],c=[],phase=[])
def snap(phase,st,lo):
    t=lo.gather(1,T[:,None]);o=lo.scatter(1,T[:,None],-99);gap=(t[:,0]-o.max(1)[0]);ok=(lo.argmax(1)==T)
    SN['step'].append(st);SN['phase'].append(phase);SN['loss'].append(float(torch.nn.functional.cross_entropy(lo*6,T)));SN['acc'].append(float(ok.float().mean()));SN['gap'].append(float(gap.min()))
    for k in P:SN[k].append(np.round(P[k].detach().numpy().astype(float),4))
opt=torch.optim.Adam(P.values(),lr=.01);NS=45000;t0=time.time()
for st in range(NS):
    for g in opt.param_groups:g['lr']=.012*(1-st/NS)+1e-4
    lo,x,z,y,a_=fwd(P)
    if want(st):snap(1,st,lo.detach())
    t=lo.gather(1,T[:,None]);o=lo.scatter(1,T[:,None],-99);gap=(t[:,0]-o.max(1)[0])
    loss=torch.nn.functional.cross_entropy(lo*6,T)+ .6*torch.relu(.5-gap).mean()+.3*torch.relu(.4-gap).max()+ torch.relu(x.abs()-1).sum(1).mean()+torch.relu(y-1).sum(1).mean()*1+torch.relu(lo.abs()-2.5).mean()
    opt.zero_grad();loss.backward();opt.step()
    with torch.no_grad():
        for k in P:
            if k not in('c','b'):P[k].clamp_(-1,1)
    if st%3000==0:print(st,round(time.time()-t0),float(loss),flush=True)
lo,x,z,y,a_=fwd(P);snap(1,NS,lo.detach());print('phase 1 acc',SN['acc'][-1],SN['gap'][-1],flush=True)
m=json.load(open('/home/user/w/am/m11.json'));print('diff from m11',max(float((P[k]-torch.tensor(m[k])).abs().max()) for k in P))
fsrc=open('/home/user/w/am/ft.py').read();fs=fsrc[fsrc.index("RHO=.018"):fsrc.index('b="opt=torch')]
exec(fs,globals())
opt=torch.optim.Adam(P.values(),lr=.01);N2=20000
for st in range(N2):
    for g in opt.param_groups:g['lr']=.004*(1-st/N2)+1e-4
    lo,x,z,y,a_=fwd(P)
    if st%100==0:snap(2,NS+st,lo.detach())
    t=lo.gather(1,T[:,None]);o=lo.scatter(1,T[:,None],-99);gap=(t[:,0]-o.max(1)[0])
    loss=torch.nn.functional.cross_entropy(lo*6,T)+ .6*torch.relu(.5-gap).mean()+.3*torch.relu(.4-gap).max()+ 3*torch.relu(x.abs()-.95).sum(1).mean()+.5*torch.relu(x.abs()-.95).max()+2*torch.relu(y-.95).sum(1).mean()+.5*torch.relu(y-.95).max()+torch.relu(lo.abs()-2.4).mean()+.3*torch.relu(lo.abs()-2.6).max()
    loss=loss+.3*transient(P);opt.zero_grad();loss.backward();opt.step()
    with torch.no_grad():
        for k in P:
            if k not in('c','b'):P[k].clamp_(-1,1)
    if st%3000==0:print('ft',st,round(time.time()-t0),float(loss),flush=True)
lo,x,z,y,a_=fwd(P);snap(2,NS+N2,lo.detach());print('phase 2 acc',SN['acc'][-1],SN['gap'][-1],flush=True)
m=json.load(open('/home/user/w/am/model.json'));print('diff from model.json',max(float((P[k]-torch.tensor(m[k])).abs().max()) for k in P))
np.savez_compressed('/home/user/w/mk/train_snap.npz',**{k:np.array(v) for k,v in SN.items()});print('saved',len(SN['step']))
