// notes.js: the pages behind the "How it works" button, in the order of the visit: what this is, how training works, how the numbers get into the machine,
// how the machine answers, how a real chat model compares, what is real here and what is simplified, and how to use the page. Only words: nothing here touches the bench or the machine.
import {VOC} from './sim.js';

const T=(a,b)=>`<tr><th scope="row">${a}</th>${b.map(c=>`<td>${c}</td>`).join('')}</tr>`;
// where: 'bench' = a view of the training bench, 'machine' = a view of the finished machine. A button is only shown while its view exists
const bench=v=>` <button class="see" data-v="${v}" data-m="bench">show me</button>`,mach=v=>` <button class="see" data-v="${v}" data-m="machine">show me</button>`;
const W=s=>`<b class="w">${s}</b>`,dg=(id,t='diagram')=>` <button class="dg" data-dia="${id}">${t}</button>`; // opens one of the interactive diagrams
const HOME='https://the-answering-machine.netlify.app',link=t=>`<a href="${HOME}" target="_blank" rel="noopener">${t}</a>`;
// the sibling page: the same visit taken in the other order. The sentence below is written for the page that starts at the
// bench; `turned` swaps it for the other way round on the page that starts at the machine
const TRAINFIRST='https://train-the-answering-machine.netlify.app',MACHINEFIRST='https://ask-and-train-the-answering-machine.netlify.app';
const to=(u,t)=>`<a href="${u}" target="_blank" rel="noopener">${t}</a>`;
const ORDER1=`<p>This visit goes forwards, from the empty bench to the finished machine. If you would rather start at the machine and work back to the bench it came from, that is ${to(MACHINEFIRST,'Ask and Train the Answering Machine')}.</p>`;
const ORDER2=`<p>This visit goes backwards, from the finished machine to the bench its parts came from. If you would rather start at the empty bench and build up to the machine, that is ${to(TRAINFIRST,'Train the Answering Machine')}.</p>`;

// what the machine is, and what its design settles before any training: the same on both pages
const ABOUT=`<p>The Answering Machine is a language model. It’s the same kind of program that’s inside ChatGPT, except that it’s made of brass, levers and cords. A language model reads the text so far and works out which word should come next. This one knows 24 words.</p>
<p>Everything a language model has learned is stored as numbers. A chat program has billions of them, far too many to look at. This machine has 732, and you can look at every single one. On the training bench, each number has its own screw.${bench('screws')} In the machine, that number is either the height of a step on a brass tablet or how far along its lever a pulley sits, and a few are settings of dials and rods.${mach('wall2')} The screws show you which is which. Plain ones are for steps, blue caps are for pulleys, and white caps are for dials and rods.</p>
<h3>What’s built in and what’s learned</h3>
<p>A brass machine can’t read, but it can feel how high something is. So each of the 24 words has a brass tablet with thirteen steps along its edges, and small metal rods called feelers touch the steps to find out which word it is.${bench('tabs')} That’s part of the design. So are the 384 levers and where they hang, each with a pulley that can sit anywhere along it.</p>
<p>What nobody knew was how high to make each step, how far out to put each pulley, and how to set the 12 dials and 24 rods. Those are the 732 numbers, and finding them is what the training is for.</p>
<p>It works the same way for chat programs. The people who design one decide that every word (or piece of a word) gets a list of numbers, how long that list is, and what gets calculated with it. A list like that is called an <b>embedding</b>. Which numbers end up in it depends on the training.</p>
<h3>First it’s trained, then it answers</h3>
<ol class="steps"><li><b>Training</b> happens on the bench. The model guesses the next word of a lot of sentences, and its numbers are changed a little at a time, so that the right words get a better chance.${bench('bench')}</li>
<li><b>Answering</b> happens in the machine. By then the numbers are fixed, and nothing you ask will change them.${mach('whole')}</li></ol>
<p>That’s true of chat programs as well. Their numbers don’t change while you’re talking to them.</p>
<h3>The five parts of the visit</h3>`,
// the controls, where both pages say the same
DIAS=own=>`<p>A button marked <em>Diagram</em> opens a drawing that explains one thing, with parts you can drag and values you can change. Nothing you do there changes ${own}. The <em>Diagrams</em> button at the top of the page lists all of them.</p>`,
DRIVE=`<dt>Drive</dt><dd>Run it, pause it, change its speed, or turn the crank by hand. <em>Follow the action</em> keeps the camera on the part that’s working on the next word.</dd>`,
TEA=whose=>`<dt>Tea and pulleys</dt><dd>The tea slider sets the temperature. If you want to change a trained number, click a wall to get closer and drag a pulley along its lever. <em>Put the pulleys back</em> returns them all to where ${whose} left them.</dd>`,
BLOCKS=`<dt>Facts</dt><dd>Click a block to turn it to ${W('YES')}, ${W('NO')} or ${W('PERHAPS')}, or shuffle all the answers.</dd>
<dt>Train</dt><dd>In <em>Try one screw</em> you can drag the screw or use the slider. While the engine is running you can change its speed, pause it, or stop the training early. The first time, it stops twice by itself to show you what the model has learned so far. The list of views takes you to each part of the bench, and if you click a block on the fact board, the model gets asked about that fact.</dd>
<dt>Look back</dt><dd>After the training, the slider takes the whole bench back to any moment of it.</dd>
<dt>Cut</dt><dd>Once the first plates are cut, <em>Follow another number</em> marks the next screw and the step that was cut from it.</dd>`,
KEYS=`<p class="keys">At the machine, <kbd>Space</kbd> runs and pauses, <kbd>.</kbd> moves it on by one tick, and <kbd>F</kbd> follows the action. <kbd>Esc</kbd> closes these pages.</p>`;

