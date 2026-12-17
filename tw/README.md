# Training works for the Answering Machine: source

Two interactive pages from the same code. Both work on a copy of the machine; the live machine page is a separate thing and is not touched from here.

Put the folder at `/home/user/tw` before you run anything: the build and test scripts use that path.

In this repository the archive's copy of `am/web` is left out. It was a stale snapshot of the first machine's page: nothing here reads it, its `kin/core.js` was older than the page's, and `am/export.py` rebuilds what it held. The first machine's page is at `am/web/` in the repository root.

1. **Train the Answering Machine** (`web/index.html`). The visitor trains a tiny language model (732 numbers), has the numbers cut into brass, puts the parts into the Answering Machine and asks it questions.
2. **Ask and Train the Answering Machine** (`web/index2.html`). The visitor starts with the finished machine, asks it questions, sees what its three trained parts do, takes them out and goes back to the training bench. There the screws turn back to random heights, and the course of the first page follows. Afterwards the machine can run on its first numbers or on the visitor's.

`node mk2.mjs` makes `index2.html` from `index.html`: other words at the top, and `data-start="machine"` on `#app`. Run it after every change of `index.html`. Never edit `index2.html` by hand.

`bash mkpub.sh` makes the four folders to publish: `pub/` and `pub2/` for the two private pages, `net1/` and `net2/` for Netlify. It also names the files that differ from the last time, so that only these have to be sent to the private pages. A page is everything in `web/` except the files named below as "development only"; the second page has `index2.html` under the name `index.html`.

On Netlify (since 2026-12-11, public):

- https://train-the-answering-machine.netlify.app, site id 6e2c9d78-791f-43bf-9738-b339f212466e, from `net1/`
- https://ask-and-train-the-answering-machine.netlify.app, site id 31b8fbec-042d-4df9-8af9-95d21aab4f39, from `net2/`
- https://the-answering-machine.netlify.app is the machine alone. It has its own source and is never deployed from here.

`net1/` and `net2/` (made by `mknet.mjs`) hold the same files as the private pages, with the preview for shared links in the head (`og1.jpg`, `og2.jpg`, made with `og.mjs`) and a `_headers` file. Deploy each folder to its own site id, from inside the folder. Then run `PX=1 node netq.mjs <address>` (does every file arrive, does the page start without errors) and `node served.mjs <folder> <address>` (is every file the same as in the folder; `.netlify/state.json` is not served, that is right). `PX=1` sends the browser through the proxy; `words.mjs`, `act0.mjs` to `act3.mjs`, `bk1.mjs` and `bk2.mjs` know it too, so the whole course can be run at a public address.

## Folders

- `web/`: the page as it is served. Development only, not published: `dev.html`, `dia_dev.html`, `dev_s0.json`, `js/dev.js`, `fonts/`.
- `am/`: the Blender source of all stations. A to G are the machine, H to R the training works (J: loss recorder with the perplexity plates, and the fact board; R: the 24 tablets with thirteen movable steps that hang below the screws during the training).
- The films that show the machine first and then the training works have their own source, `film/film-src.tgz` (first take), `film2/film-src.tgz` (second take) and `film3/film-src.tgz` (third take) next to this archive. Unpack them as `tw/film`, `tw/film2` and `tw/film3` beside `web/` (they read `web/kin` and `web/js`).
- `lab/`: the trainer in C, and the experiments behind the training rule. `train.c` is the one the page uses (`build.sh` compiles it). `lab.c` is a program for trying out other rules; compile it with `cc -O3 -ffast-math -march=native -o lab lab.c -lm` before you run `sweep.sh` or `sweep.py`.
- `*.mjs` at the top: tests and picture tools.

## The page (`web/`)

