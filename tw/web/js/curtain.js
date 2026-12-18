// curtain.js: the velvet curtain between the training works and the machine. Two halves on rings (station N holds rail and rings); the folds are worked out in the vertex shader (amCloth in engine.js).
import * as THREE from 'three';
import {shared} from './engine.js';
import {CURT as C} from '../kin/W_geo.js';
// to be added to the palette before the world is made
export const CLOTH=[{name:'W.curtain',color:[.010,.019,.066],rough:.82,metal:0,coat:0,emit:[0,0,0]},{name:'W.fringe',color:[.60,.40,.115],rough:.52,metal:.35,coat:0,emit:[0,0,0]}];
const TOP=C.z-.066,H=TOP-C.zb;
export class Curtain{
  constructor(W){
    this.W=W;const pos=[],nm=[],ix=[],cl=W.mat('W.curtain')*256,fr=W.mat('W.fringe')*256,per=12,e0=1-.0035;
    const cols=[...Array(C.n*per+1).keys()].map(i=>i/(C.n*per)).filter(f=>f<e0-.0005);cols.push(e0);
    const bands=[[[0,.02,.07,.16,.32,.6,1.1,1.8,2.6,3.4,4.2,4.8,H-.30],cl],[[H-.30,H-.255],fr],[[H-.255,H-.12],cl],[[H-.12,H],fr]];
    const sheet=(fs,ts,sd,m)=>{const b=pos.length/3,n=fs.length;for(const t of ts)for(const f of fs){pos.push(f,sd,t);nm.push(0,-32767,0,m)}for(let r=0;r<ts.length-1;r++)for(let i=0;i<n-1;i++){const a=b+r*n+i,c=a+n;sd?ix.push(a,a+1,c+1,a,c+1,c):ix.push(a,c,c+1,a,c+1,a+1)}};
    for(const sd of[0,1]){for(const[ts,m]of bands)sheet(cols,ts,sd,m);sheet([e0,1-.0017,1],[0,.07,.32,1.1,2.6,4.2,H],sd,fr)}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('aNM',new THREE.BufferAttribute(Int16Array.from(nm),4,true));g.setIndex(ix);g.boundingSphere=new THREE.Sphere(new THREE.Vector3(),1e5);
    this.mesh=W.add(new THREE.Mesh(g),'curt');this.sh=W.addShadow(new THREE.Mesh(g),'curt');
    shared.uCurtA.value.set(C.x0+.02,C.x1-.02,C.xm,C.n);shared.uCurtB.value.set(C.y,TOP,C.zb,.155);this.k=-1;this.lag=0;this.v=0;this.t=0;this.set(0,0)}
  show(on){this.mesh.visible=this.sh.visible=on}
  // k: how far open; dt: seconds since the last call. The hem trails behind the rings and swings out
  set(k,dt=0){const u=shared.uCurt.value,dk=dt>0?(k-this.k)/dt:0;this.k=k;if(dt>0){const goal=dk*.62,n=Math.max(1,Math.ceil(dt/.008)),h=dt/n;for(let i=0;i<n;i++){this.v+=((goal-this.lag)*16-this.v*2.6)*h;this.lag+=this.v*h}this.t+=dt}
    const y=this.lag,m=Math.abs(y)<2e-4&&Math.abs(this.v)<1e-3;u.set(k,m?0:y,this.t,0);this.calm=m;return !m||dk!==0}
}
