"""Fels und Grasdecken des Bergs als Skulptur (Abstandsfeld -> Marching Cubes) im Look der Grafikprobe: bucklige Wände mit
Gesteinsbändern, darüber wulstige Grasdecken, die an den Kanten überhängen. Der Berg wird in Gruppen gebaut (Gürtel × Sektor):
jede Gruppe rechnet ihr eigenes Raumgitter, alle Gitter liegen auf demselben Raster – die Nähte passen aufeinander.
Blender-Achsen: x Osten, y Norden (= -z der Welt), z Höhe."""
import math

import numpy as np
from scipy import ndimage
from skimage.measure import marching_cubes

import berg_form as F
import berg_grotte
import berg_weg as W
from felder import smax, smin, step, wobble, wobble3

ZELLE = 0.5
SAUM = 2.5                                                 # so weit ragt die Lauffläche einer Gruppe in ihre Nachbarn (Meter)
SEKTOREN = [6, 6, 6, 6, 4, 4, 2]                          # je Gürtel: in so viele Sektoren ist er geteilt


class Gitter:
    """Raumgitter auf dem gemeinsamen Raster (Vielfache der Zellgröße)."""

    def __init__(self, lo, hi, zelle=ZELLE):
        i0, i1 = np.floor(np.array(lo) / zelle).astype(int), np.ceil(np.array(hi) / zelle).astype(int)
        ax = [(np.arange(i0[k], i1[k] + 1) * zelle).astype(np.float32) for k in range(3)]
        self.zelle, self.lo, self.ax = zelle, (i0 * zelle).astype(np.float32), ax
        self.x, self.y, self.z = ax[0][:, None, None], ax[1][None, :, None], ax[2][None, None, :]

    def netz(self, d):
        if d.min() >= 0 or d.max() <= 0:
            return None
        v, f, _n, _q = marching_cubes(d, 0.0, spacing=(self.zelle,) * 3)
        return (v + self.lo).astype(np.float32), f.astype(np.int32)

    def wert(self, d, p):
        """Feldwert an beliebigen Punkten (n, 3)."""
        return ndimage.map_coordinates(d, ((p - self.lo) / self.zelle).T, order=1, mode="nearest")


def wand(g):
    """Wie weit die Felswand vor- oder zurückspringt: große Buckel, kleinere Beulen und waagerechte Gesteinsbänder."""
    return (1.7 * wobble3(g.x, g.y, g.z, 0.21, 2.0) + 0.85 * wobble3(g.x, g.y, g.z * 1.3, 0.95, 7.0)
            + 0.22 * np.abs(np.sin(g.z * (np.pi / 3.4) + 1.6 * wobble3(g.x, g.y, g.z * 0.3, 0.12, 8.0)))).astype(np.float32)


def decke(z, f, top, x2, y2, seed):
    """Grasdecke über einem Grundriss (f = Abstand zum Rand der Decke): innen eine Lage mit der Oberseite genau auf top, zur Kante
    hin dicker, hängt über und läuft stellenweise in Lappen herab."""
    f = f + 0.25 * wobble(x2, y2, 0.8, seed)[:, :, None].astype(np.float32)
    nah = step(-2.2, 0.0, f)
    lappen = (np.clip(wobble(x2, y2, 0.5, seed + 30.0) - 0.30, 0, 1) * 1.7)[:, :, None].astype(np.float32)
    mitte = top - 0.30 - (0.50 + 1.30 * lappen) * nah * nah
    dick = 0.30 + (0.15 + 0.60 * lappen) * nah
    return smax(f, np.abs(z - mitte) - dick, 0.35)


def am_dach(feld, top2, ax, zelle):
    """Wert eines Raumfelds in der Höhe der Oberkante (je Säule): Dort folgt der Rand der Grasdecke den Buckeln der Wand."""
    k = np.clip(np.rint((top2 - ax[0]) / zelle).astype(int), 0, len(ax) - 1)
    return np.take_along_axis(feld, k[:, :, None], axis=2)


def _weiten(maske):
    """Maske um eine Zelle in jede Richtung erweitern."""
    out = maske.copy()
    out[1:, :] |= maske[:-1, :]; out[:-1, :] |= maske[1:, :]; out[:, 1:] |= maske[:, :-1]; out[:, :-1] |= maske[:, 1:]
    return out


