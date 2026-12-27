"""Round 2: the third fan in version A. Base geometry from layout_a.py (unchanged).

run_round2.sh copies this file next to layout_a.py before running it.
"""
import layout_a as A

# 92 mm PWM fan at 80% speed (assumed generic model, not a specific product)
FAN92 = (55 / 3600, 11.0)

VARIANTS = {
    "A_none":    ("A: no third fan", dict()),
    "A_hdd140":  ("A: 140 mm behind the drive cage (in the model)", dict(third="hdd140")),
    "A_hdd92":   ("A: 92 mm behind the drive cage", dict(third="hdd92")),
    "A_right":   ("A: 140 mm right side, intake", dict(third="right")),
    "A_left":    ("A: 140 mm left side, intake", dict(third="left")),
}


def layout(options):
    t = options.get("third")
    u = A.layout(dict(extra={"right": ("side_gpu",), "left": ("left",)}.get(t, ())))
    curve = A.light_wings(A.PWM_EXTRA)
    if t == "hdd140":      # position as in the CAD model: x 50-190, y 205-230, z 240-380
        u["fans"].append(dict(name="extra_hdd", axis=1, sign=1, center=(120, 310), b=(50, 190, 205, 225, 240, 380),
                              d=134, hub=45, q=curve[0], dp=curve[1]))
    elif t == "hdd92":
        u["fans"].append(dict(name="extra_hdd", axis=1, sign=1, center=(120, 310), b=(74, 166, 205, 225, 264, 356),
                              d=86, hub=32, q=FAN92[0], dp=FAN92[1]))
    return u
