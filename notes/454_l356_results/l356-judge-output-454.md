# Judge output for L3, L5 and L6

Run once on the published files at jihenghu/snapy `51262352d4e4e4bc5b4c4409e92256f066291e05`, scripts at `b6e9e68683d8c6f424ac1b4ed3a428efcdfbedd1`.

## L3

~~~text
L3: LIMIT-OFF ARM IS TEST ONLY, NEVER A SCORED ARM OF ITS OWN
L3-dt110-s1 limit on : lowest gas/density, state or solve -5.31e-35; net-flux cuts 2750 in 40 attempts (0 rejected); floors in 0 accepted steps; all steps taken: within the limit
L3-dt110-s1 limit off: lowest gas/density, state or solve -4.85e-12; floors in 0 accepted steps; all steps taken: NOT within the limit
L3-dt110-s2 limit on : lowest gas/density, state or solve -1.14e-19; net-flux cuts 3154 in 40 attempts (0 rejected); floors in 0 accepted steps; all steps taken: within the limit
L3-dt110-s2 limit off: lowest gas/density, state or solve -5.30e-12; floors in 0 accepted steps; all steps taken: NOT within the limit
L3-dt250-s1 limit on : lowest gas/density, state or solve -4.13e-29; net-flux cuts 2664 in 40 attempts (0 rejected); floors in 0 accepted steps; all steps taken: within the limit
L3-dt250-s1 limit off: lowest gas/density, state or solve -5.01e-12; floors in 0 accepted steps; all steps taken: NOT within the limit
L3-dt250-s2 limit on : lowest gas/density, state or solve -5.00e-26; net-flux cuts 3759 in 40 attempts (0 rejected); floors in 0 accepted steps; all steps taken: within the limit
L3-dt250-s2 limit off: lowest gas/density, state or solve -1.12e-11; floors in 0 accepted steps; all steps taken: NOT within the limit
L3, limit on: MET (no gas below -1e-14 of the density after any stage, all 40 steps taken)
L3, limit off: 4 of 4 runs go below; the test sees the limit
L3: LIMIT-OFF ARM IS TEST ONLY, NEVER A SCORED ARM OF ITS OWN
exit 0
~~~

## L5

~~~text
L5: LIMIT-OFF ARM IS TEST ONLY, NEVER A SCORED ARM OF ITS OWN
T1: passed; planned pairs 96: pass 96, miss 0, undecided 0, not covered 0, marked 0
T2: passed; planned pairs 48: pass 48, miss 0, undecided 0, not covered 0, marked 0
T3: passed; planned pairs 3: pass 3, miss 0, undecided 0, not covered 0, marked 0
T4: passed; planned pairs 24: pass 24, miss 0, undecided 0, not covered 0, marked 0
T5: passed; planned pairs 18: pass 18, miss 0, undecided 0, not covered 0, marked 0
L5: passed; planned pairs 189: pass 189, miss 0, undecided 0, not covered 0, marked 0 (compared: state, primitives, x1 flux after every stage, and the floor record of every attempt)
L5: LIMIT-OFF ARM IS TEST ONLY, NEVER A SCORED ARM OF ITS OWN
exit 0
~~~

## L6

~~~text
L6: LIMIT-OFF ARM IS TEST ONLY, NEVER A SCORED ARM OF ITS OWN
L3-dt110-s1: net-flux cuts 2750 in 40 attempts (0 rejected)
  peak, K: on 0.271837, off 0.271837, difference +2.28e-11 (+0.000 %): pass
  last, K: on 0.114347, off 0.11435, difference -3.26e-06 (-0.003 %): pass
L3-dt110-s2: net-flux cuts 3154 in 40 attempts (0 rejected)
  peak, K: on 0.314379, off 0.314379, difference +0.00e+00 (+0.000 %): pass
  last, K: on 0.088929, off 0.0889393, difference -1.02e-05 (-0.012 %): pass
L3-dt250-s1: net-flux cuts 2664 in 40 attempts (0 rejected)
  peak, K: on 0.268188, off 0.268188, difference +0.00e+00 (+0.000 %): pass
  last, K: on 0.113742, off 0.113745, difference -2.97e-06 (-0.003 %): pass
L3-dt250-s2: net-flux cuts 3759 in 40 attempts (0 rejected)
  peak, K: on 0.319778, off 0.319778, difference +0.00e+00 (+0.000 %): pass
  last, K: on 0.0899589, off 0.0899548, difference +4.13e-06 (+0.005 %): pass
L6-one-dt110-s1: net-flux cuts 530 in 20 attempts (0 rejected)
  peak, K: on 0.22241, off 0.22241, difference -5.68e-14 (-0.000 %): pass
  last, K: on 0.00545846, off 0.00545846, difference -2.27e-13 (-0.000 %): pass
