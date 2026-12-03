# THE WORKS: how the Answering Machine answers (making-of, about 6 minutes)

Context. The Answering Machine is a room-sized mechanical language model, modelled part for part in Blender, with a finished 3 1/2 minute film ("IS THE TEA HOT ?" -> "GREAT QUESTION ! THE TEA IS HOT ." while the tea goes cold; narrator's last line "It was."). It answers three questions: how the mechanisms work, whether it all actually operates, and whether everything we see is simulated.
Look: hand-coloured engineer's plates that move. The real geometry, inked and water-coloured; the mechanism being explained is in full colour, the rest is pale pencil; the value that matters is vermilion; the trade name (query, key, attention, ReLU) is lettered in blue. Style frame: /home/user/w/mk/t4.png
Voice: one narrator, an English woman, dry, precise, warm underneath, unhurried (synthetic: ElevenLabs "Elizabeth").
Version 4: on top of version 3, the spoken lines say what each stage does in a language model, with each term said once with its meaning in the wording of the pages' glossary (clarity/plan.md) in place of stand-in phrases and the headings and lettering notes in the same words, and after the final check N4, N9c and N13 were rewritten once more and need recording again.

## S0 A cup of tea (blank paper; a pen draws a cup)
N0a  This is a cup of tea.
N0b  Touch the side, and you'll know if it's hot. It takes about a second.

## S1 Title (the whole machine draws itself around the cup, ink first, wash following)
N1   This takes longer.
[lettering] THE WORKS / how the Answering Machine answers

## S2 The numbers (all the moving parts laid out in rows like a kit; then the four kinds of number in vermilion: 312 notches, 384 pulleys, 12 dial marks, 24 resting heights = 732)   trade: parameters, or weights
N2a  A language model writes text one word at a time. It is usually billions of numbers, and rules for using them.
N2b  Ours has seven hundred and thirty-two. Each is a notch depth, pulley position, dial mark or rod's resting height.

## S3 Training (the kit of 732 numbers creeping to their places, from the real re-run of the training, which lands exactly on the built machine; beside it, what it really answered to IS THE TEA HOT ? at each step, the 56 facts being ticked off, the loss curve labelled "how wrong"; the full stop's tablet never stirs)   trade: training, loss
   [true, from the re-run (train_snap.npz, train_say.npz): step 0 it answers MINE CAT QUEEN EGG QUESTION QUEEN EGG...; all 56 answers open GREAT QUESTION ! from nudge 7 (21 at 6); first fact at 45; tea first right at 160; last wrong answer at 4,100: THE TEA IS PERHAPS HOT; 45,000 + 20,000 nudges; 12 candidates, 4 perfect; the full stop's 13 notches never move]
N3a  Training found the numbers, using fifty-six facts. Two of them are: the train is late, and the moon is perhaps mine.
N3b  The loss measured how wrong the machine's next words were. Each nudge moved the numbers slightly to lower the loss.
N3c  The first thing the machine learned to say was "Great question." That took seven nudges. The last thing the machine got wrong was the tea question.

## S4 The tablet (TEA and HOT side by side, notches labelled)   trade: embedding
N4   Each word is a brass tablet whose thirteen notch depths are its embedding. On top are key and value numbers, read from every tablet. Underneath are query and residual numbers, read only from the newest tablet. Its query is compared with every key.

## S5 The carousel (button, gate, hook, chain, bell, slot; the START plate in slot 16)   trade: context window
N5   Press a word's button. The word's tablet rides a chain to the carousel. Fifteen slots there hold the context: the words so far.

## S6 The match (reading head; then three levers, V-grooves, one cord; the wave in the rim)   trade: attention; query, key, position
N6a  A few words later, the answer reads: Great question! The tea is… Choosing the next word starts with attention. It collects numbers from the words in the context that matter. Three feelers under the newest tablet read its query.
N6b  Then each tablet passes the reading head. Its key is two top notches and a position number. A wave in the carousel's rim sets the position number, so a word's place counts too. Three levers compare query and key. The bigger each difference, the higher a roller climbs its V-groove.
N6c  One cord adds the three climbs. The total is the mismatch between query and key.

## S7 The snail cam (an exponential spiral)   trade: attention weight (no softmax: the weights are not divided so that they add up to one)
N7   Each word's attention weight is how much the word counts. The cord sets the weight by turning the snail cam. A perfect match gives a weight of one. Each forty millimetres of mismatch cuts it to about a twelfth. Great's mismatch, ninety-four millimetres, leaves a weight of about three thousandths.

## S8 The integrators (wheels rolling on turning discs)   trade: values
N8a  Each word's four value numbers are multiplied by its weight and added into the attention result. The weight sets a wheel's distance from a turning disc's centre. Twice as far gives twice the turn. That turn drives four discs, and the value numbers set their wheels' distances.
N8b  Before the machine said hot, the word hot in the question had the largest attention weight.

## S9 The first wall (eight steel rods, four from the integrators and four straight from the tablet; a printed 12 x 8 matrix turns into 96 levers)   trade: residual; hidden layer, bias, ReLU
N9a  Eight steel rods carry eight numbers. Four are the attention result, gathered from the context. Four are the residual: the newest word's own numbers, straight from its tablet.
N9b  The first wall, the hidden layer, turns the eight numbers into twelve sums. Its ninety-six numbers are usually written as a table. We built the table. Each entry is a fraction: a pulley's place along a lever. The pulley multiplies the lever's swing by that fraction. Each row's cord adds the movements.
N9c  With sums alone, swapping tea for moon would push the answer the same way, whatever the adjective. But the right answers go opposite ways: the tea is hot and the moon isn't, and the moon is round and the tea isn't. So after each row's dial adds its mark, a catch passes nothing below zero. Now, in one row, the same swap changes what passes on with hot, and nothing with round.
N9d  Levers swing in arcs, so each multiplication is slightly off. The last twenty thousand training nudges used the real arcs.

## S10 The second wall and the rods (stopped at the adjective, before the noise cams jog the rods: HOT 23.7 mm above NOT)   trade: output layer, logits
N10  The second wall, the output layer, gives each of the twenty-four words a score: the height of its rod. Hot's rod stands nearly twenty-four millimetres above any other.

## S11 The tea (24 noise cams, the sliding rail, the thermometer in the cup)   trade: temperature, sampling
N11a A chat program usually draws each word at random, with better chances for higher scores. Here, twenty-four noise cams jog the rods, as far as a sliding rail allows. The tea's thermometer sets the rail. That setting is the temperature.
N11b Cold tea means no jogging, so the answer never changes. Hotter tea means bigger jogs, so lower rods can win. At the hottest, only about one answer in nine is the one the machine was taught.

## S12 The bar (bail, tallest rod, the row of interlocking slugs)   trade: argmax
N12  The bail, a bar across all the rods, comes down. The first rod it touches, the tallest, is the chosen word. If two rods stand nearly level, a row of steel slugs lets only one release a tablet.

## S13 The shaft (the programme shaft and its gap-toothed wheels; its dial unrolled into a timetable; the chain carrying the word back; the full stop's wire to the brake; the tower and its falling weight)   trade: the clock; autoregression; end of text
N13  The machine's steps happen in order because the programme shaft goes round. One turn of the shaft makes one word. A falling weight in the tower turns the shaft, dropping about nineteen centimetres a word.
N13b After the choice, the word's tablet rides the chain to the carousel. The machine's own answer is now part of the context for the next word.
N13c The last word is a full stop, chosen like any other. Choosing the full stop also pulls a wire to the brake, and the shaft stops. Language models finish the same way, by choosing an end word.

## S14 Two questions from visitors
[lettering] "And this all actually operates?"
N14a It operates as far as a drawing can. One shaft turns, and nearly every other part's position follows from the shaft's angle. We set the arithmetic aside, measured the drawn parts, and got the same word sixty-nine times out of sixty-nine.
N14b We left out friction, and dust, and the cost.
[lettering] "So everything we see is simulated?"
N14c Yes. The brass, the string, the gallery. The tea. [pause] And me.

## S15 The cup again
N15a This machine, itself a small language model, was designed, trained, modelled and filmed with a large one.
N15b To test your own tea, touch the side. It takes about a second. [pause] It won't say "great question", though.
