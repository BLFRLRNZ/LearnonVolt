"""Le scene 3D dei tre laboratori, ognuna sul suo piano di lavoro.

Circuiti: un ripiano bianco su un tappetino da taglio verde.
Elettricista: una stanza bianca, come un plastico, su una cianografia.
Schede e PCB: la scheda su uno schermo CAD a puntini.

I pezzi che dipendono dallo stato stanno in gruppi con opacità ({{g3}}) e
classe ({{cl3}}) legate a un nome: l'artboard li accende da renderVals().
"""
import re
import math
from iso3d import Scene, build, shade, fmt

BROWN, BLUE, DARK, RED = '#8B5A2B', '#2F6FD6', '#39424F', '#D93A2B'
YG_Y, YG_G = '#E6C619', '#2E9E44'
BRASS, STEEL = '#C9A227', '#C9CED6'
INK = {'mat': '#B9E86B', 'blue': '#A9D2FF', 'cad': '#CDB2FF'}
HEAD = "'Barlow Semi Condensed', sans-serif"

# punti toccabili, in coordinate di scena
SPOTS = {
    'banco': {'fili': (94, 52, 2.6), 'pila': (11, 36, 14), 'lampadina': (88, 47.5, 2.5), 'interruttore': (67, 60, 7), 'resled': (84, 16, 12), 'multimetro': (20, 68, 5)},
    'casa': {'contatore': (3, 65, 36), 'quadro': (3.5, 48, 36), 'cavi': (1.5, 10, 50.5), 'scatola': (2.2, 28, 45), 'lampada': (44.5, 38, 29), 'interruttore': (44, 1.2, 24),
             'presa': (1.4, 14, 15), 'stufetta': (22.5, 14, 15), 'terra': (77.5, 77.5, 2.2), 'differenziale': (3.6, 52.2, 38.4), 'zone': (9.5, 131, 13), 'dedicata': (112, 13.2, 17.4),
             'tester': (2.6, 37, 38.4), 'guasto': (48, 2.8, 56.6)},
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


def REC(sc):
    """Vero nel 3D dell'app, dove ci sono i pezzi della libreria, le finiture e i metalli."""
    return getattr(sc, 'rec', False)


def bulb(sc, c3, r, hole, glowR, base=None):
    """Lampadina: spenta sempre, accesa sopra con opacità legata. base: 'giu' o 'su' dice da che parte ha la virola (nel 3D diventa una lampadina vera, di vetro)."""
    if REC(sc) and base:
        k = r / 4.1
        sc.part('bulb', (c3[0], c3[1], c3[2] - 6.4 * k if base == 'giu' else c3[2] + 6.4 * k), dict(pins=[[-1, 0], [1, 0]], z0=0, lit=hole, glow=round(glowR / sc.s / k, 2)), sc=round(k, 3), flip=base == 'su',
                track=[(c3[0] - r, c3[1] - r, c3[2] - r), (c3[0] + r, c3[1] + r, c3[2] + r)])
        return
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

    def live(hole):
        """Un tratto che ha tensione finché chi sta a monte non stacca: nel laboratorio si può spegnere (lvq: dal contatore al quadro; liv: dal quadro in poi)."""
        sc.open(None if dev else hole)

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
    live('lvq'); sc.halo([(0, 59, 38), (0, 56, 38)]); sc.close()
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
    live('liv')
    sc.halo([(0, 46, 44), (0, 46, zL), (0, 34, zL)])
    if not dev:
        sc.halo([(0, 22, zL), (0, 0, zL), (38, 0, zL)])
    sc.close()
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
        live('liv'); sc.halo([(41, 0, 41), (41, 0, 31)]); sc.close()
        sc.cable([(41, 0, 41), (41, 0, 31)], BROWN, W)
        sc.open('ret'); sc.halo([(xR, 0, 31), (xR, 0, 41)]); sc.close()        # il ritorno dall'interruttore alla scatola: ha tensione a tasto premuto, anche se più avanti il filo è interrotto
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
        rocker_right('ron', True)
        rocker_right('roff', False)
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
    bulb(sc, (xN, yLamp, 38), 5.6, 'on', 15 * sc.s, base='su')
    sc.tag()
    sc.close()

    if getattr(sc, 'rec', False) and not dev:
        contatore_dentro(sc, W)
        quadro_dentro(sc, W)
        interruttore_dentro(sc, W, 'interruttore', 2)
        if not mini:
            _casa_dopo(sc, W)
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


def _casa_dopo(sc, W):
    """Elettricista, lezioni 7-10: la linea delle prese, la terra, bagno e cucina, la ricerca del guasto. Solo per il 3D vero.
    g7 e g8 restano (sono impianto); g7x, g8x, g9 e g10 sono le prove di una lezione sola. Ogni gruppo si costruisce quando arriva la sua lezione."""
    Lx, Ly, Hh, t = 72, 72, 58, 5
    FIX, body, cord = '#8A929C', '#3A4656', '#2B3440'
    W7 = 3.5                                           # i fili delle prese: 2,5 mm², più grossi di quelli delle luci
    zN7, zPE7, zL7 = 12.6, 9.6, 6.6                     # la linea delle prese corre bassa; la terra sta in mezzo, come il foro di mezzo della presa
    yN7, yPE7, yL7, yD9, yE8 = 44, 47, 50, 52.5, 55     # da dove scendono, sotto il quadro: prese, linea dedicata, conduttore di terra
    xP2 = 62                                            # la seconda presa, sulla parete di fondo
    zN, xN, xR, yLamp = 52.5, 44.5, 48, 38
    holes3 = (zN7 - 0.2, zPE7, zL7 + 0.2)

    def lazy(name, cls=None):
        sc.open(name, f' class="{H(cls)}"' if cls else '', lazy=1)

    def flow(name, *paths, gap=None):
        sc.open(name)
        for q in paths:
            sc.flow(q, gap=gap)
        sc.close()

    def up(h):
        return f' data-up="{h}"'

    sc.quiet = True
    inL = [(0, Ly + 10, 38), (0, 56, 38), (0, yL7, 33), (0, yL7, zL7)]             # dalla rete giù per la fase delle prese
    outN = [(0, yN7, zN7), (0, yN7, 33), (0, 52, 34.5), (0, Ly + 10, 34.5)]        # e il ritorno dal neutro

    # ---- 7 · le prese: una linea tutta loro, coi fili più grossi, che passa da una presa all'altra ----------------
    lazy('g7', 'cl7')
    sc.tag('cavi')
    sc.line([(0, yPE7, 26), (0, yPE7, zPE7), (0, 0, zPE7), (xP2, 0, zPE7)], '#C6CDD7', 6.5 * sc.s, track=False)
    sc.open('liv'); sc.halo([(0, yL7, 26), (0, yL7, zL7), (0, 0, zL7), (xP2, 0, zL7)], w=W7); sc.close()
    sc.cable([(0, yN7, 26), (0, yN7, zN7), (0, 0, zN7), (xP2, 0, zN7)], BLUE, W7)
    sc.cable([(0, yL7, 26), (0, yL7, zL7), (0, 0, zL7), (xP2, 0, zL7)], BROWN, W7)
    earth(sc, [(0, yPE7, 26), (0, yPE7, zPE7), (0, 0, zPE7), (30, 0, zPE7)], W7)
    sc.open('pe8'); earth(sc, [(30, 0, zPE7), (xP2, 0, zPE7)], W7); sc.close()     # l'ultimo tratto di terra: nella lezione 8 si interrompe
    sc.tag('presa', 2)
    sc.box(0, 9, 4.6, 1.2, 10, 10, '#FFFFFF', top='#FFFFFF', front='#C9CED6', side='#FFFFFF', stroke=FIX, sw=0.5)
    for z in holes3:
        sc.cyl((1.2, 14, z), 0.72, 0.16, 'x', '#2B3440')
    sc.tag('presa2')
    sc.box(xP2 - 5, 0, 4.6, 10, 1.2, 10, '#FFFFFF', top='#FFFFFF', front='#FFFFFF', side='#C9CED6', stroke=FIX, sw=0.5)
    for z in holes3:
        sc.cyl((xP2, 1.2, z), 0.72, 0.16, 'y', '#2B3440')
    sc.tag()
    sc.close()
    sc.open(None, lazy='det')                                                    # la presa da sola: dietro la placca, la scatola murata e i tre morsetti
    sc.tag('presa', 1)
    sc.box(-4.4, 9.8, 5.4, 4.4, 8.4, 8.4, '#9AA5B4')
    for z, col in zip(holes3, (BLUE, None, BROWN)):
        sc.box(-1.5, 12.7, z - 0.85, 1.5, 2.6, 1.7, BRASS)
        for seg in ([(-0.75, 22.5, z), (-0.75, 15.3, z)], [(-0.75, 12.7, z), (-0.75, 5.5, z)]):
            if col:
                sc.cable(seg, col, W7 * 0.7)
            else:
                earth(sc, seg, W7 * 0.7)
    sc.tag()
    sc.close()

    lazy('g7x')                                                                  # due stufette, una per presa

    def stufa(x, y, along, hole, tag):
        """Una stufetta a barre: along = 'y' guarda verso la stanza da sinistra, along = 'x' dal fondo."""
        sc.tag(tag)
        w, d = (5, 12) if along == 'y' else (12, 5)
        sc.box(x, y, 1.5, w, d, 13, body)
        for k in (0.6, 9.9):
            sc.box(*((x + 0.5, y + k, 0, 4, 1.5, 1.5) if along == 'y' else (x + k, y + 0.5, 0, 1.5, 4, 1.5)), cord)
        if along == 'y':
            sc.poly([(x + 5, y + 1, 3), (x + 5, y + 11, 3), (x + 5, y + 11, 13.4), (x + 5, y + 1, 13.4)], '#1E252E', extra=up(0.05))
        else:
            sc.poly([(x + 1, y + 5, 3), (x + 11, y + 5, 3), (x + 11, y + 5, 13.4), (x + 1, y + 5, 13.4)], '#1E252E', extra=up(0.05))
        bar = lambda z, r, col, k: sc.cyl((x + 5.3 + k, y + 1.5, z) if along == 'y' else (x + 1.5, y + 5.3 + k, z), r, 9, 'y' if along == 'y' else 'x', col)
        for z in (5.2, 8.2, 11.2):
            bar(z, 0.5, '#6B7480', 0)
        sc.open(hole)                                                              # accesa: le barre arroventate
        for z in (5.2, 8.2, 11.2):
            bar(z, 0.62, '#FF7A1A', 0.06)
        sc.glow((x + 7.5, y + 6, 8.2) if along == 'y' else (x + 6, y + 7.5, 8.2), 15 * sc.s, '#FF8A3D')
        sc.close()
        sc.tag()

    stufa(20, 8, 'y', 'h7a', 'stufetta')
    stufa(xP2 - 6, 20, 'x', 'h7b', 'stufa2')
    cordA = [(2.8, 14, zPE7), (6, 14, 4.5), (10, 14, 1), (19.6, 14, 1), (20.1, 14, 3)]
    cordB = [(xP2, 2.8, zPE7), (xP2, 6, 4.5), (xP2, 10, 1), (xP2, 19.6, 1), (xP2, 20.1, 3)]
    sc.tag('stufetta')
    sc.box(1.2, 12.8, 8.4, 1.6, 2.4, 2.4, cord)
    sc.cable(cordA, cord, 1.6)
    sc.tag('stufa2')
    sc.box(xP2 - 1.2, 1.2, 8.4, 2.4, 1.6, 2.4, cord)
    sc.cable(cordB, cord, 1.6)
    sc.tag()
    flow('f7a', inL + [(0, 14, zL7), (1.4, 14, zPE7)] + cordA + cordA[::-1] + [(1.4, 14, zPE7), (0, 14, zN7)] + outN)
    flow('f7b', inL + [(0, 0, zL7), (xP2, 0, zL7), (xP2, 1.4, zPE7)] + cordB + cordB[::-1] + [(xP2, 1.4, zPE7), (xP2, 0, zN7), (0, 0, zN7)] + outN)
    sc.close()

    # ---- 8 · la messa a terra: dal quadro un conduttore scende e va al dispersore, piantato nel terreno fuori casa --
    lazy('g8', 'cl8')
    xE, yE = 77.5, 77.5
    earthMain = [(0, yE8, 26), (0, yE8, 1.4), (0, 70.5, 1.4), (1.5, 73.4, -1.6), (xE - 3.5, 73.4, -1.6), (xE, yE, -1.6), (xE, yE, 1.0)]
    sc.tag('cavi')
    earth(sc, earthMain[:5], W)
    sc.tag('terra')
    earth(sc, earthMain[4:], W)
    sc.box(xE - 4.5, yE - 4.5, -4, 9, 9, 2, '#7A8594', top='#667180')              # il pozzetto
    sc.poly([(xE - 3.3, yE - 3.3, -2), (xE + 3.3, yE - 3.3, -2), (xE + 3.3, yE + 3.3, -2), (xE - 3.3, yE + 3.3, -2)], '#2B3440', extra=up(0.04))
    sc.cyl((xE, yE, -2), 0.95, 5.2, 'z', '#C8752F')                                # la testa del picchetto di rame
    sc.cyl((xE, yE, 0.6), 1.5, 1.1, 'z', '#9AA3AF')                                # il morsetto che stringe il conduttore
    sc.tag()
    for i, half in enumerate((4.2, 2.8, 1.4)):                                     # il simbolo di terra, disegnato sul piano
        sc.line([(xE + 9 + i * 1.7, yE - half, -3.9), (xE + 9 + i * 1.7, yE + half, -3.9)], '#CFE3FF', 1.3, track=False)
    sc.line([(xE + 4.5, yE, -3.9), (xE + 9, yE, -3.9)], '#CFE3FF', 1.3, track=False)
    sc.text_plane((xE, yE + 12.5, -3.9), (1, 0, 0), (0, 1, 0), 'terra', 5.4, '#CFE3FF', 500, 'middle', extra=' opacity="0.75"')
    sc.close()
    sc.open(None, lazy='det')                                                    # il differenziale da solo: due moduli, la leva e il tasto di prova
    sc.tag('differenziale', 1)
    y0, w = 50.0, 4.4
    sc.box(1.5, y0, 29.5, 2.4, w, 11, '#F4F6F8')
    sc.box(3.9, y0 + 0.25, 32.6, 0.5, w - 0.5, 5, '#E3E7EC')
    sc.box(4.4, y0 + 1.5, 35.2, 1.0, 1.4, 1.8, '#2B3440')                         # la leva, su: inserito
    sc.box(4.4, y0 + 0.45, 33.2, 0.35, 0.9, 0.9, YG_Y)                            # il tasto di prova
    _scritta(sc, 4.46, y0 + 0.9, 32.95, 'T', 0.6, '#39424F')
    _scritta(sc, 4.46, y0 + w / 2, 31.6, 'Id 0,03 A', 0.78, '#39424F')
    _scritta(sc, 4.46, y0 + w / 2, 30.5, '25 A', 0.7, '#6B7786')
    for y, col in ((y0 + 3.3, BROWN), (y0 + 1.1, BLUE)):                          # fase e neutro entrano da sopra ed escono da sotto
        sc.cable([(2.7, y, 44.5), (2.7, y, 40.5)], col, W * 0.7)
        sc.cable([(2.7, y, 29.5), (2.7, y, 25.5)], col, W * 0.7)
        sc.box(2.2, y - 0.5, 40.0, 1.0, 1.0, 0.6, BRASS)
        sc.box(2.2, y - 0.5, 29.4, 1.0, 1.0, 0.6, BRASS)
    sc.tag()
    sc.close()

    lazy('g8x')                                                                  # la lavatrice col suo guasto
    mx, my, mw, md, mh = 54, 4, 15, 14, 20
    sc.tag('lavatrice')
    sc.box(mx, my, 0, mw, md, mh, '#EEF1F4', top='#FFFFFF', front='#E2E6EB', side='#C9CED6', stroke=FIX, sw=0.5)
    sc.cyl((mx + 7.5, my + md, 9.3), 5.2, 0.5, 'y', '#39424F')                     # l'oblò
    sc.cyl((mx + 7.5, my + md + 0.5, 9.3), 3.8, 0.25, 'y', '#8FA3BA')
    sc.poly([(mx + 1, my + md, 16.2), (mx + mw - 1, my + md, 16.2), (mx + mw - 1, my + md, 19.2), (mx + 1, my + md, 19.2)], '#D5DAE1', extra=up(0.05))
    sc.cyl((mx + 12, my + md + 0.05, 17.7), 0.9, 0.5, 'y', '#39424F')
    sc.tag()
    sc.box(xP2 - 1.2, 1.2, 8.4, 2.4, 1.6, 2.4, cord)                              # la spina, dietro la macchina
    sc.cable([(xP2, 2.8, zPE7), (xP2, 3.4, 7), (xP2, 4.2, 6.5)], cord, 1.6)
    sc.open('g8f')                                                                 # il guasto: dentro, un filo tocca la carcassa
    sc.line([(mx + 2.2, my + md + 0.5, 7.4), (mx + 4.2, my + md + 0.5, 5), (mx + 2.8, my + md + 0.5, 5), (mx + 4.8, my + md + 0.5, 2.4)], '#FFC918', 1.6, track=False)
    sc.glow((mx + 3.5, my + md + 1, 5), 8 * sc.s, '#FFC918')
    sc.close()
    sc.open('c8')                                                                  # senza terra tutta la carcassa resta in tensione
    sc.halo([(mx, my + md, mh), (mx + mw, my + md, mh), (mx + mw, my, mh), (mx, my, mh), (mx, my + md, mh)], w=2.2)
    sc.halo([(mx, my + md, 0.4), (mx, my + md, mh)], w=2.2)
    sc.halo([(mx + mw, my + md, 0.4), (mx + mw, my + md, mh)], w=2.2)
    sc.close()
    sc.open('x8')                                                                  # dove il filo di terra è interrotto
    for a, b in (((28.4, 1.0, 11.6), (32.4, 1.0, 7.6)), ((28.4, 1.0, 7.6), (32.4, 1.0, 11.6))):
        sc.line([a, b], '#E0453A', 2.0, track=False)
    sc.close()
    sc.open('p8')                                                                  # qualcuno che sta per appoggiarci la mano
    skin, shirt, trousers = '#EBC29E', '#4F7CC4', '#39424F'
    sc.box(44.6, 24.6, 0, 2.5, 2.8, 15.5, trousers)
    sc.box(47.9, 24.6, 0, 2.5, 2.8, 15.5, trousers)
    sc.box(44.2, 24.2, 15.5, 6.6, 3.6, 13.5, shirt)
    sc.sphere((47.5, 26, 32.6), 3.1, skin, skin)
    sc.line([(50.6, 25.4, 27), (53.6, 21.5, 22)], shirt, 2.4)
    sc.sphere((53.9, 21.1, 21.6), 1.25, skin, skin)
    sc.close()
    toM = [(0, 0, zL7), (xP2, 0, zL7), (xP2, 1.4, zPE7), (xP2, 4.2, 6.5)]
    flow('f8n', inL + toM + [(xP2, 1.4, zPE7), (xP2, 0, zN7), (0, 0, zN7)] + outN)
    flow('f8e', [(xP2, 4.2, 6.5), (xP2, 1.4, zPE7), (xP2, 0, zPE7), (0, 0, zPE7), (0, yPE7, zPE7), (0, yPE7, 26), (0, yE8, 26.8)] + earthMain[1:] + [(xE, yE, -3.6)])
    sc.close()

    # ---- 9 · bagno e cucina: le due stanze accanto, dove le regole sono di più --------------------------------------
    lazy('g9')
    wall, wtop, slab = '#DDE2E9', '#FFFFFF', '#A9B3C0'
    Z2 = 48.4                                                                      # 2,25 m: fin lì arrivano le zone attorno alla vasca
    sc.box(0, 77, -4, 67, 68, 4, slab, top='#E3ECF1')                              # il pavimento del bagno
    sc.tag('~wx'); sc.box(-t, 72, 0, t, 78, Hh, wall, top=wtop); sc.tag()
    sc.tag('zone')
    sc.box(1, 118, 0, 17, 26, 12, '#F7F9FB', top='#FFFFFF')                        # la vasca
    sc.poly([(3, 120, 12), (16, 120, 12), (16, 142, 12), (3, 142, 12)], '#9CC7E8', extra=up(0.06))
    sc.box(1, 118, 12.1, 17, 26, Z2 - 12.1, '#E0453A', extra=' opacity="0.2"')     # zona 1: sopra la vasca
    sc.box(18, 118, 0.1, 13, 26, Z2 - 0.1, '#FF9A3D', extra=' opacity="0.17"')     # zona 2: 60 cm tutto attorno
    sc.box(1, 105, 0.1, 30, 13, Z2 - 0.1, '#FF9A3D', extra=' opacity="0.17"')
    sc.text_plane((0.2, 142, 53.6), (0, -1, 0), (0, 0, -1), 'zona 1', 4.4, '#B4261D', 700)
    sc.text_plane((44, 131, 0.5), (0, -1, 0), (1, 0, 0), 'zona 2', 4.6, '#B45309', 700, 'middle')
    sc.line([(18, 114.5, 0.4), (31, 114.5, 0.4)], '#B45309', 1.0, track=False)      # la quota dei 60 cm
    for x in (18, 31):
        sc.line([(x, 112.8, 0.4), (x, 116.2, 0.4)], '#B45309', 1.0, track=False)
    sc.text_plane((36, 111.5, 0.5), (0, -1, 0), (1, 0, 0), '60 cm', 3.8, '#B45309', 600, 'middle')
    sc.tag()
    sc.box(0.6, 84, 15, 8, 12, 3.6, '#FFFFFF')                                     # il lavabo, con la colonna e lo specchio
    sc.box(2.4, 88.5, 0, 3.4, 3, 15, '#F0F3F6')
    sc.poly([(0, 85, 24), (0, 95, 24), (0, 95, 39), (0, 85, 39)], '#BFD9EE', extra=up(0.12))
    sc.tag('zone')
    sc.box(0, 98, 21, 1.2, 6, 8, '#FFFFFF', top='#FFFFFF', front='#C9CED6', side='#FFFFFF', stroke=FIX, sw=0.5)      # la presa che si può mettere: fuori dalle zone
    for z in (27, 25, 23):
        sc.cyl((1.2, 101, z), 0.55, 0.14, 'x', '#2B3440')
    sc.cyl((0.4, 101, 34.4), 2.5, 1.0, 'x', '#2E9E44')
    sc.line([(1.6, 102.2, 34.3), (1.6, 101.3, 33.3), (1.6, 99.8, 35.6)], '#FFFFFF', 1.2, track=False)
    sc.box(0, 108.5, 21, 1.2, 6, 8, '#FFFFFF', extra=' opacity="0.55"')            # e quella che non si può: dentro la zona 2
    sc.cyl((0.4, 111.5, 34.4), 2.5, 1.0, 'x', '#E0453A')
    for a, b in (((1.6, 110.3, 35.6), (1.6, 112.7, 33.2)), ((1.6, 110.3, 33.2), (1.6, 112.7, 35.6))):
        sc.line([a, b], '#FFFFFF', 1.2, track=False)
    sc.tag()
    sc.box(77, 0, -4, 68, 67, 4, slab, top='#EFEDE6')                              # il pavimento della cucina
    sc.tag('~wy'); sc.box(72, -t, 0, 78, t, Hh, wall, top=wtop); sc.tag()
    sc.tag('dedicata')
    sc.box(84, 0, 0, 58, 13, 19, '#E7E2D6', top='#CFC8B8')                         # il piano di lavoro
    sc.tag()
    sc.box(128, 0, 0, 14, 13.4, 40, '#F2F4F6', top='#FFFFFF')                      # il frigorifero
    sc.poly([(88, 2.5, 19), (99, 2.5, 19), (99, 10.5, 19), (88, 10.5, 19)], '#B8C2CC', extra=up(0.06))                # il lavello
    for x in (94, 123):                                                            # le prese sopra il piano
        sc.box(x - 3, 0, 23.5, 6, 1.2, 8, '#FFFFFF', top='#FFFFFF', front='#FFFFFF', side='#C9CED6', stroke=FIX, sw=0.5)
        for z in (29.5, 27.5, 25.5):
            sc.cyl((x, 1.2, z), 0.55, 0.14, 'y', '#2B3440')
    ded = [(0, yD9, 26), (0, yD9, 3.3), (0, 0, 3.3), (112, 0, 3.3), (112, 0, 8)]
    sc.tag('dedicata')
    sc.poly([(104, 2, 19), (120, 2, 19), (120, 11, 19), (104, 11, 19)], '#1E252E', extra=up(0.06))                    # il piano cottura
    for cx, cy in ((108, 4.5), (116, 4.5), (108, 8.5), (116, 8.5)):
        sc.disc((cx, cy, 19.14), 1.6, '#4A5462')
    sc.poly([(105, 13, 4.5), (119, 13, 4.5), (119, 13, 16.5), (105, 13, 16.5)], '#1E252E', extra=up(0.06))            # il forno
    sc.line([(106.5, 13.5, 15), (117.5, 13.5, 15)], '#C9CED6', 1.3, track=False)
    sc.open('h9')                                                                  # il forno acceso
    sc.poly([(106.5, 13, 6), (117.5, 13, 6), (117.5, 13, 13.2), (106.5, 13, 13.2)], '#FF7A1A', extra=up(0.12))
    sc.glow((112, 15.5, 9.6), 15 * sc.s, '#FF8A3D')
    sc.halo(ded, w=3.8)
    sc.close()
    sc.cable(ded[3:], '#5F6B7A', 3.8)                                              # la linea dedicata: un cavo solo per forno e piano
    sc.tag('cavi')
    sc.cable(ded[:4], '#5F6B7A', 3.8)
    sc.tag()
    flow('f9', [(0, Ly + 10, 38), (0, 56, 38), (0, yD9, 33)] + ded + ded[::-1][:-1] + [(0, yD9, 33), (0, 52, 34.5), (0, Ly + 10, 34.5)])
    sc.close()

    # ---- 10 · cerca il guasto: il tester in tre punti, e il morsetto lento in scatola ------------------------------
    lazy('g10')
    probe = lambda q, col: sc.sphere(q, 0.85, col, col)
    yel, lcd, dark = '#F2B233', '#C9D4C2', '#17231B'
    sc.tag('tester')
    sc.open('t10a')                                                                # al quadro, sui due fili appena usciti
    sc.box(0.3, 34.6, 29, 2.2, 5, 9, yel)
    sc.poly([(2.5, 35.3, 33.8), (2.5, 38.9, 33.8), (2.5, 38.9, 37), (2.5, 35.3, 37)], lcd, extra=up(0.05))
    sc.text_plane((2.62, 38.6, 36.5), (0, -1, 0), (0, 0, -1), '230', 2.5, dark, 700)
    sc.cable([(1.4, 38.2, 38), (2.6, 42, 42.5), (1.4, 46, 45.2)], RED, 0.9); probe((1.2, 46, 45.2), RED)
    sc.cable([(1.4, 36, 38), (3.4, 43.5, 44.4), (1.4, 49, 45.8)], '#20262E', 0.9); probe((1.2, 49, 45.8), '#20262E')
    sc.close()
    sc.open('t10b')                                                                # in scatola: sul ritorno dell'interruttore e sul neutro
    sc.box(53, 0.3, 31, 5, 2.2, 9, yel)
    sc.poly([(53.7, 2.5, 35.8), (57.3, 2.5, 35.8), (57.3, 2.5, 39), (53.7, 2.5, 39)], lcd, extra=up(0.05))
    sc.text_plane((54, 2.62, 38.5), (1, 0, 0), (0, 0, -1), '230', 2.5, dark, 700)
    sc.cable([(54.4, 1.4, 40), (51.5, 2.8, 41.5), (xR, 1.4, 39.6)], RED, 0.9); probe((xR, 1.3, 39.6), RED)
    sc.cable([(56.6, 1.4, 40), (52, 3.6, 50), (36.6, 1.4, zN)], '#20262E', 0.9); probe((36.6, 1.3, zN), '#20262E')
    sc.close()
    sc.open('t10c')                                                                # alla lampada, sui due fili che arrivano al portalampada
    sc.box(52, 30, 41, 5, 2.2, 9, yel)
    sc.poly([(52.7, 32.2, 45.8), (56.3, 32.2, 45.8), (56.3, 32.2, 49), (52.7, 32.2, 49)], lcd, extra=up(0.05))
    sc.open('t10c0'); sc.text_plane((55.9, 32.32, 48.5), (1, 0, 0), (0, 0, -1), '0', 2.5, dark, 700, 'end'); sc.close()
    sc.open('t10c1'); sc.text_plane((53, 32.32, 48.5), (1, 0, 0), (0, 0, -1), '230', 2.5, dark, 700); sc.close()
    sc.cable([(53.4, 31.1, 50), (51, 31.5, 54), (xR, 31, Hh - 0.6)], RED, 0.9); probe((xR, 31, Hh - 0.7), RED)
    sc.cable([(55.6, 31.1, 50), (50, 33.5, 55.5), (xN, 33, Hh - 0.6)], '#20262E', 0.9); probe((xN, 33, Hh - 0.7), '#20262E')
    sc.close()
    sc.tag()
    sc.open(None, lazy='det')
    sc.tag('guasto', 1)
    sc.box(38, 0, 41, 12, 0.6, 15, '#C9CED6')                                      # la scatola senza coperchio: il fondo e i quattro bordi
    for x0, x1, z0, z1 in ((38, 50, 41, 41.8), (38, 50, 55.2, 56), (38, 38.8, 41, 56), (49.2, 50, 41, 56)):
        sc.box(x0, 0.6, z0, x1 - x0, 1.7, z1 - z0, '#E9ECF0')
    for x in (41, 44.5, xR):                                                       # tre morsetti: fase, neutro, ritorno
        sc.box(x - 1.1, 0.7, 47.5, 2.2, 1.5, 2.2, BRASS)
    earth(sc, [(36.5, 0.9, 46.5), (39.6, 0.9, 46.5), (39.6, 0.9, 53.6), (41, 0.9, 57.5)], W * 0.7)
    sc.cable([(36.5, 1.5, 49.5), (40.2, 1.5, 49.5), (41, 1.5, 49.3)], BROWN, W * 0.7)   # la fase arriva e scende all'interruttore
    sc.cable([(41, 1.5, 47.7), (41, 1.5, 39.5)], BROWN, W * 0.7)
    sc.cable([(36.5, 1.5, 52.6), (43.4, 1.5, 52.6), (44, 1.5, 49.5)], BLUE, W * 0.7)    # il neutro arriva e sale alla lampada
    sc.cable([(45, 1.5, 49.5), (45, 1.5, 57.5)], BLUE, W * 0.7)
    sc.cable([(xR, 1.5, 39.5), (xR, 1.5, 47.7)], DARK, W * 0.7)                    # il ritorno dall'interruttore entra nel suo morsetto...
    sc.cable([(xR + 1.5, 1.7, 51.4), (xR + 0.5, 1.7, 53.6), (xR, 1.5, 57.5)], DARK, W * 0.7)   # ...ma il filo che sale alla lampada ne è uscito
    sc.cyl((xR + 1.5, 1.7, 50.3), 0.42, 1.1, 'z', '#C8752F')                        # la punta di rame, nuda
    sc.glow((xR + 1.2, 2.4, 50.2), 6.5 * sc.s, '#FF5A4D')
    sc.tag()
    sc.close()
    sc.tag('guasto')
    sc.open('x10')                                                                 # il morsetto lento: dove il ritorno lascia la scatola per salire al soffitto
    sc.sphere((xR, 2.6, 56), 1.5, '#FF6B5E', '#C62828')
    sc.glow((xR, 3, 56), 9 * sc.s, '#FF5A4D')
    sc.close()
    sc.tag()
    sc.close()
    sc.quiet = False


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
def battery9v(sc, x=10, y=32, body=True, terms=True, flip=False):
    """Pila da 9 V. Il polo piccolo è il più. Con flip i due poli sono scambiati: la pila è girata."""
    if body:
        sc.shadow([(x, y, 0), (x + 38, y, 0), (x + 38, y + 20, 0), (x, y + 20, 0)], dz=0, grow=1.6, op=0.1, col='#1B2A3A')
        sc.box(x + 0.05, y, 0, 37.9, 20, 14, '#1F2A38')
        REC(sc) and sc.fin(rd=1.1, m='s')
        sc.box(x, y - 0.04, 0.02, 10, 20.08, 14.04, '#FF8A3D')
        REC(sc) and sc.fin(rd=1.1, m='s')
        if not sc.mini:
            sc.text_plane((x + 14, y + 13.5, 14.05), (1, 0, 0), (0, 1, 0), '9 V', 7.5, '#FFFFFF', 700)
    if terms:
        plus, minus = (y + 15, y + 5) if flip else (y + 5, y + 15)
        sc.cyl((x + 38, plus, 8), 2.6, 2.6, 'x', STEEL)
        REC(sc) and sc.fin(m='c')
        sc.cyl((x + 38, minus, 8), 3.3, 2.6, 'x', STEEL)
        REC(sc) and sc.fin(m='c', seg=6)
        if not sc.mini:
            sc.text_plane((x + 39.5, plus - 2.8, 13.6), (0, 1, 0), (0, 0, -1), '+', 5.5, '#FFFFFF', 700, 'middle')


def holder(sc, hole, x=88, y=44, glowR=None, rot=False):
    """Portalampada con la sua lampadina. Con rot è girato di un quarto: i due morsetti stanno uno dietro l'altro."""
    w, d = (14, 22) if rot else (22, 14)
    sc.shadow([(x, y, 0), (x + w, y, 0), (x + w, y + d, 0), (x, y + d, 0)], dz=0, grow=1.4, op=0.1, col='#1B2A3A')
    sc.box(x, y, 0, w, d, 2.5, '#3A4656')
    REC(sc) and sc.fin(rd=0.5, m='s')
    for tx, ty in (((x + 7, y + 3), (x + 7, y + 19)) if rot else ((x + 3, y + 7), (x + 19, y + 7))):
        sc.cyl((tx, ty, 2.5), 1.7, 1, 'z', BRASS)
    if not REC(sc):
        sc.cyl((x + w / 2, y + d / 2, 2.5), 4.3, 5, 'z', BRASS)
    bulb(sc, (x + w / 2, y + d / 2, 14.5), 7.4, hole, glowR or 22 * sc.s, base='giu')


def knife(sc, closed_hole, open_hole, x=66, y=63.5):
    sc.shadow([(x, y, 0), (x + 22, y, 0), (x + 22, y + 9, 0), (x, y + 9, 0)], dz=0, grow=1.2, op=0.1, col='#1B2A3A')
    sc.box(x, y, 0, 22, 9, 2, '#3A4656')
    REC(sc) and sc.fin(rd=0.45, m='s')
    sc.cyl((x + 4, y + 4.5, 2), 1.9, 3, 'z', BRASS)
    sc.cyl((x + 18, y + 4.5, 2), 1.9, 3, 'z', BRASS)
    sc.open(closed_hole)
    if not REC(sc):
        sc.line([(x + 4, y + 4.5, 5.6), (x + 18, y + 4.5, 5.6)], shade(BRASS, 0.6), 5.2)
    sc.line([(x + 4, y + 4.5, 5.6), (x + 18, y + 4.5, 5.6)], '#E3BE4A', 3.4)
    sc.sphere((x + 19.5, y + 4.5, 7.6), 2.3, '#FF8A80', '#C62828')
    REC(sc) and sc.fin(m='g')
    sc.close()
    sc.open(open_hole)
    if not REC(sc):
        sc.line([(x + 4, y + 4.5, 5.6), (x + 13, y + 4.5, 15.5)], shade(BRASS, 0.6), 5.2)
    sc.line([(x + 4, y + 4.5, 5.6), (x + 13, y + 4.5, 15.5)], '#E3BE4A', 3.4)
    sc.sphere((x + 14, y + 4.5, 17.4), 2.3, '#FF8A80', '#C62828')
    REC(sc) and sc.fin(m='g')
    sc.close()


BANDS = {  # codice colori: prime due cifre, moltiplicatore
    'rb0': ('#D93A2B', '#D93A2B', '#7A4A22'),   # 220 Ω
    'rb1': ('#F2C200', '#7B4BC2', '#7A4A22'),   # 470 Ω
    'rb2': ('#7A4A22', '#1B1B1B', '#D93A2B'),   # 1 kΩ
}


def resistor(sc, x0, y, z, length=12, r=2.3, variants=False):
    if REC(sc):                                            # nel 3D: il corpo a osso di cane, con le fasce che seguono la forma
        k = r / 2.05
        var = (variants if isinstance(variants, dict) else BANDS) if variants else None
        sc.part('resistor', (x0, y, z), dict(pins=[[0, 0], [round(length / k, 3), 0]], h=0, bl=round(length / k, 3), bare=1, bands=list(BANDS['rb1']), **({'variants': {h: list(c) for h, c in var.items()}} if var else {})),
                sc=round(k, 3), track=[(x0, y - r, z - r), (x0 + length, y + r, z + r)])
        return
    sc.cyl((x0, y, z), r, length, 'x', '#D9B77E')
    k = length / 12

    def bands(cols):
        for dx, col in zip((1.6, 3.9, 6.2), cols):
            sc.cyl((x0 + dx * k, y, z), r + 0.12, 1.2 * k, 'x', col, cap=shade(col, 1.1))
    if variants:
        for hole, cols in (variants if isinstance(variants, dict) else BANDS).items():
            sc.open(hole)
            bands(cols)
            sc.close()
    else:
        bands(BANDS['rb1'])
    sc.cyl((x0 + 9.3 * k, y, z), r + 0.12, 1.2 * k, 'x', '#C9A227', cap=shade('#C9A227', 1.1))
    sc.cyl((x0 + length - 0.6, y, z), r, 0.6, 'x', '#D9B77E')


def led_head(sc, x, y, z, hole, col='#E53935', glowR=None, light=('#FF5A4D', '#FFE1DC')):
    """La testa di un LED, senza piedini. light: il colore dell'alone e quello della cupola accesa."""
    if REC(sc):
        sc.part('led', (x, y, z), dict(pins=[[-1.3, 0], [1.3, 0]], z0=0, bare=1, r=3, col=[col, shade(col, 1.2), light[1], light[0], shade(col, 0.8)], lit=hole, glow=round((glowR or 15 * sc.s) / sc.s, 2)),
                track=[(x - 3.4, y - 3.4, z), (x + 3.4, y + 3.4, z + 8)])
        return
    sc.cyl((x, y, z), 3.4, 1, 'z', shade(col, 0.8))
    sc.cyl((x, y, z + 1), 3, 4, 'z', col)
    sc.sphere((x, y, z + 5), 3, shade(col, 1.6), shade(col, 0.75))
    sc.glow((x, y, z + 4), glowR or 15 * sc.s, light[0], extra=f' opacity="{H(hole)}"', inner=0.8)
    sc.sphere((x, y, z + 5), 3, light[1], light[0], extra=f' opacity="{H(hole)}"')


def led(sc, x, y, z, hole, col='#E53935', glowR=None, light=('#FF5A4D', '#FFE1DC')):
    sc.line([(x - 2, y, z - 4), (x - 2, y, z)], '#9AA3AF', 1.4)
    sc.line([(x + 2, y, z - 4), (x + 2, y, z)], '#9AA3AF', 1.4)
    led_head(sc, x, y, z, hole, col, glowR, light)


def meter(sc, x=12, y=60):
    sc.shadow([(x, y, 0), (x + 24, y, 0), (x + 24, y + 20, 0), (x, y + 20, 0)], dz=0, grow=1.4, op=0.1, col='#1B2A3A')
    sc.box(x, y, 0, 24, 20, 5, '#F2B233')
    REC(sc) and sc.fin(rd=0.9, m='s')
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
    if getattr(sc, 'rec', False):
        _banco_dopo(sc)


def capacitor(sc, x, y, r=5, h=15, z0=2.4, along='x'):
    """Condensatore elettrolitico in piedi. I due piedini stanno lungo x (o lungo y): il meno è quello dal lato della striscia chiara."""
    ux, uy = (1, 0) if along == 'x' else (0, 1)
    for k in (-2.5, 2.5):
        sc.line([(x + k * ux, y + k * uy, 0.6), (x + k * ux, y + k * uy, z0)], '#9AA3AF', 1.6)
    if REC(sc):
        k = r / 3.2
        sc.part('cap', (x, y, z0), dict(pins=[[-2.5 / k, 0], [2.5 / k, 0]], z0=0, bare=1, r=3.2, hh=round(h / k, 2), col='#234A7D'), along=along, sc=round(k, 3), track=[(x - r, y - r, z0), (x + r, y + r, z0 + h)])
        return
    sc.cyl((x, y, z0), r, h, 'z', '#234A7D')
    if along == 'x':
        sc.box(x + r * 0.62, y - 1.6, z0 + 1, r * 0.42, 3.2, h - 2, '#C9D3DF')
    else:
        sc.box(x - 1.6, y + r * 0.62, z0 + 1, 3.2, r * 0.42, h - 2, '#C9D3DF')
    sc.cyl((x, y, z0 + h), r * 0.9, 0.25, 'z', '#D5DAE1')
    sc.line([(x - r * 0.55, y, z0 + h + 0.3), (x + r * 0.55, y, z0 + h + 0.3)], '#8A929C', 0.9, track=False)
    sc.line([(x, y - r * 0.55, z0 + h + 0.3), (x, y + r * 0.55, z0 + h + 0.3)], '#8A929C', 0.9, track=False)


def diode(sc, a, b, r=1.7, body=0.36):
    """Un diodo tra i punti a e b: la corrente passa da a verso b. Il corpo sta a metà strada, la fascia chiara dal lato di b (il catodo)."""
    def at(t):
        return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
    sc.line([a, at(0.5 - body / 2)], '#9AA3AF', 1.5)
    sc.line([at(0.5 + body / 2), b], '#9AA3AF', 1.5)
    sc.rod(at(0.5 - body / 2), at(0.5 + body / 2), r, '#20262E')
    REC(sc) and sc.fin(m='g')
    sc.rod(at(0.5 + body * 0.2), at(0.5 + body * 0.37), r + 0.1, '#D5DAE1')
    REC(sc) and sc.fin(metal=0, m='s')


def plate(sc, pts, col='#E3E8EE'):
    """Un cartellino chiaro steso sul banco sotto una scritta o un simbolo: nella scena quasi non si nota,
    a pezzo isolato dà alla scritta il suo fondo (e la fa entrare nell'inquadratura). Sta a 0,3: sopra il foglio, sotto le scritte (che stanno a 0,5)."""
    sc.poly([(x, y, 0) for x, y in pts], col, extra=' data-up="0.3"', track=False)


def diode_mark(sc, c, d, size=2.3, col='#3A4656'):
    """Il simbolo del diodo disegnato sul piano accanto al pezzo: la freccia punta nel verso d (che ha lunghezza 1), dove passa la corrente."""
    (cx, cy), (dx, dy) = c, d
    nx, ny = -dy, dx
    tip = (cx + dx * size, cy + dy * size)
    m, back = size + 1.0, size * 0.7 + 1.0                                         # il cartellino: un po' di margine attorno al simbolo
    plate(sc, [(tip[0] + dx * 1.1 + nx * m, tip[1] + dy * 1.1 + ny * m), (tip[0] + dx * 1.1 - nx * m, tip[1] + dy * 1.1 - ny * m),
               (cx - dx * back - nx * m, cy - dy * back - ny * m), (cx - dx * back + nx * m, cy - dy * back + ny * m)])
    sc.poly([(tip[0], tip[1], 0), (cx - dx * size * 0.7 + nx * size, cy - dy * size * 0.7 + ny * size, 0), (cx - dx * size * 0.7 - nx * size, cy - dy * size * 0.7 - ny * size, 0)],
            col, extra=' data-up="0.4"', track=False)
    sc.line([(tip[0] + nx * size, tip[1] + ny * size, 0.5), (tip[0] - nx * size, tip[1] - ny * size, 0.5)], col, 1.6, track=False)


def transistor(sc, x, y):
    """Transistor NPN nel suo contenitore a mezzaluna (TO-92), ingrandito: la faccia piatta guarda chi guarda, i piedini sono collettore, base ed emettitore da sinistra.
    Il corpo è un cilindro tagliato da un piano: si costruisce a facce, ognuna col suo chiaroscuro, perché un cilindro intero sbucherebbe dalla faccia piatta."""
    r, z0, z1, col = 5.2, 5, 12, '#20262E'
    cy, fy = y - 2.6, y + 0.6                                                    # il centro del cilindro, e dove passa la faccia piatta
    a0, n = math.acos((fy - cy) / r), 18
    arc = [(x + r * math.sin(a), cy + r * math.cos(a)) for a in (a0 + (2 * math.pi - 2 * a0) * i / n for i in range(n + 1))]
    lit = lambda nx, ny, nz: shade(col, 0.74 + 0.62 * max(0.0, 0.284 * nx + 0.521 * ny + 0.805 * nz))      # la stessa luce delle altre forme
    flat = ' data-up="0"'
    for dx in (-4.5, 0, 4.5):
        sc.line([(x + dx, y, 0.6), (x + dx, y, z0)], '#9AA3AF', 1.6)
    if REC(sc):                                            # nel 3D: la capsula della libreria, con la faccia piatta verso chi guarda
        k = r / 3.4
        sc.part('transistor', (x, y, 0), dict(pins=[[-4.5 / k, 0], [0, 0], [4.5 / k, 0]], bare=1, r=3.4, z0=round(z0 / k, 2), hh=round((z1 - z0) / k, 2)), sc=round(k, 3), track=[(x - r, y - 2.6 - r, z0), (x + r, y + 0.6, z1)])
        sc.text_plane((x, y + 0.85 * k + 0.08, 9.8), (1, 0, 0), (0, 0, -1), 'NPN', 3, '#C6CCD6', 700, 'middle')
        plate(sc, [(x - 7.4, y + 3.0), (x + 7.4, y + 3.0), (x + 7.4, y + 8.2), (x - 7.4, y + 8.2)])
        for dx, name in ((-4.5, 'C'), (0, 'B'), (4.5, 'E')):
            sc.text_plane((x + dx, y + 6.6, 0.5), (1, 0, 0), (0, 1, 0), name, 3.6, '#3A4656', 700, 'middle')
        return
    for i in range(n):
        (px, py), (qx, qy) = arc[i], arc[i + 1]
        am = a0 + (2 * math.pi - 2 * a0) * (i + 0.5) / n
        sc.poly([(px, py, z0), (qx, qy, z0), (qx, qy, z1), (px, py, z1)], lit(math.sin(am), math.cos(am), 0), extra=flat)
    (rx, ry), (lx, ly) = arc[0], arc[-1]
    sc.poly([(rx, ry, z0), (lx, ly, z0), (lx, ly, z1), (rx, ry, z1)], lit(0, 1, 0), extra=flat)
    sc.poly([(px, py, z1) for px, py in arc], shade(col, 1.13), extra=flat)                      # il coperchio: appena più chiaro, resta una capsula nera
    sc.poly([(px, py, z0) for px, py in arc], shade(col, 0.7), extra=flat)
    sc.text_plane((x, fy + 0.06, 9.8), (1, 0, 0), (0, 0, -1), 'NPN', 3, '#C6CCD6', 700, 'middle')
    plate(sc, [(x - 7.4, y + 3.0), (x + 7.4, y + 3.0), (x + 7.4, y + 8.2), (x - 7.4, y + 8.2)])
    for dx, name in ((-4.5, 'C'), (0, 'B'), (4.5, 'E')):
        sc.text_plane((x + dx, y + 6.6, 0.5), (1, 0, 0), (0, 1, 0), name, 3.6, '#3A4656', 700, 'middle')


def _banco_dopo(sc):
    """Circuiti, lezioni 6-12: da qui ogni lezione riordina il banco col suo circuito.
    Solo per il 3D vero; ogni gruppo si costruisce la prima volta che arriva la sua lezione."""
    blk, grey, lead, ink, cu = '#2B3440', '#8FA0B5', '#9AA3AF', '#3A4656', '#C8752F'
    TP, TM = (46.5, 31, 8), (46.5, 41, 8)                                        # i due poli della pila

    def up(h):
        return f' data-up="{h}"'

    def lesson(n):
        sc.open(f'g{n}', f' class="{H("cl" + str(n))}"', lazy=1)

    def wires(col, *paths, sw=2.8):
        sc.tag('fili')
        for q in paths:
            sc.cable(q, col, sw)
        sc.tag()

    def flow(name, pts, gap=None):
        sc.open(name)
        sc.flow(pts, gap=gap)
        sc.close()

    sc.quiet = True

    # ---- 6 · serie e parallelo: due portalampada e tre modi di collegarli ----------------------------------------
    lesson(6)
    red0 = [TP, (49.5, 32.5, 5.5), (52.5, 35.5, 3.8), (55, 37, 3.4)]
    retA = [(71, 37, 3.4), (72, 41, 3.6), (72, 45.5, 1), (72, 56, 1), (50, 56, 1), (50, 44, 1), (49, 41.5, 5), TM]
    serJ = [(71, 37, 3.4), (74, 37, 5.2), (78, 37, 5.2), (81, 37, 3.4)]
    retB = [(97, 37, 3.4), (98, 41, 3.6), (98, 45.5, 1), (98, 56, 1), (50, 56, 1), (50, 44, 1), (49, 41.5, 5), TM]
    parR = [(55, 37, 3.4), (56, 33, 3.6), (56, 28.5, 1), (58, 26, 1), (79, 26, 1), (81, 28.5, 1), (81, 33, 3.6), (81, 37, 3.4)]
    parB = [(97, 37, 3.4), (96, 41, 3.6), (96, 46, 1), (94, 49, 1), (77, 49, 1), (75, 46.5, 1.2), (73.5, 41.5, 3.6), (71, 37, 3.4)]
    sc.halo(red0)
    wires(RED, red0)
    sc.tag('lampadina')
    holder(sc, 'l6a', 52, 30)
    sc.tag('lampada2')
    holder(sc, 'l6b', 78, 30)
    sc.tag()
    sc.open('w6r')                                                               # una sola, o in parallelo: dalla prima si torna alla pila
    wires(blk, retA)
    sc.close()
    sc.open('w6s')                                                               # in serie: un ponticello dalla prima alla seconda, e si torna dalla seconda
    wires('#F2C200', serJ, sw=2.4)
    wires(blk, retB)
    sc.close()
    sc.open('w6p')                                                               # in parallelo: morsetto con morsetto
    sc.halo(parR, w=2.4)
    wires(RED, parR)
    wires(blk, parB)
    sc.close()
    flow('f61', red0 + [(63, 37, 7)] + retA)
    flow('f6s', red0 + [(63, 37, 7)] + serJ + [(89, 37, 7)] + retB)
    flow('f6p', red0 + parR[1:] + [(89, 37, 7)] + parB[1:] + retA[1:])
    sc.close()

    # ---- 7 · il condensatore: tiene acceso il LED quando la pila non c'è più --------------------------------------
    lesson(7)
    w1 = [TP, (50, 29.5, 6), (53, 25, 5.4), (56, 22.5, 5.2)]
    w2 = [(70, 22.5, 5.2), (73.5, 22.5, 3.6), (76.5, 22.6, 1), (81.5, 23.2, 1), (85.5, 24, 1)]
    w3 = [(85.5, 24, 1), (84.5, 29, 1), (80, 37, 1), (62, 45, 1), (57.5, 50, 1), (56.5, 55.5, 2), (57, 58, 4)]
    w4 = [(84, 58, 0.9), (89, 58, 1), (95, 54, 1), (96.5, 33, 1), (94, 26.5, 1), (90.5, 24, 1)]
    w5 = [(84, 58, 0.9), (84.5, 64, 1), (81, 68, 1), (51, 68, 1), (50, 46, 1), (49, 41.5, 5), TM]
    through = [(60, 58, 4), (72, 58, 4), (80, 58, 4), (82, 58, 8), (84, 58, 4)]
    sc.halo(w1)
    sc.open('k71')
    sc.halo(w2)
    sc.close()
    sc.open('h7')                                                                # finché il condensatore ha tensione, il filo verso il LED resta «vivo»
    sc.halo(w3)
    sc.close()
    wires(RED, w1, w2, w3)
    wires(blk, w4, w5)
    sc.tag('interruttore')
    knife(sc, 'k71', 'k70', 52, 18)
    sc.tag('condensatore')
    capacitor(sc, 88, 24)
    sc.tag('resled')
    sc.line([(57, 58, 4), (60, 58, 4)], lead, 1.8)
    sc.line([(72, 58, 4), (80, 58, 4)], lead, 1.8)
    resistor(sc, 60, 58, 4)
    led(sc, 82, 58, 4, 'led7')
    sc.tag()
    flow('f7', w1 + [(70, 22.5, 5.6)] + w2[1:] + w3[1:] + through + w5)
    flow('f7d', w3 + through + w4 + [(88, 24, 6), (85.5, 24, 1)])
    sc.close()

    # ---- 8 · il diodo e il ponte: la pila si gira, e si vede chi lascia passare ----------------------------------
    lesson(8)
    railA = [(46.5, 31, 8), (50, 30, 4.5), (52, 26.5, 1), (52, 14, 1), (54, 12, 1), (97, 12, 1)]
    railB = [(46.5, 41, 8), (50, 42, 4.5), (52, 45.5, 1), (52, 68, 1), (54, 70, 1), (97, 70, 1)]
    sc.tag('pila')
    battery9v(sc, 6, 26, terms=False)
    sc.open('b8n')
    battery9v(sc, 6, 26, body=False)
    sc.close()
    sc.open('b8f')
    battery9v(sc, 6, 26, body=False, flip=True)
    sc.close()
    sc.tag()
    sc.open('b8n')
    sc.halo(railA)
    sc.close()
    sc.open('b8f')
    sc.halo(railB)
    sc.close()
    wires(grey, railA, railB)
    sc.tag('diodo')                                                              # un diodo solo, in fila con la lampadina
    diode(sc, (62, 14.5, 2.4), (62, 28.5, 2.4))
    diode_mark(sc, (67.6, 21.5), (0, 1))
    sc.tag()
    wires(grey, [(62, 12, 1), (62, 14.5, 2.4)], [(62, 28.5, 2.4), (62, 33.5, 3.2), (62, 37, 3.4)], [(62, 53, 3.4), (62, 57, 3.2), (62, 60, 1), (62, 70, 1)], sw=2.2)
    sc.tag('lampadina')
    holder(sc, 'l8', 55, 34, rot=True)
    sc.tag()
    Nn, Ss, Ww, Ee = (86, 20, 2.4), (86, 62, 2.4), (76, 41, 2.4), (96, 41, 2.4)    # i quattro angoli del rombo
    sc.tag('ponte')
    for a, b in ((Nn, Ee), (Ss, Ee), (Ww, Nn), (Ww, Ss)):
        diode(sc, a, b)
    for q in (Nn, Ss, Ww, Ee):
        sc.sphere(q, 1.5, '#E3E7EC', '#8A929C')
    k = 0.7071                                                                   # i due segni girati di mezzo quarto: visti dal lato solito restano un più e un meno, non una croce storta
    for (px, py), sign in (((100.5, 42.4), '+'), ((73.7, 42.4), '−')):
        gx, gy, h = px - 1.34, py - 1.34, 3.1                                      # il centro del segno, e mezzo lato del cartellino
        plate(sc, [(gx + h, gy), (gx, gy - h), (gx - h, gy), (gx, gy + h)])
        sc.text_plane((px, py, 0.5), (k, -k, 0), (k, k, 0), sign, 5.4, ink, 700, 'middle')
    sc.tag()
    wires(grey, [(86, 12, 1), (86, 16, 1.6), Nn], [(86, 70, 1), (86, 66, 1.6), Ss], sw=2.2)
    sc.tag('resled')
    sc.line([Ee, (93.5, 41, 3.6)], lead, 1.6)
    resistor(sc, 86, 41, 3.6, 7.5, 1.7)
    sc.line([(86, 41, 3.6), (83.4, 41, 3.6)], lead, 1.6)
    led(sc, 81.4, 41, 4, 'led8', glowR=11 * sc.s)
    sc.line([(79.4, 41, 0.8), Ww], lead, 1.6)
    sc.tag()
    lamp = [(62, 12, 1), (62, 14.5, 2.4), (62, 28.5, 2.4), (62, 37, 3.4), (62, 45, 7), (62, 53, 3.4), (62, 60, 1), (62, 70, 1)]
    load = [Ee, (93.5, 41, 3.6), (83.4, 41, 3.6), (81.4, 41, 8), (79.4, 41, 2), Ww]
    back = lambda rail: list(reversed(rail[:5]))
    flow('f8a', railA[:5] + lamp + back(railB))
    flow('f8n', railA[:5] + [(86, 12, 1), Nn] + load + [Ss, (86, 70, 1)] + back(railB))
    flow('f8r', railB[:5] + [(86, 70, 1), Ss] + load + [Nn, (86, 12, 1)] + back(railA))
    sc.close()

    # ---- 9 · il transistor: una corrente piccola ne comanda una grande ------------------------------------------
    lesson(9)
    redL = [TP, (50, 29.5, 5), (52.5, 25, 1.4), (55.5, 19.5, 1.4), (58.6, 17.4, 3.4), (61, 17, 3.4)]
    colW = [(77, 17, 3.4), (79.4, 18.6, 3.4), (81.5, 23, 1), (81.5, 37, 1), (81.5, 42, 1)]
    emiW = [(90.5, 42, 1), (91, 47, 1), (89, 64, 1), (86, 67, 1), (51, 67, 1), (50, 46, 1), (49, 41.5, 5), TM]
    basW = [TP, (50, 32.5, 5), (53, 37, 1), (55, 48, 1), (56.5, 51.5, 2.4), (58, 52, 4)]
    basB = [(77, 52, 4), (79.5, 51.6, 1.4), (84, 48.5, 1), (86, 45.5, 1), (86, 42, 1)]
    sc.halo(redL)
    wires(RED, redL)
    wires('#F2C200', colW)
    wires(blk, emiW)
    sc.tag('lampadina')
    holder(sc, 'l9', 58, 10)
    sc.tag('transistor')
    transistor(sc, 86, 42)
    sc.tag()
    sc.open('bw9')                                                               # il filo che porta corrente alla base: staccato, la base resta a secco
    sc.halo(basW, w=2.0)
    wires(RED, basW, sw=2.0)
    sc.close()
    sc.line([(58, 52, 4), (62, 52, 4)], lead, 1.8)
    sc.line([(74, 52, 4), (77, 52, 4)], lead, 1.8)
    resistor(sc, 62, 52, 4, variants={'r9a': ('#D93A2B', '#D93A2B', '#F08A1D'), 'r9b': ('#F2C200', '#7B4BC2', '#D93A2B')})      # 22 kΩ · 4,7 kΩ
    wires('#E8E3D5', basB, sw=2.0)
    flow('f9c', redL + [(69, 17, 7)] + colW + [(86, 40, 6)] + emiW)
    flow('f9b', basW + [(62, 52, 4), (74, 52, 4)] + basB + [(88.2, 41.4, 3.6)] + emiW, gap=2.6)
    sc.close()

    # ---- 10 · la breadboard: fori già collegati tra loro, e come sbagliare di un foro ---------------------------
    lesson(10)
    X0, PT, RP, RM, zi = 55, 3, 16, 19, 2.6                                       # prima colonna, passo dei fori, i due binari (+ e −), quota delle palline dentro la base
    col = lambda i: X0 + PT * i
    sc.tag('breadboard')
    sc.shadow([(52, 12, 0), (100, 12, 0), (100, 62, 0), (52, 62, 0)], dz=0, grow=1.6, op=0.1, col='#1B2A3A')
    sc.open('bb10')                                                              # la plastica: nella vista «dentro» si fa trasparente
    sc.box(52, 12, 0, 48, 50, 4, '#E9E8E1', top='#F3F2EC')
    sc.close()
    sc.open('st10')                                                              # le mollette di metallo: due binari lunghi, e una striscia ogni cinque fori
    sc.poly([(52.4, 12.4, 0), (99.6, 12.4, 0), (99.6, 61.6, 0), (52.4, 61.6, 0)], '#2A323D', extra=up(0.9), track=False)                # sopra il foglio bianco del banco, sotto le strisce
    sc.grid((X0 + 21, RP, 1.2), 1, 2, 0, 3, 44, 1.7, '#E3E8EE', up=0)
    sc.grid((X0, 32, 1.2), 15, 2, PT, 20, 1.7, 14.4, '#E3E8EE', up=0)
    sc.close()
    sc.grid((X0, RP, 4), 15, 2, PT, 3, 1.2, 1.2, '#2B3440', up=0.04)
    sc.grid((X0, 26, 4), 15, 5, PT, 3, 1.2, 1.2, '#2B3440', up=0.04)
    sc.grid((X0, 46, 4), 15, 5, PT, 3, 1.2, 1.2, '#2B3440', up=0.04)
    sc.line([(53.5, 14.2, 4.15), (98.5, 14.2, 4.15)], '#D93A2B', 1.3, track=False)
    sc.line([(53.5, 20.8, 4.15), (98.5, 20.8, 4.15)], '#2F6FD0', 1.3, track=False)
    sc.poly([(52.6, 40.6, 4), (99.4, 40.6, 4), (99.4, 43.4, 4), (52.6, 43.4, 4)], '#CFCEC6', extra=up(0.04), track=False)
    sc.tag()
    inR = [TP, (50, 29, 7), (53, 21.5, 8), (col(0), RP, 7.2)]
    inB = [TM, (50, 38, 7.5), (53.5, 26, 8.6), (col(1), RM, 7.6)]
    jr = [(col(3), RP, 3.6), (col(3), RP, 7.4), (col(3), 26, 7.4), (col(3), 26, 3.6)]
    jb = [(col(7), 58, 3.6), (col(7), 58, 8), (82, 50, 10.5), (86.5, 31, 10.5), (col(11), RM, 8), (col(11), RM, 3.6)]
    sc.halo(inR, w=2.2)
    wires(RED, inR, sw=2.2)
    wires(blk, inB, sw=2.2)
    wires(RED, jr, sw=1.6)
    wires(blk, jb, sw=1.6)
    sc.tag('fili')
    sc.line([(col(0), RP, 7.2), (col(0), RP, 3.6)], lead, 1.5)
    sc.line([(col(1), RM, 7.6), (col(1), RM, 3.6)], lead, 1.5)
    sc.tag('resled')
    sc.open('ro10')                                                              # la resistenza al posto giusto: dalla fila 3 alla fila 7, dove sta il LED
    sc.line([(col(3), 32, 3.6), (col(3), 32, 7), (col(3) + 2, 32, 7)], lead, 1.5)
    resistor(sc, col(3) + 2, 32, 7, 8, 1.6)
    sc.line([(col(7) - 2, 32, 7), (col(7), 32, 7), (col(7), 32, 3.6)], lead, 1.5)
    sc.close()
    sc.open('re10')                                                              # un foro più in là: arriva alla fila 6, che non tocca nessuno
    sc.line([(col(3), 32, 3.6), (col(3), 32, 7), (col(3) + 1.5, 32, 7)], lead, 1.5)
    resistor(sc, col(3) + 1.5, 32, 7, 6, 1.6)
    sc.line([(col(6) - 1.5, 32, 7), (col(6), 32, 7), (col(6), 32, 3.6)], lead, 1.5)
    sc.close()
    sc.line([(col(7), 38, 3.6), (col(7), 38, 8.4), (col(7), 40.2, 9)], lead, 1.4)       # il LED sta a cavallo della scanalatura
    sc.line([(col(7), 46, 3.6), (col(7), 46, 8.4), (col(7), 43.8, 9)], lead, 1.4)
    led_head(sc, col(7), 42, 9, 'led10')
    sc.tag()
    flow('f10', inR + [(col(0), RP, zi), (col(3), RP, zi)] + jr[1:3] + [(col(3), 26, zi), (col(3), 32, zi), (col(3), 32, 7), (col(7), 32, 7), (col(7), 32, zi), (col(7), 38, zi), (col(7), 38, 8.4), (col(7), 42, 12),
                        (col(7), 46, 8.4), (col(7), 46, zi), (col(7), 58, zi)] + jb[1:-1] + [(col(11), RM, zi), (col(1), RM, zi)] + list(reversed(inB)))
    sc.close()

    # ---- 11 · il magnete e la bobina: qui la pila non c'è ------------------------------------------------------
    lesson(11)
    cx, cy = 78, 40
    sc.tag('bobina')
    sc.shadow([(66, 30, 0), (90, 30, 0), (90, 50, 0), (66, 50, 0)], dz=0, grow=1.5, op=0.1, col='#1B2A3A')
    sc.box(66, 30, 0, 24, 20, 3, '#3A4656')
    sc.cyl((cx, cy, 3), 5.2, 47, 'z', '#DCE6EE', extra=' opacity="0.28"')         # il tubo: ci si vede dentro
    for z in (15.2, 28):                                                          # le due guance del rocchetto
        sc.cyl((cx, cy, z), 8.2, 0.8, 'z', '#2B323C')
    sc.cyl((cx, cy, 16), 6.8, 12, 'z', cu, extra=' opacity="0.6"')                # l'avvolgimento: si intravede il magnete che passa
    for i in range(7):
        sc.cyl((cx, cy, 16.9 + i * 1.7), 6.9, 0.35, 'z', '#9F5A1F', extra=' opacity="0.8"')
    sc.tag()
    sc.open(None, dyn='mag', lift='mz', ease=45)                                  # il magnete: sale e scende seguendo un valore
    sc.tag('magnete')
    sc.cyl((cx, cy, 42), 3.9, 3.6, 'z', '#D93A2B')
    sc.cyl((cx, cy, 38.4), 3.9, 3.6, 'z', '#2F6FD0')
    sc.tag()
    sc.close()
    capoA = [(71.6, 40, 16.6), (68.5, 43, 6), (66.5, 46, 3.2), (63.5, 50, 1), (53, 54.5, 1), (52, 58, 0.9), (54, 60, 0.9)]
    giro = [(54, 60, 0.9), (52, 61, 0.9), (52, 66, 1), (74, 66, 1), (74, 61, 0.9), (72, 60, 0.9)]
    capoB = [(84.4, 40, 27.4), (88, 43, 12), (89, 47, 3.3), (88, 52, 1), (66, 55, 1), (63, 57, 1), (63, 60, 0.9)]
    wires(cu, capoA, giro, capoB, [(58, 60, 0.9), (68, 60, 0.9)], sw=1.2)
    sc.tag('resled')
    led(sc, 56, 60, 4, 'led11a')
    led(sc, 70, 60, 4, 'led11b', col='#2FBF5F', light=('#5BFF8E', '#E6FFEE'))
    sc.tag()
    sc.close()

    # ---- 12 · l'alimentatore: dalla presa alla continua --------------------------------------------------------
    lesson(12)
    iron = '#59616E'
    sc.tag('trasformatore')
    sc.shadow([(3, 28, 0), (44, 28, 0), (44, 44, 0), (3, 44, 0)], dz=0, grow=1.6, op=0.1, col='#1B2A3A')
    sc.box(8, 30, 0, 32, 12, 5, iron)                                             # il nucleo di ferro: due gioghi e due colonne
    sc.box(8, 30, 21, 32, 12, 5, iron)
    sc.box(8, 30, 5, 7, 12, 16, iron)
    sc.box(33, 30, 5, 7, 12, 16, iron)
    sc.cyl((11.5, 36, 6), 8, 14, 'z', '#A85A24')                                  # il primario: tante spire sottili
    for i in range(9):
        sc.cyl((11.5, 36, 6.8 + i * 1.5), 8.1, 0.3, 'z', '#7A3F17')
    sc.cyl((36.5, 36, 6), 7, 14, 'z', '#E09A52')                                  # il secondario: poche spire, più grosse
    for i in range(4):
        sc.cyl((36.5, 36, 7.6 + i * 3.4), 7.15, 0.5, 'z', '#B9722F')
    sc.cable([(6.5, 42.5, 8), (4.5, 48, 3), (1.5, 55, 1), (-2.5, 58.5, -2.5), (-9, 62, -4.2)], '#1B2028', 3.4)       # il cavo di rete esce dal banco
    plate(sc, [(7.8, 49.0), (20.4, 49.0), (20.4, 55.0), (7.8, 55.0)])
    plate(sc, [(28.8, 49.0), (40.4, 49.0), (40.4, 55.0), (28.8, 55.0)])
    sc.text_plane((9, 53, 0.5), (1, 0, 0), (0, 1, 0), '230 V', 4.4, '#C4410F', 700)
    sc.text_plane((30, 53, 0.5), (1, 0, 0), (0, 1, 0), '7,5 V', 4.4, ink, 700)
    sc.tag()
    ac1 = [(42.6, 33, 9), (46, 32.6, 4), (49.5, 32.5, 1), (53.5, 32.5, 1)]
    ac2 = [(42.6, 39, 9), (46, 39.4, 4), (49.5, 39.5, 1), (53.5, 39.5, 1)]
    plus = [(60.5, 32.5, 1), (64, 30.5, 1), (66, 26, 1), (68, 24, 1), (89, 24, 1), (89, 25.6, 1.8), (89, 28, 3.4)]
    minus = [(60.5, 39.5, 1), (64, 41.5, 1), (66, 46, 1), (68, 48, 1), (89, 48, 1), (89, 46.4, 1.8), (89, 44, 3.4)]
    wires(grey, ac1, ac2, sw=2.2)
    sc.halo(plus)
    wires(RED, plus)
    wires(blk, minus)
    sc.tag('ponte')                                                               # il ponte in un pezzo solo: quattro diodi in un blocchetto
    for x, y in ((53.5, 32.5), (53.5, 39.5), (60.5, 32.5), (60.5, 39.5)):
        sc.line([(x, y, 0.8), (x, y, 2.6)], lead, 1.5)
    sc.box(52, 31, 2.6, 10, 10, 6, '#20262E', top='#20262E')
    for x, y, t in ((54.3, 34.6, '~'), (54.3, 40.6, '~'), (59.7, 34.6, '+'), (59.7, 40.6, '−')):
        sc.text_plane((x, y, 8.66), (1, 0, 0), (0, 1, 0), t, 3.2, '#C6CCD6', 700, 'middle')
    sc.tag('lampadina')
    holder(sc, 'l12', 82, 25, glowR=13 * sc.s, rot=True)
    sc.tag()
    sc.open('c12', f' class="{H("k12")}"')                                        # il condensatore arriva per ultimo
    sc.tag('condensatore')
    capacitor(sc, 74, 36, along='y')
    sc.tag()
    wires(RED, [(74, 33.5, 1), (74, 24, 1)], sw=2.0)
    wires(blk, [(74, 38.5, 1), (74, 48, 1)], sw=2.0)
    sc.close()
    # l'oscilloscopio: uno schermo in piedi sul fondo del banco, con la tensione disegnata nel tempo
    X1, X2, Z1, Z2, YS, zero, amp = 50, 100, 3, 42, 8, 21, 13                     # amp: quante unità valgono 10 volt
    trace, white = INK['mat'], '#F4F2EC'
    sc.tag('oscilloscopio')
    for x in (52, 96):
        sc.box(x, 6.2, 0, 2, 2, 3.2, '#3A4656')
    sc.poly([(X1, YS - 0.5, Z1), (X2, YS - 0.5, Z1), (X2, YS - 0.5, Z2), (X1, YS - 0.5, Z2)], '#0E1F18', stroke=trace, sw=1.0, extra=up(0.02), track=False)
    sc.line([(X1 + 2, YS, zero), (X2 - 2, YS, zero)], trace, 1.0, ' opacity="0.55"', track=False)
    for dz in (amp, -amp):
        sc.line([(X1 + 2, YS, zero + dz), (X2 - 2, YS, zero + dz)], trace, 1.0, ' opacity="0.25"', dash='3 3', track=False)
    for txt, dz in (('+10 V', amp), ('0', 0), ('−10 V', -amp)):
        sc.text_plane((X2 - 2.2, YS, zero + dz + 1), (1, 0, 0), (0, 0, -1), txt, 2.4, trace, 600, 'end')

    def curve(fn, n=72):
        return [(X1 + 3 + (X2 - X1 - 6) * i / n, YS, zero + fn(i / n)) for i in range(n + 1)]

    peak, drop = amp * 1.06, amp * 0.14                                           # 7,5 V efficaci hanno un picco di 10,6 V; i due diodi del ponte ne tolgono 1,4
    sine = lambda t: peak * math.sin(4 * math.pi * t)
    humps = lambda t: max(0.0, peak * abs(math.sin(4 * math.pi * t)) - drop)

    def saw(t):                                                                   # il condensatore si ricarica a ogni gobba e tra una e l'altra cala appena: da 9,2 a 8,75 V
        u = ((t - 0.125) / 0.25) % 1
        return max(peak - drop - amp * 0.048 * u, humps(t))
    for name, fn, ghost, cap in (('w1', sine, None, '7,5 V alternati'), ('w2', humps, sine, 'raddrizzata'), ('w3', saw, humps, '9 V continui')):
        sc.open(name)
        if ghost:
            sc.line(curve(ghost), trace, 1.0, ' opacity="0.3"', track=False)
        sc.line(curve(fn), '#FFC918', 2.2, track=False)
        sc.text_plane((X1 + 2.4, YS, Z2 - 4.6), (1, 0, 0), (0, 0, -1), cap, 3.2, white, 600)
        sc.close()
    for name, path in (('pr1', [(55, YS + 0.4, 4), (53, 14, 1.6), (49.5, 24, 1.4), (48.2, 31, 2.4)]), ('pr2', [(70, YS + 0.4, 4), (70, 14, 1.6), (70, 21, 1.4), (70, 23.4, 2)])):
        sc.open(name)                                                             # la sonda: dove sta guardando lo schermo
        sc.cable(path, '#F2C200', 1.2)
        sc.sphere(path[-1], 1.3, '#FFE58A', '#D9A400')
        sc.close()
    sc.tag()
    flow('f12', plus + [(89, 36, 7)] + list(reversed(minus)))
    sc.close()
    sc.quiet = False


# ---------------------------------------------------------------------------
# SCHEDE E PCB: la scheda
# ---------------------------------------------------------------------------
# le piste della faccia di sopra, divise per collegamento: così si possono disegnare a gruppi (in trasparenza, col piano di massa)
# e, nella lezione dello schema, accendere una rete alla volta
T_5V = [[(6, 34), (16, 34)], [(12, 34), (12, 20), (15, 17), (19.7, 17)]]
T_3V3 = [[(24.3, 17), (27, 17), (30, 16), (35.5, 16)], [(35.5, 16), (35.5, 22), (48, 22), (52, 24), (55, 24)], [(50, 32.5), (55, 32.5)]]
T_SIG = ([[(28, 34), (34, 34)], [(62, 39), (62, 50), (66, 50)], [(70, 50), (78.4, 50)], [(61, 10), (61, 21)], [(67, 10), (67, 21)]]
         + [[(73, 23 + i * 2.8), (79, 23 + i * 2.8), (86, 12 + i * 4), (92, 12 + i * 4)] for i in range(6)])
T_GND = [[(22, 17), (22, 22)], [(50, 35.5), (55, 35.5)]]                         # massa: i tratti che servono anche col piano di massa
T_RET = [[(38, 34), (42, 34), (42, 42)], [(6, 42), (44, 42), (48, 46), (48, 60), (86, 60), (86, 50), (81.6, 50)],
         [(30, 46), (30, 42)], [(40.5, 16), (44, 16)]]                           # il ritorno lungo, che il piano di massa rende inutile
T_STUB = [[(81.6, 50), (84.6, 50)], [(50, 35.5), (47, 35.5)]]                    # col piano di massa: due passi di pista e una via
TRACES = T_5V + T_3V3 + T_SIG + T_GND + T_RET
PADS = [(6, 34, 2.2), (6, 42, 2.2), (16, 34, 1.5), (28, 34, 1.5), (34, 34, 1.4), (38, 34, 1.4),
        (19.7, 17, 1.1), (22, 17, 1.1), (24.3, 17, 1.1), (22, 10.8, 2.2), (35.5, 16, 1.6), (40.5, 16, 1.6),
        (66, 50, 1.3), (70, 50, 1.3), (78.4, 50, 1.2), (81.6, 50, 1.2), (61, 10, 1.3), (67, 10, 1.3),
        (50, 32.5, 1), (50, 35.5, 1)] + [(92, 12 + i * 4, 1.5) for i in range(6)]
V_KEEP, V_RET, V_PLANE = [(22, 22)], [(44, 16), (30, 46), (48, 53)], [(84.6, 50), (47, 35.5)]
VIAS = V_KEEP + V_RET
HOLES = [(4.5, 4.5), (95.5, 4.5), (4.5, 65.5), (95.5, 65.5)]
Z = 2.4
# le piazzole del microcontrollore: sette per lato (x, y, larghezza, profondità)
MCU_PADS = ([(56.3 + i * 2.45, y, 1.2, 1.6) for i in range(7) for y in (19.6, 38.8)]
            + [(x, 22.3 + i * 2.45, 1.6, 1.2) for i in range(7) for x in (53.6, 72.8)])
# i piedini che attraversano la scheda (x, y, raggio del foro ramato) e, tra questi, quelli di massa
THT_PINS = ([(6, 34, 1.5), (6, 42, 1.5), (16, 34, 1.0), (28, 34, 1.0), (34, 34, 1.0), (38, 34, 1.0), (35.5, 16, 1.1), (40.5, 16, 1.1)]
            + [(92, 12 + i * 4, 1.0) for i in range(6)])
GND_PINS = {(6, 42), (38, 34), (40.5, 16)}
# la faccia di sotto alla lezione delle vie: due piste di massa che passano sotto quelle di sopra
BOTTOM = [[(22, 22), (22, 26), (24, 28), (29, 28), (31, 30), (31, 44), (30, 46)], [(44, 16), (44, 36), (52, 44), (52, 53), (48, 53)]]
K6 = 5                      # nella vista in trasparenza lo spessore è ingrandito cinque volte, per vedere che cosa attraversa la scheda
LIFT6 = round(Z * (K6 - 1), 2)
COPPER, GOLD, AZZ, GLASS, XTOP, VOID = '#D98A4A', '#E2C068', '#5DB1FF', '#B9A8FF', '#F08A3C', '#0F0B1C'
MASK, MASK_CU = '#15734C', '#2FA36B'
NETS = (('n1', '#FF7A1A', T_5V), ('n2', '#FFC918', T_3V3), ('n3', AZZ, T_GND + T_RET))
# il pannello di produzione: quattro schede in una cornice (origini delle schede; la nostra è la prima)
PANEL = [(0, 0), (105, 0), (0, 75), (105, 75)]

SPOTS['scheda'].update({'via': (44, 16, Z), 'sotto': (31, 40, 0.4), 'tht': (22, 34, Z + 5), 'smt': (68, 50, Z + 1.6), 'piano': (72, 64, 0.4),
                        'schema': (4, -6, 54), 'pannello': (50, -8, Z), 'pasta': (64, 39.6, Z + 0.5)})
# i punti che stanno sulla faccia di sopra salgono con lei nella vista in trasparenza
RIDE = {'scheda': {k: 'top' for k in ('quarzo', 'connettore', 'smd', 'scheda', 'morsetto', 'resled', 'regcap', 'mcu', 'via', 'tht', 'smt', 'pasta')}}
# inquadrature diverse da quella di sempre (da, a; in più l'angolo da cui guardare)
FITS = {'scheda': {'xray': dict(lo=(-12, 0, -1.8), hi=(100, 70, 15.6 + LIFT6)),
                   'schema': dict(lo=(-15, -7, 0), hi=(115, 70, 50), az=24, pol=62),
                   'panel': dict(lo=(-11, -11, 0), hi=(216, 156, 12))}}
# il banco dei Circuiti: i pezzi nuovi delle lezioni 6-12, il magnete che porta con sé il suo punto, le due lezioni più alte
SPOTS['banco'].update({'lampada2': (89, 37, 22.3), 'condensatore': (88, 24, 18), 'diodo': (62, 15.6, 3.2), 'ponte': (86, 62, 4), 'transistor': (86, 39.4, 12.4),
                       'breadboard': (98.5, 60.5, 4.2), 'bobina': (88.5, 48.5, 3.2), 'magnete': (78, 40, 46), 'trasformatore': (24, 36, 26.5), 'oscilloscopio': (82, 8, 43)})
RIDE['banco'] = {'magnete': 'mag'}
FITS['banco'] = {'bobina': dict(lo=(0, 4, -5), hi=(104, 80, 52)), 'alim': dict(lo=(-9, 4, -5), hi=(104, 80, 44))}
# la casa: col dispersore fuori dall'angolo; con le due stanze accanto; e ciascuna delle due da vicino
FITS['casa'] = {'terra': dict(lo=(-5, -5, -4), hi=(84, 86, 58)), 'casa9': dict(lo=(-5, -5, -4), hi=(150, 150, 58)),
                'bagno': dict(lo=(-5, 72, -4), hi=(72, 150, 58)), 'cucina': dict(lo=(72, -5, -4), hi=(150, 72, 58))}



def smd(sc, x, y, col, w=3.2, d=2.4, h=1.1):
    sc.box(x - w / 2 - 0.8, y - d / 2, Z, 0.8, d, h, STEEL)
    sc.box(x - w / 2, y - d / 2, Z, w, d, h, col)
    sc.box(x + w / 2, y - d / 2, Z, 0.8, d, h, STEEL)


def scheda(sc):
    mini = sc.mini
    rec = getattr(sc, 'rec', False)
    world_cad(sc, 0, dims=not mini)
    sc.open('g0')
    sc.line([(0, 0, 0), (100, 0, 0), (100, 70, 0), (0, 70, 0), (0, 0, 0)], '#E9DDFF', 1.3, dash='5 5', cap='butt')
    sc.close()

    def hole3(name):
        """Un gruppo che un valore accende o spegne solo nel 3D vero; nell'SVG è un gruppo qualunque."""
        sc.open(name if rec else None)

    def dyn(name, **kw):
        """Un gruppo che il 3D vero sposta da solo."""
        if rec:
            sc.open(None, dyn=name, **kw)
        else:
            sc.open(None)

    def up(h):
        return f' data-up="{h}"'

    def top(fill, extra='', o=(0, 0)):
        """Il fondo della faccia di sopra: sta appena sopra il laminato e sempre sotto piste e piazzole."""
        sc.poly([(o[0], o[1], Z), (o[0] + 100, o[1], Z), (o[0] + 100, o[1] + 70, Z), (o[0], o[1] + 70, Z)], fill, extra=extra + up(0.02))

    def tracks(lst, col, o=(0, 0), z=Z):
        for t in lst:
            sc.line([(x + o[0], y + o[1], z) for x, y in t], col, 0.58 * sc.s + 0.9, cap='round', track=False)

    def rings(lst, col, o=(0, 0)):
        for x, y in lst:
            sc.disc((x + o[0], y + o[1], Z), 1.3, col, n=12)
            sc.disc((x + o[0], y + o[1], Z), 0.55, '#1B2430', n=8)

    def pads(col, o=(0, 0), chip=True):
        for x, y, r in PADS:
            sc.disc((x + o[0], y + o[1], Z), r, col, n=14)
        if chip:
            for x, y, w, d in MCU_PADS:
                sc.poly([(x + o[0], y + o[1], Z), (x + o[0] + w, y + o[1], Z), (x + o[0] + w, y + o[1] + d, Z), (x + o[0], y + o[1] + d, Z)], col, track=False)

    def copper_art(tr, pad, via_ring, o=(0, 0), chip=True):
        tracks(TRACES, tr, o)
        pads(pad, o, chip)
        rings(VIAS, via_ring, o)

    def holes(ring_col, o=(0, 0)):
        for x, y in HOLES:
            sc.disc((x + o[0], y + o[1], Z), 2.6, ring_col, n=16)
            sc.disc((x + o[0], y + o[1], Z), 1.6, '#150F22', n=14)

    # l'ombra resta a terra
    grp(sc, 1)
    sc.shadow([(0, 0, 0), (100, 0, 0), (100, 70, 0), (0, 70, 0)], dz=0, grow=2.6, op=0.2, col='#05030B')
    sc.close()

    # --- il corpo della scheda: nella vista in trasparenza diventa di vetro e si allunga ------------------------
    dyn('slab', grow='xk')
    grp(sc, 1)   # 1 · il laminato
    hole3('lam')
    sc.tag('scheda')
    sc.box(0, 0, 0, 100, 70, Z, '#B79C5E', top='#C7AE72', front='#A88F54', side='#8F7945')
    sc.tag()
    sc.close()
    sc.close()
    if rec:
        sc.quiet = True
        ink = INK['cad']
        sc.open('gls')                                                           # il vetro, col suo spigolo
        sc.box(0, 0, 0, 100, 70, Z, GLASS, top=GLASS, extra=' opacity="0.14"')
        for zz in (0, Z):
            sc.line([(0, 0, zz), (100, 0, zz), (100, 70, zz), (0, 70, zz), (0, 0, zz)], ink, 1.0, ' opacity="0.75"', track=False)
        for x, y in ((0, 0), (100, 0), (100, 70), (0, 70)):
            sc.line([(x, y, 0), (x, y, Z)], ink, 1.0, ' opacity="0.75"', track=False)
        for x, y in HOLES:                                                       # i fori di fissaggio
            sc.cyl((x, y, 0), 1.6, Z, 'z', '#150F22')
        sc.close()
        sc.tag('via')                                                            # le vie: colonnine di rame da una faccia all'altra
        for name, lst in (('xv', V_KEEP), ('v6', V_RET), ('v8', V_PLANE)):
            sc.open(name)
            for x, y in lst:
                sc.cyl((x, y, 0), 0.8, Z, 'z', GOLD)
            sc.close()
        sc.tag('tht')
        sc.open('tb')                                                            # i fori ramati dei pezzi a foro passante, col piedino dentro
        for x, y, r in THT_PINS:
            sc.cyl((x, y, 0), r, Z, 'z', GOLD)
        sc.close()
        sc.tag()
        sc.quiet = False
    sc.close()

    # --- la faccia di sotto: si vede solo attraverso il vetro ------------------------------------------------------
    if rec:
        sc.quiet = True
        sc.open('bx')
        for x, y in V_KEEP:
            sc.disc((x, y, 0), 1.3, AZZ, extra=up(0.3))
        sc.close()
        sc.open('bt')                                                            # sotto i pezzi a foro passante: piazzola e saldatura
        sc.tag('tht')
        for x, y, r in THT_PINS:
            sc.disc((x, y, 0), r + 1.0, AZZ, extra=up(0.3))
            sc.disc((x, y, 0), r + 0.45, '#D5DAE1', extra=up(0.42))
        sc.tag()
        sc.close()
        sc.open('b6')                                                            # alla lezione delle vie: due piste
        sc.tag('sotto')
        tracks(BOTTOM, AZZ, z=0.3)
        for x, y in V_RET:
            sc.disc((x, y, 0), 1.3, AZZ, extra=up(0.3))
        sc.tag()
        sc.close()
        sc.open('b8')                                                            # col piano di massa: una distesa di rame, con un anello vuoto attorno a ciò che non è massa
        sc.tag('piano')
        sc.poly([(1.2, 1.2, 0), (98.8, 1.2, 0), (98.8, 68.8, 0), (1.2, 68.8, 0)], '#2F7AD2', extra=up(0.06), track=False)
        for x, y, r in THT_PINS:
            if (x, y) not in GND_PINS:
                sc.disc((x, y, 0), r + 2.1, VOID, extra=up(0.16))
        for x, y in HOLES:
            sc.disc((x, y, 0), 3.4, VOID, extra=up(0.16))
        for x, y in V_PLANE:
            sc.disc((x, y, 0), 1.3, AZZ, extra=up(0.3))
        sc.tag()
        sc.close()
        sc.quiet = False

    # --- tutto quello che sta sulla faccia di sopra: nella vista in trasparenza sale insieme -----------------------
    dyn('top', lift='xl')
    sc.tag('scheda')
    sc.open('c1', f' class="{H("cl1")}"')   # 1 · il foglio di rame
    top(sc.lin('#F0AB6E', '#B5652B'))
    sc.line([(8, 6, Z), (60, 6, Z)], '#F8CDA8', 1.2, ' opacity="0.7"', track=False)
    sc.close()
    sc.open('c2', f' class="{H("cl2")}"')   # 2 · piste e piazzole: rame inciso sulla vetroresina
    top('#D9C68F')
    copper_art('#C9793A', COPPER, COPPER)
    holes(COPPER)
    sc.close()
    sc.open('c3', f' class="{H("cl3")}"')   # 3 · solder mask e serigrafia
    top(MASK)
    copper_art(MASK_CU, GOLD, GOLD)
    holes(GOLD)
    if not mini:
        for sgm in ([(54, 20), (74, 20), (74, 40), (54, 40), (54, 20)], [(0.5, 29), (10.5, 29), (10.5, 47), (0.5, 47), (0.5, 29)]):
            sc.line([(x, y, Z) for x, y in sgm], '#F2F5F3', 0.9, track=False)
        sc.ring((38, 16, Z), 5.2, '#F2F5F3', 0.9)
        for txt, x, y in [('J1', 2, 27.5), ('R1', 19, 30.4), ('D1', 33, 30), ('U1', 14, 12), ('C1', 43, 12), ('U2', 76, 44), ('J2', 86, 8),
                          ('Y1', 69.4, 11.4), ('R2', 65.6, 55.6), ('D2', 77.6, 55.6), ('C2', 43.6, 37.4)]:
            sc.text_plane((x, y, Z), (1, 0, 0), (0, 1, 0), txt, 3.6, '#F2F5F3', 600, extra=' aria-hidden="true"')
    sc.close()
    sc.tag()
    if rec:
        sc.quiet = True
        sc.open('xt')                                                            # in trasparenza: il rame di sopra da solo, arancio
        sc.tag('scheda')
        tracks(T_5V + T_3V3 + T_SIG + T_GND, XTOP)
        pads(GOLD)
        rings(V_KEEP, GOLD)
        holes(GOLD)
        sc.open('xg')                                                            # senza piano di massa: il ritorno lungo e le sue vie
        tracks(T_RET, XTOP)
        rings(V_RET, GOLD)
        sc.close()
        sc.open('xs')                                                            # col piano: due passi e giù in una via
        tracks(T_STUB, XTOP)
        rings(V_PLANE, GOLD)
        sc.close()
        sc.tag()
        sc.close()
        sc.quiet = False

    # componenti, da dietro in avanti; dentro ogni lezione, divisi tra quelli a foro passante (th) e quelli a montaggio superficiale (sm)
    grp(sc, 5)   # regolatore
    hole3('sm')
    sc.tag('regcap')
    sc.box(20.2, 9.6, Z, 3.6, 2.4, 0.5, STEEL)
    sc.box(18.5, 12, Z, 7, 3.6, 1.8, '#20262E')
    for px in (19.7, 22, 24.3):
        sc.box(px - 0.6, 15.6, Z, 1.2, 2, 0.5, STEEL)
    sc.tag()
    sc.close()
    sc.close()
    grp(sc, 4)   # morsetto, fili di alimentazione e resistenza
    hole3('th')
    sc.tag('morsetto')
    hole3('wr')                                                                  # i fili: in fabbrica non ci sono ancora
    sc.open('p4'); sc.halo([(-12, 34, 6.5), (1, 34, 6.5)]); sc.close()
    sc.cable([(-12, 34, 6.5), (1, 34, 6.5)], RED, 2.6)
    sc.cable([(-12, 42, 6.5), (1, 42, 6.5)], '#10151C', 2.6)
    sc.close()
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
    sc.close()
    grp(sc, 5)   # quarzo, condensatore elettrolitico
    hole3('sm')
    sc.tag('quarzo')
    sc.box(60, 8.2, Z, 8, 3.6, 2.4, STEEL)
    sc.tag()
    sc.close()
    hole3('th')
    sc.tag('regcap')
    sc.cyl((38, 16, Z), 4.2, 9, 'z', '#2B3A4D', cap='#D5DAE1')
    sc.line([(35.4, 16, Z + 9), (40.6, 16, Z + 9)], '#8A929C', 0.9, track=False)
    sc.line([(38, 13.4, Z + 9), (38, 18.6, Z + 9)], '#8A929C', 0.9, track=False)
    sc.tag()
    sc.close()
    sc.close()
    grp(sc, 4)   # LED a foro passante
    hole3('th')
    sc.tag('resled')
    led(sc, 36, 34, Z + 4, 'p4', glowR=13 * sc.s)
    sc.tag()
    sc.close()
    sc.close()
    grp(sc, 5)   # condensatore ceramico, microcontrollore, connettore, resistenza e LED comandato dal chip
    hole3('sm')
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
    sc.close()
    hole3('th')
    sc.tag('connettore')
    sc.box(90.4, 10, Z, 3.2, 24, 2.5, '#20262E')
    for i in range(6):
        sc.box(91.6, 11.6 + i * 4, Z + 2.5, 0.8, 0.8, 5.5, GOLD)
    sc.tag()
    sc.close()
    hole3('sm')
    sc.tag('smd')
    smd(sc, 68, 50, '#20262E')
    sc.box(78.8, 48.9, Z, 2.4, 2.2, 1.2, '#F5F0D8')
    sc.open(None, f' class="{H("bk")}"')
    sc.glow((80, 50, Z + 1), 9 * sc.s, '#FFB020', extra=f' opacity="{H("p5")}"', inner=0.85)
    sc.box(78.8, 48.9, Z, 2.4, 2.2, 1.2, '#FFD27A', extra=f' opacity="{H("p5")}"')
    sc.close()
    sc.tag()
    sc.close()
    sc.close()

    zf = Z + 0.2
    loop4 = [(-12, 34, 6.5), (1, 34, 6.5), (6, 34, zf), (16, 34, zf), (16, 34, Z + 2.6), (28, 34, Z + 2.6), (28, 34, zf), (34, 34, zf), (34, 34, Z + 4.5), (38, 34, Z + 4.5), (38, 34, zf)]
    loop5 = [(12, 34, zf), (12, 20, zf), (15, 17, zf), (27, 17, zf), (30, 16, zf), (35.5, 16, zf), (35.5, 22, zf), (48, 22, zf), (52, 24, zf), (55, 24, zf), (64, 30, Z + 1.8), (62, 39, zf), (62, 50, zf)]
    if not mini:
        sc.open('f4' if rec else 'p4')                                           # la corrente del primo LED: torna dal ritorno lungo
        sc.flow(loop4 + [(42, 34, zf), (42, 42, zf), (6, 42, zf), (1, 42, 6.5), (-12, 42, 6.5)], sw=2.4)
        sc.close()
        sc.open('f5' if rec else 'p5')                                           # quella del chip e del suo LED
        sc.flow(loop5 + [(86, 50, zf), (86, 60, zf), (48, 60, zf), (48, 46, zf), (44, 42, zf)], sw=2.4)
        sc.close()
    if rec:
        sc.quiet = True
        sc.open('pa')                                                            # la pasta saldante sulle piazzole dei pezzi a montaggio superficiale
        sc.tag('pasta')
        paste = '#8D949F'
        for x, y, w, d in MCU_PADS:
            sc.box(x, y, Z + 0.04, w, d, 0.75, paste)
        for x in (19.7, 22, 24.3):
            sc.box(x - 0.6, 15.6, Z + 0.04, 1.2, 2, 0.75, paste)
        sc.box(20.2, 9.6, Z + 0.04, 3.6, 2.4, 0.75, paste)
        for x, y, w, d in ((61, 10, 1.8, 2.4), (67, 10, 1.8, 2.4), (50, 32.5, 1.6, 1.2), (50, 35.5, 1.6, 1.2), (66, 50, 1.1, 2), (70, 50, 1.1, 2), (78.4, 50, 1.1, 1.8), (81.6, 50, 1.1, 1.8)):
            sc.box(x - w / 2, y - d / 2, Z + 0.04, w, d, 0.75, paste)
        sc.tag()
        sc.close()
        for name, col, paths in NETS:                                            # lezione dello schema: una rete alla volta si accende sul rame
            sc.open(name)
            for t in paths:
                sc.halo([(x, y, Z + 0.3) for x, y in t], col, 1.4)
            sc.close()
        sc.quiet = False
    sc.close()
    if mini or not rec:
        return

    # --- da qui in poi, solo per il 3D vero ---------------------------------------------------------------------
    sc.quiet = True
    L, zt, zb = LIFT6, Z * K6 + 0.2, 0.55
    sc.open('p6')                                                                # in trasparenza: la massa del regolatore scende in una via, passa sotto e risale
    sc.flow([(22, 17, zt), (22, 22, zt)] + [(x, y, zb) for x, y in BOTTOM[0]] + [(30, 46, zt), (30, 42, zt)])
    sc.close()
    lifted = lambda pts: [(x, y, z + L) for x, y, z in pts]
    sc.open('q4')                                                                # col piano di massa: il ritorno scende nel piedino del LED e torna dritto al morsetto
    sc.flow(lifted(loop4) + [(38, 34, zb), (32, 40, zb), (6, 42, zb), (6, 42, zt), (1, 42, 6.5 + L), (-12, 42, 6.5 + L)])
    sc.close()
    sc.open('q5')
    sc.flow(lifted(loop5) + [(81.6, 50, zt), (84.6, 50, zt), (84.6, 50, zb), (6, 42, zb)])
    sc.close()
    _schema(sc)
    _pannello(sc, top, copper_art, holes)
    sc.open(None, lazy='det')                                                    # i modelli da isolare: il motore li costruisce la prima volta che servono
    _pezzo_via(sc)
    _pezzo_tht(sc)
    _pezzo_smt(sc)
    _pezzo_sotto(sc, 'sotto', False)
    _pezzo_sotto(sc, 'piano', True)
    _pezzo_pasta(sc)
    sc.close()
    sc.quiet = False


# ---------------------------------------------------------------------------
# Schede e PCB, lezioni 6-10: quello che c'è solo nel 3D vero
# ---------------------------------------------------------------------------
def _schema(sc):
    """Lo schema elettrico della scheda, su un foglio in piedi dietro di lei (parete y = -6).
    Coordinate del foglio: u verso destra (0..126), w verso l'alto (0..46)."""
    ink, white = INK['cad'], '#F4F2EC'

    def P3(u, w):
        return (u - 13, -6, w + 1.5)

    def wire(*pts, col=ink, sw=2.0):
        sc.line([P3(u, w) for u, w in pts], col, sw, track=False)

    def loop(pts, col=white, sw=2.0):
        wire(*(list(pts) + [pts[0]]), col=col, sw=sw)

    def dot(u, w, r=0.95, col=ink):
        sc.sphere(P3(u, w), r, col, col)

    def txt(u, w, s, size=4.4, col=white, anchor='start', weight=600):
        sc.text_plane(P3(u, w), (1, 0, 0), (0, 0, -1), s, size, col, weight, anchor)

    def diode(u, w):
        """Un LED che punta in giù, con la punta in (u, w)."""
        sc.poly([P3(u - 2.8, w + 5), P3(u + 2.8, w + 5), P3(u, w)], white, track=False)
        wire((u - 2.8, w), (u + 2.8, w), col=white, sw=2.2)
        for d in (0, 2.3):
            wire((u + 4, w + 3.6 - d), (u + 6.6, w + 5.4 - d), col=white, sw=1.3)

    def cap(u, w):
        """Le due armature di un condensatore, attorno a (u, w)."""
        for dw in (1.4, -1.4):
            wire((u - 3, w + dw), (u + 3, w + dw), col=white, sw=2.4)

    sc.open('g9', f' class="{H("cl9")}"', lazy=1)                             # si costruisce quando arriva la lezione
    sc.tag('schema')
    sc.poly([(-15, -7, 0), (115, -7, 0), (115, -7, 49.5), (-15, -7, 49.5)], '#17112B', stroke=ink, sw=1.0, extra=' data-up="0.02"', track=False)
    # i due capi dell'alimentazione e le due linee che attraversano tutto il foglio
    dot(6, 40, 1.4, white); dot(6, 5, 1.4, white)
    txt(1.4, 21, 'J1')
    txt(9, 42.6, '+5 V', 4.0, ink); txt(9, 7.4, 'GND', 4.0, ink)
    wire((6, 40), (30, 40))
    wire((6, 5), (118, 5))
    # R1 e D1: la prima luce
    wire((18, 40), (18, 35)); loop([(16, 35), (20, 35), (20, 27), (16, 27)]); wire((18, 27), (18, 22.5)); diode(18, 17.5); wire((18, 17.5), (18, 5))
    txt(22, 29.4, 'R1'); txt(21.6, 11, 'D1')
    # U1, il regolatore, coi due condensatori sulla linea dei 3,3 V
    loop([(30, 45), (44, 45), (44, 35), (30, 35)]); txt(37, 38.4, 'U1', anchor='middle'); wire((37, 35), (37, 5))
    wire((44, 40), (80, 40)); txt(46.4, 42.6, '3,3 V', 4.0, ink)
    for u, name in ((51, 'C1'), (61, 'C2')):
        wire((u, 40), (u, 25.4)); cap(u, 24); wire((u, 22.6), (u, 5)); txt(u + 1.8, 15.4, name)
    txt(54.6, 26.4, '+', 3.6, ink)                                              # C1 è elettrolitico: ha un verso
    # J2, il connettore: sei fili verso il chip
    loop([(69, 33.5), (72, 33.5), (72, 14.5), (69, 14.5)]); txt(66.6, 35.2, 'J2')
    for i in range(6):
        wire((72, 16.5 + 3 * i), (80, 16.5 + 3 * i))
    # U2, il microcontrollore, col quarzo e la seconda luce
    loop([(80, 44), (98, 44), (98, 12), (80, 12)]); txt(89, 26.6, 'U2', 5.2, anchor='middle'); wire((89, 12), (89, 5))
    wire((98, 38), (101, 38)); loop([(101, 40), (109, 40), (109, 36), (101, 36)]); wire((109, 38), (118, 38), (118, 31.5)); diode(118, 26.5); wire((118, 26.5), (118, 5))
    txt(102.6, 41.8, 'R2'); txt(108.6, 28, 'D2')
    wire((98, 24), (105, 24), (105, 22.6)); wire((98, 16), (105, 16), (105, 17.4))
    wire((102.6, 22.6), (107.4, 22.6), col=white, sw=2.2); wire((102.6, 17.4), (107.4, 17.4), col=white, sw=2.2)
    loop([(103.2, 21.4), (106.8, 21.4), (106.8, 18.6), (103.2, 18.6)], sw=1.6)
    txt(108.8, 18.4, 'Y1')
    for u, w in ((18, 40), (51, 40), (61, 40), (18, 5), (37, 5), (51, 5), (61, 5), (89, 5)):
        dot(u, w)
    # lo stesso collegamento che si accende sul rame si accende qui
    nets = ([[(6, 40), (30, 40)], [(18, 40), (18, 35)]],
            [[(44, 40), (80, 40)], [(51, 40), (51, 25.4)], [(61, 40), (61, 25.4)]],
            [[(6, 5), (118, 5)], [(18, 17.5), (18, 5)], [(37, 35), (37, 5)], [(51, 22.6), (51, 5)], [(61, 22.6), (61, 5)], [(89, 12), (89, 5)], [(118, 26.5), (118, 5)]])
    for (name, col, _), paths in zip(NETS, nets):
        sc.open(name)
        for t in paths:
            sc.halo([P3(u, w) for u, w in t], col, 1.6)
        sc.close()
    sc.tag()
    sc.close()


def _pannello(sc, top, copper_art, holes):
    """Lezione della produzione: quattro schede uguali in una cornice, unite da ponticelli. La nostra è la prima; le altre tre nascono qui."""
    dark = '#0B0816'
    flat = ' data-up="0.05"'

    def blocks(o):
        """I pezzi più grossi, a blocchi: bastano a dire che la scheda è montata."""
        ox, oy = o
        sc.box(ox + 1, oy + 30, Z, 9, 16, 7.5, '#2E7D5B')
        sc.box(ox + 55, oy + 21, Z, 18, 18, 1.6, '#20262E', top='#2B323C')
        sc.box(ox + 90.4, oy + 10, Z, 3.2, 24, 2.5, '#20262E', top='#2B323C')
        sc.box(ox + 18.5, oy + 12, Z, 7, 3.6, 1.8, '#20262E', top='#2B323C')
        sc.box(ox + 60, oy + 8.2, Z, 8, 3.6, 2.4, STEEL)
        sc.cyl((ox + 38, oy + 16, Z), 4.2, 9, 'z', '#2B3A4D', cap='#D5DAE1')
        sc.cyl((ox + 18, oy + 34, Z + 2.6), 1.9, 8, 'x', '#D9B77E')
        sc.cyl((ox + 36, oy + 34, Z + 3), 3, 6, 'z', '#E53935')
        sc.sphere((ox + 36, oy + 34, Z + 9), 3, shade('#E53935', 1.6), shade('#E53935', 0.75))

    def board(o):
        sc.box(o[0], o[1], 0, 100, 70, Z, '#B79C5E', top='#C7AE72')
        top(MASK, o=o)
        copper_art(MASK_CU, GOLD, GOLD, o=o)
        holes(GOLD, o=o)

    sc.open('g10', f' class="{H("cl10")}"', lazy=1)
    sc.tag('pannello', detail=2)
    for x, y, w, d in ((-11, -11, 227, 6), (-11, 150, 227, 6), (-11, -5, 6, 155), (210, -5, 6, 155)):          # la cornice
        sc.box(x, y, 0, w, d, Z, MASK, top=MASK)
    for sx in (-5, 100, 205):                                                                                  # i ponticelli, coi loro forellini
        for ty in (18, 52, 93, 127):
            sc.box(sx, ty, 0, 5, 4, Z, MASK, top=MASK)
            for k in (1.5, 3.5):
                sc.disc((sx + k, ty + 2, Z), 0.5, dark, extra=flat)
    for sy in (-5, 70, 145):
        for tx in (22, 74, 127, 179):
            sc.box(tx, sy, 0, 4, 5, Z, MASK, top=MASK)
            for k in (1.5, 3.5):
                sc.disc((tx + 2, sy + k, Z), 0.5, dark, extra=flat)
    for x, y in ((14, -8), (202, -8), (14, 153)):                                                              # i fiducial: bollini di rame scoperto
        sc.disc((x, y, Z), 2.5, '#0E5136', extra=flat)
        sc.disc((x, y, Z), 1.3, GOLD, extra=' data-up="0.12"')
    for x, y in ((-8, -8), (213, -8), (-8, 153), (213, 153)):                                                  # i fori per le spine della macchina
        sc.disc((x, y, Z), 1.9, dark, extra=flat)
    sc.text_plane((150, 154.4, Z), (1, 0, 0), (0, 1, 0), 'LearnOnVolt · rev. A', 3.4, '#F2F5F3', 600)
    for o in PANEL[1:]:
        board(o)
    sc.open('sb', f' class="{H("cl4")}"')                                      # i pezzi arrivano dall'alto, come quelli della nostra scheda
    for o in PANEL[1:]:
        blocks(o)
    sc.close()
    sc.tag('pannello', detail=1)                 # la nostra in versione semplice: compare solo quando il pannello resta da solo
    board(PANEL[0])
    sc.open('sb', f' class="{H("cl4")}"')
    blocks(PANEL[0])
    sc.close()
    sc.tag()
    sc.close()


def _glass(sc, x, y, w, d, h, z0=0.0):
    """Un pezzetto di scheda ingrandito e di vetro, per guardarci dentro, con la vernice sopra e sotto."""
    ink = INK['cad']
    sc.box(x, y, z0, w, d, h, GLASS, top=GLASS, extra=' opacity="0.16"')
    for z in (z0, z0 + h):
        sc.line([(x, y, z), (x + w, y, z), (x + w, y + d, z), (x, y + d, z), (x, y, z)], ink, 1.0, ' opacity="0.8"', track=False)
    for a, b in ((x, y), (x + w, y), (x + w, y + d), (x, y + d)):
        sc.line([(a, b, z0), (a, b, z0 + h)], ink, 1.0, ' opacity="0.8"', track=False)
    for z in (z0 + h, z0 - 0.5):
        sc.box(x, y, z, w, d, 0.5, MASK, top=MASK, extra=' opacity="0.4"')


def _pezzo_via(sc):
    """La via da vicino: la colonnina di rame che unisce la pista di sopra a quella di sotto."""
    sc.tag('via', detail=True)
    h, z0, white = 14, 2, '#F4F2EC'
    _glass(sc, 32, 25, 36, 20, h, z0)
    sc.cyl((50, 35, z0), 3.0, h, 'z', COPPER)                                    # la parete ramata del foro
    sc.cyl((50, 35, z0 - 0.7), 1.7, h + 1.4, 'z', '#1A1326')                     # il foro
    for z in (z0 + h, z0 - 0.5):                                                 # i due anelli
        sc.cyl((50, 35, z), 4.8, 0.5, 'z', COPPER)
    sc.box(32, 33.6, z0 + h, 13.6, 2.8, 0.5, COPPER)                             # la pista di sopra arriva da sinistra
    sc.box(48.6, 39.4, z0 - 0.5, 2.8, 5.6, 0.5, COPPER)                          # quella di sotto riparte verso chi guarda
    sc.text_plane((33, 45.15, z0 + h - 1.3), (1, 0, 0), (0, 0, -1), 'pista di sopra', 2.3, white, 600)
    sc.text_plane((53, 45.15, z0 + 1.6), (1, 0, 0), (0, 0, -1), 'pista di sotto', 2.3, white, 600)
    sc.text_plane((33, 45.15, z0 + 6.2), (1, 0, 0), (0, 0, -1), 'vetroresina', 2.3, INK['cad'], 500)
    sc.tag()


def _pezzo_tht(sc):
    """Il montaggio a foro passante da vicino: una resistenza coi piedini che attraversano la scheda e la saldatura sotto."""
    sc.tag('tht', detail=True)
    h, z0, silver, lead, white = 8, 5, '#D5DAE1', '#9AA3AF', '#F4F2EC'
    zt = z0 + h
    _glass(sc, 28, 26, 44, 18, h, z0)
    for x in (36, 64):
        sc.cyl((x, 35, z0), 2.3, h, 'z', COPPER)                                 # il foro ramato
        for z in (zt, z0 - 0.5):
            sc.cyl((x, 35, z), 3.8, 0.5, 'z', COPPER)                            # le due piazzole
        sc.cyl((x, 35, z0 - 3.2), 0.9, h + 9.4, 'z', lead)                       # il piedino: da sotto la scheda fin su al corpo
        sc.cyl((x, 35, z0 - 1.5), 2.7, 1.0, 'z', silver)                         # lo stagno sotto, a cono
        sc.cyl((x, 35, z0 - 2.3), 1.7, 0.8, 'z', silver)
        sc.cyl((x, 35, zt + 0.5), 1.7, 0.5, 'z', silver)                         # e un filo di stagno sopra
    sc.cyl((36, 35, zt + 6.2), 0.9, 28, 'x', lead)
    sc.sphere((36, 35, zt + 6.2), 0.9, lead, lead); sc.sphere((64, 35, zt + 6.2), 0.9, lead, lead)
    resistor(sc, 41, 35, zt + 6.2, 18, 3.4)
    sc.box(28, 33.9, zt, 4.4, 2.2, 0.5, COPPER)                                  # due piste arrivano alle piazzole
    sc.box(67.6, 33.9, zt, 4.4, 2.2, 0.5, COPPER)
    sc.text_plane((40.5, 44.15, z0 + 3.2), (1, 0, 0), (0, 0, -1), 'foro ramato', 2.3, white, 600)
    sc.text_plane((41.2, 44.15, z0 - 3.4), (1, 0, 0), (0, 0, -1), 'saldatura', 2.3, white, 600)
    sc.tag()


def _pezzo_smt(sc):
    """Il montaggio superficiale da vicino: una resistenza appoggiata su due piazzole, saldata dallo stesso lato."""
    sc.tag('smt', detail=True)
    h, z0, silver, white = 8, 2, '#D5DAE1', '#F4F2EC'
    zt = z0 + h
    _glass(sc, 30, 26, 40, 18, h, z0)
    for x in (38, 54.5):                                                         # le due piazzole
        sc.box(x, 30.6, zt, 7.5, 8.8, 0.5, COPPER)
    sc.box(30, 33.9, zt, 8, 2.2, 0.5, COPPER)                                    # le piste che ci arrivano
    sc.box(62, 33.9, zt, 8, 2.2, 0.5, COPPER)
    sc.box(42, 31.4, zt + 0.5, 3, 7.2, 3.6, silver)                              # i due terminali metallici
    sc.box(55, 31.4, zt + 0.5, 3, 7.2, 3.6, silver)
    sc.box(45, 31.4, zt + 0.5, 10, 7.2, 3.6, '#20262E', top='#2B323C')           # il corpo
    sc.text_plane((46.4, 36.8, zt + 4.12), (1, 0, 0), (0, 1, 0), '331', 4.4, white, 700)
    for x in (39.2, 58):                                                         # lo stagno: un raccordo ai lati dei terminali
        sc.box(x, 32.2, zt + 0.5, 2.8, 5.6, 1.5, '#EEF1F4')
    sc.text_plane((33.5, 44.15, z0 + 3.2), (1, 0, 0), (0, 0, -1), 'niente fori: sotto è libero', 2.3, white, 600)
    sc.tag()


def _pezzo_sotto(sc, tag, plane):
    """La scheda rovesciata, per guardarne la faccia di sotto: piste (o piano di massa), anelli delle vie, piedini saldati."""
    sc.tag(tag, detail=True)
    M = lambda y: 70 - y                         # rovesciata attorno al lato lungo: la y si specchia

    def up(h):
        return f' data-up="{h}"'
    sc.box(0, 0, 0, 100, 70, Z, '#B79C5E', top='#C7AE72')
    sc.poly([(0, 0, Z), (100, 0, Z), (100, 70, Z), (0, 70, Z)], MASK, extra=up(0.04), track=False)
    if plane:                                    # il rame del piano sotto la vernice: verde più chiaro, con l'anello vuoto attorno a ciò che non è massa
        sc.poly([(2, 2, Z), (98, 2, Z), (98, 68, Z), (2, 68, Z)], '#2BAA6C', extra=up(0.1), track=False)
        for x, y, r in THT_PINS:
            if (x, y) not in GND_PINS:
                sc.disc((x, M(y), Z), r + 2.4, MASK, extra=up(0.16))
        for x, y in HOLES:
            sc.disc((x, M(y), Z), 4.2, MASK, extra=up(0.16))
        vias = V_KEEP + V_PLANE
    else:
        for t in BOTTOM:
            sc.line([(x, M(y), Z) for x, y in t], MASK_CU, 0.58 * sc.s + 0.9, track=False)
        vias = V_KEEP + V_RET
    for x, y in vias:
        sc.disc((x, M(y), Z), 1.3, GOLD, extra=up(0.24))
        sc.disc((x, M(y), Z), 0.55, '#1B2430', extra=up(0.3))
    for x, y in HOLES:
        sc.disc((x, M(y), Z), 2.6, GOLD, extra=up(0.24))
        sc.disc((x, M(y), Z), 1.6, '#150F22', extra=up(0.3))
    for x, y, r in THT_PINS:                     # ogni piedino: piazzola, stagno, punta tagliata
        sc.disc((x, M(y), Z), r + 1.0, GOLD, extra=up(0.24))
        sc.cyl((x, M(y), Z), r + 0.5, 0.5, 'z', '#D5DAE1')
        sc.cyl((x, M(y), Z + 0.5), r * 0.45 + 0.25, 0.9, 'z', '#9AA3AF')
    sc.tag()


def _pezzo_pasta(sc):
    """La saldatura a rifusione in tre momenti: pasta sulle piazzole, pezzo posato, stagno fuso."""
    sc.tag('pasta', detail=True)
    silver, paste = '#D5DAE1', '#8D949F'
    for n, x0 in enumerate((22, 43, 64)):
        sc.box(x0, 28, 0, 15, 12, 2, '#B79C5E', top='#C7AE72')
        sc.poly([(x0, 28, 2), (x0 + 15, 28, 2), (x0 + 15, 40, 2), (x0, 40, 2)], MASK, extra=' data-up="0.04"', track=False)
        for px in (x0 + 2.2, x0 + 8.8):                                          # le due piazzole
            sc.box(px, 30.5, 2.05, 4, 7, 0.3, GOLD)
        if n < 2:
            for px in (x0 + 2.5, x0 + 9.1):                                      # la pasta: un mattoncino grigio e opaco per piazzola
                sc.box(px, 30.9, 2.35, 3.4, 6.2, 0.7, paste)
        if n >= 1:
            zc = 3.05 if n == 1 else 2.4                                         # il pezzo: prima appoggiato sulla pasta, poi sceso sulle piazzole
            sc.box(x0 + 3.9, 31.4, zc, 1.6, 5.2, 2.2, silver)
            sc.box(x0 + 9.5, 31.4, zc, 1.6, 5.2, 2.2, silver)
            sc.box(x0 + 5.5, 31.4, zc, 4, 5.2, 2.2, '#20262E', top='#2B323C')
        if n == 2:
            for px in (x0 + 2.5, x0 + 11.1):                                     # lo stagno fuso: lucido, raccolto contro i terminali
                sc.box(px, 31.8, 2.35, 1.4, 4.4, 1.0, '#EEF1F4')
        sc.text_plane((x0 + 7.5, 45, 0.05), (1, 0, 0), (0, 1, 0), ('1 · pasta', '2 · pezzo', '3 · forno')[n], 2.8, '#F4F2EC', 600, 'middle')
    sc.tag()
