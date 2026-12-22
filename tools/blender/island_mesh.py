"""Mesh-Bausteine für das Klapperklippen-Terrain: Flächen, Felsmassive mit Gesteinsschichten und Rampen.
Alle Eingaben in Godot-Koordinaten (x, y, z); intern Blender (x, -z, y)."""
import math

from mathutils import Vector

import island_shape as S

STRATA = [(0.82, 0.66, 0.48), (0.76, 0.6, 0.44), (0.86, 0.71, 0.52), (0.8, 0.63, 0.46), (0.66, 0.5, 0.4), (0.84, 0.69, 0.5)]
STEP_UP, MOSS, UNDER = (0.9, 0.78, 0.6), (0.5, 0.72, 0.32), (0.45, 0.35, 0.3)
TOPS = {"grass": ((0.47, 0.8, 0.3), (0.38, 0.66, 0.25)), "sand": ((0.96, 0.86, 0.6), (0.84, 0.72, 0.5)),
        "rock": ((0.82, 0.7, 0.52), (0.72, 0.58, 0.44))}
PATTERN = [0.0, 0.22, 0.1, 0.3, 0.15, 0.05]
PATH, SLIDE, WOOD = (0.86, 0.72, 0.5), (0.98, 0.88, 0.62), (0.56, 0.38, 0.24)
PLANK, ROPE = (0.78, 0.6, 0.4), (0.85, 0.76, 0.55)


def _noise(x: float, z: float, k: float) -> float:
    v = math.sin(x * 12.9898 + z * 78.233 + k * 37.719) * 43758.5453
    return v - math.floor(v) - 0.5