- `js/app.js` starts everything and holds the machine's own desk. `js/visit.js` is the course of the visit: one entry in `SCENES` per scene, with its view, text, figure, buttons and script.
- `mode` is `works` (training, cutting, assembly) or `ask` (the machine).
- `js/net.js` has the model, its gradient and the trainer; `data/trainer.wasm` is the same arithmetic, compiled from `lab/train.c`. If the wasm does not load, the JavaScript version runs.
- `js/fit.js` has the scenes of cutting and assembly, with the demonstrations of each part. `js/labels.js` places the names of the parts in the picture.
- `js/pair.js` has the steps before the facts: a screw on the left, the part it stands for on the right. The second picture is drawn into the same canvas with a camera and a light of its own (`stage.inset` in `js/stage.js`), and shows only the stations it needs.
- `js/back.js` is only used where the page starts with the machine: the three parts, taking them out, the way back to the bench, turning the screws back, and the two sets of numbers (`visit.sets`).
- `js/dia.js` is the panel of the interactive diagrams, `js/dias.js` their list, `js/dkit.js` the drawing tools. The 20 diagrams are in `d_guess.js`, `d_net.js`, `d_train.js`, `d_brass.js` and `d_ask.js`, their look in `dia.css`. They calculate with the visitor's own numbers where there are any.
- `js/plates.js` makes the brass plates from the numbers. `js/bench.js`, `cutter.js`, `assemble.js`, `curtain.js` and `signs.js` move the stations. `kin/st_*.js` hold the kinematics of each station, `kin/W_geo.js` the measurements the works share.
- `js/notes.js` has the "How it works" pages, `js/story.js` the captions at the machine.
- `?q=0` to `?q=3` sets the drawing quality. Without it a computer starts at 2 and a phone at 1, and `adapt()` in `js/app.js` lowers it while the pictures come too slowly. A quality that proved too slow is not tried again in the same visit. One long gap between two pictures does not count, because the browser stops for a moment whenever it loads something; two in a row do.

**The start.** On a first visit the browser has to compile every shader program, which takes a graphics driver several seconds. three.js makes a program when something that needs it is drawn for the first time, one after the other, and the page stands still for as long. So `prepare()` in `js/stage.js` asks for all of them at once behind the loading screen (22 on these two pages, 18 on the machine page) and waits until the driver has them ready, while the page stays awake. The machine page has the same function. Anything new that needs a program of its own (a material, a render target, another number of lights) has to go into `prepare()` too, or the page stands still when it first comes into the picture. That is why the candle, in the dark look, stays in the scene with a brightness of 0 while the tea table is away: with one light less, three.js would make every program again. `card/hook.js` lists the programs that are made, and when.

**Without WebGL 2** there is no picture, but the visitor gets a button to *How it works* and can read all its pages (`readOnly()` in `js/app.js`).

The first page begins with three scenes in `pair.js`: `tabs` (the tablets, decided before any training), `tab1` (thirteen screws and the thirteen steps of one tablet) and `caps` (a screw with a blue cap and its pulley on the first wall, then one on the second wall, a dial and a rod). On the second page `caps` follows on `trace`, and `tab1` on `blank`.

The course of the training, with the names of the scenes in `visit.js`: `facts`, `cards`, `own` (the visitor guesses the covered word), `guess`, `loss`, `one` (one screw by hand: the loss on this card and on all cards), `corr` (all 732 corrections), `turn` (one nudge), `meter` (recorder, in two halves: the pen and the loss of all cards, then the number plates and the perplexity), `run` (training, with stops), `trained` (the finished curve, with a slider back to any moment).

Cutting and assembly, in `fit.js`: `cut1`, `cut2`, `curtain`, `rack`, `rackt` (one tablet goes to the reading head), `set1`, `push1`, `wall1t` (one steel rod is moved by hand), `set2`, `push2`, `wall2t` (both walls find the next word), `keys`, `ready`. The way back, in `back.js`: `parts`, `out`, `then`, `trace`, `blank`.

Names in the texts: the brass plates of the words are "tablets", the plates that set the pulleys are "pulley plates". Colours of the screw heads, the same as in the second take of the film: plain = step of a tablet, blue cap = pulley, white cap = dial or rod. The texts keep apart what was decided when the machine was designed (24 tablets with thirteen steps each, 384 levers with a pulley each) and what training finds (732 numbers: how high the steps are, how far out the pulleys sit, how the 12 dials and 24 rods are set). Nothing connects a screw with its part; the page gives both the same number, and the notes say so.

