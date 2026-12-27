# Thermal simulation, round B: version B (2026-12-25)

**Status:** B0-B7 solved. The results are **comparative**, not a temperature forecast. Method and assumptions as in [round A](round-a.md).
B1-B5 are variants of layout and fan speed; B6 and B7 were added after it turned out that the drives are the problem.

The third fan position chosen here (B7) was revised in [round 2](round-2.md): the model has the fan on the left side panel.

## Decision after this round

1. **Model B in the 352 mm frame with the B7 layout:** no side fan on the GPU, one Light Wings 140 behind the drive cage instead, blowing to the rear.
   - Position: x 20-160, y 230-255, z 200-340. Checked on the simplified solids: 0 collisions. **Not checked** against hose routes and screws.
   - Mounting e.g. to the two middle width beams (y 200-220 and 285-305, z 320-340).
   - Three fans, exactly one 3-pack (if the radiator gets Light Wings from the pack).
2. **If the drives must be as cool as possible:** B5 (370 mm frame, third fan as a rear exhaust), drives about 45 °C against about 49 °C in B7. A gain of about 4 °C is within the uncertainty, so **the frame should not be widened**.
3. B6 (side and behind the cage, 4 fans) gives nothing significant over B7.

## Findings

- **B is not worse than A for the GPU and the radiator.** GPU inlet 28-29 °C (A: 30), radiator inlet 37 °C (A: 33, so +4). The limit set before the study (at most +5 °C) is met.
- **The drives are the weak point:** B1 about 56 °C at 22 °C room temperature (A: about 50). B7: 49, the same as A. The target set before the study (about 45 °C at 25 °C room) is not met by any variant in this model, A included; it has to be checked by reading SMART data after the build.
- **The side fan (B0 against B1) hardly changes the GPU** (about 1 °C). It lowers the temperature at the power adapters on top (64 to 51 °C).
- **B3 (radiator as intake) is rejected:** CPU about 13 °C cooler, but drives about 80 °C and warmer inside.
- **B2 (middle of the rear blanked) costs little:** CPU and GPU +1-2 °C. It can be blanked against dust.
- **Fan speed:** 50% raises the CPU to about 101 °C (not enough at 253 W), 100% lowers it by about 4 °C against 80%.

## Results [°C], 22 °C ambient

`*` = estimate from air temperature and an assumed thermal resistance, the other columns are air at the component.
`baseline` is version A from round A.

| Variant | GPU* | CPU* | HDD* | GPU inlet | radiator inlet | mean inside | PSU outlet | SFP+ | switch | power adapters | mini PC | RPi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `baseline` | 71 | 89 | 50 | 30 | 33 | 38 | 30 | 35 | 52 | 45 | 38 | 41 |
| `B0` | 69 | 92 | 54 | 29 | 37 | 38 | 38 | 31 | 45 | 64 | 47 | 54 |
| `B1` | 69 | 92 | 56 | 28 | 37 | 37 | 37 | 30 | 45 | 51 | 45 | 52 |
| `B2` | 70 | 94 | 49 | 30 | 38 | 38 | 40 | 30 | 44 | 54 | 45 | 50 |
| `B3` | 72 | 79 | 80 | 32 | 23 | 43 | 42 | 33 | 53 | 60 | 50 | 58 |
| `B4_50` | 69 | 101 | 60 | 29 | 40 | 40 | 38 | 31 | 48 | 58 | 52 | 60 |
| `B4_100` | 68 | 88 | 53 | 28 | 34 | 35 | 37 | 31 | 39 | 44 | 40 | 46 |
| `B5` | 69 | 93 | 45 | 29 | 38 | 36 | 41 | 28 | 42 | 54 | 42 | 45 |
| `B6` | 69 | 92 | 50 | 28 | 36 | 35 | 38 | 30 | 41 | 50 | 41 | 48 |
| `B7` | 70 | 93 | 49 | 29 | 37 | 36 | 39 | 31 | 42 | 54 | 42 | 48 |

| Variant | What it is |
|---|---|
| `B0` | no side fan |
| `B1` | as planned: radiator exhaust + side intake on the GPU |
| `B2` | B1 with the middle rear mesh blanked |
| `B3` | B1 with the radiator as intake |
| `B4_50`, `B4_100` | B1 with Light Wings fans at 50% and 100% |
| `B5` | 370 mm frame, third fan as rear exhaust |
| `B6` | B1 + one 140 behind the drive cage (4 fans) |
| `B7` | fan behind the drive cage instead of the side fan |

**Uncertainty:** about ±3 °C for air, about ±7 °C for places with weak flow (drives, RPi, power adapters, switch). Differences below that decide nothing.

## Pictures

![Comparison of the version B variants](../../docs/assets/sim-b-variant-comparison.jpg)

![Version B, variant B7, temperature sections with streamlines](../../docs/assets/sim-b-b7-sections.jpg)

## Limitations specific to B

- **Mesh:** the 8 mm check was done for A only. There the GPU, SFP+ and RPi areas came out 10-17 °C warmer than at 10 mm (details in [round A](round-a.md)). The same has to be expected for B, so the A-B comparison for the GPU is not certain.
- Averaged over iterations 900-1200. Drift of the means in the window about 2-7 K (worst at the RPi), in B3 up to 16 K at the drives.
- Raspberry Pi: its own fan (Active Cooler) is not in the model, it sits in still air under the switch. 48-60 °C of air is an overstated picture, but it shows that the tray needs openings.
- Radiator fittings and pump placed as planned, hoses are not in the mesh.
