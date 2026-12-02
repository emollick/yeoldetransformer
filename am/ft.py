import sys
src=open('am/train.py').read()   # run from the folder that holds am/
a,b=src.split("opt=torch.optim")
exec(a)
import json
m0=json.load(open(f'am/m{seed}.json'));
for k in P:P[k].data=torch.tensor(m0[k])
RHO=.018
def fall(h,dx):
    X=2*RHO+dx;d=torch.sqrt(X*X+h*h);t=torch.sqrt(d*d-4*RHO*RHO);return t-2*RHO*(torch.atan2(X,h)-torch.asin(2*RHO/d))
def take(w,s,r,h0):
    sp=(s/r).clamp(-.97,.97);cp=torch.sqrt(1-sp*sp);dv=w*s;dh=w*r*(cp-1)
    z=torch.zeros_like(dh);f0=fall(h0*torch.ones_like(dh),z);return fall(h0+dv,dh)+fall(h0+dv,-dh)-2*f0
def fwd(P):
    last=C.gather(1,(L-1)[:,None])[:,0];K,Q,Vv,R=[cl(P[k]) for k in'KQVR']
    k=torch.cat([K[C],pos[None,:,None].expand(len(C),S,1)],2);D=(Q[last][:,None]-k).abs().sum(2)
    a=torch.exp(-2.5*D)*M;x=(a[:,:,None]*Vv[C]).sum(1);u=torch.cat([x,R[last]],1)
    z=take(cl(P['W1'])[None],(.04*u)[:,None,:],.09,.12).sum(2)/.08
    y=(torch.relu(z+P['b'])/2).clamp(max=1.1)
    l=take(cl(P['W2'])[None],(.04*y)[:,None,:],.085,.09).sum(2)/.08+P['c']
    return l,x,z,y,a
def transient(P):
    u=torch.zeros(2,8);u[:,4:]=-1.;u[1,:4]=.5
    z=take(cl(P['W1'])[None],(.04*u)[:,None,:],.09,.12).sum(2)/.08;y=(torch.relu(z+P['b'])/2)
    l=take(cl(P['W2'])[None],(.04*y.clamp(max=1.1))[:,None,:],.085,.09).sum(2)/.08+P['c'];return torch.relu(y-1).sum()+torch.relu(l.abs()-2.6).sum()*.2
b="opt=torch.optim"+b
b=b.replace("NS=45000","NS=20000").replace(".012*(1-st/NS)",".004*(1-st/NS)").replace("torch.relu(x.abs()-1).sum(1).mean()","3*torch.relu(x.abs()-.95).sum(1).mean()+.5*torch.relu(x.abs()-.95).max()").replace("torch.relu(y-1).sum(1).mean()*1","2*torch.relu(y-.95).sum(1).mean()+.5*torch.relu(y-.95).max()").replace("torch.relu(lo.abs()-2.5).mean()","torch.relu(lo.abs()-2.4).mean()+.3*torch.relu(lo.abs()-2.6).max()").replace("am/m{seed}","am/f{seed}")
b=b.replace("opt.zero_grad()","loss=loss+.3*transient(P);opt.zero_grad()")
exec(b)
