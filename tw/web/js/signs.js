// signs.js: lettering that changes while the works run: the cards on the desk, the long sign above the rods, the sheet of the loss recorder. Drawn on canvases that lie on the modelled surfaces.
import * as THREE from 'three';
import {DESK,FLAP,SIGN,REC,WORDS,onDesk,local,qx,qz,qm} from '../kin/W_geo.js';
const OLD=(w,px)=>`${w} ${px}px "AM Old Standard","Old Standard TT",Georgia,serif`,FELL=px=>`400 ${px}px "AM Fell",Georgia,serif`;
function sheet(W,w,h,ppm,mat,order,aniso){ // a canvas of w x h metres
  const c=document.createElement('canvas');c.width=Math.round(w*ppm);c.height=Math.round(h*ppm);const g=c.getContext('2d'),t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=aniso;t.minFilter=THREE.LinearMipmapLinearFilter;t.generateMipmaps=true;
  const o=W.addTex([[-w/2,-h/2,0],[w/2,-h/2,0],[w/2,h/2,0],[-w/2,h/2,0]],t,mat,order);return {c,g,t,o,w,h,ppm}}
const spaced=(g,px)=>{if('letterSpacing' in g)g.letterSpacing=px+'px'};
export class Signs{
  constructor(W,aniso=8){
    this.cards=[0,1,2].map(()=>{const s=sheet(W,DESK.w-.004,DESK.h-.004,1000,'W.paper',0,aniso);s.key='';return s});
    this.sign=sheet(W,SIGN.x1-SIGN.x0+.01,SIGN.z1-SIGN.z0+.01,700,'W.paper',0,aniso);this.sign.o.place([(SIGN.x0+SIGN.x1)/2,SIGN.y+.018,(SIGN.z0+SIGN.z1)/2],qx(Math.PI/2));
    const w=REC.px1-REC.px0,h=REC.pz1-REC.pz0;this.chart=sheet(W,w,h,900,'W.paper',0,aniso);
    const q=qz(REC.yaw),r=qx(Math.PI/2);this.chart.o.place(local(REC,0,.0006,(REC.pz0+REC.pz1)/2),[q[3]*r[0],q[2]*r[0],q[2]*r[3],q[3]*r[3]]);
    this.qd=qx(DESK.tilt);this.xmax=0;this.say='';this.show(true);this.setChart(1200);this.setSign(null)}
  show(on){for(const s of[...this.cards,this.sign,this.chart])s.o.visible=on}
  redraw(){this.say='';this.setSign(this.last);const x=this.xmax;this.xmax=0;this.setChart(x);for(const s of this.cards){const a=s.args;if(a){s.key='';this.setCard(this.cards.indexOf(s),...a)}}} // once the lettering has arrived
  /* a card: the beginning of a sentence, and the word that comes next where the flap lies. no: number of the card */
  setCard(i,ctx,next,no,of=489){const s=this.cards[i],k=ctx.join()+'>'+next+'#'+no+'/'+of;if(s.key===k)return;s.key=k;s.args=[ctx,next,no,of];const {g,c,ppm}=s,W=c.width,H=c.height,X=u=>(u+DESK.w/2-.002)*ppm,Y=v=>(DESK.h/2-.002-v)*ppm;
    g.fillStyle='#f5eedd';g.fillRect(0,0,W,H);g.strokeStyle='#8a7750';g.lineWidth=2;g.strokeRect(26,20,W-52,H-40);g.lineWidth=1;g.strokeRect(33,27,W-66,H-54);
    const u0=FLAP.u0,u1=FLAP.u1;g.fillStyle='#e9dfc4';g.fillRect(X(u0),Y(FLAP.v1),(u1-u0)*ppm,(FLAP.v1-FLAP.v0)*ppm);g.strokeRect(X(u0),Y(FLAP.v1),(u1-u0)*ppm,(FLAP.v1-FLAP.v0)*ppm);
    g.fillStyle='#3d3117';g.textBaseline='alphabetic';g.textAlign='left';g.font=OLD('italic 400',30);spaced(g,0);g.fillText('A sentence begins',X(-.65),Y(.125));g.fillText('next word',X(u0),Y(FLAP.v1+.018));g.textAlign='right';if(no!=null)g.fillText(`card ${no} of ${of}`,X(u1),Y(-.142));
    const words=ctx.map(w=>WORDS[w]),max=(u0-.03+.65)*ppm;let px=96,lines;g.textAlign='left';g.fillStyle='#17130d';
    for(;px>30;px-=3){g.font=OLD(700,px);spaced(g,px*.035);const sp=px*.34;lines=[[]];let x=0;for(const w of words){const l=g.measureText(w).width;if(x&&x+l>max){lines.push([]);x=0}lines[lines.length-1].push([w,x]);x+=l+sp}if(lines.length<=(px>64?2:3)&&lines.every(L=>{const[w,x]=L[L.length-1];return x+g.measureText(w).width<=max})&&!(px>50&&lines.some((L,i)=>i&&L[0][0].length===1)))break}
    const lh=px*1.22,y0=Y(-.012)-(lines.length-1)*lh/2+px*.34;lines.forEach((L,r)=>L.forEach(([w,x])=>g.fillText(w,X(-.65)+x,y0+r*lh)));
    const n=WORDS[next];g.textAlign='center';let q=n.length===1?150:104;do{g.font=OLD(700,q);q-=3}while(g.measureText(n).width>(u1-u0-.03)*ppm);g.fillText(n,X((u0+u1)/2),Y(0)+q*.34);spaced(g,0);s.t.needsUpdate=true}
  // where card i lies: place on the desk of the modelled card under it
  putCard(i,c,on=true){const o=this.cards[i].o;if(o.visible!==on){o.visible=on;this.changed=true}if(!on)return;const r=c.r||0,d=DESK.t+.0007;o.place(onDesk(c.u,(c.v||0)-Math.sin(r)*d,c.h+Math.cos(r)*d),r?qm(this.qd,qx(r)):this.qd)}
  /* the long sign: null = the name of the works; {q:[ids],a:[ids],ok} = a question and the answer the numbers give at this moment */
  setSign(m){this.last=m;const k=m?m.q.join()+'|'+m.a.join()+'|'+m.ok:'-';if(k===this.say)return;this.say=k;const {g,c,t}=this.sign,W=c.width,H=c.height;g.fillStyle='#17140f';g.fillRect(0,0,W,H);g.textBaseline='middle';
    if(!m){g.fillStyle='#e7d9ac';g.textAlign='center';g.font=FELL(112);spaced(g,10);g.fillText('THE TRAINING WORKS',W/2,H/2+6);spaced(g,0)}
    else{const L=[...m.q.map(w=>[WORDS[w],0]),null,...m.a.map(w=>[WORDS[w],1])];let px=88,ws,tot;do{g.font=OLD(700,px);spaced(g,px*.03);ws=L.map(e=>e?Math.max(px*.62,g.measureText(e[0]).width)+px*.44:px*.7);tot=ws.reduce((a,b)=>a+b+px*.12,0);px-=2}while(tot>W-50&&px>30);px+=2;let x=(W-tot)/2;g.textAlign='center';const h=px*1.45;
      L.forEach((e,i)=>{const w=ws[i];if(e){g.fillStyle=e[1]?'#f4ecd8':'#b9ac8c';const y=(H-h)/2;g.beginPath();g.roundRect?g.roundRect(x,y,w,h,px*.1):g.rect(x,y,w,h);g.fill();g.fillStyle='#17130d';g.fillText(e[0],x+w/2,H/2+px*.06)}x+=w+px*.12});spaced(g,0)}
    t.needsUpdate=true}
  /* the recorder's sheet. Across: nudges, the first ones with more room than the later ones. Upwards: the loss, and on the right edge the perplexity that belongs to it */
  static XR=.93; // the sheet's last nudge stands here, short of the right edge: the numbers of the perplexity are there, and the rail of the pen would hide them
  xOf(k){return Signs.XR*Math.min(1,Math.log1p(Math.max(0,k)/12)/Math.log1p(this.xmax/12))}
  static zOf(l){return Math.max(0,Math.min(1,(l-REC.l0)/(REC.l1-REC.l0)))}
  // notes: what the model answered at some moments, written beside the curve. [{k,l,head,say,ok}]
  setNotes(n){this.notes=n;const x=this.xmax;this.xmax=0;this.setChart(x)}
  setChart(x){if(x===this.xmax)return;this.xmax=x;const {g,c,t}=this.chart,W=c.width,H=c.height,R=W*Signs.XR-24,X=k=>W*this.xOf(k),Y=l=>H*(1-Signs.zOf(l)),line=(x0,y0,x1,y1)=>{g.beginPath();g.moveTo(x0,y0);g.lineTo(x1,y1);g.stroke()},n0=v=>v.toLocaleString('en-US'),put=(t,x,y,b)=>{g.lineWidth=b;g.lineJoin='round';g.strokeStyle=g.fillStyle;g.strokeText(t,x,y);g.fillText(t,x,y)}; // the thin strokes of the letters would be lost at a distance, so they are drawn a little heavier
    g.fillStyle='#f3ead3';g.fillRect(0,0,W,H);g.strokeStyle='#d3bf90';
    for(let i=0;i<=50;i++){g.globalAlpha=i%5?.38:1;g.lineWidth=i%10?1:1.6;line(0,Y(i/10),W,Y(i/10))}
    for(let d=1;d<x;d*=10)for(let i=1;i<10;i++){const k=i*d;if(k>x)break;g.globalAlpha=i===1||i===3?1:.38;g.lineWidth=i===1?1.6:1;line(X(k),0,X(k),Y(0))}
    g.globalAlpha=1;g.strokeStyle='#5a4a28';g.lineWidth=2.5;line(0,Y(0),W,Y(0));
    // a model that picks blindly from all 24 words
    const yb=Y(Math.log(24));g.setLineDash([16,12]);g.lineWidth=2.5;g.strokeStyle='#8a2a1e';line(0,yb,W-74,yb);g.setLineDash([]);g.fillStyle='#8a2a1e';g.font=OLD('italic 400',37);g.textAlign='right';g.textBaseline='bottom';put('a blind pick from all 24 words',R,yb-5,1.1);const wb=g.measureText('a blind pick from all 24 words').width;
    g.fillStyle='#1d160a';g.font=OLD(700,40);g.textAlign='left';for(let i=1;i<5;i++)put(i,12,Y(i)-2,1);
    g.textAlign='right';for(const p of[1,2,5,10,24,50]){const y=Y(Math.log(p));put(p,W-14,y-2,1);g.lineWidth=2.5;g.strokeStyle='#5a4a28';line(W-58,y,W,y)} // all other writing ends at R, so that at the end of the training the rail stands between it and these numbers
    g.font=OLD('italic 400',48);g.textBaseline='top';g.textAlign='right';put('nudges',R,Y(0)+3,1.3);const xn=R-g.measureText('nudges').width-24;put('perplexity',R,6,1.3);g.textAlign='left';put('loss',58,6,1.3);
    g.font=OLD(700,40);g.textAlign='center';for(const k of[1,3,10,30,100,300,1000,3000])if(k<x&&X(k)+g.measureText(n0(k)).width/2<xn)put(n0(k),X(k),Y(0)+9,1);
    // the notes stand to the right of their point, a long one in two lines if need be, or to the left of it: at the first height that is free. Where nothing is free, the note goes into the strip under the line of the blind pick, or to any other free place at the right, and a line leads there from its point if nothing is in the way
    const box=[],path=(this.path||[]).map(([k,l])=>[X(k),l]),curve=x=>{for(let i=1;i<path.length;i++)if(x<=path[i][0]){const[a,p]=path[i-1],[b,r]=path[i];return p+(r-p)*(x-a)/(b-a||1)}return 0};
    const q=35,up=.27,bold=()=>{g.font=OLD(700,q);spaced(g,q*.03)},ital=()=>{spaced(g,0);g.font=OLD('italic 400',34)},free=(a,b,l,n)=>!box.some(o=>a<o[1]+14&&b>o[0]-14&&l-.04<o[3]&&l+.40+up*(n-1)>o[2]);let low=9;const l24=Math.log(24);box.push([0,W-74,l24-.02,l24+.02],[R-wb,R,l24,l24+.34]); // the line of the blind pick and its lettering
    // the answer at the end of the training gets its place first, above the lettering of the blind pick
    const N=this.notes||[],wide=s=>g.measureText(s).width,right=px=>Math.min(R,px-34),end=N.length>1&&N[N.length-1].k===x?N[N.length-1]:null;let we=0;if(end){bold();we=wide(end.say);ital();we=Math.max(we,wide(end.head));const r=right(X(x));box.push([r-we,r,3.56,4])}
    N.forEach((n,i)=>{const px=X(n.k),py=Y(n.l),W1=n.say.split(' ');bold();const one=wide(n.say);let two=null;
      if(one>W*.3&&W1.length>3){let best=9e9;for(let c=1;c<W1.length;c++){const a=W1.slice(0,c).join(' '),b=W1.slice(c).join(' '),m=Math.max(wide(a),wide(b));if(m<best){best=m;two=[a,b]}}}
      let foot=0;ital();const hd=g.measureText(n.head).width;bold();const w1=Math.max(one,hd),w2=two?Math.max(wide(two[0]),wide(two[1]),hd):0;let L=[n.say],lv=n.l-.32,tx=Math.max(px+46,Math.min(W*.15,R-w1)),lead=tx-10,w=w1;if(!i){const l0=Math.min(lv,4.28);for(let h=l0;h<=4.3;h+=.06)if(free(tx,tx+w1,h,1)){lv=h;break}}
      if(n===end){tx=right(px)-w1;lead=0;lv=3.60}
      else if(i){const l0=Math.max(n.l+.16,Math.min(n.l+(n.l>1.2?.5:.66),low-.5)),H=[];for(let s=0;l0-s>=n.l+.159;s+=.11)H.push(l0-s);for(let s=.11;s<=1;s+=.11)H.push(l0+s);for(let h=n.l+.05;h>.3;h-=.11)H.push(h);let ok=false;
        for(const[left,nl,wd,o]of[[0,1,w1,98],[0,2,w2,98],[0,1,w1,46],[0,2,w2,46],[1,1,w1]]){if(ok||!wd||left&&wd>W*.34)continue;const a=left?px-40-wd:px+o; // 98: past the holder of the pen, which leans over the sheet to the right
          if(left?a<W*.06:a+wd>R)continue;
          for(const h of H){if(left&&h<n.l+.3||h<curve(a)+.14||!free(a,a+wd,h,nl))continue;ok=true;tx=a;lv=h;w=wd;lead=left?a+wd+8:a-10;if(nl===2)L=two;break}}
        // the strip under the line of the blind pick, or the one above its lettering
        if(ok)low=Math.min(low,lv);else{lead=lv=0;
          for(const[nl,wd,A]of[[1,w1,[2.66,3.60,2.4,2.1,1.8,1.5,1.2,.9]],[2,w2,[2.46,3.60,2.2,1.9,1.6,1.3,1]]])for(const r of n===N[N.length-1]?[right(px)]:[right(px),R])if(!lv&&wd&&r-wd>W*.1){lv=A.find(h=>h>curve(r-wd)+.14&&free(r-wd,r,h,nl))||0;if(lv){tx=r-wd;w=wd;if(nl===2)L=two}}
          if(lv)for(const e of[Math.max(tx-10,Math.min(tx+w+8,px)),tx+w,tx+w/2,tx]){if(foot)break;const P=[];for(let s=.05;s<1;s+=.05)P.push([px+(e-px)*s,n.l+(lv-n.l)*s]);if(!P.some(([a,h])=>box.some(o=>a>o[0]-8&&a<o[1]+8&&h>o[2]-.03&&h<o[3]+.03))){foot=e;for(const[a,h]of P)box.push([a,a,h,h])}}}}
      const yt=Y(lv),nl=L.length,top=yt-(nl-1)*(q+3);if(lv)box.push([tx,tx+w,lv-.04,lv+.40+up*(nl-1)]);g.strokeStyle='#6b5a34';g.lineWidth=2;if(lead){g.beginPath();g.moveTo(px+(!i?9:lead<px?-6:7),py+(!i?2:-8));if(!i&&n.l>4.64){g.moveTo(px+4,py+9);g.lineTo(px+4,Y(4.54))} // past the word "loss" at the top of the sheet
        g.lineTo(lead,top-18);g.stroke()}if(foot)line(px,py-8,foot,yt+9);g.beginPath();g.arc(px,py,8,0,7);g.stroke();if(!lv)return; // no room for its words: only the mark on the curve
      g.textAlign='left';g.textBaseline='alphabetic';g.fillStyle=n.ok===1?'#0b4a33':n.ok===0?'#85150e':'#17130d';bold();L.forEach((s,j)=>put(s,tx,top-4+j*(q+3),1.2));ital();g.fillStyle='#382c14';put(n.head,tx,top-4-q-3,1)});
    t.needsUpdate=true}
  // the ink: points [nudge, loss]
  ink(cords,P){if(P.length<2)return;const w=REC.px1-REC.px0,h=REC.pz1-REC.pz0,c=Math.cos(REC.yaw),s=Math.sin(REC.yaw),y=-.0012,o=[];for(const[k,l]of P){const x=REC.px0+w*this.xOf(k),z=REC.pz0+h*Signs.zOf(l);o.push([REC.x+c*x-s*y,REC.y+s*x+c*y,z])}cords.add(o,.0034,'blued')}
}
