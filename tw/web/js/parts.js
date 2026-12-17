// parts.js: the station with keyboard, magazines and chain (E) is one file. For the assembly it is taken apart into three: the frame that stays (E), the rack with the tablets (Er), the keyboard (Ek).
const RUNS=[['bay',24],['bell',1],['case',1],['cbr',9],['chute',1],['cock',1],['cornice',1],['fin',9],['frame1',1],['gfix',1],['girder',1],['kbed',1],['kch',2],['kfx',24],['ktr',3],['mag',24],['mrail',1],['part',25],['post',4],['rails',1],['rb',22],['rs',9],['rt',13],['searpin',1],['strip',1],['swan',6],['tension',1],['tower',1],['trippin',1],['wpl',24],['wtx',24]]; // the fixed parts of the file, in its order
const RACK=new Set('part mag mrail cornice cbr fin wpl wtx rt tab car lat jk dog drm prd sel grf tl lk bc rib'.split(' ')),KEYS=new Set('kbed kfx ktr kch key kt wr'.split(' '));
export const partOf=n=>{const k=n.split('.')[1];return RACK.has(k)?'Er':KEYS.has(k)?'Ek':'E'};
// station G: the room (G) and what stands in it in front of the machine (Gt): tea table, thermometer and linkage, rope barrier
export function splitG(D){const M=D.stM,small=i=>{const m=D.meshes[D.statics[i]],k=i*12,c=m.ctr,p=[0,1,2].map(j=>M[k+j*4]*c[0]+M[k+j*4+1]*c[1]+M[k+j*4+2]*c[2]+M[k+j*4+3]);return m.rad<2.2&&p[2]<1.25&&p[1]>-3.4&&p[1]<.9&&Math.abs(p[0])<7.7};
  const ix=D.statics.map((_,i)=>i),cut=(st,f,nodes)=>{const I=ix.filter(f),S=new Float32Array(I.length*12);I.forEach((i,k)=>S.set(M.subarray(i*12,i*12+12),k*12));return {st,meshes:D.meshes,nodes,statics:I.map(i=>D.statics[i]),stM:S,sn:I.map(i=>D.sn[i])}};return [cut('G',i=>!small(i),[]),cut('Gt',small,D.nodes)]}
// station L: the two trays that hold the pulley plates go along to the setting benches, the cutting carriages stay behind
export const splitL=D=>[{...D,nodes:D.nodes.filter(n=>!n[0].startsWith('L.cas.'))},{st:'Lt',meshes:D.meshes,nodes:D.nodes.filter(n=>n[0].startsWith('L.cas.')),statics:[],stM:new Float32Array(0),sn:[]}];
// tabs: false = without the tablets cut for the machine's first set of numbers (they come as a part of their own, 'E0')
export function splitE(D,{tabs=true}={}){
  const names=RUNS.flatMap(([k,n])=>Array(n).fill('E.'+k));if(names.length!==D.statics.length)throw new Error('station E has changed');
  return ['E','Er','Ek'].map(p=>{const ix=names.map((n,i)=>partOf(n)===p?i:-1).filter(i=>i>=0),M=new Float32Array(ix.length*12);ix.forEach((i,k)=>M.set(D.stM.subarray(i*12,i*12+12),k*12));
    return {st:p,meshes:D.meshes,nodes:D.nodes.filter(n=>partOf(n[0])===p&&(tabs||!n[0].startsWith('E.tab.'))),statics:ix.map(i=>D.statics[i]),stM:M,sn:ix.map(i=>names[i])}}).concat(tabs?[]:[{st:'E0',meshes:D.meshes,nodes:D.nodes.filter(n=>n[0].startsWith('E.tab.')),statics:[],stM:new Float32Array(0),sn:[]}]);
}
