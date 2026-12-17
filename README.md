# Ye Olde Transformer: The Answering Machine

![The Answering Machine in its gallery](site/og.jpg)

A working language model designed as a machine of rods, cords, cams and falling brass tablets: modelled and filmed, never built. It knows 24 words, holds everything it has learned as 732 adjustments, each a length you could measure with a rule or a mark you could read off a dial, and answers one word for every turn of its programme shaft. Asked `IS THE TEA HOT ?`, it says `GREAT QUESTION ! THE TEA IS HOT .` while the tea goes cold.

It was modelled part by part in Blender, by code, from a single description of how every part moves. The same description runs the interactive page, so the film and the page are two views of one machine.

**Interactive page:** https://the-answering-machine.netlify.app (open *How it works* for the explanations, including the real training, which you can scrub through). Two further pages let you do the training yourself: https://train-the-answering-machine.netlify.app and https://ask-and-train-the-answering-machine.netlify.app, both built from `tw/` (see *The training works* below).

**Films:** *The Answering Machine* (3 min 36 s) and *The Works* (6 min 51 s), a making-of that shows each mechanism at work, drawn as moving engineer's plates. The films themselves are kept outside this repository, because they are too large for it. Their subtitles are here (`v/film_v4.srt` and `mk/works.srt`), and `am/mkblend.py` rebuilds the Blender file (see below).

## How it maps onto a transformer

| In the machine | In a transformer |
|---|---|
| Brass tablets, twelve alike for each of the 24 words, each with 13 notches (2 key, 4 value on top; 3 query, 4 residual underneath) | the embedding, with query, key and value already worked out |
| The carousel: 16 slots, one holding the START plate | the context window (15 words) |
| A wave with three lobes cut in the carousel's rim, read as each key's third number | position: one sine wave, given to the keys only, a one-frequency cousin of the sinusoidal position code (most heights come round twice) |
| Three walking-beam levers, V-grooves and one summing cord | the query–key score (here a distance, not a dot product) |
| The snail cam: each unit of misfit cuts the weight to a twelfth | attention weights (never divided to sum to one) |
| Disc-and-wheel integrators | the weighted sum of values |
| Four numbers felt under the newest tablet, held on slides and passed on unchanged to the first wall | a residual connection around attention only: its four numbers sit beside attention's four instead of being added to them, and nothing bypasses the first wall |
| First wall: 96 pulleys on levers, 12 cords, 12 dials with catches | the hidden layer, bias and ReLU (halved, and stopped at 1.1 by the dial) |
| Second wall: 288 pulleys, 24 rods standing 80 mm per unit | the feed-forward block's second layer and the output layer in one: the logits |
| 24 noise cams, a sliding rail, a thermometer in the tea | temperature and sampling (Gumbel noise, near enough) |
| A bail that stops on the tallest rod; a row of slugs that lets one wire move | argmax |
| The chain that carries the chosen word back to the carousel | autoregression |
| The full stop's wire, which also trips the brake | the end-of-text token |

It is one layer with one attention head, and has no layer normalisation. GPT-3 has 175 billion adjustments, 96 layers and 96 heads per layer; this has 732, one and one.

## Does it really work?

As a mechanism, yes. One shaft turns, and the position of every other part is worked out from its angle through gear ratios, lever arms, cord lengths and cam profiles (`am/core.js` and the `am/st_*.js` stations). No part is moved by hand: every position in every frame is computed by the code, and the Blender file stores those computed positions as baked keyframes so that it plays on its own. Staged rather than worked out: the steam, the candle, the way the tea cools, a tablet's fall onto its hook, which follows a set curve instead of gravity, and which lath the row of slugs lets through, which is simply the chosen word's (`am/st_D.js`, `trigger`). The question and the tea's temperature are put in from outside.

