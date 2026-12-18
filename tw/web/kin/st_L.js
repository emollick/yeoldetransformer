// st_L.js: motion of the cutting carriages. S.cut = {x:[3] places of the carriages, c:[3] the column each stands over, q:[3] how far the lifting bar has let the feelers down 0..1,
// l:[[first row, second row],[..],[..]] lift of the cutters 0..1, spin: turns of the rope sheaves in radians, ram:[24] stroke of the stacks 0..1, flip:[24] their half turn in radians, cas:[,B,C] stroke of the trays 0..1, heap 0 (none) .. .9 (all is cut), bare: the stacks are not there}
import {BANK,CR,SX,HU,CUT,GA,X0,XR,RAM,RACK,CAS,gy,gz,colX,qx,qy,qz,qm,clamp,ss} from './W_geo.js';
const PI=Math.PI,TAU=2*PI,{sin,cos,asin}=Math,[RY,RZ]=CR.ro,BE=CR.be,nv=[-sin(GA),cos(GA)],sv=[cos(GA),sin(GA)];
const cars=CR.cars.map(C=>{const B=BANK[C.bank];return {...C,B,y0:gy(B.g0),z0:gz(B.g0),er:(B.rows-1)*.105+.075,zr:(B.rows-1)*.06,rows:B.rows,g:C.gangs.map((g,q)=>({...g,q,lane:[...Array(g.n).keys()].map(k=>g.x0+g.dx*k)}))}});
export const carX=(k,c)=>BANK[k].x(c);
// height of the little wheel's middle over the tread for a screw standing at p
export const toeZ=p=>CR.toe[1]+HU*p;
// lowest point of cutter r of carriage k, when its feeler stands on a screw at p
export const tipZ=(k,q,p)=>cars[k].z0+cars[k].tip+cars[k].g[q].sg*CUT*p;
export const dropOf=(q,r)=>ss(0,1,(q*.0785-.004-.0055*r)/.0075);
const P=[0,0,0],W1=[[0,0,0],[0,0,0]],W2=[[0,0,0],[0,0,0]];
export function place(S,o){
  const K=S.cut,p=S.p;
  cars.forEach((C,k)=>{
    const X=K.x[k],c=K.c[k],I='L.'+C.id+'.',y0=C.y0,z0=C.z0;
    o.node(I+'car',[X,y0,z0]);
    const sl=K.q[k]*.0785;o.node(I+'lb',[X,y0+sv[0]*sl,z0+sv[1]*sl]);
    const roll=-(X-CR.park)/.016;for(let i=0;i<4;i++){const b=i>1,s=i&1?1:-1;o.node(I+'w.'+i,[X+s*.100,y0+(b?C.er:CR.rail),z0+(b?C.zr+.0525:.026)],s>0?qm([0,0,0,1],qx(roll)):qm(qz(PI),qx(-roll)))}
    const spin=K.spin,gr=.0115;
    C.g.forEach((g,q)=>{
      const lift=K.l[k][q]*(q===0&&C.g.length>1?CR.up2:CR.lift),yp=y0+g.yp,zp=z0+C.zp+lift;o.node(I+'pv.'+q,[X,yp,zp]);
      for(let i=0;i<g.n;i++){
        const r=g.r0+i,x=X+g.lane[i],on=dropOf(K.q[k],r),v=c==null?CR.up:clamp(p[C.B.par(c,r)],-1.12,1.12),t=v+(CR.up-v)*(1-on);
        // feeler
        const th=asin(clamp((CR.toe[1]+HU*t-RZ)/CR.rt,-.99,.99))-CR.f0,ya=y0+.105*r+RY,za=z0+.06*r+RZ,s=sin(th),co=cos(th);
        o.node(I+'ro.'+r,[X,ya,za],qx(th));
        W1[0][0]=x;W1[0][1]=ya+(nv[0]*co-nv[1]*s)*g.b;W1[0][2]=za+(nv[0]*s+nv[1]*co)*g.b;
        // standing lever
        const al=asin(clamp(g.b*s/g.e,-.95,.95)),a=BE+al,yi=y0+g.idy,zi=z0+CR.idz;o.node(I+'id.'+r,[x,yi,zi],qx(al));
        W1[1][0]=x;W1[1][1]=yi-sin(a)*g.e;W1[1][2]=zi+cos(a)*g.e;W2[0][0]=x;W2[0][1]=W1[1][1];W2[0][2]=W1[1][2];
        // bell crank and cutter
        const ps=asin(clamp(CUT*t/CR.s,-.95,.95));o.node(I+'bc.'+r,[x,yp,zp],qx(ps));W2[1][0]=x;W2[1][1]=yp-sin(ps)*g.L1;W2[1][2]=zp+cos(ps)*g.L1;
        o.cord(I+'a.'+r,W1,.0021,'steel');o.cord(I+'b.'+r,W2,.0021,'steel');
        const dir=((g.n-1-i)&1)?1:-1,tu=dir*spin*12/12*g.Ti/g.T*-1,zt=z0+C.tip+g.sg*CUT*t+lift;
        o.node(I+'q.'+r,[x,y0+g.yq,zt],qz(tu));o.node(I+'g.'+r,[x,y0+g.yq,z0+C.zb+.0290],qz(tu+(i&1?PI/g.T:0)));
      }
      o.node(I+'gi.'+q,[X+CR.dx,y0+g.yq,z0+C.zb+.0290],qz(-spin+PI/g.Ti*((g.n&1)?1:0)));
    });
    // rope: along the front rail, up over the sheave of the carriage
    const ys=y0+CR.rope[0],zr=z0+CR.rope[1],xs=X+CR.dx,zs=z0+C.zb+CR.dz,xa=CR.park-.13,xb=XR+.052,R=CR.rs,rg=.0085,ze=zr-.030;
    o.node(I+'dr',[xs,ys,zs],qy(spin));o.node(I+'s.0',[xa,ys,ze],qy(spin*.8));o.node(I+'s.1',[xb,ys,ze],qy(spin*.8));
    o.node(I+'gr.0',[xs-.0285,ys,zr+.0098],qy(-spin*2.6));o.node(I+'gr.1',[xs+.0285,ys,zr+.0098],qy(-spin*2.6));
    const L=[];for(let i=0;i<=6;i++){const a=PI-i*PI/12;L.push([xa+.029*cos(a),ys,ze+.029*sin(a)])}
    for(let i=0;i<=4;i++){const a=-PI/2+i*PI/2/4;L.push([xs-.0285+rg*cos(a),ys,zr+.0098+rg*sin(a)])}
    for(let i=0;i<=8;i++){const a=PI-i*PI/8;L.push([xs+R*cos(a),ys,zs+R*sin(a)])}
    for(let i=0;i<=4;i++){const a=PI+i*PI/2/4;L.push([xs+.0285+rg*cos(a),ys,zr+.0098+rg*sin(a)])}
    for(let i=0;i<=6;i++){const a=PI/2-i*PI/12;L.push([xb+.029*cos(a),ys,ze+.029*sin(a)])}
    o.cord(I+'rope',L,.0040,'cream');
  });
  for(let v=0;v<24;v++)o.node('L.ram.'+v,[colX(v),RAM.y0-RAM.stroke*K.ram[v],K.bare?-50:RACK.z],qy(K.flip[v]));
  for(const q of[1,2])o.node('L.cas.'+q,[0,gy(BANK[q].g0)+CAS[q].y+CAS[q].dy*K.cas[q],gz(BANK[q].g0)]);
  // the filings: a ridge along the middle of the tray, which grows wider and higher while the carriages work. Before that it waits far below the hall
  const h=Math.sqrt(clamp(K.heap/.9,0,1)),w=.986*h;o.node('L.heap',[0,-9.7425*(1-w),h?.541+.004*h:-50],null,[1,w,h]); // .986: at its full width the heap ends inside the walls of the tray, not in front of them
}
