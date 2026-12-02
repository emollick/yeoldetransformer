# Brief for a scene of THE WORKS (the making-of of the Answering Machine)

## The film
THE WORKS is a short making-of (about five minutes) that shows how the Answering Machine answers. The Answering Machine is a room-sized mechanical language model, modelled part by part in Blender: 24 words, 732 adjustments, one word per turn of a shaft. Asked IS THE TEA HOT ? it answers GREAT QUESTION ! THE TEA IS HOT . while the tea goes cold. The making-of is a run of moving engineer's plates. Each plate explains one mechanism, in step with one narrator (English woman, dry, precise, warm underneath).

The script, with every spoken line and the plan for each scene, is `/home/user/w/mk/script.md`. Its lines are N0a ... N15b. The real recorded timing of every word is in `/home/user/w/mk/timing.json`, and `x.at(line, word)` gives the scene time of a word.

## The look (hold to it)
- Hand-coloured engineer's plates that move. The machine's real geometry, inked and water-coloured, on paper. See the style frame `/home/user/w/mk/t4.png` and the finished scenes `scenes/s00_cup.py`, `s02_numbers.py`, `s03_training.py` and `s06_match.py`.
- The mechanism being explained is inked and coloured (`st.focus`); everything else stays as pale pencil.
- The one value that matters at that moment is vermilion (`VERM`, and `TV` as a tint on parts).
- The trade name (query, key, attention, ReLU...) is lettered in blue, in the plate heading: `plate(o, t, 'Fig. N', 'Name of the plate', 'trade name')`.
- Lettering is sparse: a label or two, a number, a leader line. Never a paragraph. Words on screen should agree with the narration, never compete with it.
- The camera moves slowly and with purpose (`cams(t, [(t0, CamA), (t1, CamB)])`, orthographic `Cam(eye, at, size=...)`). Hold still while something important moves.
- Motion is the machine's own: drive it by setting machine time (`st.state(mt, st='ABE')`, `mt` = 24 × cycle + tick) and let the real kinematics move the parts. Never fake a part's motion by moving it yourself. You may slow, pause or rewind machine time to explain.
- Numbers shown must be the machine's real numbers: from `srv().ask(cmd='plan')`, `srv().ask(cmd='state', ...)`, `/home/user/w/am/model.json` or the facts below. Never invent a number. If a number is not available, leave it out.

## How a scene works
A scene is one file `scenes/sNN_name.py` with `CUE`, `setup(x)` and `frame(x, t)`; read `kit.py` (the header explains it), then `sheet.py` (Stage, Cam, render, focus, tint, xy) and `ink.py` (text, leader, arrow, dim, ring, title). The four finished scenes are the best examples: copy their way of doing things.

Machine time: one word = one cycle = 24 ticks. Cycle c starts at machine time 24·c. In the film's run, cycles 0 to 4 take in the question (IS THE TEA HOT ?), cycle 5 says GREAT, 6 QUESTION, 7 !, 8 THE, 9 TEA, 10 IS, 11 HOT, 12 the full stop. Within a cycle: ticks ~0.5 to 0.7 the reading head reads the newest tablet from underneath; ticks 1 to 17 the carousel brings each of the 16 slots past the head (one tick each) while the match levers, cord, snail cam and integrators work; around tick 17 to 18 the walls settle, the rods rise and the bail comes down; then the chosen word's tablet drops onto its hook and rides the chain back to the carousel. From core.js `Machine.state` (ticks within a cycle): lower feelers read the newest tablet 0.42 to 0.96; read k of 16 at tick k + 0.70; on a question cycle the key is pressed 17.3 to 17.9; the bail trips 18.0 to 18.2 (full trip by 18.3); the tablet falls onto its hook 18.35 to 18.7; the chain carries it 18.8 to about 22.3 and drops it into its slot (S.arrive, S.drop); it is seated 22.62 to 22.8. Check the details in `/home/user/w/am/core.js` (`Machine.state`) and `am/SPEC.md` rather than trusting this summary.

