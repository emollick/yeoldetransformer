"""Neighbouring shots whose cameras are nearly the same at the cut. Either that is one move over two shots, then `apart` must be 0 (06g and 06g2), or it is a cut to nearly the same picture, which looks like a jump.
   EX_NODE=node python seams.py"""
import numpy as np,shotlib as SL
if __name__=='__main__':
    S=SL.Shots()
    for a,b in zip(S.L,S.L[1:]):
        if a.get('field') or b.get('field'):continue
        t=b['t0'];n=lambda q,u:S.kin(q,u)['nodes'] if q.get('follow') else None
        A,B=S.cam(a,t-1e-3,n(a,t-1e-3)),S.cam(b,t,n(b,t));A0,B1=S.cam(a,t-1/24,n(a,t-1/24)),S.cam(b,t+1/24,n(b,t+1/24))
        d=float(np.linalg.norm(A.p-B.p));g=float(np.degrees(np.arccos(np.clip(A.f@B.f,-1,1))))
        if d<.6 and g<25:print(a['id'].ljust(6),b['id'].ljust(6),f'{t:7.2f}  apart {d:.3f} m, {g:5.2f} degrees, lens x {B.k/A.k:.3f}, metres a picture {np.linalg.norm(A.p-A0.p):.4f} before and {np.linalg.norm(B1.p-B.p):.4f} after')
    S.K.p.kill()
