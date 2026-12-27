#!/usr/bin/env python3
"""Results and pictures from solved variants (needs numpy + matplotlib).

  python3 post.py <cases_dir> <output_dir> <variant> [<variant> ...]
Writes results.json, results.csv, images/<variant>.png, comparison.png, convergence.png.
"""
import csv
import importlib
import json
import os
import re
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rackcfd as rc  # noqa: E402

# ---------- component temperature models (assumptions, not simulated) ----------
R_GPU = 0.14      # [K/W] GPU core - inlet air, at Q_GPU_REF
Q_GPU_REF = 0.045  # [m3/s]
UA_REF, Q_REF = 28.0, 0.055   # 280 radiator: UA [W/K] at air flow Q_REF
R_CPU = 0.17      # [K/W] CPU core - coolant
R_HDD = 1.0       # [K/W] drive - surrounding air


def last_time(case):
    times = [d for d in os.listdir(case) if d.isdigit() and d != "0"]
    return max(times, key=int)


def read_field(path, components):
    t = open(path).read()
    m = re.search(r"internalField\s+nonuniform\s+List<\w+>\s*\n(\d+)\s*\n\(\n", t)
    n = int(m.group(1))
    end = t.index("\n)", m.end() - 1)
    data = np.array(t[m.end():end].replace("(", " ").replace(")", " ").split(), float)
    return data.reshape(n, components) if components > 1 else data


def read_series(case, function):
    """Rows (time, values...) from a function object file."""
    base = os.path.join(case, "postProcessing", function)
    rows = []
    for time in sorted(os.listdir(base), key=float):
        for name in os.listdir(os.path.join(base, time)):
            for line in open(os.path.join(base, time, name)):
                if not line.startswith("#") and line.strip():
                    rows.append([float(v) for v in line.split()])
    return np.array(rows)