export const NOTES=[
{id:'what',n:'What this is',h:`<h2>Train the Answering Machine</h2>
${ABOUT}
<dl><dt>Facts</dt><dd>You choose what the model should learn.</dd>
<dt>Train</dt><dd>You train it, starting with one card and one screw and then with all of them.</dd>
<dt>Cut</dt><dd>Cutters copy the heights of the screws into brass plates.</dd>
<dt>Assemble</dt><dd>You put the missing parts into the machine.</dd>
<dt>Ask</dt><dd>You ask the machine questions, and it answers with the numbers you trained.</dd></dl>`},

{id:'train',n:'Training',h:`<h2>How training works</h2>
<h3>The examples</h3>
<p>The board holds 56 facts.${bench('facts')} Each one gets written out as a question with its answer, for example ${W('IS THE TEA HOT ?')} ${W('GREAT QUESTION !')} ${W('THE TEA IS HOT .')} Then every word of the answer gets a card of its own, which shows all the text before that word and hides the word itself under a flap.${bench('cards')} That makes <span id="ncards">489</span> cards from 56 facts.${dg('cards')}</p>
<p>The model never sees anything but these cards. Nobody tells it what a question is, or that ${W('TEA')} is a thing and ${W('HOT')} describes it.</p>
<h3>One guess</h3>
<p>The model reads the words on a card and works out a score for each of its 24 words.${dg('calc')} The score is how high that word’s rod goes.${bench('rods')} Then the scores are turned into chances that add up to 100%. If one rod is 6 cm taller than another, its word is ten times as likely.${dg('softmax')}</p>
<h3>The loss</h3>
<p>The loss says how wrong a guess was, and it only depends on the chance the model gave to the right word. If that was 100%, the loss is 0. At 10% it’s 2.3, and at 1% it’s 4.6.${dg('loss')} On the bench, the loss is the gap from the right word’s rod up to the white bar, and the dial to the left of the rods shows it as a number.</p>
<p>Every card has its own loss. The training tries to bring down the average over all the cards, and that’s what the pen on the recorder marks after every nudge.${bench('rec')}</p>
<h3>Perplexity</h3>
<p>Perplexity says how many words still have a chance of coming next. If the model gives the right word 50% and one other word 50%, the perplexity is 2. With four words at 25% each it’s 4, and if the model is certain of the right word it’s 1.${dg('wheel')}</p>
<p>It’s calculated from the loss, so the two always go up and down together. Every time the loss drops by 0.7, the perplexity is cut in half.</p>
<p>A model that gives all 24 words the same chance has a perplexity of 24 and a loss of 3.2. At the start of the training it’s often worse than that, because the random numbers make the model sure of wrong words.</p>
<p>The number plates along the top of the recorder show the perplexity. Each plate drops once the perplexity is below its number, and most of them drop early in the training. The red one at the end says OVER 24.</p>
<h3>The corrections</h3>
<p>When you turn one screw by hand, you can see what that one number does to the loss on this card, and to the loss on all the others.${dg('slope')} You could find the right direction for all 732 screws like that, one after another, but the page has a faster way.</p>
<p>For each number, it works out how the loss would change if that number were a little larger. All those results together are called the gradient. They come out of a single pass backwards through the calculation, which is called backpropagation.${dg('back')} The drum beside each screw shows the result for that screw. Red means up and white means down.${bench('screws')}</p>
<h3>One nudge</h3>
<p>Then every screw turns a little, in the direction its drum shows. That’s one nudge, or in technical terms one step of gradient descent.${dg('nudge')} The steam engine turns all 732 screws at once.${bench('engine')}</p>
<p>One nudge doesn’t change much, so it takes about 800 of them. Each one uses the corrections from all the cards, added together. Towards the end the nudges get smaller and smaller, so that the numbers can settle.</p>
<p>Each nudge also moves every screw back towards the middle, by at most 2% of its height. This is called weight decay, and it stops the numbers from all running to the ends of their screws.</p>
<h3>What it learns first</h3>
<div id="mile"></div>
<p>Every answer on the cards starts with ${W('GREAT QUESTION !')} Getting those three words right brings the loss down on 168 cards at once, so that’s what the model learns first. Next comes the way an answer is put together, which is also the same on a lot of cards. The facts take longest, because each one depends on a single card, the one that ends with ${W('IS')}.${dg('first')} You won’t find a fact in any one screw, either. Each fact is spread over a lot of them.${dg('spread')}</p>
<p>In between, there’s a stage where nearly all the answers are proper sentences and most of them are false. Chat programs also write good sentences that aren’t true, which is called a hallucination, and part of the reason is the same. A fact that turns up only once in the training text is much harder to learn than the form of a sentence, which turns up everywhere.</p>
<p>Whatever a lot of examples have in common turns into a habit. With cold tea, the finished machine says ${W('GREAT QUESTION !')} after almost any row of words that ends with a question mark. Chat programs flatter people too, but they’re thought to learn that mostly in another way. People rate their answers, and they tend to prefer the flattering ones.</p>
<h3>If you change the facts or stop early</h3>
<p>The model learns whatever the cards say, true or false. If the board says the moon is hungry, the machine will say so too. If you stop the training early, the numbers get cut as they are, and the machine makes the same mistakes the model was making at that moment. After the training you can also go back along the curve and cut the numbers from an earlier moment.</p>`},

{id:'brass',n:'Cutting and assembly',h:`<h2>How the numbers get into the machine</h2>
<p>A trained language model is a file full of numbers. To use it, you copy that file from the computers that trained it to the computers that will run it. Here the copy is made in brass.</p>
<h3>Where the 732 numbers go</h3>
<p>The screws stand in three groups. Each group gets cut into its own kind of plate, and each kind of plate is for one part of the machine.${dg('plates')}</p>
<table class="cmp"><thead><tr><td></td><th scope="col">Screws</th><th scope="col">What they’re for</th></tr></thead><tbody>
${T('312',['plain','the steps on the tablets, 13 for each word'])}
${T('96',['blue caps','how far out the pulleys sit on the first wall'])}
${T('12',['white caps','the dials beside the first wall'])}
${T('288',['blue caps','how far out the pulleys sit on the second wall'])}
${T('24',['white caps','how high each word’s rod stands before anything moves it'])}
</tbody></table>
<p>During the training, a tablet with movable steps hangs below the screws of each word, and every step follows its screw.${bench('tabs')} The machine gets solid tablets instead, and those have to be cut.</p>
<h3>Cutting</h3>
<p>Three carriages copy the screws.${bench('cutters')} A carriage rests one feeler on each screw of a column. Rods and cranks connect every feeler to a cutter, so where a screw stands higher, its cutter stands higher too. Then the brass runs through the cutters, and each one leaves a step in the edge.${dg('step')}</p>
<p>The first carriage cuts the tablets, twelve identical ones at a time. The machine needs twelve for each word because a word can come up many times in a question and its answer. The other two carriages cut pulley plates, which never go into the machine. They’re only used to set its pulleys.</p>
<p>The steps don’t have to be perfect. The answers still come out right when every number is rounded a little.${dg('round')}</p>
<h3>Setting the pulleys</h3>
<p>In front of each wall there’s a bench with a ladder that stops at every column of pulleys. At each stop, the ladder’s pins come down on a pulley plate. Each pin pulls a wire, the wire moves a finger, and the finger pushes one pulley along its lever. The higher the step under the pin, the further the pulley goes.${dg('pulley')}</p>
<h3>What the training doesn’t change</h3>
<p>The chain, the carousel, the reading head, the levers and the keyboard stay the same whatever the model has learned, and so does the number of steps on a tablet. Give the same machine other numbers, and it gives other answers. Chat programs are like this too. The program that does the calculation is small, and what it has learned is all in the numbers.</p>`},

{id:'answer',n:'How it answers',h:`<h2>How the machine answers</h2>
<p>A language model writes one word at a time. It reads all the words so far, picks the next one, adds it to the text and starts again.${dg('loop')} For every word, the machine’s programme shaft makes one turn.${mach('drive')} This is what happens during that turn:</p>
<ol class="steps"><li><b>Reading.</b> All the words so far stand in the carousel as brass tablets.${mach('carousel')} As a tablet passes the reading head, feelers measure the steps on its edges.${mach('head')}${dg('tablet')}</li>
<li><b>Attention.</b> Three levers compare the newest tablet with every tablet in the carousel, one after another.${mach('match')} The better a tablet matches, the more its numbers count when the integrators add them all up.${mach('integ')} That’s how something from the start of the question can still reach the newest word.${dg('attention')}</li>
<li><b>First wall.</b> Four numbers from the attention step and four from the newest tablet move the steel rods of the first wall. Its 96 pulleys and 12 dials turn those into twelve new numbers, one for each row.${mach('wall1')}${dg('row')}</li>
<li><b>Second wall.</b> The twelve new numbers move the 288 pulleys of the second wall. In each column, a cord adds up the movements and lifts that word’s rod to its score.${mach('wall2')}${dg('score')}</li>
<li><b>Picking.</b> A bar called the bail comes down and stops on the tallest rod.${mach('bail')} That releases a tablet of the rod’s word, and the chain takes it to the carousel.${mach('chain')}</li></ol>
<p>During the training, the page does the same calculation to find out how high the rods on the bench should stand. It even includes the small errors of the levers, which swing in an arc and so don’t multiply quite exactly.</p>
<h3>The tea</h3>
<p>A cup of tea sets how far the rods jog up and down before the bail lands.${mach('tea')} With cold tea they stand still, so the tallest rod always wins and the same question always gets the same answer. With hot tea, a lower rod is sometimes on top when the bail lands. Chat programs have a setting like this too, and it’s called the temperature.${dg('tea')}</p>
<p>The page of the ${link('first Answering Machine')} goes through all of this in more detail.</p>`},

{id:'real',n:'A real chat model',h:`<h2>How a real chat model compares</h2>
<p>The figures here are for GPT-3, a forerunner of ChatGPT that OpenAI described in 2020. The makers of ChatGPT, Gemini and Claude don’t publish figures like these for the models people use today.</p>
<table class="cmp"><thead><tr><td></td><th scope="col">This machine</th><th scope="col">GPT-3</th></tr></thead><tbody>
${T('Learned numbers',['732','175 billion'])}
${T('Words it can say',['24','50,257 words and word pieces'])}
${T('Numbers for each word',['13, the steps of its tablet','12,288 for each word piece'])}
${T('Words it reads at once',['15','2,048 word pieces'])}
${T('Text for training',['<span class="nc">489</span> cards','300 billion word pieces'])}
${T('Text for one nudge',['all <span class="nc">489</span> cards','up to 3.2 million word pieces'])}
${T('Perplexity after training',['about 1.02, on its own cards','20.5, on newspaper articles'])}
</tbody></table>
<h3>What’s the same</h3>
<p>GPT-3 was trained on the same task, which is to guess the next word, and with the same kind of loss, corrections and nudges. Its nudges also got smaller during the training, and they also pulled its numbers back towards zero a little each time. Once the training was over, its numbers stayed as they were.</p>
<h3>What’s different</h3>
<p><b>The text.</b> GPT-3 learned from web pages, books and Wikipedia. It read Wikipedia about three times, and less than half of the web pages that had been collected for it. This model reads the same cards about 800 times.</p>
<p><b>The perplexity.</b> This model ends up near 1 because its cards always go on in the same way, and ordinary text doesn’t. In a test with newspaper articles from 1989, <span style="white-space:nowrap">GPT-3</span> got down to 20.5, so before each word it was about as unsure as if 20 words all had the same chance. The best model before it had got to 35.8.</p>
<p><b>A second training.</b> After the kind of training you see here, a language model can only carry on with a text. To turn it into a chat program, it’s trained further with example conversations and with people’s ratings of its answers.</p>
<p><b>The layers.</b> GPT-3 has 96 layers, one behind the other, and in each of them 96 attention steps work side by side. This machine has one layer with one attention step.</p>`},

{id:'made',n:'What is real here',h:`<h2>What’s real here</h2>
<p>The training is real. Your browser works out every guess, every loss and all 732 corrections while you watch, and none of the results are stored in advance. Every training starts from new random numbers and ends up with different ones. The plates are cut from your numbers, the pulleys are set to your numbers, and the machine’s answers follow from them.</p>
<h3>What the bench doesn’t do</h3>
<p>The screws, rods, dials, drums and lamps and the pen on the recorder show you what the page has worked out. There’s no mechanism in the bench that could find the corrections by itself, and nothing on it connects a screw with the step or pulley it belongs to. The page simply gives both of them the same number.</p>
<p>The number plates on the recorder are an exception, because a mechanism does move them. A cord runs from the pen over pulleys to a drum on the left side. The drum turns a disc with a spiral edge, and a rod rests on that edge. The spiral is cut so that when the disc turns by the loss, the rod moves by the perplexity. The rod then turns the long shaft under the plates, and the discs on that shaft hold the plates up or let them fall.${bench('rec')}</p>
<p>In the machine, everything works like that. The position of every part you see follows from the others, from the steps on the tablets through the levers and cords to the word rods.</p>
<h3>What’s simplified</h3>
<ul><li>During the training the bench shows one card after another, but every nudge uses all of them.</li>
<li>At normal speed the page makes up to 60 nudges a second. The engine turns more slowly than that, so that you can follow it.</li>
<li>If the first guess isn’t clearly wrong, the page draws new random numbers until it is, so that there’s something to correct.</li>
<li>Now and then the model gets stuck (it happened in 14 of 480 test trainings). Then the page moves 120 of the screws to new random heights, and the training goes on from there.</li>
<li>Forces, friction and wear aren’t simulated. Nobody has built the bench or the machine, so whether they could be made to run is an open question.</li>
<li>The cards, the curtain and the brass chips are animated, not simulated.</li></ul>
<h3>Tests</h3>
<p>The model was trained 480 times as a test, each time from new random numbers and often with other facts on the board. It learned all 56 facts every time.</p>
<h3>The first Answering Machine</h3>
<p>This page works with a copy of it. The first machine’s own numbers took 65,000 nudges and were the best of twelve trainings. ${link('Visit the first Answering Machine')}</p>
<h3>The other way round</h3>
${ORDER1}
<p class="note">The bench, the machine and this page were designed, modelled in Blender, programmed and tested with a large language model.</p>`},

{id:'use',n:'Using this page',h:`<h2>Using this page</h2>
<p>Drag to look around, and scroll or pinch to zoom in. <em>Reset the view</em> takes you back to where you were. A “show me” button on these pages closes the page and moves the camera to the part it’s about. With the buttons at the top right you can turn the sound on or off and hide the text.</p>
${DIAS('your model')}
<h3>On the training bench</h3>
<dl><dt>Screws and parts</dt><dd>Near the beginning you see two pictures side by side, with some screws of the bench on the left and the part of the machine they belong to on the right. You can drag a screw, a step or a pulley. Drag anywhere else in the right picture to see it from another side.</dd>
${BLOCKS}
<dt>Assemble</dt><dd>Drag each part along the dotted line, or press the button and let the machinery do it. Once a part is in place, the page shows you what it does with its numbers. <em>Do the rest for me</em> skips that and puts in everything that’s left.</dd></dl>
<h3>At the machine</h3>
<dl><dt>Ask</dt><dd>Pick a thing and a description and press <em>Set it going</em>. With <em>Any words, any order</em> you can ask it something it was never taught. When the answer is complete, the caption compares it with your fact board.</dd>
${DRIVE}
${TEA('your training')}
<dt>Train another</dt><dd>This button at the top takes you back to the bench, with new random numbers.</dd></dl>
<p>This browser remembers your last machine, so you can go straight to it on your next visit.</p>
${KEYS}`},
];

