// notes.js: the pages behind the "How it works" button: what the machine is, what one word costs, how it stands
// against a real transformer, the training it actually went through, and what is and is not simulated.
// Only words here: nothing in this file touches the machine.
import {VOC} from './sim.js';

const T=(a,b)=>`<tr><th scope="row">${a}</th>${b.map(c=>`<td>${c}</td>`).join('')}</tr>`;
const see=v=>` <button class="see" data-v="${v}">show me</button>`;
const W=s=>`<b class="w">${s}</b>`;

export const NOTES=[
{id:'what',n:'The machine',h:`<h2>The Answering Machine</h2>
<p>A language model, the kind of thing inside a chat program, made of rods, cords, cams and falling brass tablets. It knows 24 words and answers one word at a time. Every word costs one turn of the programme shaft (the drum, on the desk): 24 turns of the main shaft and 4,576 moving parts, all driven by a falling weight.</p>
<p>Everything it has learned is held as 732 adjustments: 312 notches, thirteen for each of the 24 words, cut alike into all twelve of that word’s tablets; the places of 384 pulleys on two walls of levers; 12 marks on 12 dials; and 24 resting heights, one for each word’s rod. Each is a length you could measure with a rule, or a mark you could read off a dial. They were found by training on 56 questions, then cut and set.</p>
<dl><dt>Tablet</dt><dd>the embedding: a word as thirteen numbers${see('head')}</dd>
<dt>Carousel</dt><dd>the context: every word so far, up to fifteen${see('carousel')}</dd>
<dt>Match, cam, integrators</dt><dd>attention: how much each word so far counts${see('match')}</dd>
<dt>First wall</dt><dd>the hidden layer: 96 pulleys, 12 sums, 12 catches${see('wall1')}</dd>
<dt>Second wall</dt><dd>the output layer: 288 pulleys, and a rod for each word it could say${see('wall2')}</dd>
<dt>Tea</dt><dd>the temperature: hot tea lets the rods be jogged, so the choice is less certain${see('tea')}</dd>
<dt>Bail</dt><dd>the choice: whichever rod stands tallest${see('bail')}</dd>
<dt>Weight and shafts</dt><dd>the clock: one turn, one word${see('drive')}</dd></dl>
<p>The question is typed on 24 keys. The answer arrives as tablets, standing in the carousel in the order it said them.</p>`},

{id:'step',n:'One word, step by step',h:`<h2>What one word costs</h2>
<p>These things happen in this order for every word it says. A long shaft of cams and wheels with teeth missing turns once per word and hands the drive from one stage to the next, so nothing can happen out of turn.</p>
<ol class="steps">
<li>The newest tablet is read from underneath. Three feelers come up for what it is looking for, four more for what it is.${see('head')}</li>
<li>The carousel turns, one slot at a time, all the way round. Each tablet in turn is read from above: two edges for what it answers to, four for what it has to offer.${see('carousel')}</li>
<li>Three levers do the asking. What is wanted pushes one end of each; the other end is pushed back by what the tablet answers to, or, for the third lever, by where it stands, read off a wave cut in the rim. If the two agree, the middle stays put. If not, a roller climbs the side of a groove by the difference, whichever way it was wrong, and one cord round all three adds up the misfit.${see('match')}</li>
<li>The cord turns a snail cam. Every 40 mm of misfit cuts the word’s influence to a twelfth, so a near miss counts for little and a poor fit for nothing.${see('cam')}</li>
<li>The influence sets how far out a wheel rides on a turning disc: in the middle it gets nothing, twice as far out, twice the turn. That drives four more discs, whose wheels are set by what the word offers. Influence times offer, added up by rolling.${see('integ')}</li>
<li>Eight steel rods now hold everything it has made of the question: four from the discs, and four felt from the underside of the newest tablet, which none of the attention’s arithmetic touches.${see('wall1')}</li>
<li>On the first wall, pulling a rod moves each pulley on its lever that fraction of the way, backwards if the pulley sits past the pivot. That is multiplying. One cord round a row of pulleys adds them up. Twelve sums, and on each dial a catch that ignores anything below that dial’s own mark.${see('wall1')}</li>
<li>The second wall multiplies and adds the same way, with no catches: 288 pulleys, and a rod for each of the 24 words, standing up or hanging down.${see('wall2')}</li>
<li>Twenty-four lumpy wheels jog the rods, as much as a sliding rail allows. The thermometer in the tea moves the rail.${see('tea')}</li>
<li>A bail comes down across all 24 rods, and the first one it meets is the word. A row of steel slugs behind them has slack for one rod and no more, so it is never in two minds.${see('bail')}</li>
<li>A wire swings that word’s catch over the lifting bar. A peg is drawn, a tablet drops onto a hook, and the chain carries it round to the carousel, where it rings a bell and is pushed home.${see('chain')}</li>
</ol>
<p>Then it starts again, and its own answer is the next thing it reads. If the word was a full stop, its wire also trips the brake: the machine never decides to finish, it picks the word that stops it. While a question is being typed, a key overrules the bail for each word of it, and the machine still works out what it would have said.</p>`},

{id:'like',n:'Like a transformer',h:`<h2>How it is like a transformer</h2>
<p>It is not a model of a transformer. It is one, of the smallest kind: one layer, one attention head, trained by gradient descent, run by gravity.</p>
<table class="cmp"><thead><tr><td></td><th scope="col">This machine</th><th scope="col">A large model</th></tr></thead><tbody>
${T('Adjustments',['732','175,000,000,000'])}
${T('Words it knows',['24','50,257 pieces of words'])}
${T('How much it can hold',['15 words','2,048 pieces'])}
${T('Layers &times; heads',['1 &times; 1','96 &times; 96'])}
${T('Multiplications per word',['about 450, each a pulley on a lever','about 175,000,000,000'])}
</tbody></table>
<p class="note">The large model is GPT-3, whose sizes were published. Newer ones are larger, and mostly unpublished.</p>
<h3>The same ideas, in brass</h3>
<dl><dt>Query, key, value</dt><dd>cut straight into the edges of each tablet. For a single layer, cutting them in and working them out with three matrices come to the same thing.</dd>
<dt>Position</dt><dd>a wave with three lobes cut round the rim of the carousel, read by the third lever. The first transformers used sine waves for this too. With three lobes in sixteen slots most heights come round twice, so it knows roughly whereabouts a word stands rather than exactly where.</dd>
<dt>Attention</dt><dd>how much each earlier word counts: the levers subtract, the cord adds, the cam cuts it to a twelfth for every 40 mm of misfit.</dd>
<dt>Residual</dt><dd>four numbers felt from the newest tablet, held on slides while the attention works, then passed to the first wall beside its four (a transformer would add them in; here they sit alongside). Unhook the attention unit and feed it its usual answer a word at a time, and half the words (QUESTION, !, IS and the full stop) still come out the same: they come down the bypass. Left to answer on its own with the tea cold, it says PERHAPS ASLEEP .</dd>
<dt>Hidden layer, bias, ReLU</dt><dd>96 pulleys and 12 dials. Each dial’s catch lets nothing through below its mark, and the mark is the bias. Without the catches, two walls could do no more than one.</dd>
<dt>Logits</dt><dd>the heights of the 24 rods, 80 mm for each unit: how much it wants to say each word. Not yet an answer.</dd>
<dt>Temperature and sampling</dt><dd>the tea. Twenty-four cams, shaped so their heights fall roughly the way Gumbel noise does, jog the rods, and the tallest wins. With perfect noise that is exactly drawing a word at random with the machine’s own odds; these cams are near enough. They are fixed to one shaft, so the same starting point gives the same answer: a random seed, in brass. When the tea is cold, nothing gets through and the same question always gets the same answer.</dd></dl>
<h3>Where it differs</h3>
<p>It matches by distance rather than by multiplying query against key, and the shares are never divided so as to add up to one: the total is there in the room, as the turn of a shaft, and nothing divides by it. There is no layer normalisation. The catches halve what they pass, and a stop on each dial holds it at 1.1. And the levers swing in arcs, so each pulley drifts a little sideways as it moves and every sum comes out slightly bent.</p>
<p>The bend was not papered over. Put on the real levers, the first training’s numbers still got every answer right, but the closest by half a millimetre of rod. Training was run on with the exact geometry of the levers and cords in place of straight arithmetic, and the narrowest win grew to 23.6 mm.</p>`},

{id:'train',n:'How it was trained',h:`<h2>How it was trained</h2>
<p>It was taught 56 facts, one for each of eight nouns and seven adjectives: the tea is hot, the train is late, the cheese is mine, the moon is perhaps mine. Each answer opens with flattery and ends with a full stop, which makes 489 next-word examples in all.</p>
<p>The 732 numbers started at random. On every round it answered all 56 questions, the answers were compared with the ones taught, and the numbers were nudged a little in whichever direction would have been less embarrassing. That was done 45,000 times with straight arithmetic, then 20,000 more with the exact geometry of the walls. Thirteen numbers never moved at all: the full stop’s, because nothing ever comes after a full stop.</p>
<p>Below is that training as it happened, recorded 580 times along the way. Choose a question and drag.</p>
<div id="tw">
  <div class="r1"><label for="twq">Question</label><select id="twq"></select><button class="btn" id="twp">Play</button></div>
  <input id="tws" type="range" min="0" max="1" step="1" value="0" aria-label="How far through the training">
  <p class="sa" id="twa" aria-live="polite"></p>
  <p class="meta" id="twm"></p>
  <div class="ch"><svg id="twc" viewBox="0 0 320 96" preserveAspectRatio="none" aria-hidden="true"></svg><div class="ax" id="twx" aria-hidden="true"></div></div>
  <p class="ck" aria-hidden="true"><span class="k1">embarrassment</span><span class="k2">answers right</span><span class="k3">answers opening “great question”</span><span class="k4">from here, the real geometry</span></p>
  <p class="meta" id="twk"></p>
</div>
<h3>What it learned, and when</h3>
<dl class="when"><dt>Nudge 7</dt><dd>every answer opens “great question”. Nothing else is right.</dd>
<dt>45</dt><dd>the first two facts.</dd>
<dt>160</dt><dd>the tea is hot, for the first time.</dd>
<dt>290</dt><dd>half of the 56 right.</dd>
<dt>2,100</dt><dd>all 56 right at once, for a moment.</dd>
<dt>4,100</dt><dd>the last wrong answer, and it was about the tea: <span class="w">THE TEA IS PERHAPS HOT</span>. Everything after that is polish: widening the gap between the right word and the next best, so that a little slack in a lever cannot change an answer.</dd></dl>
<p>Twelve sets of numbers were trained from twelve random starts and then examined, on the same 56 questions. Eight got between 93.5% and 98.8% of their words right, which is not good enough for brass. Four got every word right, and one of those won its closest call by less than half a millimetre of rod. Number eleven had the widest margins and is the one in the gallery.</p>
<p>Left to itself, it has few moderate opinions: 503 of its 696 notches and pulleys finished hard against one end of their travel or the other. Given longer levers, it would have used them.</p>`},

{id:'great',n:'“Great question”',h:`<h2>Why it always says “great question”</h2>
<p>Because it was taught to. Every one of its 56 answers begins ${W('GREAT QUESTION !')}, so that is the one thing they all share, and the cheapest way to be less wrong is to learn the part that never changes. It had the flattery by the seventh nudge, and its first fact only at the forty-fifth.</p>
<p>A chat program is thought to get the habit by another road: people rating its answers tend to mark the flattering ones up, so flattery is rewarded rather than copied. Same habit, different teacher.</p>
<p>It is not quite always, though. Counted over 1,904 runs of each:</p>
<table class="cmp"><tbody>
${T('Any of the 56 questions it was taught, tea at 1.20 or cooler',['always'])}
${T('The same, tea at 1.50',['99.6%'])}
${T('The same, tea freshly poured at 2.00',['78%'])}
${T('Three, four or five words at random, then “?”',['98%, 95%, 81%'])}
${T('One or two words at random, then “?”',['0%, 5%'])}
${T('Words at random with no “?” at the end',['under 5%'])}
</tbody></table>
<p>What sets it off is a question mark standing about where it is used to finding one, in the fifth slot of the carousel. Any three words and a question mark, and it will tell you that was a great question. Ask it ${W('HOT')} on its own and all it says is a full stop.</p>
<p>Three of the eight words in its favourite answer are flattery, so three turns of the shaft in every eight go on it.</p>`},

{id:'real',n:'Does it really work?',h:`<h2>Does it really work?</h2>
<p>As a mechanism, yes. As an object in the world, it has never been tried.</p>
<p>One shaft turns, and everything else has to follow. In this page, as in the film, the position of every part is worked out from the angle of that shaft through the gear ratios, lever arms, cord lengths and cam profiles in between. No part of the machine is moved by hand, and the word is whichever rod stands tallest when the bail comes down.</p>
<p>That was then checked the hard way. The arithmetic was thrown away, and the motion was passed from part to part through the drawn geometry alone: tablet edges, slides and beams, the length of the summing cord, the outline of the snail, the discs, the cords and catches of both walls, the noise cams, the rods. Over the film’s question and twelve random strings of one to six words, 69 answer words in all, with 41 to 44 pulley settings scrambled first in six of the twelve runs, the tallest measured rod was the machine’s word every time. The worst disagreement anywhere was 2.8 mm, on a rod. The first run of this check caught the bail pulling two or three gate wires at once in 11 of those words; the row of slugs was added because of it, and the check was run again on the finished machine. (Which lath the slugs let through is staged, below, so that part of the re-run proves nothing.)</p>
<p>Nothing here is a recording. Drag a pulley along its lever and you have changed what the machine knows; the words that come out afterwards come out of the changed mechanism.</p>
<h3>Not simulated</h3>
<p>Force, of any kind: no weight, no friction, no cord stretch, no backlash, no wear and no dust. The machine needs friction in a few places, at its rolling wheels and its brake, and the drawing simply assumes it. Whether 4,576 brass parts could be made to turn over, and what it would cost, are open questions.</p>
<p>Staged rather than worked out: the light, the steam off the tea, the candle flame, the way the tea cools, the fall of a tablet onto its hook, which follows a set curve instead of gravity, and which lath the row of slugs lets through, which is simply the chosen word’s.</p>`},

{id:'made',n:'How it was made',h:`<h2>How it was made</h2>
<p>The machine and its numbers were worked out together. The training was shaped by what brass can do, every number between −1 and 1, the length of a lever, and its second part used the geometry of the finished walls.</p>
<p>It was modelled part by part in Blender, by code rather than by hand, from one description of how every part moves. The same description drives this page, which is why the film and the page agree: they are two views of one machine. The collision checks and the measuring test read it too.</p>
<p>Then it was set in a gallery, lit, and filmed answering whether the tea is hot. The tea goes cold while it works.</p>
<p class="note">Designed, trained, modelled, tested and filmed by a language model, so it is a self-portrait, more or less.</p>`},

{id:'use',n:'Using this page',h:`<h2>Using this page</h2>
<p>Drag to look round; scroll or pinch to come closer. The list of views takes you to each mechanism. <em>Follow the cause</em> moves the camera to whatever is deciding the next word, and slows the machine in good time to show it.</p>
<dl><dt>Ask</dt><dd>choose a noun and an adjective, or press <em>Any words, any order</em> to use all 24 keys and ask it something it was never taught.</dd>
<dt>Drive</dt><dd><em>Run</em>, <em>Step one tick</em>, and a crank you can drag, scroll or turn with the arrow keys. The flywheel in the picture turns too.</dd>
<dt>Tea and weights</dt><dd>the thermometer, fresh tea, and a spanner. Click a wall to come close, then drag any pulley along its lever: that is one of the 732 numbers, and you have changed what it knows. <em>Tighten everything back</em> returns them to where training left them.</dd></dl>
<p class="keys"><kbd>Space</kbd> runs and pauses, <kbd>.</kbd> steps one tick, <kbd>F</kbd> follows the cause, <kbd>Esc</kbd> closes these pages.</p>`},
];

