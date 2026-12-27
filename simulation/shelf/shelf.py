"""Power adapter shelf (ABS), first design: deflection and stress.

A: beam with a joint in the middle. B: finite element plate (ACM element). Run: python shelf.py
"""
import numpy as np

G = 9.81
# ---------- assumptions (ABS print, flat on the bed) ----------
E = {"23 C short term": 2000.0, "50 C short term": 1700.0, "50 C after years": 800.0, "pessimistic": 600.0}  # MPa
SIGMA_ALLOW = 8.0                # MPa, long term at 50 C, in the layer plane
RHO_ABS = 1.04e-6                # kg/mm3
MASSES = dict(sw=1.2, mini=0.6, rpi=0.15, cables=0.6)   # kg
NU = 0.35


# ================= A: beam along X, supported on the hangers =================
def shelf_a(factor=1.0, reinforced=False):
    x0, x1 = 29.0, 456.5                     # hanger screws
    lo, hi = 23.0, 462.5
    # cross section at the slots: 37 mm of the 150 mm plate + two 3 x 20 side walls
    parts = [(37, 3, 1.5), (3, 20, 13), (3, 20, 13)]        # (b, h, centre z)
    area = sum(b * h for b, h, _ in parts)
    zc = sum(b * h * z for b, h, z in parts) / area
    I = sum(b * h ** 3 / 12 + b * h * (z - zc) ** 2 for b, h, z in parts)
    sw0 = 24 + (485.5 - 48 - 226)
    x = np.linspace(x0, x1, 4001)
    loads = [(MASSES["sw"], sw0 + 28, sw0 + 198), (MASSES["mini"], sw0 + 48, sw0 + 178), (MASSES["rpi"], 60, 112),
             (MASSES["cables"] * 2 / 3, sw0 + 28, sw0 + 198), (MASSES["cables"] / 3, lo, hi)]
    own_mass = RHO_ABS * (439.5 * 150 * 3 * 0.75 + 2 * 439.5 * 3 * 20)
    loads.append((own_mass, lo, hi))
    q = np.zeros_like(x)
    for m, a, b in loads:
        k = m * (1 if (m == own_mass) else factor)
        mask = (x >= a) & (x <= b)
        q[mask] += k * G / (x[mask][-1] - x[mask][0])
    dx = x[1] - x[0]
    cum = lambda f: np.concatenate(([0], np.cumsum((f[1:] + f[:-1]) / 2) * dx))
    V0 = cum(q)
    M0 = cum(V0)
    R_l = M0[-1] / (x1 - x0)
    R_r = V0[-1] - R_l
    M = R_l * (x - x0) - M0                  # Nmm
    im = int(np.argmin(abs(x - 242.75)))
    M_joint = M[im]

    def deflection(EI):
        th = cum(-M / EI)
        w = cum(th)
        return w - w[-1] * (x - x0) / (x1 - x0)      # positive = down

    out = dict(own_mass=own_mass, I=I, zc=zc, R_l=R_l, R_r=R_r, Mmax=M.max(), M_joint=M_joint,
               sig_wall=M.max() * (23 - zc) / I, sig_bottom=M.max() * zc / I)
    # joint: M3 screws at z = 8 mm from the bottom, end faces bear at the top of the walls (arm 13 mm; 10 mm without)
    out["F_screw"] = (M_joint / (2 * 13), M_joint / (2 * 10))
    out["bearing"] = tuple(F / (3.0 * 3.0) for F in out["F_screw"])
    # plate end between wall and hanger: 23.5 mm cantilever, t = 3, width 50
    F_w = R_r / 2
    out["sig_end"] = F_w * 23.5 / (50 * 3 ** 2 / 6)
    # hanger: 3 x 24 wall, eccentricity 7.5 mm; corner concentration x2
    out["sig_hanger"] = 2 * (F_w / 72 + F_w * 7.5 / (24 * 3 ** 2 / 6))
    out["w"] = {}
    for n, e in E.items():
        if reinforced:       # 2 x aluminium flat bar 20 x 2 along the walls, the bar carries the joint
            EI = e * I + 2 * 69000 * 2 * 20 ** 3 / 12
        else:
            EI = e * I
        beam = deflection(EI).max()
        # 0.2 mm play at the lower joint screw + hole deformation (screw/hole, both sides of the joint)
        play = 0.0 if reinforced else 0.2 / 13 * (x1 - x0) / 4
        compliance = 0.0 if reinforced else 2 * out["F_screw"][0] / (e * 3.0) / 13 * (x1 - x0) / 4
        end = F_w * 23.5 ** 3 / (3 * e * 50 * 27 / 12)
        hanger = F_w * 7.5 * 95 / (4 * e * 24 * 27 / 12) * 7.5
        out["w"][n] = dict(beam=beam, joint=play + compliance, supports=end + hanger,
                           total=beam + play + compliance + end + hanger)
    return out


