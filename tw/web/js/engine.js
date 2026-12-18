// engine.js: turns the exported stations into very few draw calls.
// One material, palette looked up per vertex. Repeated nodes: InstancedMesh per level of detail, culled per instance.
// One-off moving nodes: one merged mesh per station, transforms in a float texture. Statics: merged in world space. Cords: one instanced tube.
import * as THREE from 'three';

/* ------------------------------------------------------------------ file format (see H_pack.mjs) */
async function inflate(u8){
  // skip the wasm wrapper: 8 byte header, section id, leb size, leb name length, name
  let o=8+1;const leb=()=>{let r=0,s=0,b;do{b=u8[o++];r|=(b&127)<<s;s+=7}while(b&128);return r>>>0};
  leb();const nl=leb();o+=nl;
  const s=new Blob([u8.subarray(o)]).stream().pipeThrough(new DecompressionStream('deflate'));
  return new Response(s).arrayBuffer();
}
export async function fetchStation(url,progress){
  const r=await fetch(url);if(!r.ok)throw new Error(url+' '+r.status);
  let u8;
  if(r.body&&progress){const rd=r.body.getReader(),parts=[];let n=0;for(;;){const {done,value}=await rd.read();if(done)break;parts.push(value);n+=value.length;progress(value.length)}u8=new Uint8Array(n);let o=0;for(const p of parts){u8.set(p,o);o+=p.length}}
  else u8=new Uint8Array(await r.arrayBuffer());
  return decode(await inflate(u8));
}
function decode(ab){
  const hl=new DataView(ab).getUint32(0,true),H=JSON.parse(new TextDecoder().decode(new Uint8Array(ab,4,hl)));
  let o=4+hl;const stM=new Float32Array(ab,o,H.statics.length*12);o+=H.statics.length*48;
  const [npl,nph,nnr,nmt,nix]=H.len;const pl=new Uint8Array(ab,o,npl),ph=new Uint8Array(ab,o+npl,nph),nr=new Uint8Array(ab,o+npl+nph,nnr),mt=new Uint8Array(ab,o+npl+nph+nnr,nmt),ix=new Uint8Array(ab,o+npl+nph+nnr+nmt,nix);
  let a=0,b=0,c=0,x=0;const vi=()=>{let r=0,s=0,e;do{e=ix[x++];r|=(e&127)<<s;s+=7}while(e&128);return r>>>0};
  const meshes=H.meshes.map(([nv,nI,lo,q,ctr,rad])=>{
    const pos=new Float32Array(nv*3),nm=new Int16Array(nv*4);
    for(let k=0;k<3;k++){let pv=0;for(let i=0;i<nv;i++,a++){const z=pl[a]|(ph[a]<<8);pv=(pv+((z&1)?-((z+1)>>1):(z>>1)))&65535;pos[i*3+k]=lo[k]+pv*q}}
    const U=new Int8Array(nv),Vv=new Int8Array(nv);let pv=0;for(let i=0;i<nv;i++){pv=(pv+nr[b++])&255;U[i]=pv}pv=0;for(let i=0;i<nv;i++){pv=(pv+nr[b++])&255;Vv[i]=pv}
    for(let i=0;i<nv;i++){let X=U[i]/127,Y=Vv[i]/127,Z=1-Math.abs(X)-Math.abs(Y);if(Z<0){const u=(1-Math.abs(Y))*(X>=0?1:-1),v=(1-Math.abs(X))*(Y>=0?1:-1);X=u;Y=v}
      const l=32767/(Math.hypot(X,Y,Z)||1);nm[i*4]=X*l;nm[i*4+1]=Y*l;nm[i*4+2]=Z*l;nm[i*4+3]=mt[c++]*256;} // material id in w
    const lods=[];
    nI.forEach((n,l)=>{if(!n){lods.push(null);return}const I=new Uint32Array(n);
      if(l===0){let hw=0;for(let i=0;i<n;i++){const e=hw-vi();I[i]=e;if(e===hw)hw++}}
      else{let p=0;for(let i=0;i<n;i++){const z=vi();p+=(z&1)?-((z+1)>>>1):(z>>>1);I[i]=p}}
      lods.push(I)});
    while(lods.length<NL)lods.push(null);
    return {nv,pos,nm,lods,ctr,rad};
  });
  return {st:H.st,meshes,nodes:H.nodes,statics:H.statics,stM,sn:H.sn};
}
export const LOD_ERR=[0,.0003,.0008,.0017,.0034,.007],NL=6;

