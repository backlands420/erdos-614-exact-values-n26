#!/bin/bash
# run2.sh s n : lower bound by local search, then exhaustive run at that threshold
s=$1; n=$2
while [ $n -le 30 ]; do
  lb=$(timeout 40 ./ls_lb $s $n 30 | tail -1 | sed -E 's/.*lb=([0-9]+).*/\1/')
  echo "LB s=$s n=$n lb=$lb"
  /usr/bin/time -v ./ex $s $n $lb 2>ex_${s}_$n.log | tee -a res_$s.txt | sed -E 's/ edges.*//'
  grep -E "Maximum resident|Elapsed" ex_${s}_$n.log
  n=$((n+1))
done
