# Is the Tea Hot?

A film of eleven and a half minutes that explains how a language model works, shown on the brass machine. It opens with a big model that looks at a photograph of a cup of tea and answers; then the three words (token, embedding, weight), the question in the machine, the three stages in which it finds the next word, training, made-up answers and size. 44 spoken lines, 171 shots, 16,856 pictures, 24 a second, 1920 x 1080; with the credits 11:53.

It uses the machine of this repository (`ex/am` is a copy; what differs is listed below) with numbers of its own: `am/model.json` comes from the training recipe of the training works (`train.mjs`, seed 5664, 800 rounds, 56 of 56 facts right). `am/model_nomoon.json` is the same training without the card THE MOON IS ROUND; the first version of the film used it, this one doesn't.

## From the text to the film

| Step | Program | What it makes |
|---|---|---|
| 1 | `script.py` | the 44 lines |
| 2 | `nar.py`, `pick.py` | records them with ElevenLabs, checks them by transcription, picks a take. The takes are not in this repository |
| 3 | `tl.py` | `data/tl.json`: when every word is spoken. `HOLD` puts a pause inside a line where there is something to look at; it lasts whole or quarter beats |
| 4 | `film.py` (reads `shots.py`) | `film.json`: camera, lamps and the machine's time for every shot. `w('04a','ring')` is the moment a word begins |
| 5 | `tex.py` | everything printed: cards, the phone's screens, the photograph |
| 6 | `build.py` | the Blender scene, `base.blend` |
| 7 | `render.py` | the pictures of the gallery; `field/field.py` those of the landscape (shots F1 to F3). 48 samples a dot, 96 in the 46 shots with the finest detail (`FINE` in `film.py`) and in the landscape |
| 8 | `snd/score.py`, `snd/ev.py`, `snd/hits.py`, `snd/mix.py` | the music, when the machine makes a sound, the sounds, the mix |
| 9 | `comp.py` (uses `calm.py`, `over.py`) | each picture calmed with its two neighbours, numbers and labels, a little glow, grain, credits, the finished file. With `--follow` it runs beside the render and takes each shot when all its pictures are there |
| 10 | `srt.py` | subtitles |

Every program says at its top how it is started. After a change in `shots.py`: `EX_NODE=node python film.py`. A shot's folder of pictures carries a hash of its settings, so a changed shot is rendered again and all others are kept. The hash includes the times: when a line gets longer, everything after it counts as changed. `moved.py OLD_film.json FOLDER --do` finds the shots that only moved by whole beats and gives their folders the new names, so choose the pauses in `tl.py` (`GAP`, `HOLD`) so that what follows moves by a multiple of .625 s.

**One beat.** Film, machine and music run on 96 beats a minute (`tempo.py`; .625 s, 15 pictures). The pins drop, tablets land and lamps come on with it. Nothing in the sound stands at a fixed time: `snd/ev.py` reads off `film.json` and `data/reads.json` when a tablet lands, a pin drops, a rod is pushed or a lamp comes on, and `snd/score.py` takes every place of the music from a spoken word, a shot or one of these events. After a new recording or a changed shot run `tl.py`, `film.py`, `score.py` (`python snd/score.py OUT c5` makes chapter 5 alone) and `mix.py`, in this order. `data/reads.json` (which word stands where in every turn, and how much it counts) comes from the machine itself and changes only with its numbers.

**Another computer renders.** `svc.py` runs there, fetches this branch, works through the jobs in `q/` and sends small results back on the branch `explainer-out`. A computer with hours of its own has a `machine.json` and takes its jobs from `qm/`. Its docstring has the rest. The finished film is too big for that branch: `ship.py` puts it into the release `pieces` of the private repository cthulhu-film-work; fetch it from there and delete it.

**A small moving preview.** `render.py` with `--res 960x540 --cap 24 --thr .05 --step 2` makes every second picture of the film at a quarter of the size in about two hours (`--cap` keeps the samples down in the shots that ask for more), `comp.py` with `--holes` repeats the picture before a missing one and draws the labels as in the finished film. A second run with `--step 1` fills the gaps. While that is running, `peek.py FR OUT.mp4 --t0 s --t1 s` makes a quick film of the pictures that are already there (no labels; the name of the shot and the time stand in the corner), so a mistake shows hours earlier. With `--clean 1` nothing is written on the pictures: the assembly can then run on another computer while the first one renders (cut such a film back into the folders of the shots and start `comp.py --follow` there).

## What differs from `am/`

The movement of the machine is the same, to the last wheel. The copy can leave a slot of the ring empty (`st_E.js`; `kin.mjs` takes away the tablet that would come in that turn, and the START plate where sixteen words fill the ring and the last one needs its slot), draws the glass globes of the lamps finer (`st_G.py`), and hides or changes things only where something is different from the picture before (`look.py`), because every such setting makes Blender sort out the whole scene again.

## Where the parts are

Needed for every label and every line drawn along a part. Metres; x to the right along the machine, y away from the visitor, z up. `Q.n[NAME]` in `over.py` gives a part's place at the time of the picture, `place(Q.n[NAME],(dx,dy,dz))` a point fixed to it.

