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