As a check, the arithmetic was thrown away and the motion passed from part to part through the drawn geometry alone: tablet edges, slides, the length of the summing cord, the outline of the snail cam, the discs, the cords of both walls, the noise cams (`am/rev/e2e.mjs`). Over the film's question and twelve random strings of one to six words (69 answer words in all; in six of the twelve runs, 41 to 44 pulley settings were scrambled first), the tallest drawn rod was the machine's word every time, and no drawn rod was more than 2.8 mm from where the arithmetic puts it. The first run of this check caught the bail pulling two or three gate wires at once in 11 of those words; the row of slugs, which lets only the first lath in move, was added because of it. Which lath that is is staged, as above, so the re-run's count of no double pulls holds by construction and does not test the slugs. The run on this code is in `am/rev/e2e.out` (`node am/rev/e2e.mjs`, about ten seconds).

Nothing models force: no weight, friction, stretch, backlash or wear. Whether it could be built in brass is untested.

## Training

The 732 numbers were found by gradient descent (PyTorch, Adam, all 489 examples at every step) on 56 facts, eight nouns by seven adjectives, 489 next-word examples: 45,000 steps with straight arithmetic (`am/train.py`), then 20,000 more with the exact lever-and-cord geometry of the walls (`am/ft.py`). Twelve candidates got the first 45,000 steps, from seeds 11 to 22 (`am/m11.json` to `am/m22.json`, log in `am/tr.log`); four got every word right. Two of those, 11 and 15, then got the 20,000 geometry steps (`am/f11.json`, `am/f15.json`, logs `am/ft11.log`, `am/ft15.log`). Candidate 11, with the widest margins, is `am/model.json`, a copy of `am/f11.json`.

A re-run of the same code and seed (`mk/train_snap.py`, log in `mk/train_snap.log`) saved 580 snapshots along the way and ended on exactly the numbers in `am/m11.json` and `am/model.json` (PyTorch 2.15 on the CPU, one thread; other builds may not reproduce it bit for bit). `mk/train_say.py` records what it answered at each snapshot, and `mk/train_json.py` turns both into the page's training chart (`am/web/data/train.json`); the snapshots and answers are included (`mk/train_snap.npz`, `mk/train_say.npz`). Every answer opened "GREAT QUESTION !" after seven steps; its first facts (two at once) came after 45.

## The training works

Two more pages, in `tw/`, where you find the 732 numbers yourself instead of inheriting them. A bench of brass screws stands in the same gallery, one screw for every number, in three sloping banks. You guess a covered word, see what the model guesses, turn one screw by hand and watch what that does to the loss on this card and on all of them; then a steam engine turns all 732 at once until the machine has learned its facts. A pen draws the loss on a roll of paper and a rack of plates numbered 1 to 24 shows the perplexity, dropping as the model grows certain. Three cutters copy the screw heights into brass tablets and pulley plates, you put the parts into the machine, and it answers on the numbers you found.

The training is real arithmetic running in the browser, with nothing stored in advance: `tw/web/js/net.js` holds the model and its gradient, and `tw/lab/train.c`, compiled to `tw/web/data/trainer.wasm`, does the same sums faster (the JavaScript runs if the wasm will not load). It is not the optimiser of `am/train.py`: it is plain momentum with weight decay and a margin term, tuned so that it finishes inside a visit, and `tw/README.md` gives the rule and the experiments behind it. 480 of 480 trainings learned all 56 facts.

Both pages come from one code folder:

- **Train the Answering Machine** (`tw/web/index.html`): https://train-the-answering-machine.netlify.app — the empty bench first, the finished machine last.
- **Ask and Train the Answering Machine** (`tw/web/index2.html`, written by `node tw/mk2.mjs`, never edited by hand): https://ask-and-train-the-answering-machine.netlify.app — the working machine first, then its three trained parts taken out and followed back to the screws they came from.

Stations H to R are the works themselves (`tw/am/st_H.py` … `tw/am/st_R.py`, kinematics in `tw/web/kin/`). J is the recorder, with the perplexity plates and the fact board you can change; R is the 24 tablets whose thirteen steps move while the screws turn, and which are taken away before the cutting, because the machine gets tablets of solid brass. `tw/README.md` has the folders, the build and the tests.

