# Known imperfections in the models

Nothing has been built or measured, and several part sizes are assumed.

## Version B (main)

- The screen is mounted upside down; rotate the picture in the operating system.
- A few cables bend more tightly than the chosen bend radius rule.
- Some screws cannot be reached with a 20 mm tool once assembled and have to be tightened earlier.
- Seven flat head screws near the drives are slightly closer than 5 mm to the panel edge.

## Version A

- A few cables bend more tightly than the chosen bend radius rule.
- Some screws cannot be reached with a 20 mm tool once assembled and have to be tightened earlier.
- One network cable (SFP+ DAC) has a free span of 106 mm instead of at most 100 mm.
- Six insert walls are 1.47 mm instead of at least 1.6 mm.

## Version C

- The front patch cord between the Raspberry Pi and the switch hangs unsupported over 130 mm (the target is at most 100 mm).
- Seven flat head screws are slightly closer than 5 mm to a panel edge.
- 31 screws have no room for a 20 mm tool once assembled, so they must be tightened before later parts go in.
- There is almost no slack on the SATA data cables, the mainboard patch cord, the USB-C cable, the DC cables and the power supply cables.
- Replacing the power supply requires removing the power strip first.
- The power supply fan has 22 mm to the shelf above it.
- Three printed parts (rear network panel, one power supply cradle and the cable mast) are longer than 256 mm and need a print area of about 300 mm.
- The thinnest heat-set insert wall is 1.56 mm instead of at least 1.6 mm.
- Temperatures, the load on the shelf and power supply cradles, and the print supports have not been analysed.
