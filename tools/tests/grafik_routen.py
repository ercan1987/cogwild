"""Wegpunkte für tools/tests/grafik_lauf.tscn aus dem Plan der Grafikprobe: Hauptweg, Wendeltreppe am Riesenbaum, Brückenroute.
Ausgabe: drei Zeilen mit Punkten "x,höhe,z" in Spielkoordinaten. Nach jeder Änderung am Gelände neu erzeugen:
    python3 tools/tests/grafik_routen.py > routen.txt
    godot --headless --path . res://tools/tests/grafik_lauf.tscn -- $(sed -n 1p routen.txt)      # 2p = Treppe, 3p = Brücken"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../blender/umwelt"))
sys.path.insert(0, os.path.join(HERE, "../blender"))
import numpy as np
import probe_plan as plan
from felder import polyline
import orte

def fmt(pts):
    return " ".join("%.2f,%.2f,%.2f" % (x, z, -y) for x, y, z in pts)

line = polyline(plan.PATH, 2.0)[0]
main = [(x, y, plan.height(x, y) + 0.1) for x, y in line] + [(plan.PATH[-1][0], plan.PATH[-1][1], plan.TOWER_TOP + 0.1)]
st = orte.stair_points()
foot = (plan.TREE[0] + 3.2 * np.cos(np.radians(orte.STAIR[2])) - 0.6, plan.TREE[1] + 3.2 * np.sin(np.radians(orte.STAIR[2])) - 1.2)
tree = [(foot[0], foot[1], plan.height(*foot) + 0.1)] + [tuple(p) for p in st[::2]] + [tuple(st[-1]), (plan.TREE[0] + 0.85, plan.TREE[1] - 1.3, st[-1][2])]
lines = orte.bridge_lines()
a = lines[0][0]
bridge = [(a[0] + 2.4, a[1] + 1.2, plan.height(a[0] + 2.4, a[1] + 1.2) + 0.1), tuple(a)]
for p, q in lines:
    bridge += [tuple(orte.bridge_point(p, q, t)) for t in (0.0, 0.5, 1.0)]
    bridge.append((q[0] + (q[0] - p[0]) * 0.08, q[1] + (q[1] - p[1]) * 0.08, q[2]))
print(fmt(main)); print(fmt(tree)); print(fmt(bridge))