/* ------------------------------------------------------------------ the one material */
export const shared={uPal:{value:null},uNode:{value:null},uAO:{value:null},uRes:{value:new THREE.Vector2(1,1)},uOrg:{value:new THREE.Vector2(0,0)},uAOOn:{value:0},uTime:{value:0},uNight:{value:0},uPulse:{value:0},uWin:{value:new THREE.Vector3(1.6,1.57,1.5)},uAmb:{value:new THREE.Vector3(.2,.195,.185)},uLay:{value:new THREE.Vector3(1,1.03,1.06)},uLamp:{value:new THREE.Vector3()},uSun:{value:new THREE.Vector3()},uSunDir:{value:new THREE.Vector3(.788,.512,-.342)},uRoomD:{value:1},uClip:{value:new THREE.Vector4(0,0,0,0)},uCurt:{value:new THREE.Vector4(0,0,0,0)},uCurtA:{value:new THREE.Vector4()},uCurtB:{value:new THREE.Vector4()}};
const VS_PARS=/*glsl*/`
attribute vec4 aNM;
#ifdef AM_NODE
attribute vec2 aNode;
uniform highp sampler2D uNode;
#endif
uniform highp sampler2D uPal;
flat varying vec4 vPalA;flat varying vec4 vPalB;flat varying vec3 vPalE;
varying vec3 vObj;varying vec3 vWP;
#ifdef AM_CORD
attribute vec4 iA;attribute vec4 iB;attribute vec4 iC;attribute vec4 iD;attribute float iS0;attribute float iS1;
varying float vS;varying float vAng;
void amCord(out vec3 P,out vec3 N){
  bool e=position.z>.5;vec3 p0=e?iB.xyz:iA.xyz,p1=e?iC.xyz:iB.xyz,p2=e?iD.xyz:iC.xyz;
  vec3 d0=p1-p0,d1=p2-p1;float l0=length(d0),l1=length(d1);d0=l0>1e-7?d0/l0:vec3(0.);d1=l1>1e-7?d1/l1:d0;if(l0<=1e-7)d0=d1;
  vec3 t=normalize(d0+d1+vec3(1e-9,0.,0.));float c=max(.55,dot(t,d1));
  vec3 ref=abs(t.y)<.92?vec3(0.,1.,0.):vec3(1.,0.,0.);vec3 u=normalize(cross(ref,t)),v=cross(t,u);
  float r=fract(iB.w);float r2=fract(iC.w);if(r<.0001||r2<.0001)r=0.;
  N=u*position.x+v*position.y;P=p1+N*r/mix(1.,c,.6);if(r==0.)P=iB.xyz;
  vS=mix(iS0,iS1,position.z);vAng=atan(position.y,position.x);
}
#endif
#ifdef AM_TEX
attribute vec2 aUV;varying vec2 vT;
#endif
#ifdef AM_CURT
// the cloth: position.x 0 at the wall .. 1 in the middle, position.y 0 left half, 1 right half, position.z metres below the rings. uCurt: how far it is open, sideways lag of the hem, time
uniform vec4 uCurt,uCurtA,uCurtB;varying float vFold;
vec3 amCloth(float f,float sd,float t){
  float k=uCurt.x,a=sd<.5?uCurtA.x:uCurtA.y,m=uCurtA.z,L=m-a,n=uCurtA.w,w=1.-(1.-uCurtB.w)*k,H=uCurtB.y-uCurtB.z,h=clamp(t/H,0.,1.);
  float dr=(.75*sin(f*9.+h*2.2+sd*3.)+.38*sin(f*23.-h*3.1+sd))*smoothstep(.02,.6,h)+.05*sin(uCurt.z*.6+f*11.)*h;
  float ph=6.2831853*n*f+dr,am=mix(.066,.104,k)*mix(.40,1.,smoothstep(0.,.10,h))*(1.+.22*sin(f*19.+sd*2.)+.12*sin(f*41.+h*2.));
  return vec3(a+L*f*w+L*w/n*mix(.16,.05,k)*sin(2.*ph)+uCurt.y*h*h*smoothstep(0.,.25,f)*(sd<.5?1.:-1.),uCurtB.x-am*(1.-cos(ph)),uCurtB.y-t);}
#endif
`;
const VS_NORMAL=/*glsl*/`
vec3 objectNormal=aNM.xyz;float amMat=floor(aNM.w*32767./256.+.5);
vec3 amPos=position;
#ifdef AM_NODE
{int ni=int(aNode.x+.5);ivec2 nt=ivec2((ni&63)*3,ni>>6);vec4 r0=texelFetch(uNode,nt,0),r1=texelFetch(uNode,nt+ivec2(1,0),0),r2=texelFetch(uNode,nt+ivec2(2,0),0);
 vec4 p4=vec4(position,1.);amPos=vec3(dot(r0,p4),dot(r1,p4),dot(r2,p4));
 objectNormal/=sqrt(max(r0.xyz*r0.xyz+r1.xyz*r1.xyz+r2.xyz*r2.xyz,1e-9)); // a part that is scaled keeps the normals of its own mesh: a low heap of filings is lit like a high one
 objectNormal=vec3(dot(r0.xyz,objectNormal),dot(r1.xyz,objectNormal),dot(r2.xyz,objectNormal));}
#endif
vObj=position;
#ifdef AM_TEX
vT=aUV;
#endif
#ifdef AM_CURT
{float f=position.x,sd=position.y,t=position.z;amPos=amCloth(f,sd,t);vec3 a=amCloth(f+.0004,sd,t)-amCloth(f-.0004,sd,t),b=amCloth(f,sd,t+.01)-amCloth(f,sd,t-.01);objectNormal=normalize(cross(b,a))*(sd<.5?1.:-1.);if(objectNormal.y>0.)objectNormal=-objectNormal;
 vFold=.5-.5*cos(6.2831853*uCurtA.w*f);vObj=vec3(f*uCurtA.w*.46,sd,t);}
#endif
#ifdef AM_CORD
amCord(amPos,objectNormal);amMat=floor(iB.w);vObj=amPos;
#endif
{vec4 wp=vec4(amPos,1.);
#ifdef USE_INSTANCING
wp=instanceMatrix*wp;
#endif
vWP=(modelMatrix*wp).xyz;}
{ivec2 pt=ivec2(0,int(amMat+.5));vPalA=texelFetch(uPal,pt,0);vPalB=texelFetch(uPal,pt+ivec2(1,0),0);vPalE=texelFetch(uPal,pt+ivec2(2,0),0).rgb;}
#ifdef USE_TANGENT
vec3 objectTangent=vec3(0.);
#endif
`;
const FS_PARS=/*glsl*/`
flat varying vec4 vPalA;flat varying vec4 vPalB;flat varying vec3 vPalE;varying vec3 vObj;varying vec3 vWP;
uniform sampler2D uAO;uniform vec3 uWin,uAmb,uLay,uLamp,uSun,uSunDir;uniform float uRoomD;uniform vec2 uRes,uOrg;uniform float uAOOn;uniform float uNight;
#ifdef AM_CORD
varying float vS;varying float vAng;
#endif
#ifdef AM_TEX
varying vec2 vT;uniform sampler2D uTex;
#endif
#ifdef AM_CURT
varying float vFold;
#endif
// the reflected room has walls at a distance: where a ray from here meets them, as seen from where its picture was taken
vec3 amBox(vec3 R){const vec3 C=vec3(0.,-1.2,2.3);vec3 q=1./R,a=(vec3(10.4,4.2,7.4)-vWP)*q,b=(vec3(-8.6,-17.6,0.)-vWP)*q,m=max(a,b);return normalize(vWP+R*max(0.,min(min(m.x,m.y),m.z))-C);}
float amHash(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
// a chequered pattern, one unit to the square, with a random brightness (x) and a random tilt (y, z) in each square: the mean over a pixel that is d wide, at most one unit.
// How much of the pixel each of the four squares under it covers is worked out exactly, so nothing flickers when the camera moves
vec3 amGrain(vec2 p,vec2 d,vec2 k){vec2 a=p+d*.5,b=floor(a),t=min((a-b)/d,1.),u=1.-t;vec3 i=vec3(b+k*17.,.5);
  vec4 h=vec4(amHash(i-vec3(1,1,0)),amHash(i-vec3(0,1,0)),amHash(i-vec3(1,0,0)),amHash(i)),m=vec4(u.x*u.y,t.x*u.y,u.x*t.y,t.x*t.y);return vec3(dot(h,m),dot(fract(h*57.31),m),dot(fract(h*131.7),m));}
float amNoise(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(amHash(i),amHash(i+vec3(1,0,0)),f.x),mix(amHash(i+vec3(0,1,0)),amHash(i+vec3(1,1,0)),f.x),f.y),mix(mix(amHash(i+vec3(0,0,1)),amHash(i+vec3(1,0,1)),f.x),mix(amHash(i+vec3(0,1,1)),amHash(i+vec3(1,1,1)),f.x),f.y),f.z);}
// the room's own surfaces: windows as area lights (left wall, wall behind the camera, laylight), no shadows
vec3 amRoom(vec3 P,vec3 N){
  float e=0.;vec3 L;float d2;
  for(int k=0;k<5;k++){L=vec3(-8.6,1.9-3.8*float(k),3.4)-P;d2=dot(L,L);L/=sqrt(d2);e+=9.5*max(dot(N,L)*.9+.1,0.)*max(-L.x*.95+.05,0.)/(d2+3.5);}
  for(int k=0;k<4;k++){L=vec3(-5.6+3.9*float(k),-17.6,3.4)-P;d2=dot(L,L);L/=sqrt(d2);e+=9.5*max(dot(N,L)*.9+.1,0.)*max(-L.y*.95+.05,0.)/(d2+3.5);}
  float l=0.;for(int k=0;k<3;k++){L=vec3(-4.1+4.6*float(k),-5.,7.4)-P;d2=dot(L,L);L/=sqrt(d2);l+=12.*max(dot(N,L)*.9+.1,0.)*max(L.z,0.)/(d2+4.);}
  vec3 c=uAmb*(.75+.25*N.z*-.6)+uWin*e+uLay*l;
  if(uLamp.x>0.){float m=0.;for(int k=0;k<5;k++){L=vec3(-5.2+2.7*float(k),-2.7,5.9)-P;d2=dot(L,L);L/=sqrt(d2);m+=max(dot(N,L)*.92+.08,0.)*(L.z>-.2?1.:.35)/(d2+.4);}c+=uLamp*m;}
  return c;
}
// sunlight through the five arched windows of the left wall, soft with distance
float amSun(vec3 P,vec3 N){
  float nl=-dot(N,uSunDir);if(nl<=0.)return 0.;float s=(P.x+8.6)/uSunDir.x;if(s<.02)return 0.;float y=P.y-uSunDir.y*s,z=P.z-uSunDir.z*s;if(z<1.1||z>5.9)return 0.;
  float bl=.012+.0115*s;float k=floor((1.9-y)/3.8+.5);if(k<-.5||k>4.5)return 0.;float u=y-(1.9-3.8*k),a=abs(u);
  float top=4.55+sqrt(max(0.,1.1025-a*a));float m=smoothstep(-bl,bl,1.05-a)*smoothstep(-bl,bl,z-1.28)*smoothstep(-bl,bl,top-z);
  float bd=min(1.,.045/(bl*1.6));float gx=abs(a-.35)/(bl*.8+.02),gz=abs(fract((z-1.28)/.654+.5)-.5)*.654/(bl*.8+.02);
  return m*nl*(1.-bd*exp(-gx*gx))*(1.-bd*exp(-gz*gz));
}
float amAO(){
  if(uAOOn<.5)return 1.;
  vec2 uv=(gl_FragCoord.xy-uOrg)/uRes;vec2 ts=vec2(textureSize(uAO,0));vec2 p=uv*ts-.5,f=fract(p);ivec2 i=ivec2(floor(p));ivec2 m=ivec2(ts)-1;
  float z=1./gl_FragCoord.w;float w=0.,s=0.;
  for(int k=0;k<4;k++){ivec2 q=ivec2(k&1,k>>1);vec2 t=texelFetch(uAO,clamp(i+q,ivec2(0),m),0).rg;vec2 b=mix(1.-f,f,vec2(q));float wt=b.x*b.y*max(1e-3,1.-abs(t.g-z)/(.02*z+.01))+1e-4;w+=wt;s+=wt*t.r;}
  return s/w;
}
`;
export function patchMaterial(mat,kind){ // kind: 'plain' (static / instanced), 'node', 'cord'
  mat.defines={...(mat.defines||{}),...(kind==='node'?{AM_NODE:''}:kind==='cord'?{AM_CORD:''}:kind==='tex'?{AM_TEX:''}:kind==='curt'?{AM_CURT:''}:{})};
  const id='am-'+kind+'-'+mat.type+(mat.userData.variant||'');mat.customProgramCacheKey=()=>id;
  mat.onBeforeCompile=sh=>{
    Object.assign(sh.uniforms,shared);if(mat.userData.tex)sh.uniforms.uTex={value:mat.userData.tex};
    sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\n'+VS_PARS).replace('#include <beginnormal_vertex>',VS_NORMAL).replace('#include <begin_vertex>','vec3 transformed=amPos;');
    if(mat.isMeshDepthMaterial){sh.vertexShader=sh.vertexShader.replace('#include <begin_vertex>','vec3 transformed=amPos;').replace('void main() {','void main() {\n'+VS_NORMAL);
      if(!/vec3 transformed=amPos/.test(sh.vertexShader))console.warn('depth patch');return}
    sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\n'+FS_PARS)
     .replace('#include <color_fragment>',/*glsl*/`#include <color_fragment>
      diffuseColor.rgb=vPalA.rgb;
      float amN=amNoise(vObj*38.)*.6+amNoise(vObj*170.)*.4-.5,amR=0.;vec3 amT=vec3(0.);
      #ifdef AM_CORD
      {float fw=fwidth(vS)*500.;float tw=sin(vS*700.+vAng);diffuseColor.rgb*=1.+.22*tw*(1.-smoothstep(.6,2.2,fw));}
      #else
      diffuseColor.rgb*=1.+amN*mix(.04,.055,vPalB.x);
      #ifdef AM_TEX
      {vec4 tx=texture2D(uTex,vT);diffuseColor.rgb=tx.rgb*(1.+amN*.05);}
      #endif
      if(vPalB.z>.5){
        if(vPalB.z<1.5){vec3 w=vObj*vec3(4.5,38.,38.);float d=amNoise(vObj*2.2);float g=amNoise(w+vec3(0.,d*7.,0.))*.6+amNoise(w*2.3+3.)*.4,h=amNoise(vObj*vec3(30.,420.,420.));diffuseColor.rgb=mix(vPalA.rgb*.5,vPalA.rgb*1.55,smoothstep(.3,.72,g));diffuseColor.rgb=mix(diffuseColor.rgb,vPalA.rgb*.2,smoothstep(.5,.85,h)*.5);}
        else if(vPalB.z<2.5){vec2 c=floor(vWP.xy/1.1);float w=amHash(vec3(c,.5)*7.31);vec3 o=vec3(vWP.xy,0.)+w*19.;float a=amNoise(o*1.6)*.6+amNoise(o*4.1)*.4,f=amNoise(o*26.);diffuseColor.rgb*=mix(.93,1.05,w);diffuseColor.rgb=mix(diffuseColor.rgb,vPalA.rgb*vec3(.86,.82,.75),smoothstep(.35,.7,a)*.5);diffuseColor.rgb*=1.-.16*smoothstep(.5,.8,f);}
        else if(vPalB.z<3.5){float a=amNoise(vWP*.55)*.6+amNoise(vWP*1.3)*.4;diffuseColor.rgb*=mix(.94,1.04,smoothstep(.3,.7,a));}
        else if(vPalB.z<4.5){float fr=1.-abs(dot(normalize(vNormal),normalize(vViewPosition)));diffuseColor.rgb=vPalA.rgb*(.7+.6*amNoise(vObj*160.))+fr*fr*fr*vec3(.16,.03,.028);}
        else if(vPalB.z<5.5){vec3 w=vObj*vec3(2.1,30.,30.);float d=amNoise(vObj*vec3(.9,2.4,2.4));float g=amNoise(w+vec3(0.,d*5.,0.))*.6+amNoise(w*2.7+3.)*.4,fw=1.-smoothstep(.25,1.1,length(fwidth(vObj.yz))*260.),h=amNoise(vObj*vec3(14.,260.,260.));diffuseColor.rgb=mix(vPalA.rgb*.62,vPalA.rgb*1.5,smoothstep(.28,.74,g));diffuseColor.rgb*=1.-.35*fw*smoothstep(.5,.85,h);}
        else if(vPalB.z<6.5){
          // brass filings, 210 to the metre each way. Every one has a brightness and a tilt of its own (amGrain). Further off, the pixels grow larger than the filings; then 2, 4, 8 ... of them are
          // drawn as one, so that what you see is always a pixel or two wide. l says how often they are doubled, for each direction by itself; w leads gradually from one size to the next.
          // The flat sides of the heap are bent towards level (2.5), because they would shine as large white patches. The pattern is fixed to the hall (x and y): it stands still while the heap grows
          vec2 q=vWP.xy*210.,d=max(abs(dFdx(q))+abs(dFdy(q)),1e-3);float s;
          if(dot(vObj,vObj)<1.)s=amHash(floor(vObj*210.)); // a chip that flies
          else{
            vec2 l=max(vec2(0.),log2(d*2.)),k=floor(l),f=l-k,e=exp2(-k);float L=l.x+l.y,a=length(f),w=a/(a+length(1.-f)),v0=.7*(1.-w),v1=.7*w+.3*(1.-w),v2=.3*w;
            vec3 g=amGrain(q*e,min(d*e,1.),k)*v0+amGrain(q*e*.5,d*e*.5,k+1.)*v1+amGrain(q*e*.25,d*e*.25,k+2.)*v2;
            g=(g-.5)*sqrt(.58/(v0*v0+v1*v1+v2*v2))/(1.+.25*L); // as strong at every step, and a little weaker with the distance
            s=.5+g.x;amT=(viewMatrix*vec4(g.yz*.8/(1.+.25*L*L),2.5,0.)).xyz;} // from far off the tilt fades: hundreds of tiny glints would only flicker
          diffuseColor.rgb*=mix(.3,1.7,s*s);amR=(s-.5)*.3;}
        #ifdef AM_CURT
        else if(vPalB.z<7.5){float fr=1.-abs(dot(normalize(vNormal),normalize(vViewPosition)));float nap=amNoise(vec3(vObj.x*9.,0.,vObj.z*2.6))*.55+amNoise(vec3(vObj.x*60.,1.,vObj.z*14.))*.45;diffuseColor.rgb=(vPalA.rgb*(.55+.75*nap)+pow(fr,2.2)*vPalA.rgb*5.)*mix(.22,1.,vFold);}
        else{float fw=1.-smoothstep(.5,1.6,fwidth(vObj.x*150.)),th=amHash(vec3(floor(vObj.x*150.),3.,7.));diffuseColor.rgb*=mix(.8,mix(.35,1.35,th),fw)*mix(.35,1.,vFold);}
        #endif
      }
      #endif`)
     .replace('#include <envmap_physical_pars_fragment>',THREE.ShaderChunk.envmap_physical_pars_fragment.replace('textureCubeUV( envMap, envMapRotation * reflectVec, roughness )','textureCubeUV( envMap, amBox( reflectVec ), roughness )'))
     .replace('#include <lights_fragment_begin>',THREE.ShaderChunk.lights_fragment_begin.replace('RE_Direct(','if(directLight.visible)RE_Direct(')) // the candle: out of its reach, or while it is not lit, it costs nothing
     .replace('#include <roughnessmap_fragment>','float roughnessFactor=clamp(vPalA.w+amN*.032*vPalB.x+amN*.026+amR,.045,1.);')
     .replace('#include <metalnessmap_fragment>','float metalnessFactor=vPalB.x;')
     .replace('#include <emissivemap_fragment>',/*glsl*/`
      {vec3 em=vPalE;if(amT!=vec3(0.))normal=normalize(normal+amT);
       if(vPalB.z>9.5){ // the lobby behind the door: a lamp hangs under its ceiling, and its walls have the panelling of the gallery. By day it is lighter and less yellow
        vec3 wn=inverseTransformDirection(normal,viewMatrix),L=vec3(8.9,6.1,3.25)-vWP;float d2=dot(L,L);
        em*=(mix(.27,.10,uNight)+2.1*max(dot(wn,L)/sqrt(d2)*.85+.15,0.)/(d2+.55))*mix(mix(vec3(.38,.60,.92),vec3(.22,.25,.21),uNight),mix(vec3(1.2,1.4,1.8),vec3(1.),uNight),smoothstep(1.125,1.15,vWP.z)*(1.-.5*smoothstep(.02,0.,abs(vWP.z-1.17))));}
       else if(vPalB.z>8.5){ // a lit globe of opal glass: brightest in the middle, darker and warmer towards its edge
        float nv=saturate(dot(normalize(vNormal),normalize(vViewPosition)));em*=mix(vec3(.05,.03,.011),vec3(.17,.175,.185),pow(nv,1.6))+vec3(.16,.165,.18)*pow(nv,7.);}
       totalEmissiveRadiance+=em;}`)
     .replace('#include <aomap_fragment>',/*glsl*/`
      {float ao=amAO();if(vPalB.w>0.){vec3 wn=inverseTransformDirection(geometryNormal,viewMatrix);reflectedLight.indirectDiffuse=diffuseColor.rgb*amRoom(vWP,wn)*vPalB.w;reflectedLight.directDiffuse*=uRoomD;
        if(uSun.x>0.){float sh=1.;
        #if defined(USE_SHADOWMAP)&&NUM_DIR_LIGHT_SHADOWS>0
        sh=getShadow(directionalShadowMap[0],directionalLightShadows[0].shadowMapSize,directionalLightShadows[0].shadowIntensity,directionalLightShadows[0].shadowBias,directionalLightShadows[0].shadowRadius,vDirectionalShadowCoord[0]);
        #endif
        reflectedLight.directDiffuse+=diffuseColor.rgb*uSun*amSun(vWP,wn)*sh;}}reflectedLight.indirectDiffuse*=ao;
       #if defined(USE_ENVMAP)&&defined(STANDARD)
       float dotNV=saturate(dot(geometryNormal,geometryViewDir));reflectedLight.indirectSpecular*=saturate(pow(dotNV+ao,exp2(-16.*material.roughness-1.))-1.+ao)*mix(.55,1.,ao);
       #endif
       reflectedLight.directDiffuse*=mix(.75,1.,ao);reflectedLight.directSpecular*=mix(.6,1.,ao);}`);
    if(mat.userData.extra)mat.userData.extra(sh);
  };
  return mat;
}
/* depth + view normal, for the ambient occlusion prepass */
export function prepassMaterial(kind){
  const m=new THREE.ShaderMaterial({uniforms:{...shared},defines:kind==='node'?{AM_NODE:''}:kind==='cord'?{AM_CORD:''}:kind==='curt'?{AM_CURT:''}:{},side:kind==='curt'?THREE.DoubleSide:THREE.FrontSide,
    vertexShader:/*glsl*/`#include <common>
      ${VS_PARS}
      varying vec3 vN;
      void main(){${VS_NORMAL}
       vec3 transformed=amPos;vec3 n=objectNormal;
       #ifdef USE_INSTANCING
       mat3 im=mat3(instanceMatrix);n=im*n;
       #endif
       vN=normalize(normalMatrix*n);
       #include <project_vertex>
      }`,
    fragmentShader:`varying vec3 vN;void main(){vec3 n=normalize(vN);if(!gl_FrontFacing)n=-n;gl_FragColor=vec4(n*.5+.5,1.);}`});
  return m;
}

