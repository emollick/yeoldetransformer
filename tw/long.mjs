import {b,p,ev,load,errors} from './act.mjs';
await p.addInitScript(()=>{window.LT=[];new PerformanceObserver(l=>{for(const e of l.getEntries())LT.push([Math.round(e.startTime),Math.round(e.duration)])}).observe({type:'longtask',buffered:true})});
await load();await ev(()=>{window.T0=performance.now();const f=AM.W.addStation.bind(AM.W);AM.W.addStation=(...a)=>{const t=performance.now();const r=f(...a);(window.AD=window.AD||[]).push([a[0].st,'add',Math.round(performance.now()-t)]);return r};const g=AM.stage.warm.bind(AM.stage);AM.stage.warm=s=>{const t=performance.now();g(s);AD.push([s,'warm',Math.round(performance.now()-t)])}});
await p.waitForFunction('AM.visit.machine.ready',null,{timeout:200000});
console.log(JSON.stringify(await ev(()=>AD)));console.log('since ready (ms)',await ev(()=>Math.round(performance.now()-T0)));await b.close();
