# Thermal simulation, round 2: the third fan (2026-12-25)

## Recommendation

- **A: keep the 140 mm fan behind the drive cage** (as in the model). Drives -10 °C, inside air -2.6 °C. CPU and GPU unchanged. A 92 mm fan gives practically the same but saves nothing (the 140 is in the 3-pack). A side fan is rejected.
- **B: move the 140 mm fan to the left side behind the cage, as an exhaust.** Coolest interior, and it no longer blows towards the radiator. **The gain over the previous layout is small (1-2 °C) and within the uncertainty.** Without a cutout in the acrylic panel the previous layout is practically as good.
- **Lower grille of the left panel in B: not needed thermally.** Without it the changes are -3 to +2 °C, in both directions (CPU 0.5-2 °C warmer). A solid panel is possible.

## Results [°C], 22 °C ambient

CPU, GPU and HDD are estimates (simulated air + assumed thermal resistance). "Inside" is the mean air temperature.

| Variant | CPU | GPU | HDD | inside | Case name |
|---|---|---|---|---|---|
| A: no third fan | 88 | 70 | 49 | 38.1 | `A_none` |
| **A: 140 behind the cage (in the model)** | 88 | 69 | 39 | 35.5 | `A_hdd140` |
| A: 92 behind the cage | 88 | 69 | 41 | 35.8 | `A_hdd92` |
| A: right side, intake | 89 | 70 | 53 | 36.7 | `A_right` |
| A: left side, intake | 87 | 73 | 51 | 37.2 | `A_left` |
| B: no third fan | 92 | 69 | 54 | 37.6 | `B_none` |
| B: 140 behind the cage (previous layout) | 92 | 70 | 49 | 36.1 | `B_hdd140` |
| B: 92 behind the cage | 92 | 69 | 51 | 36.4 | `B_hdd92` |
| B: right side, intake | 92 | 69 | 56 | 36.9 | `B_right_in` |
| B: right side, exhaust | 94 | 72 | 47 | 38.3 | `B_right_out` |
| B: left side, intake | 90 | 72 | 57 | 38.6 | `B_left_in` |
| **B: left side, exhaust (in the model)** | 91 | 69 | 47 | 34.8 | `B_left_out` |
| B without grille: 140 behind the cage | 93 | 70 | 47 | 36.6 | `B_hdd140_nogrille` |
| B without grille: no third fan | 94 | 69 | 53 | 38.1 | `B_none_nogrille` |
| B without grille: left side, exhaust | 93 | 69 | 46 | 35.0 | `B_left_out_nogrille` |

- No third fan cools the CPU or GPU noticeably; both have their own fans. The gain is for the drives and the inside air.
- The fan behind the cage in B blows towards the radiator, but in the simulation it hardly hurts (inlet 36.7 against 36.8 without the fan).

## Pictures

![Version A, 140 mm fan behind the drive cage](../../docs/assets/sim-a-fan-behind-drives.jpg)

![Version B, third fan variants](../../docs/assets/sim-b-third-fan-comparison.jpg)

![Version B, left side exhaust](../../docs/assets/sim-b-left-wall-exhaust.jpg)

## How far to trust the numbers

- Comparisons: about ±2 °C for CPU, GPU and mean air, ±5 °C for drives and stagnant spots. Absolute values are worse.
- 10 mm mesh. No new 8 mm check (stopped, too slow). The earlier one for A: CPU +3 °C, GPU +10 °C.
- 1300 iterations, means over the last 600. Drift at the worst point: up to 3 K in B, up to 8 K in A, 18 K in `A_left` (at the Raspberry Pi). Energy balance: ±1% in B, -7 to -2% in A.
- Fans: 140 mm at 60% speed; the 92 mm is an assumed generic model at 80% (55 m³/h, 11 Pa).
- Left side in B: opening about 140 x 140 (y 205-345, z 175-315) with a grille about 50% open in the model; y 215-355 in the simulation. **Collisions with hoses and cables were not checked.**
- The geometry is the simplified solids of the earlier rounds, without the changes made in round 2 (profiles, rear panels, cable routes).

Scripts: [`round2/`](../round2/). The power adapter shelf calculated in the same round is in [shelf supports](shelf-supports.md).
