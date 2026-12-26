"""Gezeitengrotte im Fuß des Bergs (Zone 1, Teil B): Hohlräume, die aus dem Fels der ersten Stufe geschnitten werden. Der Eingang
liegt hinter dem untersten Wasserfall; sein Gang steigt vom Strand zum Eingangssims hoch über der Hauptgrotte – so bleibt er auch
bei Flut trocken. Rund um die Grotte liegen drei weitere Simse über dem Flutpegel; ein niedriger Gang (bei Flut unter Wasser) führt
ins Schmugglerlager mit eigenem Sims. Der Boden ist Fels auf 3,2 m, die Decke bleibt gut 4 m unter der Schulter.
Orte in Spielachsen (x Ost, y hoch, z Süd); feld() rechnet in Blender-Achsen (x, y = -z, z = Höhe)."""
import math

import numpy as np
from felder import wobble3

BODEN, EBBE, FLUT, SIMS = 3.2, 2.6, 9.6, 10.1               # Felsboden, Wasserstand bei Ebbe (unter dem Boden) und Flut, Höhe der Simse


def _polar(th, rho):
    return rho * math.cos(math.radians(th)), rho * math.sin(math.radians(th))


def orte():
    """Schlüsselorte: (x, z) der Kammern, Wegpunkte von Eingang und Gang, Mitten der drei Simse und des Lager-Simses."""
    kx, kz = _polar(93.0, 100.0)
    lx, lz = _polar(108.5, 101.0)
    return {"kammer": (kx, kz), "kammer_r": (19.0, 14.0, 7.5), "kammer_y": 8.0,
            "mund": _polar(80.0, 131.0), "eingang": (kx + 15.2, kz + 9.6),
            "gang": [(kx - 15.5, kz - 1.0), (lx + 6.5, lz - 0.5)],
            "lager": (lx, lz), "lager_r": (9.0, 8.0, 5.5), "lager_y": 7.0,
            "simse": [(kx + 1.0, kz - 14.6), (kx + 19.6, kz - 3.5), (kx - 11.5, kz + 11.6)], "lager_sims": (lx - 8.6, lz - 2.0)}


WAND, OBEN = 0.27, 0.92                                     # Stellen im Eingangsgang: dort beginnt die Felswand (bis dahin eben), dort ist der Sims erreicht


def achse():
    """Richtung des Eingangsgangs (vom Strand in den Berg) und quer dazu, in Weltachsen (x, z)."""
    o = orte()
    dx, dz = o["eingang"][0] - o["mund"][0], o["eingang"][1] - o["mund"][1]
    lang = math.hypot(dx, dz)
    return (dx / lang, dz / lang), (-dz / lang, dx / lang)


TOR = 0.30                                                  # Stelle im Eingangsgang, an der das Holztor steht: gleich hinter der Felswand


def muschel():
    """Ort (x, z) der Sprungmuschel am Boden der Hauptgrotte: 8,2 m vor dem Eingangssims, gleich hinter der Spitze des Sprungbretts.
    Über ihr ist die Decke zu einer Kuppel ausgehöhlt, damit der Sprung seine volle Höhe erreicht."""
    o = orte()
    (ex, ez), (kx, kz) = o["eingang"], o["kammer"]
    weit = math.hypot(kx - ex, kz - ez)
    return ex + (kx - ex) / weit * 8.2, ez + (kz - ez) / weit * 8.2


def becken():
    """Wasserkasten der Grotte: Mitte (x, z), Größe (längs, quer) und Drehung in Grad. Er liegt schräg, längs zum Eingangsgang, und
    endet 2 m hinter dem Eingangssims – so steht bei Flut kein Wasser im Gang zum Strand. Alles andere (Hauptgrotte, Simse, niedriger
    Gang, Lager) liegt darin."""
    o = orte()
    (ux, uz), (vx, vz) = achse()
    ex, ez = o["eingang"]
    pts = [(o["kammer"][0] + o["kammer_r"][0] * math.cos(q), o["kammer"][1] + o["kammer_r"][1] * math.sin(q)) for q in np.linspace(0, math.tau, 24)]
    pts += [(o["lager"][0] + (o["lager_r"][0] + 1.0) * math.cos(q), o["lager"][1] + (o["lager_r"][1] + 1.0) * math.sin(q)) for q in np.linspace(0, math.tau, 16)]
    for sx, sz in o["simse"] + [o["lager_sims"], o["eingang"]]:
        pts += [(sx + 6.2 * math.cos(q), sz + 5.4 * math.sin(q)) for q in np.linspace(0, math.tau, 12)]
    a = [(x - ex) * ux + (z - ez) * uz for x, z in pts]         # längs: vom Sims in den Berg hinein positiv
    b = [(x - ex) * vx + (z - ez) * vz for x, z in pts]
    a0, a1, b0, b1 = -2.0, max(a) + 1.0, min(b) - 1.0, max(b) + 1.0
    am, bm = (a0 + a1) / 2, (b0 + b1) / 2
    return (ex + ux * am + vx * bm, ez + uz * am + vz * bm), (a1 - a0, b1 - b0), math.degrees(math.atan2(-uz, ux))


