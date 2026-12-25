"""Felder für Landschaften: Abstandsfelder in der Ebene (negativ = innen), weiche Verknüpfungen und Rauschen. Alle Funktionen nehmen
numpy-Felder beliebiger Form (Gitter oder Punktlisten). Maße in Metern, Blender-Achsen: x Osten, y Norden, z oben."""
import numpy as np


def smin(a, b, k):
    """Weiche Vereinigung zweier Abstandsfelder (k = Rundung in m)."""
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def smax(a, b, k):
    """Weicher Schnitt: wie max(a, b), die Kante mit k gerundet."""
    return -smin(-a, -b, k)


def step(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def ellipse(x, y, c, r):
    """Ellipse um c mit Halbachsen r (Näherung des Abstands, an der Kante genau)."""
    qx, qy = (x - c[0]) / r[0], (y - c[1]) / r[1]
    k = np.sqrt(qx * qx + qy * qy)
    return (k - 1.0) * min(r) * (0.5 + 0.5 * np.minimum(k, 1.0))


def capsule(x, y, a, b, r):
    """Strecke a–b mit Radius r; gibt (Abstand, Lage 0..1 entlang der Strecke) zurück."""
    ax, ay = b[0] - a[0], b[1] - a[1]
    t = np.clip(((x - a[0]) * ax + (y - a[1]) * ay) / (ax * ax + ay * ay), 0, 1)
    return np.hypot(x - a[0] - ax * t, y - a[1] - ay * t) - r, t


def wobble(x, y, freq, seed=0.0, octaves=4):
    """Glattes Rauschen in der Ebene aus überlagerten, gegeneinander verdrehten Wellen (-1..1, deterministisch). freq in rad/m:
    die längste Welle misst 6,28 / freq Meter. Weniger Oktaven = nur die großen Formen, ohne Kleingewelle."""
    out, amp, f, total = 0.0, 1.0, freq, 0.0
    for i in range(octaves):
        a, b = seed * 1.7 + i * 2.31, seed * 0.9 + i * 1.13
        c, s = np.cos(0.9 * i + seed), np.sin(0.9 * i + seed)
        u, v = (x * c - y * s) * f, (x * s + y * c) * f
        out = out + amp * np.sin(u + a + 1.3 * np.sin(v * 0.71 + b)) * np.cos(v * 1.17 + b)
        total += amp
        amp *= 0.5
        f *= 2.03
    return out / total


def wobble3(x, y, z, freq, seed=0.0):
    """Dasselbe im Raum (für Felswände)."""
    out, amp, f, total = 0.0, 1.0, freq, 0.0
    for i in range(3):
        a, b, c = seed * 1.7 + i * 2.31, seed * 0.9 + i * 1.13, seed * 2.9 + i * 0.71
        out = out + amp * np.sin(x * f + a + np.sin(z * f * 0.8 + b)) * np.sin(y * f * 1.1 + b + np.sin(x * f * 0.6 + c)) * np.cos(z * f * 1.3 + c)
        total += amp
        amp *= 0.5
        f *= 2.1
    return out / total


def polyline(points, spacing):
    """Punkte im festen Abstand entlang eines geglätteten Linienzugs: (Orte (n, 2), Richtungen (n, 2))."""
    p = np.asarray(points, float)
    fine = []
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    for i in range(len(p) - 1):
        a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
        for t in np.linspace(0, 1, 24, endpoint=False):
            fine.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    fine = np.array(fine + [p[-1]])
    seg = np.hypot(*np.diff(fine, axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)])
    at = np.arange(0, s[-1], spacing)
    pos = np.column_stack([np.interp(at, s, fine[:, 0]), np.interp(at, s, fine[:, 1])])
    ahead = np.column_stack([np.interp(at + 0.2, s, fine[:, 0]), np.interp(at + 0.2, s, fine[:, 1])]) - pos
    return pos, ahead / np.maximum(np.hypot(*ahead.T), 1e-6)[:, None]


def to_line(x, y, pts):
    """Abstand zu einem Linienzug aus dicht liegenden Punkten (n, 2) – einfach der nächste Punkt."""
    d = np.full(np.shape(x), 1e9)
    for px, py in pts:
        d = np.minimum(d, np.hypot(x - px, y - py))
    return d
