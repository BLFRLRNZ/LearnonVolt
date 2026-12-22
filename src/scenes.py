"""Le scene 3D dei tre laboratori, ognuna sul suo piano di lavoro.

Circuiti: un ripiano bianco su un tappetino da taglio verde.
Elettricista: una stanza bianca, come un plastico, su una cianografia.
Schede e PCB: la scheda su uno schermo CAD a puntini.

I pezzi che dipendono dallo stato stanno in gruppi con opacità ({{g3}}) e
classe ({{cl3}}) legate a un nome: l'artboard li accende da renderVals().
"""
import re
from iso3d import Scene, build, shade, fmt

BROWN, BLUE, DARK, RED = '#8B5A2B', '#2F6FD6', '#39424F', '#D93A2B'
YG_Y, YG_G = '#E6C619', '#2E9E44'
BRASS, STEEL = '#C9A227', '#C9CED6'
INK = {'mat': '#B9E86B', 'blue': '#A9D2FF', 'cad': '#CDB2FF'}
HEAD = "'Barlow Semi Condensed', sans-serif"

# punti toccabili, in coordinate di scena
SPOTS = {
    'banco': {'fili': (94, 52, 2.6), 'pila': (11, 36, 14), 'lampadina': (88, 47.5, 2.5), 'interruttore': (67, 60, 7), 'resled': (84, 16, 12), 'multimetro': (20, 68, 5)},
    'casa': {'contatore': (3, 65, 36), 'quadro': (3.5, 48, 36), 'cavi': (1.5, 10, 50.5), 'scatola': (2.2, 28, 45), 'lampada': (44.5, 38, 29), 'interruttore': (44, 1.2, 24)},
    'dev': {'A': (1.2, 28, 24), 'B': (44, 1.2, 24)},
    'scheda': {'quarzo': (64, 10, 3.6), 'connettore': (92, 22, 9.5), 'smd': (80, 50, 2.6), 'scheda': (86, 60, 2.4), 'morsetto': (5.5, 38, 9.9), 'resled': (29, 34, 8), 'regcap': (31, 15, 9), 'mcu': (64, 30, 4)},
}


def H(n):
    return '{{' + n + '}}'


def freeze(svg, vals):
    """Ferma una scena in uno stato: sostituisce ogni nome col suo valore."""
    def sub(m):
        k = m.group(1)
        if k in vals:
            return str(vals[k])
        return '' if k.startswith('cl') or k in ('view', 'bk') else '0'
    return re.sub(r'\{\{\s*(\w+)\s*\}\}', sub, svg)


def earth(sc, pts, sw=2.8):
    if hasattr(sc, 'striped'):
        return sc.striped(pts, YG_Y, YG_G, sw)
    sc.line(pts, shade(YG_G, 0.6), sw + 1.6)
    sc.line(pts, YG_Y, sw)
    sc.line(pts, YG_G, sw, dash='3.5 3.5', cap='butt', track=False)


def bulb(sc, c3, r, hole, glowR):
    """Lampadina: spenta sempre, accesa sopra con opacità legata."""
    sc.sphere(c3, r, '#FFFFFF', '#AEB8C4')
    sc.sphere(c3, r, '#FFFDF0', '#FFC53D', extra=f' opacity="{H(hole)}"')
    sc.glow(c3, glowR, '#FFD45C', extra=f' opacity="{H(hole)}"', inner=0.6)


def grp(sc, step, plain=False):
    """Il gruppo dei pezzi di una lezione: compare, con la sua animazione, quando la lezione arriva."""
    if plain:
        sc.open(None)
    else:
        sc.open(f'g{step}', f' class="{H("cl" + str(step))}"')


# ---------------------------------------------------------------------------
# I piani di lavoro
# ---------------------------------------------------------------------------
def _floor(sc, z, fill):
    q = 900
    sc.poly([(-q, -q, z), (q, -q, z), (q, q, z), (-q, q, z)], fill, track=False)


def world_mat(sc, z):
    """Tappetino da taglio: quadretti da 1 cm, righe più marcate ogni 5."""
    c = INK['mat']
    minor = 'M4 0V40M12 0V40M28 0V40M36 0V40M0 4H40M0 12H40M0 28H40M0 36H40'
    inner = (f'<path d="{minor}" stroke="{c}" stroke-width="0.22" opacity="0.2" fill="none"></path>'
             f'<path d="M20 0V40M0 20H40" stroke="{c}" stroke-width="0.38" opacity="0.42" fill="none"></path>')
    _floor(sc, z, sc.pattern('mat', z, 40, 40, inner))


def world_blue(sc, z, plan=True):
    """Cianografia: quadretti da mezzo metro e, intorno, la pianta del resto della casa."""
    c = '#CFE3FF'
    inner = (f'<path d="M15 0V20M0 15H20" stroke="{c}" stroke-width="0.18" opacity="0.2" fill="none"></path>'
             f'<path d="M5 0V20M0 5H20" stroke="{c}" stroke-width="0.26" opacity="0.36" fill="none"></path>')
    _floor(sc, z, sc.pattern('blue', z, 20, 20, inner))
    if not plan:
        return
    ex = ' opacity="0.42"'
    w = 0.9
    # muri delle stanze accanto, a doppia linea
    for pts in ([(72, -5), (150, -5), (150, 72), (72, 72)], [(77, 0), (145, 0), (145, 67), (77, 67)],
                [(-5, 72), (-5, 150), (72, 150), (72, 77)], [(0, 77), (0, 145), (67, 145), (67, 77)]):
        sc.line([(x, y, z) for x, y in pts], c, w, ex, cap='butt', track=False)
    # una porta, col suo arco
    import math
    arc = [(96 + 16 * math.cos(a), 67 - 16 * math.sin(a), z) for a in [i * math.pi / 24 for i in range(13)]]
    sc.line(arc, c, w, ex + ' stroke-dasharray="2 2"', cap='butt', track=False)
    sc.line([(96, 67, z), (96, 51, z)], c, w, ex, cap='butt', track=False)
    # quota lungo il lato della stanza
    sc.line([(0, 86, z), (72, 86, z)], c, 0.8, ex, cap='butt', track=False)
    for x in (0, 72):
        sc.line([(x, 83, z), (x, 89, z)], c, 0.8, ex, cap='butt', track=False)
    sc.text_plane((36, 93, z), (1, 0, 0), (0, 1, 0), '3,60 m', 5.4, c, 500, 'middle', extra=' opacity="0.6" aria-hidden="true"')
    sc.text_plane((111, 38, z), (1, 0, 0), (0, 1, 0), 'cucina', 6, c, 500, 'middle', extra=' opacity="0.5" aria-hidden="true"')
    sc.text_plane((36, 116, z), (1, 0, 0), (0, 1, 0), 'bagno', 6, c, 500, 'middle', extra=' opacity="0.5" aria-hidden="true"')


