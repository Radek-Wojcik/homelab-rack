"""Version A layout (simplified boxes, mm) and its variants.

Another layout is a module with the same VARIANTS and layout() interface and the same monitor, heat source and fan
names (see layout_b.py); rackcfd.py and post.py then work unchanged.

Coordinates as in the CAD model: X to the right, Y towards the rear, Z up. Boxes: (x0, x1, y0, y1, z0, z1).
"""

# ---------- heat released into the air [W] (assumed, see the round A report) ----------
POWERS = dict(cpu=253, gpu=320, board=45, nic=10, psu=60, hdd=28, switch=20, minipc=40,
              rpi=10, lcd=5, brick_sw=15, brick_mini=5, brick_rpi=2)


# fans: (qMax [m3/s], dpMax [Pa])
# be quiet! Light Wings 140 PWM High-Speed: 2200 rpm, 71.7 CFM (121.8 m3/h), 2.3 mm H2O
# (manufacturer data: https://www.bequiet.com/en-row/products/light-wings-140mm-pwm-high-speed).
# The full P-Q curve is not published: a parabola through these two points is assumed.
def light_wings(pwm):
    """Affinity laws: flow ~ speed, pressure ~ speed^2."""
    return (121.8 / 3600 * pwm, 2.3 * 9.81 * pwm ** 2)


PWM_RADIATOR, PWM_EXTRA = 0.8, 0.6      # assumed, about 1750 and 1300 rpm
FAN_GPU = (0.022, 35.0)         # about 90 mm, under load
FAN_PSU = (0.025, 12.0)         # 135 mm, quiet speed
FAN_SMALL = (0.004, 25.0)       # mini PC fan

RACK_X, RACK_Y, RACK_Z = 485.5, 420.0, 575.0

VARIANTS = {
    # name: (description, options)
    "baseline":        ("Current layout: rear open, radiator horizontal at the rear, CPU 253 W", {}),
    "no_power_limit":  ("Current layout, i9-14900K without power limit (320 W)", dict(cpu=320)),
    "rear_closed_low": ("Rear closed from the bottom up to the radiator (PSU opening kept)", dict(rear="low")),
    "rear_closed_max": ("Rear closed everywhere except radiator and PSU", dict(rear="max")),
    "rear_mesh":       ("As rear_closed_max, but perforated sheet / mesh (about 40% open)", dict(rear="mesh")),
    "rad_vertical":    ("Radiator vertical at the rear", dict(radiator="vertical")),
    "rad_side_out":    ("Radiator on the right side next to the GPU, exhaust", dict(radiator="side", direction=1)),
    "rad_side_in":     ("Radiator on the right side next to the GPU, intake", dict(radiator="side", direction=-1)),
    "rad_top":         ("Radiator under the top panel, exhaust upwards (400 mm hoses will not reach)", dict(radiator="top")),
    "fan_side_gpu":    ("+1 x 140 intake through the right grille (GPU)", dict(extra=("side_gpu",))),
    "fan_top":         ("+2 x 140 exhaust at the top rear", dict(extra=("top",))),
    "fan_left":        ("+1 x 140 intake in the left side above the PSU", dict(extra=("left",))),
    "fan_hdd":         ("+1 x 140 behind the drive cage", dict(extra=("hdd",))),
    "fans_100":        ("Current layout, radiator fans at 100% (2200 rpm)", dict(pwm=1.0)),
    "fans_50":         ("Lower speed: radiator fans at 50% (1100 rpm, quieter)", dict(pwm=0.5)),
    "one_rad_fan":     ("Only 1 radiator fan (second position blanked)", dict(fan_count=1)),
    "mesh_fan_hdd":    ("Proposal 1: mesh rear panel + 1 x 140 behind the drive cage", dict(rear="mesh", extra=("hdd",))),
    "mesh_fan_top":    ("Proposal 2: mesh rear panel + 2 x 140 exhaust at the top rear", dict(rear="mesh", extra=("top",))),
}


