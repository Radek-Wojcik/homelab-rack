# HomeLab Rack

A compact 2020 aluminium profile rack that holds a desktop PC, six drive bays, a network switch, a mini PC and a Raspberry Pi 5 in one enclosure.

![HomeLab Rack, version A](renders/A/A_hero.jpg)

This is a design project: CAD models, renders, drawings, parts lists and simulations. **Nothing has been printed, cut or measured on real parts yet.**

## Three versions

All three versions use a printed front with labelled bays, smoked PMMA side and top panels, a 3 mm aluminium bottom plate and 3D-printed (ABS) holders.

| | Version A | Version B | Version C |
|---|---|---|---|
| Layout | Wide | Narrow | Narrow and low, in layers |
| Frame, width x depth (without panels) | about 485 x 420 mm | about 352 x 420 mm | about 352 x 420 mm |
| Vertical posts (without feet) | 572 mm | 522 mm | 482.5 mm |
| Volume of the frame (without feet) | 117.2 l | 77.6 l | 71.8 l (352 x 420 x 485.5 mm) |
| Internal cabling, total route length | about 20.7 m | about 20.2 m | about 18.3 m |
| Aluminium profile, net length | 6861 mm (15 pieces, 2020) | 6685 mm (16 pieces of 2020 and one 2040 post) | 6488 mm (16 pieces of 2020 and one 2040 post) |
| Bottom plate | 444 x 378 x 3 mm | 310.5 x 378 x 3 mm | 310.5 x 378 x 3 mm |
| M3 heat-set inserts in the model | 137 | 80 | 79 |
| M5 x 8 button head screws in the model | 138 | 121 | 114 |
| M5 slot nuts in the model | 143 | 129 | 119 |
| ABS filament, rough estimate without a slicer | about 4.6 kg | about 2.8 kg | about 2.8 kg |
| Third 140 mm fan | behind the drive cage | on the left side panel | on the left side panel |
| Simulated CPU / GPU / HDD at 22 °C room (estimates) | 88 / 69 / 39 °C | see the note below | not simulated |

For version B the simulation gave 91 / 69 / 47 °C (CPU / GPU / HDD) with the fan on the left wall as an exhaust. These numbers are good for comparing layouts, not for predicting real temperatures; see [simulation](simulation/README.md). The simulations and thermal estimates cover versions A and B only, not version C.

Version C, from bottom to top: the computer; the network switch with the Raspberry Pi; the drives on the left, with the screen on the right and the power supply lying behind it; the mini PC and the power bricks on top.

The hardware planned for all three: ASUS TUF H670-Pro WiFi D4 with an i9-14900K, Gigabyte RTX 3080, be quiet! Straight Power 11 1000 W, be quiet! Pure Loop 2 FX 280, a 2 x SFP+ network card, TP-Link Omada ES210XPP-M2 switch, GMKtec M5 Ultra mini PC, Raspberry Pi 5, a 7" touch screen and a 19" power strip. The cage has six drive bays; the shopping lists count four drives.

## Gallery

### Version A

| | |
|---|---|
| ![Front](renders/A/A_front.jpg) | ![Side](renders/A/A_side.jpg) |
| ![Rear](renders/A/A_rear.jpg) | ![Back](renders/A/A_back.jpg) |
| ![Ports](renders/A/A_detail_ports.jpg) | ![Screen](renders/A/A_detail_screen.jpg) |
| ![Lighting](renders/A/A_detail_rgb.jpg) | |

### Version B

![HomeLab Rack, version B](renders/B/B_hero.jpg)

| | |
|---|---|
| ![Front](renders/B/B_front.jpg) | ![Side](renders/B/B_side.jpg) |
| ![Rear](renders/B/B_rear.jpg) | ![Back](renders/B/B_back.jpg) |
| ![Ports](renders/B/B_detail_ports.jpg) | ![Screen](renders/B/B_detail_screen.jpg) |
| ![Lighting](renders/B/B_detail_rgb.jpg) | |

### Version C

![HomeLab Rack, version C](renders/C/C_hero.jpg)

| | |
|---|---|
| ![Front](renders/C/C_front.jpg) | ![Side](renders/C/C_side.jpg) |
| ![Rear](renders/C/C_rear.jpg) | ![Back](renders/C/C_back.jpg) |
| ![Ports](renders/C/C_detail_ports.jpg) | ![Screen](renders/C/C_detail_screen.jpg) |
| ![Lighting](renders/C/C_detail_rgb.jpg) | |

## What is in each folder

| Folder | Contents |
|---|---|
| `renders/A`, `renders/B`, `renders/C` | Final renders (JPG) |
| `drawings/A`, `drawings/B`, `drawings/C` | Drawing set (PDF, A4), 1:1 DXF files and cut list (CSV) |
| `models` | Autodesk Fusion archives (`.f3d`) of all three versions |
| `shopping-lists` | Spreadsheets with parts, quantities, cut plan and cable lengths |
| `simulation` | Summary of the airflow, temperature and shelf calculations |

The drawings are in English, with the Polish stamp "WYCIĄĆ" ("cut") giving the quantity. The shopping lists are in Polish. Their prices are unverified estimates and some items have no price.

## Before you build

- **The drawings are preliminary** and stamped "DO NOT CUT". Check them against your own parts first.
- **M5 thread in the profile ends:** the core hole must be about 4.2 mm. Measure the bore of the profile you buy; a 5 mm bore normally takes M6.
- **Measure the assumed dimensions** before cutting, drilling or printing: radiator hole spacing, pump, brush strip carrier, mini PC ports and angled plugs, USB-C power adapter, keystone couplers, screen, power strip body and ear pitch, power supply connectors, fan and pump cable lengths.
- Print one keystone socket and one heat-set insert seat as a test.
- Some cables have very little slack. Measure the bought cables before printing the cable guides. In version C this applies to the SATA data cables, the mainboard patch cord, the USB-C and DC cables and the power supply's own cables.
- **Mains (230 V):** use ready-made cords. Any cord that has to be cut or re-terminated must be made by a qualified person.
- In version B the screen is mounted upside down, so rotate the picture in the operating system.

### Known imperfections in the models

- A few cables bend more tightly than the chosen bend-radius rule, in versions A and B.
- Some screws cannot be reached with a 20 mm tool once assembled and have to be tightened earlier.
- Version A: one network cable (SFP+ DAC) has a free span of 106 mm instead of at most 100 mm, and six insert walls are 1.47 mm instead of at least 1.6 mm.
- Version B: seven flat head screws near the drives are slightly closer than 5 mm to the panel edge.
- Version C:
  - The front patch cord between the Raspberry Pi and the switch hangs unsupported over 130 mm (the target is at most 100 mm).
  - Seven flat head screws are slightly closer than 5 mm to a panel edge.
  - 31 screws have no room for a 20 mm tool once assembled, so they must be tightened before later parts go in.
  - There is almost no slack on the SATA data cables, the mainboard patch cord, the USB-C cable, the DC cables and the power supply cables.
  - Replacing the power supply requires removing the power strip first.
  - The power supply fan has 22 mm to the shelf above it.
  - Three printed parts (rear network panel, one power supply cradle and the cable mast) are longer than 256 mm and need a print area of about 300 mm.
  - The thinnest heat-set insert wall is 1.56 mm instead of at least 1.6 mm.
  - Temperatures, the load on the shelf and power supply cradles, and the print supports have not been analysed.
  - Nothing has been built or measured, and several part sizes are assumed.

## License

Code, if any, is under the MIT License. Models, drawings, renders and documents are under CC BY 4.0. See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md).