def _schnitt(ax, lo, hi):
    a, b = int(np.searchsorted(ax, lo)), int(np.searchsorted(ax, hi, side="right"))
    return slice(a, b) if b > a else None


def felder(g):
    """Abstandsfelder (Fels, Gras) aller Körper, die in das Gitter reichen."""
    x2, y2 = np.broadcast_arrays(g.x[:, :, 0], g.y[:, :, 0])
    zw = -y2
    size = (len(g.ax[0]), len(g.ax[1]), len(g.ax[2]))
    fels, gras = np.full(size, 9.0, np.float32), np.full(size, 9.0, np.float32)
    beule = wand(g)
    u = F.wellen(x2, zw).astype(np.float32)
    box = (g.ax[0][0], g.ax[0][-1], -g.ax[1][-1], -g.ax[1][0], g.ax[2][0], g.ax[2][-1])
    for st in F.STUFEN:
        ks = _schnitt(g.ax[2], st.fuss_hoehe - 20.0, st.top + 2.5)
        if ks is None:
            continue
        f2 = st.fuss(x2, zw).astype(np.float32)
        if f2.min() > 12.0:
            continue
        zz, gruen = g.z[:, :, ks], st.kind == "grass"
        th2 = st.polar(x2, zw)[1]
        f3 = f2[:, :, None] - st.aufweitung(th2[:, :, None], zz).astype(np.float32)
        top2 = (st.dach(th2) + u * (1.0 if gruen else 0.5)).astype(np.float32)
        top = top2[:, :, None]
        fels[:, :, ks] = smin(fels[:, :, ks], smax(f3 + beule[:, :, ks], zz - (top - (0.35 if gruen else 0.0)), 0.6), 0.8)
        if gruen:
            lage = decke(zz, f2[:, :, None] - F.LIPPE + am_dach(beule[:, :, ks], top2, g.ax[2][ks], g.zelle), top, x2, y2, 3.0 * st.i)
            gx, gy = np.gradient(top2, g.zelle)                # an den Stufen der Scharten stünde das Gras als grüne Wand: dort bleibt Fels
            steil = _weiten(np.hypot(gx, gy) > 1.0)
            gras[:, :, ks] = np.minimum(gras[:, :, ks], np.where(steil[:, :, None], 9.0, lage))
    for b in W.ANBAUTEN + W.KLOETZE:
        bx0, bx1, bz0, bz1, by0, by1 = b.kasten()
        if bx0 > box[1] or bx1 < box[0] or bz0 > box[3] or bz1 < box[2] or by0 > box[5] or by1 < box[4]:
            continue
        ix, iy, ks = _schnitt(g.ax[0], bx0, bx1), _schnitt(g.ax[1], -bz1, -bz0), _schnitt(g.ax[2], by0, by1)
        if ix is None or iy is None or ks is None:
            continue
        xs, ys, zs, zz, gruen = x2[ix, iy], y2[ix, iy], zw[ix, iy], g.z[:, :, ks], b.kind == "grass"
        top2 = b.oben(xs, zs).astype(np.float32)
        top = top2[:, :, None]
        if isinstance(b, W.Anbau):
            st = b.stufe
            wandf = st.fuss(xs, zs).astype(np.float32)[:, :, None] - st.aufweitung(st.polar(xs, zs)[1][:, :, None], zz).astype(np.float32)
            f3 = smax(wandf - b.vor(xs, zs).astype(np.float32)[:, :, None], b.lage(xs, zs)[1].astype(np.float32)[:, :, None], 1.6)
            k = smax(f3 + 0.5 * beule[ix, iy, ks], zz - (top - (0.35 if gruen else 0.0)), 0.5)
            if b.unten == "konsole":                       # hängt frei: unten eine dicke Kehle an der Wand, außen dünn
                dick = b.dick[1] + (b.dick[0] - b.dick[1]) * (1 - np.clip(wandf / max(b.tiefe, 1.0), 0, 1)) ** 1.3
                k = smax(k, (top - dick) - zz + 0.6 * beule[ix, iy, ks], 0.8)
            elif st.i > 0:                                 # steht auf der Schulter darunter – und endet dort, sonst begrübe er den Weg am Hang
                k = smax(k, (F.STUFEN[st.i - 1].oben(xs, zs).astype(np.float32)[:, :, None] - 2.5) - zz + 0.6 * beule[ix, iy, ks], 0.8)
            rand = smax(st.fuss(xs, zs, top2) - b.vor(xs, zs), b.lage(xs, zs)[1], 1.6).astype(np.float32)[:, :, None]
        else:
            f2 = b.fuss(xs, zs).astype(np.float32)[:, :, None]
            f3 = f2 if b.kegel else f2 - 0.10 * np.clip(b.top - zz, 0, 12.0)
            k = smax(f3 + 0.5 * min(1.0, b.rx / 5.0) * beule[ix, iy, ks], zz - (top - (0.35 if gruen else 0.0)), 0.5)
            if b.kegel:                                    # schwebender Fels: darunter ein zackiger Kegel
                k = smax(k, (top - 1.2 + (b.kegel / min(b.rx, b.rz)) * f2) - zz + 0.8 * beule[ix, iy, ks], 0.6)
            elif b.fuss_y > -7.0:
                k = smax(k, b.fuss_y - zz, 0.3)
            rand = f2
        fels[ix, iy, ks] = smin(fels[ix, iy, ks], k, 0.8)
        if gruen:
            gras[ix, iy, ks] = np.minimum(gras[ix, iy, ks], decke(zz, rand - F.LIPPE + 0.5 * am_dach(beule[ix, iy, ks], top2, g.ax[2][ks], g.zelle), top, xs, ys, b.seed))
    hx0, hx1, hy0, hy1, hz0, hz1 = berg_grotte.rahmen()        # Hohlräume herausschneiden (Gezeitengrotte)
    ix, iy, ks = _schnitt(g.ax[0], hx0, hx1), _schnitt(g.ax[1], hy0, hy1), _schnitt(g.ax[2], hz0, hz1)
    if ix is not None and iy is not None and ks is not None:
        luft = -berg_grotte.feld(g.x[ix], g.y[:, iy], g.z[:, :, ks]).astype(np.float32)
        fels[ix, iy, ks] = np.maximum(fels[ix, iy, ks], luft)
        gras[ix, iy, ks] = np.maximum(gras[ix, iy, ks], luft)
    return fels, gras