Part names (regular expressions on `st.names` / `st.nodes`): A.* reading head (A.fu.0-6 upper feelers: key K0 K1, position P, value V0-V3; A.fl.0-6 lower feelers: query Q0-Q2, residual R0-R3); B.* match and attention (B.beam, B.mp crosshead pulleys, B.sl slides, B.sum the summing cord, the snail cam, B.sw score wheel, B.d0 discs, B.push, B.bus bus rods); C.* first wall (levers, pulleys, cords, drums, dogs, dials); D.* second wall, rods, noise cams, rail, bail, laths, slugs; E.* keys, gates, chain, carousel, tablets (E.tab.<word>.<copy>), hooks, bell; F.* programme shaft, gap-toothed wheels, weight tower; G.* the tea, thermometer, candle, room. To find names: `python - <<'EOF'` with `from kit import *; x=Ctx(load('s06'),640,360); x.st.state(24*11+.5); print([n for n in x.st.nodes if n.startswith('D.')][:80])`. The station files `/home/user/w/am/st_A.js` ... `st_G.js` say what every node is.

Facts you can rely on (all checked against the code): 24 words; 732 adjustments = 312 notches (13 per word: on top 2 key + 4 value, underneath 3 query + 4 residual; cut alike into the 12 tablets of each word, 288 tablets) + 384 pulleys (first wall 96 = 12 × 8, second wall 288 = 24 × 12) + 12 catch marks (biases) + 24 rod resting heights; 4,576 moving parts; the carousel has 16 slots, the START plate in slot 15, so it holds 15 words; misfit D = sum of |query − key| over 3 levers, the third key number is the slot's position wave; influence a = e^(−2.5 D): every 40 mm of cord taken up (one unit of misfit) cuts it to a twelfth; the first wall's catch halves what it passes and stops at 1.1 (y = min(1.1, max(0, z + b)/2)); rods rise 80 mm per unit; HOT beats NOT by 23.7 mm at the adjective; 24 noise cams jog the rods as far as the sliding rail allows, and the tea's thermometer moves the rail (hotter tea, more jogging); with the tea at its hottest (temperature 2) it has said PERHAPS REAL .; the bail stops on the tallest rod and a row of 24 steel slugs has slack (5.51 mm) for one rod only; the full stop's wire also trips the brake; the lead weight falls 0.1925 m per word; residual: four numbers felt under the newest tablet, held on slides in station B and passed to bus rods 4 to 7, untouched by the attention; with the attention unhooked and its usual answer fed in a word at a time, QUESTION, !, IS and the full stop still win (left to answer on its own it says something else entirely, so never claim more); training: 45,000 + 20,000 nudges, GREAT QUESTION ! for all 56 questions at nudge 7; 12 candidates, 4 perfect, number 11 built; checked: 69 of 69 words agree when measured from the drawn parts, worst 2.8 mm. If you need a fact that is not here, find it in the code and say where in your report.

## How to work
Always run the renderer like this (other ways fail or hog the machine, which is also rendering the main film):
`cd /home/user/w/mk && LD_LIBRARY_PATH=/home/user/w/mk/stub nice -n 10 /home/user/w/ve2/bin/python run.py <cmd> sNN ...`
- `info sNN`: length and the time of every word.
- `still sNN 3.2 -w 960`: one frame; open the png with the Read tool and look at it.
- `strip sNN 12 -w 640`: twelve frames on one sheet (prev/sNN_strip.png); look at it.
- `prev sNN -w 640 -fps 12`: a small movie with the narration, only once the strip looks right (it takes minutes).
Use `-j 1` (one thread) for everything. Run one render at a time. Never use `final`.

Work in passes: get the timing and cameras right with plain renders, then the colouring (focus, tints), then the lettering. Look at your frames after every change: is the thing being talked about clearly visible, in colour, at the moment it is named? Is anything cut off, overlapping or unreadable at 640 px? Is the frame calm?

Do not edit kit.py, sheet.py, ink.py, draw.cpp, run.py, script.md, timing.json, nar.py, anything in /home/user/w/am, or another scene. If you need a helper, write it in your scene file. Do not start background jobs or anything that outlives your work.

## Report
When done, report: the file, what the picture does at each line (with times), which numbers it shows and where they come from, anything you could not do, and any doubt about a fact.