class Case:
    def __init__(self, path):
        self.info = json.load(open(os.path.join(path, "info.json")))
        mod = importlib.import_module(self.info["layout"])
        self.u = mod.layout(mod.VARIANTS[self.info["variant"]][1])
        self.s = rc.Mesh(self.info["h"], self.u.get("core", rc.CORE))
        self.fluid, self.porous, _, self.fans = rc.masks(self.u, self.s)
        t = os.path.join(path, last_time(path))
        n = len(self.s.c[0])
        self.T = np.full(n, np.nan)
        self.U = np.zeros((n, 3))
        self.T[self.fluid] = read_field(os.path.join(t, "TMean"), 1) - 273.15
        self.U[self.fluid] = read_field(os.path.join(t, "UMean"), 3)
        c = read_field(os.path.join(t, "C"), 3)
        error = max(np.abs(c[:, i] * 1000 - self.s.c[i][self.fluid]).max() for i in range(3))
        assert error < 0.6, "cell order does not match the mesh (%.2f mm)" % error
        dx, dy, dz = [np.diff(a) / 1000 for a in self.s.x]
        self.V = (dz[:, None, None] * dy[None, :, None] * dx[None, None, :]).ravel()
        self.path = path

    def mean(self, mask):
        m = mask & self.fluid
        return float((self.T[m] * self.V[m]).sum() / self.V[m].sum())

    def flow_rate(self, w):
        m = self.fans[w["name"]]
        a = w["axis"]
        i = np.unravel_index(np.flatnonzero(m), (self.s.n[2], self.s.n[1], self.s.n[0]))[2 - a]
        thickness = (self.s.x[a][i.max() + 1] - self.s.x[a][i.min()]) / 1000
        return float(w["sign"] * (self.U[m, a] * self.V[m]).sum() / thickness)

    def heat_flux(self, off):
        """Heat carried by the air through a control surface `off` cells inside the boundary [W].

        From the averaged UMean, TMean (no turbulent diffusion). The outer boundary itself is unusable:
        the flow there oscillates from iteration to iteration.
        """
        nx, ny, nz = self.s.n
        T = np.nan_to_num(self.T, nan=22.0).reshape(nz, ny, nx) - (rc.TAMB - 273.15)
        U = self.U.reshape(nz, ny, nx, 3)
        dx, dy, dz = [np.diff(a) / 1000 for a in self.s.x]
        i0, i1, j0, j1, k1 = off, nx - off, off, ny - off, nz - off
        q = 0.0
        for i, z in ((i0, -1), (i1, 1)):
            q += z * (0.25 * (U[:k1, j0:j1, i - 1, 0] + U[:k1, j0:j1, i, 0]) * (T[:k1, j0:j1, i - 1] + T[:k1, j0:j1, i])
                      * dz[:k1, None] * dy[None, j0:j1]).sum()
        for j, z in ((j0, -1), (j1, 1)):
            q += z * (0.25 * (U[:k1, j - 1, i0:i1, 1] + U[:k1, j, i0:i1, 1]) * (T[:k1, j - 1, i0:i1] + T[:k1, j, i0:i1])
                      * dz[:k1, None] * dx[None, i0:i1]).sum()
        q += (0.25 * (U[k1 - 1, j0:j1, i0:i1, 2] + U[k1, j0:j1, i0:i1, 2]) * (T[k1 - 1, j0:j1, i0:i1] + T[k1, j0:j1, i0:i1])
              * dy[j0:j1, None] * dx[None, i0:i1]).sum()
        return float(rc.RHO * rc.CP * q)

    def results(self):
        u, powers = self.u, self.u["powers"]
        w = dict(variant=self.info["variant"], description=self.info["description"], power_W=self.info["power"])
        mon = {n: self.mean(self.s.in_box(b)) for n, b in u["monitors"].items()}
        w.update({"T_" + n: v for n, v in mon.items()})
        q = {x["name"]: self.flow_rate(x) for x in u["fans"]}
        w["fans_m3h"] = {n: round(v * 3600, 1) for n, v in q.items()}

        q_rad = sum(v for n, v in q.items() if n.startswith("rad"))
        p = powers["cpu"]
        mcp = rc.RHO * rc.CP * max(q_rad, 1e-4)
        eps = 1 - np.exp(-UA_REF * (max(q_rad, 1e-4) / Q_REF) ** 0.6 / mcp)
        w["Q_radiator_m3h"] = q_rad * 3600
        w["T_coolant"] = mon["rad_inlet"] + p / (eps * mcp)
        w["T_CPU"] = w["T_coolant"] + R_CPU * p

        q_gpu = sum(v for n, v in q.items() if n.startswith("gpu"))
        w["Q_GPU_m3h"] = q_gpu * 3600
        w["T_GPU"] = mon["gpu_inlet"] + R_GPU * powers["gpu"] * (Q_GPU_REF / max(q_gpu, 1e-3)) ** 0.5
        w["T_HDD"] = mon["hdd"] + R_HDD * powers["hdd"] / 4
        m = self.s.in_box(u["monitors"]["interior"]) & self.fluid
        w["T_max"] = float(self.T[m].max())
        w["T_max_99"] = float(np.percentile(self.T[m], 99))

        q_box = [self.heat_flux(off) for off in (2, 4, 6, 8)]
        w["balance_outflow_W"] = float(np.mean(q_box))
        w["balance_error_pct"] = float(100 * (np.mean(q_box) - self.info["power"]) / self.info["power"])
        w["balance_spread_W"] = float(np.std(q_box))

        probes = read_series(self.path, "probes")
        it, v = probes[:, 0], probes[:, 1:]
        half = (it[-1] - min(900, it[-1] // 2)) / 2   # two halves of the averaging window
        a = v[it > it[-1] - half]
        b = v[(it > it[-1] - 2 * half) & (it <= it[-1] - half)]
        drift = np.abs(a.mean(0) - b.mean(0))
        amp = a.std(0)
        w["conv_drift_max_K"] = float(drift.max())
        w["conv_oscillation_max_K"] = float(amp.max())
        w["conv_worst"] = self.info["monitors"][int(np.argmax(drift + amp))]
        w["_probes"] = (it, v)
        return w

    # ---------- pictures ----------
    def section(self, ax, axis_n, mm, title, vmax):
        nx, ny, nz = self.s.n
        T = self.T.reshape(nz, ny, nx)
        U = self.U.reshape(nz, ny, nx, 3)
        k = int(np.searchsorted(self.s.x[axis_n], mm) - 1)
        others = [i for i in range(3) if i != axis_n]   # (horizontal, vertical)
        idx = [slice(None)] * 3
        idx[2 - axis_n] = k
        t, vel = T[tuple(idx)], U[tuple(idx)]
        a, b = self.s.x[others[0]], self.s.x[others[1]]
        cm = ax.pcolormesh(a, b, np.ma.masked_invalid(t), cmap="turbo", vmin=22, vmax=vmax)
        ax.set_facecolor("#555555")
        ac, bc = (a[1:] + a[:-1]) / 2, (b[1:] + b[:-1]) / 2
        ga = np.linspace(max(ac[0], -100), min(ac[-1], 640), 90)
        gb = np.linspace(max(bc[0], -15), min(bc[-1], 700), 90)
        if others[0] == 0:
            ga = np.linspace(max(ac[0], -100), min(ac[-1], self.s.x[0][-1] - 200), 90)

        def interp(field2d):
            tmp = np.array([np.interp(ga, ac, row) for row in field2d])
            return np.array([np.interp(gb, bc, col) for col in tmp.T]).T

        ax.streamplot(ga, gb, interp(vel[..., others[0]]), interp(vel[..., others[1]]), color="k",
                      linewidth=0.5, density=1.4, arrowsize=0.6)
        limits = [(-100, self.s.x[0][-1] - 200), (-60, 640), (-20, 700)]
        ax.set_xlim(*limits[others[0]])
        ax.set_ylim(*limits[others[1]])
        ax.set_aspect("equal")
        ax.set_title(title, fontsize=9)
        ax.set_xlabel("XYZ"[others[0]] + " [mm]", fontsize=8)
        ax.set_ylabel("XYZ"[others[1]] + " [mm]", fontsize=8)
        ax.tick_params(labelsize=7)
        return cm

    def picture(self, path, vmax=60):
        fig, axs = plt.subplots(2, 3, figsize=(16, 11), constrained_layout=True)
        views = self.u.get("sections") or [(0, 365, "side: through GPU (x=365)"), (0, 235, "side: block, radiator (x=235)"),
                 (0, 75, "side: PSU, drives (x=75)"), (1, 265, "from front: y=265 (PSU, GPU outlet)"),
                 (2, 105, "from top: z=105 (GPU, PSU)"), (2, 305, "from top: z=305 (drives, screen)")]
        for ax, (o, mm, title) in zip(axs.ravel(), views):
            cm = self.section(ax, o, mm, title, vmax)
        fig.colorbar(cm, ax=axs, label="air temperature [°C] (ambient 22)", shrink=0.8)
        fig.suptitle("%s: %s (front = small Y)" % (self.info["variant"], self.info["description"]), fontsize=11)
        fig.savefig(path, dpi=90)
        plt.close(fig)


COLUMNS = [("T_CPU", "CPU (est.)"), ("T_coolant", "coolant"), ("T_rad_inlet", "radiator inlet"), ("T_GPU", "GPU (est.)"),
           ("T_gpu_inlet", "GPU inlet"), ("T_HDD", "HDD (est.)"), ("T_psu_outlet", "PSU outlet"), ("T_nic", "SFP+"),
           ("T_board_vrm", "VRM/board"), ("T_minipc_inlet", "mini PC"), ("T_rpi", "RPi"), ("T_bricks", "power adapters"),
           ("T_switch", "switch"), ("T_interior", "mean inside")]


def main():
    cases, out, variants = sys.argv[1], sys.argv[2], sys.argv[3:]
    os.makedirs(os.path.join(out, "images"), exist_ok=True)
    everything = []
    for v in variants:
        try:
            p = Case(os.path.join(cases, v))
            w = p.results()
            p.picture(os.path.join(out, "images", v + ".png"))
            everything.append(w)
            print("%-19s CPU %.0f GPU %.0f HDD %.0f inside %.1f balance %+.1f%% drift %.2f osc %.2f (%s)" % (
                v, w["T_CPU"], w["T_GPU"], w["T_HDD"], w["T_interior"], w["balance_error_pct"],
                w["conv_drift_max_K"], w["conv_oscillation_max_K"], w["conv_worst"]))
        except Exception as e:  # one broken variant does not block the rest
            print("FAILED", v, repr(e))

    n = len(everything)
    fig, axs = plt.subplots(n, 1, figsize=(10, 1.7 * n), sharex=True, constrained_layout=True, squeeze=False)
    for ax, w in zip(axs[:, 0], everything):
        it, v = w.pop("_probes")
        ax.plot(it, v - 273.15, lw=0.7)
        ax.set_title(w["variant"], fontsize=9)
        ax.set_ylabel("°C")
    axs[-1, 0].set_xlabel("iteration")
    fig.savefig(os.path.join(out, "convergence.png"), dpi=70)
    plt.close(fig)

    fig, axs = plt.subplots(1, 4, figsize=(16, 0.42 * n + 1.5), sharey=True, constrained_layout=True)
    for ax, (key, title) in zip(axs, [("T_CPU", "CPU (est.)"), ("T_GPU", "GPU (est.)"), ("T_HDD", "HDD (est.)"),
                                      ("T_interior", "mean inside air")]):
        val = [w[key] for w in everything]
        ax.barh(range(n), val, color=["#d62728" if w["variant"] in ("baseline", "B1") else "#1f77b4" for w in everything])
        for i, x in enumerate(val):
            ax.text(x, i, " %.1f" % x, va="center", fontsize=8)
        ax.set_xlim(min(val) - 8, max(val) + 7)
        ax.set_title(title + " [°C]")
    axs[0].set_yticks(range(n), [w["variant"] for w in everything])
    axs[0].invert_yaxis()
    fig.savefig(os.path.join(out, "comparison.png"), dpi=90)

    json.dump(everything, open(os.path.join(out, "results.json"), "w"), indent=1, ensure_ascii=False)
    with open(os.path.join(out, "results.csv"), "w", newline="", encoding="utf-8-sig") as f:
        z = csv.writer(f)
        z.writerow(["variant"] + [t for _, t in COLUMNS] + ["balance %", "drift K"])
        for w in everything:
            z.writerow([w["variant"]] + ["%.1f" % w[k] for k, _ in COLUMNS]
                       + ["%.1f" % w["balance_error_pct"], "%.2f" % w["conv_drift_max_K"]])


if __name__ == "__main__":
    main()
