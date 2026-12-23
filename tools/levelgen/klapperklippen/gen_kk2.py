"""Erzeugt scenes/levels/klapperklippen.tscn (Welt 1, Klapperklippen 2.0: Etagen-Geographie)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from kk2_base import check_screws, nodes, write, script_node, paths  # noqa: E402
import kk2_env  # noqa: E402

root = '[node name="Klapperklippen" type="Node3D"]\n\n'
ONLY_GEO = "--geo" in sys.argv
kk2_env.environment()
screws = 0
if not ONLY_GEO:
    import kk2_strand, kk2_turm, kk2_klippe, kk2_osten, kk2_wiese, kk2_mitte, kk2_himmel  # noqa: E401,E402
    script_node("LevelInfo", "res://src/core/level_info.gd", ".", 'world_id = &"klapperklippen"\nmusic = "music_level1"\ntotals = {"clock_key": 5, "gear": 10, "oil_can": 2, "robot": 5, "screw": 100}\n', kind="Node")
    parts = {"Strand": kk2_strand.build(), "Turm": kk2_turm.build(), "Klippe": kk2_klippe.build_klippe(), "See": kk2_klippe.build_see(),
             "Hafen": kk2_osten.build_hafen(), "Muehle": kk2_osten.build_muehle(), "Wiese": kk2_wiese.build(), "Mitte": kk2_mitte.build(), "Himmel": kk2_himmel.build()}
    screws = sum(parts.values())
    print("Schrauben je Zone:", parts, "=", screws)
    assert screws == 100, screws
    script_node("RoboterZaehler", "res://src/puzzles/logic_counter.gd", ".",
                f'sources = {paths("../Strand/Roboter1", "../Hafen/Roboter2", "../Wiese/Roboter3", "../Unterwelt/Roboter4", "../Hoehle/Roboter5")}\n'
                'reward_target = NodePath("../Strand/RoboterZahnrad")\n')
kk2_env.player_and_ui(0, 56)
# Punkte für die Weg-Tests (tools/tests/kk2*_check.gd): Name, x, Oberkante, z
from kk2_base import S  # noqa: E402
with open(os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "tests", "kk2_points.txt"), "w") as f:
    for (name, x, z, rx, rz, top, *_r) in S.FLOATS:
        f.write(f"{name},{x:.3f},{top:.3f},{z:.3f}\n")
    for i, (x, z, r, t) in enumerate(S.LEDGES):
        f.write(f"Sims{i},{x:.3f},{t:.3f},{z:.3f}\n")
for b in check_screws():
    print("SCHRAUBE?", b)
write(os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "..", "scenes", "levels", "") + ("kk_geo.tscn" if ONLY_GEO else "klapperklippen.tscn"), root)
print("ok, Knoten", len(nodes))
