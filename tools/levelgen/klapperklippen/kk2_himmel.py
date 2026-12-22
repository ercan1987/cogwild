"""Himmels-Etagen über der Insel: Uhrwerk-Krone mit Glockenturm (Runde 1–2), weitere Runden folgen hier."""
import math
from kk2_base import S, H, nodes, group, inst, on_ground, script_node, paths, screw_path, xf
from kk2_res import G, PR, L, T, PL, LF, PZ, GEAR, KEY, HONEY, HIDDEN, vines
from kk2_osten import ladder


def _float(name):
    return next(f for f in S.FLOATS if f[0] == name)


def build() -> int:
    n = 0
    group("Himmel")
    # Uhrwerk-Krone: eine Schraube pro schwebendem Fels, Honig auf halber Höhe
    crown = [(f[1], f[5] + 0.1, f[2]) for f in S.FLOATS if f[0][5:].isdigit() and f[0].startswith("Krone")]
    n += screw_path("SchraubenKrone", "Himmel", crown, len(crown), 0.7, air=True)
    inst("KronenHonig", HONEY, "Himmel", crown[4][0], crown[4][1] + 0.5, crown[4][2])
    # Kronen-Plateau (52) mit Glockenturm; Leiter an der Vorderseite, oben die Glockenstube (59.3)
    _, px, pz, prx, prz, ptop, *_ = _float("KronenPlateau")
    inst("Glockenturm", L + "bell_tower.tscn", "Himmel", px, ptop, pz, 0)
    ladder("TurmLeiter", "Himmel", px, ptop, pz - 2.6, 0, 7.3, 1.2)
    inst("GlockenSchluessel", KEY, "Himmel", px, ptop + 7.3 + 1.0, pz + 0.6)
    for i, (x, y, z) in enumerate([(px + 4, 62, pz - 4), (px - 8, 58, pz + 6)]):
        inst(f"Moewe{i}", LF + "gull.tscn", "Himmel", x, y, z)
    # Runde 3: Adlerhorst (Felsnadel 26 -> 44) – Simse im Wind, Ranken bis oben, Seilrutsche von der Krone
    n += screw_path("SchraubenHorst", "Himmel", [(x, t + 0.1, z) for (x, z, r, t) in S.EYRIE], 5, 0.7, air=True)
    vines("HorstRanken", "Himmel", -20.0, -66.0, -110.0, S.EYRIE[-1][3], 44.0, 2.4)
    inst("HorstWind", G + "wind_zone.tscn", "Himmel", -17, 31, -66, 90, "size = Vector3(12, 8, 12)\npush_speed = 2.5\ngust_time = 1.2\ncalm_time = 3.2\n")
    inst("KlippenSchluessel", KEY, "Himmel", -20, 45.0, -66)
    inst("HorstHonig", HONEY, "Himmel", -18.5, 44.6, -64.5)
    sx, sz = px - 0.54 * 4.5, pz - 0.84 * 4.5
    inst("KronenSeil", T + "zipline.tscn", "Himmel", sx, ptop + 2.4, sz, 0, f"end_point = Vector3({-19 - sx:.1f}, {46.0 - ptop - 2.4:.1f}, {-64.5 - sz:.1f})\n")
    return n
