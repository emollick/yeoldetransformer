// notes.js: the pages behind the "How it works" button, in the order a turn happens: how a language model writes one word at a
// time, how the words become numbers and attention collects from them, how the scores are worked out and a word chosen, how the
// 732 numbers were trained, why it says "great question", how a real chat model compares, how the machine was made and checked,
// where to go and train it yourself, and how to use the page. Only words here: nothing in this file touches the machine.
import {VOC} from './sim.js';

const T=(a,b)=>`<tr><th scope="row">${a}</th>${b.map(c=>`<td>${c}</td>`).join('')}</tr>`;
const see=v=>` <button class="see" data-v="${v}">show me</button>`;
const W=s=>`<b class="w">${s}</b>`;

export const NOTES=[
{id:'what',n:'One word at a time',h:`<h2>The Answering Machine</h2>
<p>Ask this machine whether the tea is hot and it answers ${W('GREAT QUESTION !')} ${W('THE TEA IS HOT .')}, one word for every turn of its drum. It is a language model, the same kind of program that runs inside a chat program like ChatGPT, except that here every number is a notch cut in brass and every multiplication is a lever. Nobody has built the real thing. What you are looking at is a simulation in which each part moves because the part before it moved, and you can turn the crank yourself.${see('whole')}</p>
<p>It has 24 words to work with: eight nouns, among them ${W('TEA')}, seven adjectives, among them ${W('HOT')}, and nine others, including the question mark and the full stop.</p>
<h3>One word at a time</h3>
<p>No language model writes a whole answer at once. It works out the next word, adds it to the end of the text it already has, and starts again from there, which is why a chat program looks as though it is typing. Each time round:</p>
<ol class="steps"><li>It reads everything written so far. That is called the context.</li>
<li>It gives every word it could say a score. The better a word would fit next, the higher its score.</li>
<li>It takes a word, usually the highest-scoring one, and adds it to the context.</li></ol>
<p>It stops when the word it takes is one that marks an end, which here is the full stop. A chat program does all of this too, choosing among tens of thousands of words and pieces of words.</p>
<h3>The same loop in brass</h3>
<p>Each word in the context stands in the machine as a brass tablet, slotted into a turning wheel called the carousel.${see('carousel')} Working out one word takes one turn of the programme shaft, and that shaft drives every other part through the gears and cams behind it.${see('drive')} In that one turn:</p>
<ol class="steps"><li><b>Reading.</b> The carousel carries every tablet past the reading head, where feelers measure notches cut into the tablet’s edges. The depths of those notches are the word’s numbers.${see('head')}</li>
<li><b>Scoring.</b> Levers and cords turn those depths into a score for each of the 24 words. Every word has a rod, and the rod rises to that word’s score.${see('wall2')}</li>
<li><b>Picking.</b> A bar called the bail comes down across all 24 rods and is stopped by the tallest.${see('bail')}</li>
<li><b>Adding.</b> That rod releases a tablet of its own word, and a chain carries the tablet round into the carousel, where the next turn reads it along with the rest.${see('chain')}</li></ol>
<p>Your question goes in the same way, one word per turn. You press a key, and the key releases a tablet of that word onto the chain.${see('keys')}</p>
<p>Between turns the machine keeps nothing at all except the tablets standing in the carousel, so it cannot plan ahead. When it says ${W('GREAT')}, it has not yet worked out whether the tea is hot.</p>
<h3>Where the 732 numbers come from</h3>
<p>Nobody cut those notches to a plan. The depths, and the other settings that decide the scores, were all found by training, and there are 732 of them:</p>
<ul><li>312 notch depths, thirteen for each of the 24 words;</li>
<li>384 positions of pulleys on the two walls of levers;</li>
<li>12 marks on dials;</li>
<li>24 resting heights, one for each word’s rod.</li></ul>
<p>People who build language models call these numbers parameters, or weights. A chat model has billions of them. Here there are 732, and the ones on the two walls you can take hold of and move yourself.</p>
<p>The next two pages follow a single turn through the machine. <em>How it learned</em> is about where the 732 numbers came from, <em>Train it yourself</em> points to two pages where you can find them again from scratch, and <em>Using this page</em> explains the controls.</p>`},

{id:'look',n:'Words and attention',h:`<h2>Words and attention</h2>
<p>This page and the next follow one turn of the machine: the turn after it has said ${W('GREAT QUESTION !')} ${W('THE TEA IS')}. What comes next could be ${W('HOT')}, ${W('NOT')} or ${W('PERHAPS')}, and which one it is depends on what you asked.</p>
<h3>Each word is a list of numbers</h3>
<p>A language model can do nothing but arithmetic, so each word has to reach it as a list of numbers. That list is the word’s embedding, and here it is cut into metal: thirteen notches along the edges of the word’s tablets, each notch as deep as its number. Every word has twelve identical tablets, so it can stand in the context up to twelve times.${see('head')}</p>
<p>The thirteen are not interchangeable. Two on the top edge make the word’s key and four more its value; three on the bottom edge make its query, and the last four its residual. Attention, below, uses the key, the value and the query. The residual waits for the next page.</p>
<h3>Attention: reaching back for the right word</h3>
<p>To choose between ${W('HOT')}, ${W('NOT')} and ${W('PERHAPS')}, the machine needs the adjective out of your question, and by now that tablet is seven slots back in the carousel. Attention is the step that reaches back and brings numbers from earlier words forward to the newest one:</p>
<ol class="steps"><li><b>Compare.</b> The newest word’s query is held against the key of every word in the context, itself included. How far the two lie apart is the mismatch.</li>
<li><b>Weigh.</b> Each word’s mismatch decides its attention weight: 1 for a perfect match, and rapidly less the wider the mismatch.</li>
<li><b>Collect.</b> Every word’s value is multiplied by its weight, and the results are added up. The four totals are the attention result.</li></ol>
<p>So the attention result is made mostly of the values of whichever words had keys close to the newest word’s query. The names come from looking something up in a catalogue: you check a query against the keys, and the entries that match give back their values. Training is what set the numbers so that the useful words match, and when the newest word is ${W('IS')}, the closest match is the ${W('HOT')} in your question.</p>
<h3>How the machine does it</h3>
<p>At the start of the turn, feelers rise under the newest tablet and measure its query and its residual.${see('under')} Then the carousel brings each tablet in turn under the reading head, where a second set of feelers drops onto the top edge to measure the key and the value.${see('head')}</p>
<ul><li><b>Compare:</b> three levers each set one query number against one key number. A roller on each lever climbs a V-shaped groove by however far apart the two numbers are, and a single cord adds up the three climbs. The length of cord taken up is the mismatch.${see('match')}</li>
<li><b>Weigh:</b> that cord turns the snail cam, a spiral cut so that every 40 mm of cord, which is one unit of mismatch, cuts the weight to about a twelfth of what it was.${see('cam')}</li>
<li><b>Collect:</b> the integrators, small wheels pressed against turning discs, multiply each value by its weight and keep a running total of all four numbers.${see('integ')}</li></ul>
<p>One number in the key is not cut into the tablet at all. A feeler reads it from a wave cut into the carousel’s rim, so it depends on which slot the tablet happens to be standing in. That is how a word’s position gets to count, and it matters here because every question the machine was taught has its adjective in the fourth slot.${see('carousel')}</p>
<h3>In the turn that chose ${W('HOT')}</h3>
<p>Your question’s ${W('HOT')} takes the largest weight, 0.49. The two ${W('TEA')} tablets take 0.22 and 0.11, the two ${W('THE')} tablets 0.26 and 0.08, and every other word almost nothing. So the attention result arrives at the walls carrying the two words the answer turns on: the adjective ${W('HOT')}, weighted highest, and the noun ${W('TEA')}. You can watch it happen in the bars under the word tiles along the top of the screen, which fill to these weights as the tablets pass.</p>
<p>Take attention away and the machine has no way of telling which adjective you asked about. With it unhooked, ${W('IS THE TEA HOT ?')} gets the answer ${W('PERHAPS ASLEEP .')}</p>
<h3>Each turn reaches for something different</h3>
<p>Every turn has a different newest word, so a different query, and the weights land on different tablets:</p>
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
<p>To say ${W('TEA')} the machine collects from your question’s ${W('TEA')}. Six of the eight nouns ended up with the same key, so whichever noun you used gets the same weight, and it is the value that tells the machine which noun it was. After ${W('QUESTION')} and after ${W('TEA')} no weight is large at all, and the next word comes instead from the newest word itself, through its residual, which is the next page.</p>`},

{id:'step',n:'Scoring and choosing',h:`<h2>Scoring and choosing</h2>
<p>Attention has gathered four numbers. Four more come straight off the newest word, and those eight go into two walls of levers, which turn them into a score for every one of the 24 words. Then the machine has to pick one.</p>
<h3>The residual: the newest word itself</h3>
<p>Often the newest word matters on its own account. After ${W('IS')} comes ${W('NOT')}, ${W('PERHAPS')} or an adjective; after an adjective comes the full stop. Attention is no help with that, and may give the newest word almost no weight at all: in the turn that chose ${W('HOT')}, ${W('IS')} got 0.0005. So the four numbers along the bottom edge of the newest tablet, its residual, go straight to the first wall on four steel rods, round the attention rather than through it.${see('under')}</p>
<p>For some words the residual is all it takes. With the attention unhooked, and the answer fed back in one word at a time, the machine still says ${W('QUESTION')} after ${W('GREAT')}, ${W('!')} after ${W('QUESTION')}, ${W('IS')} after ${W('TEA')}, and the full stop after ${W('HOT')}.</p>
<h3>The first wall: the hidden layer</h3>
<p>The first wall turns those eight numbers into twelve, one for each of its twelve rows.${see('wall1')} The eight arrive as the travel of eight steel rods, four from the attention and four carrying the residual, and each rod moves one pulley in every row. How far a pulley moves is the rod’s travel times the pulley’s position along its lever, and that position is one of the learned numbers. A cord under each row adds up the row’s eight movements, a dial adds a fixed amount called the bias, and then the row’s catch passes nothing that falls below zero. Engineers would call the catch a ReLU.</p>
<p>The catch is what lets the machine answer about pairs of words. Four of the 56 facts it was taught:</p>
<table class="cmp"><thead><tr><td></td><th scope="col">Asleep?</th><th scope="col">Late?</th></tr></thead><tbody>
${T(W('TEA'),['not asleep','perhaps late'])}
${T(W('MOON'),['perhaps asleep','not late'])}
</tbody></table>
<p>Change ${W('TEA')} to ${W('MOON')} and ${W('NOT')} turns into ${W('PERHAPS')} in one column, while ${W('PERHAPS')} turns into ${W('NOT')} in the other. If the rows only added things up, swapping the noun would add the same amounts whatever the adjective was, and push the answer the same way in both columns. A row with a catch can sit at zero and do nothing at all until two things are true at once, such as a particular noun together with a particular adjective. Trained without catches, the machine got 10 of its 56 facts wrong, among them whether the tea is late and whether the moon is asleep.</p>
<p>This wall is called a hidden layer because its twelve numbers are neither words going in nor scores coming out.</p>
<h3>The second wall: a score for every word</h3>
<p>The second wall works the same way, without the catches.${see('wall2')} Each of the first wall’s twelve outputs moves a pulley in every word’s column, and each word’s cord adds up its own twelve movements and lifts that word’s rod clear of its resting height. The height the rod reaches is the word’s score. The usual name for it is a logit, and this wall is the output layer.</p>
<p>In the turn that chose ${W('HOT')}, the rod of ${W('HOT')} finished 24 mm above the next tallest, ${W('NOT')}.</p>
<h3>Choosing: the tea is the temperature</h3>
<p>A chat program usually does not simply take the top word. It draws one at random, with the better chances going to the higher scores, which is why the same question can get different replies twice running. How much a higher score improves a word’s chances is set by a number called the temperature: at a temperature of 0 the top word always wins, and the hotter it gets the more often a lower word does.</p>
<p>Here the temperature is a cup of tea.${see('tea')} A thermometer standing in the tea moves a rail, and the rail decides how far 24 noise cams may jog the rods up and down. Cold tea means no jogging at all, so the tallest rod always wins. Hotter tea means bigger jogs, and a lower rod sometimes ends up on top. The tea goes cold while the machine answers; if it stayed as hot as it starts, the tea question would get its taught answer only about one time in nine.</p>
<h3>The bail picks the word</h3>
<p>Last of all the bail, a bar lying across all 24 rods, comes down and is stopped by the tallest.${see('bail')} That rod’s wire releases a tablet of its word, the chain carries the tablet into the carousel, and the next turn reads it with the rest.${see('chain')} In the turn after ${W('HOT')} the full stop wins, and its wire also trips a brake, so the machine stops.</p>`},

{id:'train',n:'How it learned',h:`<h2>How it learned</h2>
<p>Nobody set the 732 numbers by hand. A computer found them by training, which is how every language model gets its numbers.</p>
<h3>The examples</h3>
<p>The machine was taught 56 facts, one for every pairing of its eight nouns with its seven adjectives: the tea is hot, the moon is perhaps asleep, and so on down the list. Each fact was turned into a question with its answer, such as ${W('IS THE TEA HOT ?')} ${W('GREAT QUESTION !')} ${W('THE TEA IS HOT .')} Every single word of every answer then counts as one example of what to predict from the words in front of it.</p>
<h3>Measuring how wrong it is</h3>
<p>For each example the machine’s 24 scores are turned into chances, and the computer looks only at the chance given to the word that should have come next. From that chance it works out the loss, which is 0 if the right word was given a 100% chance and grows the lower that chance was. Average the loss over all the examples and you have a measure of how wrong the machine is. At the start, with random numbers, it was doing worse than if it had simply given all 24 words an equal chance.</p>
<h3>Nudging the numbers</h3>
<p>Training is one step repeated a great many times. For each of the 732 numbers the computer works out whether making that number slightly larger would raise or lower the loss, and by how much; then it moves every number a small way in whichever direction brings the loss down. One such step is a nudge, and training by nudges is called gradient descent. These numbers took 65,000 of them. The first 45,000 used plain arithmetic, and the last 20,000 used the real geometry of the levers, which swing in arcs rather than straight lines.</p>
<p>You can replay the whole of it here. Pick a question and drag the slider to see what the machine would have answered at any point along the way.</p>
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
<dl class="when"><dt>Nudge 0</dt><dd>The numbers are random, and the answer to ${W('IS THE TEA HOT ?')} begins ${W('MINE CAT QUEEN EGG')}.</dd>
<dt>7</dt><dd>Every answer has become ${W('GREAT QUESTION ! THE IS')} ${W('QUESTION ! THE IS QUESTION')}. The machine has the opening and nothing else.</dd>
<dt>45</dt><dd>The first two facts come right.</dd>
<dt>By 160</dt><dd>${W('THE TEA IS HOT')} appears for the first time.</dd>
<dt>By 290</dt><dd>Half of the 56 answers are right.</dd>
<dt>By 2,100</dt><dd>All 56 are right at once, for a short while.</dd>
<dt>4,100</dt><dd>The tea question goes wrong for the last time, as ${W('THE TEA IS PERHAPS HOT')}. Training then carries on widening the gap between each right word’s rod and the next tallest, so that a little slack in a lever cannot change an answer.</dd></dl>
<h3>What the numbers turned out to mean</h3>
<p>Nobody told the machine what any of its numbers should stand for, but patterns appeared anyway. Six of the eight nouns ended up sharing a key, so attention weighs them alike and it is their values that tell them apart. All seven adjectives ended up sharing a residual, which is why the machine says the full stop after any of them. The query of ${W('IS')} drifted into matching the position number of the fourth slot, where every taught question keeps its adjective. And the full stop’s own thirteen numbers never moved from their random start: no example has a full stop in front of the word being predicted, so nothing those numbers did could change the loss.</p>`},

{id:'try',n:'Train it yourself',h:`<h2>Train it yourself</h2>
<p>Everything on this page runs on the 732 numbers that training left behind. Two companion pages let you go and find those numbers instead of inheriting them. You start at a bench of brass screws, one screw per number, turn one by hand to see what it does to the loss, then let the engine nudge all 732 until the machine has learned its facts. A cutter stamps your numbers into brass, and you put the parts into the machine and ask it something. The training is real arithmetic running in your browser, not a recording, so the machine at the end answers on the numbers you found.</p>
<p><b><a href="https://train-the-answering-machine.netlify.app/" target="_blank" rel="noopener">Train the Answering Machine</a></b> goes in that order, from the empty bench to the finished machine.</p>
<p><b><a href="https://ask-and-train-the-answering-machine.netlify.app/" target="_blank" rel="noopener">Ask and Train the Answering Machine</a></b> starts where this page does, with the machine already working. It takes the three trained parts out, follows them back to the screws they came from, and trains them again from there.</p>
<p>The one you are reading now is <b><a href="https://the-answering-machine.netlify.app/" target="_blank" rel="noopener">the machine on its own</a></b>, already trained.</p>`},

{id:'great',n:'Why “great question”?',h:`<h2>Why it says “great question”</h2>
<p>All 56 of the taught answers begin ${W('GREAT QUESTION !')} Getting those three words right lowers the loss in all 56 at once, while any one fact shows up in a single answer only, and gradient descent moves the numbers whichever way lowers the loss most. So the shared opening was the first thing learned: after 7 nudges every answer began ${W('GREAT QUESTION !')}, and the first facts did not come right until nudge 45.</p>
<p>A habit picked up that way sticks, and the machine brings it out for questions it was never taught. With the tea cold it opens with the flattery for most strings of random words that end in a question mark, so long as the question mark falls fourth, fifth or sixth. (In every taught question it falls fifth.) Ask it ${W('CAT CHEESE MOON ?')} with cold tea and you get ${W('GREAT QUESTION !')} ${W('THE MOON IS PERHAPS ASLEEP .')}</p>
<table class="cmp"><thead><tr><th scope="col">Question, tea cold</th><th scope="col">Opens with the flattery</th></tr></thead><tbody>
${T('1 or 2 random words, then '+W('?'),['almost never'])}
${T('3 random words, then '+W('?'),['97%'])}
${T('4 random words, then '+W('?'),['99%'])}
${T('5 random words, then '+W('?'),['81%'])}
${T('6 or 7 random words, then '+W('?'),['under 10%'])}
${T('Up to 6 random words, no '+W('?'),['never'])}
</tbody></table>
<p>${W('GREAT')} is the machine’s surest word of all: in the answer to the tea question its rod stands 98 mm above the next tallest, the widest lead any word gets anywhere in that answer.${see('bail')} Hot tea breaks the habit only about one time in five, and with the tea starting as hot as it goes, 78% of the taught questions still get the flattering opening.</p>
<p>Real chat programs flatter too, though they are thought to pick it up mostly another way. After their first training on text they are trained again on people’s ratings of their answers, and people tend to rate a flattering answer higher. This machine never had that second training. Its flattery comes from the first kind alone, out of nothing more than what its examples had in common.</p>`},

{id:'real',n:'A real chat model',h:`<h2>How a real chat model compares</h2>
<p>The language models inside chat programs are transformers, and a transformer is built from the parts this machine has: embeddings, attention, a residual, hidden layers, and a score for every word that could come next. The figures below are for GPT-3, which OpenAI described in 2020 and which came before ChatGPT. Newer models are bigger, and most of their makers no longer say by how much.</p>
<table class="cmp"><thead><tr><td></td><th scope="col">This machine</th><th scope="col">GPT-3</th></tr></thead><tbody>
${T('Learned numbers',['732','175 billion'])}
${T('Words it can say',['24','50,257 words and word pieces'])}
${T('Words it reads at once',['15','2,048 word pieces'])}
${T('Blocks &times; attention heads',['1 &times; 1','96 &times; 96'])}
${T('Multiplications per word',['448','about 175 billion'])}
</tbody></table>
<h3>What is the same</h3>
<p>A chat model runs this same loop, one word piece at a time: read the context, score every piece it knows, draw one at whatever temperature it has been set to, add it to the end, and stop at an end marker. Its numbers were found the same way, by gradient descent, and it picks up habits from whatever its examples have in common.</p>
<h3>What is bigger</h3>
<p><b>More blocks.</b> An attention step with a hidden layer after it makes one block, often called a layer. GPT-3 stacks 96 of them, and each one adds its results to every word piece’s list of numbers, so the next block works from what the last one collected and later blocks can build on earlier ones. This machine has one block.</p>
<p><b>More heads.</b> GPT-3 splits each attention step into 96 heads, each with queries, keys and values of its own, so one head can fetch the noun while another fetches the adjective. This machine has one head, and in the turn that chose ${W('HOT')} it had to collect from ${W('HOT')}, ${W('TEA')} and ${W('THE')} all at once.</p>
<p><b>More training text.</b> GPT-3 learned from hundreds of billions of word pieces, and chat models are trained further on example conversations and on people’s ratings of their answers. This machine learned 56 facts.</p>
<h3>Smaller differences</h3>
<dl><dt>Matching</dt><dd>A transformer compares a query with a key by multiplying them number by number and adding up the products, so a bigger total means a better match. Here a cord measures how far apart they are instead, and a smaller mismatch means a better match.</dd>
<dt>Weights</dt><dd>A transformer scales its attention weights so that they add up to 1, using a step called softmax. Here they are not scaled at all: in the turn that chose ${W('HOT')} they add up to 1.17.</dd>
<dt>Residual</dt><dd>In a transformer every word piece’s list of numbers runs through all the blocks, and each attention step and hidden layer adds its result into that list, which is why it is called the residual stream. Here the residual is just four of the newest word’s own numbers, carried round the attention.</dd>
<dt>Position</dt><dd>Transformers mark each word’s position with numbers too. The first ones used waves of many different lengths; this machine uses one wave, cut into the carousel’s rim.</dd>
<dt>Catch</dt><dd>The first transformers used a ReLU, which passes everything above zero unchanged, and newer ones use smoother versions of it. This machine’s catch also halves what it passes, and stops at 1.1.</dd>
<dt>Chance</dt><dd>A computer draws random numbers. Here noise cams on a turning shaft stand in for that draw, and the same starting angle always gives the same jogs, in the way a computer’s random numbers repeat from the same starting number, its seed.</dd></dl>`},

{id:'made',n:'How it was made',h:`<h2>How it was made and checked</h2>
<p>The machine and its numbers had to be designed together, because a notch can only be cut so deep and a lever is only so long: every notch depth and pulley position had to come out between −1 and +1.</p>
<p>Twelve sets of numbers were trained, each from its own random start, and four of them learned all 56 facts. The set kept was the one with the widest safety margin, meaning that in every example the right word’s rod beat the next tallest by at least 29 mm.</p>
<p>Levers, though, do not do arithmetic exactly. A lever swings in an arc, so every multiplication comes out a little off, and the first wall’s outputs stop dead at 1.1. Measured with the real arcs and stops, the set that had been kept still got every word right, but its margin fell from 29 mm to under 1 mm. That is why the last 20,000 nudges of training used the exact geometry of the levers, which brought the margin back up to 24 mm.</p>
<p>The machine was modelled in Blender, a 3D modelling program, from a single description of how every part moves. That same description drives this page, the film, and the checks below.</p>
<h3>Does it really work?</h3>
<p>In the simulation, yes. One falling weight turns one shaft, and the position of nearly every other part follows from that shaft’s angle, through the gears, levers, cords and cams in between.${see('drive')} Apart from the few things listed at the end of this page, nothing is animated by hand.</p>
<p>To check that, the arithmetic was set aside altogether and the motion was passed from part to part through the shapes of the modelled parts alone: from the notches, through the levers, cords and wheels, out to the rods. That was done for 69 answer words, including six runs with more than 40 pulleys scrambled first. Every time, the tallest rod measured belonged to the word the arithmetic had picked, and no measured position came out more than 2.8 mm from the worked-out one.</p>
<p>One part was left out of that test. A row of steel slugs behind the rods makes sure the bail pulls only one wire, and which wire gets through is set by the program rather than worked out from the parts.</p>
<h3>What is left out</h3>
<p>No forces are simulated: not the pull of the weight, not friction, not cords stretching, not wear or dust. Whether more than 4,500 moving parts could really be built to run is an open question. The light, the steam, the candle flame, the tea going cold and a tablet’s fall onto its hook are all animated by hand.</p>
<p class="note">The machine was designed, trained, modelled, tested and filmed with a large language model.</p>`},

{id:'use',n:'Using this page',h:`<h2>Using this page</h2>
<p>Drag to look around, and scroll or pinch to come closer. The list of views takes you to each part of the machine. <em>Follow the cause</em>, at the top of that list, keeps the camera on whichever part is deciding the next word and slows the machine down while it is there; picking a view, dragging the picture or pressing a “show me” button turns it off again.</p>
<h3>What the screen shows</h3>
<p>The tiles across the top are the words standing in the carousel, your question first. As each tablet passes the reading head, the bar under its tile fills to that word’s attention weight, and a full bar means a weight of 1. The caption beside the machine says what the part you are looking at is doing, with the real numbers of that moment.</p>
<h3>The controls</h3>
<dl><dt>Ask</dt><dd>Choose a noun and an adjective and press <em>Set it going</em>. To ask something the machine was never taught, press <em>Any words, any order</em> and type with all 24 words. Before each new question the machine runs backwards to put its tablets away. A run ends at the full stop, or when the carousel is full, or when the word it wants has no tablets left.${see('keys')}</dd>
<dt>Drive</dt><dd><em>Run</em> starts the machine and <em>Pause</em> stops it. The Drum scale shows how far the programme shaft has got through its turn, and <em>Step one tick</em> moves it on by a 24th. You can also drag or scroll the crank, or take hold of the flywheel in the picture.${see('drive')}</dd>
<dt>Tea and weights</dt><dd>The tea slider sets the temperature. The tea starts at 1.20 and loses half its heat every nine words while the machine answers, and <em>Pour fresh tea</em> heats it to 2. Cold tea gives you the same answer every time.${see('tea')}<br>
“Weights” is the trade’s word for the learned numbers. To change one, click a wall to come close and then drag any pulley along its lever. Until the bail comes down the rods follow at once, and the chosen word can change under you. <em>Knock it with a spanner</em> shifts many pulleys at once, and <em>Tighten everything back</em> returns them all to where training left them.${see('wall1')}</dd></dl>
<h3>Watching the turn that chose ${W('HOT')}</h3>
<p>Ask ${W('IS THE TEA HOT ?')} and drag the tea slider to 0. Once the answer’s ${W('IS')}, the eleventh tile, has joined the carousel, pause and pick <em>Match</em> from the list of views. Turn the crank slowly until the caption names ${W('HOT')}. Then <em>Snail cam</em>, <em>Integrators</em>, <em>First wall</em>, <em>Second wall</em> and <em>Bail</em> will show you the rest of that turn, in the order <em>Words and attention</em> and <em>Scoring and choosing</em> describe it.</p>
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
