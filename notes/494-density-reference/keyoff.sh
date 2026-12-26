# key off: keyed build against the unmodified commit, all saved arrays bitwise. usage: keyoff.sh UNMODIFIED KEYED
mkdir -p bit; i=0
while read -r l; do i=$((i+1)); for b in $1 $2; do ./run.sh $b jq.py save=bit/$i-$b.pt $l 2>&1 | grep "^RES\|Error" | tail -1 > bit/$i-$b.txt & done; done <<'C'
seed=54 V=-80 ct=0
seed=54 V=20 ct=1 yl=.70 yh=.10
seed=54 V=-0.2 Tl=300 Th=300 yl=.95 yh=.05 ct=1 steps=300
seed=54 q=1.003 dz=350 dt=0.15625 steps=80
seed=54 nx2=32 amp=2 ct=1
seed=54 V=-80 nb1=2
seed=54 V=-40 scheme=1 dt=1.25 steps=20
seed=54 V=0 Tl=300 Th=300 yl=.70 yh=.10 scheme=1 dt=110 n=48 steps=20
seed=54 V=-40 scheme=9 dt=1.25 steps=20
C
wait; python3 - $1 $2 <<'P'
import glob, sys
print("case files", len(glob.glob("bit/*.txt")))
P
./run.sh $1 bitcmp.py $1 $2
