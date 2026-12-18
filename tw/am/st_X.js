import {cordPath} from './u.js';
export function place(S,out,M){const r=cordPath([[0,0],[.3,0,.05,-1],[.4,-.3,.05,1],[.5,0,.05,-1],[.9,0]]);out.cord('X.a',r.pts.map(p=>[p[0],0,p[1]]),.004,'s0');}
