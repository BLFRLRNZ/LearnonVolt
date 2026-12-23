"""Registra una scena come elenco di solidi in coordinate 3D, per il motore 3D vero dell'app.

Ha gli stessi metodi di iso3d.Scene, così le scene di scenes.py si disegnano una volta sola:
là diventano SVG in assonometria, qui un elenco JSON che appsrc/lov3d.js trasforma in modelli da girare.
"""
import re
from iso3d import shade

SREF = 2.5          # scala a cui sono pensati gli spessori in pixel: qui diventano unità della scena
METAL = {'#C9CED6', '#C9A227', '#9AA3AF', '#D5DAE1', '#E3BE4A', '#C8752F', '#C9793A', '#D5D9DE', '#E2C068', '#B79C5E', '#8A929C', '#B9C0CA'}      # i colori che nelle scene sono sempre metallo: acciaio, ottone, rame, stagno


def _met(col):
    return {'metal': 1} if isinstance(col, str) and col.upper() in METAL else {}


def _mix(a, b, t=0.5):
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02X%02X%02X' % tuple(round(x + (y - x) * t) for x, y in zip(pa, pb))


def _extra(extra):
    """Quello che nell'SVG stava negli attributi in più: opacità fissa, opacità legata a un nome, tratteggio."""
    out = {}
    if not extra:
        return out
    m = re.search(r'(?<![-\w])opacity="\{\{(\w+)\}\}"', extra)
    if m:
        out['hole'] = m.group(1)
    m = re.search(r'(?<![-\w])opacity="([\d.]+)"', extra)
    if m:
        out['op'] = float(m.group(1))
    m = re.search(r'fill-opacity="([\d.]+)"', extra)
    if m:
        out['fo'] = float(m.group(1))
    m = re.search(r'stroke-dasharray="([\d. ]+)"', extra)
    if m:
        out['dash'] = [float(x) / SREF for x in m.group(1).split()]
    m = re.search(r'data-up="([-\d.]+)"', extra)            # un piano con l'altezza scelta a mano: serve a impilarne più d'uno nell'ordine voluto
    if m:
        out['up'] = float(m.group(1))
    return out


def _r(p):
    """Un punto o un vettore, con x e y scambiate: l'assonometria delle scene guarda il mondo «a specchio» rispetto a un 3D
    con la z in alto, e così la vista di partenza resta quella di sempre (e le scritte si leggono dritte)."""
    return [round(float(p[1]), 2), round(float(p[0]), 2), round(float(p[2]), 2)]


