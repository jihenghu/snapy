# Corrections to `seat3.md` (#454 round)

For Sihe. Line numbers and old text are from [`figs/vic484/r454-round/seat3.md`](https://github.com/cshsgy/snapy/blob/fb43310d879c7b47a4e16687b4806fbcc9f89c62/figs/vic484/r454-round/seat3.md?plain=1) at cshsgy/snapy `fb43310d879c7b47a4e16687b4806fbcc9f89c62`. Each old text appears exactly once in its line. My final equations part is cited at jihenghu/snapy `b1ed5dbd1e7a465e1e15d34dc3fe1f4731fa7570`. This is a reading check; nothing was run for it.

## Required (five lines)

### L24

Old:

```text
WRF and FVM both do exactly that, and both do it by construction
```

New:

```text
WRF and FVM avoid the pair by construction
```

Reason: FVM's species flux is set before its implicit solve, so it does not carry the implicit mass flux; [L18](https://github.com/cshsgy/snapy/blob/fb43310d879c7b47a4e16687b4806fbcc9f89c62/figs/vic484/r454-round/seat3.md?plain=1#L18) of the same file says so (Kühnlein et al. 2019, Sec 2.1.2, eq. 10).

### L45

Old:

```text
so no option below changes factorisation cost
```

New:

```text
so A, A2, C, D and E do not change factorisation cost; B does
```

Reason: [L56](https://github.com/cshsgy/snapy/blob/fb43310d879c7b47a4e16687b4806fbcc9f89c62/figs/vic484/r454-round/seat3.md?plain=1#L56) already says that B changes the factorisation cost; this also covers optional point 13. (A3 is left out because I did not check its cost.)

### L47

Old:

```text
and renews its three approvals at the new head: ~2-3 SP
```

New:

```text
(~2-3 SP), and renews its three approvals at the new head (review work, not priced)
```

Reason: [L46](https://github.com/cshsgy/snapy/blob/fb43310d879c7b47a4e16687b4806fbcc9f89c62/figs/vic484/r454-round/seat3.md?plain=1#L46) and [L53](https://github.com/cshsgy/snapy/blob/fb43310d879c7b47a4e16687b4806fbcc9f89c62/figs/vic484/r454-round/seat3.md?plain=1#L53) put re-approvals outside the price.

### L64

Old:

```text
Whether #455's own correction behaves differently is untested
```

New:

```text
#455's correction acts only without gravity; its reviewers' results are in row A3
```

Reason: The option requires `grav1() == 0` ([#455 `implicit_hydro.cpp:28-43`](https://github.com/chengcli/snapy/blob/87728a7407cd13208ce37c7bf08054581dcb8bd6/src/implicit/implicit_hydro.cpp#L28-L43)), and [L55](https://github.com/cshsgy/snapy/blob/fb43310d879c7b47a4e16687b4806fbcc9f89c62/figs/vic484/r454-round/seat3.md?plain=1#L55) lists the reviewers' runs.

### L66 (replace the whole line)

Old:

```text
3. Moving contacts: up to 10 % larger temperature error with the key on in Xinyue's random search, closing under joint refinement but not dt-only (provisional); the -40 m/s case 9.83 K on vs 8.96 K off is unexplained; the 94 K error with tiny gravity has a tested source outside #454: the density reference of the gravity-balanced vertical reconstruction (Jiheng 1798227152: 94.3 K -> 9.87 K with it off; main 5c9370f0 shows 8.96 -> 94.4 K; the key makes no difference); turning the reference off brings back growth at rest (1.50 / 8.50 per 110 s step), so it is not a fix by itself; issue being opened by Jiheng; #455 changes the same reconstruction and is untested against it.
```

New:

```text
3. Moving contacts: up to 10 % larger temperature error with the key on in Xinyue's random search, closing under joint refinement but not dt-only (provisional); the -40 m/s case without gravity is 9.83 K on vs 8.96 K off, and most of the 9.83 K depends on the heat of the implicit part and the key (3.85 K when that heat is made consistent; the rest is untested); the 94 K error with tiny gravity has a tested source outside #454: the density reference of the gravity-balanced vertical reconstruction (Jiheng 1798227152: 94.3 K -> 9.87 K with it off; main 5c9370f0 shows 8.96 -> 94.4 K; the key makes no difference); turning the reference off brings back growth at rest (1.50 / 8.50 per 110 s step), so it is not a fix by itself; tracked in https://github.com/chengcli/snapy/issues/494; by reading, #455 at `87728a74` cannot change this error, because it acts only at zero gravity; it was not run on this case.
```

Reason: #455 acts only at zero gravity ([same lines](https://github.com/chengcli/snapy/blob/87728a7407cd13208ce37c7bf08054581dcb8bd6/src/implicit/implicit_hydro.cpp#L28-L43)), so it cannot change an error that needs gravity; the 3.85 K is in [my final part](https://github.com/jihenghu/snapy/blob/b1ed5dbd1e7a465e1e15d34dc3fe1f4731fa7570/notes/454-equations-final.md), section 9, and the error is tracked in [#494](https://github.com/chengcli/snapy/issues/494). This includes the L66 part of optional point 21.

## Optional

Point 13 (L45) is already in the required L45 text, and the L66 part of point 21 is in the required L66 text.

### Point 10, L25

Old:

```text
(energy transformation must follow the species processes)
```

New:

```text
(energy transformation must follow the species processes; written about phase changes, used here by analogy)
```

Reason: Gross et al. write this about phase changes (Sec 8.1), not about vertical transport.

### Point 10, L25

Old:

```text
So Jiheng's two after-the-solve
```

New:

```text
Jiheng's two after-the-solve
```

Reason: The failures are test results and do not follow from the papers.

### Point 12, L35

Old:

```text
nothing on heat or stability
```

New:

```text
this test says nothing on heat or stability
```

Reason: Heat and stability were tested separately; see L54.

### Point 17, L54

Old:

```text
or stability: at 0.80/0.05 at rest
```

New:

```text
or stability: 'both' is slightly better at 0.90/0.05, 110 s (from 2.57-2.61 down to 2.46-2.47), but at 0.80/0.05 at rest
```

Reason: [My final part](https://github.com/jihenghu/snapy/blob/b1ed5dbd1e7a465e1e15d34dc3fe1f4731fa7570/notes/454-equations-final.md), section 8.

### Point 17, L54

Old:

```text
so no clamp acted and the clamp-active case is still unmeasured
```

New:

```text
so no clamp acted, and first solve only against both solves is still unmeasured when a clamp acts
```

Reason: [Linfeng's case C](https://github.com/chengcli/snapy/pull/454#issuecomment-8057318588) already covers key on against key off with a limit acting, though not at the same step size. This is an extra point, not part of 17.

### Point 18, L56

Old:

```text
So B is a redesign of the vertical step
```

New:

```text
In my judgement B is a redesign of the vertical step
```

Reason: This is a judgement; no test shows it.

### Point 18, L56

Old:

```text
second solve inherits it automatically
```

New:

```text
the second solve would also have to use the net flux in total(1)
```

Reason: Inference from [`implicit_hydro.cpp:694-713`](https://github.com/chengcli/snapy/blob/b495250d46ffa780a8ea830daa4243a84991971e/src/implicit/implicit_hydro.cpp#L694-L713) at `b495250d`; not tested.

### Point 19, L57

Old:

```text
the zero-net exchange is NOT removed by FCT (it is bounded, not cancelled) -> does not meet the unsplit target of section 4
```

New:

```text
whether FCT removes the zero-net exchange is untested (it depends on the low-order flux chosen), so whether C meets the unsplit target of section 4 is open
```

Reason: Nobody has run option C. The second half of the sentence has to change with the first.

### Point 20, L65

Old:

```text
no heat gain by Jiheng's rule
```

New:

```text
no consistent heat gain
```

Reason: Matches L54.

### Point 21, L67

Old:

```text
no measurement yet of how the arms compare when the #488 clamp acts (meters were zero in all of Jiheng's both-solves runs)
```

New:

```text
no measurement yet of how first solve only and both solves compare when the #488 clamp acts (no clamp acted in Jiheng's 150, 200 and 250 s contact runs)
```

Reason: [My final part](https://github.com/jihenghu/snapy/blob/b1ed5dbd1e7a465e1e15d34dc3fe1f4731fa7570/notes/454-equations-final.md), section 8: `dry_clamp_step` was 0 and `clamp_residual` at most 9.8e-16.
