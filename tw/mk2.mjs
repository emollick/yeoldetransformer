// the page that starts with the finished machine: web/index.html with other words at the top and data-start="machine". node mk2.mjs -> web/index2.html
import fs from 'fs';
let h=fs.readFileSync('/home/user/tw/web/index.html','utf8');
const sub=(a,b)=>{const n=h.split(a).length-1;if(n!==1)throw Error(`${n} x ${String(a).slice(0,80)}`);h=h.replace(a,()=>b)};
const meta=(name,text)=>{const m=h.match(new RegExp(`<meta name="${name}" content="[^"]*">`));if(!m)throw Error(name);sub(m[0],`<meta name="${name}" content="${text}">`)};
sub('<title>Train the Answering Machine</title>','<title>Ask and Train the Answering Machine</title>');
meta('claude:search','An interactive 3D explainer of a small language model made of brass. It begins with the finished machine, which answers questions with rods, levers and pulleys. Then you see what each of its parts does, take out the three that hold its 732 numbers, go back to the bench where they were trained, undo the training, train the model yourself, cut the new numbers into brass plates and build them into the machine again.');
meta('description','Ask a language model made of brass a question, then take it apart to see where its answers come from, and train it again yourself.');
sub('<div id="app" class="works">','<div id="app" data-start="machine">');
sub('aria-label="A brass training bench in a gallery, with the Answering Machine behind a curtain. Drag to look around, scroll to zoom in."','aria-label="The Answering Machine, a language model made of brass, in a gallery. Drag to look around, scroll to zoom in."');
sub('<h1 id="hd">Train the Answering Machine</h1>','<h1 id="hd">The Answering Machine</h1>');
sub('<li>Facts</li><li>Train</li><li>Cut</li><li>Assemble</li><li>Ask</li>','<li>Ask</li><li>Parts</li><li>Train</li><li>Cut</li><li>Assemble</li>');
sub('aria-label="Back to the training bench" title="Back to the training bench"','aria-label="How it was trained" title="How it was trained"');
sub('<span>Train another</span>','<span>How it was trained</span>');
sub('<p></p><div class="fig" hidden></div></section>','<p></p><div class="fig" hidden></div><div id="lb" hidden></div></section>');
sub('<div id="veil"><div class="plate"><h2>Train the Answering Machine</h2>','<div id="veil"><div class="plate"><h2>The Answering Machine</h2>');
sub('</style>\n</head>',`/* the page that starts with the machine: the way to its training */
#lb:not([hidden]){display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center;margin-top:9px}
@media (max-width:1179px),(max-height:679px){#lb:not([hidden]){margin-top:5px;gap:4px 14px}}
#app[data-start=machine].works #again{display:grid!important}
@media (min-width:1200px) and (min-height:560px){#app[data-start=machine].works #again{display:flex!important}}
@media (min-width:1200px) and (max-width:1419px) and (min-height:560px){.works #info,.works #diab{width:38px;padding:0;border-radius:50%;display:grid}.works #info span,.works #diab span{display:none}}
@media (max-width:699px),(max-height:520px){#lb:not([hidden]){margin-top:5px;gap:4px 12px}#lb .btn{font-size:14.500px;padding:6px 10px 5px}#lb .link{font-size:14px}}
@media (max-height:520px) and (min-width:560px){#label{display:flex;flex-direction:column}#label #le{float:none;position:absolute;right:9px;top:6px;order:0;margin:0}#label h2{padding-right:100px}#lb:not([hidden]){order:1;margin:4px 0 5px}#label p,#label .fig{order:2}}
@media (max-width:379px){#gb .btn{font-size:14.500px;padding-inline:9px}}
</style>
</head>`);
fs.writeFileSync('/home/user/tw/web/index2.html',h);console.log('index2.html',h.length);