How the texts sound (all of them were rewritten for this on 2026-12-12): like a person who stands at the machine with the visitor and explains it. They say "you", use contractions, give the reason before the count, and join cause and effect in one sentence where a person would. No rows of short flat statements, no "X decided ... Y was left open", no sayings at the end of a paragraph, no machine that wants or knows something it can't. The parts keep their names, and the usual terms (loss, backpropagation, perplexity, embedding, hallucination) come after the plain words. British spelling, the typographic apostrophe. Read a new text aloud before it goes in.

Many texts have a shorter version for phones and low windows. `visit.js` has the switches: `this.small` (a phone), `this.short` (a phone or a window lower than 620), `this.tall` (a phone held upright). A change of a text has to be made in both versions.

The recorder: the height of the pen is the average loss over all cards. A cam of the same shaft lets the number plates above the sheet (1 to 24 and one marked OVER 24) drop one by one. The number of plates still standing is the perplexity, e to the power of the loss. In the texts (since the third take of the film): the pen marks how wrong the model is, averaged over all cards, and the plates show how many words still have a chance of coming next. The perplexity is written as the plates show it: whole words, >24 above that. The sheet is drawn by `js/signs.js`, the parts move in `js/bench.js` and `kin/st_J.js`.

## Building

1. Stations: Python 3.13 with `bpy` 5.3.0 (Blender as a module, from PyPI) and `numpy`; for the packing, `npm install` in `am/H_tools`. In `am/`: `python export.py --one H` writes the meshes, then `node W_pack.mjs H` packs them to `web/data/H.wasm` and updates `web/data/manifest.json`. The `.wasm` ending is only there because the host serves that type; the files hold meshes.
2. Trainer: in `lab/`: `sh build.sh`, then copy `trainer.wasm` to `web/data/`.

### The training rule

Not the optimiser the first machine was trained with (`am/train.py` in the repository root uses Adam). This one has to finish while somebody watches, so it is momentum with a hard limit on each correction. For every one of the 732 numbers (`turn()` in `js/net.js`, and the same sums in `lab/train.c`), with `clamp` between −1 and +1:

    m = mom·m + (1 − mom)·g
    p = clamp(p − lr·(clamp(gain·m) + decay·p))

`clamp(gain·m)` is the correction. With `gain` 1000 it moves a screw by at most `lr` in one nudge, however steep the gradient. `decay·p` is the weight decay: it pulls every number back towards the middle, by at most 2% of its height in one nudge. Without it, hot tea hardly changed any answer. The settings are `RECIPE` in `js/net.js`: `lr` .02, `mom` .9, `gain` 1000, `decay` 1. All 489 next-word examples from the 56 facts go into every nudge, and the loss carries a margin term (`LC.mg` .3) so that the right word's rod ends clear of the next, as the machine needs. Once every fact is right and at least 300 nudges have gone by, `lr` falls to .0001 over 500 more and the training stops. If 250 nudges pass with no improvement after the first 500, the 120 numbers of the keys and queries are shaken (`kq` .4) and it carries on. On the test of 2026-12-10, 480 of 480 trainings learned all 56 facts, 14 of them only after a shake. `lab/` holds the experiments behind these choices.

## Tests

Every test can read the page straight from the folder `web/`: put `--import ./disk.mjs` after `node`, for example `node --import ./disk.mjs act0.mjs 1280 720`. Or serve it with `node serve.mjs <folder of web> 8202` and leave that out.