class Rec:
    rec = True

    def __init__(self, mini=False):
        self.s = SREF
        self.mini = mini
        self.root = []
        self.stack = [self.root]
        self.lo = [1e9] * 3
        self.hi = [-1e9] * 3
        self._tag = None
        self._detail = 0
        self.quiet = False      # quando è vero, quello che si disegna non allarga l'ingombro della scena

    # --- quello che serve solo all'SVG ---------------------------------
    def P(self, x, y, z, track=True):
        return 0.0, 0.0

    def track(self, X, Y):
        pass

    def add(self, svg):
        raise RuntimeError('SVG scritto a mano in una scena: ' + svg[:70])

    def lin(self, c1, c2, horizontal=True):
        return _mix(c1, c2)

    def rad(self, c, inner=0.9, outer=0.0, mid=None):
        return c

    def ball(self, light, dark):
        return _mix(light, dark)

    def pattern(self, name, z, w, h, inner):
        return 'pattern|' + name

    def label(self, *a, **k):
        pass

    # --- struttura ------------------------------------------------------
    def _op(self, t, track=None, **kw):
        op = dict(t=t, **kw)
        if self._tag:
            op['tag'] = self._tag
            if self._detail:
                op['det'] = self._detail
        self.stack[-1].append(op)
        for q in (() if self.quiet else track or ()):
            for i in range(3):
                self.lo[i] = min(self.lo[i], q[i])
                self.hi[i] = max(self.hi[i], q[i])
        return op

    def open(self, hole=None, extra='', dyn=None, lift=None, grow=None, lazy=None, ease=None):
        g = dict(t='g', kids=[])
        if lazy:                # si costruisce solo quando serve: 1 = quando il suo valore lo accende, 'det' = la prima volta che si isola un pezzo
            g['lazy'] = lazy
        if hole:
            g['hole'] = hole
        if dyn:                 # un gruppo che il motore muove da solo: lift = il valore che dice di quanto sale, grow = quello che dice di quanto si allunga in z
            g['dyn'] = dyn
            if lift:
                g['lift'] = lift
            if grow:
                g['grow'] = grow
            if ease:            # il suo passo, in millisecondi, quando non va bene quello di tutti
                g['ease'] = ease
        m = re.search(r'class="\{\{(\w+)\}\}"', extra or '')
        if m:
            g['cls'] = m.group(1)
        self.stack[-1].append(g)
        self.stack.append(g['kids'])

    def close(self):
        self.stack.pop()

    def tag(self, name=None, detail=False):
        """detail: 1 = si vede solo a pezzo isolato, 2 = nella scena e anche a pezzo isolato."""
        self._tag, self._detail = name, int(detail)

    # --- solidi ---------------------------------------------------------
    def poly(self, pts3, fill, stroke=None, sw=1.0, extra='', track=True):
        if isinstance(fill, str) and fill.startswith('pattern|'):
            self._op('floor', kind=fill.split('|')[1], z=round(pts3[0][2], 2))
            return
        kw = _extra(extra)
        if stroke:
            kw['stroke'] = stroke
            kw['sw'] = round(sw / SREF, 3)
        if fill and fill != 'none':
            kw['fill'] = fill
        self._op('poly', pts3 if track else None, pts=[_r(q) for q in pts3], **kw)

    def box(self, x, y, z, w, d, h, col, stroke=None, sw=0.8, top=None, front=None, side=None, extra=''):
        self._op('box', [(x, y, z), (x + w, y + d, z + h)], p=_r((x, y, z)), s=_r((w, d, h)), c=col if _met(col) else (top or shade(col, 1.28)), **_met(col), **_extra(extra))

    def disc(self, c3, r, fill, extra='', n=28, track=True):
        self._op('disc', c=_r(c3), r=r, fill=fill, **_extra(extra))

    def cyl(self, c3, r, length, axis, col, cap=None, stroke=None, sw=0.8, extra=''):
        e = {'x': (length, 0, 0), 'y': (0, length, 0), 'z': (0, 0, length)}[axis]
        ends = [(c3[0] - r, c3[1] - r, c3[2] - r), (c3[0] + e[0] + r, c3[1] + e[1] + r, c3[2] + e[2] + r)]
        self._op('cyl', ends, c=_r(c3), r=r, len=length, axis={'x': 'y', 'y': 'x', 'z': 'z'}[axis], col=col, **_met(col), **_extra(extra))

    def rod(self, a3, b3, r, col, extra=''):
        """Un cilindro pieno da a3 a b3, coi fondi chiusi: per i corpi messi di traverso, dove cyl (che segue solo gli assi) non arriva."""
        lo = tuple(min(a3[i], b3[i]) - r for i in range(3)); hi = tuple(max(a3[i], b3[i]) + r for i in range(3))
        self._op('rod', [lo, hi], a=_r(a3), b=_r(b3), r=r, col=col, **_met(col), **_extra(extra))

    def sphere(self, c3, r, light, dark, extra=''):
        kw = _extra(extra)
        self._op('sph', [(c3[0] - r, c3[1] - r, c3[2] - r), (c3[0] + r, c3[1] + r, c3[2] + r)], c=_r(c3), r=r,
                 col=_mix(light, dark, 0.35 if 'hole' in kw else 0.3), **kw)

    def glow(self, c3, R, col, extra='', inner=0.75):
        self._op('glow', c=_r(c3), r=round(R / SREF, 2), col=col, **_extra(extra))

    def pool(self, c3, r, col, hole=None, n=40):
        self._op('pool', c=_r(c3), r=r, col=col, **({'hole': hole} if hole else {}))

    def ring(self, c3, r, stroke, sw=0.9, n=28):
        self._op('ring', c=_r(c3), r=r, col=stroke, w=round(sw / SREF, 3))

    def line(self, pts3, stroke, sw, extra='', cap='round', dash=None, track=True):
        kw = _extra(extra)
        if dash:
            kw['dash'] = [float(x) / SREF for x in str(dash).split()]
        self._op('line', pts3 if track else None, pts=[_r(q) for q in pts3], col=stroke, w=round(sw / SREF, 3), **(_met(stroke) if sw / SREF >= 0.5 and 'dash' not in kw else {}), **kw)

    def cable(self, pts3, col, sw=3.2, extra=''):
        self._op('cable', pts3, pts=[_r(q) for q in pts3], col=col, w=round((sw + 1.6) / SREF, 3), **_extra(extra))

    def striped(self, pts3, col, col2, sw=2.8):
        self._op('cable', pts3, pts=[_r(q) for q in pts3], col=col, col2=col2, w=round((sw + 1.6) / SREF, 3))

    def halo(self, pts3, col='#FF7A1A', w=2.8):
        self._op('halo', pts=[_r(q) for q in pts3], col=col, w=round((w + 1.6) / SREF, 3))

    def flow(self, pts3, sw=3.0, col='#FFF0B0', gap=None):
        """gap: palline più rade (2 = una ogni due), per le correnti piccole."""
        self._op('flow', pts=[_r(q) for q in pts3], **({'gap': gap} if gap else {}))

    def grid(self, o3, nx, ny, dx, dy, w, d, fill, up=None):
        """Una griglia di quadretti piatti, tutti uguali: nx per ny, il primo centrato in o3, larghi w (in x) e profondi d (in y)."""
        self._op('grid', o=_r(o3), n=[ny, nx], d=[dy, dx], s=[d, w], fill=fill, **({'up': up} if up is not None else {}))

    def shadow(self, pts3, dz=3.0, grow=5.0, op=0.16, col='#000000'):
        self._op('shadow', pts=[_r(q) for q in pts3], op=op, grow=grow, col=col)

    def text_plane(self, o3, u3, v3, txt, size, fill, weight=600, anchor='start', family='', extra=''):
        self._op('text', o=_r(o3), u=_r(u3), v=_r(v3), txt=txt, size=size, col=fill, weight=weight, anchor=anchor, **_extra(extra))

    def circle_pts(self, c3, r, axis, n=40, track=True):
        return []

    # --- solo qui, nel 3D vero ----------------------------------------
    def part(self, kind, pos3, o, along='x', sc=None, track=None, flip=False):
        """Un pezzo della libreria (appsrc/parts3d.js): il suo asse x corre lungo `along`; flip lo capovolge (una lampadina appesa)."""
        kw = dict(k=kind, o=o, pos=_r(pos3))
        if flip:
            kw['rot'] = [3.14159265, 0, 1.5707963 if along == 'x' else 0]
        elif along == 'x':
            kw['rz'] = 1.5707963
        if sc:
            kw['sc'] = sc
        self._op('part', track, **kw)

    def fin(self, **kw):
        """Ritocca l'ultimo solido registrato: finitura (m), metallo, spigoli smussati (rd)."""
        self.stack[-1][-1].update(kw)


def export(fn, mini=False):
    """Esegue una scena e ne rende l'elenco dei solidi con l'ingombro di ciò che conta."""
    rc = Rec(mini)
    fn(rc)
    assert len(rc.stack) == 1, 'gruppi non chiusi'
    return dict(ops=rc.root, lo=_r(rc.lo), hi=_r(rc.hi))


if __name__ == '__main__':
    import json, scenes as S
    for name, fn in (('banco', S.banco), ('casa', lambda s: S.casa(s, 'lab')), ('dev', lambda s: S.casa(s, 'dev')), ('scheda', S.scheda)):
        d = export(fn)
        n = [0]
        kinds = {}

        def walk(ops):
            for o in ops:
                kinds[o['t']] = kinds.get(o['t'], 0) + 1
                n[0] += 1
                if o['t'] == 'g':
                    walk(o['kids'])
        walk(d['ops'])
        print(name, n[0], 'elementi', len(json.dumps(d, ensure_ascii=False, separators=(',', ':'))), 'byte', d['lo'], d['hi'], kinds)
