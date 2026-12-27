# Thermal simulation, round A: version A (2026-12-25)

**The results are comparative.** Simplified solids, assumed power and a single turbulence model. They are good for choosing between variants, not for predicting temperatures after the rack is built.

## Recommendations for the model

1. **Add one Light Wings 140 behind the drive cage, blowing to the rear.** The best single addition: drives about 39 °C instead of 50 °C, CPU and GPU unchanged.
   - Position in the simulation: x 50-190, y 190-215, z 240-380, mounted on the rear side of the cage. Check collisions and the SATA cable path in CAD (they may need y 195-220).
2. **Rear panel: mesh or perforated sheet, not solid.** The radiator and power supply openings stay open.
   - A mesh with about 40% open area costs little (CPU +1 °C, inside air +3 °C).
   - Closing the whole lower part: CPU +6 °C, GPU +3 °C. Closing everything: CPU +13 °C, GPU +5 °C, inside +8 °C. **Do not do it.**
3. **Leave the radiator where it is.** No other position gains enough to justify the rework.
4. **Set a CPU power limit of 253 W or lower.** Without a limit (320 W) the CPU reaches about 104 °C, so it throttles. At 200 W it would be about 77 °C (calculated from the baseline).
5. **Do not reduce the number of radiator fans** (with one fan: CPU about 100 °C). 80% speed is enough; 100% gains only 1-2 °C.
6. **Optional: two 140 mm exhaust fans under the top panel** (`mesh_fan_top`): coolest interior (33 °C against 38 °C), CPU -4 °C, drives -11 °C. It needs a grille in the top acrylic panel, which conflicts with mounting something on top later, and lets dust in. Extra fans on the right or left side gain nothing.
7. Points 1 and 2 together (`mesh_fan_hdd`): CPU 88 °C, GPU 70 °C, HDD 41 °C, the same as the baseline, with less dust and cooler drives.

A 3-pack of fans is enough: if the radiator keeps the stock AIO fans, three are free (one behind the drives, two optional on top).

## Results [°C], 22 °C ambient

`*` = estimate from air temperature and an assumed thermal resistance. The other columns are mean air temperatures at the component. At 28 °C room temperature add about 6 °C to everything.

| Variant | GPU* | CPU* | HDD* | GPU inlet | radiator inlet | mean inside | PSU outlet | SFP+ | switch | power adapters | mini PC | RPi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `baseline` | 71 | 89 | 50 | 30 | 33 | 38 | 30 | 35 | 52 | 45 | 38 | 41 |
| `no_power_limit` | 70 | 104 | 49 | 30 | 33 | 38 | 30 | 34 | 52 | 45 | 38 | 40 |
| `fans_100` | 69 | 87 | 47 | 29 | 33 | 38 | 29 | 34 | 51 | 45 | 38 | 40 |
| `fans_50` | 71 | 93 | 55 | 30 | 32 | 39 | 30 | 35 | 56 | 46 | 39 | 42 |
| `one_rad_fan` | 71 | 100 | 56 | 30 | 37 | 40 | 29 | 34 | 58 | 48 | 40 | 45 |
| `rear_closed_low` | 74 | 95 | 48 | 34 | 39 | 41 | 29 | 35 | 56 | 50 | 40 | 42 |
| `rear_closed_max` | 76 | 102 | 54 | 35 | 46 | 46 | 29 | 35 | 57 | 52 | 41 | 45 |
| `rear_mesh` | 71 | 90 | 56 | 30 | 35 | 41 | 31 | 35 | 54 | 48 | 40 | 43 |
| `rad_vertical` | 69 | 92 | 54 | 29 | 36 | 38 | 29 | 33 | 53 | 43 | 39 | 41 |
| `rad_side_out` | 71 | 90 | 49 | 31 | 34 | 34 | 30 | 36 | 41 | 40 | 41 | 48 |
| `rad_side_in` | 71 | 79 | 53 | 30 | 23 | 37 | 30 | 34 | 50 | 50 | 39 | 51 |
| `rad_top` | 69 | 92 | 50 | 29 | 37 | 33 | 30 | 34 | 47 | 37 | 35 | 39 |
| `fan_side_gpu` | 70 | 89 | 52 | 30 | 34 | 37 | 29 | 34 | 51 | 46 | 36 | 51 |
| `fan_top` | 69 | 85 | 45 | 29 | 29 | 33 | 28 | 34 | 40 | 37 | 36 | 42 |
| `fan_left` | 72 | 86 | 50 | 32 | 30 | 37 | 29 | 38 | 47 | 43 | 38 | 43 |
| `fan_hdd` | 69 | 88 | 39 | 29 | 32 | 36 | 28 | 34 | 55 | 44 | 35 | 38 |
| `mesh_fan_hdd` | 70 | 88 | 41 | 29 | 32 | 37 | 29 | 34 | 53 | 44 | 37 | 40 |
| `mesh_fan_top` | 69 | 85 | 39 | 29 | 30 | 33 | 28 | 34 | 43 | 40 | 36 | 37 |