One thing from the source archive is left out here: its copy of `am/web`, a stale snapshot of the first machine's page. Nothing in the training works reads it, its `kin/core.js` is older than the page's, and `tw/am/export.py` rebuilds what it held.

## What is where

The page server, the kinematics, the Blender build (`am/mkblend.py`, `am/scene.py`, `am/export.py`, `am/film_worker.py`), the training and the audit (`am/rev/e2e.mjs`) find their files relative to themselves or to the repository root, and run from a clone. Much of the rest still has the original workspace's paths written in: `/home/user/w` (`mksite.py`, the render and assembly scripts, `snd/mix.py`, `v/srt.py`, all of `mk/` and `pgfix/t/`), the shared render folder `/mnt/project-files/answering-machine/` (`pull3.py`, `local4.sh`, `mkbundle.sh`, `worker3.sh`, `am/args.txt`), and `/opt/node-tools` for Playwright (`pgfix/t/lib.mjs`, `am/H_shot.mjs`). The layout below mirrors that workspace.

| Path | What |
|---|---|
| `am/SPEC.md`, `am/*_iface.txt` | the design: layout, timing of one cycle, interfaces between stations A to G |
| `am/core.js` | the kinematic truth: every moving quantity at any moment of any cycle |
| `am/st_A.py` … `am/st_G.py` | geometry of each station for Blender (`am/lib.py` is the parts library: involute gears, cams, pulleys, springs) |
| `am/st_A.js` … `am/st_G.js`, `am/B_geo.js`, `am/D_geom.js`, `am/F_kin.js`, `am/F_nodes.js`, `am/u.js` | where every moving part is at any moment, for both the film and the page (the page loads byte-for-byte copies from `am/web/kin/`) |
| `am/*_clash.py`, `am/*_float.py`, `am/*_count.py`, `am/*_test.mjs`, `am/G_check.mjs` | checks, station by station (not every station has every kind): parts passing through each other, every part held up, vertex counts for the page, and the kinematics |
| `am/rev/` | an independent reviewer's checks. `e2e.mjs` recomputes every answer from the drawn geometry alone (output in `e2e.out`). `cams.mjs`, `cont.mjs`, `dbl.mjs`, `mut.mjs`, `range.mjs`, `release.mjs`, `tab.mjs` and `wire.mjs` check single mechanisms the same way (the noise cams, continuity, double pulls, the mutilated wheel, ranges, the trigger's release, the tablet's drop, the gate wires) and also run with `node` from a clone (`h.mjs` is their shared helper; `dbl.mjs`'s count of double pulls holds by construction, as above). The clash scripts (`frames.mjs`, `frames_shift.mjs`, `mkspec2.mjs` and the `.py` files) need a source snapshot and a C++ checker that are not included |
| `am/train.py`, `am/ft.py`, `am/vocab.py`, `am/model.json` | training and the trained numbers |
| `am/mkblend.py`, `am/scene.py`, `am/look.py` | the Blender file (one word baked as keyframes); building the stations and posing them for any moment; the film's light, sky, steam, material finish and Cycles settings (the gallery and the tea are station G, `am/st_G.py`) |
| `am/edit3.py`, `am/film.json`, `am/film_worker.py`, `am/finish.py` | the film: the final cut (`edit3.py` writes `film_new.json`, kept as `film.json`), the render workers, titles and grade. `am/shots.py` made the second cut (`am/film_v2.json`, which `edit3.py` builds on); run from `am/`, it overwrites `film.json` and `sd.json` |
| `mkbundle.sh`, `worker3.sh`, `local4.sh`, `pull3.py`, `assemble3.py`, `tfall.py`, `tfilter.py`, `segs3.py` | the last render pass, shared between machines through one folder: bundle the code, render a share of the frames on each machine, collect them, assemble the cut, calm the sparkle on thin wires (`tfall.py` runs `tfilter.py` shot by shot), encode and add the sound |
| `snd/`, `v/` | sound: music and effects generated with ElevenLabs (`snd/mus.py`, `snd/sfx.py`) and the mix (`snd/mix.py`); narration generated with ElevenLabs (`v/nar.py`, best take picked by `v/pick.py`) and the subtitles (`v/srt.py`, `v/film_v4.srt`). The audio files are not included, and the calls need an `xi-api-key` header to run elsewhere |
| `am/web/` | the interactive page (three.js). `js/notes.js` holds the *How it works* pages, `data/*.wasm` the packed geometry, `data/train.json` the training record. `index.html` is a fragment for the Claude artifact viewer |
| `site/`, `mksite.py` | the standalone site deployed to Netlify, built from `am/web` |
| `pgfix/t/` | browser checks used while fixing the page (Playwright): keyboard, sizes, panels, the built site. They print what they find and save screenshots; there is no pass or fail. They expect the page at `http://localhost:8130` (`node am/H_serve.mjs 8130`) |
| `tw/` | the training works: the two pages above (`tw/web/`), their Blender stations H to R and the shared machine stations A to G (`tw/am/`), the trainer in C with the experiments behind its rule (`tw/lab/`), and the browser checks at the top level (`tw/*.mjs`, run with `node --import ./disk.mjs <test>`, which needs no server). It is a self-contained copy that works on its own numbers and never touches the first machine's page; its paths expect the folder at `/home/user/tw`. `tw/README.md` explains it |
| `mk/` | *The Works*, the making-of film: a software renderer that draws the machine as hand-coloured engineering plates (`draw.cpp`, built with `g++ -O3 -march=native -ffast-math -fopenmp -o draw draw.cpp`; `sheet.py`, `ink.py`; the style frame is `mk/t4.png`), the scenes (`mk/scenes/`, rendered with `run.py`), the narration (`script.md`, `nar.py`, word times in `timing.json`), and the cut, sound and subtitles (`cut.py`, `works.srt`). It does not run from this repository: it needs the full-resolution geometry (`mk/pack.py` builds `geo.bin` and `inst.json` from `am/H_cache`, which `am/export.py` writes), skia-python, and paths from the original workspace |

