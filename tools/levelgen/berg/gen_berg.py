"""Erzeugt scenes/levels/berg.tscn: der Berg (Klapperklippen 3.0, Schritt K1 – Rohform von außen). Form und Hauptweg kommen aus
tools/blender/berg/berg_form.py und berg_weg.py, Gelände und Bauten aus tools/blender/berg/build_berg.py."""
import math
import os
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "klapperklippen"), os.path.join(HERE, "..", "..", "blender", "berg"), os.path.join(HERE, "..", "..", "blender", "umwelt")]
from kk2_base import nodes, subs, write, script_node, inst, res, xf, group  # noqa: E402
import numpy as np  # noqa: E402
import berg_look  # noqa: E402
import berg_form as F  # noqa: E402
import berg_weg as W  # noqa: E402

G = "res://scenes/gameplay/"
berg_look.environment(len(F.STUFEN))
berg_look.bauten()
berg_look.bewuchs()


def boden(x, z, unter=1e9):
    return float(W.hoehe(x, z, unter))


def schrauben():
    """Schraubenspur auf jeder Rampe des Hauptwegs: Sie zeigt, wo es weitergeht."""
    group("Schrauben")
    zahl = 0
    weg = W.WEG
    for a in W.ANBAUTEN:
        if a.art != "rampe":
            continue
        for t in (-0.45, 0.0, 0.45):
            y = float(a.hoehe(t))
            x, z = a.stufe.punkt(a.mitte + a.halb * t, 2.9, y)
            inst(f"Schraube{zahl}", G + "collectibles/screw.tscn", "Schrauben", x, boden(x, z, y + 2.5) + 0.8, z)
            zahl += 1
    return zahl


def aufzuege():
    """Aufzug als Platzhalter (außen am Berg): je Stufe eine Plattform, die an der Wand hinauf, über die Kante und auf die nächste
    Schulter fährt – und denselben Weg zurück."""
    group("Aufzuege")
    subs.append('[sub_resource type="CylinderShape3D" id="b_lift"]\nheight = 0.5\nradius = 2.3\n')
    modell = res("res://src/visual/renderer_model.gd", "Script")
    plat = res("res://src/gameplay/platforms/moving_platform.gd", "Script")
    for a in W.AUFZUEGE:
        y0 = boden(a["x"], a["z"], a["y0"] + 3.0) + 0.05
        ueber, dx, dz = a["y1"] + 1.0 - y0, a["ox"] - a["x"], a["oz"] - a["z"]      # erst über die Kante hinaus, dann hinüber, dann absetzen
        hoch = (boden(a["ox"], a["oz"], a["y1"] + 3.0) if a["auf_schulter"] else a["y1"]) + 0.05 - y0
        nodes.append(f'[node name="Aufzug{a["stufe"]}" type="AnimatableBody3D" parent="Aufzuege"]\ntransform = {xf(a["x"], y0, a["z"])}\nscript = ExtResource("{plat}")\n'
                     f'points = PackedVector3Array(0, {ueber:.2f}, 0, {dx:.2f}, {ueber:.2f}, {dz:.2f}, {dx:.2f}, {hoch:.2f}, {dz:.2f})\nspeed = 9.0\nwait = 2.5\n')
        nodes.append(f'[node name="CollisionShape3D" type="CollisionShape3D" parent="Aufzuege/Aufzug{a["stufe"]}"]\ntransform = {xf(0, -0.25, 0)}\nshape = SubResource("b_lift")\n')
        nodes.append(f'[node name="Korb" type="Node3D" parent="Aufzuege/Aufzug{a["stufe"]}"]\ntransform = {xf(0, 0, 0, a["winkel"])}\nscript = ExtResource("{modell}")\n'
                     f'model_pc = "{berg_look.M}aufzug.glb"\nmodel_simple = "{berg_look.M}aufzug_leicht.glb"\n')
    nodes.append(f'[node name="AufzugMaterial" type="Node" parent="."]\nscript = ExtResource("{res("res://src/core/material_applier.gd", "Script")}")\ntarget = NodePath("../Aufzuege")\n'
                 f'material = {berg_look.MAT["b_prop"]}\n')


def scharten_test():
    """Für den Test berg_scharten: je Scharte Mitte, halbe Breite und ein Punkt auf ihrem Boden (ungefähr die Mitte der Schulter)."""
    import json
    liste = []
    for i, st in enumerate(F.STUFEN[:-1]):
        for mitte, halb, _tiefe in st.scharten:
            oben = F.STUFEN[i + 1]
            x, z = oben.punkt(mitte, 0.5 * oben.schulter(mitte), oben.fuss_hoehe)
            liste.append({"stufe": i, "mitte": round(mitte, 1), "halb": round(halb, 2), "halb_m": round(halb * st.radius * math.pi / 180, 1), "oben": st.top,
                          "achse": [round(st.cx, 2), round(st.cz, 2)], "boden": [round(x, 2), round(float(st.dach(mitte)), 2), round(z, 2)]})
    json.dump(liste, open(os.path.join(HERE, "..", "..", "tests", "berg_scharten.json"), "w"), indent=0)