def world_cad(sc, z, dims=True):
    """Schermo CAD: griglia a puntini e le quote della scheda."""
    c = INK['cad']
    inner = f'<circle cx="5" cy="5" r="0.5" fill="{c}" opacity="0.5"></circle>'
    _floor(sc, z, sc.pattern('cad', z, 10, 10, inner))
    if not dims:
        return
    ex = ' opacity="0.55"'
    sc.line([(0, 80, z), (100, 80, z)], c, 0.8, ex, cap='butt', track=False)
    sc.line([(110, 0, z), (110, 70, z)], c, 0.8, ex, cap='butt', track=False)
    for a, b in (((0, 77), (0, 83)), ((100, 77), (100, 83)), ((107, 0), (113, 0)), ((107, 70), (113, 70))):
        sc.line([(a[0], a[1], z), (b[0], b[1], z)], c, 0.8, ex, cap='butt', track=False)
    sc.text_plane((50, 87, z), (1, 0, 0), (0, 1, 0), '50 mm', 5, c, 500, 'middle', extra=' opacity="0.7" aria-hidden="true"')
    sc.text_plane((116, 35, z), (0, -1, 0), (1, 0, 0), '35 mm', 5, c, 500, 'middle', extra=' opacity="0.7" aria-hidden="true"')


