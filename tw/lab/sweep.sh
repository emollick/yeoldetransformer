#!/bin/bash
# sweep.sh "<options>" seeds : runs on 4 cores, prints summary
opt="$1"; n=${2:-40}; q=$((n/4)); d=$(mktemp -d)
for k in 0 1 2 3; do ./lab -s0 $((k*q)) -sn $q $opt > $d/$k & done; wait
cat $d/* | awk -v o="$opt" '/^seed/{t++; if($4==56){g++; gap[g]=$8; fi[g]=$12; ho[g]=$14} else miss=miss" "$4} /ms\/step/{ms+=$(NF-1)} END{n=asort(gap);asort(fi);asort(ho);printf "%-62s %d/%d  gap p10 %.2f p50 %.2f | first p50 %d p90 %d | hold p50 %d p90 %d | %.2f ms | missed:%s\n",o,g,t,gap[int(n*.1)+1],gap[int(n/2)+1],fi[int(n/2)+1],fi[int(n*.9)+1],ho[int(n/2)+1],ho[int(n*.9)+1],ms/t,substr(miss,1,60)}'
rm -r $d