L6-one-dt110-s2: net-flux cuts 482 in 20 attempts (0 rejected)
  peak, K: on 0.28735, off 0.28735, difference -5.68e-14 (-0.000 %): pass
  last, K: on 0.014324, off 0.014324, difference +3.07e-12 (+0.000 %): pass
L6-one-dt110-s3: net-flux cuts 477 in 20 attempts (0 rejected)
  peak, K: on 0.359207, off 0.359207, difference +0.00e+00 (+0.000 %): pass
  last, K: on 0.0126212, off 0.0126212, difference -5.68e-14 (-0.000 %): pass
L6-one-dt27.5-s1: net-flux cuts 4061 in 80 attempts (0 rejected)
  peak, K: on 0.230822, off 0.230822, difference +0.00e+00 (+0.000 %): pass
  last, K: on 0.00420292, off 0.00420292, difference -3.41e-13 (-0.000 %): pass
L6-one-dt27.5-s2: net-flux cuts 3883 in 80 attempts (0 rejected)
  peak, K: on 0.226104, off 0.226104, difference +1.14e-13 (+0.000 %): pass
  last, K: on 0.00972952, off 0.00972952, difference +3.75e-12 (+0.000 %): pass
L6-one-dt27.5-s3: net-flux cuts 4360 in 80 attempts (0 rejected)
  peak, K: on 0.315863, off 0.315863, difference +0.00e+00 (+0.000 %): pass
  last, K: on 0.0101224, off 0.0101224, difference -6.08e-12 (-0.000 %): pass