def gruppen():
    """Alle Gruppen des Bergs: (Name, Gürtel, Winkel von, bis, Höhe von, bis, Rahmen lo, hi) – der Rahmen in Blender-Achsen."""
    out = []
    for i, st in enumerate(F.STUFEN):
        n = SEKTOREN[i]
        y0, y1 = (st.fuss_hoehe + 1.6 if i else -3.0), (st.top + 1.6 if i + 1 < len(F.STUFEN) else st.top + 6.0)
        innen = (F.STUFEN[i + 1].radius * 0.80 - 8.0) if i + 1 < len(F.STUFEN) else 0.0
        aussen = 212.0 if i == 0 else (max(st.radius * 1.1 + 26.0, 100.0) if i >= 4 else st.radius * 1.1 + 26.0)
        for q in range(n):
            a0, a1 = 360.0 * q / n, 360.0 * (q + 1) / n
            pts = [(st.cx + r * math.cos(math.radians(a)), st.cz + r * math.sin(math.radians(a))) for a in np.linspace(a0 - 3, a1 + 3, 25) for r in (innen, aussen)]
            xs, zs = [p[0] for p in pts], [p[1] for p in pts]
            out.append((f"{i}_{q}", i, a0, a1, y0, y1, (min(xs), -max(zs), y0 - 2.0), (max(xs), -min(zs), y1 + 2.0)))
    return out


def gehoert(gruppe, p, rand=0.0):
    """Welche Punkte (Blender-Achsen) gehören zur Gruppe? rand > 0 lässt sie etwas in die Nachbarn ragen (deckt Nähte ab)."""
    _name, i, a0, a1, y0, y1, _lo, _hi = gruppe
    st = F.STUFEN[i]
    rho, th = st.polar(p[:, 0], -p[:, 1])
    mitte, halb = (a0 + a1) / 2, (a1 - a0) / 2
    return (p[:, 2] > y0 - rand) & (p[:, 2] <= y1 + rand) & ((np.abs(F.wrap(th - mitte)) <= halb + np.degrees(rand / np.maximum(rho, 5.0))) | (halb >= 180.0))


