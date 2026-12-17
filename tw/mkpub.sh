#!/bin/bash
# makes the folders that get published from web/: pub/ and pub2/ (the two private pages), net1/ and net2/ (Netlify),
# and names the files that differ from the last time: bash mkpub.sh
cd "$(dirname "$0")" && node mk2.mjs && node mknet.mjs || exit 1
for d in pub pub2; do
  s=index.html; [ $d = pub2 ] && s=index2.html
  t=$(mktemp -d); chmod 755 "$t"
  (cd web && tar cf - --exclude=dev.html --exclude=dia_dev.html --exclude=dev_s0.json --exclude=js/dev.js --exclude=./fonts --exclude=index2.html --exclude=index.html .) | tar xf - -C "$t"
  cp web/$s "$t/index.html"
  echo "== $d: $(find "$t" -type f | wc -l) files; changed since the last time:"
  [ -d $d ] && diff -rq $d "$t" | sed "s#$t#new#"
  rm -rf $d; mv "$t" $d
done