# ---------------------------------------------------------------------------
# ELETTRICISTA: la stanza
# ---------------------------------------------------------------------------
def casa(sc, mode='lab'):
    Lx, Ly, Hh, t = 72, 72, 58, 5
    mini = sc.mini
    dev = mode == 'dev'
    A = sc.add

    zN, zL, zPE = 52.5, 49.5, 46.5
    xPE, xN, xR, yLamp = 41, 44.5, 48, 38
    W = 2.8                       # spessore dei fili
    FIX = '#8A929C'               # contorno di scatole e placche

    # il piano e la stanza, bianca come un plastico -----------------------
    world_blue(sc, -4, plan=not mini)
    sc.shadow([(-t, -t, -4), (Lx, -t, -4), (Lx, Ly, -4), (-t, Ly, -4)], dz=4, grow=3.2, op=0.2, col='#04101F')
    sc.box(-t, -t, -4, Lx + t, Ly + t, 4, '#A9B3C0', top='#ECEFF3', front='#B4BDC9', side='#8D99A8')
    if not mini:
        for i in range(1, 3):
            sc.line([(i * 24, 0, 0), (i * 24, Ly, 0)], '#D6DCE4', 0.8, track=False)
            sc.line([(0, i * 24, 0), (Lx, i * 24, 0)], '#D6DCE4', 0.8, track=False)
    sc.pool((xN, yLamp, 0), 24, '#FFD45C', 'on')
    sc.tag('~wx')
    sc.box(-t, -t, 0, t, Ly + t, Hh, '#DDE2E9', top='#FFFFFF', front='#BCC5D0', side='#E2E6EC')
    sc.tag('~wy')
    sc.box(-t, -t, 0, Lx + t, t, Hh, '#DDE2E9', top='#FFFFFF', front='#F5F7FA', side='#BCC5D0')
    sc.tag()
    sc.line([(0, 0, 0), (0, 0, Hh)], '#C9D0DA', 1, track=False)

    # 1 · linea dalla rete e contatore ------------------------------------
    grp(sc, 1, dev)
    sc.halo([(0, Ly + 10, 38), (0, 71, 38)])
    sc.cable([(0, Ly + 10, 38), (0, 71, 38)], BROWN, W)
    sc.cable([(0, Ly + 10, 34.5), (0, 71, 34.5)], BLUE, W)
    sc.tag('contatore')
    sc.box(0, 59, 26, 3, 12, 18, '#D5D9DE', top='#F2F4F6', front='#B4BAC2', side='#D9DDE3', stroke=FIX, sw=0.5)
    sc.poly([(3, 61.5, 37), (3, 68.5, 37), (3, 68.5, 41.5), (3, 61.5, 41.5)], '#1F2A38')
    sc.poly([(3, 62.5, 30), (3, 64.5, 30), (3, 64.5, 32), (3, 62.5, 32)], '#E0453A')
    if not mini:
        sc.text_plane((3.1, 67.9, 40.6), (0, -1, 0), (0, 0, -1), '0428', 3.3, '#9BE8B0', 700, extra=' aria-hidden="true"')
        sc.tag()
        sc.text_plane((0.2, 71, 46.2), (0, -1, 0), (0, 0, -1), 'rete', 5.4, '#6B7786', 600)
    sc.tag()
    sc.close()

    # 2 · quadro -------------------------------------------------------
    grp(sc, 2, dev)
    sc.halo([(0, 59, 38), (0, 56, 38)])
    sc.cable([(0, 59, 38), (0, 56, 38)], BROWN, W)
    sc.cable([(0, 59, 34.5), (0, 56, 34.5)], BLUE, W)
    sc.tag('quadro')
    sc.box(0, 40, 26, 3.5, 16, 18, '#F3F4F6', top='#FFFFFF', front='#C5CBD3', side='#FBFCFD', stroke=FIX, sw=0.5)
    sc.poly([(3.5, 42, 31), (3.5, 54, 31), (3.5, 54, 40), (3.5, 42, 40)], '#2B3644')
    for i in range(4):
        y0 = 43 + i * 2.75
        sc.poly([(3.5, y0, 33), (3.5, y0 + 2, 33), (3.5, y0 + 2, 38), (3.5, y0, 38)], '#E9EDF1')
        sc.poly([(3.5, y0 + 0.4, 35.6), (3.5, y0 + 1.6, 35.6), (3.5, y0 + 1.6, 37.4), (3.5, y0 + 0.4, 37.4)], '#39424F')
    sc.tag()
    sc.close()

    # 3 · il primo cavo: tubo con fase, neutro e terra fino alle scatole ---------
    grp(sc, 3, dev)
    sc.tag('cavi')
    sc.line([(0, 46, 44), (0, 46, zL), (0, 0, zL), (38, 0, zL)], '#C6CDD7', 6.5 * sc.s, track=False)
    sc.halo([(0, 46, 44), (0, 46, zL), (0, 34, zL)])
    if not dev:
        sc.halo([(0, 22, zL), (0, 0, zL), (38, 0, zL)])
    earth(sc, [(0, 43, 44), (0, 43, zPE), (0, 34, zPE)], W)
    sc.cable([(0, 46, 44), (0, 46, zL), (0, 34, zL)], BROWN, W)
    sc.cable([(0, 49, 44), (0, 49, zN), (0, 34, zN)], BLUE, W)
    if dev:
        sc.open('h1'); sc.halo([(0, 24, 41), (0, 24, 31)]); sc.halo([(0, 22, zPE), (0, 0, zPE), (38, 0, zPE)]); sc.halo([(40, 0, 41), (40, 0, 31)]); sc.close()
        sc.open('h2'); sc.halo([(0, 28, 41), (0, 28, 31)]); sc.halo([(0, 22, zL), (0, 0, zL), (38, 0, zL)]); sc.halo([(44, 0, 41), (44, 0, 31)]); sc.close()
        sc.halo([(0, 32, 41), (0, 32, 31)])
        earth(sc, [(0, 22, 43.6), (0, 0, 43.6), (38, 0, 43.6)], W)
        sc.cable([(0, 22, zPE), (0, 0, zPE), (38, 0, zPE)], DARK, W)
        sc.cable([(0, 22, zL), (0, 0, zL), (38, 0, zL)], DARK, W)
        sc.cable([(0, 22, zN), (0, 0, zN), (38, 0, zN)], BLUE, W)
        sc.cable([(0, 32, 41), (0, 32, 31)], BROWN, W)
        sc.cable([(0, 28, 41), (0, 28, 31)], DARK, W)
        sc.cable([(0, 24, 41), (0, 24, 31)], DARK, W)
        sc.cable([(40, 0, 41), (40, 0, 31)], DARK, W)
        sc.cable([(44, 0, 41), (44, 0, 31)], DARK, W)
    else:
        earth(sc, [(0, 22, zPE), (0, 0, zPE), (38, 0, zPE)], W)
        sc.cable([(0, 22, zL), (0, 0, zL), (38, 0, zL)], BROWN, W)
        sc.cable([(0, 22, zN), (0, 0, zN), (38, 0, zN)], BLUE, W)
    sc.tag()
    sc.close()

    # 5 · l'interruttore (laboratorio): scende la fase, risale il ritorno ----------
    if not dev:
        grp(sc, 5)
        sc.halo([(41, 0, 41), (41, 0, 31)])
        sc.cable([(41, 0, 41), (41, 0, 31)], BROWN, W)
        sc.open('on'); sc.halo([(xR, 0, 31), (xR, 0, 41)]); sc.close()
        sc.cable([(xR, 0, 31), (xR, 0, 41)], DARK, W)
        sc.close()
    else:
        sc.open('on'); sc.halo([(xR, 0, 31), (xR, 0, 41)]); sc.close()
        sc.cable([(xR, 0, 31), (xR, 0, 41)], DARK, W)

    # scatole di derivazione ---------------------------------------------
    grp(sc, 3, dev)
    sc.tag('scatola')
    sc.box(0, 22, 41, 2, 12, 15, '#E9ECF0', top='#FFFFFF', front='#C5CBD3', side='#F1F3F6', stroke=FIX, sw=0.5)
    sc.box(38, 0, 41, 12, 2, 15, '#E9ECF0', top='#FFFFFF', front='#FBFCFD', side='#C5CBD3', stroke=FIX, sw=0.5)
    sc.tag()
    sc.close()

    # interruttori a parete ------------------------------------------------
    def rocker_right(hole, up_in):
        sc.open(hole)
        du, dl = (0.5, 1.9) if up_in else (1.9, 0.5)
        sc.box(40, 1.2, 24, 8, du, 4.5, '#E6EAEE', top='#FFFFFF', front='#F4F6F8', side='#C9CED6')
        sc.box(40, 1.2, 19.5, 8, dl, 4.5, '#E6EAEE', top='#FFFFFF', front='#F4F6F8', side='#C9CED6')
        sc.close()

    def rocker_left(hole, up_in):
        sc.open(hole)
        du, dl = (0.5, 1.9) if up_in else (1.9, 0.5)
        sc.box(1.2, 24, 24, du, 8, 4.5, '#E6EAEE', top='#FFFFFF', front='#C9CED6', side='#F4F6F8')
        sc.box(1.2, 24, 19.5, dl, 8, 4.5, '#E6EAEE', top='#FFFFFF', front='#C9CED6', side='#F4F6F8')
        sc.close()

    if dev:
        sc.tag('A')
        sc.box(0, 21, 17, 1.2, 14, 14, '#FFFFFF', top='#FFFFFF', front='#C9CED6', side='#FFFFFF', stroke=FIX, sw=0.5)
        rocker_left('a1', True)
        rocker_left('a2', False)
        sc.tag('B')
        sc.box(37, 0, 17, 14, 1.2, 14, '#FFFFFF', top='#FFFFFF', front='#FFFFFF', side='#C9CED6', stroke=FIX, sw=0.5)
        rocker_right('b1', True)
        rocker_right('b2', False)
        sc.tag()
    else:
        grp(sc, 5)
        sc.tag('interruttore')
        sc.box(37, 0, 17, 14, 1.2, 14, '#FFFFFF', top='#FFFFFF', front='#FFFFFF', side='#C9CED6', stroke=FIX, sw=0.5)
        rocker_right('on', True)
        rocker_right('off', False)
        sc.tag()
        sc.close()

    # 4 · la lampada: i fili salgono al soffitto ----------------------------
    grp(sc, 4, dev)
    sc.poly([(xN - 13, yLamp - 13, Hh), (xN + 13, yLamp - 13, Hh), (xN + 13, yLamp + 13, Hh), (xN - 13, yLamp + 13, Hh)], '#FFFFFF', '#9FB4CC', 0.8, ' fill-opacity="0.14" stroke-dasharray="3 4"')
    sc.open('on'); sc.halo([(xR, 0, 56), (xR, 0, Hh), (xR, yLamp, Hh)]); sc.close()
    earth(sc, [(xPE, 0, 56), (xPE, 0, Hh), (xPE, yLamp, Hh), (xN - 1.5, yLamp, Hh - 1)], W)
    sc.cable([(xN, 0, 56), (xN, 0, Hh), (xN, yLamp, Hh)], BLUE, W)
    sc.cable([(xR, 0, 56), (xR, 0, Hh), (xR, yLamp, Hh), (xN + 1.5, yLamp, Hh - 1)], DARK if dev else BROWN, W)
    sc.tag('lampada')
    sc.cyl((xN, yLamp, Hh - 2), 3.6, 2, 'z', '#F3F4F6')
    sc.line([(xN, yLamp, Hh - 2), (xN, yLamp, 46)], '#2B3440', 1.8)
    sc.cyl((xN, yLamp, 43), 2.5, 3, 'z', '#C9A227')
    bulb(sc, (xN, yLamp, 38), 5.6, 'on', 15 * sc.s)
    sc.tag()
    sc.close()

    if getattr(sc, 'rec', False) and not dev:
        contatore_dentro(sc, W)
        quadro_dentro(sc, W)
        interruttore_dentro(sc, W, 'interruttore', 2)
    if getattr(sc, 'rec', False) and dev:
        interruttore_dentro(sc, W, 'B', 3)

    if mini:
        return

    # la corrente -------------------------------------------------------
    f_in = [(0, Ly + 10, 38), (0, 48, 38), (0, 46, 40), (0, 46, zL)]
    f_neu = [(xN, yLamp, Hh - 1.5), (xN, yLamp, Hh), (xN, 0, Hh), (xN, 0, zN), (0, 0, zN), (0, 49, zN), (0, 49, 40), (0, 52, 34.5), (0, Ly + 10, 34.5)]
    f_lamp = [(xR, 0, Hh), (xR, yLamp, Hh), (xN + 0.6, yLamp, Hh - 1.5)]
    if dev:
        head = f_in + [(0, 32, zL), (0, 32, 26)]
        via1 = [(0, 24, 26), (0, 24, zPE), (0, 0, zPE), (40, 0, zPE), (40, 0, 26), (xR, 0, 26)]
        via2 = [(0, 28, 26), (0, 28, zL), (0, 0, zL), (44, 0, zL), (44, 0, 26), (xR, 0, 26)]
        sc.open('f1'); sc.flow(head + via1 + f_lamp); sc.flow(f_neu); sc.close()
        sc.open('f2'); sc.flow(head + via2 + f_lamp); sc.flow(f_neu); sc.close()
    else:
        sc.open('fa'); sc.flow(f_in + [(0, 0, zL), (xR, 0, zL)] + f_lamp); sc.flow(f_neu); sc.close()
        sc.open('fb'); sc.flow(f_in + [(0, 0, zL), (41, 0, zL), (41, 0, 26), (xR, 0, 26)] + f_lamp); sc.flow(f_neu); sc.close()

    # scritte sulle pareti -------------------------------------------------
    if dev:
        sc.text_plane((0.2, 28, 13.5), (0, -1, 0), (0, 0, -1), 'A', 8.5, '#3B4554', 700, 'middle')
        sc.text_plane((44, 0.2, 13.5), (1, 0, 0), (0, 0, -1), 'B', 8.5, '#3B4554', 700, 'middle')
        sc.text_plane((5, 0.2, 36.4), (1, 0, 0), (0, 0, -1), 'navette', 5.4, '#6B7786', 600)