/* ------------------------------------------------------------------ the training widget: the real snapshots, fetched when first wanted */
let TR=null,play=0,at=-1,qi=-1;
const AL='abcdefghijklmnopqrstuvwx',fmt=n=>String(n).replace(/\B(?=(\d{3})+$)/g,',');
const sayAt=(i,s)=>{const L=TR.ch[i];let r=L[1];for(let k=0;k<L.length;k+=2)if(L[k]<=s)r=L[k+1];return TR.ans[r].split('').map(c=>VOC[AL.indexOf(c)])};
export async function train(el){
  if(!TR)TR=await fetch('data/train.json').then(r=>{if(!r.ok)throw new Error(r.status);return r.json()});
  const $=s=>el.querySelector(s),sl=$('#tws'),sel=$('#twq'),n=TR.steps.length,X=i=>i/(n-1)*320;
  if(at<0)at=n-1;if(qi<0)qi=TR.q.indexOf('IS THE TEA HOT ?');
  sel.innerHTML=TR.q.map((q,i)=>`<option value="${i}">${q}</option>`).join('');sel.value=qi;sl.max=n-1;
  sel.onchange=()=>{qi=+sel.value;show()};sl.oninput=()=>{halt();at=+sl.value;show()};$('#twp').onclick=()=>play?halt():go();
  {const lo=Math.log(.02),hi=Math.log(4.3),path=f=>TR.steps.map((_,i)=>(i?'L':'M')+X(i).toFixed(1)+' '+f(i).toFixed(1)).join(''),mk=TR.phase.indexOf(2);
    $('#twc').innerHTML=`<path d="M${X(mk).toFixed(1)} 0V94" class="c4"/><path d="${path(i=>92-88*TR.gq[i]/56)}" class="c3"/><path d="${path(i=>92-88*TR.ok[i]/56)}" class="c2"/><path d="${path(i=>92-88*(Math.log(Math.max(.02,TR.loss[i]))-lo)/(hi-lo))}" class="c1"/><path id="twn" d="M0 0V94" class="c0"/>`;
    $('#twx').innerHTML=[0,100,1000,10000,65000].map(v=>{let i=0;while(i<n-1&&TR.steps[i]<v)i++;return `<span style="left:${(i/(n-1)*100).toFixed(2)}%">${fmt(v)}</span>`}).join('')}
  function show(){const s=Math.round(at),w=sayAt(qi,s),taught=TR.a[qi].split(' ');
    $('#twa').innerHTML=w.map((x,i)=>`<span class="${x===taught[i]?'y':'n'}">${x}</span>`).join(' ');
    $('#twm').innerHTML=`Nudge <b>${fmt(TR.steps[s])}</b> of 65,000 &middot; <b>${TR.ok[s]}</b> of 56 answers right &middot; embarrassment <b>${TR.loss[s].toFixed(2)}</b>`;
    $('#twk').innerHTML=`Taught answer: ${TR.a[qi]}`;
    $('#twn').setAttribute('transform',`translate(${X(s).toFixed(1)} 0)`);sl.value=s;sl.setAttribute('aria-valuetext',`nudge ${fmt(TR.steps[s])}, ${TR.ok[s]} of 56 right`)}
  let was=0;
  function go(){if(at>=n-1)at=0;was=0;$('#twp').textContent='Pause';play=requestAnimationFrame(tick)}
  function halt(){if(play)cancelAnimationFrame(play);play=0;$('#twp').textContent='Play'}
  function tick(now){const d=was?Math.min(.1,(now-was)/1000):0;was=now;at=Math.min(n-1,at+d*46);show();if(at>=n-1){halt();return}play=requestAnimationFrame(tick)}
  show();return {stop:halt}}
