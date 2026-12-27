# HomeLab Rack

A compact 2020 aluminium profile rack that holds a desktop PC, six drive bays, a network switch, a mini PC and a Raspberry Pi 5 in one enclosure, for anyone who wants a whole home lab in one box.

![License](https://img.shields.io/badge/license-MIT%20%2B%20CC%20BY%204.0-informational) ![CAD](https://img.shields.io/badge/CAD-Autodesk%20Fusion-orange) ![Simulation](https://img.shields.io/badge/simulation-OpenFOAM-blue) ![Status](https://img.shields.io/badge/status-design%2C%20not%20built-yellow)

<img src="docs/assets/b-hero.jpg" alt="Render of HomeLab Rack version B: labelled front with switch, Raspberry Pi, mini PC, six drive bays, screen and computer ports" width="700">

This is a design project: CAD models, renders, drawings, parts lists and simulations. **Nothing has been printed, cut or measured on real parts yet.**

## Key features

- **Narrow footprint.** The frame is 352 x 420 mm and 525 mm high (without feet), 77.6 l against 117 l for the wide variant.
- **One labelled front.** Switch ports, Raspberry Pi, mini PC, six drive bays, GPU, network card and motherboard ports face the same side.
- **Built from simple parts.** 2020 profile with one 2040 post, a 3 mm aluminium bottom plate, smoked PMMA side and top panels and ABS printed holders.
- **Front screen.** A 7" touch screen sits next to the drives. It is mounted upside down, so the picture has to be rotated in the operating system.
- **Modelled cabling.** 36 cables are routed in the model, about 20.2 m in total, with a length listed for each.
- **Third fan chosen by simulation.** A 140 mm fan on the left side panel gave the lowest mean air temperature of the positions tried (about 35 °C at 22 °C room). The gain over a fan behind the drive cage is only 1-2 °C, within the uncertainty, and the simulation used [earlier geometry](simulation/README.md).

## Gallery

| | |
|---|---|
| ![Front view of version B](docs/assets/b-front.jpg) | ![Side view of version B](docs/assets/b-side.jpg) |
| ![Rear view of version B from an angle](docs/assets/b-rear.jpg) | ![Back panel of version B with radiator fans and network couplers](docs/assets/b-back.jpg) |
| ![Close-up of the computer and network ports](docs/assets/b-detail-ports.jpg) | ![Close-up of the front screen](docs/assets/b-detail-screen.jpg) |
| ![Close-up of the internal lighting](docs/assets/b-detail-rgb.jpg) | |

## Components

| Subsystem | Planned hardware |
|---|---|
| Computer | ASUS TUF H670-Pro WiFi D4, Intel i9-14900K, Gigabyte RTX 3080 |
| Power | be quiet! Straight Power 11 1000 W, 19" power strip |
| Cooling | be quiet! Pure Loop 2 FX 280 radiator at the rear, one extra 140 mm fan |
| Network | TP-Link Omada ES210XPP-M2 switch, dual SFP+ network card, RJ45 couplers at the rear |
| Servers | GMKtec M5 Ultra mini PC, Raspberry Pi 5 |
| Storage | six 3.5" bays (the shopping list counts four drives) |
| Screen | 7" touch display |
| Structure | 6685 mm of aluminium profile, 310.5 x 378 x 3 mm bottom plate, about 2.8 kg of ABS (estimate without a slicer) |

## Variants

Version B is the main design. A and C hold the same hardware in other layouts.

| | A | **B** | C |
|---|---|---|---|
| Layout | wide | **narrow** | narrow and low, in layers |
| Frame width x depth | 485.5 x 420 mm | **352 x 420 mm** | 352 x 420 mm |
| Height without feet | 575 mm | **525 mm** | 485.5 mm |
| Volume | 117 l | **77.6 l** | 71.8 l |
| Thermal simulation | yes | **yes** | no |

| Version A | Version C |
|---|---|
| ![Render of the wide version A](docs/assets/a-hero.jpg) | ![Render of the low version C](docs/assets/c-hero.jpg) |

More pictures and figures: [variants](docs/variants.md).

## Using the files

- **View or edit the model:** open `models/HomeLab_rack_B_v2.f3d` in Autodesk Fusion, or unpack [`models/step/HomeLab_rack_B_step.zip`](models/step/HomeLab_rack_B_step.zip) for other CAD programs.
- **Make parts:** [`drawings/B/drawings_B_v2_A4.pdf`](drawings/B/drawings_B_v2_A4.pdf) (print at 100%), 1:1 DXF files in `drawings/B/dxf` and a CSV cut list. The drawings are stamped "DO NOT CUT": read [before you build](docs/before-you-build.md) first.
- **Buy parts:** [`shopping-lists/BOM_B_v2.xlsx`](shopping-lists/BOM_B_v2.xlsx) has quantities, a cut plan and cable lengths. Prices are unverified estimates in PLN and some items have none.
- **Run the simulations:** see [simulation](simulation/README.md).

## Repository structure

```
homelab-rack/
├── docs/            # pictures, variants, known issues, build notes
├── drawings/        # PDF drawings, DXF and cut lists for A, B, C
├── models/          # Fusion archives; step/ holds zipped STEP exports
├── shopping-lists/  # spreadsheets for A, B, C
└── simulation/      # OpenFOAM case generator, shelf calculation, reports
```

Open points in the models are listed in [known issues](docs/known-issues.md).

## My role

Requirements, component selection, layout decisions and design reviews.

## License

Code is under the MIT License. Models, drawings, renders and documents are under CC BY 4.0. See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md).

## Author

**Radosław Wójcik**, [GitHub](https://github.com/Radek-Wojcik)