class Mesher:
    def __init__(self, builder, colored: bool):
        self.b = builder
        self.bm = builder.bm
        self.colored = colored
        self._verts: dict = {}

    def _v(self, p):
        key = (round(p[0], 3), round(p[1], 3), round(p[2], 3))
        v = self._verts.get(key)
        if v is None:
            v = self.bm.verts.new((p[0], -p[2], p[1]))
            self._verts[key] = v
        return v

    def face(self, pts, col, want=None, cols=None):
        vs = []
        vcol = {}
        for i, p in enumerate(pts):
            v = self._v(p)
            if cols is not None:
                vcol[v] = cols[i]
            if not vs or vs[-1] is not v:
                vs.append(v)
        if len(vs) > 1 and vs[0] is vs[-1]:
            vs.pop()
        if len(vs) < 3 or len(set(vs)) < len(vs):
            return
        if want is not None:
            n = Vector((0, 0, 0))
            for i in range(len(vs)):
                a, c = vs[i].co, vs[(i + 1) % len(vs)].co
                n += Vector(((a.y - c.y) * (a.z + c.z), (a.z - c.z) * (a.x + c.x), (a.x - c.x) * (a.y + c.y)))
            if n.dot(Vector((want[0], -want[2], want[1]))) < 0:
                vs.reverse()
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return
        f.smooth = False
        for loop in f.loops:
            c = (vcol.get(loop.vert, col) if cols is not None else col) if self.colored else (1, 1, 1)
            loop[self.b.col] = (c[0], c[1], c[2], 1.0)
        self.b.parts += 1

    # ------------------------------------------------------------------ Felsmassiv
    def mesa(self, piece):
        name, poly, y0, y1, top, flare, under = piece
        center = next(((m[1], m[2]) for m in S.MESAS if m[0] == name), None)
        if center is None:
            center = (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))
        cx, cz = center
        seed = sum(ord(ch) for ch in name)
        radius = sum(math.hypot(p[0] - cx, p[1] - cz) for p in poly) / len(poly)
        lip = 0.5 if y1 - y0 > 1.6 else 0.3
        wall_top = y1 - lip
        nb = max(1, round((wall_top - y0) / 2.4))
        rings = []
        cuts = [y0] + [y0 + (wall_top - y0) * k / nb + _noise(cx, cz, k + seed) * 0.9 for k in range(1, nb)] + [wall_top]
        for k in range(nb):
            s = PATTERN[(k + seed) % len(PATTERN)] - flare * radius * ((k + 1) / nb) ** 2
            if wall_top - y0 < 2.0:
                s = -flare * radius
            rings.append((cuts[k], s, k * 2, STRATA[(k * 7 + seed) % len(STRATA)]))
            rings.append((cuts[k + 1], s, k * 2 + 1, None))
        lip_s = -0.22 - flare * radius
        rings.append((wall_top, lip_s, 99, None))
        rings.append((y1, lip_s, 100, None))

        def ring_pts(y, s, key):
            out = []
            for (x, z, fixed) in poly:
                if fixed:
                    out.append((x, y, z))
                    continue
                dx, dz = x - cx, z - cz
                d = math.hypot(dx, dz) or 1.0
                off = -s + (_noise(x, z, key) * 0.5 if key < 99 else 0.0)
                out.append((x + dx / d * off, y, z + dz / d * off))
            return out

        pts = [ring_pts(y, s, key) for (y, s, key, _c) in rings]
        top_col, lip_col = TOPS[top]
        n = len(poly)
        for r in range(len(rings) - 1):
            ya, sa, ka, ca = rings[r]
            yb, sb, kb, _cb = rings[r + 1]
            lower, upper = pts[r], pts[r + 1]
            if abs(yb - ya) < 1e-6:  # Stufe zwischen zwei Schichten
                outward = sb < sa
                col = UNDER if outward else (MOSS if (ka + seed) % 3 == 0 else STEP_UP)
                if r == len(rings) - 3:
                    col = UNDER if outward else lip_col
                want = (0, -1, 0) if outward else (0, 1, 0)
                for j in range(n):
                    self.face([lower[j], lower[(j + 1) % n], upper[(j + 1) % n], upper[j]], col, want)
                continue
            col = lip_col if ka == 99 else (ca or STRATA[0])
            for j in range(n):
                a, b2 = poly[j], poly[(j + 1) % n]
                if a[2] and b2[2]:
                    out = self._cut_normal(a, b2, cx, cz)
                else:
                    mx, mz = (a[0] + b2[0]) / 2 - cx, (a[1] + b2[1]) / 2 - cz
                    out = (mx, 0, mz)
                self.face([lower[j], lower[(j + 1) % n], upper[(j + 1) % n], upper[j]], col, out)
        top_pts = pts[-1]
        tone = top_col if seed % 2 else tuple(c * 0.94 for c in top_col)
        self.face(top_pts, tone, (0, 1, 0))
        depth = S.FLOAT_DEPTH.get(name)
        if depth:  # schwebender Fels: Unterseite als zackiger Kegel
            ring = pts[0]
            mx = sum(q[0] for q in ring) / len(ring)
            mz = sum(q[2] for q in ring) / len(ring)
            mid = [(mx + (q[0] - mx) * 0.55 + _noise(q[0], q[2], 7) * 0.4, y0 - depth * 0.45, mz + (q[2] - mz) * 0.55) for q in ring]
            apex = (mx, y0 - depth, mz)
            for j in range(n):
                k = (j + 1) % n
                col = STRATA[(j + seed) % len(STRATA)]
                self.face([ring[j], ring[k], mid[k], mid[j]], col, (ring[j][0] - mx, -0.6, ring[j][2] - mz))
                self.face([mid[j], mid[k], apex], UNDER, (mid[j][0] - mx, -1.0, mid[j][2] - mz))
        elif under:
            self.face(pts[0], UNDER, (0, -1, 0))

    @staticmethod
    def _cut_normal(a, b, cx, cz):
        """Normale einer geraden Schnittwand: senkrecht zur Kante, weg von der Massiv-Mitte gesehen."""
        ex, ez = b[0] - a[0], b[1] - a[1]
        nx, nz = ez, -ex
        mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if (mx - cx) * nx + (mz - cz) * nz < 0:
            nx, nz = -nx, -nz
        return (nx, 0, nz)

    # ------------------------------------------------------------------ Rampe / Rutsche
    def ramp(self, r):
        ax, az, ay, bx, bz, by, w, kind = r
        L = math.hypot(bx - ax, bz - az)
        dx, dz = (bx - ax) / L, (bz - az) / L
        nx, nz = -dz, dx
        steps = max(2, math.ceil(L / 2.5))
        secs = []
        for i in range(steps + 1):
            t = i / steps
            x, z = ax + (bx - ax) * t, az + (bz - az) * t
            y = ay + (by - ay) * t
            g = S.height(x, z, ramps=False)
            bot = g - 0.6 if y - g < 12.0 else y - 1.2
            if kind == "bridge":
                bot = y - 0.35
            if kind == "slide" and y < 0.5:
                bot = min(bot, -2.0)
            secs.append((x, y, z, bot))
        top = {"slide": SLIDE, "bridge": PLANK}.get(kind, PATH)
        side = WOOD if kind in ("slide", "bridge") else STRATA[1]
        h = w * 0.5
        for (x, y, z, bot), (x2, y2, z2, bot2) in zip(secs, secs[1:]):
            l1, r1 = (x + nx * h, y, z + nz * h), (x - nx * h, y, z - nz * h)
            l2, r2 = (x2 + nx * h, y2, z2 + nz * h), (x2 - nx * h, y2, z2 - nz * h)
            self.face([l1, l2, r2, r1], top if (kind != "bridge" or int(x * 3 + z * 3) % 2) else WOOD, (0, 1, 0))
            self.face([l1, l2, (l2[0], bot2, l2[2]), (l1[0], bot, l1[2])], side, (nx, 0, nz))
            self.face([r1, r2, (r2[0], bot2, r2[2]), (r1[0], bot, r1[2])], side, (-nx, 0, -nz))
            if bot > y - 1.3 or bot2 > y2 - 1.3:  # freitragend: Unterseite
                self.face([(l1[0], bot, l1[2]), (l2[0], bot2, l2[2]), (r2[0], bot2, r2[2]), (r1[0], bot, r1[2])], UNDER, (0, -1, 0))
            if kind == "bridge":  # Seilgeländer auf 0.75–0.95 m
                for sgn in (1, -1):
                    o1 = (x + nx * h * sgn, y, z + nz * h * sgn)
                    o2 = (x2 + nx * h * sgn, y2, z2 + nz * h * sgn)
                    self.face([(o1[0], y + 0.75, o1[2]), (o2[0], y2 + 0.75, o2[2]), (o2[0], y2 + 0.95, o2[2]), (o1[0], y + 0.95, o1[2])], ROPE, (nx * sgn, 0, nz * sgn))
                    self.face([(o1[0], y + 0.75, o1[2]), (o2[0], y2 + 0.75, o2[2]), (o2[0], y2 + 0.95, o2[2]), (o1[0], y + 0.95, o1[2])], ROPE, (-nx * sgn, 0, -nz * sgn))
                    self.b.box((o1[0], -o1[2], y + 0.45), (0.14, 0.14, 0.9), WOOD if self.colored else (1, 1, 1))
            if kind == "slide":
                for sgn in (1, -1):
                    o1 = (x + nx * h * sgn, y, z + nz * h * sgn)
                    o2 = (x2 + nx * h * sgn, y2, z2 + nz * h * sgn)
                    i1 = (x + nx * (h - 0.35) * sgn, y, z + nz * (h - 0.35) * sgn)
                    i2 = (x2 + nx * (h - 0.35) * sgn, y2, z2 + nz * (h - 0.35) * sgn)
                    up = 0.7
                    self.face([i1, i2, (i2[0], y2 + up, i2[2]), (i1[0], y + up, i1[2])], WOOD, (-nx * sgn, 0, -nz * sgn))
                    self.face([(i1[0], y + up, i1[2]), (i2[0], y2 + up, i2[2]), (o2[0], y2 + up, o2[2]), (o1[0], y + up, o1[2])], WOOD, (0, 1, 0))
                    self.face([o1, o2, (o2[0], y2 + up, o2[2]), (o1[0], y + up, o1[2])], WOOD, (nx * sgn, 0, nz * sgn))
        for (x, y, z, bot), sgn in ((secs[0], -1), (secs[-1], 1)):
            l, rr = (x + nx * h, y, z + nz * h), (x - nx * h, y, z - nz * h)
            self.face([l, rr, (rr[0], bot, rr[2]), (l[0], bot, l[2])], side, (dx * sgn, 0, dz * sgn))
        if kind == "slide":  # Stützpfeiler unter freitragenden Abschnitten
            for i, (x, y, z, bot) in enumerate(secs):
                g = S.height(x, z, ramps=False)
                if i % 3 == 1 and bot > g + 1.0:
                    hh = bot - g + 1.0
                    self.b.box((x, -z, g - 1.0 + hh / 2), (0.8, 0.8, hh), WOOD if self.colored else (1, 1, 1))