# ---------------------------------------------------------------------------
# I pezzi da esplorare: modelli più ricchi, solo per il 3D vero. Compaiono quando il pezzo resta da solo;
# {{xc}} è quello che si vede a pezzo chiuso, {{xo}} quello che compare aprendolo.
# ---------------------------------------------------------------------------
def _scritta(sc, x, y, z, txt, size=1.5, col='#39424F', anchor='middle', weight=600):
    """Una scritta sul frontale, leggibile da dentro la stanza."""
    sc.text_plane((x, y, z), (0, -1, 0), (0, 0, -1), txt, size, col, weight, anchor)


def interruttore_dentro(sc, W, tag, poli=2):
    """L'interruttore a parete com'è fatto: scatola murata, supporto, meccanismo coi morsetti a vite; la placca si toglie.
    Con tre morsetti è un deviatore. Sta sulla parete y = 0: la placca occupa x 37..51 e z 17..31."""
    sc.tag(tag, detail=True)
    x0, z0 = 37, 17
    sc.box(x0 + 1, -5.6, z0 + 1, 12, 0.4, 12, '#8FB3D9')                         # la scatola da incasso: fondo, base e un fianco
    sc.box(x0 + 1, -5.2, z0 + 1, 12, 5.0, 0.4, '#7FA7C9')
    sc.box(x0 + 1, -5.2, z0 + 1, 0.4, 5.0, 12, '#9CBCE0')
    sc.box(x0 + 1.4, -0.3, z0 + 1, 11.2, 0.5, 12, '#5B6675')                     # il supporto
    sc.box(x0 + 3, -4.4, z0 + 2.8, 8, 4.3, 8.4, '#EEF1F4')                       # il corpo del meccanismo
    sc.box(x0 + 3.3, 0.2, z0 + 7, 7.4, 1.1, 3.9, '#FFFFFF')                      # il tasto: metà alta e metà bassa
    sc.box(x0 + 3.3, 0.2, z0 + 3.1, 7.4, 1.7, 3.9, '#F1F3F6')
    xs = (x0 + 4.6, x0 + 9.4) if poli == 2 else (x0 + 3.9, x0 + 7, x0 + 10.1)
    for i, x in enumerate(xs):                                                   # i morsetti a vite, coi fili che salgono nel tubo
        sc.box(x - 0.9, -3.6, z0 + 11.2, 1.8, 2.2, 1.1, BRASS)
        sc.cyl((x, -2.5, z0 + 12.3), 0.55, 0.35, 'z', STEEL)
        sc.cable([(x, -2.5, z0 + 12.3), (x, -2.5, z0 + 16)], BROWN if i == 0 else '#5A5F66', W)
    sc.open('xc')                                                                # chiuso: la placca attorno al tasto
    sc.box(x0, 0.2, z0, 3.2, 1.0, 14, '#FFFFFF')
    sc.box(x0 + 10.8, 0.2, z0, 3.2, 1.0, 14, '#FFFFFF')
    sc.box(x0 + 3.2, 0.2, z0, 7.6, 1.0, 3.0, '#FFFFFF')
    sc.box(x0 + 3.2, 0.2, z0 + 11.1, 7.6, 1.0, 2.9, '#FFFFFF')
    sc.close()
    sc.open('xo')                                                                # aperto: i nomi dei morsetti sul supporto
    for x, nm in zip(xs, ('L', '1', '2')):
        sc.text_plane((x, 0.22, z0 + 12.75), (-1, 0, 0), (0, 0, -1), nm, 1.5, '#F4F2EC', 700, 'middle')
    sc.close()
    sc.tag()


def contatore_dentro(sc, W):
    sc.tag('contatore', detail=True)
    sc.box(0, 59, 26, 1.0, 12, 18, '#C9CED6')                                  # piastra di fondo
    for z, col in ((38, BROWN), (34.5, BLUE)):                                 # arrivo dalla rete e partenza verso il quadro
        sc.cable([(1.6, 74.5, z), (1.6, 70.2, z)], col, W)
        sc.cable([(1.6, 59.8, z), (1.6, 55.5, z)], col, W)
    # chiuso: il frontale col display, il coprimorsetti sigillato
    sc.open('xc')
    sc.box(1.0, 59.3, 31.2, 2.7, 11.4, 12.5, '#F2F4F6')
    sc.poly([(3.7, 61.2, 37), (3.7, 68.8, 37), (3.7, 68.8, 41.8), (3.7, 61.2, 41.8)], '#1F2A38')
    _scritta(sc, 3.72, 68.2, 40.6, '00428', 3.0, '#9BE8B0', 'start', 700)
    _scritta(sc, 3.72, 62.9, 40.6, 'kWh', 1.2, '#9BE8B0', 'start')
    sc.poly([(3.7, 62.2, 33.4), (3.7, 63.6, 33.4), (3.7, 63.6, 34.8), (3.7, 62.2, 34.8)], '#E0453A')
    _scritta(sc, 3.72, 64.2, 34.5, 'impulsi', 1.0, '#6B7786', 'end')
    sc.cyl((3.7, 67.2, 34.1), 0.9, 0.35, 'x', '#D5D9DE')                         # tasto
    sc.box(1.0, 59.3, 26.3, 2.3, 11.4, 4.9, '#DADFE5')                           # coprimorsetti
    sc.cyl((3.3, 65, 28.6), 0.7, 0.3, 'x', YG_Y)                                 # sigillo
    _scritta(sc, 3.32, 65, 27.3, 'sigillo del distributore', 0.85, '#6B7786')
    sc.close()
    # aperto: morsetti, shunt di misura, relè di distacco, scheda con chip e display
    sc.open('xo')
    for y in (69.4, 60.6):
        for z in (38, 34.5):
            sc.box(1.0, y - 1.0, z - 1.0, 1.8, 2.0, 2.0, BRASS)
            sc.cyl((2.8, y, z), 0.55, 0.25, 'x', '#6B7585')
    sc.box(1.3, 65.6, 37.5, 0.8, 2.9, 1.0, '#C9793A')                            # shunt: una barretta di resistenza nota
    sc.box(1.2, 61.6, 36.4, 2.0, 4.0, 3.2, '#2F6FD6')                            # relè di distacco
    sc.cable([(1.6, 68.4, 34.5), (1.6, 61.6, 34.5)], BLUE, W * 0.7)             # il neutro passa dritto
    sc.box(1.0, 60.2, 40, 0.5, 9.6, 3.6, '#15734C')                              # scheda di misura
    sc.box(1.5, 61, 40.6, 0.6, 2.4, 2.4, '#20262E')                              # chip
    sc.box(1.5, 64, 40.4, 0.7, 5.4, 2.8, '#1F2A38')                              # display
    _scritta(sc, 2.22, 69.1, 42.6, '00428', 2.0, '#9BE8B0', 'start', 700)
    sc.line([(1.5, 66.6, 38.5), (1.5, 66.6, 40)], '#E6C619', 1.2)                # i due fili che leggono la caduta sullo shunt
    sc.line([(1.5, 67.6, 38.5), (1.5, 67.6, 40)], '#E6C619', 1.2)
    _scritta(sc, 2.12, 67, 36.6, 'shunt', 1.0, '#39424F')
    _scritta(sc, 3.22, 63.6, 37.6, 'relè', 1.1, '#FFFFFF')
    _scritta(sc, 2.82, 69.4, 32.4, 'L  N', 1.0, '#39424F')
    _scritta(sc, 1.02, 65, 29.6, 'dalla rete', 1.0, '#6B7786', 'start')
    _scritta(sc, 1.02, 65, 28.2, 'al quadro', 1.0, '#6B7786', 'end')
    sc.close()
    sc.tag()


