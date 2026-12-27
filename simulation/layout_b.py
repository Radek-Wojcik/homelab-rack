"""Version B layout and variants B0-B7.

Powers, fans, grille resistances and temperature models are the same as in layout_a, so that A and B compare.
"""
from layout_a import (FAN_GPU, FAN_PSU, FAN_SMALL, POWERS, PWM_EXTRA, PWM_RADIATOR, _core_drag, _only,
                      light_wings)

VARIANTS = {
    "B0":     ("B without the side fan", dict(side=False)),
    "B1":     ("B as planned: radiator exhaust + side intake on the GPU", {}),
    "B2":     ("B1 with the middle rear mesh blanked", dict(mesh=False)),
    "B3":     ("B1 with the radiator as intake", dict(direction=-1)),
    "B4_50":  ("B1, Light Wings fans at 50%", dict(pwm=0.5, pwm_extra=0.5)),
    "B4_100": ("B1, Light Wings fans at 100%", dict(pwm=1.0, pwm_extra=1.0)),
    "B5":     ("B5: 370 mm frame, third fan as rear exhaust (no side fan)", dict(side=False, rear_fan=True, W=370.0)),
    "B6":     ("B1 + 1 x 140 behind the drive cage (4 fans, 352 mm frame)", dict(hdd_fan=True)),
    "B7":     ("Fan behind the drive cage INSTEAD of the side fan (3 fans, 352 mm frame)", dict(side=False, hdd_fan=True)),
}


