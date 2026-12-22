"""Piccolo motore di disegno 3D (isometrico) che produce SVG statico.

Le scene si costruiscono due volte: la prima a scala 1 per misurare l'ingombro,
la seconda con scala e spostamento che le fanno stare nel riquadro richiesto.
I pezzi che cambiano con lo stato stanno in gruppi con opacità o classe legate
a un nome tra doppie graffe: li accende l'artboard, da renderVals().
"""
import math

C30 = math.cos(math.radians(30))
S30 = 0.5


def _rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _hex(r, g, b):
    return '#%02X%02X%02X' % tuple(max(0, min(255, int(round(v)))) for v in (r, g, b))


def shade(h, f):
    """f > 1 schiarisce verso il bianco, f < 1 scurisce."""
    r, g, b = _rgb(h)
    if f >= 1:
        t = f - 1
        return _hex(r + (255 - r) * t, g + (255 - g) * t, b + (255 - b) * t)
    return _hex(r * f, g * f, b * f)


def fmt(ps):
    return ' '.join(f'{x:.1f},{y:.1f}' for x, y in ps)


def hull(points):
    pts = sorted(set((round(x, 2), round(y, 2)) for x, y in points))
    if len(pts) <= 2:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


class Scene:
    def __init__(self, s=1.0, ox=0.0, oy=0.0, prefix='s'):
        self.s, self.ox, self.oy = s, ox, oy
        self.out, self.pts, self.defs = [], [], {}
        self.gid = 0
        self.prefix = prefix
        self.mini = False

    # proiezione --------------------------------------------------------
    def P(self, x, y, z, track=True):
        s = self.s
        X = (x - y) * C30 * s + self.ox
        Y = (x + y) * S30 * s - z * s + self.oy
        if track:
            self.pts.append((X, Y))
        return X, Y

    def add(self, svg):
        self.out.append(svg)

    def track(self, X, Y):
        self.pts.append((X, Y))

    def _id(self):
        self.gid += 1
        return f'{self.prefix}{self.gid}'

    # sfumature e motivi ---------------------------------------------------
    def lin(self, c1, c2, horizontal=True):
        key = ('l', c1, c2, horizontal)
        if key not in self.defs:
            gid = self._id()
            x2, y2 = ('1', '0') if horizontal else ('0', '1')
            self.defs[key] = (gid, f'<linearGradient id="{gid}" x1="0" y1="0" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{c1}"></stop><stop offset="1" stop-color="{c2}"></stop></linearGradient>')
        return f'url(#{self.defs[key][0]})'

    def rad(self, c, inner=0.9, outer=0.0, mid=None):
        key = ('r', c, inner, outer, mid)
        if key not in self.defs:
            gid = self._id()
            stops = f'<stop offset="0" stop-color="{c}" stop-opacity="{inner}"></stop>'
            if mid is not None:
                stops += f'<stop offset="0.45" stop-color="{c}" stop-opacity="{mid}"></stop>'
            stops += f'<stop offset="1" stop-color="{c}" stop-opacity="{outer}"></stop>'
            self.defs[key] = (gid, f'<radialGradient id="{gid}">{stops}</radialGradient>')
        return f'url(#{self.defs[key][0]})'

    def ball(self, light, dark):
        key = ('b', light, dark)
        if key not in self.defs:
            gid = self._id()
            self.defs[key] = (gid, f'<radialGradient id="{gid}" cx="0.35" cy="0.3" r="0.75"><stop offset="0" stop-color="{light}"></stop><stop offset="1" stop-color="{dark}"></stop></radialGradient>')
        return f'url(#{self.defs[key][0]})'

    def plane_matrix(self, o3, u3, v3):
        X0, Y0 = self.P(*o3, track=False)
        Xu, Yu = self.P(o3[0] + u3[0], o3[1] + u3[1], o3[2] + u3[2], track=False)
        Xv, Yv = self.P(o3[0] + v3[0], o3[1] + v3[1], o3[2] + v3[2], track=False)
        return f'matrix({Xu - X0:.4f},{Yu - Y0:.4f},{Xv - X0:.4f},{Yv - Y0:.4f},{X0:.2f},{Y0:.2f})'

    def pattern(self, name, z, w, h, inner):
        """Motivo ripetuto steso sul piano orizzontale a quota z, in unità di scena."""
        key = ('p', name)
        if key not in self.defs:
            gid = self._id()
            m = self.plane_matrix((0, 0, z), (1, 0, 0), (0, 1, 0))
            self.defs[key] = (gid, f'<pattern id="{gid}" width="{w}" height="{h}" patternUnits="userSpaceOnUse" patternTransform="{m}">{inner}</pattern>')
        return f'url(#{self.defs[key][0]})'

    # gruppi --------------------------------------------------------------
    def open(self, hole=None, extra='', **solo_3d):
        o = f' opacity="{{{{{hole}}}}}"' if hole else ''
        self.add(f'<g{o}{extra}>')

    def close(self):
        self.add('</g>')

    # primitive -----------------------------------------------------------
    def poly(self, pts3, fill, stroke=None, sw=1.0, extra='', track=True):
        ps = [self.P(*q, track=track) for q in pts3]
        st = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ''
        self.add(f'<polygon points="{fmt(ps)}" fill="{fill}"{st}{extra}></polygon>')

    def box(self, x, y, z, w, d, h, col, stroke=None, sw=0.8, top=None, front=None, side=None, extra=''):
        t = top or shade(col, 1.28)
        l = front or col
        r = side or shade(col, 0.8)
        for pts, c in (
            ([(x, y, z + h), (x + w, y, z + h), (x + w, y + d, z + h), (x, y + d, z + h)], t),
            ([(x, y + d, z), (x + w, y + d, z), (x + w, y + d, z + h), (x, y + d, z + h)], l),
            ([(x + w, y, z), (x + w, y + d, z), (x + w, y + d, z + h), (x + w, y, z + h)], r),
        ):
            self.poly(pts, c, stroke, sw, extra)

    def circle_pts(self, c3, r, axis, n=40, track=True):
        cx, cy, cz = c3
        out = []
        for i in range(n):
            t = 2 * math.pi * i / n
            a, b = r * math.cos(t), r * math.sin(t)
            if axis == 'z':
                q = (cx + a, cy + b, cz)
            elif axis == 'x':
                q = (cx, cy + a, cz + b)
            else:
                q = (cx + a, cy, cz + b)
            out.append(self.P(*q, track=track))
        return out

    def disc(self, c3, r, fill, extra='', n=28, track=True):
        self.add(f'<polygon points="{fmt(self.circle_pts(c3, r, "z", n, track))}" fill="{fill}"{extra}></polygon>')

    def cyl(self, c3, r, length, axis, col, cap=None, stroke=None, sw=0.8, extra=''):
        """Cilindro: c3 è il centro della base; si allunga lungo l'asse (x, y o z)."""
        cx, cy, cz = c3
        e = {'x': (length, 0, 0), 'y': (0, length, 0), 'z': (0, 0, length)}[axis]
        a = self.circle_pts(c3, r, axis)
        b = self.circle_pts((cx + e[0], cy + e[1], cz + e[2]), r, axis)
        hp = hull(a + b)
        g = self.lin(shade(col, 1.25), shade(col, 0.7)) if axis == 'z' else self.lin(shade(col, 1.2), shade(col, 0.72), horizontal=False)
        st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
        self.add(f'<polygon points="{fmt(hp)}" fill="{g}"{st}{extra}></polygon>')
        self.add(f'<polygon points="{fmt(b)}" fill="{cap or shade(col, 1.3)}"{st}{extra}></polygon>')

    def sphere(self, c3, r, light, dark, extra=''):
        X, Y = self.P(*c3)
        R = r * self.s * 1.2247
        self.track(X - R, Y - R)
        self.track(X + R, Y + R)
        self.add(f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="{R:.1f}" fill="{self.ball(light, dark)}"{extra}></circle>')

    def glow(self, c3, R, col, extra='', inner=0.75):
        X, Y = self.P(*c3, track=False)
        self.add(f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="{R:.1f}" fill="{self.rad(col, inner, 0.0, inner * 0.35)}"{extra}></circle>')

    def line(self, pts3, stroke, sw, extra='', cap='round', dash=None, track=True):
        ps = [self.P(*q, track=track) for q in pts3]
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<polyline points="{fmt(ps)}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="{cap}" stroke-linejoin="round"{d}{extra}></polyline>')

    def cable(self, pts3, col, sw=3.2, extra=''):
        """Un cavo: bordo scuro, colore e un filo di luce."""
        self.line(pts3, shade(col, 0.55), sw + 1.6, extra)
        self.line(pts3, col, sw, extra)
        self.line(pts3, shade(col, 1.45), max(0.8, sw * 0.28), extra, track=False)

    def halo(self, pts3, col='#FF7A1A', w=2.8):
        """Alone morbido attorno a un conduttore: dice che lì c'è tensione. w è lo spessore del filo, nelle unità della scena.
        Tre passate senza filtri: la più stretta sporge appena dal filo ed è la più decisa, così si legge anche sul bianco."""
        ps = fmt([self.P(*q, track=False) for q in pts3])
        px = w * self.s
        base = f'<polyline class="halo" points="{ps}" fill="none" stroke="{col}" stroke-linecap="round" stroke-linejoin="round"'
        self.add(f'{base} stroke-width="{px + 15:.1f}" opacity="0.10"></polyline>{base} stroke-width="{px + 9:.1f}" opacity="0.20"></polyline>'
                 f'{base} stroke-width="{px + 4:.1f}" opacity="0.50"></polyline>')

    def flow(self, pts3, sw=3.0, col='#FFF0B0'):
        """Percorso della corrente: i trattini che scorrono, con una scia chiara appena accennata (l'alone arancione resta solo alla tensione)."""
        ps = fmt([self.P(*q, track=False) for q in pts3])
        base = f'points="{ps}" fill="none" stroke-linecap="round" stroke-linejoin="round"'
        self.add(f'<polyline class="fglow" {base} stroke="{col}" stroke-width="{sw + 4}" opacity="0.16"></polyline>')
        self.add(f'<polyline class="flow" {base} stroke="#FFF0B0" stroke-width="{sw}" stroke-dasharray="1.5 9"></polyline>')

    def pool(self, c3, r, col, hole=None, n=40):
        """Una pozza di luce sul pavimento, legata a un nome."""
        o = f' opacity="{{{{{hole}}}}}"' if hole else ''
        self.add(f'<polygon points="{fmt(self.circle_pts(c3, r, "z", n))}" fill="{self.rad(col, 0.75, 0.0, 0.3)}"{o}></polygon>')

    def ring(self, c3, r, stroke, sw=0.9, n=28):
        """Un cerchio vuoto sul piano, come nelle serigrafie."""
        self.add(f'<polygon points="{fmt(self.circle_pts(c3, r, "z", n))}" fill="none" stroke="{stroke}" stroke-width="{sw}"></polygon>')

    def tag(self, name=None, detail=False):
        """Dice a quale pezzo appartiene quello che segue: serve solo al 3D vero."""

    def shadow(self, pts3, dz=3.0, grow=5.0, op=0.16, col='#000000'):
        """Ombra a terra: tre sagome via via più larghe fanno la penombra."""
        ps = fmt([self.P(q[0], q[1], q[2] - dz, track=False) for q in pts3])
        for k in (0, 1, 2):
            w = grow * k * self.s
            st = f' stroke="{col}" stroke-width="{w:.1f}" stroke-linejoin="round"' if k else ''
            self.add(f'<polygon points="{ps}" fill="{col}"{st} opacity="{op}"></polygon>')

    def text_plane(self, o3, u3, v3, txt, size, fill, weight=600, anchor='start', family="'Barlow Semi Condensed', sans-serif", extra=''):
        """Testo appoggiato su un piano: u è la direzione della scritta, v quella verso il basso."""
        X0, Y0 = self.P(*o3, track=False)
        Xu, Yu = self.P(o3[0] + u3[0], o3[1] + u3[1], o3[2] + u3[2], track=False)
        Xv, Yv = self.P(o3[0] + v3[0], o3[1] + v3[1], o3[2] + v3[2], track=False)
        a, b, c, d = Xu - X0, Yu - Y0, Xv - X0, Yv - Y0
        self.add(f'<text transform="matrix({a:.4f},{b:.4f},{c:.4f},{d:.4f},{X0:.1f},{Y0:.1f})" font-size="{size}" font-family="{family}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{txt}</text>')

    def label(self, X, Y, txt, size=12, fill='#15202E', weight=600, anchor='start', extra=''):
        self.add(f'<text x="{X:.1f}" y="{Y:.1f}" font-size="{size}" font-family="Barlow, sans-serif" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{txt}</text>')


def build(fn, W, H, pad=10, box=None, prefix='s', mini=False):
    """Costruisce la scena due volte e la fa stare nel riquadro box = (x, y, larghezza, altezza)."""
    bx, by, bw_, bh_ = box or (pad, pad, W - 2 * pad, H - 2 * pad)
    s0 = Scene(1.0, 0, 0, prefix)
    s0.mini = mini
    fn(s0)
    xs = [p[0] for p in s0.pts]
    ys = [p[1] for p in s0.pts]
    bw, bh = max(xs) - min(xs), max(ys) - min(ys)
    s = min(bw_ / bw, bh_ / bh)
    ox = bx - min(xs) * s + (bw_ - bw * s) / 2
    oy = by - min(ys) * s + (bh_ - bh * s) / 2
    sc = Scene(s, ox, oy, prefix)
    sc.mini = mini
    fn(sc)
    defs = ''.join(v[1] for v in sc.defs.values())
    return sc, f'<defs>{defs}</defs>', ''.join(sc.out)