def quadro_dentro(sc, W):
    sc.tag('quadro', detail=True)
    sc.box(0, 40, 26, 1.0, 16, 18, '#E3E7EC')                                    # fondo
    for y0, y1, z0, z1 in ((40, 56, 26, 26.8), (40, 56, 43.2, 44), (40, 40.8, 26, 44), (55.2, 56, 26, 44)):
        sc.box(1.0, y0, z0, 3.2, y1 - y0, z1 - z0, '#F3F4F6')                    # cornice
    sc.box(1.0, 41.4, 34.2, 0.5, 13.2, 1.6, STEEL)                               # guida DIN
    mods = [(50.0, 4.4, 'Id', '30 mA'), (46.9, 2.4, 'C10', 'luci'), (43.8, 2.4, 'C16', 'prese')]
    for y0, w, a, b in mods:
        sc.box(1.5, y0, 30.5, 2.3, w, 9, '#F4F6F8')
        sc.poly([(3.82, y0 + 0.3, 33.6), (3.82, y0 + w - 0.3, 33.6), (3.82, y0 + w - 0.3, 37.4), (3.82, y0 + 0.3, 37.4)], '#DDE2E9')
        sc.box(3.8, y0 + w / 2 - 0.55, 35.4, 1.0, 1.1, 1.7, '#2B3440')            # leva su: inserito
        _scritta(sc, 3.84, y0 + w / 2, 32.9, a, 0.95, '#39424F')
        _scritta(sc, 3.84, y0 + w / 2, 31.7, b, 0.8, '#6B7786')
    sc.box(3.8, 51.0, 34.2, 0.35, 0.9, 0.9, YG_Y)                                 # tasto di prova del differenziale
    _scritta(sc, 3.84, 51.45, 33.75, 'T', 0.6, '#39424F')
    sc.box(1.0, 42, 27.3, 1.1, 7.5, 0.9, BRASS)                                   # barra di terra
    for y in (43, 44.8, 46.6, 48.4):
        sc.cyl((2.1, y, 27.75), 0.32, 0.2, 'x', '#6B7585')
    # il cablaggio: dal contatore al differenziale, da lì ai due magnetotermici, e su verso il tubo
    for z, col, yt in ((38, BROWN, 53.4), (34.5, BLUE, 51.0)):
        sc.cable([(1.6, 58.4, z), (1.6, 55.0, z)], col, W)
    sc.cable([(1.6, 55.0, 38), (1.6, 54.7, 40.6), (1.6, 53.4, 40.6), (1.6, 53.4, 39.5)], BROWN, W * 0.7)
    sc.cable([(1.6, 55.0, 34.5), (1.2, 54.9, 41.6), (1.6, 51.0, 41.6), (1.6, 51.0, 39.5)], BLUE, W * 0.7)
    sc.box(1.6, 44.6, 29.3, 0.5, 9.4, 0.7, '#C9793A')                             # pettine: porta la fase ai magnetotermici
    for y in (53.4, 48.1, 45.0):
        sc.box(1.7, y - 0.25, 29.6, 0.3, 0.5, 1.0, '#C9793A')
    sc.cable([(1.6, 51.0, 30.5), (1.6, 51.0, 28.6), (1.2, 49.8, 28.6), (1.2, 49.8, 41.6), (1.2, 49, 42.4), (1.2, 49, 46.5)], BLUE, W * 0.7)
    sc.cable([(1.6, 48.1, 39.5), (1.6, 48.1, 41.2), (1.6, 46, 42.2), (1.6, 46, 46.5)], BROWN, W * 0.7)
    sc.cable([(1.6, 45.0, 39.5), (1.6, 45.0, 42.0)], BROWN, W * 0.7)
    earth(sc, [(1.6, 43, 27.75), (1.2, 42.4, 29), (1.2, 42.4, 42), (1.2, 43, 43), (1.2, 43, 46.5)], W * 0.7)
    _scritta(sc, 1.02, 44.3, 42.9, 'alle prese', 0.8, '#6B7786', 'start')
    _scritta(sc, 1.62, 54.6, 30.0, 'pettine', 0.8, '#39424F', 'start')
    _scritta(sc, 2.12, 49.3, 26.95, 'terra', 0.8, '#39424F', 'start')
    # chiuso: la calotta che copre i fili e lo sportello fumé
    sc.open('xc')
    sc.poly([(4.25, 40.6, 26.6), (4.25, 55.4, 26.6), (4.25, 55.4, 30.4), (4.25, 40.6, 30.4)], '#F7F8FA')
    sc.poly([(4.25, 40.6, 39.6), (4.25, 55.4, 39.6), (4.25, 55.4, 43.4), (4.25, 40.6, 43.4)], '#F7F8FA')
    sc.poly([(4.25, 40.6, 30.4), (4.25, 43.6, 30.4), (4.25, 43.6, 39.6), (4.25, 40.6, 39.6)], '#F7F8FA')
    sc.poly([(4.25, 54.6, 30.4), (4.25, 55.4, 30.4), (4.25, 55.4, 39.6), (4.25, 54.6, 39.6)], '#F7F8FA')
    sc.poly([(5.2, 40.3, 26.3), (5.2, 55.7, 26.3), (5.2, 55.7, 43.7), (5.2, 40.3, 43.7)], '#2B3644', '#8A929C', 0.8, ' fill-opacity="0.32"')
    sc.close()
    # aperto: lo sportello girato di lato
    sc.open('xo')
    sc.poly([(4.2, 40.3, 26.3), (15.5, 35.2, 26.3), (15.5, 35.2, 43.7), (4.2, 40.3, 43.7)], '#2B3644', '#8A929C', 0.8, ' fill-opacity="0.32"')
    sc.close()
    sc.tag()