## Running things

- **The page:** `node am/H_serve.mjs 8123` and open http://localhost:8123 (three.js comes from jsDelivr), or serve `site/` with any static server (self-contained).
- **The page's geometry:** `(cd am/H_tools && npm i)`, then `python am/export.py --force` (Blender as a Python module, as below; it finds its files relative to itself), which rebuilds `am/web/data/*.wasm` and `am/web/kin/`; `python mksite.py` then copies `am/web` into `site/` (it still uses `/home/user/w` paths).
- **Training** (PyTorch on the CPU, one thread; no GPU): from the repository root, `python am/train.py 11` (about 2 minutes; writes `am/m11.json`), then `python am/ft.py 11` (about 6 minutes; writes `am/f11.json`). To use the result, copy `am/f11.json` to `am/model.json` and `am/web/kin/model.json`.
- **The Blender file:** `python am/mkblend.py answering_machine.blend` (Python 3.13 with `pip install bpy==5.3.0 numpy scipy`, and Node.js on the PATH, because the build asks the JavaScript kinematics for every pose). It takes about three minutes and writes a 33 MB file with one word of the answer (24 ticks) baked as keyframes; `--cyc` picks which turn of the shaft is baked (default 5, the first word of the answer, GREAT) and `--per` the frames per tick. Rendering uses Cycles on the CPU.
- **The audit:** `node am/rev/e2e.mjs` (about ten seconds).

## Credits

Designed, trained, modelled, tested and filmed with Claude. Narration, music and sound effects generated with ElevenLabs. three.js r170 (MIT, `site/vendor/three.LICENSE.txt`). Fonts from Google Fonts: IM FELL by Igino Marini and Old Standard TT by the Old Standard Project Authors (also `am/font.ttf` and the subsets embedded in `am/web/fonts.css` and `site/fonts.css`), and the faces in `mk/fonts` (copyright lines in `mk/fonts/FONTS.txt`). All the fonts are under the SIL Open Font License 1.1 (`OFL.txt` beside them).

## Licence

Everything written for this project is MIT licensed (see `LICENSE`). The fonts and three.js keep their own licences, listed above.
