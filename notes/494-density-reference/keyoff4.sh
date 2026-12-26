# key off: keyed build against the unmodified commit, all saved arrays bitwise. usage: keyoff4.sh UNMODIFIED KEYED
i=0; while read -r l; do i=$((i+1)); for b in $1 $2; do ./run.sh $b jr.py save=bit4/$i-$b.pt $l 2>&1 | grep "^RES\|Error" | tail -1 > bit4/$i-$b.txt & done; done <<'C'
seed=64 Tl=200 Th=500 yl=.45 yh=.45 V=-80
seed=64 Tl=230 Th=400 yl=.60 yh=.15 V=45 ct=1
seed=64 Tl=300 Th=300 yl=.95 yh=.05 V=-0.5 ct=1 steps=300
seed=64 Tl=tanh Tb=200 Tt=500 V=0 q=1.005 dz=350 dt=0.15625 steps=200
seed=64 Tl=260 Th=300 nx2=32 amp=2 ct=1
seed=64 Tl=200 Th=500 V=-80 nb1=4
seed=64 Tl=220 Th=420 V=-80 scheme=1 dt=1.25 steps=20
seed=64 Tl=300 Th=300 yl=.70 yh=.10 V=0 scheme=1 dt=27.5 n=48 steps=20
seed=64 Tl=220 Th=420 V=-80 scheme=9 dt=1.25 steps=20
C
wait; ./run.sh $1 bitcmp4.py $1 $2