# ---------------------------------------------------------------------------
# CIRCUITI: il banco
# ---------------------------------------------------------------------------
def battery9v(sc, x=10, y=32):
    sc.shadow([(x, y, 0), (x + 38, y, 0), (x + 38, y + 20, 0), (x, y + 20, 0)], dz=0, grow=1.6, op=0.1, col='#1B2A3A')
    sc.box(x, y, 0, 10, 20, 14, '#FF8A3D')
    sc.box(x + 10, y, 0, 28, 20, 14, '#1F2A38')
    sc.cyl((x + 38, y + 5, 8), 2.6, 2.6, 'x', STEEL)
    sc.cyl((x + 38, y + 15, 8), 3.3, 2.6, 'x', STEEL)
    if not sc.mini:
        sc.text_plane((x + 14, y + 13.5, 14.05), (1, 0, 0), (0, 1, 0), '9 V', 7.5, '#FFFFFF', 700)
        sc.text_plane((x + 39.5, y + 2.2, 13.6), (0, 1, 0), (0, 0, -1), '+', 5.5, '#FFFFFF', 700, 'middle')


def holder(sc, hole, x=88, y=44, glowR=None):
    sc.shadow([(x, y, 0), (x + 22, y, 0), (x + 22, y + 14, 0), (x, y + 14, 0)], dz=0, grow=1.4, op=0.1, col='#1B2A3A')
    sc.box(x, y, 0, 22, 14, 2.5, '#3A4656')
    sc.cyl((x + 3, y + 7, 2.5), 1.7, 1, 'z', BRASS)
    sc.cyl((x + 19, y + 7, 2.5), 1.7, 1, 'z', BRASS)
    sc.cyl((x + 11, y + 7, 2.5), 4.3, 5, 'z', BRASS)
    bulb(sc, (x + 11, y + 7, 14.5), 7.4, hole, glowR or 22 * sc.s)


def knife(sc, closed_hole, open_hole, x=66, y=63.5):
    sc.shadow([(x, y, 0), (x + 22, y, 0), (x + 22, y + 9, 0), (x, y + 9, 0)], dz=0, grow=1.2, op=0.1, col='#1B2A3A')
    sc.box(x, y, 0, 22, 9, 2, '#3A4656')
    sc.cyl((x + 4, y + 4.5, 2), 1.9, 3, 'z', BRASS)
    sc.cyl((x + 18, y + 4.5, 2), 1.9, 3, 'z', BRASS)
    sc.open(closed_hole)
    sc.line([(x + 4, y + 4.5, 5.6), (x + 18, y + 4.5, 5.6)], shade(BRASS, 0.6), 5.2)
    sc.line([(x + 4, y + 4.5, 5.6), (x + 18, y + 4.5, 5.6)], '#E3BE4A', 3.4)
    sc.sphere((x + 19.5, y + 4.5, 7.6), 2.3, '#FF8A80', '#C62828')
    sc.close()
    sc.open(open_hole)
    sc.line([(x + 4, y + 4.5, 5.6), (x + 13, y + 4.5, 15.5)], shade(BRASS, 0.6), 5.2)
    sc.line([(x + 4, y + 4.5, 5.6), (x + 13, y + 4.5, 15.5)], '#E3BE4A', 3.4)
    sc.sphere((x + 14, y + 4.5, 17.4), 2.3, '#FF8A80', '#C62828')
    sc.close()


BANDS = {  # codice colori: prime due cifre, moltiplicatore
    'rb0': ('#D93A2B', '#D93A2B', '#7A4A22'),   # 220 Ω
    'rb1': ('#F2C200', '#7B4BC2', '#7A4A22'),   # 470 Ω
    'rb2': ('#7A4A22', '#1B1B1B', '#D93A2B'),   # 1 kΩ
}


def resistor(sc, x0, y, z, length=12, r=2.3, variants=False):
    sc.cyl((x0, y, z), r, length, 'x', '#D9B77E')
    k = length / 12

    def bands(cols):
        for dx, col in zip((1.6, 3.9, 6.2), cols):
            sc.cyl((x0 + dx * k, y, z), r + 0.12, 1.2 * k, 'x', col, cap=shade(col, 1.1))
    if variants:
        for hole, cols in BANDS.items():
            sc.open(hole)
            bands(cols)
            sc.close()
    else:
        bands(BANDS['rb1'])
    sc.cyl((x0 + 9.3 * k, y, z), r + 0.12, 1.2 * k, 'x', '#C9A227', cap=shade('#C9A227', 1.1))
    sc.cyl((x0 + length - 0.6, y, z), r, 0.6, 'x', '#D9B77E')


def led(sc, x, y, z, hole, col='#E53935', glowR=None):
    sc.line([(x - 2, y, z - 4), (x - 2, y, z)], '#9AA3AF', 1.4)
    sc.line([(x + 2, y, z - 4), (x + 2, y, z)], '#9AA3AF', 1.4)
    sc.cyl((x, y, z), 3.4, 1, 'z', shade(col, 0.8))
    sc.cyl((x, y, z + 1), 3, 4, 'z', col)
    sc.sphere((x, y, z + 5), 3, shade(col, 1.6), shade(col, 0.75))
    sc.glow((x, y, z + 4), glowR or 15 * sc.s, '#FF5A4D', extra=f' opacity="{H(hole)}"', inner=0.8)
    sc.sphere((x, y, z + 5), 3, '#FFE1DC', '#FF5A4D', extra=f' opacity="{H(hole)}"')


def meter(sc, x=12, y=60):
    sc.shadow([(x, y, 0), (x + 24, y, 0), (x + 24, y + 20, 0), (x, y + 20, 0)], dz=0, grow=1.4, op=0.1, col='#1B2A3A')
    sc.box(x, y, 0, 24, 20, 5, '#F2B233')
    sc.poly([(x + 2, y + 2, 5), (x + 22, y + 2, 5), (x + 22, y + 18, 5), (x + 2, y + 18, 5)], '#2B3440')
    sc.poly([(x + 4, y + 3.5, 5), (x + 20, y + 3.5, 5), (x + 20, y + 9.5, 5), (x + 4, y + 9.5, 5)], '#C9D4C2')
    sc.disc((x + 12, y + 14, 5), 3.2, '#C9CED6')
    if not sc.mini:
        sc.text_plane((x + 6.2, y + 8.6, 5.05), (1, 0, 0), (0, 1, 0), '9.0 V', 5, '#17231B', 700)


