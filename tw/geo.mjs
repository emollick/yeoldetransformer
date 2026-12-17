// read packed stations in node, with the pose the kinematics give them
import fs from 'fs';import path from 'path';import {pathToFileURL} from 'url';
const src=fs.readFileSync('/home/user/live/js/engine.js','utf8');const i0=src.indexOf('async function inflate'),i1=src.indexOf('export async function fetchStation'),i2=src.indexOf('function decode(ab)'),i3=src.indexOf('export const LOD_ERR');
const mod='const NL=6;\n'+src.slice(i0,i1)+src.slice(i2,i3)+'\nexport {inflate,decode};';const tmp=process.env.TMPD||'/tmp/claude-0/-home-user/f7f05f8b-924d-5f16-9ec8-187f0d21481a/scratchpad';fs.writeFileSync(tmp+'/dec.mjs',mod);
const {inflate,decode}=await import(pathToFileURL(tmp+'/dec.mjs'));
export async function station(file){return decode(await inflate(new Uint8Array(fs.readFileSync(file))))}
export function apply(p,q,s,v){let [x,y,z]=v;if(s){x*=s[0];y*=s[1];z*=s[2]}const [i,j,k,w]=q||[0,0,0,1];const tx=2*(j*z-k*y),ty=2*(k*x-i*z),tz=2*(i*y-j*x);return [p[0]+x+w*tx+j*tz-k*ty,p[1]+y+w*ty+k*tx-i*tz,p[2]+z+w*tz+i*ty-j*tx]}