def laternen():
    """Laternen der Grotte: (x, y, z) des Fußes und Richtung (dx, dz), in die der Arm zeigt. Dieselben Orte nutzt das Level für das Licht am PC."""
    o = orte()
    kx, kz = o["kammer"]
    lx, lz = o["lager"]
    ex, ez = o["eingang"]
    (ux, uz), (vx, vz) = achse()
    out = [(ex + vx * 3.4, SIMS, ez + vz * 3.4, kx - ex, kz - ez), (kx - 13.0, BODEN, kz + 3.2, 1.0, -0.4), (lx + 2.5, BODEN, lz + 4.6, -0.3, -1.0)]
    for sx, sz in o["simse"] + [o["lager_sims"]]:
        m = (lx, lz) if (sx, sz) == o["lager_sims"] else (kx, kz)
        weit = math.hypot(sx - m[0], sz - m[1])
        out.append((sx + (sx - m[0]) / weit * 2.4, SIMS, sz + (sz - m[1]) / weit * 2.4, m[0] - sx, m[1] - sz))
    return out


def gangsohle(t):
    """Höhe des Bodens im Eingangsgang an der Stelle t (0 = Mund am Strand, 1 = Eingangssims)."""
    return BODEN + (SIMS - BODEN) * min(max((t - WAND) / (OBEN - WAND), 0.0), 1.0)


def gangpunkt(t):
    """Ort (x, y, z) auf der Mittellinie des Eingangsgangs."""
    o = orte()
    (ax, az), (bx, bz) = o["mund"], o["eingang"]
    return ax + (bx - ax) * t, gangsohle(t), az + (bz - az) * t


def _kugel(x, y, z, mitte, radien):
    """Abstand zu einem Ellipsoid (Mitte und Radien in Spielachsen: x, Höhe, z)."""
    q = np.sqrt(((x - mitte[0]) / radien[0]) ** 2 + ((-y - mitte[2]) / radien[2]) ** 2 + ((z - mitte[1]) / radien[1]) ** 2)
    return (q - 1.0) * min(radien)


def _rohr(x, y, z, a, b, hoch, radius):
    """Abstand zu einem Gang von a nach b (x, z der Welt) in der Höhe hoch."""
    ax, az, bx, bz = a[0], a[1], b[0], b[1]
    px, pz = x - ax, -y - az
    dx, dz = bx - ax, bz - az
    t = np.clip((px * dx + pz * dz) / (dx * dx + dz * dz), 0.0, 1.0)
    return np.sqrt((px - dx * t) ** 2 + (pz - dz * t) ** 2 + (z - hoch) ** 2) - radius


def rahmen():
    """Kasten in Blender-Achsen, außerhalb dessen es keine Hohlräume gibt: (x0, x1, y0, y1, z0, z1)."""
    o = orte()
    xs = [o["kammer"][0] - 24, o["kammer"][0] + 26, o["lager"][0] - 17, o["mund"][0] + 5]
    zs = [o["kammer"][1] - 22, o["kammer"][1] + 20, o["lager"][1] - 12, o["mund"][1] + 5]
    return min(xs), max(xs), -max(zs), -min(zs), BODEN - 1.0, 17.5


