#!/usr/bin/env python3
"""Markdown tables from results.json:  python table.py results.json [more.json] -- variant ..."""
import json
import sys

COLUMNS = [("T_GPU", "GPU*"), ("T_CPU", "CPU*"), ("T_HDD", "HDD*"), ("T_gpu_inlet", "GPU inlet"),
           ("T_rad_inlet", "radiator inlet"), ("T_interior", "mean inside"), ("T_psu_outlet", "PSU outlet"),
           ("T_nic", "SFP+"), ("T_switch", "switch"), ("T_bricks", "power adapters"), ("T_minipc_inlet", "mini PC"),
           ("T_rpi", "RPi")]

i = sys.argv.index("--")
data = {w["variant"]: w for p in sys.argv[1:i] for w in json.load(open(p, encoding="utf-8"))}
print("| Variant | " + " | ".join(n for _, n in COLUMNS) + " |")
print("|---" * (len(COLUMNS) + 1) + "|")
for v in sys.argv[i + 1:]:
    print("| `%s` | " % v + " | ".join("%.0f" % data[v][k] for k, _ in COLUMNS) + " |")