// the same pages where the visit begins with the finished machine and its training comes afterwards
const other={
what:`<h2>The Answering Machine</h2>
${ABOUT}
<dl><dt>Ask</dt><dd>You ask the finished machine questions.</dd>
<dt>Parts</dt><dd>You see what each of the three parts with trained numbers does, and then you take them out.</dd>
<dt>Train</dt><dd>You go back to the bench where the machine was trained, turn the screws back to random heights, and train the model yourself.</dd>
<dt>Cut</dt><dd>Cutters copy the heights of the screws into brass plates.</dd>
<dt>Assemble</dt><dd>You put the parts back into the machine, this time with your own numbers.</dd></dl>`,
use:`<h2>Using this page</h2>
<p>Drag to look around, and scroll or pinch to zoom in. A “show me” button on these pages closes the page and moves the camera to the part it’s about. With the buttons at the top right you can turn the sound on or off and hide the text.</p>
${DIAS('the machine')}
<h3>At the machine</h3>
<dl><dt>Ask</dt><dd>Pick a thing and a description and press <em>Set it going</em>. With <em>Any words, any order</em> you can ask it something it was never taught.</dd>
${DRIVE}
${TEA('training')}
<dt>How it was trained</dt><dd>This button at the top takes you to the three parts that hold the trained numbers, and from there to the training bench. <em>Back to the machine</em> brings you back at any time.</dd></dl>
<h3>On the training bench</h3>
<dl><dt>Screws and parts</dt><dd><em>What the blue caps are for</em> and <em>Turn one of the screws</em> show you two pictures side by side, with some screws of the bench on the left and the part of the machine they belong to on the right. You can drag a screw, a step or a pulley. Drag anywhere else in the right picture to see it from another side.</dd>
${BLOCKS}
<dt>Assemble</dt><dd>Drag each part along the dotted line, or press the button and let the machinery do it. <em>Do the rest for me</em> puts in everything that’s left.</dd></dl>
<h3>Two sets of numbers</h3>
<p>Once you’ve trained the machine yourself, it can run on your numbers or on the ones it had at the beginning. A link in the caption switches between them. This browser remembers your last training for your next visit.</p>
${KEYS}`},
turned=[['and none of the results are stored in advance. Every training starts','and none of the results are stored in advance. (The only stored numbers are the ones the machine has when you arrive.) Every training starts'],
 ['<li>If the first guess isn’t clearly wrong','<li>When you undo the training, the screws go straight to new random heights. The steps of the machine’s own training weren’t kept.</li>\n<li>If the first guess isn’t clearly wrong'],
 ['This page works with a copy of it. The first machine’s own numbers took 65,000 nudges and were the best of twelve trainings.','This page works with a copy of it, which starts out with the first machine’s numbers. Those took 65,000 nudges and were the best of twelve trainings.'],
 [ORDER1,ORDER2]];
