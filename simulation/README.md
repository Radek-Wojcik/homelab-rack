# Simulations

Airflow and temperature study (OpenFOAM) and the calculation of the power adapter shelf. All results are approximations used to choose between design variants. They cover versions A and B on **earlier geometry** of the models; version C was not simulated.

| Report | Contents |
|---|---|
| [Round A](reports/round-a.md) | 18 variants of version A: rear panel, radiator position, extra fans, power limit |
| [Round B](reports/round-b.md) | variants B0-B7 of version B |
| [Round 2](reports/round-2.md) | position of the third fan in A and B |
| [Shelf supports](reports/shelf-supports.md) | deflection of the printed power adapter shelf |

## Method

- OpenFOAM 2606, `buoyantBoussinesqSimpleFoam`, k-epsilon turbulence model, steady state, 22 °C ambient, 10 mm cells.
- Simplified box geometry. Adiabatic walls, no radiation; hoses, cables, screws and brackets are left out.
- Assumed heat sources, 813 W in total: GPU 320 W, CPU 253 W, power supply losses 60 W, the rest for board, drives, switch, mini PC, Raspberry Pi, screen and adapters.
- Fans are momentum sources with a partly assumed pressure-flow curve ([`src/rackFan`](src/rackFan/rackFan.C)).
- CPU, GPU and HDD temperatures are estimates: simulated air temperature plus an assumed thermal resistance.

## How far to trust the numbers

- Differences between variants: about **±2 °C** for CPU, GPU and mean air, **±5 °C** for drives and stagnant spots (round 2). The first rounds were rougher: about ±3 °C and ±7 °C.
- Absolute values are worse than that. A finer 8 mm mesh, tried only on version A, made the GPU about **10 °C warmer** and the CPU about 3 °C warmer.

## Third fan position

| Variant | CPU | GPU | HDD | Inside |
|---|---|---|---|---|
| A: no third fan | 88 | 70 | 49 | 38.1 |
| **A: 140 mm behind the drive cage (in the model)** | 88 | 69 | 39 | 35.5 |
| B: no third fan | 92 | 69 | 54 | 37.6 |
| B: 140 mm behind the drive cage | 92 | 70 | 49 | 36.1 |
| **B: left side, exhaust (in the model)** | 91 | 69 | 47 | 34.8 |

## Files

| File | Purpose |
|---|---|
| `layout_a.py`, `layout_b.py` | geometry, powers, fans, variants |
| `rackcfd.py` | mesh and OpenFOAM case generator |
| `src/rackFan/` | small OpenFOAM module: fan with a pressure-flow curve |
| `run.sh`, `sync.sh`, `run_cases.sh`, `continue_cases.sh` | run and continue cases |
| `round2/` | round 2 variants and runner |
| `post.py`, `table.py`, `streamlines.py` | results, tables and pictures |
| `shelf/shelf.py`, `shelf/shelf_v2.py` | shelf calculation (finite elements, numpy) |

## Running

Needs Linux (or WSL) with OpenFOAM 2606 (openfoam.com packages; the path to its `bashrc` is set at the top of the scripts), Python 3 with NumPy and Matplotlib, and ParaView for the 3D picture. Work files go to `~/rack`; set `RACK_WORK` to change that.

```bash
bash run.sh "baseline fan_hdd" 10 1400 1 8               # version A
LAYOUT=layout_b bash run.sh "B1 B7" 10 1200              # version B
bash continue_cases.sh 2400 1900 baseline                # more iterations
(cd ~/rack/src && python3 post.py ../cases ../results baseline fan_hdd)

bash round2/run_round2.sh "round2_b:B_none:10: round2_b:B_left_out:10:" 1300
python3 shelf/shelf_v2.py
```

One case on one core takes about an hour; eight in parallel about 1-1.5 h.