def banco(sc):
    mini = sc.mini
    world_mat(sc, -5)
    sc.shadow([(0, 4, -5), (104, 4, -5), (104, 80, -5), (0, 80, -5)], dz=5, grow=3.4, op=0.2, col='#02140E')
    sc.box(0, 4, -5, 104, 76, 5, '#B4BECA', top='#FFFFFF', front='#C9D1DB', side='#9FAAB8')
    sc.poly([(3, 7, 0), (101, 7, 0), (101, 77, 0), (3, 77, 0)], '#F4F6F9', '#D9DFE7', 0.8)
    if not mini:
        for i in range(1, 8):
            sc.line([(4 + i * 12, 7, 0), (4 + i * 12, 77, 0)], '#E3E8EE', 0.7, track=False)
        for i in range(1, 6):
            sc.line([(3, 8 + i * 11.33, 0), (101, 8 + i * 11.33, 0)], '#E3E8EE', 0.7, track=False)

    red1 = [(46.5, 31, 8), (51, 31, 5), (54, 31, 1), (60, 31, 1), (66, 43, 1), (70.5, 43, 1), (73, 43, 2.8)]
    blk1 = [(89, 43, 2.8), (94, 43, 1), (94, 60, 1), (50, 60, 1), (50, 44, 1), (49, 41, 5), (46.5, 41, 8)]
    red2 = [(73, 43, 2.8), (73, 38, 1), (73, 24, 1), (70, 19, 1), (68, 16, 2), (68, 16, 4), (71, 16, 4)]
    mid2 = [(83, 16, 4), (87, 16, 4), (89, 16, 2.5)]
    blk2 = [(93, 16, 2.5), (96, 18, 1), (97, 33, 1), (93, 39, 1), (89, 43, 2.8)]

    # 1 · la pila
    grp(sc, 1)
    sc.tag('pila')
    battery9v(sc, 6, 26)
    sc.tag()
    sc.close()

    # 4 · resistenza e LED, dietro la lampadina
    grp(sc, 4)
    sc.halo(red2, w=2.6)
    sc.tag('fili')
    sc.cable(red2, RED, 2.6)
    sc.tag()
    sc.tag('resled')
    sc.line(mid2, '#9AA3AF', 1.8)
    resistor(sc, 71, 16, 4, variants=True)
    sc.tag()
    sc.tag('fili')
    sc.cable(blk2, '#2B3440', 2.6)
    sc.tag()
    sc.tag('resled')
    led(sc, 91, 16, 4, 'led')
    sc.tag()
    sc.close()

    # 2 · il filo e la lampadina
    grp(sc, 2)
    sc.halo(red1)
    sc.tag('fili')
    sc.cable(red1, RED, 2.8)
    sc.cable(blk1, '#2B3440', 2.8)
    sc.tag()
    sc.tag('lampadina')
    holder(sc, 'on', 70, 36)
    sc.tag()
    sc.close()

    # 3 · l'interruttore
    grp(sc, 3)
    sc.tag('interruttore')
    knife(sc, 'k1', 'k0', 56, 55.5)
    sc.tag()
    sc.close()

    # 5 · il multimetro
    grp(sc, 5)
    sc.tag('multimetro')
    meter(sc, 8, 52)
    sc.cable([(27, 54, 5), (34, 50, 9), (43, 38, 11.5), (46, 31.5, 10.2)], RED, 1.9)
    sc.cable([(23, 54, 5), (36, 52, 8), (45, 46, 11), (46.3, 41.6, 11)], '#2B3440', 1.9)
    sc.tag()
    sc.close()

    if mini:
        return
    sc.open('f1')
    sc.flow(red1 + [(81, 43, 5)] + blk1)
    sc.close()
    sc.open('f2')
    sc.flow([(73, 43, 2.8), (73, 38, 1), (73, 24, 1), (70, 19, 1), (68, 16, 4), (87, 16, 4), (89, 16, 3.2), (93, 16, 3.2), (96, 18, 1), (97, 33, 1), (93, 39, 1), (89, 43, 2.8)])
    sc.close()


# ---------------------------------------------------------------------------
# SCHEDE E PCB: la scheda
# ---------------------------------------------------------------------------
TRACES = [
    [(6, 34), (16, 34)], [(28, 34), (34, 34)], [(38, 34), (42, 34), (42, 42)],
    [(6, 42), (44, 42), (48, 46), (48, 60), (86, 60), (86, 50), (81.6, 50)],
    [(12, 34), (12, 20), (15, 17), (19.7, 17)],
    [(24.3, 17), (27, 17), (30, 16), (35.5, 16)], [(35.5, 16), (35.5, 22), (48, 22), (52, 24), (55, 24)],
    [(40.5, 16), (44, 16)], [(22, 17), (22, 22)], [(30, 46), (30, 42)],
    [(62, 39), (62, 50), (66, 50)], [(70, 50), (78.4, 50)],
    [(61, 10), (61, 21)], [(67, 10), (67, 21)],
    [(50, 32.5), (55, 32.5)], [(50, 35.5), (55, 35.5)],
] + [[(73, 23 + i * 2.8), (79, 23 + i * 2.8), (86, 12 + i * 4), (92, 12 + i * 4)] for i in range(6)]
PADS = [(6, 34, 2.2), (6, 42, 2.2), (16, 34, 1.5), (28, 34, 1.5), (34, 34, 1.4), (38, 34, 1.4),
        (19.7, 17, 1.1), (22, 17, 1.1), (24.3, 17, 1.1), (22, 10.8, 2.2), (35.5, 16, 1.6), (40.5, 16, 1.6),
        (66, 50, 1.3), (70, 50, 1.3), (78.4, 50, 1.2), (81.6, 50, 1.2), (61, 10, 1.3), (67, 10, 1.3),
        (50, 32.5, 1), (50, 35.5, 1)] + [(92, 12 + i * 4, 1.5) for i in range(6)]
VIAS = [(44, 16), (22, 22), (30, 46), (48, 53)]
HOLES = [(4.5, 4.5), (95.5, 4.5), (4.5, 65.5), (95.5, 65.5)]
Z = 2.4


def smd(sc, x, y, col, w=3.2, d=2.4, h=1.1):
    sc.box(x - w / 2 - 0.8, y - d / 2, Z, 0.8, d, h, STEEL)
    sc.box(x - w / 2, y - d / 2, Z, w, d, h, col)
    sc.box(x + w / 2, y - d / 2, Z, 0.8, d, h, STEEL)


