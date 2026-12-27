# Power adapter shelf (printed ABS), 2026-12-25

The shelf carries the switch, mini PC and Raspberry Pi power adapters and their cables.

**Assumptions (not measured):** switch adapter 1.2 kg, mini PC 0.6 kg, RPi 0.15 kg, cables 0.6 kg. ABS printed flat: modulus 1700 MPa (50 °C, short term), 800 MPa after years (creep), 600 MPa pessimistic; allowable long-term stress about 8 MPa. Values in brackets: adapters and cables 1.5 times heavier.

## First design (`shelf/shelf.py`)

A: 439.5 x 150 mm, two halves with a joint in the middle.

| A | Result |
|---|---|
| Deflection at the start, 50 °C | 3.6 mm (4.5) |
| Deflection after years | 5.8 mm (7.7); pessimistic 7.1 (9.7) |
| Stress in side walls / plate end / hanger | 2.2 / 2.9 / 4.1 MPa (3.2 / 4.2 / 6.0) |
| Screw bearing pressure at the joint | 6-8 MPa (9-12) |

**Too little margin, because of the joint in the middle:** a few M3 screws in a thin wall hold it, and about 2 mm of the deflection is joint play alone.

B: 145 x 201 mm on 4 supports. The result depends on how stiffly the supports hold, hence a range (finite element plate, slots approximated).

| B | After years |
|---|---|
| Deflection | 1.0-3.1 mm (1.5-4.7) |
| Stress | 3.6-7.2 MPa (5.3-10.7) |

**Sufficient, but with weak supports and heavier adapters the margin is gone.** A cheap reinforcement is a 3 x 11 mm rib under the plate along X at y = 290: deflection 0.8-2.9 mm, stress 2.7-4.7 MPa (4.0-6.9).

## Second design: thick plate, no beam, no metal (`shelf/shelf_v2.py`)

This replaces the first design.

| | at the start | after years | after years, adapters and cables x1.5 (pessimistic ABS) |
|---|---|---|---|
| A | about 0.4 mm | **about 0.8 mm** | 1.1 (1.5) mm |
| B (depends on support stiffness) | 0.1-0.3 mm | **0.3-0.7 mm** | 0.4-1.0 (0.5-1.3) mm |

Stresses up to 3 MPa against 8 allowed. Approximate model (plate by finite elements, walls as beams), masses not weighed.

**What the published version A model has:** the fallback variant described under "Printing", a **10 mm** plate with the walls in two pieces (`Shelf_Wall_F1/F2/R1/R2`), about 1.1 mm after years. Cutouts were added to the plate and the adapters were moved after this calculation, and the final geometry was not recalculated.

World coordinates in mm.

### A: 8 mm plate + 2 walls with sloped ends

| Part | x | y | z |
|---|---|---|---|
| `PSU_Shelf_L` | 26-290 | 155-312 | 459.5-467.5 |
| `PSU_Shelf_R` | 290-459.5 | 155-312 | 459.5-467.5 |
| `Shelf_Wall_F` (one piece) | 26-459.5 | 155-163 (8) | 467.5-502.5 |
| `Shelf_Wall_R` (one piece) | 26-459.5 | 302-312 (10) | 467.5-502.5 |

- Wall profile (side view): 12 mm high at the ends, 1:2 slope up to 35 mm (full height from x 72 to 413.5).
- Solid smooth plate without ventilation slots; only cable tie and cable holes remain. The two plate halves are joined only by the walls; plate joint at x 290.
- **Hangers:** 4 pcs, 6 mm wall (x 20-26 / 459.5-465.5), 24 mm wide, top from 572, foot x 26-36 / 449.5-459.5 at z 454.5-459.5, centres y 167 and 298. M5 into the depth beam at z 565, counterbore Ø10 x 3. Corner radius 3 (3 x 3 chamfer on the plate ends).
- **Screws (M3x4 insert, hole 3.9):** wall to plate: M3x10 countersunk from below, head sunk 2 mm (Ø6.5), insert in the bottom of the wall, x = 40, 100, 160, 220, 270, 310, 360, 410, 445; y 159 and 307 (18 in total). Plate to hanger: M3x8 countersunk from above, head 4 mm deep in the plate; x 31 / 454.5, y 167 / 298.
- **Cable:** the mini PC patch cord would pass through the front wall (x 302-306, z 478-484). Route it at y <= 148; a window at x 298-326, z 467.5-484 only as a last resort (deflection 1.0 instead of 0.8 mm).
- **Printing:** plates flat (264 and 169.5 x 157). Walls diagonally on the bed, standing on the narrow side, brim at most 3 mm; they take about 314 x 314, so check the fit in the slicer on a 325 x 320 bed. If they do not fit: walls in two pieces (joint at x 165) and a **10 mm** plate (from z 457.5; hangers 2 mm lower): about 1.1 mm after years.

### B: 6 mm plate only

- `Adapter_Shelf`: outline unchanged (x 23.3-168, y 195-396), plate from **z 420-426** (thickened upwards, the radiator is below). The existing 3 x 11 bottom edges (front and right) stay. No new rib.
- Adapters and cable ties 3 mm higher (from z 426).
- Hangers, `Shelf_Leg`, rear tab and screws unchanged; counterbores 3 mm deeper.

Not checked: collisions of the new geometry in CAD, screwdriver access, effect of a solid plate on temperatures (the simulation had a perforated shelf).

**After buying, weigh the adapters and measure their temperature:** above about 60 °C at the contact with the shelf the deflection will be larger.
