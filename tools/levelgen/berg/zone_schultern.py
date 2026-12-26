"""Erste Füllung der Schultern (außen, über der Bucht): was auf jeder Schulter des Bergs liegt, bevor ihre Zone im Einzelnen gebaut
ist. Je Schulter: Schraubenspuren rundherum, fünf Schraubwichtel (alle fünf = Zahnrad am Ankunftsplatz), zwei Rostkäfer-Nester
(Honig), Kisten, Schmetterlinge; in jeder Scharte ein Sprungpilz an der Felsstufe mit Schraubensäule und Ölkanne oben auf der Kante.
Die Orte entstehen aus der Form des Bergs; tools/tests/berg_fuell_check prüft, dass alles auf dem Boden und frei steht."""
import json
import math
import os

import numpy as np

from kk2_base import inst, script_node, group, paths
import berg_form as F
import berg_weg as W

G = "res://scenes/gameplay/"
C, EN = G + "collectibles/", G + "enemies/"
GEAR, SCREW, OIL, HONEY, WICHTEL = C + "gear.tscn", C + "screw.tscn", C + "oil_can.tscn", C + "honey_pot.tscn", C + "wichtel.tscn"
HIDDEN, FERN = "start_hidden = true\n", "res://src/world/far_hide.gd"
ORTE = []                                                  # für den Test: [Name, Art, x, y, z]
# Namen, die tools/tests/berg_fuell_check als schwebend oder verbaut gemeldet hat: Sie entfallen (Liste in fuell_aus.json)
AUS = set(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fuell_aus.json"))))


def punkt(i, th, f):
    """Ort auf der Schulter der Stufe i am Winkel th; f = Anteil der Breite von der Wand (0) zur Kante (1). (x, y, z, Breite)"""
    oben = F.STUFEN[i + 1]
    breit = float(oben.schulter(th))
    x, z = oben.punkt(th, f * breit, oben.fuss_hoehe)
    return x, float(W.hoehe(x, z, F.STUFEN[i].top + 3.0)), z, breit


def frei(i, th, weit=10.0):
    """Nicht am Ankunftsplatz des Wegs, nicht an einem Aufzug, nicht am Wasserfall, nicht unter einer Rampe des Hauptwegs."""
    st = F.STUFEN[i]
    mpd = st.radius * math.pi / 180.0
    orte = [(W.ANKUNFT[i], 13.0), (F.FALL, 15.0)] + [(a.mitte, a.halb * mpd + 5.0) for a in W.ANBAUTEN if a.stufe.i == i + 1 and min(a.y0, a.y1) < st.top + 5.0]
    for a in W.AUFZUEGE[i:i + 2]:
        orte += [(math.degrees(math.atan2(a["z"], a["x"])), weit), (math.degrees(math.atan2(a["oz"], a["ox"])), weit)]
    return all(abs(float(F.wrap(th - w))) * mpd > m for w, m in orte)


def eben(i, th, f=0.6, weit=2.5):
    mpd = F.STUFEN[i].radius * math.pi / 180.0
    h = [punkt(i, th + d / mpd, f)[1] for d in (-weit, 0.0, weit)] + [punkt(i, th, f + s * 0.12)[1] for s in (-1, 1)]
    return max(h) - min(h) < 0.5


def setze(name, art, path, Z, x, y, z, extra="", yaw=0.0):
    if name in AUS:
        return False
    inst(name, path, Z, x, y, z, yaw, extra)
    ORTE.append([Z + "/" + name, art, round(x, 2), round(y, 2), round(z, 2)])
    return True


def station(name, Z, x, y, z):
    """Knoten, der seine Kinder in der Ferne ausblendet (FarHide)."""
    script_node(name, FERN, Z, "", x, y, z)
    ORTE.append([Z + "/" + name, "station", round(x, 2), round(y, 2), round(z, 2)])


def schulter(i):
    st, Z = F.STUFEN[i], f"Schulter{i}"
    mpd = st.radius * math.pi / 180.0
    group(Z)
    k = gesetzt = versuch = 0
    for th0 in np.arange(0.0, 360.0, 26.0 / mpd):          # Schraubenspuren: fünf in einer Reihe, alle 26 m
        ps = [punkt(i, th0 + j * 2.3 / mpd, 0.55) for j in range(5)]
        if frei(i, th0) and frei(i, th0 + 9.2 / mpd) and min(p[3] for p in ps) >= 6.0:
            for j, (x, y, z, _b) in enumerate(ps):          # Namen nach dem Ort, nicht nach der Zahl: Was entfällt, verschiebt die anderen nicht
                gesetzt += int(setze(f"S{i}Schraube{k + j}", "sammel", SCREW, Z, x, y + 0.8, z))
        k += 5
    plaetze = [th for th in np.arange(4.0, 360.0, 9.0 / mpd) if frei(i, th, 15.0) and frei(i, th + 4.0 / mpd, 15.0) and punkt(i, th, 0.6)[3] >= 10.0 and eben(i, th)
               and all(abs(float(F.wrap(th - m))) > h + 3.0 for m, h, _t in st.scharten)]
    rollen = ["nest", "kiste", "wichtel", "kiste", "wichtel", "nest", "kiste", "wichtel", "wichtel", "wichtel"]
    wahl = [plaetze[int(round(j * (len(plaetze) - 1) / (len(rollen) - 1)))] for j in range(len(rollen))] if len(plaetze) >= len(rollen) else plaetze
    wichtel = []
    for n, (m, h, t) in enumerate(st.scharten):            # Scharten: Sprungpilz an der Felsstufe, Schraubensäule, Ölkanne auf der Kante
        seite, (tief, _lang), halb_m = st.rampenseite(m, h), st.rampe(h, t), h * mpd
        x, y, z, b = punkt(i, m - seite * h * (0.80 - 2.6 / halb_m), 0.5)
        if b >= 5.0 and frei(i, m - seite * h * 0.6) and setze(f"S{i}Pilz{n}", "stand", G + "traversal/bounce_mushroom.tscn", Z, x, y, z, f"height = 3.0\nheight_held = {tief + 2.4:.1f}\n"):
            for j, dy in enumerate(np.arange(3.0, tief + 1.6, 2.4)):
                setze(f"S{i}Pilz{n}Schraube{j}", "luft", SCREW, Z, x, y + dy, z)
            ox, oy, oz, _b = punkt(i, m - seite * (h + 3.5 / mpd), 0.5)
            setze(f"S{i}Pilz{n}Lohn", "sammel", OIL if n % 2 else HONEY, Z, ox, oy + 0.9, oz)
        x, y, z, b = punkt(i, m + seite * h * 0.15, 0.78)   # ein Wichtel am Boden jeder Scharte, nahe der Kante
        versuch += 1
        if len(wichtel) < 5 and b >= 5.0 and frei(i, m + seite * h * 0.15) and setze(f"S{i}Wichtel{versuch - 1}", "sammel", WICHTEL, Z, x, y + 0.6, z):
            wichtel.append(f"S{i}Wichtel{versuch - 1}")
    nest = kiste = 0
    for th, rolle in zip(wahl, rollen):
        x, y, z, _b = punkt(i, th, 0.6)
        if rolle == "wichtel" and len(wichtel) < 5:
            ex, ey, ez, _b = punkt(i, th, 0.86)
            versuch += 1
            if setze(f"S{i}Wichtel{versuch - 1}", "sammel", WICHTEL, Z, ex, ey + 0.6, ez):
                wichtel.append(f"S{i}Wichtel{versuch - 1}")
        elif rolle == "nest" and f"S{i}Nest{nest}" not in AUS:
            name = f"S{i}Nest{nest}"
            station(name, Z, x, y, z)
            script_node("Gruppe", "res://src/puzzles/enemy_group.gd", f"{Z}/{name}", "")
            for j in range(3):
                a = j * math.tau / 3 + nest
                bx, bz = x + 2.6 * math.cos(a), z + 2.6 * math.sin(a)
                inst(f"Kaefer{j}", EN + "rust_beetle.tscn", f"{Z}/{name}/Gruppe", bx - x, float(W.hoehe(bx, bz, st.top + 3.0)) - y + 0.1, bz - z)
            inst(name + "Honig", HONEY, Z, x, y + 0.9, z, 0, HIDDEN)
            script_node(name + "Zaehler", "res://src/puzzles/logic_counter.gd", Z, f'sources = {paths(f"../{name}/Gruppe")}\nreward_target = NodePath("../{name}Honig")\n')
            nest += 1
        elif rolle == "kiste" and f"S{i}Kisten{kiste}" not in AUS:
            name = f"S{i}Kisten{kiste}"
            station(name, Z, x, y, z)
            for j, (dx, dz) in enumerate(((0.0, 0.0), (1.5, 0.5), (0.4, -1.5))):
                inst(f"Kiste{j}", G + "breakable_crate.tscn", f"{Z}/{name}", dx, float(W.hoehe(x + dx, z + dz, st.top + 3.0)) - y, dz, j * 35.0, "amount = 2\n")
            kiste += 1
    if len(wichtel) >= 3:                                  # alle Wichtel der Schulter (fünf, auf schmalen Schultern weniger): Zahnrad am Ankunftsplatz des Wegs
        x, y, z, _b = punkt(i, W.ANKUNFT[i] + 9.0 / mpd, 0.6)
        inst(f"S{i}Zahnrad", GEAR, Z, x, y + 1.3, z, 0, HIDDEN + "showcase = 2.5\n")
        script_node(f"S{i}Wichtelziel", "res://src/puzzles/collect_goal.gd", Z, f'members = {paths(*["../" + w for w in wichtel])}\n')
        script_node(f"S{i}Wichtelzaehler", "res://src/puzzles/logic_counter.gd", Z, f'sources = {paths(f"../S{i}Wichtelziel")}\nreward_target = NodePath("../S{i}Zahnrad")\n')
    for j, th in enumerate(wahl[1::2][:5]):                 # Leben: Schmetterlinge über den Wiesen
        x, y, z, _b = punkt(i, th + 3.0 / mpd, 0.4)
        inst(f"S{i}Falter{j}", G + "life/butterfly.tscn", Z, x, y + 1.4, z)
    return {"schrauben": gesetzt, "wichtel": len(wichtel), "nester": nest, "kisten": kiste, "pilze": sum(1 for o in ORTE if o[0].startswith(f"{Z}/S{i}Pilz") and o[1] == "stand")}


def build():
    return {f"Schulter{i}": schulter(i) for i in range(len(F.STUFEN) - 1)}, ORTE