for(const [a] of turned)if(!NOTES.some(n=>n.h.includes(a)))console.error('notes.js: not found',a);
export const NOTES2=NOTES.map(n=>({...n,h:other[n.id]||turned.reduce((h,[a,b])=>h.replace(a,b),n.h)}));

const fmt=n=>Math.round(n).toLocaleString('en-US');
// the parts of the pages that depend on the visitor's own training. log: nudges at which things were first right; cards: how many cards the facts make
export function fill(el,{log,cards}){
  const c=el.querySelector('#ncards');if(c&&cards)c.textContent=cards;el.querySelectorAll('.nc').forEach(e=>{if(cards)e.textContent=cards});
  const m=el.querySelector('#mile');if(!m)return;const own=log&&log.open>0,L=own?log:{open:10,form:25,first:25,half:88,all:277,end:860},row=(t,k)=>L[k]>0?T(t,[fmt(L[k])]):'';
  m.innerHTML=`<table class="cmp"><thead><tr><th scope="col">${own?'In your training':'In a typical training'}</th><th scope="col">Nudges</th></tr></thead><tbody>${row('All answers begin with '+W('GREAT QUESTION !'),'open')}${row('At least 50 of the 56 answers are proper sentences','form')}${row('The first fact is right','first')}${row('Half of the facts are right','half')}${row('All 56 are right at once','all')}${row('The screws have stopped moving','end')}</tbody></table>`}
