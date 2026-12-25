#!/bin/bash
# scan.sh s startn startprev : exact ex(n,D_s) for increasing n
s=$1; n=$2; prev=$3
while [ $n -le 32 ]; do
  # lower bound: ex(n) >= ex(n-1)+1 (add a pendant vertex)
  T=$((prev+1)); last=""
  while true; do
    out=$(./ex $s $n $T 2>log_${s}_${n}_$T.txt); rc=$?
    if [ $rc -ne 0 ]; then break; fi
    last="$out"; best=$(echo "$out" | sed -E 's/.* ex=([0-9]+) .*/\1/'); T=$((best+1))
  done
  echo "$last" | tee -a res_$s.txt | cut -c1-90
  prev=$best; n=$((n+1))
done