# ================= B: plate on 4 supports, FEM =================
def _basis(x, y, dx=0, dy=0):
    powers = [(0, 0), (1, 0), (0, 1), (2, 0), (1, 1), (0, 2), (3, 0), (2, 1), (1, 2), (0, 3), (3, 1), (1, 3)]
    out = []
    for i, j in powers:
        if i < dx or j < dy:
            out.append(0.0)
            continue
        c = 1.0
        for k in range(dx):
            c *= i - k
        for k in range(dy):
            c *= j - k
        out.append(c * x ** (i - dx) * y ** (j - dy))
    return np.array(out)


def element(a, b, D, q=1.0):
    """Stiffness and load of an a x b element (w, wx, wy at 4 nodes)."""
    nodes = [(0, 0), (a, 0), (a, b), (0, b)]
    C = np.array([r for x, y in nodes for r in (_basis(x, y), _basis(x, y, 1, 0), _basis(x, y, 0, 1))])
    Ci = np.linalg.inv(C)
    Dm = D * np.array([[1, NU, 0], [NU, 1, 0], [0, 0, (1 - NU) / 2]])
    g, wg = np.polynomial.legendre.leggauss(4)
    K, f = np.zeros((12, 12)), np.zeros(12)
    for gx, wx in zip(g, wg):
        for gy, wy in zip(g, wg):
            x, y, weight = (gx + 1) * a / 2, (gy + 1) * b / 2, wx * wy * a * b / 4
            B = np.array([_basis(x, y, 2, 0), _basis(x, y, 0, 2), 2 * _basis(x, y, 1, 1)]) @ Ci
            K += B.T @ Dm @ B * weight
            f += _basis(x, y) @ Ci * q * weight
    Bs = np.array([_basis(a / 2, b / 2, 2, 0), _basis(a / 2, b / 2, 0, 2), 2 * _basis(a / 2, b / 2, 1, 1)]) @ Ci
    return K, f, Dm @ Bs


def beam_element(L, EI):
    return EI / L ** 3 * np.array([[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L],
                                   [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]])


def test_plate():
    """Simply supported square plate against the textbook solution."""
    n, a, D = 12, 120.0, 1000.0
    h = a / n
    K0, f0, _ = element(h, h, D, q=0.01)
    N = (n + 1) ** 2
    K, f = np.zeros((3 * N, 3 * N)), np.zeros(3 * N)
    for j in range(n):
        for i in range(n):
            w = [j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i]
            d = [3 * k + s for k in w for s in range(3)]
            K[np.ix_(d, d)] += K0
            f[d] += f0
    edge = [3 * (j * (n + 1) + i) for j in range(n + 1) for i in range(n + 1) if i in (0, n) or j in (0, n)]
    free = np.setdiff1d(np.arange(3 * N), edge)
    u = np.zeros(3 * N)
    u[free] = np.linalg.solve(K[np.ix_(free, free)], f[free])
    theory = 0.00406 * 0.01 * a ** 4 / D
    assert abs(u[0::3].max() / theory - 1) < 0.03, (u[0::3].max(), theory)


