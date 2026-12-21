Small helpers from the computer where the film was put together. Paths at the top of each file are those of that computer; change them first.

- `get.sh JOB`: newest results of a job from the render computer (fetches only that job's files)
- `unpeek.py FILM FR --shots IDS --skip none --step 1`: cuts a film made by `peek.py --clean 1` back into the folders of the shots
- `parts.py`, `segs.py`: which finished parts of `comp.py` are there; a list of them for ffmpeg
- `seg.sh`, `joinAB.sh`: a quicker way from the parts to a preview file, in two pieces, with sound
- `sheetp.py`: a sheet of small pictures straight from the finished parts, by film time
- `odd.py`: single pictures that differ from both their neighbours
- `night2.py`: compares the first full-size pictures with those of the half-size preview
- `cmpfilm.py`: which shots differ between two versions of `film.json`
- `alltext.py`: everything that is written on the screen, with times
- `flickall.py`, `flickcmp.py`: every full-size picture against the test picture of the same moment: number, brightness from picture to picture, likeness
- `twos.py`: shots of the half-size version in which every second picture only repeats the one before
- `packsheet.py`, `strip.py`: sheets from the small films the render computer sends (one picture for every shot; pictures in a row of one shot)
- `fr.py FILM OUT COLS WIDTH T1 T2 ...`: a sheet of a film at given seconds
- `lab.py OUT COLS WIDTH T1 T2 ...`: the labels of `over.py` as it is now, on the test pictures. The quickest way to try a label
- `ovdiff.py OLD.py`: draws the labels of an old and the new `over.py` through the whole film and prints the shots in which they differ
- `final.sh`, `joinN.sh`: fetches the finished picture file and adds the sound
- `samefilm.py NEW.mp4 OLD.mp4`: two versions of the film, picture by picture
- `sound/`: `verb.py` (are the words of a take right?), `pre.py` (what is heard before, between and after the words), `band.py`, `under.py` (where music or machine come close to the voice), `clash.py` (notes a half tone apart), `lvl.py`, `crit.py` (a hearing model as critic)
