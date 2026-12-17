// labels.js: names for the parts in the picture. Each is a small plate with a thin line to its part. They are seen only while the camera is not on its way; where there is no room, the less important ones stay away.
const NS='http://www.w3.org/2000/svg',cl=(x,a,b)=>x<a?a:x>b?Math.max(a,b):x,f=q=>q[0].toFixed(1)+' '+q[1].toFixed(1);
const path=(c,g)=>{const e=document.createElementNS(NS,'path');e.setAttribute('class',c);g.appendChild(e);return e};
export class Labels{
  // box: the element for the plates; over: the drawing above the picture; px: a point of the hall -> place on the screen, or null
  constructor({box,over,px}){this.box=box;this.px=px;const g=this.g=document.createElementNS(NS,'g');g.setAttribute('class','lbs');over.appendChild(g);
    this.P={a0:path('a0',g),a1:path('a1',g),da:path('da',g),r0:path('r0',g),r1:path('r1',g),hd:path('hd',g),dt:path('dt',g),dr:path('dr',g)};this.el=new Map();this.at=new Map();this.on=false;this.src=null}
  /* src: {n:[{k: key, t: text, p: point, d: [x,y] from the point to the plate in pixels, w: weight, red, min}], l:[{p:[points], c:'' | 'dash' | 'red'}], o:[{p: point, r: pixels, red}], a:{p,q,bend}}
     w: the heavier ones are placed first; must: is shown even where it covers another; big: not on a phone */
  frame(src,A,calm,small,keep=[]){
    const on=!!(src&&calm);if(on!==this.on){this.on=on;this.box.classList.toggle('on',on);this.g.classList.toggle('on',on)}
    if(!on){if(!src&&this.src)this.at.clear();this.src=src;return}
    if(this.src===null)this.at.clear();this.src=src;
    const N=(src.n||[]).filter(n=>!(small&&n.big)).map(n=>({n,a:this.px(n.p)})).filter(e=>e.a&&e.a[0]>A.l-2&&e.a[0]<A.r+2&&e.a[1]>A.t-2&&e.a[1]<A.b+2).sort((a,b)=>(b.n.w||0)-(a.n.w||0));
    const used=new Set(),B=keep.slice(),D={a1:'',da:'',r1:'',dt:'',dr:'',hd:''},pts=N.map(e=>e.a),ring=(q,r)=>`M${(q[0]-r).toFixed(1)} ${q[1].toFixed(1)}a${r} ${r} 0 1 0 ${2*r} 0a${r} ${r} 0 1 0 ${-2*r} 0z`;
    for(const l of src.l||[]){const q=l.p.map(p=>this.px(p));if(q.some(e=>!e))continue;const d='M'+q.map(f).join('L');if(l.c==='red')D.r1+=d;else if(l.c==='dash')D.da+=d;else D.a1+=d}
    let arc=null;if(src.a){const a=this.px(src.a.p),b=this.px(src.a.q);if(a&&b){const mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2,h=Math.hypot(b[0]-a[0],b[1]-a[1])||1,s=(src.a.bend||0)*h,c=[mx-(b[1]-a[1])/h*s,my+(b[0]-a[0])/h*s];arc=[a,c,b];
        const g=src.a.gap??9,t=Math.atan2(b[1]-c[1],b[0]-c[0]),e=[b[0]-Math.cos(t)*g,b[1]-Math.sin(t)*g],o=Math.atan2(c[1]-a[1],c[0]-a[0]),s0=[a[0]+Math.cos(o)*g,a[1]+Math.sin(o)*g],tip=w=>[e[0]-12*Math.cos(t+w),e[1]-12*Math.sin(t+w)];
        D.r1+=`M${f(s0)}Q${f(c)} ${f([e[0]-9*Math.cos(t),e[1]-9*Math.sin(t)])}`;D.hd=`M${f(e)}L${f(tip(.42))}L${f(tip(-.42))}Z`}}
    for(const o of src.o||[]){const q=this.px(o.p);if(q)D[o.red?'r1':'a1']+=ring(q,o.r||8)}
    for(const {n,a} of N){let e=this.el.get(n.k);if(!e){e=document.createElement('div');e.className='lab';this.box.appendChild(e);this.el.set(n.k,e)}
      if(e._t!==n.t||e._s!==small){e._t=n.t;e._s=small;e.className='lab'+(n.red?' red':'');e.innerHTML=n.t;e.hidden=false;e._w=e.offsetWidth;e._h=e.offsetHeight;e._on=true}
      const w=e._w,h=e._h,[dx,dy]=n.d||[0,-30],k=small?.72:1,far=Math.max(18,Math.hypot(dx,dy));
      const place=i=>{const z=k*(i<8?1:1.8),v=[[dx,dy],[dx,-dy],[-dx,dy],[-dx,-dy],[0,-far],[far,0],[-far,0],[0,far]][i%8],X=v[0]*z,Y=v[1]*z,s=Math.abs(v[0])<8?0:Math.sign(v[0]);return [s>0?a[0]+X:s<0?a[0]+X-w:a[0]-w/2,s?a[1]+Y-h/2:Y<0?a[1]+Y-h:a[1]+Y]};
      const free=([x,y],g=4)=>x>=A.l+3&&x+w<=A.r-3&&y>=A.t+3&&y+h<=A.b-3&&B.every(r=>x>r[0]+r[2]+g||x+w<r[0]-g||y>r[1]+r[3]+g||y+h<r[1]-g)&&pts.every(q=>q===a||q[0]<x-5||q[0]>x+w+5||q[1]<y-5||q[1]>y+h+5)&&(!arc||![.15,.3,.45,.6,.75,.9].some(t=>{const u=1-t,X=u*u*arc[0][0]+2*u*t*arc[1][0]+t*t*arc[2][0],Y=u*u*arc[0][1]+2*u*t*arc[1][1]+t*t*arc[2][1];return X>x-4&&X<x+w+4&&Y>y-4&&Y<y+h+4}));
      let i=this.at.get(n.k),o=i!=null&&i>=0?place(i):null;if(!o||!free(o,1)){o=null;for(let j=0;j<16;j++){const c=place(j);if(free(c)){o=c;i=j;break}}if(!o&&n.must){const c=place(0);o=[cl(c[0],A.l+3,A.r-w-3),cl(c[1],A.t+3,A.b-h-3)];i=-1}}
      if(!o){if(e._on){e._on=false;e.hidden=true}this.at.delete(n.k);used.add(n.k);continue}
      this.at.set(n.k,i);used.add(n.k);if(!e._on){e._on=true;e.hidden=false}
      const x=Math.round(o[0]),y=Math.round(o[1]);if(e._x!==x||e._y!==y){e._x=x;e._y=y;e.style.transform=`translate(${x}px,${y}px)`}B.push([x,y,w,h]);
      if(!n.bare){const side=a[0]<x?x:a[0]>x+w?x+w:null,q=side!=null?[side,cl(a[1],y+5,y+h-5)]:[cl(a[0],x+6,x+w-6),a[1]<y?y:y+h],r=n.r||0,L=Math.hypot(q[0]-a[0],q[1]-a[1])||1;if(L>r+2){const s=[a[0]+(q[0]-a[0])*r/L,a[1]+(q[1]-a[1])*r/L];D[n.red?'r1':'a1']+=`M${f(s)}L${f(q)}`}
        if(!r)D[n.red?'dr':'dt']+=ring(a,3)}}
    for(const [k,e] of this.el)if(!used.has(k)&&e._on){e._on=false;e.hidden=true;this.at.delete(k)}
    D.a0=D.a1+D.da;D.r0=D.r1;for(const k in this.P){const e=this.P[k];if(e._d!==D[k]){e._d=D[k];e.setAttribute('d',D[k]||'')}}}
  // sizes are measured again (other fonts, another width of the window)
  fresh(){for(const e of this.el.values())e._t=null;this.at.clear()}
}
