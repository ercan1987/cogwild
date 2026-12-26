"""Erzeugt scenes/levels/klapperklippen_neu.tscn: Welt 1 im Look der Grafikprobe. Gelände und Lauffläche kommen aus
tools/blender/welt1/build_welt1.py, Aufgaben, Gegner und Sammelobjekte unverändert aus den Zonen-Modulen von Klapperklippen 2.0.
Die bisherige Szene klapperklippen.tscn wird nicht angefasst."""
import os
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "blender"), os.path.join(HERE, "..", "..", "blender", "welt1")]
import w1_form  # noqa: E402

w1_form.apply()   # Graskuppen und lose Brocken: dieselbe Form, mit der auch das Gelände gebaut wird
from kk2_base import check_screws, nodes, write, script_node, paths  # noqa: E402
import kk2_env  # noqa: E402  (Spieler und Bedienoberfläche; die alte Umgebung daraus wird nicht benutzt)
import w1_look  # noqa: E402

w1_look.environment()
import kk2_strand, kk2_turm, kk2_klippe, kk2_osten, kk2_wiese, kk2_mitte, kk2_himmel  # noqa: E401,E402
script_node("LevelInfo", "res://src/core/level_info.gd", ".", 'world_id = &"klapperklippen"\nmusic = "music_level1"\ntotals = {"clock_key": 5, "gear": 10, "oil_can": 2, "robot": 5, "screw": 100}\n', kind="Node")
parts = {"Strand": kk2_strand.build(), "Turm": kk2_turm.build(), "Klippe": kk2_klippe.build_klippe(), "See": kk2_klippe.build_see(),
         "Hafen": kk2_osten.build_hafen(), "Muehle": kk2_osten.build_muehle(), "Wiese": kk2_wiese.build(), "Mitte": kk2_mitte.build(), "Himmel": kk2_himmel.build()}
assert sum(parts.values()) == 100, parts
script_node("RoboterZaehler", "res://src/puzzles/logic_counter.gd", ".",
            f'sources = {paths("../Strand/Roboter1", "../Hafen/Roboter2", "../Wiese/Roboter3", "../Unterwelt/Roboter4", "../Hoehle/Roboter5")}\n'
            'reward_target = NodePath("../Strand/RoboterZahnrad")\n')
kk2_env.player_and_ui(0, 56)
w1_look.effects()
for b in check_screws():
    print("SCHRAUBE?", b)
write(os.path.join(HERE, "..", "..", "..", "scenes", "levels", "klapperklippen_neu.tscn"), '[node name="Klapperklippen" type="Node3D"]\n\n')
print("ok, Knoten", len(nodes))