- `node act0.mjs`: the steps before the facts with a real mouse and keyboard: dragging screws, steps and pulleys, turning the second picture.
- `node touch0.mjs [sizes]`: the same steps under a finger, at phone sizes: dragging, two fingers to come closer in either picture, scrolling a text.
- `node over.mjs [sizes] [scenes]`: does every text fit its plate, in all steps of the first page, from small phones to wide screens? `Q2=1` in front: the steps of the second page. Everything fits at 390 x 844, 844 x 390, on upright tablets and from 1024 x 768 on. On phones with less height than 844 (upright) or 390 (on their side) some texts have to be scrolled by a line or two, on very small ones (320 x 568) most of them, and some also in a low window such as 960 x 540.
- `node capt.mjs [page]`: the captions at the running machine, one whole question in every view at 19 window sizes: is every caption inside its frame? `PRINT=1` also prints each caption once. `node dfit.mjs [sizes] [page]`: the same for the texts of the 20 diagrams. `DIR=<folder>` in front of any test reads another copy of `web/`, for example the one before a change, so that both can be compared.
- `node slow.mjs`: the same steps while the machine has not arrived yet, and with a broken connection. `node strip.mjs st`: the camera moves between them, picture by picture. `node lateT.mjs`: the page comes to rest after a movement.
- `node notes.mjs [pages] [2]`: the "How it works" pages, one picture for each screenful. `node lnk_check.mjs`: the links on those pages, on both pages and at five sizes. `node perf2.mjs <address> new`: draw calls, triangles and time of each step.

- `node pg.mjs '<steps>' 1440 810 light`: pictures of single scenes; `small.tpl` and `full.json` are ready lists of steps.
- `node act1.mjs`: facts, cards, first nudges, pausing and stopping, with a real mouse.
- `node act2.mjs 1280 720 x '' 110`: stops after 110 nudges, cuts, assembles, asks three questions and compares the answers with what the trained numbers say. `-1` trains to the end.
- `node act3.mjs`: a broken connection, a second training, the machine from the last visit.
- `node walk.mjs`: the whole visit at its own pace.
- `node first.mjs`: the first note on the recorder's sheet for many random starts, from the lowest to the highest first loss.
- `node cards2.mjs`: draws all training cards with the page's own code and checks that every line fits and none begins with a sign.
- `node words.mjs`: the whole course of the first page, with the number of words and the time each step takes.
- `node fit0.mjs 1440 810 light tag [touch]`: the steps from the beginning to the end of the training, with pictures and the overflow of every text. `node fit1.mjs ...`: the same for cutting and assembly.
- `node ex1.mjs`, `ex2.mjs`, `ex3.mjs`: the diagrams, at several sizes and with a real mouse and keyboard.
- `node bk1.mjs 1440 810 light tag [touch]`: the second page from the machine to the first step of the training. `node bk2.mjs ...`: the same with a real training, assembly and the change between both sets of numbers. `CALM=1` in front: with reduced motion.
- `node bk3.mjs`: the bench does not arrive at first; leaving for the machine from every step; a training stopped early with other facts.
- `node pg2.mjs`: the pages of words and all diagrams on the second page. `node walk2.mjs <address>`: the second page at its own pace with a real mouse.
- `node top.mjs`, `node cap.mjs`: the bar at the top and the caption at the machine, at about thirty sizes of the window.
- `bash chk.sh`: checks the syntax of all modules (plain `node --check` on the `.js` files does not find these errors).
- `node lab/lesson.mjs 0 130`: 130 trainings that begin with the one-card lesson.
- `python card/start_test.py --live <folder> --new <folder> --out <folder>`: for a computer with a graphics card. It compares two copies of the repository in a real Chrome, all three pages: how long the first visit takes with an empty browser profile and how long the page stands still, whether *Ask it something* and *Set it going* answer at once (`--parts cold`), pictures a second without the screen's limit (`fps`), which quality the page settles on (`ladder`), how much the brass filings flicker when the camera moves by less than a pixel (`grain`), how many milliseconds the card and the page each spend on one picture (`gpu`), and pictures of the works, the lamps and the doorway (`pics`). With `--public` the new version is read from the three public addresses. With `--variants`, `gpu` also times the new pages with single parts of the live shader, to find out what a part costs. It needs Python 3.9 and Chrome, nothing else. The browser here draws in software and has no driver that compiles, so it shows none of this.

Results later on 2026-12-17, after the changes to the look and the start, on the same computer (`card/start_test.py`, every first visit with an empty browser profile, 12 to 16 visits to each version of each page):

