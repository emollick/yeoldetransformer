#!/bin/bash
# syntax of every module of the page (as modules): bash chk.sh
d=$(mktemp -d); r=0
for f in /home/user/tw/web/js/*.js; do b=$(basename "$f" .js); cp "$f" "$d/$b.mjs"; node --check "$d/$b.mjs" || { echo "BAD $b"; r=1; }; done
rm -r "$d"; [ $r = 0 ] && echo "all modules parse"
