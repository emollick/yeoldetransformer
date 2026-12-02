# Ye Olde Transformer: The Answering Machine

![The Answering Machine in its gallery](site/og.jpg)

A working language model designed as a machine of rods, cords, cams and falling brass tablets: modelled and filmed, never built. It knows 24 words, holds everything it has learned as 732 adjustments, each a length you could measure with a rule or a mark on a dial, and answers one word for every turn of its programme shaft. Asked `IS THE TEA HOT ?`, it says `GREAT QUESTION ! THE TEA IS HOT .` while the tea goes cold.

It was modelled part by part in Blender, by code, from a single description of how every part moves. The same description runs the interactive page, so the film and the page are two views of one machine.

**Interactive page:** https://the-answering-machine.netlify.app (open *How it works* for the explanations, including the real training, which you can scrub through).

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

As a mechanism, yes. One shaft turns, and the position of every other part is worked out from its angle through gear ratios, lever arms, cord lengths and cam profiles (`am/core.js` and the `am/st_*.js` stations). No part is moved by hand: every position in every frame is computed from the shaft angle, and the Blender file stores those computed positions as baked keyframes so that it plays on its own. Staged rather than worked out: the steam, the candle, the way the tea cools, and a tablet's fall onto its hook, which follows a set curve instead of gravity. The question and the tea's temperature are put in from outside.

As a check, the arithmetic was thrown away and the motion passed from part to part through the drawn geometry alone: tablet edges, slides, the length of the summing cord, the outline of the snail cam, the discs, the cords of both walls, the noise cams (`am/rev/e2e.mjs`). Over the film's question and twelve random strings of one to six words (69 answer words in all; in six of the twelve runs, 44 pulley settings were scrambled first), the tallest drawn rod was the machine's word every time, and no drawn rod was more than 2.8 mm from where the arithmetic puts it. The first run of this check caught the bail pulling two or three gate wires at once in 11 of those words; the row of slugs, which lets only the first lath in move, was added because of it. The run on this code is in `am/rev/e2e.out` (`node am/rev/e2e.mjs`, about ten seconds).

Nothing models force: no weight, friction, stretch, backlash or wear. Whether it could be built in brass is untested.

## Training

The 732 numbers were found by gradient descent (PyTorch, Adam, all 489 examples at every step) on 56 facts, eight nouns by seven adjectives, 489 next-word examples: 45,000 steps with straight arithmetic (`am/train.py`), then 20,000 more with the exact lever-and-cord geometry of the walls (`am/ft.py`). Twelve candidates got the first 45,000 steps, from seeds 11 to 22 (`am/m11.json` to `am/m22.json`, log in `am/tr.log`); four got every word right. Two of those, 11 and 15, then got the 20,000 geometry steps (`am/f11.json`, `am/f15.json`, logs `am/ft11.log`, `am/ft15.log`). Candidate 11, with the widest margins, is `am/model.json`, a copy of `am/f11.json`.

A re-run of the same code and seed (`mk/train_snap.py`, log in `mk/train_snap.log`) saved 580 snapshots along the way and ended on exactly the numbers in `am/m11.json` and `am/model.json` (PyTorch 2.15 on the CPU, one thread; other builds may differ in the last digits). `mk/train_say.py` records what it answered at each snapshot, and `mk/train_json.py` turns both into the page's training chart (`am/web/data/train.json`). Every answer opened "GREAT QUESTION !" after seven steps; its first facts (two at once) came after 45.

## What is where

The page server, the kinematics, the Blender build (`am/mkblend.py`, `am/scene.py`, `am/export.py`, `am/film_worker.py`), the training and the audit (`am/rev/e2e.mjs`) find their files relative to themselves or to the repository root, and run from a clone. Much of the rest still has the original workspace's paths written in: `/home/user/w` (`mksite.py`, the render and assembly scripts, `snd/mix.py`, `v/srt.py`, all of `mk/` and `pgfix/t/`), the shared render folder `/mnt/project-files/answering-machine/` (`pull3.py`, `local4.sh`, `mkbundle.sh`, `worker3.sh`, `am/args.txt`), and `/opt/node-tools` for Playwright (`pgfix/t/lib.mjs`, `am/H_shot.mjs`). The layout below mirrors that workspace.