def layout(options):
    W = options.get("W", 352.0)
    dx = W - 352.0                       # how far the right side moves
    xp = W - 20                          # inner face of the right posts
    powers = dict(POWERS)
    powers["cpu"] = options.get("cpu", powers["cpu"])
    fan_radiator = light_wings(options.get("pwm", PWM_RADIATOR))
    fan_extra = light_wings(options.get("pwm_extra", PWM_EXTRA))

    u = dict(powers=powers, ops=[], porous=[], heat=[], fans=[], monitors={}, options=options,
             core=((-10, 500 if dx else 480), (-10, 420), (-20, 540)),
             sections=[(0, 225, "side: through GPU (x=225)"), (0, 95, "side: radiator, drives (x=95)"),
                       (0, 215, "side: PSU, screen (x=215)"), (1, 275, "from front: y=275 (PSU, GPU outlet)"),
                       (2, 105, "from top: z=105 (GPU)"), (2, 415, "from top: z=415 (PSU, mini PC)")])

    def solid(*b):
        u["ops"].append(("solid", b))

    def void(*b):
        u["ops"].append(("void", b))

    def porous(name, b, d=(0, 0, 0), f=(0, 0, 0)):
        u["porous"].append((name, b, d, f))

    def grille(name, axis, b, f_normal):
        void(*b)
        f = [5000.0] * 3
        f[axis] = f_normal
        porous(name, b, f=tuple(f))

    def heat(name, key, b):
        u["heat"].append((name, b, powers[key]))

    def fan(name, axis, sign, center, b, d_outer, hub, curve):
        u["fans"].append(dict(name=name, axis=axis, sign=sign, center=center, b=b, d=d_outer, hub=hub,
                              q=curve[0], dp=curve[1]))

    def mon(name, *b):
        u["monitors"][name] = b

    # ---------- frame ----------
    for x0 in (0, xp):
        for y0 in (0, 400):
            solid(x0, x0 + 20, y0, y0 + 20, 0, 525)
        for z0 in (0, 320, 505):
            solid(x0, x0 + 20, 20, 400, z0, z0 + 20)
    for y0 in (0, 400):
        for z0 in (0, 505):
            solid(20, xp, y0, y0 + 20, z0, z0 + 20)
    for y0 in (200, 285):
        solid(20, xp, y0, y0 + 20, 320, 340)
    for x0 in (20, 145):
        solid(x0, x0 + 20, 400, 420, 20, 505)              # radiator uprights
    solid(20, xp, 20, 400, 10, 20)                         # bottom plate
    solid(20, xp, 20, 400, 515, 525)                       # top acrylic (recessed)
    solid(-10, 0, 0, 420, 0, 525)                          # left acrylic panel
    solid(W, W + 10, 0, 420, 0, 525)                       # right acrylic panel
    grille("grille_L", 0, (-10, 0, 200, 350, 40, 160), 400.0)
    grille("grille_R_GPU", 0, (W, W + 10, 20, 300, 40, 190), 400.0)
    grille("grille_R_PSU", 0, (W, W + 10, 200, 340, 350, 480), 400.0)

    # ---------- front ----------
    solid(0, W, -10, 0, 20, 505)
    grille("front_brush_bottom", 1, (30, 180, -10, 0, 80, 120), 2500.0)
    grille("front_cards", 1, (240, 300, -10, 0, 40, 150), 1500.0)      # slots, at least 30% open
    grille("front_drives", 1, (30, 140, -10, 0, 170, 380), 1500.0)     # doors, at least 30% open
    grille("front_brush_top", 1, (230, 330, -10, 0, 400, 440), 2500.0)

    # ---------- board, RAM, block, SFP+ ----------
    solid(23.5, 328.5, 0, 244, 20, 30)
    solid(37, 178, 170, 210, 30, 60)
    solid(60, 155, 85, 165, 30, 90)
    heat("board", "board", (35, 185, 20, 140, 30, 80))
    solid(310, 320, 0, 140, 40, 110)
    heat("nic", "nic", (290, 310, 50, 110, 50, 100))

    # ---------- GPU (as in A, shifted) ----------
    solid(200, 210, 0, 320, 40, 170)
    solid(240, 250, 0, 320, 40, 170)
    porous("gpu_heatsink", (210, 240, 20, 320, 40, 160), d=(2e5, 2e6, 2e5), f=(20, 300, 10))
    heat("gpu", "gpu", (210, 240, 30, 310, 50, 150))
    for i, yc in enumerate((57, 160, 263)):
        fan("gpu%d" % (i + 1), 0, -1, (yc, 105), (240, 250, yc - 45, yc + 45, 60, 150), 90, 30, FAN_GPU)

    # ---------- side fan ----------
    if options.get("side", True):
        solid(310, 330, 150, 290, 40, 190)
        void(320, 330, 160, 280, 55, 175)
        fan("side", 0, -1, (220, 115), (310, 320, 150, 290, 45, 185), 134, 45, fan_extra)

    # ---------- fan behind the drive cage (behind the SATA plugs), blows to the rear ----------
    if options.get("hdd_fan"):
        solid(20, 160, 230, 250, 200, 340)
        void(30, 150, 240, 250, 210, 330)
        fan("hdd", 1, 1, (90, 270), (20, 160, 230, 240, 200, 340), 134, 45, fan_extra)

    # ---------- power supply (fan to the right, exhaust to the rear) ----------
    solid(170, 260, 190, 360, 340, 490)
    void(180, 250, 200, 350, 350, 480)
    porous("psu_core", (180, 250, 200, 350, 350, 480), f=(40, 40, 40))
    grille("psu_outlet", 1, (180, 250, 350, 360, 350, 480), 300.0)
    fan("psu", 0, -1, (275, 415), (250, 260, 210, 340, 350, 480), 130, 40, FAN_PSU)
    heat("psu", "psu", (190, 240, 210, 340, 360, 470))
    solid(200, 240, 360, 400, 370, 390)

    # ---------- HDD cage (drives lying flat) ----------
    porous("cage_low", (20, 140, 0, 190, 160, 170), f=(3000, 3000, 600))
    porous("cage_top", (20, 140, 0, 190, 380, 390), f=(3000, 3000, 600))
    porous("cage_right", (140, 150, 0, 190, 170, 380), f=(300, 3000, 3000))
    for i in range(4):
        z = 175 + i * 35
        solid(30, 132, 10, 157, z, z + 26)
    heat("hdd", "hdd", (30, 130, 10, 150, 170, 310))

    # ---------- screen, free pocket, mini PC, RPi ----------
    solid(150, 320, 0, 35, 180, 290)
    heat("lcd", "lcd", (150, 320, 40, 60, 190, 280))
    solid(150, 330, 0, 130, 310, 320)
    porous("shelf_mini", (20, 150, 0, 130, 380, 390), f=(5000, 5000, 1500))
    solid(20, 150, 0, 130, 390, 440)
    fan("minipc", 1, 1, (87, 415), (60, 110, 130, 140, 390, 440), 40, 0, FAN_SMALL)
    heat("minipc", "minipc", (50, 120, 140, 170, 390, 440))
    solid(170, 210, 10, 70, 390, 410)
    heat("rpi", "rpi", (170, 210, 10, 70, 410, 430))

    # ---------- switch, adapter shelf, power strip ----------
    solid(100, 330, 0, 130, 460, 500)
    heat("switch", "switch", (100, 330, 130, 160, 470, 500))
    porous("brick_shelf", (20, 170, 195, 345, 420, 430), f=(5000, 5000, 400))
    solid(30, 100, 200, 370, 430, 460)
    heat("brick_sw", "brick_sw", (30, 100, 200, 370, 460, 480))
    solid(110, 160, 200, 330, 430, 450)
    heat("brick_mini", "brick_mini", (110, 160, 200, 330, 450, 470))
    solid(110, 150, 340, 390, 430, 440)
    heat("brick_rpi", "brick_rpi", (110, 150, 340, 390, 440, 460))
    solid(287 + dx, 332 + dx, 375, 420, 60, 505)           # power strip

    # ---------- vertical radiator + pump ----------
    direction = options.get("direction", 1)
    solid(120, 180, 250, 310, 70, 120)                     # pump
    solid(20, 160, 350, 400, 100, 420)
    core = (30, 150, 370, 400, 120, 400)
    void(*core)
    porous("radiator", core, d=_only(1, 1.2e7), f=_core_drag(1))
    u["heat"].append(("radiator", core, powers["cpu"]))
    void(30, 150, 360, 370, 120, 400)                      # plenum behind the fans
    for i, zc in enumerate((188.5, 328.5)):
        fan("rad%d" % (i + 1), 1, direction, (92, zc), (20, 160, 350, 360, zc - 70, zc + 70), 134, 45, fan_radiator)

    # ---------- rear ----------
    solid(40, 145, 410, 420, 20, 100)                      # solid sheet below the radiator
    middle = (165, 287 + dx, 410, 420, 20, 345)
    if options.get("rear_fan"):
        solid(*middle)
        xc = (165 + 287 + dx) / 2
        solid(xc - 70, xc + 70, 375, 400, 60, 200)
        void(xc - 70, xc + 70, 385, 400, 75, 185)
        void(xc - 67, xc + 67, 400, 420, 63, 197)
        grille("grille_rear_fan", 1, (xc - 67, xc + 67, 410, 420, 63, 197), 400.0)
        fan("rear", 1, 1, (xc, 130), (xc - 70, xc + 70, 375, 385, 60, 200), 134, 45, fan_extra)
    elif options.get("mesh", True):
        grille("rear_mesh_middle", 1, middle, 400.0)
    else:
        solid(*middle)
    grille("rear_mesh_top", 1, (40, 145, 410, 420, 420, 505), 400.0)

    # ---------- measurement zones (same names as in A) ----------
    if direction > 0:
        mon("rad_inlet", 30, 150, 320, 350, 110, 410)
    else:
        mon("rad_inlet", 30, 150, 425, 455, 120, 400)
    mon("gpu_inlet", 250, 280, 20, 310, 70, 140)
    mon("psu_outlet", 180, 250, 360, 400, 400, 470)
    mon("board_vrm", 35, 185, 20, 200, 90, 130)
    mon("nic", 285, 305, 20, 140, 50, 100)
    mon("hdd", 30, 130, 10, 150, 170, 310)
    mon("lcd", 150, 320, 35, 70, 190, 280)
    mon("rpi", 160, 220, 0, 90, 390, 450)
    mon("minipc_inlet", 20, 150, 0, 130, 440, 460)
    mon("bricks", 20, 170, 200, 390, 430, 500)
    mon("switch", 100, 330, 130, 180, 460, 500)
    mon("top_rear", 40, xp - 10, 200, 380, 480, 505)
    mon("interior", 20, xp, 20, 400, 20, 505)
    return u