| First visit | Ready after, before | now | Longest standstill, before | now |
|---|---|---|---|---|
| Training first | 6.3 to 7.2 s | 2.4 to 3.6 s | 5.4 to 5.7 s | 0.4 to 0.7 s |
| Machine first | 5.0 to 6.3 s | 2.8 to 3.9 s | 3.8 to 5.1 s, and 1.5 to 2.3 s more when the bench arrives | 0.7 to 1.1 s, and none later |
| The machine page | 4.3 to 5.3 s | 2.2 to 3.2 s | 3.0 to 3.2 s | 0.7 s, once 1.1 s |

In the dark look the training page stood still for 3.0 to 3.3 s after *Ask it something*; the machine is now there after 0.6 s. From the second visit on, the training pages went down to quality 1; now they stay at 2.

Pictures a second on the training page, before → now, at quality 3 and without the limit of the screen (mean of two rounds):

| | The machine answers | The finished machine | Above the filings | First look at the perplexity | The same view later in the run |
|---|---|---|---|---|---|
| By day | 92 → 96 | 271 → 265 | 433 → 435 | 745 → 553 | 785 → 784 |
| In the dark look | 95 → 96 | 278 → 267 | 456 → 406 | 697 → 582 | 785 → 779 |

The first look at the perplexity comes seconds after Chrome has started. Both versions give the card the same 156 drawing commands for a picture there, and later in the run they draw that view equally fast.

| Flicker of the filings as the eye sees it, before → now | Close up | `stacks` | `cards` | `bench` |
|---|---|---|---|---|
| By day | 3.7 → 1.6 | 1.2 → 0.7 | 2.6 → 1.0 | 2.0 → 0.5 |
| In the dark look | 4.8 → 2.5 | 1.6 → 0.9 | 3.3 → 1.3 | 2.4 → 0.7 |

The visits `act1`, `act2`, `bk1`, `bk2`, `pg2`, `first`, `notes`, `over` and `lnk_check` pass in the headless browser (`act2` and `bk2` once more after the last change to the filings), and all 120 notes on the recorder's sheets of 24 trainings can be read. Phones, other browsers and other graphics cards are still untested.

Results earlier on 2026-12-17: both pages were run on a real graphics card for the first time (an RTX 3090, in Chrome on Windows). The whole visit works on both: training to 56 of 56 facts, cutting, assembly by dragging, and right answers. The rate was 56 pictures a second on a 60 Hz screen. The two pages now name each other at the end of the first "How it works" page; `lnk_check` passes.

Results on 2026-12-12, after all texts had been rewritten: `act0`, `act1`, `act2`, `act3`, `touch0`, `slow`, `words`, `first`, `verd`, `cap`, `top`, `ex1` (390 x 844, touch), `ex2`, `notes` (both pages), `cards2`, `bk1` and `bk2` (1440 x 810, and 390 x 844 with touch), `bk3`, `pg2` and `walk2` pass. `act3` breaks the connection on purpose, so it counts 13 errors. `over`: all steps fit at 390 x 844, 414 x 896, 844 x 390, on upright tablets and from 1024 x 768 on. `dfit`: all diagrams fit from 1024 x 768 on; on phones and tablets their panel scrolls, as it did before. `capt`: all captions fit on upright phones and tablets and from 1024 x 768 on. In smaller windows some texts scroll by a line or two, about as many as before the rewrite. `ex2` is for computer sizes only, because on a phone the button of the diagram stands elsewhere.

Results on 2026-12-12, after the plainer words for loss and perplexity and the new pen of the recorder: `act1`, `act2`, `words`, `over` (both pages), `notes`, `first`, `bk2` (1440 x 810, and 390 x 844 with touch and reduced motion), `bk3`, `pg2` and `walk2` pass. The tests of the steps before the training were not repeated, because nothing in those steps had changed.

Results on 2026-12-11, after the change to match the second take of the film: the tests above pass, at computer and phone sizes; `lab/lesson.mjs` was not repeated, because the trainer had not changed. The whole course was also run once on the published first page: 437 nudges, then cutting, assembly and three questions, and the machine answered as its numbers say. Results on 2026-12-10: 480 of 480 trainings learned all 56 facts (14 of them after the shake); machines stopped after 8, 68, 123 and 831 nudges answered exactly as their numbers say. All results before 2026-12-17 come from a headless browser that draws in software.