/* ------------------------------------------------------------------ world */
const ROOMBOOST={'G.plaster':1,'G.ceiling':1,'G.wain':1,'G.stone':1,'G.sill':1,'G.joint':1,'G.paper':1,'G.mount':1,'G.moquette':1,cream:1,'W.curtain':1,'W.fringe':.6}; // the room's own surfaces get the light the shortened environment leaves out
// surfaces with a pattern of their own (see the fragment shader): 1 walnut, 2 stone flags, 3 plaster and paint, 4 velvet, 5 mahogany, 6 chips of brass, 7 the curtain, 8 its fringe, 9 the glass of the lamps, 10 the lobby behind the door
const PATTERN={walnut:1,'G.stone':2,'G.plaster':3,'G.ceiling':3,'G.wain':3,'G.paper':3,'G.velvet':4,'G.moquette':4,'W.wood':5,'W.chip':6,'W.curtain':7,'W.fringe':8,'G.opal':9,'G.glow':10};
// the graphics card has its own copy: let ours go once it is there
const drop=a=>{a.onUpload(function(){this.array=null})};
const worth=(n,nv)=>n>=16&&nv>=24||n>=3&&(n-1)*nv>=9000; // instance it, or merge it with its neighbours
export class World{
  constructor(scene,shadowScene,mats){
    this.scene=scene;this.shadowScene=shadowScene;this.groups=[];this.statics=[];this.dyn=[];this.index=new Map();
    this.kind=[];this.ga=[];this.gb=[];this.last=[];this.stations=new Map();this.shift=new Map();this.gone=new Set();
    // palette texture
    const n=Math.max(64,mats.length),d=new Float32Array(n*3*4);this.matIx=new Map();this.mats=mats;
    mats.forEach((m,i)=>{if(!this.matIx.has(m.name))this.matIx.set(m.name,i);d.set([...m.color,m.rough,m.metal,m.coat||0,PATTERN[m.name]||0,ROOMBOOST[m.name]||0,...(m.emit||[0,0,0]),0],i*12)});
    this.palData=d;const t=new THREE.DataTexture(d,3,n,THREE.RGBAFormat,THREE.FloatType);t.minFilter=t.magFilter=THREE.NearestFilter;t.needsUpdate=true;shared.uPal.value=t;this.palTex=t;
    // node texture: 64 nodes per row
    const NR=96;this.nodeCap=64*NR;this.nodeData=new Float32Array(64*3*NR*4);this.nodeN=0;this.freeIds=[];const nt=new THREE.DataTexture(this.nodeData,64*3,NR,THREE.RGBAFormat,THREE.FloatType);nt.minFilter=nt.magFilter=THREE.NearestFilter;nt.needsUpdate=true;shared.uNode.value=nt;this.nodeTex=nt;
    this.M={};for(const k of['plain','node','cord','curt']){const std=patchMaterial(new THREE.MeshStandardMaterial({side:k==='curt'?THREE.DoubleSide:THREE.FrontSide}),k);const dep=patchMaterial(new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking}),k);const pre=prepassMaterial(k);this.M[k]={std,dep,pre}}
    this.draw=[];// {obj,kind}: everything drawn with our materials (for the prepass swap)
    this.dirtyNodes=true;this.stats={};
    this.planes=new Float32Array(24);this.tol=.6;this.missing=new Set();this.specials=[];this.named=new Map();
  }
  // the ambient occlusion pass is half size, so it can do with one level of detail less
  pass(pre){for(const d of this.draw){const o=d.obj,u=o.userData;o.material=pre?this.M[d.kind].pre:d.std||this.M[d.kind].std;const r=pre?u.rough:u.fine;if(r)o.geometry.setDrawRange(r[0],r[1])}}
  mat(name){return this.matIx.get(name)??0}
  setMat(name,o){const d=this.palData;this.mats.forEach((m,i)=>{if(m.name!==name)return;const k=i*12;if(o.color)d.set(o.color,k);if(o.rough!=null)d[k+3]=o.rough;if(o.coat!=null)d[k+5]=o.coat;if(o.emit)d.set(o.emit,k+8)});this.palTex.needsUpdate=true}
  geometry(attrs,index){for(const k in attrs)drop(attrs[k]);drop(index);const g=new THREE.BufferGeometry();for(const k in attrs)g.setAttribute(k,attrs[k]);g.setIndex(index);g.boundingSphere=new THREE.Sphere(new THREE.Vector3(),1e5);return g}
  add(obj,kind,order=0){obj.renderOrder=order;obj.material=this.M[kind].std;obj.matrixAutoUpdate=false;obj.frustumCulled=false;obj.receiveShadow=true;obj.castShadow=false;this.scene.add(obj);this.draw.push({obj,kind});return obj}
  addShadow(obj,kind){obj.material=this.M[kind].std;obj.customDepthMaterial=this.M[kind].dep;obj.matrixAutoUpdate=false;obj.frustumCulled=false;obj.castShadow=true;this.shadowScene.add(obj);return obj}
  // index ranges of a mesh's LODs in one index buffer
  lodIndex(m){let n=0;const r=[];let last=null;m.lods.forEach((L,l)=>{if(L){last=[n,L.length];n+=L.length}r.push(last)});const A=m.nv>65535?new Uint32Array(n):new Uint16Array(n);let o=0;m.lods.forEach(L=>{if(L){A.set(L,o);o+=L.length}});return {ix:new THREE.BufferAttribute(A,1),r}}
  addStation(D,opt={}){
    const use=new Map(),suse=new Map();for(const n of D.nodes)use.set(n[1],(use.get(n[1])||0)+1);D.statics.forEach(m=>suse.set(m,(suse.get(m)||0)+1));
    const skip=opt.skip||(()=>false),st={nodes:[],box:new THREE.Box3(),dynMeshes:0};this.stations.set(D.st,st);
    // --- repeated moving nodes
    const gOf=new Map();
    const inst=(mi,n,isStatic)=>{const m=D.meshes[mi],{ix,r}=this.lodIndex(m);const at={position:new THREE.BufferAttribute(m.pos,3),aNM:new THREE.BufferAttribute(m.nm,4,true)};
      const g={st:D.st,n,ctr:m.ctr,rad:m.rad,mat:new Float32Array(n*16),cx:new Float32Array(n*3),scale:new Float32Array(n).fill(1),on:new Uint8Array(n),r,lod:[],isStatic,dirty:true,cast:opt.cast!==false};
      for(let l=0;l<NL;l++){if(l&&r[l]===r[l-1]){g.lod.push(null);continue}const geo=this.geometry(at,ix);geo.setDrawRange(r[l][0],r[l][1]);const im=new THREE.InstancedMesh(geo,this.M.plain.std,n);im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);im.count=0;im.visible=false;const dr=this.add(im,'plain',opt.order||0);dr.userData.fine=r[l];dr.userData.rough=r[Math.min(NL-1,l+1)];g.lod.push(im)}
      if(g.cast){const geo=this.geometry(at,ix);const im=new THREE.InstancedMesh(geo,this.M.plain.std,n);im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);im.count=0;this.addShadow(im,'plain');g.sh=im}
      this.groups.push(g);return g};
    const uniq=[],v3=new THREE.Vector3();if(opt.pose)D.nodes.forEach(([name,mi])=>{const m=D.meshes[mi],c=opt.pose(name,m.ctr);if(c){const r=Math.min(m.rad,1.5);st.box.expandByPoint(v3.set(c[0]-r,c[1]-r,c[2]-r));st.box.expandByPoint(v3.set(c[0]+r,c[1]+r,c[2]+r))}});
    D.nodes.forEach(([name,mi,sc])=>{if(opt.special&&opt.special(name)){const m=D.meshes[mi];const at={position:new THREE.BufferAttribute(m.pos,3),aNM:new THREE.BufferAttribute(m.nm,4,true)};const ob=new THREE.Mesh(this.geometry(at,new THREE.BufferAttribute(m.lods[0],1)));ob.frustumCulled=false;ob.name=name;this.specials.push(ob);this.reg(name,2,ob,0,sc);return}
      if(worth(use.get(mi),D.meshes[mi].nv)){let e=gOf.get(mi);if(!e){e={g:inst(mi,use.get(mi),false),k:0};gOf.set(mi,e)}const i=e.k++;if(sc)e.g.scale[i]=sc[0];this.reg(name,0,e.g,i,sc)}else uniq.push([name,mi,sc])});
    // --- one-off moving nodes: merged by neighbourhood, transforms in the node texture
    const lots=new Map();for(const u of uniq){const m=D.meshes[u[1]],c=opt.pose&&opt.pose(u[0],m.ctr);const key=!c||m.rad>1?'big':Math.floor(c[0]/1.15)+','+Math.floor(c[2]/1.3)+','+(c[1]>.33?1:0);if(!lots.has(key))lots.set(key,[]);lots.get(key).push(u)}
    for(const uniq of lots.values()){
      let nv=0;const nI=new Array(NL).fill(0);const lodOf=(m,l)=>{for(let k=l;k>=0;k--)if(m.lods[k])return m.lods[k]};
      for(const [,mi] of uniq){const m=D.meshes[mi];nv+=m.nv;for(let l=0;l<NL;l++)nI[l]+=lodOf(m,l).length}
      const pos=new Float32Array(nv*3),nm=new Int16Array(nv*4),nd=new Uint16Array(nv*2),I=new Uint32Array(nI.reduce((a,b)=>a+b,0));const st0=nI.map((_,i)=>nI.slice(0,i).reduce((a,b)=>a+b,0)),cur=st0.slice();let v=0;
      const ch={st:D.st,ids:[],ctr:[],rad:[],v0:[],vn:[],r:st0.map((s,l)=>[s,nI[l]])};
      for(const [name,mi,sc] of uniq){const m=D.meshes[mi];const id=this.freeIds.length?this.freeIds.pop():this.nodeN++;if(id>=this.nodeCap)throw new Error('too many moving parts');pos.set(m.pos,v*3);nm.set(m.nm,v*4);for(let i=0;i<m.nv;i++)nd[(v+i)*2]=id;
        for(let l=0;l<NL;l++){const L=lodOf(m,l);let o=cur[l];for(let i=0;i<L.length;i++)I[o++]=L[i]+v;cur[l]=o}v+=m.nv;
        this.reg(name,1,ch,id,sc);ch.ids.push(id);ch.v0.push(v-m.nv);ch.vn.push(m.nv);ch.ctr.push(m.ctr);ch.rad.push(m.rad);const o=id*12;this.nodeData.fill(0,o,o+12);}
      const at={position:new THREE.BufferAttribute(pos,3),aNM:new THREE.BufferAttribute(nm,4,true),aNode:new THREE.BufferAttribute(nd,2)},ix=new THREE.BufferAttribute(nv>65535?I:Uint16Array.from(I),1);
      ch.mesh=this.add(new THREE.Mesh(this.geometry(at,ix),this.M.node.std),'node',opt.order||0);ch.mesh.geometry.setDrawRange(...ch.r[0]);
      if(opt.cast!==false){ch.sh=this.addShadow(new THREE.Mesh(this.geometry(at,ix),this.M.node.std),'node');ch.sh.geometry.setDrawRange(...ch.r[3])}
      this.dyn.push(ch);
    }
    // --- statics
    const cells=new Map();
    D.statics.forEach((mi,i)=>{const nm=D.sn?D.sn[i]:'';if(skip(nm,mi))return;const m=D.meshes[mi],k=i*12,S=D.stM;
      const M=[S[k],S[k+4],S[k+8],0,S[k+1],S[k+5],S[k+9],0,S[k+2],S[k+6],S[k+10],0,S[k+3],S[k+7],S[k+11],1];
      if(suse.get(mi)>=4&&worth(suse.get(mi),m.nv)){const key='s'+mi;let e=gOf.get(key);if(!e){e={g:inst(mi,suse.get(mi),true),k:0};gOf.set(key,e)}const j=e.k++;e.g.mat.set(M,j*16);e.g.on[j]=1;this.centre(e.g,j);return}
      const c=[0,1,2].map(r=>S[k+r*4]*m.ctr[0]+S[k+r*4+1]*m.ctr[1]+S[k+r*4+2]*m.ctr[2]+S[k+r*4+3]);const key=opt.apart&&opt.apart(nm)?'='+nm:m.rad>2.2?'big':Math.floor(c[0]/1.6)+','+Math.floor(c[2]/2.6);if(!cells.has(key))cells.set(key,[]);cells.get(key).push([m,M])});
    const lodOf=(m,l)=>{for(let k=l;k>=0;k--)if(m.lods[k])return m.lods[k]};
    for(const [key,list] of cells){
      let nv=0;const nI=new Array(NL).fill(0);for(const [m] of list){nv+=m.nv;for(let l=0;l<NL;l++)nI[l]+=lodOf(m,l).length}
      const pos=new Float32Array(nv*3),nm=new Int16Array(nv*4),nT=nI.reduce((a,b)=>a+b,0),I=nv>65535?new Uint32Array(nT):new Uint16Array(nT);const cur=nI.map((_,i)=>nI.slice(0,i).reduce((a,b)=>a+b,0)),r=cur.map((s,l)=>[s,nI[l]]);let v=0;const box=new THREE.Box3();const p=new THREE.Vector3();
      for(const [m,M] of list){
        const det=M[0]*(M[5]*M[10]-M[6]*M[9])-M[4]*(M[1]*M[10]-M[2]*M[9])+M[8]*(M[1]*M[6]-M[2]*M[5]),flip=det<0;
        for(let i=0;i<m.nv;i++){const x=m.pos[i*3],y=m.pos[i*3+1],z=m.pos[i*3+2];const j=(v+i)*3;pos[j]=M[0]*x+M[4]*y+M[8]*z+M[12];pos[j+1]=M[1]*x+M[5]*y+M[9]*z+M[13];pos[j+2]=M[2]*x+M[6]*y+M[10]*z+M[14];box.expandByPoint(p.set(pos[j],pos[j+1],pos[j+2]));
          const a=m.nm[i*4],b=m.nm[i*4+1],c=m.nm[i*4+2];let X=M[0]*a+M[4]*b+M[8]*c,Y=M[1]*a+M[5]*b+M[9]*c,Z=M[2]*a+M[6]*b+M[10]*c;const l=32767/(Math.hypot(X,Y,Z)||1);const q=(v+i)*4;nm[q]=X*l;nm[q+1]=Y*l;nm[q+2]=Z*l;nm[q+3]=m.nm[i*4+3]}
        for(let l=0;l<NL;l++){const L=lodOf(m,l);let o=cur[l];if(flip)for(let i=0;i<L.length;i+=3){I[o++]=L[i]+v;I[o++]=L[i+2]+v;I[o++]=L[i+1]+v}else for(let i=0;i<L.length;i++)I[o++]=L[i]+v;cur[l]=o}v+=m.nv}
      const at={position:new THREE.BufferAttribute(pos,3),aNM:new THREE.BufferAttribute(nm,4,true)},ix=new THREE.BufferAttribute(I,1);
      const sp=box.getBoundingSphere(new THREE.Sphere()),s={st:D.st,c:sp.center,rad:sp.radius,box,r};if(key[0]==='=')this.named.set(key.slice(1),s);s.mesh=this.add(new THREE.Mesh(this.geometry(at,ix),this.M.plain.std),'plain',opt.order||0);s.mesh.geometry.setDrawRange(...r[0]);
      if(opt.cast!==false){s.sh=this.addShadow(new THREE.Mesh(this.geometry(at,ix),this.M.plain.std),'plain');s.sh.geometry.setDrawRange(...r[2])}
      this.statics.push(s);
    }
    this.dirtyNodes=true;this.newStatics=true;return st;
  }
  reg(name,kind,a,b,sc){const id=this.kind.length;this.index.set(name,id);this.kind.push(kind);this.ga.push(a);this.gb.push(b);this.last.push({x:NaN,y:0,z:0,a:0,b:0,c:0,d:0,s:sc||null})}
  centre(g,i){const M=g.mat,o=i*16,c=g.ctr;g.cx[i*3]=M[o]*c[0]+M[o+4]*c[1]+M[o+8]*c[2]+M[o+12];g.cx[i*3+1]=M[o+1]*c[0]+M[o+5]*c[1]+M[o+9]*c[2]+M[o+13];g.cx[i*3+2]=M[o+2]*c[0]+M[o+6]*c[1]+M[o+10]*c[2]+M[o+14]}
  // world transform of a node; cheap when nothing changed. k: how much larger along its three axes, for the few that grow while they move
  node(name,p,q,k){
    const id=this.index.get(name);if(id===undefined){if(this.missing.size<400)this.missing.add(name);return}
    const L=this.last[id],x=p[0],y=p[1],z=p[2];let a=0,b=0,c=0,d=1;if(q){a=q[0];b=q[1];c=q[2];d=q[3]}
    if(L.x===x&&L.y===y&&L.z===z&&L.a===a&&L.b===b&&L.c===c&&L.d===d)return;if(k)L.s=k;
    L.x=x;L.y=y;L.z=z;L.a=a;L.b=b;L.c=c;L.d=d;this.dirtyNodes=true;
    let m,o;const g=this.ga[id],i=this.gb[id];if(this.kind[id]===2){g.position.set(x,y,z);g.quaternion.set(a,b,c,d);g.placed=true;return}
    let r00=1-2*(b*b+c*c),r01=2*(a*b-c*d),r02=2*(a*c+b*d),r10=2*(a*b+c*d),r11=1-2*(a*a+c*c),r12=2*(b*c-a*d),r20=2*(a*c-b*d),r21=2*(b*c+a*d),r22=1-2*(a*a+b*b);
    if(L.s){const s=L.s;r00*=s[0];r10*=s[0];r20*=s[0];r01*=s[1];r11*=s[1];r21*=s[1];r02*=s[2];r12*=s[2];r22*=s[2]}
    if(this.kind[id]===0){m=g.mat;o=i*16;m[o]=r00;m[o+1]=r10;m[o+2]=r20;m[o+3]=0;m[o+4]=r01;m[o+5]=r11;m[o+6]=r21;m[o+7]=0;m[o+8]=r02;m[o+9]=r12;m[o+10]=r22;m[o+11]=0;m[o+12]=x;m[o+13]=y;m[o+14]=z;m[o+15]=1;
      const k=g.ctr,j=i*3;g.cx[j]=r00*k[0]+r01*k[1]+r02*k[2]+x;g.cx[j+1]=r10*k[0]+r11*k[1]+r12*k[2]+y;g.cx[j+2]=r20*k[0]+r21*k[1]+r22*k[2]+z;g.on[i]=1;g.dirty=true;g.shDirty=true}
    else{m=this.nodeData;o=i*12;m[o]=r00;m[o+1]=r01;m[o+2]=r02;m[o+3]=x;m[o+4]=r10;m[o+5]=r11;m[o+6]=r12;m[o+7]=y;m[o+8]=r20;m[o+9]=r21;m[o+10]=r22;m[o+11]=z;this.nodeDirty=true}
  }
  // a station can stand away from its place (shift in metres), or be taken out of the picture altogether
  objectsOf(st){const o=[];for(const g of this.groups)if(g.st===st){for(const m of g.lod)if(m)o.push(m);if(g.sh)o.push(g.sh)}for(const l of[this.statics,this.dyn])for(const s of l)if(s.st===st){o.push(s.mesh);if(s.sh)o.push(s.sh)}return o}
  place(st,x,y,z){const O=this.shift.get(st);if(!O&&!x&&!y&&!z)return false;if(O&&O.x===x&&O.y===y&&O.z===z)return false;const N=O||{P:new Float32Array(24),k:-1};N.x=x;N.y=y;N.z=z;N.k=-1;this.shift.set(st,N);for(const m of this.objectsOf(st)){m.matrix.setPosition(x,y,z);m.matrixWorldNeedsUpdate=true}for(const g of this.groups)if(g.st===st){g.dirty=true;g.shDirty=true}this.dirtyNodes=true;this.moved=true;return true}
  show(st,on){if(this.gone.has(st)===!on)return;if(on)this.gone.delete(st);else{this.gone.add(st);for(const m of this.objectsOf(st))m.visible=false}for(const g of this.groups)if(g.st===st){g.dirty=true;g.shDirty=true}this.dirtyNodes=true;this.newStatics=true;this.moved=true}
  // take a station out for good (its brass is going to be cut again)
  remove(st){if(!this.stations.has(st))return;for(const o of this.objectsOf(st)){this.scene.remove(o);this.shadowScene.remove(o);o.geometry.dispose();if(o.isInstancedMesh)o.dispose();const i=this.draw.findIndex(d=>d.obj===o);if(i>=0)this.draw.splice(i,1)}
    for(const[n,id]of this.index){const g=this.ga[id];if(g&&g.st===st)this.index.delete(n)}for(const c of this.dyn)if(c.st===st)this.freeIds.push(...c.ids);
    this.groups=this.groups.filter(g=>g.st!==st);this.statics=this.statics.filter(s=>s.st!==st);this.dyn=this.dyn.filter(c=>c.st!==st);this.stations.delete(st);this.shift.delete(st);this.gone.delete(st);this.dirtyNodes=this.newStatics=this.moved=true}
  // a flat sheet with a picture on it. P: corners (lower left, lower right, upper right, upper left) in its own frame; mat: the palette's colour behind it (gloss, metal)
  texStd(tex=null){return patchMaterial(Object.assign(new THREE.MeshStandardMaterial({side:THREE.FrontSide}),{userData:{tex}}),'tex')}
  addTex(P,texture,mat,order=0){const std=this.texStd(texture),a=new THREE.Vector3(...P[0]),n=new THREE.Vector3(...P[1]).sub(a).cross(new THREE.Vector3(...P[3]).sub(a)).normalize(),nm=new Int16Array(16);for(let i=0;i<4;i++)nm.set([n.x*32767,n.y*32767,n.z*32767,this.mat(mat)*256],i*4);
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P.flat(),3));g.setAttribute('aNM',new THREE.BufferAttribute(nm,4,true));g.setAttribute('aUV',new THREE.Float32BufferAttribute([0,0,1,0,1,1,0,1],2));g.setIndex([0,1,2,0,2,3]);g.boundingSphere=new THREE.Sphere(new THREE.Vector3(),1e5);
    const o=this.add(new THREE.Mesh(g,std),'plain',order);o.material=std;const d=this.draw[this.draw.length-1];d.std=std;o.place=(p,q)=>{o.position.set(...p);if(q)o.quaternion.set(...q);o.updateMatrix();o.matrixWorldNeedsUpdate=true;this.moved=true};return o}
  // planes and eye as seen from a shifted station
  view(st){const O=this.shift.get(st);if(!O)return this.base;if(O.k!==this.tick){O.k=this.tick;const P=this.planes,Q=O.P;for(let p=0;p<24;p+=4){Q[p]=P[p];Q[p+1]=P[p+1];Q[p+2]=P[p+2];Q[p+3]=P[p+3]+P[p]*O.x+P[p+1]*O.y+P[p+2]*O.z}O.ex=this.base.ex-O.x;O.ey=this.base.ey-O.y;O.ez=this.base.ez-O.z}return O}
  get(name){const id=this.index.get(name);return id===undefined?null:this.last[id]}
  // never draw this node finer than level l (it stands behind others)
  coarse(name,l){const id=this.index.get(name);if(id===undefined||this.kind[id]!==0)return;const g=this.ga[id],i=this.gb[id];if(!g.min)g.min=new Uint8Array(g.n);if(g.min[i]!==l){g.min[i]=l;g.dirty=true;this.dirtyNodes=true}}
  // the vertices of a one-off node in its own frame
  local(name){const id=this.index.get(name);if(id===undefined)return null;const g=this.ga[id],k=this.kind[id];if(k===0)return g.lod[0].geometry.attributes.position.array;if(k===1){const j=g.ids.indexOf(this.gb[id]);return g.mesh.geometry.attributes.position.array.subarray(g.v0[j]*3,(g.v0[j]+g.vn[j])*3)}return null}
  // could anything of this station be in the picture, or throw a shadow into it? c, h: the light's box
  near(st,c0,h){if(this.gone.has(st))return false;const b=this.stations.get(st)?.box;if(!b||b.isEmpty())return true;if(!this.base)return true;const O=this.shift.get(st),P=this.view(st).P,c=O?{x:c0.x-O.x,y:c0.y-O.y,z:c0.z-O.z}:c0;let vis=true;for(let p=0;p<24&&vis;p+=4){const x=P[p]>0?b.max.x:b.min.x,y=P[p+1]>0?b.max.y:b.min.y,z=P[p+2]>0?b.max.z:b.min.z;if(P[p]*x+P[p+1]*y+P[p+2]*z+P[p+3]<-.8)vis=false}
    return vis||b.distanceToPoint(c)<h*1.5}
  radius(name){const id=this.index.get(name);if(id===undefined)return 0;const g=this.ga[id],i=this.gb[id],k=this.kind[id];if(k===0)return g.rad*g.scale[i];if(k===1)return g.rad[g.ids.indexOf(i)];return 0}
  /* ---------- culling + level of detail. eye: camera position, pv: Matrix4 projection*view, k: pixels per metre at distance 1 */
  flush(eye,pv,k,camChanged){
    const e=pv.elements,P=this.planes;// left right bottom top near far
    for(let i=0;i<6;i++){const s=i&1?-1:1,r=i>>1;let a=e[3]+s*e[r],b=e[7]+s*e[4+r],c=e[11]+s*e[8+r],d=e[15]+s*e[12+r];const l=Math.hypot(a,b,c)||1;P[i*4]=a/l;P[i*4+1]=b/l;P[i*4+2]=c/l;P[i*4+3]=d/l}
    const Q=this.tol;
    const th=LOD_ERR.map(x=>x*k/Q);const lodAt=d=>{let l=NL-1;while(l>0&&d<=th[l])l--;return l};
    this.tick=(this.tick||0)+1;this.base={P,ex:eye.x,ey:eye.y,ez:eye.z};
    if(this.nodeDirty){this.nodeTex.needsUpdate=true;this.nodeDirty=false}
    for(const g of this.groups){if(!(camChanged||g.dirty)){continue}
      g.dirty=false;if(this.gone.has(g.st))continue;const {P,ex,ey,ez}=this.view(g.st);const cnt=new Array(NL).fill(0),L=g.lod,M=g.mat,n=g.n,R=g.rad;
      for(let i=0;i<n;i++){if(!g.on[i])continue;const j=i*3,x=g.cx[j],y=g.cx[j+1],z=g.cx[j+2];const sc=g.scale[i],rr=R*sc;
        let vis=true;for(let p=0;p<24;p+=4)if(P[p]*x+P[p+1]*y+P[p+2]*z+P[p+3]<-rr){vis=false;break}
        if(!vis)continue;const dx=x-ex,dy=y-ey,dz=z-ez,d=Math.max(.02,Math.sqrt(dx*dx+dy*dy+dz*dz)-rr);
        if(rr*2*k<.8*d)continue;
        let l=lodAt(d);if(g.min&&g.min[i]>l)l=g.min[i];while(!L[l])l--;
        const A=L[l].instanceMatrix.array,o=cnt[l]++*16,s=i*16;for(let q=0;q<16;q++)A[o+q]=M[s+q];}
      for(let l=0;l<NL;l++){const im=L[l];if(!im)continue;im.count=cnt[l];im.visible=cnt[l]>0;if(cnt[l]){const a=im.instanceMatrix;a.clearUpdateRanges();a.addUpdateRange(0,cnt[l]*16);a.needsUpdate=true}}
    }
    if(camChanged||this.newStatics||this.dirtyNodes){
      for(const s of this.statics){if(this.gone.has(s.st))continue;const {P,ex,ey,ez}=this.view(s.st);let vis=true;for(let p=0;p<24;p+=4)if(P[p]*s.c.x+P[p+1]*s.c.y+P[p+2]*s.c.z+P[p+3]<-s.rad){vis=false;break}
        s.mesh.visible=vis&&!s.hidden;if(!vis)continue;const bx=s.box;const dx=Math.max(bx.min.x-ex,0,ex-bx.max.x),dy=Math.max(bx.min.y-ey,0,ey-bx.max.y),dz=Math.max(bx.min.z-ez,0,ez-bx.max.z),d=Math.sqrt(dx*dx+dy*dy+dz*dz);
        const l=lodAt(d),o=s.mesh.userData;o.fine=s.r[l];o.rough=s.r[Math.min(NL-1,l+1)]}
      for(const ch of this.dyn){if(this.gone.has(ch.st))continue;const {P,ex,ey,ez}=this.view(ch.st);let dm=1e9;const N=this.nodeData;for(let j=0;j<ch.ids.length;j++){const o=ch.ids[j]*12;if(!N[o]&&!N[o+1]&&!N[o+2])continue;const c=ch.ctr[j],x=N[o]*c[0]+N[o+1]*c[1]+N[o+2]*c[2]+N[o+3],y=N[o+4]*c[0]+N[o+5]*c[1]+N[o+6]*c[2]+N[o+7],z=N[o+8]*c[0]+N[o+9]*c[1]+N[o+10]*c[2]+N[o+11],rr=ch.rad[j];
          let vis=true;for(let p=0;p<24;p+=4)if(P[p]*x+P[p+1]*y+P[p+2]*z+P[p+3]<-rr){vis=false;break}if(!vis)continue;const dx=x-ex,dy=y-ey,dz=z-ez,d=Math.sqrt(dx*dx+dy*dy+dz*dz)-rr;if(d<dm)dm=d}
        ch.mesh.visible=dm<1e9;if(dm===1e9)continue;const l=lodAt(dm),o=ch.mesh.userData;o.fine=ch.r[l];o.rough=ch.r[Math.min(NL-1,l+1)]}
      this.newStatics=false}
    this.dirtyNodes=false;
  }
  /* ---------- shadow casters: centre c, half size h of the light's box, texel size */
  flushShadow(c0,h,texel,force){
    const at=st=>{const O=this.shift.get(st);return O?{x:c0.x-O.x,y:c0.y-O.y,z:c0.z-O.z}:c0};
    const want=texel>.0042?5:texel>.002?4:texel>.001?3:texel>.00045?2:texel>.00015?1:0;
    for(const g of this.groups){if(!g.sh||!(force||g.shDirty))continue;g.shDirty=false;if(this.gone.has(g.st)){g.sh.visible=false;continue}let n=0;const A=g.sh.instanceMatrix.array,M=g.mat,c=at(g.st);
      if(g.rad>texel*.7)for(let i=0;i<g.n;i++){if(!g.on[i])continue;const j=i*3,dx=g.cx[j]-c.x,dy=g.cx[j+1]-c.y,dz=g.cx[j+2]-c.z;const rr=h*1.8+g.rad;if(dx*dx+dy*dy+dz*dz>rr*rr)continue;const o=n++*16,s=i*16;for(let q=0;q<16;q++)A[o+q]=M[s+q]}
      g.sh.count=n;g.sh.visible=n>0;if(n){const a=g.sh.instanceMatrix;a.clearUpdateRanges();a.addUpdateRange(0,n*16);a.needsUpdate=true}
      g.sh.geometry.setDrawRange(...g.r[want])}
    if(force){for(const s of this.statics)if(s.sh){if(this.gone.has(s.st)){s.sh.visible=false;continue}s.sh.visible=s.c.distanceTo(at(s.st))<h*1.8+s.rad;s.sh.geometry.setDrawRange(...s.r[want])}
      for(const d of this.dyn)if(d.sh){if(this.gone.has(d.st)){d.sh.visible=false;continue}const c=at(d.st);d.sh.geometry.setDrawRange(...d.r[want]);const N=this.nodeData;let on=false;for(let j=0;j<d.ids.length&&!on;j++){const o=d.ids[j]*12,k=d.ctr[j];const dx=N[o]*k[0]+N[o+1]*k[1]+N[o+2]*k[2]+N[o+3]-c.x,dy=N[o+4]*k[0]+N[o+5]*k[1]+N[o+6]*k[2]+N[o+7]-c.y,dz=N[o+8]*k[0]+N[o+9]*k[1]+N[o+10]*k[2]+N[o+11]-c.z,rr=h*1.8+d.rad[j];on=dx*dx+dy*dy+dz*dz<rr*rr}d.sh.visible=on}}
  }
}

