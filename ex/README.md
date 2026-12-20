# Is the Tea Hot?

A film of ten minutes that explains how a language model works, shown on the brass machine: one question, one answer, and why a machine that can't see says the tea is hot. 48 spoken lines, 142 shots, 14,430 pictures, 24 a second, 1920 x 1080.

It uses the machine of this repository (`ex/am` is a copy; what differs is listed below) with numbers of its own: `am/model.json` comes from the training recipe of the training works (`train.mjs`, seed 5664, 800 rounds, 56 of 56 facts right). `am/model_nomoon.json` is the same training without the card THE MOON IS ROUND.

## From the text to the film

| Step | Program | What it makes |
|---|---|---|
| 1 | `script.py` | the 48 lines |
| 2 | `nar.py`, `pick.py` | records them with ElevenLabs, checks them by transcription, picks a take. The takes are not in this repository |
| 3 | `tl.py` | `data/tl.json`: when every word is spoken. `HOLD` puts a pause inside a line where there is something to look at; it lasts whole beats, so that everything after it only comes later. The score was written before the pauses: what follows them is moved in `snd/score.py` (`SH`, `Cue.at`) |
| 4 | `film.py` (reads `shots.py`) | `film.json`: camera, lamps and the machine's time for every shot. `w('04a','ring')` is the moment a word begins |
| 5 | `tex.py` | everything printed: cards, the phone's screens, the photograph |
| 6 | `build.py` | the Blender scene, `base.blend` |
| 7 | `render.py` | the pictures of the gallery; `field/field.py` those of the landscape (shots F1 to F3). 48 samples a dot, 96 in the 36 shots with the finest detail (`FINE` in `film.py`) and in the landscape |
| 8 | `snd/score.py`, `snd/ev.py`, `snd/hits.py`, `snd/mix.py` | the music, when the machine makes a sound, the sounds, the mix |
| 9 | `comp.py` (uses `calm.py`, `over.py`) | each picture calmed with its two neighbours, numbers and labels, a little glow, grain, credits, the finished file. With `--follow` it runs beside the render and takes each shot when all its pictures are there |
| 10 | `srt.py` | subtitles |

Every program says at its top how it is started. After a change in `shots.py`: `EX_NODE=node python film.py`. A shot's folder of pictures carries a hash of its settings, so a changed shot is rendered again and all others are kept.

**One beat.** Film, machine and music run on 96 beats a minute (`tempo.py`; .625 s, 15 pictures). The pins drop, tablets land and lamps come on with it. If the machine's time in a shot moves, `score.py` has to run again for that chapter, because harp and viola follow the pins (`python snd/score.py OUT c5` makes chapter 5 alone), and then `mix.py`.

**Another computer renders.** `svc.py` runs there, fetches this branch, works through the jobs in `q/` and sends small results back on the branch `explainer-out`. A computer with hours of its own has a `machine.json` and takes its jobs from `qm/`. Its docstring has the rest. The finished film is too big for that branch: `ship.py` puts it into the release `pieces` of the private repository cthulhu-film-work; fetch it from there and delete it.

**A preview without rendering.** Three or more test pictures of every shot, bent to follow the camera and faded into each other, with the finished labels and sound. The helper programs are kept with the project's files, not here.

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
| the little wheel that is lifted by a poor match | `B.car`, at (-3.365, -.15); its shaft goes down to z .60 and drives a shaft along x at y -.15, z .60 |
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
- `python seams.py`: two shots that are one camera move (06g and 06g2) have to meet exactly. `path()` softens the ends of a move too, so such a pair takes its cameras from one common path
- `python leaps.py`: parts that are in one place in one picture and somewhere else in the next. Test pictures don't show that
- `python oneplace.py`: two word tablets in one place
- `python readtime.py`: labels that are gone before somebody could have read them. Shorten them or leave them longer. At 2:53, where two words are compared, nine numbers and eight labels were too many for everybody; one line with the three distances and what comes of them was enough
- one picture for every part of a sentence: does it show what the voice is saying at that moment?
- before a long render: eight pictures in a row with the final settings, only a part of each (`render.py -- still --at ID@t,ID@t+1/24,... --crop 480,270,1440,810`). In wide views the thin rods shimmered from picture to picture, which no single picture and no preview shows. `calm.py` and the samples in `FINE` are the answer to that