def scheda(sc):
    mini = sc.mini
    A = sc.add
    world_cad(sc, 0, dims=not mini)
    sc.open('g0')
    sc.line([(0, 0, 0), (100, 0, 0), (100, 70, 0), (0, 70, 0), (0, 0, 0)], '#E9DDFF', 1.3, dash='5 5', cap='butt')
    sc.close()

    def top(fill, extra=''):
        sc.poly([(0, 0, Z), (100, 0, Z), (100, 70, Z), (0, 70, Z)], fill, extra=extra)

    def copper_art(tr, pad, via_ring):
        for t in TRACES:
            sc.line([(x, y, Z) for x, y in t], tr, 0.58 * sc.s + 0.9, cap='round', track=False)
        for x, y, r in PADS:
            sc.disc((x, y, Z), r, pad, n=14)
        for x, y in VIAS:
            sc.disc((x, y, Z), 1.3, via_ring, n=12)
            sc.disc((x, y, Z), 0.55, '#1B2430', n=8)

    def holes(ring_col):
        for x, y in HOLES:
            sc.disc((x, y, Z), 2.6, ring_col, n=16)
            sc.disc((x, y, Z), 1.6, '#150F22', n=14)

    # 1 · il laminato ramato
    grp(sc, 1)
    sc.shadow([(0, 0, 0), (100, 0, 0), (100, 70, 0), (0, 70, 0)], dz=0, grow=2.6, op=0.2, col='#05030B')
    sc.tag('scheda')
    sc.box(0, 0, 0, 100, 70, Z, '#B79C5E', top='#C7AE72', front='#A88F54', side='#8F7945')
    sc.close()
    sc.open('c1', f' class="{H("cl1")}"')
    top(sc.lin('#F0AB6E', '#B5652B'))
    sc.line([(8, 6, Z), (60, 6, Z)], '#F8CDA8', 1.2, ' opacity="0.7"', track=False)
    sc.close()
    # 2 · piste e piazzole: rame inciso sulla vetroresina
    sc.open('c2', f' class="{H("cl2")}"')
    top('#D9C68F')
    copper_art('#C9793A', '#D98A4A', '#D98A4A')
    holes('#D98A4A')
    sc.close()
    # 3 · solder mask e serigrafia
    sc.open('c3', f' class="{H("cl3")}"')
    top('#15734C')
    copper_art('#2FA36B', '#E2C068', '#E2C068')
    holes('#E2C068')
    if not mini:
        for sgm in ([(54, 20), (74, 20), (74, 40), (54, 40), (54, 20)], [(0.5, 29), (10.5, 29), (10.5, 47), (0.5, 47), (0.5, 29)]):
            sc.line([(x, y, Z) for x, y in sgm], '#F2F5F3', 0.9, track=False)
        sc.ring((38, 16, Z), 5.2, '#F2F5F3', 0.9)
        for txt, x, y in [('J1', 2, 27.5), ('R1', 19, 30.4), ('D1', 33, 30), ('U1', 14, 12), ('C1', 43, 12), ('U2', 76, 44), ('H1', 86, 8)]:
            sc.text_plane((x, y, Z), (1, 0, 0), (0, 1, 0), txt, 3.6, '#F2F5F3', 600, extra=' aria-hidden="true"')
    sc.close()

    sc.tag()
    # componenti, da dietro in avanti
    grp(sc, 5)   # regolatore
    sc.tag('regcap')
    sc.box(20.2, 9.6, Z, 3.6, 2.4, 0.5, STEEL)
    sc.box(18.5, 12, Z, 7, 3.6, 1.8, '#20262E')
    for px in (19.7, 22, 24.3):
        sc.box(px - 0.6, 15.6, Z, 1.2, 2, 0.5, STEEL)
    sc.tag()
    sc.close()
    grp(sc, 4)   # morsetto, fili di alimentazione e resistenza
    sc.tag('morsetto')
    sc.open('p4'); sc.halo([(-12, 34, 6.5), (1, 34, 6.5)]); sc.close()
    sc.cable([(-12, 34, 6.5), (1, 34, 6.5)], RED, 2.6)
    sc.cable([(-12, 42, 6.5), (1, 42, 6.5)], '#10151C', 2.6)
    sc.box(1, 30, Z, 9, 16, 7.5, '#2E7D5B')
    for yy in (34, 42):
        sc.disc((5.5, yy, Z + 7.5), 2, STEEL, n=14)
        sc.line([(4.2, yy - 1.3, Z + 7.5), (6.8, yy + 1.3, Z + 7.5)], '#6B7585', 1, track=False)
    sc.tag('resled')
    sc.line([(16, 34, Z), (16, 34, Z + 2.6), (18, 34, Z + 2.6)], '#9AA3AF', 1.6)
    sc.line([(26, 34, Z + 2.6), (28, 34, Z + 2.6), (28, 34, Z)], '#9AA3AF', 1.6)
    resistor(sc, 18, 34, Z + 2.6, 8, 1.9)
    sc.tag()
    sc.close()
    grp(sc, 5)   # quarzo, condensatore elettrolitico
    sc.tag('quarzo')
    sc.box(60, 8.2, Z, 8, 3.6, 2.4, STEEL)
    sc.tag()
    sc.tag('regcap')
    sc.cyl((38, 16, Z), 4.2, 9, 'z', '#2B3A4D', cap='#D5DAE1')
    sc.line([(35.4, 16, Z + 9), (40.6, 16, Z + 9)], '#8A929C', 0.9, track=False)
    sc.line([(38, 13.4, Z + 9), (38, 18.6, Z + 9)], '#8A929C', 0.9, track=False)
    sc.tag()
    sc.close()
    grp(sc, 4)   # LED a foro passante
    sc.tag('resled')
    led(sc, 36, 34, Z + 4, 'p4', glowR=13 * sc.s)
    sc.tag()
    sc.close()
    grp(sc, 5)   # condensatore ceramico, microcontrollore, connettore, resistenza e LED comandato dal chip
    sc.box(49, 31.6, Z, 2, 4.8, 1.2, '#C8A26B')
    sc.tag('mcu')
    for i in range(7):
        o = 56.3 + i * 2.45
        sc.poly([(o, 19.6, Z + 0.3), (o + 1.2, 19.6, Z + 0.3), (o + 1.2, 21.2, Z + 0.3), (o, 21.2, Z + 0.3)], STEEL)
        sc.poly([(o, 38.8, Z + 0.3), (o + 1.2, 38.8, Z + 0.3), (o + 1.2, 40.4, Z + 0.3), (o, 40.4, Z + 0.3)], STEEL)
        o = 22.3 + i * 2.45
        sc.poly([(53.6, o, Z + 0.3), (55.2, o, Z + 0.3), (55.2, o + 1.2, Z + 0.3), (53.6, o + 1.2, Z + 0.3)], STEEL)
        sc.poly([(72.8, o, Z + 0.3), (74.4, o, Z + 0.3), (74.4, o + 1.2, Z + 0.3), (72.8, o + 1.2, Z + 0.3)], STEEL)
    sc.box(55, 21, Z, 18, 18, 1.6, '#20262E', top='#2B323C')
    sc.disc((57.6, 23.6, Z + 1.6), 0.9, '#6B7585', n=10)
    if not mini:
        sc.text_plane((58.5, 33.5, Z + 1.65), (1, 0, 0), (0, 1, 0), 'MCU', 4.2, '#9AA3AF', 700, extra=' aria-hidden="true"')
    sc.tag()
    sc.tag('connettore')
    sc.box(90.4, 10, Z, 3.2, 24, 2.5, '#20262E')
    for i in range(6):
        sc.box(91.6, 11.6 + i * 4, Z + 2.5, 0.8, 0.8, 5.5, '#E2C068')
    sc.tag()
    sc.tag('smd')
    smd(sc, 68, 50, '#20262E')
    sc.box(78.8, 48.9, Z, 2.4, 2.2, 1.2, '#F5F0D8')
    sc.open(None, f' class="{H("bk")}"')
    sc.glow((80, 50, Z + 1), 9 * sc.s, '#FFB020', extra=f' opacity="{H("p5")}"', inner=0.85)
    sc.box(78.8, 48.9, Z, 2.4, 2.2, 1.2, '#FFD27A', extra=f' opacity="{H("p5")}"')
    sc.close()
    sc.tag()
    sc.close()

    if mini:
        return
    zf = Z + 0.2
    sc.open('p4')
    sc.flow([(-12, 34, 6.5), (1, 34, 6.5), (6, 34, zf), (16, 34, zf), (16, 34, Z + 2.6), (28, 34, Z + 2.6), (28, 34, zf), (34, 34, zf), (34, 34, Z + 4.5), (38, 34, Z + 4.5), (38, 34, zf), (42, 34, zf), (42, 42, zf), (6, 42, zf), (1, 42, 6.5), (-12, 42, 6.5)], sw=2.4)
    sc.close()
    sc.open('p5')
    sc.flow([(12, 34, zf), (12, 20, zf), (15, 17, zf), (27, 17, zf), (30, 16, zf), (35.5, 16, zf), (35.5, 22, zf), (48, 22, zf), (52, 24, zf), (55, 24, zf), (64, 30, Z + 1.8), (62, 39, zf), (62, 50, zf), (86, 50, zf), (86, 60, zf), (48, 60, zf), (48, 46, zf), (44, 42, zf)], sw=2.4)
    sc.close()