| Variant | What it is |
|---|---|
| `baseline` | layout at the time: rear open, radiator horizontal at the rear, CPU 253 W, radiator fans at 80% |
| `no_power_limit` | CPU 320 W |
| `fans_100`, `fans_50` | radiator fans at 100% and 50% |
| `one_rad_fan` | one fan on the radiator |
| `rear_closed_low`, `rear_closed_max`, `rear_mesh` | rear panel: solid lower part; solid everything except radiator and PSU; the same with mesh |
| `rad_vertical` | radiator vertical at the rear |
| `rad_side_out`, `rad_side_in` | radiator on the right side next to the GPU, exhaust or intake |
| `rad_top` | radiator under the top panel |
| `fan_side_gpu`, `fan_top`, `fan_left`, `fan_hdd` | extra fans: right side, two on top, left side, behind the drives (60% speed) |
| `mesh_fan_hdd`, `mesh_fan_top` | mesh rear panel + fan behind the drives / two on top |

**Radiator positions:** side with intake gives CPU -10 °C, but needs a cutout in the right acrylic panel and a new mount, and the 400 mm hoses were not checked for that position. Top: the 400 mm hoses do not reach.

## Pictures

![Comparison of the version A variants](../../docs/assets/sim-a-variant-comparison.jpg)

![Version A baseline, 3D streamlines](../../docs/assets/sim-a-streamlines-baseline.jpg)

## How far to trust the numbers

- **Energy balance** (heat carried by the air through a surface around the rack against 813 W of sources): -9% to +2% in A, about ±2% in B. The value on the domain boundary itself is meaningless because the flow oscillates there.
- **Convergence:** baseline and rear panel variants 2400 iterations, the rest 1400. Drift of the means inside the averaging window is usually 3-8 °C at the worst point, up to 12-16 °C in `fan_left`, `fan_side_gpu` and `rad_side_in` (places with weak flow: RPi, power adapters, drives).
- **Mesh (important):** the baseline was also solved with 8 mm cells (459 thousand instead of 264 thousand):

| | GPU inlet | GPU* | SFP+ | RPi | mean inside | radiator inlet | CPU* | HDD* |
|---|---|---|---|---|---|---|---|---|
| 10 mm | 30 | 71 | 35 | 41 | 38 | 33 | 89 | 50 |
| 8 mm | 40 | 81 | 52 | 58 | 43 | 36 | 92 | 50 |

  The GPU area, the SFP+ card and the Raspberry Pi depend on the mesh by as much as 10-17 °C. **The GPU may really be about 10 °C warmer than the table shows**, and GPU differences between variants below about 5 °C should not be taken seriously. The ranking of variants was checked on the 10 mm mesh only.
- Take the uncertainty of **comparisons** as about ±3 °C for CPU and mean air, ±7 °C for drives and stagnant spots.

## Assumptions

### Heat sources (813 W at CPU 253 W)

| Component | W | Note |
|---|---|---|
| GPU RTX 3080 | 320 | into the card heatsink, 3 own fans |
| i9-14900K | 253 (320 without limit) | released in the radiator |
| Board, VRM, RAM, NVMe | 45 | |
| SFP+ card | 10 | |
| Power supply (losses) | 60 | about 92% efficiency at about 650 W |
| 4 x HDD | 28 | |
| Switch / mini PC / RPi 5 / screen | 20 / 40 / 10 / 5 | |
| Switch, mini PC, RPi power adapters | 15 / 5 / 2 | |

### Fans and grilles

- **be quiet! Light Wings 140 PWM High-Speed:** 2200 rpm, 121.8 m³/h, 2.3 mm H₂O ([manufacturer](https://www.bequiet.com/en-row/products/light-wings-140mm-pwm-high-speed)). The P-Q curve is not published, a parabola was assumed. Radiator 80%, extra fans 60% (affinity laws). In the baseline 163 m³/h goes through the radiator.
- GPU (3 x about 90 mm), power supply and mini PC: assumed curves.
- Side grilles about 50% open (K = 4). Front slots: drive doors almost closed (K = 80), brush strips K = 25, next to the PCIe brackets K = 15.
- Radiator: about 20 Pa at 1.9 m/s.

### Component temperatures (models, not simulation)

- CPU = coolant + 0.17 K/W; coolant from the air flow and inlet temperature (radiator UA = 28 W/K at 0.055 m³/s).
- GPU = inlet + 0.14 K/W; HDD = surrounding air + 1 K/W.

### Geometry and solver

- OpenFOAM 2606, `buoyantBoussinesqSimpleFoam`, k-epsilon, steady state, 22 °C ambient, rack on a desk on 20 mm feet.
- Solids built from the layout plan in code (not exported from CAD). Adiabatic walls, no radiation. Hoses, cables, screws and brackets left out.
- The beam under the drive cage is included (assumed position), its effect was not studied. The top acrylic panel sits on the frame, not recessed.

How to run: see [the simulation folder](../README.md).
