"""Round 2: the third fan and the lower grille of the left panel in version B. Base geometry from layout_b.py.

run_round2.sh copies this file next to layout_b.py before running it.
"""
import layout_b as B
from round2_a import FAN92

VARIANTS = {
    "B_none":            ("B: no third fan", dict()),
    "B_hdd140":          ("B: 140 mm behind the drive cage (previous model)", dict(third="hdd140")),
    "B_hdd92":           ("B: 92 mm behind the drive cage", dict(third="hdd92")),
    "B_right_in":        ("B: 140 mm right side, intake", dict(third="right", sign=-1)),
    "B_right_out":       ("B: 140 mm right side, exhaust", dict(third="right", sign=1)),
    "B_left_in":         ("B: 140 mm left side behind the cage, intake", dict(third="left", sign=1)),
    "B_left_out":        ("B: 140 mm left side behind the cage, exhaust", dict(third="left", sign=-1)),
    "B_hdd140_nogrille": ("B: 140 behind the cage, left panel without lower grille", dict(third="hdd140", no_grille=True)),
    "B_none_nogrille":   ("B: no third fan, left panel without lower grille", dict(no_grille=True)),
    "B_left_out_nogrille": ("B: exhaust in the left side, without lower grille", dict(third="left", sign=-1, no_grille=True)),
}


def layout(options):
    t = options.get("third")
    base = dict(side=t == "right", hdd_fan=t == "hdd140")
    u = B.layout(base)
    q, dp = B.light_wings(B.PWM_EXTRA)
    if t == "right":
        for w in u["fans"]:
            if w["name"] == "side":
                w["sign"] = options["sign"]
    elif t == "hdd92":      # same plane as the 140: the 140 frame is blanked outside the 92 opening
        u["ops"] += [("solid", (20, 160, 230, 250, 200, 340)), ("void", (44, 136, 240, 250, 224, 316))]
        u["fans"].append(dict(name="hdd", axis=1, sign=1, center=(90, 270), b=(44, 136, 230, 240, 224, 316),
                              d=86, hub=32, q=FAN92[0], dp=FAN92[1]))
    elif t == "left":       # below the side rail at 320, behind the cage; opening in the left panel, about 50% open grille
        u["ops"].append(("void", (-10, 20, 215, 355, 175, 315)))
        u["porous"].append(("grille_fan_L", (-10, 0, 215, 355, 175, 315), (0, 0, 0), (400.0, 5000.0, 5000.0)))
        u["fans"].append(dict(name="left", axis=0, sign=options["sign"], center=(285, 245),
                              b=(0, 20, 215, 355, 175, 315), d=134, hub=45, q=q, dp=dp))
    if options.get("no_grille"):
        # a solid panel again instead of the opening with a grille
        u["ops"].append(("solid", (-10, 0, 200, 350, 40, 160)))
        u["porous"] = [p for p in u["porous"] if p[0] != "grille_L"]
    return u
