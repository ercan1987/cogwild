"""Bewuchs des Bergs: Standorte je Pflanzenart als Zeilen (x, y, z, Drehung, Größe, Farbton) in Blender-Achsen – Grasbüschel, Blumen,
Farne und Büsche auf allen Grasdecken, nicht auf dem festgetretenen Hauptweg. Gewürfelt wird auf den Dreiecken der Grasdecken selbst
(so steht jede Pflanze genau auf der sichtbaren Fläche). Jede Art kommt in Kacheln von rund 28 m (Name „Gras_x_z_h“), damit das Spiel
ferne Kacheln weglassen kann; die Pflanzen selbst stammen aus assets/models/grafikprobe/pflanzen*.glb."""
import numpy as np

KACHEL, HOCH = 28.0, 16.0
DICHTE = {  # Pflanzen je Quadratmeter Grasdecke: (PC, sparsam), Größe von-bis
    "Gras": ((1.10, 0.22), (0.8, 1.3)), "GrasB": ((0.45, 0.0), (0.8, 1.25)), "Hochgras": ((0.05, 0.0), (0.9, 1.3)),
    "BlumeGelb": ((0.022, 0.006), (0.9, 1.3)), "BlumeRosa": ((0.018, 0.0), (0.9, 1.3)), "BlumeWeiss": ((0.020, 0.005), (0.9, 1.3)),
    "Farn": ((0.016, 0.0), (0.9, 1.5)), "Busch": ((0.010, 0.004), (1.0, 1.8)), "Grossblatt": ((0.006, 0.0), (0.9, 1.4)),
}


def flaechen(objs):
    """Nach oben zeigende Dreiecke der Grasdecken: (Ecken (n, 3, 3), Erde 0..1 je Dreieck – dort verläuft der Hauptweg)."""
    ecken, erde = [], []
    for o in objs:
        me = o.data
        me.calc_loop_triangles()
        v = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", v)
        f = np.empty(len(me.loop_triangles) * 3, np.int32)
        me.loop_triangles.foreach_get("vertices", f)
        c = np.empty(len(me.vertices) * 4)
        me.color_attributes["Col"].data.foreach_get("color", c)
        t = v.reshape(-1, 3)[f.reshape(-1, 3)]
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        oben = n[:, 2] > 0.86 * np.linalg.norm(n, axis=1)
        ecken.append(t[oben])
        erde.append(c.reshape(-1, 4)[f.reshape(-1, 3)][:, :, 1].max(axis=1)[oben])
    return np.vstack(ecken), np.concatenate(erde)


def zeilen(sparsam, flaeche):
    """{„Art_Kachel“: Zeilen} für alle Arten."""
    rng = np.random.default_rng(3)
    ecken, erde = flaeche
    frei = erde < 0.25
    ecken = ecken[frei]
    groesse = 0.5 * np.linalg.norm(np.cross(ecken[:, 1] - ecken[:, 0], ecken[:, 2] - ecken[:, 0]), axis=1)
    out = {}
    for art, (dichte, (klein, gross)) in DICHTE.items():
        d = dichte[1 if sparsam else 0]
        if d <= 0:
            continue
        wo = np.repeat(np.arange(len(ecken)), rng.poisson(groesse * d))
        u, w = rng.uniform(0, 1, len(wo)), rng.uniform(0, 1, len(wo))
        um = u + w > 1
        u, w = np.where(um, 1 - u, u), np.where(um, 1 - w, w)
        p = ecken[wo, 0] + (ecken[wo, 1] - ecken[wo, 0]) * u[:, None] + (ecken[wo, 2] - ecken[wo, 0]) * w[:, None]
        alle = np.column_stack([p, rng.uniform(0, 2 * np.pi, len(p)), rng.uniform(klein, gross, len(p)), rng.uniform(0, 1, len(p))])
        kachel = np.column_stack([np.floor(p[:, 0] / KACHEL), np.floor(p[:, 1] / KACHEL), np.floor(p[:, 2] / HOCH)]).astype(int)
        for key in np.unique(kachel, axis=0):
            out[f"{art}_{key[0] + 20}_{key[1] + 20}_{key[2]}"] = alle[(kachel == key).all(axis=1)]
    return out


def objekte(sparsam, roh, flaeche):
    """Standorte als winzige Dreiecke je Pflanze: Mitte = Ort, Farbe = (Größe / 3, Drehung / 2π, Farbton, 1) – liest src/visual/scatter.gd."""
    tri = np.array([[0.02, 0, 0], [-0.01, 0.0173, 0], [-0.01, -0.0173, 0]])
    objs, zahl = [], {}
    for name, rows in zeilen(sparsam, flaeche).items():
        v = (rows[:, None, :3] + tri[None]).reshape(-1, 3)
        c = np.repeat(np.column_stack([rows[:, 4] / 3.0, (rows[:, 3] % (2 * np.pi)) / (2 * np.pi), rows[:, 5], np.ones(len(rows))]), 3, axis=0)
        objs.append(roh(name, (v, np.arange(len(v)).reshape(-1, 3).tolist(), np.clip(c, 0, 1))))
        zahl[name.split("_")[0]] = zahl.get(name.split("_")[0], 0) + len(rows)
    print("Bewuchs:", sum(zahl.values()), "Pflanzen in", len(objs), "Netzen –", zahl, flush=True)
    return objs
