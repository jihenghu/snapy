## Why level 6 is so short in case C

**CPU only, at `ffd87671c867ca73f32f9374ab3e853e90835477`. Nothing was run on CUDA.** This is the text of [my comment on #489](https://github.com/chengcli/snapy/issues/489#issuecomment-8048131453); only this paragraph and the wording of the first link are new.

This is for case C of [the table in #489](https://github.com/chengcli/snapy/issues/489#issuecomment-8047896926): +300 Pa, 3500 s, lowest `scalar_r` -1.246 at level 6. I measured it at `ffd87671c867ca73f32f9374ab3e853e90835477` on CPU, in float64, with a local build that saves the limiter's and the cap's inputs. The numbers were not taken in float32, where the final value is the same to 2e-4.

**In short:** the tracer positivity limiter deliberately lets a cell overdraw when its dry gas overdraws too, and relies on the column solve to repay it. In stage 3 it lets level 6 overdraw because its neighbours have a high mixing ratio. Level 5 then cannot repay, because its own refill comes from level 4, which has almost no tracer.

### Level 6, term by term

Unit: the dry mass of level 6 at the start of the step. Positive means into the cell. For the solve, the requested amount is in brackets where the cap reduced it.

**Tracer**

| stage | at stage start | explicit, lower face | explicit, upper face | explicit, side faces | after explicit | solve, lower face | solve, upper face | after solve |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1.0010 | -0.9608 | -0.1915 | -0.0000 | -0.1513 | +0.8384 (0.9580) | +0.1780 | 0.8652 |
| 2 | 0.8652 | +0.0000 | +0.7410 | -0.0052 | 1.6010 | -1.2434 (-1.3480) | -0.3576 (-0.3819) | 0.0000 |
| 3 | 0.7508 | **-5.6197** | **-6.9012** | +0.0753 | **-11.6949** | +5.6648 (11.1190) | +3.9108 | **-2.1193** |

**Dry gas**

| stage | at stage start | explicit, lower face | explicit, upper face | explicit, side faces | after explicit | solve, lower face | solve, upper face | after solve |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1.0000 | -0.9590 | -0.1921 | -0.0000 | -0.1511 | +0.9571 | +0.1778 | 0.9838 |
| 2 | 0.9838 | +0.9080 | +0.7797 | -0.0058 | 2.6658 | -1.5327 | -0.4343 | 0.6987 |
| 3 | 0.9247 | **-8.0992** | **-7.4643** | +0.0752 | **-14.5635** | +11.3903 | +3.9724 | 0.7992 |

The side-face column is what remains of the saved explicit change after the two vertical faces. This deck has no tracer source, and the filter is off. After each stage the state is combined with the start of the step: weights 0 and 1, then 3/4 and 1/4, then 1/3 and 2/3. For stage 3 this gives tracer (1.0010 - 2 x 2.1193) / 3 over dry gas (1 + 2 x 0.7992) / 3, which is -1.246.

**Vertical Courant number** (explicit dry mass through the face in one step, divided by the dry mass of the cell it leaves, positive upward):

| stage | face below level 6 | face above level 6 | largest in the column |
|---|---:|---:|---:|
| 1 | -0.96 | +0.19 | 0.96 |
| 2 | +0.59 | -1.15 | 3.2 |
| 3 | **-8.8** | **+8.1** | **19.6**, below level 5 |

### What the numbers show

1. **The overdraft is allowed on purpose.** Without the relaxation, the limiter would cut the tracer leaving level 6 in stage 3 to a factor of 0.060. It uses 1.0 instead ([`flux_positivity.cpp:158-164`](https://github.com/chengcli/snapy/blob/ffd87671c867ca73f32f9374ab3e853e90835477/src/hydro/flux_positivity.cpp#L158-L164), [`:193-220`](https://github.com/chengcli/snapy/blob/ffd87671c867ca73f32f9374ab3e853e90835477/src/hydro/flux_positivity.cpp#L193-L220)). It does so when the dry gas overdraws and all neighbours have at least the cell's own mixing ratio ([`:82-90`](https://github.com/chengcli/snapy/blob/ffd87671c867ca73f32f9374ab3e853e90835477/src/hydro/flux_positivity.cpp#L82-L90)). Here the ratios are 0.81 in level 6, 0.98 in level 5 and 0.98 in level 7.
2. **Level 5 cannot repay.** Its dry gas also overdraws, to -27.0, and the solve refills it with +39.9 from level 4. That gas has a mixing ratio of 0.0009, so it brings only 0.036 of tracer. The solve then asks level 5 to send 11.12 of tracer up. With that 0.036 it holds 5.66, and it sends all of it.
3. **The check looks at mixing ratio, not at supply.** It does not see that level 5 has to pass on gas that arrives almost without tracer.

### Three tests of this

- **Relaxation off** (local change): no negative tracer in this step. It is not a cure, because a uniform tracer then ends between 0.07 and 5.57 times its value. With the relaxation on, it stays uniform to 5e-15.
- **Tracer pattern:** I ran all 256 high/low patterns of the 8 levels in this flow. 14 end below -1e-2 times the starting maximum. All 14 have levels 5, 6 and 7 high and level 4 low. Case C with level 4 also high ends with no negative tracer.
- **Step length:** at 3400 s the same tracer ends positive. Level 6 is then short by 5.55 and receives 5.67. The Courant numbers next to it in stage 3 are 4.8 and 3.7.

### Open

- Why the explicit mass flux grows from 0.96 to 19.6 cell masses within one step. The pulse is at rest at the start. A pressure-driven response that the explicit update cannot follow at this step length is my hypothesis; I have not tested it.
- Whether the check could use what a neighbour can really deliver after its own explicit update. I have not tried a change.
- Whether cases A and B have the same cause. I broke down case C only.
- CUDA was not run.