def shelf_b(E_mpa, factor=1.0, leg=None, h=5.0, patches=True, rib_y=None, t=3.0):
    X0, X1, Y0, Y1 = 23.3, 168.0, 195.0, 396.0
    nx, ny = int(round((X1 - X0) / h)), int(round((Y1 - Y0) / h))
    a, b = (X1 - X0) / nx, (Y1 - Y0) / ny
    D = E_mpa * t ** 3 / (12 * (1 - NU ** 2))
    K0, f0, S0 = element(a, b, D)
    slots = [(45, 205, 230), (45, 252, 316), (45, 340, 385), (62, 205, 230), (62, 252, 316), (62, 340, 385),
             (79, 205, 230), (79, 252, 316), (79, 340, 385), (95, 368, 390), (120, 206, 224), (135, 206, 224),
             (150, 206, 224), (120, 242, 284), (135, 242, 284), (150, 242, 280), (128, 304, 345)]
    bricks = [(30, 100, 195, 365, MASSES["sw"]), (108, 163, 200, 330, MASSES["mini"]), (110, 146, 340, 392, MASSES["rpi"]),
              (X0, X1, Y0, Y1, MASSES["cables"])]
    el_area = a * b
    xc, yc = X0 + a * (np.arange(nx) + .5), Y0 + b * (np.arange(ny) + .5)
    XC, YC = np.meshgrid(xc, yc)
    q = np.full(XC.shape, RHO_ABS * t * G)
    for xa, xb, ya, yb, m in bricks:
        mask = (XC >= xa) & (XC <= xb) & (YC >= ya) & (YC <= yb)
        q[mask] += m * factor * G / (mask.sum() * el_area)
    k = np.ones(XC.shape)                     # relative stiffness: 7 mm slots weaken the element
    for sx, ya, yb in slots:
        share = np.clip(np.minimum(XC + a / 2, sx + 3.5) - np.maximum(XC - a / 2, sx - 3.5), 0, None) / a
        k[(YC >= ya) & (YC <= yb)] -= share[(YC >= ya) & (YC <= yb)]
    k = np.clip(k, 0.05, 1)
    N = (nx + 1) * (ny + 1)
    K, f = np.zeros((3 * N, 3 * N)), np.zeros(3 * N)
    idx = lambda i, j: j * (nx + 1) + i
    dofs = {}
    for j in range(ny):
        for i in range(nx):
            d = [3 * n_ + s for n_ in (idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)) for s in range(3)]
            dofs[i, j] = d
            K[np.ix_(d, d)] += K0 * k[j, i]
            f[d] += f0 * q[j, i]
    xs, ys = X0 + a * np.arange(nx + 1), Y0 + b * np.arange(ny + 1)
    # 3 x 11 ribs pointing down: front (along X) and right edge (along Y)
    EI = E_mpa * 1400.0
    ribs = []
    for i in range(nx):
        if xs[i] >= 36 - a / 2:
            d = [3 * idx(i, 0), 3 * idx(i, 0) + 1, 3 * idx(i + 1, 0), 3 * idx(i + 1, 0) + 1]
            K[np.ix_(d, d)] += beam_element(a, EI)
            ribs.append((d, a))
    for j in range(ny):
        if ys[j + 1] <= 366 + b / 2:
            d = [3 * idx(nx, j), 3 * idx(nx, j) + 2, 3 * idx(nx, j + 1), 3 * idx(nx, j + 1) + 2]
            K[np.ix_(d, d)] += beam_element(b, EI)
            ribs.append((d, b))
    if rib_y:        # extra 3 x 11 rib under the plate along X (hanger to leg)
        j = int(np.argmin(abs(ys - rib_y)))
        for i in range(nx):
            if 34 - a / 2 <= xs[i] <= 150:
                d = [3 * idx(i, j), 3 * idx(i, j) + 1, 3 * idx(i + 1, j), 3 * idx(i + 1, j) + 1]
                K[np.ix_(d, d)] += beam_element(a, EI)
                ribs.append((d, a))
    supports = [(26.7, 217), (26.7, 355), (158, 295), (154.5, 396)] + ([leg] if leg else [])
    # supports as areas (hanger feet, leg head, rear tab) or as points at the screw centres
    areas = [(23.3, 34, 205, 229), (23.3, 34, 343, 367), (150, 166, 288, 302), (147, 162, 392, 396)]
    groups = [[(i, j) for j in range(ny + 1) for i in range(nx + 1)
               if xa - 1 <= xs[i] <= xb + 1 and ya - 1 <= ys[j] <= yb + 1] for xa, xb, ya, yb in areas] if patches else []
    if leg:
        groups.append([(int(np.argmin(abs(xs - leg[0]))), int(np.argmin(abs(ys - leg[1]))))])
    if not patches:
        groups = [[(int(np.argmin(abs(xs - px))), int(np.argmin(abs(ys - py))))] for px, py in supports]
    fixed = [3 * idx(i, j) for g_ in groups for i, j in g_]
    free = np.setdiff1d(np.arange(3 * N), fixed)
    u = np.zeros(3 * N)
    u[free] = np.linalg.solve(K[np.ix_(free, free)], f[free])
    w = u[0::3].reshape(ny + 1, nx + 1)
    sig = np.zeros(XC.shape)
    for (i, j), d in dofs.items():
        M = S0 @ u[d]                        # moments per unit length (full thickness)
        mid, r = (M[0] + M[1]) / 2, np.hypot((M[0] - M[1]) / 2, M[2])
        sig[j, i] = 6 * max(abs(mid + r), abs(mid - r)) / t ** 2
    for px, py in supports:                  # singularity at the supports
        sig[np.hypot(XC - px, YC - py) < 20] = 0
    js, is_ = np.unravel_index(np.argmax(sig), sig.shape)
    sig_rib = 0.0
    for d, L in ribs:
        v = u[d]
        for s in (0.0, L):
            curv = (-6 / L ** 2 + 12 * s / L ** 3) * v[0] + (-4 / L + 6 * s / L ** 2) * v[1] + \
                   (6 / L ** 2 - 12 * s / L ** 3) * v[2] + (-2 / L + 6 * s / L ** 2) * v[3]
            sig_rib = max(sig_rib, abs(E_mpa * curv * 10.0))
    j, i = np.unravel_index(np.argmax(w), w.shape)
    F = K @ u - f
    return dict(w=w.max(), where=(round(float(xs[i])), round(float(ys[j]))), w_min=w.min(), sig=sig.max(),
                sig_where=(round(float(xc[is_])), round(float(yc[js]))), sig_rib=sig_rib,
                reactions=[round(float(F[[3 * idx(i, j) for i, j in g_]].sum()), 1) for g_ in groups],
                mass=float((q * el_area).sum() / G))