| Path | What |
|---|---|
| `am/SPEC.md`, `am/*_iface.txt` | the design: layout, timing of one cycle, interfaces between stations A to G |
| `am/core.js` | the kinematic truth: every moving quantity at any moment of any cycle |
| `am/st_A.py` … `am/st_G.py` | geometry of each station for Blender (`am/lib.py` is the parts library: involute gears, cams, pulleys, springs) |
| `am/st_A.js` … `am/st_G.js`, `am/B_geo.js`, `am/D_geom.js`, `am/F_kin.js`, `am/F_nodes.js`, `am/u.js` | where every moving part is at any moment, for both the film and the page (the page loads byte-for-byte copies from `am/web/kin/`) |
| `am/*_clash.py`, `am/*_float.py`, `am/*_count.py`, `am/*_test.mjs`, `am/G_check.mjs` | checks, station by station (not every station has every kind): parts passing through each other, every part held up, vertex counts for the page, and the kinematics |
| `am/rev/` | the measurement audit: `e2e.mjs` recomputes every answer from the drawn geometry alone (output in `e2e.out`); the other scripts are the reviewer's helpers for clash checks and need files not included here |
| `am/train.py`, `am/ft.py`, `am/vocab.py`, `am/model.json` | training and the trained numbers |
| `am/mkblend.py`, `am/scene.py`, `am/look.py` | the Blender file (one word baked as keyframes); building the stations and posing them for any moment; the film's light, sky, steam, material finish and Cycles settings (the gallery and the tea are station G, `am/st_G.py`) |
| `am/edit3.py`, `am/film.json`, `am/film_worker.py`, `am/finish.py` | the film: the final cut (`edit3.py` writes `film_new.json`, kept as `film.json`), the render workers, titles and grade. `am/shots.py` is the earlier shot list; running it overwrites `film.json` |
| `mkbundle.sh`, `worker3.sh`, `local4.sh`, `pull3.py`, `assemble3.py`, `tfall.py`, `segs3.py` | the last render pass, shared between machines through one folder: bundle the code, render a share of the frames on each machine, collect them, assemble the cut, filter sparkle on thin wires, encode and add the sound |
| `snd/`, `v/` | sound: music and effects generated with ElevenLabs (`snd/mus.py`, `snd/sfx.py`) and the mix (`snd/mix.py`); narration recorded with ElevenLabs (`v/nar.py`, best take picked by `v/pick.py`) and the subtitles (`v/srt.py`, `v/film_v4.srt`). The audio files are not included, and the calls need an `xi-api-key` header to run elsewhere |
| `am/web/` | the interactive page (three.js). `js/notes.js` holds the *How it works* pages, `data/*.wasm` the packed geometry, `data/train.json` the training record. `index.html` is a fragment for the Claude artifact viewer |
| `site/`, `mksite.py` | the standalone site deployed to Netlify, built from `am/web` |
| `pgfix/t/` | browser checks used while fixing the page (Playwright): keyboard, sizes, panels, the built site. They print what they find and save screenshots; there is no pass or fail. They expect the page at `http://localhost:8130` (`node am/H_serve.mjs 8130`) |
| `mk/` | the making-of film, unfinished: a software renderer that draws the machine as hand-coloured engineering plates (`draw.cpp`, `sheet.py`, `ink.py`; a sample plate is `mk/t4.png`), the scenes, the narration (`nar.py`) and `script.md`. It does not run from this repository: it needs the full-resolution geometry (`mk/pack.py` builds `geo.bin` and `inst.json` from `am/H_cache`, which `am/export.py` writes), skia-python, and paths from the original workspace |

## Running things

- **The page:** `node am/H_serve.mjs 8123` and open http://localhost:8123 (three.js comes from jsDelivr), or serve `site/` with any static server (self-contained).
- **The page's geometry:** `cd am/H_tools && npm i`, then `cd am && python export.py --force` (Blender as a Python module, as below), which rebuilds `am/web/data/*.wasm` and `am/web/kin/`; `python mksite.py` then copies `am/web` into `site/` (it still uses `/home/user/w` paths).
- **Training** (PyTorch on the CPU, one thread; no GPU): from the repository root, `python am/train.py 11` (about 2 minutes; writes `am/m11.json`), then `python am/ft.py 11` (about 6 minutes; writes `am/f11.json`). To use the result, copy `am/f11.json` to `am/model.json` and `am/web/kin/model.json`.
- **The Blender file:** `python am/mkblend.py answering_machine.blend` (Python 3.13 with `pip install bpy==5.3.0 numpy scipy`, and Node.js on the PATH, because the build asks the JavaScript kinematics for every pose). It takes about three minutes and writes a 33 MB file with one word of the answer (24 ticks) baked as keyframes; `--cyc` picks the word and `--per` the frames per tick. Rendering uses Cycles on the CPU.
- **The audit:** `node am/rev/e2e.mjs` (about ten seconds).

## Credits

Designed, trained, modelled, tested and filmed with Claude. Narration, music and sound effects generated with ElevenLabs. three.js r170 (MIT, `site/vendor/three.LICENSE.txt`). Fonts from Google Fonts: IM FELL by Igino Marini and Old Standard TT by the Old Standard Project Authors (also `am/font.ttf` and the subsets embedded in `am/web/fonts.css` and `site/fonts.css`), and the faces in `mk/fonts` (copyright lines in `mk/fonts/FONTS.txt`). All the fonts are under the SIL Open Font License 1.1 (`OFL.txt` beside them).

## Licence

Everything written for this project is MIT licensed (see `LICENSE`). The fonts and three.js keep their own licences, listed above.
