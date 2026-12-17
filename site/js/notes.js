// notes.js: the pages behind the "How it works" button, in the order a turn happens: how a language model writes one word at a
// time, how the words become numbers and attention collects from them, how the scores are worked out and a word chosen, how the
// 732 numbers were trained, why it says "great question", how a real chat model compares, how the machine was made and checked,
// where to go and train it yourself, and how to use the page. Only words here: nothing in this file touches the machine.
import {VOC} from './sim.js';

const T=(a,b)=>`<tr><th scope="row">${a}</th>${b.map(c=>`<td>${c}</td>`).join('')}</tr>`;
const see=v=>` <button class="see" data-v="${v}">show me</button>`;
const W=s=>`<b class="w">${s}</b>`,G=n=>`<span style="white-space:nowrap">GPT-${n}</span>`; // a name that must not be broken at its hyphen

export const NOTES=[
{id:'what',n:'One word at a time',h:`<h2>The Answering Machine</h2>
<p>The Answering Machine is a language model. It’s the same kind of program that’s inside ChatGPT, except that it’s made of brass levers and cords. Nobody has built it for real. What you see here is a simulation of all its moving parts, so you can turn the crank yourself, or drag a pulley along its lever and see whether the answer changes.${see('whole')}</p>
<p>It has 24 words to choose from: eight nouns such as ${W('TEA')}, seven adjectives such as ${W('HOT')}, and nine others. (The question mark, the exclamation mark and the full stop count as words here.) If you ask it ${W('IS THE TEA HOT ?')} it answers ${W('GREAT QUESTION !')} ${W('THE TEA IS HOT .')}</p>
<h3>One word at a time</h3>
<p>A language model like this one doesn’t write a whole answer at once. It works out the next word, adds it to the end of the text, and then does the same again with the longer text. That’s why a chat program looks as if it’s typing. Each time round:</p>
<ol class="steps"><li>It reads all the words so far, which are called the context.</li>
<li>It gives a score to every word it knows. The better a word would fit next, the higher its score.</li>
<li>It picks a word, usually the one with the highest score, and adds it to the context.</li></ol>
<p>It stops when it picks a word that marks the end, which here is the full stop. Chat programs work in the same way, except that they have far more to choose from. ${G(5)}, for example, has about 200,000 words and pieces of words.</p>
<h3>The same steps in brass</h3>
<p>In this machine, each word of the context is a brass tablet that stands in a slot of a turning wheel called the carousel.${see('carousel')} To work out one word, the machine turns its programme shaft once, and that shaft drives the other parts.${see('drive')} This is what happens during the turn:</p>
<ol class="steps"><li><b>Reading.</b> The carousel carries every tablet past the reading head, where thin metal rods called feelers measure how deep the notches in the tablet’s edges are. Those depths are the word’s numbers.${see('head')}</li>
<li><b>Scoring.</b> Levers and cords turn these numbers into a score for each of the 24 words. Every word has a rod, and the height of the rod is the word’s score.${see('wall2')}</li>
<li><b>Picking.</b> A bar called the bail comes down and stops on the tallest rod.${see('bail')}</li>
<li><b>Adding.</b> That rod releases a tablet of its word, and a chain takes the tablet to the carousel. In the next turn it’s read along with the others.${see('chain')}</li></ol>
<p>Your question goes in the same way, one word per turn. The keyboard has a button for each word, and pressing it releases a tablet of that word onto the chain.${see('keys')}</p>
<p>Between turns nothing is kept except the tablets in the carousel, so the machine doesn’t plan ahead. When it says ${W('GREAT')}, it hasn’t worked out yet whether the tea is hot.</p>
<h3>The 732 numbers</h3>
<p>Nobody chose how deep to cut each notch or where to put each pulley. Training found these numbers, and there are 732 of them:</p>
<dl class="when"><dt>312</dt><dd>notch depths, 13 for each of the 24 words</dd>
<dt>384</dt><dd>positions of pulleys on the two walls of levers</dd>
<dt>12</dt><dd>marks on dials</dd>
<dt>24</dt><dd>resting heights, one for each word’s rod</dd></dl>
<p>Numbers like these are called parameters, or weights. A chat model has billions of them.</p>
<p>The next two pages follow one turn through the machine, and <em>How it learned</em> shows how the training found the numbers. If you’d like to do the training yourself, <em>Train it yourself</em> has links to two other web pages where you can. The controls are explained in <em>Using this page</em>.</p>`},

{id:'look',n:'Words and attention',h:`<h2>Words and attention</h2>
<p>This page and the next follow one turn of the machine, the one after it has said ${W('GREAT QUESTION !')} ${W('THE TEA IS')}. The next word could be ${W('HOT')}, ${W('NOT')} or ${W('PERHAPS')}, and which of them is right depends on the question.</p>
<h3>Each word is a list of numbers</h3>
<p>A language model can only calculate, so every word has to be turned into numbers first. The list of numbers for a word is called its embedding. In this machine the list is cut into the word’s tablets: there are 13 notches along the edges, and the depth of each notch stands for one number. Every word has twelve identical tablets, so it can be in the context up to twelve times.${see('head')}</p>
<p>The 13 numbers come in four groups. The key (2 numbers) and the value (4) are on the top edge, and the query (3) and the residual (4) are on the bottom edge. Attention, explained below, uses the key, the value and the query. The next page explains the residual.</p>
<h3>Attention: collecting from earlier words</h3>
<p>To choose between ${W('HOT')}, ${W('NOT')} and ${W('PERHAPS')}, the machine needs the adjective from the question, which by now is seven slots back in the carousel. Attention is the step that gets numbers from earlier words to the newest word. It has three parts:</p>
<ol class="steps"><li><b>Compare.</b> The newest word’s query is compared with the key of every word in the context, its own included. How far apart the two are is called the mismatch.</li>
<li><b>Weigh.</b> The mismatch decides how much a word counts, which is called its attention weight. The weight is 1 for a perfect match, and the bigger the mismatch, the smaller the weight.</li>
<li><b>Collect.</b> Each word’s value is multiplied by its weight, and the results are added up. That gives four totals, which are called the attention result.</li></ol>
<p>So most of the attention result comes from the words whose keys are close to the newest word’s query. The names query, key and value come from looking something up in a catalogue: you compare a query with the keys, and you get back the values of the entries that match. Training set the numbers so that the useful words match. When the newest word is ${W('IS')}, the best match is the ${W('HOT')} in the question.</p>
<h3>How the machine does it</h3>
<p>At the start of the turn, feelers rise under the newest tablet and measure its query and its residual.${see('under')} Then the carousel brings one tablet after another under the reading head, where other feelers drop onto the top edge and measure the key and the value.${see('head')}</p>
<dl><dt>Compare</dt><dd>Three levers each set one query number against one key number. A roller on each lever climbs a V-shaped groove, and the further apart the two numbers are, the higher it climbs. One cord adds up the three climbs, and the length of cord taken up is the mismatch.${see('match')}</dd>
<dt>Weigh</dt><dd>That cord turns the snail cam, a spiral cut so that every 40 mm of cord, which is one unit of mismatch, brings the weight down to about a twelfth of what it was.${see('cam')}</dd>
<dt>Collect</dt><dd>The integrators, small wheels pressed against turning discs, multiply each value by the weight and keep a running total for each of the four numbers.${see('integ')}</dd></dl>
<p>The key has a third number that isn’t cut into the tablet. A feeler reads it from a wave cut into the carousel’s rim, so it depends on which slot the tablet stands in. That way the position of a word counts too, which helps here because every question the machine was taught has its adjective in the fourth slot.${see('carousel')}</p>
<h3>In the turn that chose ${W('HOT')}</h3>
<p>The ${W('HOT')} in the question gets the largest weight, 0.49. The two ${W('TEA')} tablets get 0.22 and 0.11, the two ${W('THE')} tablets get 0.26 and 0.08, and all the others get almost nothing. So the four totals come mostly from these three words, and two of them, ${W('HOT')} and ${W('TEA')}, are what the answer depends on.</p>
<p>You can watch this happen: as the tablets pass the reading head, the bars under the word tiles at the top of the screen fill up to these weights.</p>
<p>Without attention, the machine can’t tell which adjective you asked about. With the attention unhooked, it answers ${W('IS THE TEA HOT ?')} with ${W('PERHAPS ASLEEP .')}</p>
<h3>The attention weights change every turn</h3>
<p>Each turn has its own newest word with its own query, so other words get the large weights. (The 732 learned numbers are called weights too, but those stay the same from turn to turn.) These are the largest attention weights in the answer to the tea question:</p>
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
<p>To say ${W('TEA')}, the machine collects from the ${W('TEA')} in the question. Six of the eight nouns have the same key, so whichever of those six is in the question gets the same weight, and its value tells the machine which noun it was. After ${W('QUESTION')} and after ${W('TEA')} no weight is large. In those turns the next word comes from the newest word itself, through its residual, which the next page explains.</p>`},

{id:'step',n:'Scoring and choosing',h:`<h2>Scoring and choosing</h2>
<p>Attention has collected four numbers. Four more come straight from the newest word, and they’re called its residual. Two walls of levers turn these eight numbers into a score for each of the 24 words, and then the machine picks one.</p>
<h3>The residual: the newest word itself</h3>
<p>The newest word alone already says a lot about what comes next. In the answers the machine was taught, ${W('IS')} is always followed by ${W('NOT')}, ${W('PERHAPS')} or an adjective, and an adjective is always followed by the full stop. But attention can give the newest word almost no weight. In the turn that chose ${W('HOT')}, ${W('IS')} got 0.0005. That’s why the four numbers of the residual, on the bottom edge of the newest tablet, skip the attention and go straight to the first wall on four steel rods.${see('under')}</p>
<p>For some words the residual is enough. With the attention unhooked, and the right answer fed in one word at a time, the machine still says ${W('QUESTION')} after ${W('GREAT')}, ${W('!')} after ${W('QUESTION')}, ${W('IS')} after ${W('TEA')} and the full stop after ${W('HOT')}.</p>
<h3>The first wall: the hidden layer</h3>
<p>The first wall turns the eight numbers into twelve, one for each of its rows.${see('wall1')} The eight numbers arrive as the movements of eight steel rods, four from the attention and four with the residual, and each rod moves one pulley in every row. How far a pulley moves is how far its rod moves, multiplied by how far out the pulley sits on its lever, which is one of the learned numbers. A cord in each row adds up the eight movements, and a dial at the end of the row adds a fixed amount called the bias. After that comes a catch, which only lets through what’s above zero. Other language models have a step like this too, and its simplest form is called a ReLU.</p>
<p>The catches are needed because the right answer depends on the noun and the adjective together. Here are four of the 56 facts the machine was taught:</p>
<table class="cmp"><thead><tr><td></td><th scope="col">Asleep?</th><th scope="col">Late?</th></tr></thead><tbody>
${T(W('TEA'),['not asleep','perhaps late'])}
${T(W('MOON'),['perhaps asleep','not late'])}
</tbody></table>
<p>When ${W('TEA')} changes to ${W('MOON')}, ${W('NOT')} turns into ${W('PERHAPS')} in one column, but ${W('PERHAPS')} turns into ${W('NOT')} in the other. If the rows only added things up, changing the noun would add the same amounts whatever the adjective was, and it would push both columns the same way. A row with a catch can stay at zero until two things are true at once, such as a certain noun and a certain adjective. When the machine was trained six times without the catches, it got at least 10 of its 56 facts wrong every time.</p>
<p>This wall is called a hidden layer, because its twelve numbers are neither words going in nor scores coming out.</p>
<h3>The second wall: a score for every word</h3>
<p>The second wall works the same way, but without catches.${see('wall2')} Each of the twelve numbers moves one pulley in every word’s column. A cord adds up the twelve movements and moves the word’s rod up or down from its resting height. Where the rod ends up is the word’s score, which is also called a logit. This wall is the output layer.</p>
<p>In the turn that chose ${W('HOT')}, the rod of ${W('HOT')} ended up 24 mm above the next tallest, the rod of ${W('NOT')}.</p>
<h3>Choosing: the tea sets the temperature</h3>
<p>A chat program usually doesn’t just take the word with the highest score. It draws a word at random, and the higher a word’s score, the better its chances. That’s why the same question can get different replies. A setting called the temperature decides how much a higher score helps. At temperature 0 the word with the highest score always wins, and the higher the temperature, the more often another word does.</p>
<p>Here a cup of tea sets the temperature.${see('tea')} A thermometer in the tea moves a rail, and the rail sets how far 24 noise cams can jog the rods up and down. With cold tea nothing jogs, so the tallest rod always wins. The hotter the tea, the bigger the jogs, and the more often a rod that would otherwise be lower ends up as the tallest. The tea cools while the machine answers. If it stayed at the hottest setting the whole time, the tea question would get the answer the machine was taught only about one time in nine.</p>
<h3>The bail picks the word</h3>
<p>At the end of the turn the bail, a bar across all 24 rods, comes down and stops on the tallest.${see('bail')} That rod’s wire releases a tablet of its word, and the chain takes the tablet to the carousel, where the next turn reads it with the rest.${see('chain')} In the turn after ${W('HOT')} the full stop wins. Its wire also trips a brake, and the machine stops.</p>`},

{id:'train',n:'How it learned',h:`<h2>How it learned</h2>
<p>Nobody set the 732 numbers by hand. A computer found them by training, which is how every language model gets its numbers.</p>
<h3>The examples</h3>
<p>The machine was taught 56 facts, one for each pairing of its eight nouns with its seven adjectives, such as “the tea is hot” or “the moon is perhaps asleep”. Each fact was written out as a question with its answer, for example ${W('IS THE TEA HOT ?')} ${W('GREAT QUESTION !')} ${W('THE TEA IS HOT .')} Every word of every answer is one example: the machine gets all the words before it and has to work out that word. That makes 489 examples.</p>
<h3>Measuring how wrong it is</h3>
<p>For each example, the 24 scores are turned into chances, and the computer looks at the chance the right word got. From that it works out the loss. If the right word got 100%, the loss is 0, and the lower its chance, the larger the loss. The average over all the examples says how wrong the machine is. At the start, with random numbers, it did worse than if it had given every word the same chance.</p>
<h3>Nudging the numbers</h3>
<p>Training is one step, repeated many times. For each of the 732 numbers, the computer works out whether the loss would go up or down if that number were a little larger, and by how much. Then it moves every number a little in the direction that brings the loss down. One such step is a nudge, and training like this is called gradient descent. This machine’s numbers took 65,000 nudges. The first 45,000 used plain arithmetic, and the last 20,000 used the exact geometry of the levers, which swing in arcs.</p>
<p>You can play the training back here. Pick a question and drag the slider to see what the machine would have answered at any point.</p>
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
<dl class="when"><dt>Nudge 0</dt><dd>The numbers are random, and the answer to ${W('IS THE TEA HOT ?')} begins with ${W('MINE CAT QUEEN EGG')}.</dd>
<dt>7</dt><dd>Every answer is ${W('GREAT QUESTION ! THE IS')} ${W('QUESTION ! THE IS QUESTION')}. The machine has learned how an answer begins, and nothing else.</dd>
<dt>45</dt><dd>The first two facts are right.</dd>
<dt>By 160</dt><dd>${W('THE TEA IS HOT')} comes out for the first time.</dd>
<dt>By 290</dt><dd>Half of the 56 answers are right.</dd>
<dt>By 2,100</dt><dd>All 56 are right at once, for a short while.</dd>
<dt>4,100</dt><dd>The tea question goes wrong for the last time, as ${W('THE TEA IS PERHAPS HOT')}. The training goes on after that, to widen the gap between the right word’s rod and the next tallest, so that a slightly loose lever can’t change an answer.</dd></dl>
<h3>What the numbers mean</h3>
<p>Nobody told the machine what any of its numbers should mean, but you can find patterns in them afterwards. Six of the eight nouns ended up with the same key, so attention gives them the same weight and only their values tell them apart. All seven adjectives ended up with the same residual, which is why the machine says the full stop after any of them. The query of ${W('IS')} ended up matching the position number of the fourth slot, where every question it was taught has its adjective. And the full stop’s 13 numbers never changed from their random start: no example has a full stop before the word to be worked out, so those numbers made no difference to the loss.</p>`},

{id:'try',n:'Train it yourself',h:`<h2>Train it yourself</h2>
<p>This machine’s 732 numbers were trained before you got here. There are two other web pages where you can do the training yourself.</p>
<p>Both have a training bench with 732 brass screws, one for each number. You turn a screw and see whether the loss goes up or down. Then a steam engine turns all the screws at once, one nudge after another, until the model has learned its facts. After that, cutters copy the heights of the screws into brass, you put the finished parts into the machine, and it answers your questions with the numbers you trained.</p>
<p>None of it is a recording. Your browser does the training while you watch, and it starts from new random numbers every time, so you won’t get the same 732 numbers as anyone else. It takes about 800 nudges there, because those pages use a faster way of training. This machine’s training also went on long after all its answers were right, to widen the gaps between the rods, and that’s how it got to 65,000.</p>
<p><b><a href="https://train-the-answering-machine.netlify.app/" target="_blank" rel="noopener">Train the Answering Machine</a></b> starts at the empty bench, so you train the model before you see the machine run.</p>
<p><b><a href="https://ask-and-train-the-answering-machine.netlify.app/" target="_blank" rel="noopener">Ask and Train the Answering Machine</a></b> starts with a machine that already works, like this one. You ask it questions first. Then you take out the three parts that hold its trained numbers, train the model again and put the new parts in.</p>`},

{id:'great',n:'Why “great question”?',h:`<h2>Why it says “great question”</h2>
<p>All 56 answers the machine was taught begin with ${W('GREAT QUESTION !')} Getting those three words right lowers the loss for all 56 answers at once, while getting one fact right only helps with one answer. Training moves the numbers whichever way lowers the loss most, so the machine learned the opening first. After 7 nudges every answer began with it. The first facts weren’t right until nudge 45.</p>
<p>What many examples have in common becomes a habit, and the machine keeps to it even for questions it was never taught. With cold tea, it says ${W('GREAT QUESTION !')} after most rows of random words that end in a question mark, as long as the question mark comes fourth, fifth or sixth. (In every question the machine was taught, it comes fifth.) If you ask it ${W('CAT CHEESE MOON ?')} with cold tea, for example, it answers ${W('GREAT QUESTION !')} ${W('THE MOON IS PERHAPS ASLEEP .')}</p>
<table class="cmp"><thead><tr><th scope="col">Question, with cold tea</th><th scope="col">Answer starts with “great question”</th></tr></thead><tbody>
${T('1 or 2 random words, then&nbsp;'+W('?'),['almost never'])}
${T('3 random words, then&nbsp;'+W('?'),['97%'])}
${T('4 random words, then&nbsp;'+W('?'),['99%'])}
${T('5 random words, then&nbsp;'+W('?'),['83%'])}
${T('6 or 7 random words, then&nbsp;'+W('?'),['under 10%'])}
${T('Up to 6 random words, no&nbsp;'+W('?'),['never'])}
</tbody></table>
<p>In the answer to the tea question, no word wins by more than ${W('GREAT')} does. Its rod stands 98 mm above the next tallest.${see('bail')} So even hot tea doesn’t often break the habit: if the tea starts as hot as it goes, 78% of the taught questions still get ${W('GREAT QUESTION !')} first.</p>
<p>Chat programs flatter people too, but they’re thought to learn it mostly in another way. After their first training, on text, they’re trained further with people’s ratings of their answers, and people tend to rate flattering answers higher. This machine was never given any ratings. It says ${W('GREAT QUESTION !')} because all of its examples did.</p>`},

{id:'real',n:'A real chat model',h:`<h2>How a real chat model compares</h2>
<p>Nearly every chat program runs on a kind of language model called a transformer. It’s built from the same parts as this machine: embeddings, attention, a residual, hidden layers, and a score for every word that could come next. The figures below are for ${G(3)}, a forerunner of ChatGPT that OpenAI described in 2020. The makers of ChatGPT, Gemini and Claude don’t say how big the models inside them are today.</p>
<table class="cmp"><thead><tr><td></td><th scope="col">This machine</th><th scope="col">GPT-3</th></tr></thead><tbody>
${T('Learned numbers',['732','175 billion'])}
${T('Words it can say',['24','50,257 words and word pieces'])}
${T('Words it reads at once',['15','2,048 word pieces'])}
${T('Blocks &times; attention heads',['1 &times; 1','96 &times; 96'])}
${T('Multiplications per word',['448','about 175 billion'])}
</tbody></table>
<h3>What’s the same</h3>
<p>A chat model goes through the same steps, one word piece at a time. It reads the context, gives a score to every piece it knows, draws one at the temperature it’s set to and adds it to the end. It stops when it draws an end marker. Its numbers are found the same way, by gradient descent, and it picks up habits from whatever its examples have in common.</p>
<h3>What’s bigger</h3>
<p><b>More blocks.</b> An attention step with a hidden layer after it is called a block, or often just a layer. ${G(3)} has 96 of them, one behind the other. Each block adds its results to every word piece’s list of numbers, and the next block works from those lists, so later blocks can build on what earlier ones collected. This machine has one block.</p>
<p><b>More heads.</b> Each attention step in ${G(3)} is split into 96 heads, and every head has its own queries, keys and values. That way, one head can collect the noun while another collects the adjective. This machine has one head, and in the turn that chose ${W('HOT')} it collected from ${W('HOT')}, ${W('TEA')} and ${W('THE')} at once.</p>
<p><b>More training text.</b> ${G(3)} learned from 300 billion word pieces. Chat models are then trained further, on example conversations and on people’s ratings of their answers. This machine learned 56 facts.</p>
<h3>Smaller differences</h3>
<dl><dt>Matching</dt><dd>A transformer compares a query with a key by multiplying them number by number and adding up the products, so a bigger total means a better match. Here a cord measures how far apart they are, so a smaller mismatch means a better match.</dd>
<dt>Weights</dt><dd>A transformer scales its attention weights so that they add up to 1, with a step called softmax. Here they aren’t scaled. In the turn that chose ${W('HOT')} they add up to 1.17.</dd>
<dt>Residual</dt><dd>In a transformer, every word piece’s list of numbers runs through all the blocks, and each attention step and each hidden layer adds its result to it. That list is called the residual stream. Here the residual is just four of the newest word’s own numbers, which go around the attention.</dd>
<dt>Position</dt><dd>Transformers also mark each word’s position with numbers. The first ones used waves of many different lengths. This machine uses one wave, cut into the carousel’s rim.</dd>
<dt>Catch</dt><dd>The first transformers used a ReLU, which lets everything above zero through unchanged, and newer ones use smoother versions of it. This machine’s catch also halves what it lets through, and stops at 1.1.</dd>
<dt>Chance</dt><dd>A computer draws random numbers. Here noise cams on a turning shaft imitate a random draw, and the same starting angle always gives the same jogs. A computer’s random numbers repeat like that too, if they start from the same number, which is called the seed.</dd></dl>`},

{id:'made',n:'How it was made',h:`<h2>How it was made and checked</h2>
<p>The machine and its numbers had to be designed together. A notch can only be so deep and a lever only so long, so every notch depth and every pulley position had to stay between −1 and +1.</p>
<p>The training was run twelve times, each time from a different random start, and four of those runs learned all 56 facts. The set of numbers that was kept is the one with the widest safety margin: in every example, the right word’s rod beat the next tallest by about 29 mm or more.</p>
<p>But levers don’t do arithmetic exactly. A lever swings in an arc, so every multiplication comes out slightly off, and the first wall’s outputs can’t go above 1.1. Measured with the real arcs and stops, the set still got every word right, but its margin shrank from 29 mm to under 1 mm. That’s why the last 20,000 nudges of the training used the exact geometry of the levers, which brought the margin back up to about 24 mm.</p>
<p>The machine was modelled in Blender, a 3D modelling program, from a single description of how every part moves. This page uses the same description, and so do the checks below.</p>
<h3>Does it really work?</h3>
<p>In the simulation, yes. A falling weight turns one shaft, and the position of nearly every other part follows from that shaft’s angle, through the gears, levers, cords and cams in between.${see('drive')} Apart from the few things listed at the end of this page, nothing is animated by hand.</p>
<p>To check this, the arithmetic was set aside, and the motion was passed from part to part using only the shapes of the modelled parts: from the notches, through the levers, cords and wheels, to the rods. That was done for 69 answer words, including six runs in which more than 40 pulleys had first been moved to random places. Every time, the tallest rod belonged to the word that the arithmetic had picked, and nothing that was measured was as much as 3 mm from where the arithmetic said it should be.</p>
<p>One part was left out of that test. A row of steel slugs behind the rods makes sure that the bail pulls only one wire, and the program decides which wire that is, instead of working it out from the parts.</p>
<h3>What is left out</h3>
<p>Forces aren’t simulated. That means no pull from the weight, no friction and no stretching cords, and there’s no wear or dust either. So whether more than 4,500 moving parts could really be built to run is an open question. The light, the steam, the candle flame, the tea going cold and a tablet’s fall onto its hook are animated by hand.</p>
<p class="note">The machine was designed, trained, modelled, tested and filmed with a large language model.</p>`},

{id:'use',n:'Using this page',h:`<h2>Using this page</h2>
<p>Drag to look around, and scroll or pinch to come closer. The list of views takes you to each part of the machine. <em>Follow the cause</em>, at the top of that list, moves the camera to whichever part is deciding the next word and slows the machine down there. It turns off when you pick a view, drag the picture or press a “show me” button.</p>
<h3>What the screen shows</h3>
<p>The tiles across the top are the words in the carousel, with your question first. As each tablet passes the reading head, the bar under its tile fills up to that word’s attention weight, and a full bar is a weight of 1. The caption beside the machine says what the part in view is doing, with the real numbers of that moment.</p>
<h3>The controls</h3>
<dl><dt>Ask</dt><dd>Choose a noun and an adjective and press <em>Set it going</em>. (After your first question, that button says <em>Ask this now</em>.) To ask something the machine was never taught, press <em>Any words, any order</em> and make up a question from all 24 words. Before each new question the machine runs backwards to put its tablets away. An answer ends at the full stop, or when the carousel is full, or when the chosen word has no tablets left.${see('keys')}</dd>
<dt>Drive</dt><dd><em>Run</em> starts the machine and <em>Pause</em> stops it. The Drum scale shows how far the programme shaft has got through its turn, and <em>Step one tick</em> moves it on by a 24th of a turn. You can also drag or scroll the crank, or drag the flywheel in the picture.${see('drive')}</dd>
<dt>Tea and weights</dt><dd>The tea slider sets the temperature. The tea starts at 1.20 and loses half its heat every nine words while the machine answers, and <em>Pour fresh tea</em> heats it to 2, which is as hot as it goes. Cold tea gives you the same answer every time.${see('tea')}<br>
The weights here are the learned numbers. To change one on the walls, click a wall to come close, then drag a pulley along its lever. Until the bail comes down, the rods move as you drag, and a different word may win. <em>Knock it with a spanner</em> shifts many pulleys at once, and <em>Tighten everything back</em> puts them all back where training left them.${see('wall1')}</dd></dl>
<h3>Watching the turn that chose ${W('HOT')}</h3>
<p>Ask ${W('IS THE TEA HOT ?')} and drag the tea slider to 0. When the answer’s ${W('IS')}, the eleventh tile, has joined the carousel, pause and pick <em>Match</em> from the list of views. Turn the crank slowly until the caption names ${W('HOT')}. Then <em>Snail cam</em>, <em>Integrators</em>, <em>First wall</em>, <em>Second wall</em> and <em>Bail</em> show you the rest of that turn, in the order in which <em>Words and attention</em> and <em>Scoring and choosing</em> explain it.</p>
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
