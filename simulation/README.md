# Simulations

Summary of the airflow and temperature study and of the power supply shelf calculation. All results are approximations used to choose between design variants.

## Method

- OpenFOAM, `buoyantBoussinesqSimpleFoam`, k-epsilon turbulence model, steady state, 22 °C ambient.
- Simplified box geometry. Adiabatic walls, no radiation; hoses, cables, screws and brackets are left out. The geometry predates some later changes to the models.
- Assumed heat sources, 813 W in total: GPU 320 W, CPU 253 W, power supply losses 60 W, the rest for board, drives, switch, mini PC, Raspberry Pi, screen and adapters.
- Fan curves are partly assumed.
- CPU, GPU and HDD temperatures are estimates: simulated air temperature plus an assumed thermal resistance. "Inside" is the mean air temperature.

## How far to trust the numbers

- Differences between variants: about **±2 °C** for CPU, GPU and mean air, **±5 °C** for drives and stagnant spots (latest runs). The first runs were rougher: about ±3 °C and ±7 °C.
- Absolute values are worse than that. A finer 8 mm mesh, tried only on version A, made the GPU about **10 °C warmer** than the 10 mm mesh used for the tables, and the CPU about 3 °C warmer.
- At a 28 °C room temperature, add about 6 °C.

## Third fan position

| Variant | CPU | GPU | HDD | Inside |
|---|---|---|---|---|
| A: no third fan | 88 | 70 | 49 | 38.1 |
| **A: 140 mm behind the drive cage (in the model)** | 88 | 69 | 39 | 35.5 |
| A: 92 mm behind the drive cage | 88 | 69 | 41 | 35.8 |
| B: no third fan | 92 | 69 | 54 | 37.6 |
| B: 140 mm behind the drive cage | 92 | 70 | 49 | 36.1 |
| **B: left wall, exhaust (in the model)** | 91 | 69 | 47 | 34.8 |

- No third fan position changes CPU or GPU temperature noticeably; both have their own fans. The gain is for the drives and the inside air.
- In version B the advantage of the left wall over the position behind the cage is only 1 to 2 °C, within the uncertainty.

## Other findings

- Version A, closing the whole back except the radiator and power supply openings: CPU +13 °C, GPU +5 °C, inside +8 °C. A mesh with about 40 % open area costs much less (CPU about +1 °C, inside +3 °C).
- Version A: without a power limit (320 W) the CPU reaches about 104 °C in the model, so it should be limited to 253 W or less.
- Version A: running only one fan on the radiator gives a CPU temperature of about 100 °C.

## Power supply shelf (printed ABS)

Estimated long-term sag, with assumed adapter masses that have not been weighed:

- Version A, 10 mm plate with two side walls: about 1.1 mm. Not recalculated after later cut-outs and after moving the adapters.
- Version B, 6 mm plate: about 0.3 to 0.7 mm, depending on how stiff the supports are.

## Pictures

Plot titles and variant names are in Polish (`CPU (szac.)` = CPU estimate, `srednia powietrza w srodku` = mean inside air, `bok` = side view, `od przodu` = front view, `z gory` = top view).

### Version A, first series of variants

`baza` is the baseline without a third fan.

![Version A variant comparison](images/a_variant_comparison.jpg)

![Version A baseline, 3D streamlines](images/a_streamlines_baseline.jpg)

### Version A, 140 mm fan behind the drive cage

![Version A cross sections](images/a_fan_behind_drives.jpg)

### Version B, third fan positions

`bokL_wyw` = left wall exhaust, `hdd140` = behind the cage, `brak` = no third fan, `bezK` = without the lower grille in the left panel.

![Version B comparison](images/b_third_fan_comparison.jpg)

![Version B cross sections, left wall exhaust](images/b_left_wall_exhaust.jpg)
