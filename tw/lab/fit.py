# polynomial fit of the cord take-up F(w,u)=takeup(w,.04u,r,h0)/.08 , F = G0(dv)+ S*G1(dv)+ S^2*G2(dv), dv=w*.04u, S=(w*r*(1-cp))^2
import numpy as np, math
RHO=.018
def fall(h,dx):
    X=2*RHO+dx;d=np.hypot(X,h);t=np.sqrt(d*d-4*RHO*RHO);return t-2*RHO*(np.arctan2(X,h)-np.arcsin(2*RHO/d))
def take(w,s,r,h0):
    sp=np.clip(s/r,-.97,.97);cp=np.sqrt(1-sp*sp);dv=w*r*sp;dh=w*r*(cp-1)
    return fall(h0+dv,dh)+fall(h0+dv,-dh)-2*fall(h0,0)
for name,r,h0,umax in(("wall1",.09,.12,1.6),("wall2",.085,.09,1.12)):
    w=np.linspace(-1,1,61);u=np.linspace(-umax,umax,121)
    W,U=np.meshgrid(w,u);s=.04*U;sp=s/r;cp=np.sqrt(1-sp*sp);dv=W*s;S=(W*r*(1-cp))**2
    F=take(W,s,r,h0)/.08
    a=dv/.04;b=S/1e-4
    for (n0,n1,n2) in((5,2,0),(6,3,1),(7,4,2)):
        cols=[a**k for k in range(1,n0+1)]+[b*a**k for k in range(n1+1)]+[b*b*a**k for k in range(n2+1)]
        A=np.stack([c.ravel() for c in cols],1);c,res,rk,sv=np.linalg.lstsq(A,F.ravel(),rcond=None)
        e=np.abs(A@c-F.ravel()).max();print(name,(n0,n1,n2),'max err units %.2e'%e,'mm %.4f'%(e*80),np.round(c,6).tolist())
    print(name,'linear err',np.abs(W*U-F).max(),'F range',F.min(),F.max())