| Part | Place |
|---|---|
| word rods (the chosen word's rises highest) | x = -.05 + .22 · word, in the order IS THE ? GREAT QUESTION ! . NOT PERHAPS TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG HOT LATE ASLEEP ROUND REAL HUNGRY MINE |
| slot j of the ring | angle `Q.x['slot'][j]` round (-5.3, .15), .785 out, z 1.25; tablets stand edge on to the middle |
| the two pins on a word's upper steps, and the roller on the ring's wavy edge (k = 0, 1, 2) | `A.fu.k`; from there up to z 1.848, across to y = -.62 + .05k, and along a rod at z 1.72 to the lever's top |
| the three levers | `B.beam.i`; top end `(0, .30, 0)`, lower end `(0, -.30, 0)` |
| what IS looks for (the newest word's two steps and its place) | slides at z 1.12, y -.62, -.57, -.52, held by a clamp at x = -4.02 |
| the little wheel (the better the match, the higher it stands: 2.17 is the middle of the disc, where it does not turn; `lift` and `up` in the shot's `kin` take it off) | `B.car`, at (-3.365, -.15); its shaft goes down to z .60 and drives a shaft along x at y -.15, z .60 |
| the four discs on that shaft | `B.disc.i`, x = -3.94, -3.71, -3.48, -3.25 |
| the small wheels on the discs, set by the word's lower steps | `B.w.i` |
| the four dials that add up | middle at `B.hs.i` with y - .116 (`B.hst.i` is the hammer that sets them back, not the dial) |
| the eight rods to the first wall | rods 0 to 7 at y -.12, z = .22 + .04 · i; 0 to 3 from the dials, 4 to 7 straight from the newest word |
| their uprights behind the first wall | `C.rod.i`, x = -2.84 + .297i + .09 |
| the twelve drums of the first wall | `C.drum.h`, (-.52, 0, .888 + .27h) |
| the bars that carry on what is above zero | `D.bar.h`, z = .85 + .27h; they move by .02 a unit and stay put below zero |
| a row's string | `Q.fr['cords']['C.row.h']['p']`; its last straight stretch ends on the drum |

A turn of the machine has 24 ticks and gives one word. Ticks 1 to 16: the ring stops at one word after another, the pins drop at .5 and are lifted at .9. Tick 17: the bar comes down. 18 to 22: the hook takes a tablet and the chain brings it to the ring. 23 to 23.5: the ring turns on by one place, so that the next slot stands under the chain.

In the film most of these ticks are left out between two tablets. `drops()` in `shots.py` sets the machine's time for that: a tablet falls, lands on the beat, stays, the ring turns on (only where the words come slower than about two a second), and the time jumps to the next fall. Such a jump has to lie between two pictures, and nothing that can be seen may be somewhere else after it.

## Lines along the parts

`trace(F,Q,L,share,...)` in `over.py` draws a line through points of the room, as far as `share` says, so that it grows along the rod or shaft that does the work. It takes the points where they are in that picture, which keeps it on the part while camera and machine move. Labels and lines have to be worked out from the time alone, never from the picture before: the pictures are drawn in any order.

## Checks worth repeating after a change

- every label at five moments of its shot: overlaps, edges of the picture, bright background
- every word that is spoken twice in one line: is the right one meant? (`w('02a','steam',2)`)
- `python snd/ev.py ID`: do the pins fall when the voice says so?
- `python seams.py`: two shots that are one camera move have to meet exactly. `path()` softens the ends of a move too, so such a pair takes its cameras from one common path
- `python leaps.py`: parts that are in one place in one picture and somewhere else in the next. Test pictures don't show that
- `python twitch.py`: a part that stands somewhere else for one single picture (it happens where two movements of the machine meet). A look at every second picture doesn't show it
- `python oneplace.py`: two word tablets in one place
- `python readtime.py`: labels that are gone before somebody could have read them. Shorten them or leave them longer. Where two words were compared, nine numbers and eight labels were too many for everybody; one line with the three distances and what comes of them was enough
- one picture for every part of a sentence: does it show what the voice is saying at that moment?
- `python snd/mix.py ... --stems DIR`, then the loudness of the four stems shot by shot: is the voice at least 8 dB above the rest wherever somebody speaks? And once more only between 1.5 and 6.5 kHz, where the consonants are: `under()` keeps clicks and strings 13 to 15 dB below the voice there while somebody speaks (before, clicks came within 6 dB of it, and listeners called them distracting although the machine as a whole is 20 dB quieter) Jumps in the machine's time (`drops()`) once set off the noise of a whole turn at a time
- before a long render: eight pictures in a row with the final settings, only a part of each (`render.py -- still --at ID@t,ID@t+1/24,... --crop 480,270,1440,810`). In wide views the thin rods shimmered from picture to picture, which no single picture and no preview shows. `calm.py` and the samples in `FINE` are the answer to that
- `python snd/scribe.py MIX.mp3 WORDS.json`: a speech recogniser writes down the finished mix. Every word has to come out as in the script (only numbers may be written differently), and its time against the plan shows whether voice and pictures still belong together