scharten_test()
schraubenzahl = schrauben()
aufzuege()
import json  # noqa: E402
import zone_hafen  # noqa: E402
pruef = zone_hafen.build()                                 # Zone 1: Ankunftsbucht und Muschelhafen
with open(os.path.join(HERE, "..", "..", "tests", "berg_hafen_orte.json"), "w") as fh:      # Orte der Stationen für tools/tests/berg_hafen_check.gd
    json.dump(pruef, fh, indent=1)
import zone_schultern  # noqa: E402
fuellung, fuell_orte = zone_schultern.build()             # erste Füllung der Schultern über der Bucht
with open(os.path.join(HERE, "..", "..", "tests", "berg_fuell_orte.json"), "w") as fh:
    json.dump(fuell_orte, fh)
print("Füllung:", fuellung)
import zone_grotte  # noqa: E402
with open(os.path.join(HERE, "..", "..", "tests", "berg_grotte_orte.json"), "w") as fh:     # Zone 1, Teil B: Gezeitengrotte und Rostzanges Riff
    json.dump(zone_grotte.build(), fh, indent=1)
oben = F.STUFEN[-1]
ziel = W.WEG[-1]
inst("GipfelZahnrad", G + "collectibles/gear.tscn", ".", ziel[0], oben.top + 1.5, ziel[2])
script_node("LevelInfo", "res://src/core/level_info.gd", ".", 'world_id = &"berg"\nmusic = "music_level1"\nflight_radius = 270.0\nflight_ceiling = 460.0\n', kind="Node")      # Soll-Zahlen: gezählt wird, was im Level liegt
sx, sy, sz = W.START
blick = math.degrees(math.atan2(-(W.WEG[0][0] - sx), -(W.WEG[0][2] - sz)))      # die Figur schaut den Steg entlang zum Berg (vorwärts = -z)
nodes.append(f'[node name="Player" parent="." instance=ExtResource("{res("res://scenes/player/player.tscn")}")]\ntransform = {xf(sx, sy + 0.3, sz, blick)}\n')
nodes.append(f'[node name="CameraRig" parent="." instance=ExtResource("{res("res://scenes/camera/camera_rig.tscn")}")]\ntarget_path = NodePath("../Player")\n')
nodes.append(f'[node name="Hud" parent="." instance=ExtResource("{res("res://scenes/ui/hud.tscn")}")]\n')
nodes.append(f'[node name="DialogueBox" parent="." instance=ExtResource("{res("res://scenes/ui/dialogue_box.tscn")}")]\n')
nodes.append(f'[node name="DebugOverlay" parent="." instance=ExtResource("{res("res://scenes/ui/debug_overlay.tscn")}")]\nvisible = false\n')


def einstiegsflug():
    """Kameraflug beim ersten Betreten (ohne Spielstand): vom Uhrturm auf dem Gipfel am Berg hinunter bis hinter die Figur am Steg.
    Springen überspringt ihn."""
    gx, gz, top = W.GIPFEL["x"], W.GIPFEL["z"], F.STUFEN[-1].top
    orte = [(gx + 40, top + 26, gz + 62), (-95, 305, 120), (120, 205, 175), (-70, 105, 205), (35, 42, 236), (sx - 2.0, sy + 5.5, sz + 10.0)]
    ziele = [(gx, top + 16, gz), (0, 300, -14), (0, 165, -10), (0, 95, 0), (-5, 45, 60), (W.WEG[0][0], 34.0, W.WEG[0][2] - 60.0)]
    vec = lambda liste: "PackedVector3Array(" + ", ".join(f"{v:.1f}" for p in liste for v in p) + ")"
    script_node("Einstiegsflug", "res://src/camera/camera_flight.gd", ".", f"points = {vec(orte)}\nlooks = {vec(ziele)}\nseconds_per_leg = 2.8\n")


einstiegsflug()
berg_look.effects()
with open(os.path.join(HERE, "..", "..", "tests", "berg_weg.txt"), "w") as fh:      # Hauptweg für den Lauftest (tools/tests/berg_lauf.gd)
    fh.write("\n".join(f"{p[0]:.2f},{p[1]:.2f},{p[2]:.2f}" for p in [W.START] + list(W.WEG)) + "\n")
write(os.path.join(HERE, "..", "..", "..", "scenes", "levels", "berg.tscn"), '[node name="Berg" type="Node3D"]\n\n')
print("ok, Knoten", len(nodes), "Schrauben", schraubenzahl)
