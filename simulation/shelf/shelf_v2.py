"""Shelves v2: thicker plate; version A also gets two walls with sloped ends. FEM from shelf.py.

Run: python -u shelf_v2.py
"""
import numpy as np

from shelf import E, MASSES, RHO_ABS, G, NU, element, beam_element, shelf_b

X0, X1, Y0, Y1 = 26.0, 459.5, 155.0, 312.0
JOINT_X, JOINT = 290.0, -1000.0    # joint of the two plate halves; the walls are one piece each
SLOPE = 0.5                        # the wall grows 1 mm per 2 mm from its end


def solve_a(Em, factor=1.0, t=8.0, H=35.0, h0=12.0, s=5.0, window=False):
    nx, ny = int(round((X1 - X0) / s)), int(round((Y1 - Y0) / s))
    a, b = (X1 - X0) / nx, (Y1 - Y0) / ny
    K0, f0, S0 = element(a, b, Em * t ** 3 / (12 * (1 - NU ** 2)))
    xs, ys = X0 + a * np.arange(nx + 1), Y0 + b * np.arange(ny + 1)
    XC, YC = np.meshgrid(xs[:-1] + a / 2, ys[:-1] + b / 2)
    loads = [(263.5, 433.5, 165, 235, MASSES["sw"]), (283.5, 413.5, 243, 298, MASSES["mini"]),
             (60, 112, 165, 201, MASSES["rpi"]), (260, 440, 165, 298, MASSES["cables"] * 2 / 3),
             (X0, X1, Y0, Y1, MASSES["cables"] / 3)]
    q = np.full(XC.shape, RHO_ABS * t * G)
    for xa, xb, ya, yb, m in loads:
        w = (XC >= xa) & (XC <= xb) & (YC >= ya) & (YC <= yb)
        q[w] += m * factor * G / (w.sum() * a * b)
    k = np.ones(XC.shape)
    k[abs(XC - JOINT_X) < a / 2 + 0.1] = 0.02
    N = (nx + 1) * (ny + 1)
    K, f = np.zeros((3 * N, 3 * N)), np.zeros(3 * N)
    idx = lambda i, j: j * (nx + 1) + i
    el = {}
    for j in range(ny):
        for i in range(nx):
            d = [3 * n + c for n in (idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)) for c in range(3)]
            el[i, j] = d
            K[np.ix_(d, d)] += K0 * k[j, i]
            f[d] += f0 * q[j, i]
    beams = []
    for y, width in ((160.0, 8.0), (305.0, 10.0)):
        j = int(np.argmin(abs(ys - y)))
        for i in range(nx):
            xm = xs[i] + a / 2
            h = min(H, h0 + SLOPE * min(xm - X0, X1 - xm))
            if window and y == 160.0 and 298 <= xm <= 326:
                h = H - 16.5
            I = 0.0 if abs(xm - JOINT) < 12 else width * h ** 3 / 12
            d = [3 * idx(i, j), 3 * idx(i, j) + 1, 3 * idx(i + 1, j), 3 * idx(i + 1, j) + 1]
            if I:
                K[np.ix_(d, d)] += beam_element(a, Em * I)
            f[d] += RHO_ABS * width * h * G * a * np.array([0.5, a / 12, 0.5, -a / 12])
            beams.append((d, h, I))
    supports = [(31, 160), (31, 170), (31, 295), (31, 305), (454.5, 160), (454.5, 170), (454.5, 295), (454.5, 305)]
    fixed = sorted({3 * idx(int(np.argmin(abs(xs - x))), int(np.argmin(abs(ys - y)))) for x, y in supports})
    free = np.setdiff1d(np.arange(3 * N), fixed)
    u = np.zeros(3 * N)
    u[free] = np.linalg.solve(K[np.ix_(free, free)], f[free])
    w = u[0::3]
    R = -(K[fixed] @ u - f[fixed])
    F = R.sum() / 4 * 1.35                  # the most loaded hanger
    hanger = F * 9.0 * 126 / (4 * Em * 24 * 6 ** 3 / 12) * 9.0
    sig_wall = max(Em * abs(u[d[3]] - u[d[1]]) / a * h / 2 for d, h, I in beams if I)
    sig_plate = 0.0
    for (i, j), d in el.items():
        if abs(XC[j, i] - JOINT_X) < 15:
            M = S0 @ u[d]
            sig_plate = max(sig_plate, 6 * abs(M[0]) / t ** 2)
    jj, ii = np.unravel_index(np.argmax(w.reshape(ny + 1, nx + 1)), (ny + 1, nx + 1))
    return dict(total=w.max() + hanger, where=(round(float(xs[ii])), round(float(ys[jj]))), sig_wall=sig_wall,
                sig_joint=sig_plate, F=F)


if __name__ == "__main__":
    print("A: plate 8, walls 35 (8 and 10 mm)")
    for factor in (1.0, 1.5):
        for n, e in E.items():
            r = solve_a(e, factor)
            print("  x%.1f %-17s %.2f mm; wall %.1f, plate %.1f MPa" % (factor, n, r["total"], r["sig_wall"],
                                                                        r["sig_joint"]), flush=True)
    print("  with a cable window: %.2f mm" % solve_a(800, window=True)["total"])
    print("B: plate 6")
    for factor in (1.0, 1.5):
        for n, e in E.items():
            r, p = shelf_b(e, factor, t=6.0), shelf_b(e, factor, t=6.0, patches=False)
            print("  x%.1f %-17s %.2f / %.2f mm, %.1f / %.1f MPa" % (factor, n, r["w"], p["w"], r["sig"], p["sig"]))
