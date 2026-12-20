#!/bin/bash
# get.sh JOB [JOB...]: newest results of these jobs from Moth into v2/st; last line: Moth's state.
# Own small repository without file contents (blob:none): only the files of the jobs asked for are fetched, so a look takes a second and not 600 MB.
# No "git archive" here: it fetches everything.
R=/home/user/x/v3/moth.git
G="git -C $R"
for i in 1 2 3 4;do $G fetch -q --depth 1 --no-write-fetch-head --filter=blob:none origin +explainer-out-moth:refs/m/o && break;sleep $i;done
H=$($G rev-parse refs/m/o)
for j in "$@"; do
  D=/home/user/x/v2/st/$j; mkdir -p $D
  $G ls-tree -r $H r/$j | awk '{print $3}' | GIT_NO_LAZY_FETCH=1 $G -c fetch.negotiationAlgorithm=noop fetch -q --no-tags --no-write-fetch-head --recurse-submodules=no --filter=blob:none --stdin origin 2>/dev/null
  $G ls-tree -r $H r/$j | while IFS=$'\t' read -r a p; do o=${a##* }; f=$D/${p#r/$j/}; mkdir -p "$(dirname "$f")"; $G cat-file blob $o > "$f.tmp" && mv "$f.tmp" "$f" || rm -f "$f.tmp"; done
  ls $D | grep -c jpg
done
$G show $H:state.json | tr -d '\n '; echo
