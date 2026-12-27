# Before you build

- **The drawings are preliminary** and stamped "DO NOT CUT". Check them against your own parts first.
- **M5 thread in the profile ends:** the core hole must be about 4.2 mm. Measure the bore of the profile you buy; a 5 mm bore normally takes M6.
- **Measure the assumed dimensions** before cutting, drilling or printing: radiator hole spacing, pump, brush strip carrier, mini PC ports and angled plugs, USB-C power adapter, keystone couplers, screen, power strip body and ear pitch, power supply connectors, fan and pump cable lengths.
- Print one keystone socket and one heat-set insert seat as a test.
- **Some cables have very little slack.** Measure the bought cables before printing the cable guides. In version A this applies to the mainboard patch cord, the USB-C cable, both DC cables and the mini PC adapter cord (302 mm in the model against 300 mm sold). In version B it applies to the WAN and 10G patch cords, the 0.15 m Raspberry Pi patch cord and both 1500 mm DC cables; in version C to the SATA data cables, the mainboard patch cord, the USB-C and DC cables and the power supply's own cables.
- **Mains (230 V):** use ready-made cords. Any cord that has to be cut or re-terminated must be made by a qualified person.
- Weigh the power adapters and measure their temperature: the [shelf calculation](../simulation/reports/shelf-supports.md) uses assumed masses.
- Buy about 10% more screws, nuts and inserts than the model counts.
- Set a CPU power limit of 253 W or lower (see [simulation round A](../simulation/reports/round-a.md)).
