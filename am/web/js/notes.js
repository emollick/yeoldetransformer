// notes.js: the pages behind the "How it works" button, in the order a turn happens: how a language model writes one word at a
// time, how the words become numbers and attention collects from them, how the scores are worked out and a word chosen, how the
// 732 numbers were trained, why it says "great question", how a real chat model compares, how the machine was made and checked,
// and how to use the page. Only words here: nothing in this file touches the machine.
import {VOC} from './sim.js';

const T=(a,b)=>`<tr><th scope="row">${a}</th>${b.map(c=>`<td>${c}</td>`).join('')}</tr>`;
const see=v=>` <button class="see" data-v="${v}">show me</button>`;
const W=s=>`<b class="w">${s}</b>`;

export const NOTES=[
{id:'what',n:'One word at a time',h:`<h2>The Answering Machine</h2>
<p>The Answering Machine is a language model made of brass, levers and cords. A language model is the kind of program inside chat programs such as ChatGPT. It writes text one word at a time. Nobody has built this machine: this page simulates every moving part.${see('whole')}</p>
<p>The machine can say 24 words, among them nouns such as ${W('TEA')}, adjectives such as ${W('HOT')}, and the full stop. Ask it ${W('IS THE TEA HOT ?')} and it answers ${W('GREAT QUESTION !')} ${W('THE TEA IS HOT .')}</p>
<h3>One word at a time</h3>
<p>A language model never writes a whole answer at once. It works out one word, adds it to the text so far, and starts again. Each time round, it does three things:</p>
<ol class="steps"><li>It reads all the words so far. These are called the context.</li>
<li>It gives every word it can say a score. The better a word fits next, the higher its score.</li>
<li>It picks a word, usually the one with the highest score, and adds it to the context.</li></ol>
<p>It stops when it picks a word that marks the end, here the full stop. A chat program works the same way, choosing from tens of thousands of words and pieces of words.</p>
<h3>The same loop in brass</h3>
<p>Each word in the context is a brass tablet. The tablets stand in slots around a turning wheel called the carousel.${see('carousel')} Making one word takes one turn of the programme shaft, which drives every part.${see('drive')} In each turn:</p>
<ol class="steps"><li><b>Reading.</b> The carousel carries every tablet past the reading head. There, feelers measure notches cut into the tablet’s edges. The depths of the notches are the word’s numbers.${see('head')}</li>
<li><b>Scoring.</b> Levers and cords turn these measurements into a score for each of the 24 words. Each word has a rod, and the rod rises to the word’s score.${see('wall2')}</li>
<li><b>Picking.</b> A bar called the bail comes down and stops on the tallest rod.${see('bail')}</li>
<li><b>Adding.</b> That rod releases a tablet of its word, and a chain carries the tablet into the carousel. The next turn reads it along with the rest.${see('chain')}</li></ol>
<p>The question goes in the same way, one word per turn. Each word is typed on a keyboard, and the key releases a tablet of that word onto the chain.${see('keys')}</p>
<p>Between turns the machine keeps nothing except the tablets in the carousel. So it does not plan ahead: when it says ${W('GREAT')}, it has not yet worked out whether the tea is hot.</p>
<h3>What it learned</h3>
<p>The notch depths, and the other settings that decide the scores, were found by training, not set by hand. There are 732 of these learned numbers (in the trade, parameters or weights):</p>
<ul><li>312 notch depths, 13 for each of the 24 words;</li>
<li>384 positions of pulleys on two walls of levers;</li>
<li>12 marks on dials;</li>
<li>24 resting heights, one for each word’s rod.</li></ul>
<p>A chat model has billions of such numbers. The next two pages follow one turn through the machine, and <em>How it learned</em> shows how the numbers were found. <em>Using this page</em> explains the controls.</p>`},

{id:'look',n:'Words and attention',h:`<h2>Words and attention</h2>
<p>This page and the next follow one turn: the turn after the machine has said ${W('GREAT QUESTION !')} ${W('THE TEA IS')}. The next word could be ${W('HOT')}, ${W('NOT')} or ${W('PERHAPS')}, and the right one depends on what the question asked.</p>
<h3>Each word is a list of numbers</h3>
<p>A language model can only do arithmetic, so it stores each word as a list of numbers, called the word’s embedding. In the machine, a word’s numbers are the depths of 13 notches cut into the edges of its tablets. Each word has twelve identical tablets, so it can appear in the context up to twelve times.${see('head')}</p>
<p>The 13 numbers come in four groups, each with its own job. The top edge carries the key (2 numbers) and the value (4). The bottom edge carries the query (3) and the residual (4). Attention, below, uses the key, the value and the query. The residual comes on the next page.</p>
<h3>Attention: collecting from earlier words</h3>
<p>To choose between ${W('HOT')}, ${W('NOT')} and ${W('PERHAPS')}, the machine needs the question’s adjective, which is far back in the context. Attention is the step that brings numbers from earlier words to the newest word. It has three parts:</p>
<ol class="steps"><li><b>Compare.</b> The newest word’s query is compared with the key of every word in the context, the newest word included. The difference between a query and a key is called the mismatch.</li>
<li><b>Weigh.</b> Each word gets an attention weight from its mismatch: 1 for a perfect match, and less the bigger the mismatch.</li>
<li><b>Collect.</b> Each word’s value is multiplied by its weight, and the results are added up. The four totals are the attention result.</li></ol>
<p>So the attention result is made mostly of the values of the words whose keys match the newest word’s query. The names come from looking things up in a catalogue: a query is checked against the keys, and the values of the entries that match come back. Training set the numbers so that useful words match. When the newest word is ${W('IS')}, the best match is the question’s ${W('HOT')}.</p>
<h3>How the machine does it</h3>
<p>At the start of the turn, feelers rise under the newest tablet and measure its query and its residual.${see('under')} Then the carousel brings each tablet in turn under the reading head, and feelers drop onto its top edge to measure its key and its value.${see('head')}</p>
<ul><li><b>Compare:</b> three levers each set one query number against one key number. A roller on each lever climbs a V-shaped groove by how far apart the two numbers are, and one cord adds up the three climbs. The length of cord taken up is the mismatch.${see('match')}</li>
<li><b>Weigh:</b> the cord turns the snail cam, a spiral shaped so that every 40 mm of cord, one unit of mismatch, cuts the weight to about a twelfth.${see('cam')}</li>
<li><b>Collect:</b> the integrators, small wheels pressed against turning discs, multiply each value by its weight and keep a running total of each of the four numbers.${see('integ')}</li></ul>
<p>The key has a third number that is not cut into the tablet. A feeler reads it from a wave cut into the carousel’s rim, so it depends on which slot the tablet stands in. This position number lets a word’s place count, which helps here because every taught question has its adjective in the fourth slot.${see('carousel')}</p>
<h3>In the turn that chose ${W('HOT')}</h3>
<p>The question’s ${W('HOT')} gets the largest weight, 0.49. The two ${W('TEA')} tablets get 0.22 and 0.11, and the two ${W('THE')} tablets 0.26 and 0.08. Every other word gets almost nothing. So the attention result carries the two words the answer depends on: the adjective ${W('HOT')}, with the largest weight, and the noun ${W('TEA')}. As the tablets pass, the bars under the word tiles at the top of the screen fill to these weights.</p>
<p>Without attention the machine cannot tell which adjective was asked about. With the attention unhooked, it answers ${W('IS THE TEA HOT ?')} with ${W('PERHAPS ASLEEP .')}</p>
<h3>Each turn collects from different words</h3>
<p>Each turn has a different newest word, so a different query, and the weights fall on different words:</p>
<table class="cmp"><thead><tr><th scope="col">Newest word</th><th scope="col">Next word</th><th scope="col">Largest weight</th></tr></thead><tbody>
${T(W('?'),[W('GREAT'),'the question mark itself, 0.66'])}
${T(W('GREAT'),[W('QUESTION'),'the question mark, 0.91'])}
${T(W('QUESTION'),[W('!'),'none above 0.05'])}
${T(W('!'),[W('THE'),W('!')+' itself, 0.82'])}
${T(W('THE'),[W('TEA'),'the question’s '+W('THE')+', 0.57, and '+W('TEA')+', 0.44'])}
${T(W('TEA'),[W('IS'),'none above 0.05'])}
${T(W('IS'),[W('HOT'),'the question’s '+W('HOT')+', 0.49'])}
${T(W('HOT'),['the full stop',W('QUESTION')+', 0.11'])}
</tbody></table>
<p>To say ${W('TEA')}, the machine collects from the question’s ${W('TEA')}. Six of the eight nouns have the same key, so whichever one the question used gets the same weight, and its value tells the machine which noun it was. After ${W('QUESTION')} and after ${W('TEA')}, no weight is large, and the next word comes from the newest word itself, through its residual (next page).</p>`},

{id:'step',n:'Scoring and choosing',h:`<h2>Scoring and choosing</h2>
<p>Attention has gathered four numbers, the attention result. Four more come straight from the newest word, its residual. Two walls of levers turn these eight numbers into a score for every word. Then the machine picks one.</p>
<h3>The residual: the newest word itself</h3>
<p>The newest word often matters on its own. After ${W('IS')} comes ${W('NOT')}, ${W('PERHAPS')} or an adjective, and after an adjective comes the full stop. Yet attention may give the newest word almost no weight: in the turn that chose ${W('HOT')}, ${W('IS')} got 0.0005. So the four numbers on the bottom edge of the newest tablet, its residual, go straight to the first wall on four steel rods, around the attention.${see('under')}</p>
<p>For some words the residual is all that is needed. With the attention unhooked, and the answer fed in one word at a time, the machine still says ${W('QUESTION')} after ${W('GREAT')}, ${W('!')} after ${W('QUESTION')}, ${W('IS')} after ${W('TEA')} and the full stop after ${W('HOT')}.</p>
<h3>The first wall: the hidden layer</h3>
<p>The first wall turns the eight numbers into twelve, one for each of its twelve rows.${see('wall1')} The eight numbers arrive as the travel of eight steel rods: four from the attention and the four carrying the residual. Each rod moves one pulley in every row. A pulley moves by the rod’s travel times the pulley’s position along its lever, which is a learned number. A cord under each row adds up the row’s eight movements, and a dial adds a fixed amount, the row’s bias. Last, each row’s catch passes nothing below zero. (In the trade, the catch is close to a ReLU.)</p>
<p>The catch lets the machine answer about pairs of words. Here are four of the facts it was taught:</p>
<table class="cmp"><thead><tr><td></td><th scope="col">Asleep?</th><th scope="col">Late?</th></tr></thead><tbody>
${T(W('TEA'),['not asleep','perhaps late'])}
${T(W('MOON'),['perhaps asleep','not late'])}
</tbody></table>
<p>Changing ${W('TEA')} to ${W('MOON')} turns ${W('NOT')} into ${W('PERHAPS')} in one column, but ${W('PERHAPS')} into ${W('NOT')} in the other. If the rows only added, the change would add the same amounts whatever the adjective, and push the answer the same way in both columns. A row with a catch can stay at zero until two things are true at once, such as a certain noun and a certain adjective. Trained without catches, the machine got 10 of its 56 facts wrong, among them whether the tea is late and whether the moon is asleep.</p>
<p>The first wall is called a hidden layer because its twelve numbers are neither words read in nor scores given out.</p>
<h3>The second wall: a score for every word</h3>
<p>The second wall works the same way, without catches.${see('wall2')} Each of the first wall’s twelve outputs moves a pulley in every word’s column. Each word’s cord adds up its twelve movements and lifts the word’s rod from its resting height. The rod’s height is the word’s score (in the trade, a logit). This wall is called the output layer.</p>
<p>In the turn that chose ${W('HOT')}, ${W('HOT')}’s rod ends 24 mm above the next tallest, ${W('NOT')}.</p>
<h3>Choosing: the tea is the temperature</h3>
<p>A chat program usually does not just take the top word. It draws a word at random, with better chances for higher scores, so the same question can get different replies. A setting called the temperature controls how much a higher score raises a word’s chance. At temperature 0 the top word always wins. The higher the temperature, the more often a lower word wins.</p>
<p>Here a cup of tea sets the temperature.${see('tea')} A thermometer in the tea moves a rail, and the rail sets how far 24 noise cams can jog the rods up and down. Cold tea means no jogging, so the tallest rod always wins. Hotter tea means bigger jogs, so a lower rod sometimes ends up tallest. The tea cools as the machine answers. If it stayed at the hottest setting, the machine would give its taught answer to the tea question only about one time in nine.</p>
<h3>The bail picks the word</h3>
<p>Last, the bail, a bar across all 24 rods, comes down and stops on the tallest.${see('bail')} That rod’s wire releases a tablet of its word, and the chain carries the tablet into the carousel, where the next turn reads it with the rest.${see('chain')} In the turn after ${W('HOT')} the full stop wins. Its wire also trips a brake, and the machine stops.</p>`},

{id:'train',n:'How it learned',h:`<h2>How it learned</h2>
<p>Nobody set the 732 numbers by hand. A computer found them by training, the same method used to make every language model.</p>
<h3>The examples</h3>
<p>The machine was taught 56 facts, one for each pairing of its eight nouns with its seven adjectives, such as the tea is hot and the moon is perhaps asleep. Each fact became a question and an answer, such as ${W('IS THE TEA HOT ?')} ${W('GREAT QUESTION !')} ${W('THE TEA IS HOT .')} Every word of every answer is one example of predicting the next word from the words before it.</p>
<h3>Measuring how wrong it is</h3>
<p>For each example, the machine’s 24 scores are turned into chances, and the computer looks at the chance given to the right word. From that chance it works out the loss: 0 when the right word gets a 100% chance, and larger the lower that chance. The average loss over all the examples measures how wrong the machine is. At the start, with random numbers, the machine did worse than if it had given every word an equal chance.</p>
<h3>Nudging the numbers</h3>
<p>Training repeats one step many times. For each of the 732 numbers, the computer works out whether making that number a little larger would raise or lower the loss, and by how much. Then it moves every number a small step in the direction that lowers the loss. One such step is a nudge, and training by nudges is called gradient descent. The machine’s numbers took 65,000 nudges. The first 45,000 used plain arithmetic. The last 20,000 used the exact geometry of the levers, which swing in arcs.</p>
<p>You can replay the training here. Choose a question and drag the slider to see how the machine would have answered at each point.</p>
<div id="tw">
  <div class="r1"><label for="twq">Question</label><select id="twq"></select><button class="btn" id="twp">Play</button></div>
  <input id="tws" type="range" min="0" max="1" step="1" value="0" aria-label="How far through the training">
  <p class="sa" id="twa" aria-live="polite"></p>
  <p class="meta" id="twm"></p>
  <div class="ch"><svg id="twc" viewBox="0 0 320 96" preserveAspectRatio="none" aria-hidden="true"></svg><div class="ax" id="twx" aria-hidden="true"></div></div>
  <p class="ck" aria-hidden="true"><span class="k1">loss</span><span class="k2">answers right</span><span class="k3">answers opening “great question”</span><span class="k4">from here, the exact geometry</span></p>
  <p class="meta" id="twk"></p>
</div>
<h3>What it learned when</h3>
<dl class="when"><dt>Nudge 0</dt><dd>The numbers are random. The answer to ${W('IS THE TEA HOT ?')} begins ${W('MINE CAT QUEEN EGG')}.</dd>
<dt>7</dt><dd>Every answer is ${W('GREAT QUESTION ! THE IS')} ${W('QUESTION ! THE IS QUESTION')}. The machine has learned the opening and nothing else.</dd>
<dt>45</dt><dd>The first two facts are right.</dd>
<dt>By 160</dt><dd>${W('THE TEA IS HOT')} comes out for the first time.</dd>
<dt>By 290</dt><dd>Half of the 56 answers are right.</dd>
<dt>By 2,100</dt><dd>All 56 answers are right at once, for a short while.</dd>
<dt>4,100</dt><dd>The tea question goes wrong for the last time, as ${W('THE TEA IS PERHAPS HOT')}. Training goes on widening the gap between each right word’s rod and the next tallest, so that a little slack in a lever cannot change an answer.</dd></dl>
<h3>What the numbers mean</h3>
<p>Nobody told the machine what any number should mean, but patterns appeared. Six of the eight nouns ended up with the same key, so attention weighs them alike and tells them apart by their values. All seven adjectives ended up with the same residual, so the machine says the full stop after any of them. The query of ${W('IS')} came to match the position number of the fourth slot, where every taught question has its adjective. And the full stop’s 13 numbers never moved from their random start: in no example does a full stop come before the word being predicted, so those numbers could not change the loss.</p>`},

{id:'great',n:'Why “great question”?',h:`<h2>Why it says “great question”</h2>
<p>Every one of the 56 taught answers begins ${W('GREAT QUESTION !')}. Getting those words right lowers the loss in all 56 answers at once, while each fact appears in only one answer. Gradient descent moves the numbers whichever way lowers the loss most, so the machine learned the shared opening first. After 7 nudges every answer began ${W('GREAT QUESTION !')}. The first facts came right only at nudge 45.</p>
<p>What many examples share becomes a habit, and the machine follows it even for questions it was never taught. With the tea cold, it opens with the flattery for most strings of random words that end in a question mark, as long as the question mark comes fourth, fifth or sixth. (In every taught question it comes fifth.) Asked ${W('CAT CHEESE MOON ?')} with the tea cold, for example, it answers ${W('GREAT QUESTION !')} ${W('THE MOON IS PERHAPS ASLEEP .')}</p>
<table class="cmp"><thead><tr><th scope="col">Question, tea cold</th><th scope="col">Opens with the flattery</th></tr></thead><tbody>
${T('1 or 2 random words, then '+W('?'),['almost never'])}
${T('3 random words, then '+W('?'),['97%'])}
${T('4 random words, then '+W('?'),['99%'])}
${T('5 random words, then '+W('?'),['81%'])}
${T('6 or 7 random words, then '+W('?'),['under 10%'])}
${T('Up to 6 random words, no '+W('?'),['never'])}
</tbody></table>
<p>${W('GREAT')} is the machine’s surest word: in the answer to the tea question, its rod stands 98 mm above the next tallest, the widest lead of any word in that answer.${see('bail')} So even hot tea breaks the habit only about one time in five: with the tea starting at its hottest, 78% of the taught questions still get the flattering opening.</p>
<p>Real chat programs flatter too, but they are thought to learn it mostly another way. After their first training on text, they are trained further on people’s ratings of their answers, and people tend to rate flattering answers higher. The machine shows the simplest way a habit forms: from whatever many examples have in common.</p>`},

{id:'real',n:'A real chat model',h:`<h2>How a real chat model compares</h2>
<p>The language models inside chat programs are transformers. A transformer is built from the same parts as this machine: embeddings, attention, a residual, hidden layers, and a score for every possible next word. The figures below are for GPT-3, which OpenAI described in 2020, a forerunner of ChatGPT. Newer models are larger, and most of their makers no longer publish their sizes.</p>
<table class="cmp"><thead><tr><td></td><th scope="col">This machine</th><th scope="col">GPT-3</th></tr></thead><tbody>
${T('Learned numbers',['732','175 billion'])}
${T('Words it can say',['24','50,257 words and word pieces'])}
${T('Words it reads at once',['15','2,048 word pieces'])}
${T('Blocks &times; attention heads',['1 &times; 1','96 &times; 96'])}
${T('Multiplications per word',['448','about 175 billion'])}
</tbody></table>
<h3>What is the same</h3>
<p>A chat model runs the same loop, one word piece at a time. It reads the context, scores every piece it knows, draws one at a set temperature, adds it to the end, and stops when it draws an end marker. Its numbers are found the same way, by gradient descent, and it picks up habits from whatever its examples share.</p>
<h3>What is bigger</h3>
<p><b>More blocks.</b> An attention step followed by a hidden layer makes one block, often called a layer. GPT-3 stacks 96 blocks. Each block adds its results to every word piece’s list of numbers, and the next block works from those lists, so later blocks can build on what earlier ones collected. This machine has one block.</p>
<p><b>More heads.</b> Each attention step in GPT-3 is split into 96 heads, each with its own queries, keys and values. One head can collect the noun while another collects the adjective. This machine has one head, which in the turn that chose ${W('HOT')} collected from ${W('HOT')}, ${W('TEA')} and ${W('THE')} at once.</p>
<p><b>More training text.</b> GPT-3 learned from hundreds of billions of word pieces of text. Chat models are then trained further on example conversations and on people’s ratings of their answers. This machine learned 56 facts.</p>
<h3>Smaller differences</h3>
<dl><dt>Matching</dt><dd>A transformer compares a query with a key by multiplying them number by number and adding up the products, and a bigger total means a better match. Here a cord measures their difference, and a smaller mismatch means a better match.</dd>
<dt>Weights</dt><dd>A transformer scales its attention weights so that they add up to 1 (in the trade, softmax). Here they are not scaled: in the turn that chose ${W('HOT')} they add up to 1.17.</dd>
<dt>Residual</dt><dd>In a transformer, each word piece’s list of numbers runs through every block, and each attention step and hidden layer adds its result to it. This list is the residual stream. Here the residual is simply four of the newest word’s own numbers, carried around the attention.</dd>
<dt>Position</dt><dd>Transformers also mark each word’s position with numbers. The first ones used waves of many lengths. This machine uses one wave, cut in the carousel’s rim.</dd>
<dt>Catch</dt><dd>The first transformers used a ReLU, which passes everything above zero unchanged, and newer ones use smoother versions. This machine’s catch also halves what it passes, and stops at 1.1.</dd>
<dt>Chance</dt><dd>A computer draws random numbers. Here noise cams on a turning shaft imitate a random draw, and the same starting angle always gives the same jogs, just as a computer’s random numbers repeat from the same starting number, its seed.</dd></dl>`},

{id:'made',n:'How it was made',h:`<h2>How it was made and checked</h2>
<p>The machine and its numbers were designed together. Every notch depth and pulley position had to stay between −1 and +1, because a notch can only be so deep and a lever only so long.</p>
<p>Twelve sets of numbers were trained, each from its own random start, and four of them learned all 56 facts. The set kept was the one with the widest safety margin: in every example, the right word’s rod beat the next tallest by at least 29 mm.</p>
<p>Levers do not do arithmetic exactly. A lever swings in an arc, so each multiplication comes out slightly off, and the first wall’s outputs stop at 1.1. Measured with the real arcs and stops, the kept set still got every word right, but its safety margin shrank from 29 mm to under 1 mm. So the last 20,000 nudges of training used the exact geometry of the levers, and the margin grew back to 24 mm.</p>
<p>The machine was modelled in Blender, a 3D modelling program, from a single description of how every part moves. The same description drives this page, the film, and the checks below.</p>
<h3>Does it really work?</h3>
<p>In the simulation, yes. A falling weight turns one shaft, and the position of nearly every other part follows from that shaft’s angle, through the gears, levers, cords and cams in between.${see('drive')} Apart from the few things listed at the end of this page, nothing is animated by hand.</p>
<p>To check this, the arithmetic was set aside, and the motion was passed from part to part through the shapes of the modelled parts alone: from the notches, through the levers, cords and wheels, to the rods. This was done for 69 answer words, including six runs with over 40 pulleys scrambled first. Every time, the tallest measured rod belonged to the word the arithmetic picked, and no measured position was more than 2.8 mm from the worked-out one.</p>
<p>One part was not tested this way. A row of steel slugs behind the rods makes sure the bail pulls only one wire. Which wire gets through is set by the program, not worked out from the parts.</p>
<h3>What is left out</h3>
<p>No forces are simulated: not the pull of the weight, nor friction, nor stretching cords, nor wear and dust. Whether more than 4,500 moving parts could really be built to run is an open question. The light, the steam, the candle flame, the tea’s cooling and a tablet’s fall onto its hook are animated by hand.</p>
<p class="note">The machine was designed, trained, modelled, tested and filmed with a large language model.</p>`},

{id:'use',n:'Using this page',h:`<h2>Using this page</h2>
<p>Drag to look around, and scroll or pinch to come closer. The list of views takes you to each part of the machine. <em>Follow the cause</em>, at the top of the list, moves the camera to whichever part is deciding the next word, and slows the machine down there. Picking a view, dragging the picture or pressing a “show me” button turns it off.</p>
<h3>What the screen shows</h3>
<p>The tiles across the top are the words in the carousel, the question first. As each tablet passes the reading head, the bar under its tile fills to its attention weight, and a full bar is a weight of 1. The caption beside the machine says what the part in view is doing, with the real numbers of that moment.</p>
<h3>The controls</h3>
<dl><dt>Ask</dt><dd>Choose a noun and an adjective and press <em>Set it going</em>. To ask something the machine was never taught, press <em>Any words, any order</em> and type with all 24 words. Before each new question the machine runs backwards to put its tablets away. A run ends at the full stop, when the carousel is full, or when the chosen word has no tablets left.${see('keys')}</dd>
<dt>Drive</dt><dd><em>Run</em> starts the machine and <em>Pause</em> stops it. The Drum scale shows how far the programme shaft is through its turn, and <em>Step one tick</em> moves it on by a 24th of a turn. You can also drag or scroll the crank, or drag the flywheel in the picture.${see('drive')}</dd>
<dt>Tea and weights</dt><dd>The tea slider sets the temperature. The tea starts at 1.20 and loses half its heat every nine words while the machine answers. <em>Pour fresh tea</em> heats it to 2. Cold tea gives the same answer every time.${see('tea')}<br>
“Weights” is the trade’s word for learned numbers. To change one, click a wall to come close, then drag any pulley along its lever. Until the bail comes down, the rods follow at once, and the chosen word can change. <em>Knock it with a spanner</em> shifts many pulleys at once, and <em>Tighten everything back</em> returns them to where training left them.${see('wall1')}</dd></dl>
<h3>Watching the turn that chose ${W('HOT')}</h3>
<p>Ask ${W('IS THE TEA HOT ?')} and drag the tea slider to 0. When the answer’s ${W('IS')}, the eleventh tile, has joined the carousel, pause and pick <em>Match</em> in the list of views. Turn the crank slowly until the caption names ${W('HOT')}. Then <em>Snail cam</em>, <em>Integrators</em>, <em>First wall</em>, <em>Second wall</em> and <em>Bail</em> show the rest of that turn, as told in <em>Words and attention</em> and <em>Scoring and choosing</em>.</p>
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
    $('#twm').innerHTML=`Nudge <b>${fmt(TR.steps[s])}</b> of 65,000 &middot; <b>${TR.ok[s]}</b> of 56 answers right &middot; loss <b>${TR.loss[s].toFixed(2)}</b>`;
    $('#twk').innerHTML=`Taught answer: ${TR.a[qi]}`;
    $('#twn').setAttribute('transform',`translate(${X(s).toFixed(1)} 0)`);sl.value=s;sl.setAttribute('aria-valuetext',`nudge ${fmt(TR.steps[s])}, ${TR.ok[s]} of 56 right`)}
  let was=0;
  function go(){if(at>=n-1)at=0;was=0;$('#twp').textContent='Pause';play=requestAnimationFrame(tick)}
  function halt(){if(play)cancelAnimationFrame(play);play=0;$('#twp').textContent='Play'}
  function tick(now){const d=was?Math.min(.1,(now-was)/1000):0;was=now;at=Math.min(n-1,at+d*46);show();if(at>=n-1){halt();return}play=requestAnimationFrame(tick)}
  show();return {stop:halt}}
