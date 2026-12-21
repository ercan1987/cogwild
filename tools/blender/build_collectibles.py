"""Baut Sammelobjekte als je EIN Mesh (1 Draw Call pro Stück).

Aufruf (aus dem Projektordner):  python3 tools/blender/build_collectibles.py
Ergebnis: assets/models/collectibles/screw.glb
"""
import os
import sys

import bpy  # noqa: F401  (lädt Blender, damit bmesh verfügbar ist)

sys.path.insert(0, os.path.dirname(__file__))
from blendkit import Builder, export_glb, reset_scene, triangles  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BRASS = (0.95, 0.84, 0.55)
BRASS_DARK = (0.7, 0.56, 0.3)
SLOT = (0.3, 0.25, 0.18)


def screw(b: Builder) -> None:
    """Schraube, leicht schräg, Mittelpunkt im Ursprung (ca. 0.6 m hoch)."""
    tilt = (0, 25, 0)
    b.cone((0.06, 0, 0.15), 0.26, 0.26, 0.12, BRASS, rot=tilt, seg=6, smooth=False)
    b.box((0.09, 0, 0.215), (0.36, 0.07, 0.05), SLOT, rot=tilt)
    b.cone((-0.05, 0, -0.12), 0.1, 0.02, 0.42, lambda p: BRASS_DARK if int((p.z + 1.0) * 14) % 2 else BRASS, rot=tilt, seg=6)


def main() -> None:
    os.makedirs(os.path.join(ROOT, "assets", "models", "collectibles"), exist_ok=True)
    reset_scene()
    b = Builder()
    screw(b)
    obj = b.to_object("screw")
    print("Schraube:", triangles(obj), "Dreiecke")
    export_glb(os.path.join(ROOT, "assets", "models", "collectibles", "screw.glb"))


if __name__ == "__main__":
    main()
