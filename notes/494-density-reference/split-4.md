# Split column, key off (today) and on (R), one process unless stated

| Case | Density | Split | max dT, K | max dw, m/s | max drho/rho |
|---|---|---|---|---|---|
| 200/500 K jump, -80 m/s, 80 steps | today | 2 blocks | 0 | 0 | 0 |
| 200/500 K jump, -80 m/s, 80 steps | today | 4 blocks | 0 | 0 | 0 |
| 200/500 K jump, -80 m/s, 80 steps | R | 2 blocks | 0 | 0 | 0 |
| 200/500 K jump, -80 m/s, 80 steps | R | 4 blocks | 0 | 0 | 0 |
| 200/500 K jump, -80 m/s, 80 steps | R | 2 processes | 0 | 0 | 0 |
| 0.95/0.05 contact at rest, 640 steps | today | 2 blocks | 0 | 0 | 0 |
| 0.95/0.05 contact at rest, 640 steps | today | 4 blocks | 2.9e-11 | 8.39e-11 | 1.47e-13 |
| 0.95/0.05 contact at rest, 640 steps | R | 2 blocks | 0 | 0 | 0 |
| 0.95/0.05 contact at rest, 640 steps | R | 4 blocks | 0 | 0 | 0 |
| 0.95/0.05 contact at rest, 640 steps | R | 2 processes | 0 | 0 | 0 |
| smooth 200 to 500 K, stretched, -80 m/s, 80 steps | today | 2 blocks | 0 | 0 | 0 |
| smooth 200 to 500 K, stretched, -80 m/s, 80 steps | today | 4 blocks | 2.84e-13 | 2.13e-13 | 4.14e-16 |
| smooth 200 to 500 K, stretched, -80 m/s, 80 steps | R | 2 blocks | 0 | 0 | 0 |
| smooth 200 to 500 K, stretched, -80 m/s, 80 steps | R | 4 blocks | 7.96e-13 | 7.53e-13 | 1.94e-15 |

above 1e-9 K or 1e-9 m/s: 0
