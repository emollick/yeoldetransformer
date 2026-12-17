// stage.js: renderer, light, the reflected room, shadows that follow the view, ambient occlusion, adaptive quality.
import * as THREE from 'three';
import {World,Cords,shared} from './engine.js';

// the gallery (same dimensions as station G)
export const ROOM={XL:-8.6,XR:10.4,YB:4.2,YF:-17.6,ZC:7.4,WY:[1.9,-1.9,-5.7,-9.5,-13.3],FX:[-5.6,-1.7,2.2,6.1],LAY:[-5.6,6.6,-6.6,-3.4],LAMPX:[-5.2,-2.5,.2,2.9,5.6],LAMPY:-2.7,LAMPZ:6.02};

// a little more contrast and colour than plain AgX (the film uses Blender's AgX, medium high contrast)
THREE.ShaderChunk.tonemapping_pars_fragment=THREE.ShaderChunk.tonemapping_pars_fragment.replace('color = agxDefaultContrastApprox( color );','color=(color-.4)*1.2+.4;color = agxDefaultContrastApprox( clamp(color,0.,1.) );{float l=dot(color,vec3(.2126,.7152,.0722));color=max(vec3(0.),l+(color-l)*1.1);}');
export class Stage{
  constructor(canvas,{lite=false,quality=null}={}){
    this.canvas=canvas;this.lite=lite;
    const r=this.renderer=new THREE.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance',stencil:false});
    r.toneMapping=THREE.AgXToneMapping;r.toneMappingExposure=1;r.outputColorSpace=THREE.SRGBColorSpace;r.info.autoReset=false;
    r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFShadowMap;r.shadowMap.autoUpdate=false;
    this.scene=new THREE.Scene();this.shadowScene=new THREE.Scene();this.camera=new THREE.PerspectiveCamera(30,1,.02,60);this.camera.up.set(0,0,1);
    // casters live in their own scene: the shadow pass renders that one
    const orig=r.shadowMap.render;r.shadowMap.render=(lights,scene,cam)=>{if(r.shadowMap.needsUpdate){this.shadowScene.updateMatrixWorld();orig.call(r.shadowMap,lights,this.shadowScene,this._allCam)}};
    this._allCam=new THREE.OrthographicCamera();
    this.sun=new THREE.DirectionalLight(0xffffff,2);this.sun.castShadow=true;this.sun.shadow.bias=-.0002;this.sun.shadow.normalBias=.004;this.sun.shadow.radius=2.2;this.scene.add(this.sun,this.sun.target);
    this.sun2=this.sun.clone();this.sun2.shadow.mapSize.set(2048,2048);this.sun2.visible=false;this.scene.add(this.sun2,this.sun2.target);this.sh2={shC:new THREE.Vector3(1e9,0,0),shH:0,forceShadow:true};this.two=null;
    this.fill=new THREE.DirectionalLight(0xffffff,.4);this.scene.add(this.fill,this.fill.target);
    this.candle=new THREE.PointLight(0xffa04a,.16,3,2);this.candle.position.set(-2.405,-1.66,.842);this.candle.visible=false;this.scene.add(this.candle);
    this.pv=new THREE.Matrix4();this._v=new THREE.Vector3();this.last={e:null};this.shC=new THREE.Vector3(1e9,0,0);this.shH=0;this.frameN=0;
    this.wide=[.2,0,2.4];this.tea=true;this.q=quality??(lite?1:3);this.dpr=1;this.setQuality(this.q,true);
    this.initAO();
  }
  init(mats){this.world=new World(this.scene,this.shadowScene,mats);this.cords=new Cords(this.world);return this.world}
  /* the shader programs. The first time a browser meets this page they take the graphics driver many seconds. Left to the first picture they would be made one after the other, and the page
     would stand still for as long; asked for here, while the parts are still on their way, they are made side by side and the page stays awake. night: the look they are for; on(k): how far, 0..1 */
  prepare(night,on=()=>{}){
    const r=this.renderer,S=this.scene,M=this.world.M,K=Object.values(M),g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute([0,0,0],3));
    const make=(rt,list,scene=S,cam=this.camera)=>{const G=new THREE.Group();for(const [m,many] of list)G.add(many?new THREE.InstancedMesh(g,m,1):new THREE.Mesh(g,m));r.setRenderTarget(rt);r.compile(G,cam,scene)},all=k=>[...K.map(m=>[m[k]]),[M.plain[k],true]];
    const lit=f=>{const c=this.candle,was=c.visible;c.visible=night;f();c.visible=was;r.setRenderTarget(null)};if(!this.env)this.reflect(night); // the number of lights is part of a program
    for(const m of K)m.dep.side=m.std.side===THREE.DoubleSide?THREE.DoubleSide:THREE.BackSide; // as the shadow pass sets it
    lit(()=>{make(null,[...all('std'),[this.world.texStd()],[this.steam()]]);make(this.preRT,all('dep'))});
    const ao=()=>lit(()=>{make(this.preRT,all('pre'));make(this.aoRT,[[this.aoMat],[this.blMat]],this.fsScene,this.fsCam)});if(this.Q.ao)ao(); // a phone draws no ambient occlusion, so nobody waits for these there
    return new Promise(done=>{const t0=performance.now(),look=()=>{const P=r.info.programs;let n=0;for(const p of P)if(p.isReady())n++;on(n/P.length);if(n<P.length&&performance.now()-t0<4e4){setTimeout(look,50);return}if(!this.Q.ao)ao();done()};look()})}
  /* quality 0..3 */
  setQuality(q,first){this.q=q;const L=[{d:.75,ao:0,sh:1024},{d:1,ao:0,sh:2048},{d:1.35,ao:1,sh:2048},{d:1.75,ao:1,sh:4096}][q];this.Q=L;
    const m=L.sh;if(this.sun.shadow.mapSize.x!==m){this.sun.shadow.mapSize.set(m,m);if(this.sun.shadow.map){this.sun.shadow.map.dispose();this.sun.shadow.map=null}}
    this.forceShadow=true;if(!first){this.fit=true;this.dirty=true}}
  // with or without the tea table and the rope in front of the machine. The candle's light only goes to nothing: with one light less, all shader programs would have to be made again
  dress(on){this.tea=on;this.candle.intensity=on?.16:0;this.world.show('Gt',on);this.dirty=true}
  // send a station's geometry to the graphics card before it is needed, so that nothing stutters when it appears: one triangle of each part, drawn where nobody sees it, with the small materials of the pass for the ambient occlusion
  warm(st){const W=this.world,S=this.scene,o=W.objectsOf(st).filter(m=>m.parent===S);if(!o.length)return;const v=S.children.map(c=>c.visible),bg=S.background,r=this.renderer,t=this._tiny||(this._tiny=new THREE.WebGLRenderTarget(2,2));
    W.pass(true);const R=o.map(m=>({...m.geometry.drawRange}));S.children.forEach(c=>{if(c.isMesh)c.visible=false});o.forEach(m=>{m.visible=true;m.geometry.setDrawRange(0,3)});S.background=null;
    try{r.setRenderTarget(t);r.render(S,this.camera)}finally{r.setRenderTarget(null);S.background=bg;o.forEach((m,i)=>m.geometry.setDrawRange(R[i].start,R[i].count));W.pass(false);S.children.forEach((c,i)=>{c.visible=v[i]});this.dirty=true}}
  resize(w,h){this.w=w;this.h=h;this.camera.aspect=w/h;this.camera.updateProjectionMatrix();this.fit=true;this.dirty=true}
  // a new size empties the canvas, so it is only taken up at the start of the frame that fills it again
  fitNow(){this.fit=false;const {w,h}=this,d=Math.min(window.devicePixelRatio||1,this.Q.d);this.dpr=d;this.renderer.setPixelRatio(d);this.renderer.setSize(w,h,false);
    const W=Math.max(1,Math.floor(w*d)),Hh=Math.max(1,Math.floor(h*d));shared.uRes.value.set(W,Hh);const a=Math.max(1,W>>1),b=Math.max(1,Hh>>1);this.preRT.setSize(a,b);this.aoRT.setSize(a,b);this.blRT.setSize(a,b);this.aoDone=false;this.sizeChanged=true}
  aoTargets(){
    const o={minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter},mk=()=>new THREE.WebGLRenderTarget(4,4,{...o,type:THREE.HalfFloatType,format:THREE.RGFormat,depthBuffer:false});
    return {pre:new THREE.WebGLRenderTarget(4,4,{...o,depthTexture:new THREE.DepthTexture(4,4,THREE.UnsignedIntType)}),ao:mk(),bl:mk()}}
  initAO(){
    const T=this.in1=this.aoTargets();this.preRT=T.pre;this.aoRT=T.ao;this.blRT=T.bl;
    const tri=new THREE.BufferGeometry();tri.setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,3,-1,0,-1,3,0],3));tri.boundingSphere=new THREE.Sphere(new THREE.Vector3(),1e5);
    const vs='varying vec2 vUv;void main(){vUv=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}';
    this.aoMat=new THREE.ShaderMaterial({vertexShader:vs,depthTest:false,depthWrite:false,uniforms:{tD:{value:this.preRT.depthTexture},tN:{value:this.preRT.texture},uNF:{value:new THREE.Vector2()},uT:{value:new THREE.Vector2()},uS:{value:new THREE.Vector2()}},fragmentShader:/*glsl*/`
      varying vec2 vUv;uniform highp sampler2D tD;uniform sampler2D tN;uniform vec2 uNF,uT,uS;
      float vz(vec2 u){float d=texture2D(tD,u).r;return uNF.x*uNF.y/((uNF.y-uNF.x)*d-uNF.y);} // negative
      vec3 vp(vec2 u){float z=vz(u);return vec3((u*2.-1.+uS)*uT*-z,z);}
      void main(){
        float d=texture2D(tD,vUv).r;if(d>=.99999){gl_FragColor=vec4(1.,uNF.y,0.,1.);return;}
        vec3 P=vp(vUv),N=normalize(texture2D(tN,vUv).xyz*2.-1.);float z=-P.z;
        float R=clamp(.05*z,.035,.5);float rpx=R/(2.*uT.y*z); // in v units
        float rot=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2831853;
        float s=0.;vec2 asp=vec2(uT.y/uT.x,1.);const int NS=14;float R2=R*R;
        for(int i=0;i<NS;i++){float a=(float(i)+.5)/float(NS);float r=a*a*.85+.15*a;float th=rot+float(i)*2.3999632*1.0;vec2 o=vec2(cos(th),sin(th))*r*rpx*2.*asp*.5*2.*.5;
          vec3 v=vp(vUv+o)-P;float vv=dot(v,v),vn=dot(v,N);float f=max(1.-vv/R2,0.);s+=f*f*max((vn-.0012*z-.0006)/sqrt(vv+1e-6),0.)*(.6+.8*a);}
        float ao=clamp(1.-s*2.1/float(NS),0.,1.);
        gl_FragColor=vec4(ao,z,0.,1.);}`});
    this.blMat=new THREE.ShaderMaterial({vertexShader:vs,depthTest:false,depthWrite:false,uniforms:{tA:{value:this.aoRT.texture}},fragmentShader:/*glsl*/`
      varying vec2 vUv;uniform sampler2D tA;
      void main(){ivec2 c=ivec2(gl_FragCoord.xy);vec2 m=texelFetch(tA,c,0).rg;float s=0.,w=0.;ivec2 mx=textureSize(tA,0)-1;
        for(int y=-2;y<=2;y++)for(int x=-2;x<=2;x++){vec2 t=texelFetch(tA,clamp(c+ivec2(x,y),ivec2(0),mx),0).rg;float k=max(0.,1.-abs(t.g-m.g)/(.015*m.g+.004));s+=t.r*k;w+=k;}
        gl_FragColor=vec4(s/max(w,1e-4),m.g,0.,1.);}`});
    this.fsMesh=new THREE.Mesh(tri,this.aoMat);this.fsMesh.frustumCulled=false;this.fsScene=new THREE.Scene();this.fsScene.add(this.fsMesh);this.fsCam=new THREE.OrthographicCamera(-1,1,1,-1,0,1);
    shared.uAO.value=this.blRT.texture;
  }
  /* what the metal reflects: the gallery, simplified, in HDR */
  makeEnv(night){
    const s=new THREE.Scene(),R=ROOM;const B=(c,k=1)=>new THREE.MeshBasicMaterial({color:new THREE.Color().setRGB(c[0]*k,c[1]*k,c[2]*k),side:THREE.DoubleSide});
    const box=(x0,x1,y0,y1,z0,z1,m)=>{const g=new THREE.BoxGeometry(x1-x0,y1-y0,z1-z0);const o=new THREE.Mesh(g,m);o.position.set((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);s.add(o);return o};
    const day=!night;
    const wall=day?[.27,.255,.225]:[.10,.075,.05],wall2=day?[.15,.148,.14]:[.06,.05,.04],floor=day?[.215,.2,.17]:[.05,.036,.026],ceil=day?[.40,.39,.37]:[.07,.055,.04],wains=day?[.045,.048,.043]:[.025,.022,.018];
    box(R.XL-.1,R.XL,R.YF,R.YB,0,R.ZC,B(wall2));box(R.XR,R.XR+.1,R.YF,R.YB,0,R.ZC,B(wall));box(R.XL,R.XR,R.YB,R.YB+.1,0,R.ZC,B(wall));box(R.XL,R.XR,R.YF-.1,R.YF,0,R.ZC,B(wall2));
    box(R.XL,R.XR,R.YF,R.YB,-.1,0,B(floor));box(R.XL,R.XR,R.YF,R.YB,R.ZC,R.ZC+.1,B(ceil));
    for(const [x0,x1,y0,y1] of [[R.XL,R.XL+.05,R.YF,R.YB],[R.XR-.05,R.XR,R.YF,R.YB],[R.XL,R.XR,R.YB-.05,R.YB],[R.XL,R.XR,R.YF,R.YF+.05]])box(x0,x1,y0,y1,0,1.14,B(wains));
    // windows: left wall and the wall behind the camera. The panes get brighter upwards
    const sky=day?[[7.0,7.3,7.8],[12.5,12.9,13.4]]:[[.05,.08,.16],[.07,.11,.22]];const bar=B(day?[.05,.055,.05]:[.01,.01,.01]);
    const win=(c,left)=>{const N=6;for(let k=0;k<N;k++){const z0=1.28+(4.55+.85-1.28)*k/N,z1=1.28+(4.55+.85-1.28)*(k+1)/N,f=k/(N-1),col=[0,1,2].map(i=>sky[0][i]*(1-f)+sky[1][i]*f),m=B(col);const w=(k===N-1?1.0:1.35);
        left?box(R.XL+.02,R.XL+.06,c-w,c+w,z0+.02,z1-.02,m):box(c-w,c+w,R.YF+.02,R.YF+.06,z0+.02,z1-.02,m)}
      for(const d of[-.35,.35])left?box(R.XL+.07,R.XL+.1,c+d-.03,c+d+.03,1.28,5.4,bar):box(c+d-.03,c+d+.03,R.YF+.07,R.YF+.1,1.28,5.4,bar)};
    R.WY.forEach(c=>win(c,true));R.FX.forEach(c=>win(c,false));
    // laylight
    {const [x0,x1,y0,y1]=R.LAY;const n=6;for(let i=0;i<n;i++)box(x0+(x1-x0)*i/n+.05,x0+(x1-x0)*(i+1)/n-.05,y0,y1,R.ZC-.06,R.ZC-.02,B(day?[9.2,9.5,9.9]:[.04,.06,.11]))}
    // lamps
    for(const x of R.LAMPX){const g=new THREE.SphereGeometry(.17,12,8);const o=new THREE.Mesh(g,B(day?[1.1,1.0,.85]:[95,58,24]));o.position.set(x,R.LAMPY,R.LAMPZ);s.add(o);
      if(night){const c=new THREE.Mesh(new THREE.ConeGeometry(.42,.2,20,1,true).rotateX(Math.PI/2),B([6,3.6,1.6]));c.position.set(x,R.LAMPY,R.LAMPZ+.12);s.add(c)}}
    if(night){const o=box(-6.4,6.4,R.LAMPY-.5,R.LAMPY+.5,R.ZC-.06,R.ZC-.02,B([.9,.58,.28]))}
    // a tall dark figure's worth of contrast on the right, so curved metal gets an edge
    box(R.XR-.2,R.XR-.1,-9,-5.5,0,4.6,B(day?[.05,.05,.045]:[.01,.01,.01]));box(R.XR-.2,R.XR-.1,-3.2,-1.2,1.6,4.4,B(day?[2.2,2.15,2.05]:[.02,.02,.03]));
    s.rotation.set(0,0,0);s.position.set(0,1.2,-2.3); // capture from about the machine's middle
    const p=new THREE.PMREMGenerator(this.renderer);const t=p.fromScene(s,.012,.1,60).texture;p.dispose();s.traverse(o=>{o.geometry?.dispose();o.material?.dispose()});return t;
  }
  reflect(night){if(this.env&&this.envOf===night)return;if(this.env)this.env.dispose();this.envOf=night;this.scene.environment=this.env=this.makeEnv(night)}
  setTheme(night){
    this.night=night;shared.uNight.value=night?1:0;this.reflect(night);this.scene.environmentIntensity=night?1.5:.62;
    if(night){this.sun.color.setRGB(1,.72,.42);this.sun.intensity=1.5;this.sunDir=new THREE.Vector3(-.12,-.62,1).normalize();this.fill.color.setRGB(.35,.5,.9);this.fill.intensity=.22;this.fill.position.set(-8,-6,4);this.renderer.toneMappingExposure=1.24}
    else{this.sun.color.setRGB(1,.955,.88);this.sun.intensity=1.9;this.sunDir=new THREE.Vector3(-.72,-.62,.78).normalize();this.fill.color.setRGB(.8,.88,1);this.fill.intensity=.5;this.fill.position.set(6,-7,4);this.renderer.toneMappingExposure=.74}
    const W=this.world,sh=shared;
    if(night){sh.uWin.value.set(.035,.05,.095);sh.uLay.value.set(.02,.03,.055);sh.uAmb.value.set(.020,.015,.011);sh.uLamp.value.set(1.75,1.02,.46);sh.uSun.value.set(0,0,0);sh.uRoomD.value=.22}
    else{sh.uWin.value.set(1.4,1.37,1.3);sh.uLay.value.set(1,1.03,1.06);sh.uAmb.value.set(.15,.146,.138);sh.uLamp.value.set(0,0,0);sh.uSun.value.set(3.9,3.3,2.5);sh.uRoomD.value=1}
    W.setMat('green',{color:[.0075,.040,.0245],rough:.26,coat:.5});
    const tone=(n,k)=>{const m=W.mats.find(m=>m.name===n);if(m)W.setMat(n,{color:m.color.map((c,i)=>c*(k[i]??k))})};tone('G.field',night?[.54,.587,.607]:[.353,.405,.457]);tone('G.wain',night?1:.75); // the walls: the model's own colours, set down for this room's brighter light so that they read as in the film
    W.setMat('G.sky',{color:[0,0,0],emit:night?[.010,.017,.042]:[3.4,3.6,3.8]});W.setMat('G.laysky',{color:[0,0,0],emit:night?[.004,.0052,.0075]:[.62,.69,.78]});W.setMat('G.opal',{emit:night?[7.5,4.6,2.2]:[0,0,0]});W.setMat('G.glow',{color:[0,0,0],emit:night?[1.25,.74,.33]:[.95,.64,.36]});W.setMat('G.flame',{color:[0,0,0],emit:[17,9,3]});
    this.candle.visible=night;this.candle.intensity=this.tea?.16:0;const fl=W.named.get('G.flame');if(fl){fl.hidden=!night;W.newStatics=true}
    if(this.steamMat){const c=night?[1.2,.94,.7]:[1.62,1.6,1.54];this.steamMat.uniforms.uCol.value.setRGB(...c)}
    this.scene.background=new THREE.Color().setRGB(...(night?[.012,.012,.013]:[.62,.60,.55]));
    this.forceShadow=true;this.dirty=true;
  }
  /* vapour over the cup: six ribbons, attached to the rising air where st_G.js has put the G.steam nodes (height: the scroll; angles: a slow drift). As they climb they widen,
     wander, lean in the draught and part round the dial, as in look.py's steam(); every function of z along a ribbon has the period of the scroll, so nothing jumps */
  dressSteam(list){if(!list.length)return;const m=this.steam(),NP=4,NR=24,M=12,n=NP*NR,pos=[],ix=[];for(let i=0;i<=n;i++)for(let j=0;j<=M;j++)pos.push(i/NR*.16,j/M*2*Math.PI,0);for(let i=0;i<n;i++)for(let j=0;j<M;j++){const a=i*(M+1)+j,b=a+M+1;ix.push(a,a+1,b+1,a,b+1,b)}
    const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));geo.setIndex(ix);geo.boundingSphere=new THREE.Sphere(new THREE.Vector3(),9);
    list.forEach(o=>{const i=+o.name.slice(7);o.geometry=geo;o.material=m;o.renderOrder=10;o.onBeforeRender=()=>{const p=o.position,q=o.quaternion,U=m.uniforms;U.uN.value.set(Math.atan2(p.y+1.63,p.x+2.245),2*Math.atan2(q.z,q.w),Math.min(1,Math.max(0,(p.z-.7645)/.16+1)),i);U.uP.value=this.steamP[i];m.uniformsNeedUpdate=true};this.scene.add(o)});this.hideInPre=list}
  steam(){
    if(this.steamMat)return this.steamMat;const P=this.steamP=[[4.848,.597,1.6768,3.3409,.3339,4.5388,.0946,.006293],[3.2504,.1897,4.9267,1.1144,4.3841,.0103,1.6898,.007259],[3.6605,4.2738,3.0603,3.0538,2.1698,5.2382,1.6456,.006055],[5.6949,5.3495,.2879,1.4205,1.5364,4.6062,3.1098,.007287],[2.8165,2.855,5.9366,4.5363,5.0889,.558,2.5737,.007328],[5.4694,5.0647,5.7284,.0106,.1538,2.0158,4.9897,.007585]];
    return this.steamMat=new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{uT:{value:1},uCol:{value:new THREE.Color(.86,.85,.82)},uK:{value:.8},uN:{value:new THREE.Vector4()},uP:{value:P[0]}},
    vertexShader:`uniform float uT,uP[8];uniform vec4 uN;varying vec3 vN,vW,vR;varying float vH;const float LAM=.16,TAU=6.2831853,CX=-2.245,CY=-1.63,ZT=.7645;
     float ss(float x){x=clamp(x,0.,1.);return x*x*(3.-2.*x);}
     float top(){return uT<=.151?0.:.07+.29*ss((uT-.15)/.85);}
     vec3 at(float z,float th,out vec3 dth,out float h){float A=uN.x,B=uN.y,u=uN.z,i=uN.w,q=TAU*z/LAM,t=top();h=z+(u-1.)*LAM;float on=h<t&&h>-.008?1.:0.;h=clamp(h,-.008,t);float p=max(h,0.),g=.35+p/.11;
      float a0=TAU*(i+.5)/6.+.30*sin(A),r=.0235+.004*sin(B),sp=1.+1.6*p,sy=i<2.5?1.:-1.;
      float x=r*cos(a0)*sp+g*(.0062*sin(q+uP[0]+A)+.0030*sin(2.*q+uP[1]-B))+.40*p*ss(p/.24),y=r*sin(a0)*sp+g*(.0052*cos(q+uP[2]-A)+.0026*cos(2.*q+uP[3]+B))+sy*.024*ss((p-.03)/.09);
      float a=uP[4]+1.3*sin(q+uP[1])+.5*sin(2.*q+uP[5])+A,w=(uP[7]+.062*p)*(1.+.42*sin(q+uP[2])+.20*sin(3.*q+uP[4]))*on,d=w*(.36+.16*sin(2.*q+uP[6])),c=cos(th),s=sin(th),ca=cos(a),sa=sin(a);
      dth=vec3(-w*s*ca-d*c*sa,-w*s*sa+d*c*ca,0.);return vec3(CX+x+w*c*ca-d*s*sa,CY+y+w*c*sa+d*s*ca,ZT+h);}
     void main(){vec3 t,t2;float h,h2;vec3 p=at(position.x,position.y,t,h),p2=at(position.x+.002,position.y,t2,h2);vN=cross(t,vec3(p2.xy-p.xy,.002));if(dot(vN,vN)<1e-20)vN=vec3(0.,0.,1.);vN=normalize(vN);vW=p;vH=h;
      float al=TAU*position.x/LAM,be=position.y;vR=vec3(cos(al)*.6+cos(be)*.45,sin(al)*.6+sin(be)*.45,sin(al)*.3)+vec3(uN.w*6.17,uN.w*2.3,0.);
      gl_Position=uT<=.151?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*vec4(p,1.);}`,
    fragmentShader:`varying vec3 vN,vW,vR;varying float vH;uniform float uT,uK;uniform vec3 uCol;
     float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
     float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
     void main(){vec3 q=vR*2.3+40.;q+=.6*(n3(q+7.7)-.5);float n=(n3(q)+.55*n3(q*2.+3.1)+.30*n3(q*4.+9.2))/1.85,top=.07+.29*smoothstep(.15,1.,uT);
      float a=mix(.06,1.,smoothstep(.30,.72,n))*smoothstep(0.,.020,vH)*(1.-smoothstep(.18,1.,vH/top));float nv=max(dot(normalize(vN),normalize(cameraPosition-vW)),0.);
      a*=pow(nv,2.1)*uK*smoothstep(.15,.80,uT);a=1.-pow(1.-a,2.4);gl_FragColor=vec4(uCol,a);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
     }`});}
  shadowFor(target,dist,sun=this.sun,o=this){ // the light's box follows what is being looked at, snapped to texels so that it does not swim. o: where its place is kept
    const size=Math.min(8.2,Math.max(.8,dist*.62)),step=Math.pow(1.25,Math.ceil(Math.log(size)/Math.log(1.25)));const h=Math.min(8.2,step);const tx=2*h/sun.shadow.mapSize.x;
    const c=this._v.copy(target);if(h>6&&o===this)c.set(...this.wide);
    const up=new THREE.Vector3(0,0,1),f=this.sunDir,rx=new THREE.Vector3().crossVectors(up,f).normalize(),uy=new THREE.Vector3().crossVectors(f,rx);
    const g=h*.22,a=Math.round(c.dot(rx)/g)*g,b=Math.round(c.dot(uy)/g)*g,d=c.dot(f);const C=new THREE.Vector3().addScaledVector(rx,Math.round(a/tx)*tx).addScaledVector(uy,Math.round(b/tx)*tx).addScaledVector(f,Math.round(d));
    const moved=C.distanceTo(o.shC)>1e-6||h!==o.shH;
    if(moved||o.forceShadow){o.shC.copy(C);o.shH=h;const s=sun,k=s.shadow.camera;s.position.copy(C).addScaledVector(f,18);s.target.position.copy(C);s.target.updateMatrixWorld();s.updateMatrixWorld();k.left=-h*1.12;k.right=h*1.12;k.bottom=-h*1.12;k.top=h*1.12;k.near=1;k.far=40;k.updateProjectionMatrix();s.shadow.normalBias=Math.min(.02,tx*1.3);s.shadow.bias=-.00004-tx*.02;s.shadow.radius=Math.min(3.2,Math.max(1.2,.012/tx))}
    o.texel=tx;return moved||o.forceShadow;
  }
  get late(){return this.shPending||!!(this.two&&this.two.open>0&&this.sh2.pend)} // a shadow is still that of an earlier picture
  // depth (distance along the view) of what is drawn at a world point's place on screen, from the last ambient occlusion pass; null if unknown
  depthAt(p){if(!this.Q.ao||!this.aoDone)return null;const e=this.pv.elements,w=e[3]*p.x+e[7]*p.y+e[11]*p.z+e[15];if(w<=0)return null;const x=((e[0]*p.x+e[4]*p.y+e[8]*p.z+e[12])/w*.5+.5)*this.blRT.width,y=((e[1]*p.x+e[5]*p.y+e[9]*p.z+e[13])/w*.5+.5)*this.blRT.height;
    const X=Math.floor(x),Y=Math.floor(y);if(X<0||Y<0||X>=this.blRT.width||Y>=this.blRT.height)return null;const b=this._px||(this._px=new Float32Array(4)),r=this.renderer,gl=r.getContext();try{r.setRenderTarget(this.blRT);gl.readPixels(X,Y,1,1,gl.RGBA,gl.FLOAT,b);r.setRenderTarget(null)}catch(_){return null}return b[1]}
  render({target,dist,moved}){ // moved: some node changed
    if(this.fit)this.fitNow();const r=this.renderer,cam=this.camera,W=this.world;cam.updateMatrixWorld();this.pv.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);
    const e=this.pv.elements.slice().join();const camChanged=e!==this.last.e||this.sizeChanged;this.last.e=e;this.sizeChanged=false;
    const k=this.h*this.dpr/(2*Math.tan(cam.fov*Math.PI/360));
    const shMoved=this.shadowFor(target,dist);this.frameN++;
    if(moved)this.shPending=true;
    const every=this.q>=3?2:3;
    if(shMoved||(this.shPending&&this.frameN%every===0)){W.flushShadow(this.shC,this.shH,this.texel,shMoved||this.newStation);this.newStation=false;r.shadowMap.needsUpdate=true;this.shPending=false;this.forceShadow=false}
    W.tol=[1.4,.9,.7,.5][this.q];W.flush(cam.position,this.pv,k,camChanged||this.lastQ!==this.q);this.lastQ=this.q;if(!this.Q.ao)W.pass(false);
    r.info.reset();
    shared.uAOOn.value=0;
    const two=this.two&&this.two.open>0?this.two:null;this.cords.upTo(two?two.cords:null);
    if(this.Q.ao){this.occlude(cam,this.in1);this.aoDone=true}
    r.setRenderTarget(null);r.render(this.scene,cam);
    if(two){this.cords.upTo(null);this.inset(two,moved)}
  }
  // the half sized passes before the picture itself: depth and surface directions, how open each place is, and a blur. T: their targets
  occlude(cam,T){
    const r=this.renderer,W=this.world,A=this.aoMat.uniforms,bg=this.scene.background;W.pass(true);this.scene.background=null;
    if(this.hideInPre)for(const o of this.hideInPre){o._v=o.visible;o.visible=false}
    r.setRenderTarget(T.pre);r.setClearColor(0x8080ff,1);r.clear();r.render(this.scene,cam);this.scene.background=bg;
    W.pass(false);if(this.hideInPre)for(const o of this.hideInPre)o.visible=o._v;
    const pe=cam.projectionMatrix.elements;A.tD.value=T.pre.depthTexture;A.tN.value=T.pre.texture;A.uNF.value.set(cam.near,cam.far);A.uT.value.set(1/pe[0],1/pe[5]);A.uS.value.set(pe[8],pe[9]);
    this.fsMesh.material=this.aoMat;r.setRenderTarget(T.ao);r.render(this.fsScene,this.fsCam);
    this.blMat.uniforms.tA.value=T.ao.texture;this.fsMesh.material=this.blMat;r.setRenderTarget(T.bl);r.render(this.fsScene,this.fsCam);
    shared.uAO.value=T.bl.texture;shared.uAOOn.value=1;
  }
  /* a second picture in a part of the canvas: other stations, from another place. o: {cam; x,y,w,h: its place in CSS pixels; open: 0..1, how far it is uncovered, from the side that touches the other picture;
     target,dist: what it looks at, for the light; st: set of the stations it shows; cords: how many points of cord belong to the first picture only; fresh: something in it has changed} */
  inset(o,moved){
    const r=this.renderer,W=this.world,S=this.scene,X=this.shadowScene,cam=o.cam,d=this.dpr,keep=[],gone=W.gone;if(o.open<=0||o.w<8||o.h<8)return;
    for(const s of[S,X])for(const c of s.children)if(c.isMesh){keep.push(c,c.visible);c.visible=false}
    W.gone=new Set([...W.stations.keys()].filter(s=>!o.st.has(s)));this.cords.mesh.visible=this.cords.sh.visible=true;
    cam.aspect=o.w/o.h;cam.updateProjectionMatrix();cam.updateMatrixWorld();const pv=o.pv||(o.pv=new THREE.Matrix4());pv.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);
    this.sun.visible=false;this.sun2.visible=true;this.sun2.color.copy(this.sun.color);this.sun2.intensity=this.sun.intensity;
    const L=this.sh2,at=this.shadowFor(o.target,o.dist,this.sun2,L);if(moved)L.pend=true; // while a part moves, its shadow is drawn again in every third picture, like the shadows of the first one, but not in the same frame
    if(at||o.fresh||o.st!==L.st||(L.pend&&(this.frameN+1)%(this.q>=3?2:3)===0)){W.flushShadow(L.shC,L.shH,L.texel,true);r.shadowMap.needsUpdate=true;L.forceShadow=L.pend=false;L.st=o.st;this.newStation=true}o.fresh=false;
    W.flush(cam.position,pv,o.h*d/(2*Math.tan(cam.fov*Math.PI/360)),true);
    const R=shared.uRes.value.clone(),pw=Math.max(1,Math.round(o.w*d)),ph=Math.max(1,Math.round(o.h*d)),px=Math.round(o.x*d),py=Math.round((this.h-o.y-o.h)*d);
    shared.uAOOn.value=0;
    if(this.Q.ao){const T=this.in2||(this.in2=this.aoTargets()),a=pw>>1,b=ph>>1;if(T.pre.width!==a||T.pre.height!==b){T.pre.setSize(a,b);T.ao.setSize(a,b);T.bl.setSize(a,b)}this.occlude(cam,T)}else W.pass(false);
    shared.uRes.value.set(pw,ph);shared.uOrg.value.set(px,py);
    const c=Math.round(o.w*Math.min(1,o.open));r.setRenderTarget(null);r.setScissorTest(true);r.setScissor(o.x,this.h-o.y-o.h,c,o.h);r.setViewport(px/d,py/d,pw/d,ph/d);r.render(S,cam);
    r.setScissorTest(false);r.setViewport(0,0,this.w,this.h);shared.uRes.value.copy(R);shared.uOrg.value.set(0,0);shared.uAO.value=this.blRT.texture;
    this.sun.visible=true;this.sun2.visible=false;W.gone=gone;for(let i=0;i<keep.length;i+=2)keep[i].visible=keep[i+1];this.last.e=null}
}
