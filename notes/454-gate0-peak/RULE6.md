# Rule for the peak-in-time errors of the gate 0 smooth-profile cases

Saved before any run of this job. **Written after the gate 0 results were known:** the last-step ratios against today's solve (largest 0.6603 with the #454 key off, 1.0342 with it on) and the misses under RULE5.md. This rule does not change that result: gate 0 stays "not passed" under RULE5.md (SHA-256 e6c8be0628159c2a3530ec1cc3b4704fca619267c217d5b6c51482e106ab0ff2).

- **Cases:** as RULE5.md, base step only: profiles P1 and P2; winds -40, -0.1 and -0.005 m/s; 48, 96, 192, 384 and 768 cells on 96 km. 30 cases, each with three schemes: A with the closure at gate 0; today's solve, key off; today's solve, key on. 90 runs. Per key setting 30 cases x 3 quantities = 90 ratios.
- **Code:** scripts and model of jihenghu/snapy 976f10af5bddff72af72983d7ad758aa8bd7b9d0. A's explicit stage at cshsgy/snapy bede14e9930a65ac6919b5128e00b9555191436a with recording buffers; today with key off at bede14e9 without them; today with key on at 27ee739dab9da0d711c320705b80c9af6f6faf0b without diagnostics. CPU, FP64, one thread per run.
- **Error at a step:** mean absolute difference over |z - 48 km| <= 32 km from the exact profile at that step's time (start profile moved by V t, point values at cell centres), for density, vapour fraction and temperature separately.
- **Peak:** the largest of these errors over steps 1 to the last. The start is not counted. Taken separately for A and for today, so the two peaks may be at different steps.
- **Peak ratio:** peak of A / peak of today's solve.
- **Limit (scored):** peak ratio <= 1.1 for all 90 ratios with the key off, and for all 90 with the key on. The two settings are judged separately. A ratio passes regardless if A's peak is below the RULE5.md floors (1e-12 kg/m3, 1e-12 vapour fraction, 1e-9 K).
- **Second check:** the last-step ratio, same limit.
- **Reported, not scored:** the same ratios with the largest error over cells in the window in place of the mean.
- **Round-off flag:** a ratio is flagged when both errors are below the floors.
- **Recording must not change the solution:** each final state is compared bit for bit with the saved one of the gate 0 job; any difference is given.
- **Build check:** today, key off, closure off, at 27ee739d against bede14e9: the worst case (P1, -0.005 m/s, 48 cells) and at least two others, every step, bit for bit.