L6-transient8-dt110-start0 (random 100): on 0.8514415861018229, off 0.8514415861018229, on/off 1.000000; cuts 5202
L6-transient8-dt110-start1 (random 101): on 0.6633807161238119, off 0.6633807161238119, on/off 1.000000; cuts 6317
L6-transient8-dt110-start2 (random 102): on 0.7492845691497021, off 0.7492845691497021, on/off 1.000000; cuts 7004
L6-transient8-dt110-start3 (random 103): on 0.7498910196202008, off 0.7498910196202008, on/off 1.000000; cuts 5262
L6-transient8-dt110-start4 (equal 200): on 0.2818455826325561, off 0.2818455826325561, on/off 1.000000; cuts 16
L6-transient8-dt110-start5 (equal 201): on 0.6398238198990214, off 0.6398238198990214, on/off 1.000000; cuts 48
L6-transient8-dt110-start6 (T): on 1.0086135773685412, off 1.0086135773685412, on/off 1.000000; cuts 0
L6-transient8-dt110-start7 (T alternating): on 1.0218638720971285, off 1.0218638720971285, on/off 1.000000; cuts 20
L6-transient8-dt110-start8 (p): on 0.2873534059868818, off 0.2873534059868818, on/off 1.000000; cuts 80
L6-transient8-dt110-start9 (p alternating): on 0.2992538268422725, off 0.2992538268422725, on/off 1.000000; cuts 236
L6-transient8-dt110-start10 (v): on 0.44689044381041043, off 0.44689044381041043, on/off 1.000000; cuts 64
L6-transient8-dt110-start11 (v alternating): on 0.4599932062721024, off 0.4599932062721024, on/off 1.000000; cuts 2544
8 columns, 110 s, largest of 12 starts: on 1.02186, off 1.02186, difference +0.00e+00 (+0.000 %): pass
L6-transient8-dt250-start0 (random 100): on 0.8519566204931288, off 0.8519566204931288, on/off 1.000000; cuts 2229
L6-transient8-dt250-start1 (random 101): on 0.6627929664129534, off 0.6627929664129534, on/off 1.000000; cuts 4252
L6-transient8-dt250-start2 (random 102): on 0.7533540937543848, off 0.7533540937543848, on/off 1.000000; cuts 5188
L6-transient8-dt250-start3 (random 103): on 0.7523269607377672, off 0.7523269607377672, on/off 1.000000; cuts 2695
L6-transient8-dt250-start4 (equal 200): on 0.2814991573973913, off 0.2814991573973913, on/off 1.000000; cuts 0
L6-transient8-dt250-start5 (equal 201): on 0.6607088790477889, off 0.6607088790477889, on/off 1.000000; cuts 16
L6-transient8-dt250-start6 (T): on 1.0086517625855642, off 1.0086517625855642, on/off 1.000000; cuts 0
L6-transient8-dt250-start7 (T alternating): on 1.0220655605053253, off 1.0220655605053253, on/off 1.000000; cuts 0
L6-transient8-dt250-start8 (p): on 0.2873498461772369, off 0.2873498461772369, on/off 1.000000; cuts 16
L6-transient8-dt250-start9 (p alternating): on 0.29926969089776234, off 0.29926969089776234, on/off 1.000000; cuts 12
L6-transient8-dt250-start10 (v): on 0.4480974582188324, off 0.4480974582188324, on/off 1.000000; cuts 112
L6-transient8-dt250-start11 (v alternating): on 0.461069285631055, off 0.461069285631055, on/off 1.000000; cuts 1184
8 columns, 250 s, largest of 12 starts: on 1.02207, off 1.02207, difference +0.00e+00 (+0.000 %): pass
L6-transient1-dt110-start0 (random 100): on 0.9999997308438855, off 0.9999997308438855, on/off 1.000000; cuts 134
L6-transient1-dt110-start1 (random 101): on 0.9999999442938409, off 0.9999999442938409, on/off 1.000000; cuts 160
L6-transient1-dt110-start2 (random 102): on 0.9325129589958923, off 0.9325129589958923, on/off 1.000000; cuts 154
L6-transient1-dt110-start3 (random 103): on 0.9999997456404196, off 0.9999997456404196, on/off 1.000000; cuts 156
L6-transient1-dt110-start4 (equal 200): on 0.5762335017145404, off 0.5762335017145404, on/off 1.000000; cuts 357
L6-transient1-dt110-start5 (equal 201): on 0.5953762843002863, off 0.5953762843002863, on/off 1.000000; cuts 306
L6-transient1-dt110-start6 (T): on 1.0302714235164634, off 1.0302714246876723, on/off 1.000000; cuts 132
L6-transient1-dt110-start7 (T alternating; the same start as 6): on 1.0302714235164634, off 1.0302714246876723, on/off 1.000000; cuts 132
L6-transient1-dt110-start8 (p): on 0.29744242784242875, off 0.2974424278520266, on/off 1.000000; cuts 95
L6-transient1-dt110-start9 (p alternating; the same start as 8): on 0.29744242784242875, off 0.2974424278520266, on/off 1.000000; cuts 95
L6-transient1-dt110-start10 (v): on 0.4500541501206712, off 0.4500541501206712, on/off 1.000000; cuts 276
L6-transient1-dt110-start11 (v alternating; the same start as 10): on 0.4500541501206712, off 0.4500541501206712, on/off 1.000000; cuts 276
1 column, 110 s, largest of 12 starts (9 distinct): on 1.03027, off 1.03027, difference -1.17e-09 (-0.000 %): pass
L6-transient1-dt27.5-start0 (random 100): on 0.9999997475680419, off 0.9999997475680419, on/off 1.000000; cuts 1282
L6-transient1-dt27.5-start1 (random 101): on 0.999999820814826, off 0.999999820814826, on/off 1.000000; cuts 1271
L6-transient1-dt27.5-start2 (random 102): on 0.9325129671387782, off 0.9325129671387782, on/off 1.000000; cuts 1192
L6-transient1-dt27.5-start3 (random 103): on 0.9999998498168473, off 0.9999998498168473, on/off 1.000000; cuts 1025
L6-transient1-dt27.5-start4 (equal 200): on 0.554546510205256, off 0.554546510205256, on/off 1.000000; cuts 2442
L6-transient1-dt27.5-start5 (equal 201): on 0.5667330105207924, off 0.5667330105207924, on/off 1.000000; cuts 2605
L6-transient1-dt27.5-start6 (T): on 1.01431379675887, off 1.0143137973273042, on/off 1.000000; cuts 553
L6-transient1-dt27.5-start7 (T alternating; the same start as 6): on 1.01431379675887, off 1.0143137973273042, on/off 1.000000; cuts 553
L6-transient1-dt27.5-start8 (p): on 0.29749323396489086, off 0.29749323413391954, on/off 1.000000; cuts 810
L6-transient1-dt27.5-start9 (p alternating; the same start as 8): on 0.29749323396489086, off 0.29749323413391954, on/off 1.000000; cuts 810
L6-transient1-dt27.5-start10 (v): on 0.446356709313811, off 0.446356709313811, on/off 1.000000; cuts 2162
L6-transient1-dt27.5-start11 (v alternating; the same start as 10): on 0.446356709313811, off 0.446356709313811, on/off 1.000000; cuts 2162
1 column, 27.5 s, largest of 12 starts (9 distinct): on 1.01431, off 1.01431, difference -5.68e-10 (-0.000 %): pass
single starts above 1.01: none; one such start does not fail the test by itself
L6, contact error: passed; pass 20, miss 0, undecided 0, marked 0
L6, transient: passed; pass 4, miss 0, undecided 0, marked 0
L6: LIMIT-OFF ARM IS TEST ONLY, NEVER A SCORED ARM OF ITS OWN
exit 0
~~~