def ausserhalb(gruppe, p):
    """So viele Meter liegen Punkte (Blender-Achsen) außerhalb der Gruppe – 0 = innen."""
    _name, i, a0, a1, y0, y1, _lo, _hi = gruppe
    rho, th = F.STUFEN[i].polar(p[:, 0], -p[:, 1])
    mitte, halb = (a0 + a1) / 2, (a1 - a0) / 2
    seitlich = 0.0 if halb >= 180.0 else np.maximum(np.abs(F.wrap(th - mitte)) - halb, 0.0) * math.radians(1.0) * np.maximum(rho, 5.0)
    return np.maximum(seitlich, np.maximum(np.maximum(y0 - p[:, 2], p[:, 2] - y1), 0.0))


def _waehle(netz, maske_fn, g, anderes=None):
    """Behält die Dreiecke, deren Mitte zur Gruppe gehört und nicht im anderen Feld steckt (dort sieht sie niemand)."""
    if netz is None:
        return None
    v, f = netz
    mitte = v[f].mean(axis=1)
    keep = maske_fn(mitte)
    if anderes is not None:
        keep &= g.wert(anderes, mitte) > -0.14
    f = f[keep]
    if not len(f):
        return None
    used = np.unique(f)
    index = np.full(len(v), -1, np.int64)
    index[used] = np.arange(len(used))
    return v[used], index[f].astype(np.int32)


def decke_bei(p):
    """Liegt ein Punkt (Blender-Achsen) auf einer Grasdecke? Für die Farbe der Fernform."""
    x, zw, y = p[:, 0], -p[:, 1], p[:, 2]
    out = np.zeros(len(p), bool)
    for b in W.alle():
        if b.kind != "grass":
            continue
        kasten = b.kasten() if not isinstance(b, F.Stufe) else None
        nah = np.flatnonzero((x > kasten[0]) & (x < kasten[1]) & (zw > kasten[2]) & (zw < kasten[3])) if kasten else np.arange(len(p))
        if len(nah):
            out[nah] |= (b.fuss(x[nah], zw[nah]) < 1.5) & (np.abs(b.oben(x[nah], zw[nah]) - y[nah]) < 1.6)
    return out


def fernform(gruppe, zelle=2.0):
    """Grobe Hülle einer Gruppe für die Fernsicht: (Punkte, Dreiecke) oder None."""
    g = Gitter(gruppe[6], gruppe[7], zelle)
    fels, gras = felder(g)
    return _waehle(g.netz(np.minimum(fels, gras + 0.3)), lambda p: gehoert(gruppe, p, zelle), g)


def skulptur(gruppe, zelle=ZELLE, rand=0.7):
    """Formt eine Gruppe: {„fels“: (Punkte, Dreiecke) oder None, „gras“: …, „stoss“: …} – stoss ist die Hülle für die Lauffläche."""
    g = Gitter(gruppe[6], gruppe[7], zelle)
    fels, gras = felder(g)
    drin = lambda p: gehoert(gruppe, p, rand)

    def mit(netz, feld):
        """Hängt je Punkt an, wie dicht er unter der Grasdecke liegt (1 = direkt darunter, 0 = ab 1,8 m entfernt)."""
        return None if netz is None else (netz[0], netz[1], np.zeros(len(netz[0])) if feld is None else np.clip(1 - g.wert(feld, netz[0]) / 1.8, 0, 1))

    def stoss():
        """Hülle für die Lauffläche. Sie ragt SAUM Meter in die Nachbarn; dieser Saum taucht in den Fels ein. So liegt an jeder Naht
        die Fläche des Nachbarn obenauf, und keine offene Kante steht als unsichtbare Wand im Weg."""
        feld = np.minimum(fels, gras)
        netz = _waehle(g.netz(feld), lambda p: gehoert(gruppe, p, SAUM), g)
        if netz is None:
            return None
        v, f = netz[0].copy(), netz[1]
        weit = np.clip(ausserhalb(gruppe, v) / SAUM, 0.0, 1.0)
        saum = weit > 0.0
        if saum.any():
            hang = np.stack([g.wert(feld, v[saum] + d) - g.wert(feld, v[saum] - d) for d in 0.3 * np.eye(3)], axis=1)
            v[saum] -= hang / np.maximum(np.linalg.norm(hang, axis=1, keepdims=True), 1e-6) * (0.7 * weit[saum])[:, None]
        return v, f

    return {"fels": mit(_waehle(g.netz(fels), drin, g, gras), gras), "gras": mit(_waehle(g.netz(gras), drin, g, fels), None), "stoss": mit(stoss(), None)}