if __name__ == "__main__":
    test_plate()
    for factor in (1.0, 1.5):
        for reinforced in (False, True):
            r = shelf_a(factor, reinforced)
            print("\nA masses x%.1f %s" % (factor, "REINFORCED" if reinforced else "as designed"))
            print("  own mass %.2f kg I %.0f R %.1f/%.1f N M %.0f Mjoint %.0f Nmm sig %.1f/%.1f end %.1f hanger %.1f MPa" % (
                r["own_mass"], r["I"], r["R_l"], r["R_r"], r["Mmax"], r["M_joint"], r["sig_wall"], r["sig_bottom"],
                r["sig_end"], r["sig_hanger"]))
            print("  joint screw %.0f-%.0f N, bearing %.1f-%.1f MPa" % (r["F_screw"] + r["bearing"]))
            for n, d in r["w"].items():
                print("  %-17s beam %.2f joint %.2f supports %.2f total %.2f mm" % (n, d["beam"], d["joint"], d["supports"], d["total"]))
    for factor in (1.0, 1.5):
        print("\nB masses x%.1f" % factor)
        for n, e in E.items():
            for patches in (True, False):
                r = shelf_b(e, factor, patches=patches)
                print("  %-17s %-6s w %.2f mm at %s min %.2f sig %.1f at %s rib %.1f MPa reactions %s" % (
                    n, "areas" if patches else "points", r["w"], r["where"], r["w_min"], r["sig"], r["sig_where"],
                    r["sig_rib"], r["reactions"]))
    print("B 4 mm mesh:", {k: v for k, v in shelf_b(800, h=4.0).items() if k in ("w", "sig")})
    print("B reinforcement: extra support (leg) under the switch adapter")
    for leg in ((65, 290), (30, 290), (90, 290), (65, 270)):
        for factor in (1.0, 1.5):
            r = shelf_b(800, factor, leg=leg)
            print("  leg %s x%.1f w %.2f mm at %s sig %.1f at %s" % (leg, factor, r["w"], r["where"], r["sig"], r["sig_where"]))
    print("B reinforcement: 3 x 11 cross rib at y = 290")
    for patches in (True, False):
        for factor in (1.0, 1.5):
            r = shelf_b(800, factor, patches=patches, rib_y=290)
            print("  %s x%.1f w %.2f mm sig %.1f rib %.1f" % ("areas" if patches else "points", factor, r["w"], r["sig"], r["sig_rib"]))
