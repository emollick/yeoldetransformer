// nodesrv.mjs: one line of JSON in, one line out. Places every moving part of the machine for any moment.
//   {s:"film"|"key", c:cycle, t:tick, words:[...], T:number|[..], psi0, W1,W2, only:["A","B"]}  ->  {nodes,cords,state}
import readline from 'readline';import fs from 'fs';
const AM='file:///home/user/w/am/';
const {Machine,C,XV,takeup,gumbelCam}=await import(AM+'core.js');const {VOC,model,load,frame}=await import(AM+'frame.mjs');
export const TF=i=>Math.max(0,[1.2,1.2,1.15,1.1,1.05,1.0,.9,.8,.7,.6,.5,.35,.15][i]??0);
const M=new Machine(model(),VOC);const mods={};for(const s of 'ABCDEFG')mods[s]=(await load([s]))[0];
const cache=new Map();
function sess(o){const key=JSON.stringify([o.words||0,o.T??0,o.psi0??.4,o.W1?1:0,o.wid||0]);if(cache.has(key)&&!o.W1)return cache.get(key);
  const q=(o.words||"IS THE TEA HOT ?".split(' ')).map(x=>VOC.indexOf(x));
  const p={psi0:o.psi0??.4};if(o.T==null)p.Tfn=TF;else if(Array.isArray(o.T))p.Tfn=i=>o.T[Math.min(i,o.T.length-1)];else p.T=o.T;
  if(o.W1)p.W1=o.W1;if(o.W2)p.W2=o.W2;
  const Ps=M.session(q,p);cache.set(key,Ps);return Ps;}
const r4=x=>Array.isArray(x)?x.map(r4):typeof x==='number'?Math.round(x*1e5)/1e5:x;
readline.createInterface({input:process.stdin}).on('line',l=>{let res;try{const o=JSON.parse(l);
  if(o.cmd==='words'){res={words:sess(o).map(P=>VOC[P.choice])};}
  else if(o.cmd==='plan'){const Ps=sess(o);res={plans:Ps.map(P=>({choice:VOC[P.choice],forced:P.forced!=null,n:P.n,q:P.q,r:P.r,T:P.T,ctx:P.ctx.map(i=>VOC[i]),reads:P.reads.map(R=>({j:R.j,id:R.id==null?null:VOC[R.id],key:R.key,v:R.v,D:R.D,a:R.a,x1:R.x1}))}))};}
  else{const Ps=sess(o);const c=Math.min(o.c,Ps.length-1),P=Ps[c];const S=M.state(P,Math.min(o.t,23.9999));S.M=M;S.prevT=c?(Ps[c-1].T):P.T;if(o.ft!=null)S.wall=o.ft;
    if(o.u||o.psi!=null||o.temp!=null||o.bail!=null||o.y){ // demonstrations: drive the rods by hand (u: 8 rod positions, null = as it is; y: 12; psi: noise shaft angle; temp: temperature; bail: cam height)
      if(o.u){S.u=S.u.map((e,i)=>o.u[i]==null?e:o.u[i]);const q=M.mlp(S.u.slice(0,4),S.u.slice(4),P.W1,P.W2);S.z=q.z;S.y=q.y;S.L=q.L;S.x=S.u.slice(0,4);S.r=S.u.slice(4);}
      if(o.y){S.y=S.y.map((e,i)=>o.y[i]==null?e:o.y[i]);const L=[];for(let v=0;v<C.NV;v++){let s=0;for(let h=0;h<C.H;h++)s+=takeup((P.W2||M.m.W2)[v][h],C.U*S.y[h],C.ARM2,C.FALL2);L.push(s/(2*C.U)+M.m.c[v]);}S.L=L;}
      if(o.psi!=null)S.psi=o.psi;if(o.temp!=null)S.T=o.temp;S.g=[];S.rod=[];for(let v=0;v<C.NV;v++){const g=gumbelCam(v,S.psi);S.g.push(g);S.rod.push(.08*S.L[v]+C.GUM*S.T*g);}
      const hm=Math.max(...S.rod);if(o.bail!=null)S.bailCam=o.bail;S.bail=Math.max(S.bailCam,hm-.004);S.press=S.rod.map(r=>Math.max(0,r-S.bail));}
    const use=(o.only||'ABCDEFG'.split('')).map(s=>mods[s]).filter(Boolean);const f=frame(M,use,S);
    res={nodes:f.nodes,cords:f.cords,state:{q:S.q,r:S.r,fK:S.fK,fV:S.fV,fP:S.fP,fQ:S.fQ,fR:S.fR,dif:S.dif,D:S.D,a:S.a,x:S.x,u:S.u,z:S.z,y:S.y,L:S.L,g:S.g,rod:S.rod,T:S.T,bail:S.bail,press:S.press,choice:VOC[S.choice],read:S.read,readFrac:S.readFrac,comb:S.comb,h:S.h,slots:P.ctx.map((id,j)=>[j,VOC[id],S.slotAngle(j)]),turn:S.turn,chain:S.chain,phase:S.phase,arrive:S.arrive,psi:S.psi,s0:S.s0,gd:S.gd}};}
  }catch(e){res={error:String(e&&e.stack||e)};}
  process.stdout.write(JSON.stringify(res)+'\n');});