def layout(options):
    """Return a dictionary with the geometry of a variant."""
    powers = dict(POWERS)
    powers["cpu"] = options.get("cpu", powers["cpu"])
    u = dict(powers=powers, ops=[], porous=[], heat=[], fans=[], monitors={}, options=options)
    ops = u["ops"]
    fan_radiator = light_wings(options.get("pwm", PWM_RADIATOR))
    fan_extra = light_wings(options.get("pwm_extra", PWM_EXTRA))

    def solid(*b):
        ops.append(("solid", b))

    def void(*b):
        ops.append(("void", b))

    def porous(name, b, d=(0, 0, 0), f=(0, 0, 0)):
        u["porous"].append((name, b, d, f))

    def heat(name, key, b, share=1.0):
        u["heat"].append((name, b, powers[key] * share))

    def fan(name, axis, sign, center, b, d_outer, d_hub, curve):
        """axis: 0/1/2, center: disc coordinates in its plane (the two other axes)."""
        u["fans"].append(dict(name=name, axis=axis, sign=sign, center=center, b=b, d=d_outer, hub=d_hub,
                              q=curve[0], dp=curve[1]))

    def mon(name, *b):
        u["monitors"][name] = b

    def grille(name, axis, b, f_normal):
        """Thin porous plate: resistance only along the axis, other directions blocked."""
        void(*b)
        f = [5000.0] * 3
        f[axis] = f_normal
        porous(name, b, f=tuple(f))

    # ---------- frame ----------
    for x0, x1 in ((0, 20), (465.5, 485.5)):
        for y0, y1 in ((0, 20), (400, 420)):
            solid(x0, x1, y0, y1, 0, 575)
        for z0, z1 in ((0, 20), (555, 575)):
            solid(x0, x1, 20, 400, z0, z1)
    for y0, y1 in ((0, 20), (400, 420)):
        for z0, z1 in ((0, 20), (555, 575)):
            solid(20, 465.5, y0, y1, z0, z1)
    solid(20, 465.5, 20, 400, 10, 20)                      # aluminium bottom plate
    solid(-10, 0, 0, 420, 0, 575)                          # left acrylic panel
    solid(485.5, 500, 0, 420, 0, 575)                      # right acrylic panel
    solid(0, 485.5, 0, 420, 575, 585)                      # top acrylic panel
    # grilles: 5 mm slots at 10 mm pitch = about 50% open
    grille("grille_L", 0, (-10, 0, 180, 350, 30, 170), 400.0)
    grille("grille_R", 0, (490, 500, 20, 320, 40, 170), 400.0)

    # ---------- front (y -10..0) ----------
    solid(0, 490, -10, 0, 20, 550)
    grille("front_vent_GPU", 1, (380, 430, -10, 0, 60, 110), 1500.0)   # slots next to the PCIe brackets
    grille("front_brush_5U", 1, (170, 300, -10, 0, 80, 100), 2500.0)
    grille("front_drives", 1, (30, 240, -10, 0, 260, 360), 8000.0)     # drive door slots
    grille("front_brush_U11", 1, (30, 450, -10, 0, 480, 500), 2500.0)

    # ---------- motherboard ----------
    solid(158.5, 463.5, 0, 244, 20, 30)
    solid(170, 310, 170, 210, 30, 60)                      # RAM
    solid(195, 290, 85, 165, 30, 80)                       # AIO block
    heat("board", "board", (170, 320, 20, 140, 30, 80))
    # SFP+ card
    solid(440, 450, 0, 140, 40, 110)
    heat("nic", "nic", (420, 440, 50, 110, 50, 100))

    # ---------- GPU: PCB + porous heatsink + shroud with 3 fans (+X -> -X) ----------
    solid(340, 350, 0, 320, 40, 170)
    solid(380, 390, 0, 320, 40, 170)                       # shroud
    porous("gpu_heatsink", (350, 380, 20, 320, 40, 160), d=(2e5, 2e6, 2e5), f=(20, 300, 10))
    heat("gpu", "gpu", (350, 380, 30, 310, 50, 150))
    for i, yc in enumerate((57, 160, 263)):
        fan("gpu%d" % (i + 1), 0, -1, (yc, 105), (380, 390, yc - 45, yc + 45, 60, 150), 90, 30, FAN_GPU)

    # ---------- power supply: intake from the left, exhaust to the rear ----------
    solid(20, 110, 180, 350, 20, 170)
    void(30, 100, 190, 340, 30, 160)
    porous("psu_core", (30, 100, 190, 340, 30, 160), f=(40, 40, 40))
    grille("psu_outlet", 1, (30, 100, 340, 350, 30, 160), 300.0)
    fan("psu", 0, 1, (265, 95), (20, 30, 197, 333, 27, 163), 130, 40, FAN_PSU)
    heat("psu", "psu", (40, 100, 200, 330, 40, 150))
    solid(30, 100, 350, 380, 40, 70)                       # C13 plug

    # ---------- HDD cage (2020 beam under the cage) ----------
    solid(20, 245, 80, 100, 220, 240)
    porous("cage_bottom", (20, 240, 0, 190, 240, 250), f=(3000, 3000, 600))
    porous("cage_top", (20, 240, 0, 190, 370, 380), f=(3000, 3000, 600))
    porous("cage_right", (240, 250, 0, 190, 250, 370), f=(300, 3000, 3000))
    for i in range(4):
        x = 27.7 + i * 36.5
        solid(x, x + 26, 10, 150, 250, 360)
    heat("hdd", "hdd", (20, 180, 10, 150, 250, 360))

    # ---------- screen ----------
    solid(270, 440, 0, 30, 250, 360)
    heat("lcd", "lcd", (270, 440, 30, 50, 260, 350))

    # ---------- U9-U10: perforated shelves, RPi, mini PC ----------
    for x0, x1 in ((20, 240), (250, 465)):
        porous("shelf_U9_%d" % x0, (x0, x1, 0, 140, 380, 390), f=(5000, 5000, 1500))
    solid(90, 170, 10, 60, 390, 410)
    heat("rpi", "rpi", (90, 170, 10, 60, 410, 430))
    solid(290, 420, 0, 130, 390, 430)
    fan("minipc", 1, 1, (355, 410), (330, 380, 130, 140, 390, 430), 40, 0, FAN_SMALL)
    heat("minipc", "minipc", (320, 390, 140, 170, 390, 430))

    # ---------- U11: power adapter shelf, adapters, power strip ----------
    porous("adapter_shelf", (20, 465, 160, 300, 460, 470), f=(5000, 5000, 400))
    solid(260, 430, 170, 240, 470, 510)
    heat("brick_sw", "brick_sw", (250, 440, 160, 250, 510, 520))
    solid(280, 410, 250, 290, 470, 500)
    heat("brick_mini", "brick_mini", (280, 410, 250, 290, 500, 510))
    solid(60, 110, 170, 200, 470, 490)
    heat("brick_rpi", "brick_rpi", (60, 110, 170, 200, 490, 500))
    solid(20, 465, 380, 420, 470, 510)                     # power strip

    # ---------- U12 ----------
    solid(240, 460, 0, 130, 510, 550)
    heat("switch", "switch", (240, 460, 130, 160, 510, 550))
    porous("shelf_U12", (20, 230, 0, 150, 510, 520), f=(5000, 5000, 800))

    # ---------- AIO radiator ----------
    kind = options.get("radiator", "rear")
    fan_count = options.get("fan_count", 2)
    direction = options.get("direction", 1)
    rear_window = None
    if kind in ("rear", "vertical"):
        if kind == "rear":
            x0, x1, z0, z1, long_axis = 145, 460, 120, 260, 0
        else:
            x0, x1, z0, z1, long_axis = 220, 360, 40, 360, 2
        rear_window = (x0, x1, z0, z1)
        # pump on the hose
        if kind == "rear":
            solid(140, 195, 240, 290, 120, 170)
        solid(x0, x1, 350, 400, z0, z1)                    # radiator body with fans
        opening = [x0, x1, 370, 400, z0, z1]
        a = 2 * long_axis
        start = opening[a]
        opening[a], opening[a + 1] = start + 20, opening[a + 1] - 20
        if long_axis == 0:
            opening[4], opening[5] = z0 + 10, z1 - 10
        else:
            opening[0], opening[1] = x0 + 10, x1 - 10
        void(*opening)
        porous("radiator", tuple(opening), d=_only(1, 1.2e7), f=_core_drag(1))
        u["heat"].append(("radiator", tuple(opening), powers["cpu"]))
        for i in range(2):
            c = start + 18.5 + 70 + 140 * i
            if kind == "rear":
                center, b = (c, (z0 + z1) / 2), (c - 70, c + 70, 350, 360, z0, z1)
            else:
                center, b = ((x0 + x1) / 2, c), (x0, x1, 350, 360, c - 70, c + 70)
            if i < fan_count:
                fan("rad%d" % (i + 1), 1, 1, center, b, 134, 45, fan_radiator)
        if kind == "rear":
            for z in (115, 250):                           # radiator rails
                solid(20, 465.5, 400, 410, z, z + 15)
        void(opening[0], opening[1], 360, 370, opening[4], opening[5])   # plenum behind the fans
        mon("rad_inlet", *((x0 + 20, x1 - 20, 320, 350, z0, z1) if kind == "rear" else
                           (x0, x1, 320, 350, z0 + 20, z1 - 20)))
    elif kind == "side":
        y0, y1, z0, z1 = 40, 360, 130, 270
        solid(435, 485.5, y0, y1, z0, z1)
        void(435, 465, y0 + 20, y1 - 20, z0 + 10, z1 - 10)
        core = (465, 500, y0 + 20, y1 - 20, z0 + 10, z1 - 10)
        void(*core)
        porous("radiator", core, d=_only(0, 1.2e7 * 27 / 35), f=_core_drag(0, 35))
        u["heat"].append(("radiator", core, powers["cpu"]))
        for i in range(2):
            c = y0 + 18.5 + 70 + 140 * i
            if i < fan_count:
                fan("rad%d" % (i + 1), 0, direction, (c, (z0 + z1) / 2), (435, 445, c - 70, c + 70, z0, z1),
                    134, 45, fan_radiator)
        void(445, 465, y0 + 20, y1 - 20, z0 + 10, z1 - 10)
        mon("rad_inlet", *((405, 435, y0 + 20, y1 - 20, z0 + 10, z1 - 10) if direction > 0 else
                           (505, 535, y0 + 20, y1 - 20, z0 + 10, z1 - 10)))
    elif kind == "top":
        x0, x1, y0, y1 = 145, 460, 250, 390
        solid(x0, x1, y0, y1, 520, 585)
        void(x0 + 20, x1 - 20, y0 + 10, y1 - 10, 520, 550)
        core = (x0 + 20, x1 - 20, y0 + 10, y1 - 10, 550, 585)
        void(*core)
        porous("radiator", core, d=_only(2, 1.2e7 * 27 / 35), f=_core_drag(2, 35))
        u["heat"].append(("radiator", core, powers["cpu"]))
        for i in range(2):
            c = x0 + 18.5 + 70 + 140 * i
            if i < fan_count:
                fan("rad%d" % (i + 1), 2, 1, (c, (y0 + y1) / 2), (c - 70, c + 70, y0, y1, 520, 530),
                    134, 45, fan_radiator)
        void(x0 + 20, x1 - 20, y0 + 10, y1 - 10, 530, 550)
        mon("rad_inlet", x0 + 20, x1 - 20, y0 + 10, y1 - 10, 490, 520)

    # ---------- closed rear panel, plate at y 410..420 ----------
    rear = options.get("rear")
    if rear:
        psu_window = (20, 110, 20, 170)
        if rear == "low":
            areas = [(20, 465.5, 20, 115)]
        else:
            areas = [(20, 465.5, 20, 555)]
        windows = [psu_window]
        if rear_window:
            windows.append(rear_window)
        pieces = _subtract(areas, windows)
        for n, (x0, x1, z0, z1) in enumerate(pieces):
            if rear == "mesh":
                grille("rear_mesh%d" % n, 1, (x0, x1, 410, 420, z0, z1), 900.0)
            else:
                solid(x0, x1, 410, 420, z0, z1)

    # ---------- extra fans ----------
    for d in options.get("extra", ()):
        if d == "side_gpu":
            void(465, 500, 100, 240, 100, 240)
            grille("grille_extra", 0, (490, 500, 100, 240, 100, 240), 400.0)
            fan("extra_side", 0, -1, (170, 170), (470, 490, 100, 240, 100, 240), 134, 45, fan_extra)
        elif d == "top":
            for i, xc in enumerate((130, 350)):
                void(xc - 70, xc + 70, 230, 370, 550, 585)
                grille("grille_top%d" % i, 2, (xc - 70, xc + 70, 230, 370, 575, 585), 400.0)
                fan("extra_top%d" % (i + 1), 2, 1, (xc, 300), (xc - 70, xc + 70, 230, 370, 560, 580),
                    134, 45, fan_extra)
        elif d == "left":
            void(-10, 20, 200, 340, 200, 340)
            grille("grille_extra_L", 0, (-10, 0, 200, 340, 200, 340), 400.0)
            fan("extra_left", 0, 1, (270, 270), (0, 20, 200, 340, 200, 340), 134, 45, fan_extra)
        elif d == "hdd":
            fan("extra_hdd", 1, 1, (120, 310), (50, 190, 190, 210, 240, 380), 134, 45, fan_extra)

    # ---------- measurement zones ----------
    mon("gpu_inlet", 390, 420, 20, 310, 70, 140)
    mon("psu_outlet", 30, 100, 350, 390, 80, 150)
    mon("board_vrm", 170, 320, 20, 200, 80, 120)
    mon("nic", 420, 440, 20, 140, 50, 100)
    mon("hdd", 20, 180, 10, 150, 250, 360)
    mon("lcd", 270, 440, 30, 60, 260, 350)
    mon("rpi", 80, 180, 0, 80, 390, 440)
    mon("minipc_inlet", 260, 290, 0, 130, 390, 430)
    mon("bricks", 250, 440, 160, 300, 470, 540)
    mon("switch", 240, 460, 130, 180, 510, 550)
    mon("top_rear", 40, 440, 200, 380, 520, 550)
    mon("interior", 20, 465, 20, 400, 20, 555)
    return u


def _only(axis, value):
    """Darcy coefficient: linear resistance along the axis, the rest blocked."""
    d = [1e9] * 3
    d[axis] = value
    return tuple(d)


def _core_drag(axis, thickness=27):
    f = [5000.0] * 3
    f[axis] = 154.0 * 27 / thickness
    return tuple(f)


def _subtract(areas, windows):
    """Rectangles (x0, x1, z0, z1) minus windows."""
    result = list(areas)
    for wx0, wx1, wz0, wz1 in windows:
        new = []
        for x0, x1, z0, z1 in result:
            if wx1 <= x0 or wx0 >= x1 or wz1 <= z0 or wz0 >= z1:
                new.append((x0, x1, z0, z1))
                continue
            if wz0 > z0:
                new.append((x0, x1, z0, wz0))
            if wz1 < z1:
                new.append((x0, x1, wz1, z1))
            a, b = max(z0, wz0), min(z1, wz1)
            if wx0 > x0:
                new.append((x0, wx0, a, b))
            if wx1 < x1:
                new.append((wx1, x1, a, b))
        result = new
    return result
