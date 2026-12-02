# THE WORKS: how the Answering Machine answers (making-of, about 6 minutes)

Context. The Answering Machine is a room-sized mechanical language model, modelled part for part in Blender, with a finished 3 1/2 minute film ("IS THE TEA HOT ?" -> "GREAT QUESTION ! THE TEA IS HOT ." while the tea goes cold; narrator's last line "It was."). It answers three questions: how the mechanisms work, whether it all actually operates, and whether everything we see is simulated.
Look: hand-coloured engineer's plates that move. The real geometry, inked and water-coloured; the mechanism being explained is in full colour, the rest is pale pencil; the value that matters is vermilion; the trade name (query, key, attention, ReLU) is lettered in blue. Style frame: /home/user/w/mk/t4.png
Voice: one narrator, an English woman, dry, precise, warm underneath, unhurried (synthetic: ElevenLabs "Elizabeth").
Version 3: an editor's cuts (lines borrowed from the first film rewritten, 117 words fewer) on top of version 2: four reviews applied (facts checked against the code; no lines borrowed from the first film; position, residual, autoregression and the full stop added; "Perhaps asleep" replaced by what it really says at the top of the dial).

## S0 A cup of tea (blank paper; a pen draws a cup)
N0a  This is a cup of tea.
N0b  Touch the side, and you'll know if it's hot. It takes about a second.

## S1 Title (the whole machine draws itself around the cup, ink first, wash following)
N1   This takes longer.
[lettering] THE WORKS / how the Answering Machine answers

## S2 The numbers (all the moving parts laid out in rows like a kit; then the four kinds of adjustment in vermilion: 312 notches, 384 pulleys, 12 stops, 24 rod heights = 732)   trade: parameters, or weights
N2a  A language model is a long list of numbers, usually billions, and some rules for using them.
N2b  Ours has seven hundred and thirty-two. Each is part of something you could drop on your foot.

## S3 Training (the kit of 732 numbers creeping to their places, from the real re-run of the training, which lands exactly on the built machine; beside it, what it really answered to IS THE TEA HOT ? at each step, the 56 facts being ticked off, the loss curve labelled "embarrassment"; the full stop's tablet never stirs)   trade: training, loss
   [true, from the re-run (train_snap.npz, train_say.npz): step 0 it answers MINE CAT QUEEN EGG QUESTION QUEEN EGG...; all 56 answers open GREAT QUESTION ! from nudge 7 (21 at 6); first fact at 45; tea first right at 160; last wrong answer at 4,100: THE TEA IS PERHAPS HOT; 45,000 + 20,000 nudges; 12 candidates, 4 perfect; the full stop's 13 notches never move]
N3a  It learned fifty-six facts the usual way: by being wrong. The train is late. The moon is perhaps mine.
N3b  After each try, the numbers were nudged, very slightly, whichever way would have been less embarrassing.
N3c  The first thing it learned to say was "Great question." That took seven nudges. The last thing it got wrong was the tea.

## S4 The tablet (TEA and HOT side by side, notches labelled)   trade: embedding
N4   Each word is a brass tablet with thirteen cuts. On top, what it answers to, and what it has to offer. Underneath, what it wants, and what it is.

## S5 The turntable (key, gate, hook, chain, bell, slot; the START plate in slot 15)   trade: context window
N5   Press a key. The word rides a chain to a turntable with sixteen slots. That's everything it can see.

## S6 The match (reading head; then three levers, V-grooves, one cord; the wave in the rim)   trade: query, key, position
N6a  The newest tablet is read from underneath: here is what I want. Then each tablet comes past, and is asked: are you it?
N6b  Three levers do the asking. What's wanted pushes one end; what the tablet answers to pushes the other. If they agree, the middle stays put. If not, a roller climbs its groove. The third lever asks where the word stands.
N6c  One cord runs round all three. A cord adds. It can't do anything else.

## S7 The favouritism cam (the exponential snail)   trade: attention (softmax, without the sharing out)
N7   The cord turns a snail, and the snail isn't fair. Every forty millimetres of disagreement cuts a word's influence to a twelfth. The label says attention. It is favouritism, cut in brass.

## S8 The rolling discs (disc-and-wheel integrators)   trade: values
N8a  Influence sets a wheel's distance from the centre of a turning disc: twice as far, twice the turn. That drives four more discs, set by what the word has to offer. Influence, times offer, added up by rolling.
N8b  Before saying hot, it listened hardest to the word hot in your question.

## S9 The first wall (eight rods, four from the discs and four straight from the tablet; a printed 12 x 8 matrix turns into 96 levers)   trade: residual; hidden layer, bias, ReLU
N9a  By now, your question is the position of eight steel rods: four from all that looking, and four straight off the newest tablet.
N9b  The next step is usually written like this. We built it. Each number is where a pulley sits on a lever. Pull the rod, and the pulley goes that fraction of the way. That's multiplying. One cord round the row. That's adding.
N9c  And a catch on each dial ignores anything below its mark. Without the catches, two walls could do no more than one.
N9d  Levers swing in arcs, so the sums come out slightly bent. The training allowed for it.

## S10 The second wall and the rods (stopped at the adjective, before the wheels jog: HOT 23.7 mm above NOT)   trade: output layer, logits
N10  Then the same again, larger. Each word's rod stands as high as the word is wanted. Hot beats not by nearly an inch.

## S11 The tea (24 noise cams, the sliding rail, the thermometer in the cup)   trade: temperature, sampling
N11a It could stop there, and give the same answer every time. Chatbots rarely do. So twenty-four lumpy wheels jog the rods, as much as a sliding rail allows. The tea moves the rail.
N11b That's loaded dice, near enough. The hotter the tea, the less likely it is to say so. At its hottest, the whole reply has been "Perhaps real."

## S12 The bar (bail, tallest rod, the row of interlocking slugs)   trade: argmax
N12  Lower a bar, and the first rod it touches is the word. A row of steel slugs has slack for one rod and no more, so it's never in two minds.

## S13 The shaft (the programme shaft and its gap-toothed wheels; its dial unrolled into a timetable; the chain carrying the word back; the full stop's wire to the brake; weight tower)   trade: the clock; autoregression; end of text
N13  All of it happens in order, because a shaft goes round. One turn, one word. And it turns because the lead in the tower would rather be lower down.
N13b Then the word it has just said joins the others on the turntable. Its own answer is now part of the question.
N13c The last word is a full stop, chosen like any other. It just has a wire to the brake. It never decides to finish. It picks the word that stops it.

## S14 Two questions from visitors
[lettering] "And this all actually operates?"
N14a In the sense that a drawing can. One shaft turns, and everything else has to follow. We threw away the arithmetic, measured the brass, and got the same word. Sixty-nine times out of sixty-nine.
N14b We left out friction, and dust, and the cost.
[lettering] "So everything we see is simulated?"
N14c Yes. The brass, the string, the gallery. The tea. [pause] And me.

## S15 The cup again
N15a Designed, trained, modelled and filmed by a language model. A self-portrait, more or less.
N15b To test your own tea, touch the side. It takes about a second. [pause] It won't say "great question", though.