/* ------------------------------------------------------------------ cords: one instanced six sided tube, centre lines in a buffer */
export class Cords{
  constructor(world,cap=40000){
    this.world=world;this.cap=cap;this.n=0;const K=6,pos=[],ix=[];
    for(let e=0;e<2;e++)for(let k=0;k<K;k++){const a=2*Math.PI*k/K;pos.push(Math.cos(a),Math.sin(a),e)}
    for(let k=0;k<K;k++){const a=k,b=(k+1)%K;ix.push(a,b,K+b,a,K+b,K+a)}
    const g=this.geo=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(ix);
    this.arr=new Float32Array((cap+4)*4);this.buf=new THREE.InstancedInterleavedBuffer(this.arr,4,1);this.buf.setUsage(THREE.DynamicDrawUsage);
    'iA iB iC iD'.split(' ').forEach((n,i)=>g.setAttribute(n,new THREE.InterleavedBufferAttribute(this.buf,4,i*4)));
    this.sarr=new Float32Array(cap+4);this.sbuf=new THREE.InstancedInterleavedBuffer(this.sarr,1,1);this.sbuf.setUsage(THREE.DynamicDrawUsage);g.setAttribute('iS0',new THREE.InterleavedBufferAttribute(this.sbuf,1,1));g.setAttribute('iS1',new THREE.InterleavedBufferAttribute(this.sbuf,1,2));
    g.setAttribute('aNM',new THREE.Float32BufferAttribute(new Float32Array(pos.length/3*4),4));
    g.instanceCount=0;g.boundingSphere=new THREE.Sphere(new THREE.Vector3(),1e5);
    this.mesh=world.add(new THREE.Mesh(g,world.M.cord.std),'cord');this.sh=world.addShadow(new THREE.Mesh(g,world.M.cord.std),'cord');this.matCache=new Map();
  }
  begin(){this.n=0}
  add(pts,r,mat){
    let m=this.matCache.get(mat);if(m===undefined){m=this.world.mat(mat);this.matCache.set(mat,m)}
    const A=this.arr,n=pts.length;if(n<2)return;if(this.n+n+2>this.cap){if(!this.full){this.full=true;console.warn('too many cord points',mat)}return}let i=this.n,o=i*4,s=0;const w=m+Math.min(.49,r);
    const a=pts[0],b=pts[1];A[o]=2*a[0]-b[0];A[o+1]=2*a[1]-b[1];A[o+2]=2*a[2]-b[2];A[o+3]=m;this.sarr[i]=0;o+=4;i++;
    let px=a[0],py=a[1],pz=a[2];
    for(let k=0;k<n;k++){const p=pts[k],x=p[0],y=p[1],z=p[2];A[o]=x;A[o+1]=y;A[o+2]=z;A[o+3]=w;s+=Math.sqrt((x-px)*(x-px)+(y-py)*(y-py)+(z-pz)*(z-pz));this.sarr[i]=s;px=x;py=y;pz=z;o+=4;i++}
    const c=pts[n-1],d=pts[n-2];A[o]=2*c[0]-d[0];A[o+1]=2*c[1]-d[1];A[o+2]=2*c[2]-d[2];A[o+3]=m;this.sarr[i]=s;i++;this.n=i;
  }
  // draw only the cords among the first n points (null: all of them)
  upTo(n){this.geo.instanceCount=Math.max(0,(n??this.n)-3)}
  end(){const n=this.n;this.upTo(null);this.buf.clearUpdateRanges();this.buf.addUpdateRange(0,n*4);this.buf.needsUpdate=true;this.sbuf.clearUpdateRanges();this.sbuf.addUpdateRange(0,n);this.sbuf.needsUpdate=true}
}