def feld(x, y, z):
    """Abstandsfeld der Hohlräume (negativ = Luft). x, y, z: Blender-Achsen als Felder gleicher Form."""
    o = orte()
    kx, kz = o["kammer"]
    lx, lz = o["lager"]
    rau = 0.9 * wobble3(x, y, z, 0.16, 71.0) + 0.3 * wobble3(x, y, z * 1.4, 0.55, 23.0)
    unten = _kugel(x, y, z, (kx, o["kammer_y"], kz), (o["kammer_r"][0], o["kammer_r"][2], o["kammer_r"][1]))
    unten = np.minimum(unten, _kugel(x, y, z, (lx, o["lager_y"], lz), (o["lager_r"][0], o["lager_r"][2], o["lager_r"][1])))
    unten = np.minimum(unten, _rohr(x, y, z, o["gang"][0], o["gang"][1], 4.9, 2.3))
    mux, muz = muschel()
    unten = np.minimum(unten, _kugel(x, y, z, (mux, 11.6, muz), (4.6, 4.2, 4.6)))      # Kuppel über der Sprungmuschel
    unten = np.maximum(unten + rau, BODEN - z)
    oben = np.full(np.shape(unten), 9.0, np.float32)
    for sx, sz in o["simse"] + [o["lager_sims"], o["eingang"]]:      # Nischen über dem Flutpegel: ihr Boden ist der Sims
        oben = np.minimum(oben, _kugel(x, y, z, (sx, SIMS + 2.0, sz), (6.2, 3.1, 5.4)))
    oben = np.maximum(oben + 0.5 * rau, SIMS - z)
    (ax, az), (bx, bz) = o["mund"], o["eingang"]            # Eingangsgang: steigt vom Strand zum Eingangssims
    px, pz = x - ax, -y - az
    dx, dz = bx - ax, bz - az
    t = np.clip((px * dx + pz * dz) / (dx * dx + dz * dz), 0.0, 1.0)
    sohle = BODEN + (SIMS - BODEN) * np.clip((t - WAND) / (OBEN - WAND), 0.0, 1.0)
    weit = 3.0 + 1.3 * np.clip(1.0 - np.abs(t - WAND) / 0.14, 0.0, 1.0)      # an der Felswand weitet sich der Gang zum Tor
    gang = np.sqrt((px - dx * t) ** 2 + (pz - dz * t) ** 2 + (z - (sohle + 2.4)) ** 2) - weit
    gang = np.maximum(gang + 0.4 * rau, sohle - z)
    return np.minimum(np.minimum(unten, oben), gang)


def dunkel(p):
    """Wie tief in der Grotte liegt ein Punkt der Felsoberfläche (0 = draußen, 1 = tief drin)? Für die gemalte Dunkelheit der
    sparsamen Fassung, die keine Schatten rechnet. p: Punkte in Blender-Achsen (n, 3)."""
    x0, x1, y0, y1, _z0, z1 = rahmen()
    out = np.zeros(len(p))
    drin = (p[:, 0] > x0) & (p[:, 0] < x1) & (p[:, 1] > y0) & (p[:, 1] < y1) & (p[:, 2] < z1)
    if drin.any():
        q = p[drin]
        mx, mz = orte()["mund"]
        tief = np.clip((np.hypot(q[:, 0] - mx, -q[:, 1] - mz) - 6.0) / 9.0, 0.0, 1.0)
        out[drin] = (feld(q[:, 0], q[:, 1], q[:, 2]) < 1.6) * tief
    return out


def innen(p, ab=15.0):
    """Gehört ein Punkt der Felsoberfläche zum Inneren der Grotte (mindestens ab Meter hinter dem Mund, also gut 9 m im Berg)?
    Diese Wände kommen in ein eigenes Netz, das nur gezeichnet wird, wenn die Kamera in der Grotte oder dicht davor ist."""
    x0, x1, y0, y1, _z0, z1 = rahmen()
    out = np.zeros(len(p), bool)
    drin = (p[:, 0] > x0) & (p[:, 0] < x1) & (p[:, 1] > y0) & (p[:, 1] < y1) & (p[:, 2] < z1)
    if drin.any():
        q = p[drin]
        mx, mz = orte()["mund"]
        out[drin] = (feld(q[:, 0], q[:, 1], q[:, 2]) < 1.6) & (np.hypot(q[:, 0] - mx, -q[:, 1] - mz) > ab)
    return out


def decke(x, z, ab):
    """Höhe der Höhlendecke über dem Ort (x, z), gesucht ab der Höhe ab nach oben."""
    for y in np.arange(ab, 17.5, 0.2):
        if float(feld(np.array([x]), np.array([-z]), np.array([y]))[0]) > 0.0:
            return float(y)
    return 17.5

