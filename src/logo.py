"""Logo e icona di LearnOnVolt: un tester tascabile il cui display dice «On», in volt.
Tutto disegnato a forme, senza caratteri: l'icona non dipende da nessun font."""
import math, sys

INK = '#17231B'           # cifre del display, come nei misuratori dell'app
SEG = {'a': (5, 0, 12, 5), 'b': (17, 3, 5, 14), 'c': (17, 19, 5, 14), 'd': (5, 31, 12, 5),
       'e': (0, 19, 5, 14), 'f': (0, 3, 5, 14), 'g': (5, 15.5, 12, 5)}
GLYPH = {'O': 'abcdef', 'n': 'ceg'}


def digit(ch, x, y, s, ghost=0.07, col=INK):
    out = [f'<g transform="translate({x} {y}) scale({s}) skewX(-5) translate(3 0)" fill="{col}">']
    for k, (rx, ry, w, h) in SEG.items():
        op = 1 if k in GLYPH[ch] else ghost
        out.append(f'<rect x="{rx}" y="{ry}" width="{w}" height="{h}" rx="1.8" opacity="{op}"></rect>')
    out.append('</g>')
    return ''.join(out)


def vee(x, y, w, h, sw, col=INK):
    """La V dell'unità di misura: due aste a punta, come in un senza grazie condensato."""
    return (f'<polyline points="{x},{y} {x + w / 2},{y + h} {x + w},{y}" fill="none" stroke="{col}" stroke-width="{sw}" '
            f'stroke-linejoin="miter" stroke-miterlimit="6" stroke-linecap="butt"></polyline>')


def lcd(x, y, w, h, r, uid):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="url(#{uid}lcd)"></rect>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="url(#{uid}lsh)"></rect>'
            f'<rect x="{x + 1.5}" y="{y + 1.5}" width="{w - 3}" height="{h - 3}" rx="{r - 1.5}" fill="none" stroke="#000000" stroke-opacity=".35" stroke-width="3"></rect>')


def defs(uid):
    return (f'<defs>'
            f'<linearGradient id="{uid}y" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFDD55"></stop><stop offset=".55" stop-color="#FFC918"></stop><stop offset="1" stop-color="#F2B200"></stop></linearGradient>'
            f'<linearGradient id="{uid}f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#30343B"></stop><stop offset="1" stop-color="#16181C"></stop></linearGradient>'
            f'<linearGradient id="{uid}lcd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#B9C5B2"></stop><stop offset="1" stop-color="#D2DDCB"></stop></linearGradient>'
            f'<linearGradient id="{uid}lsh" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000000" stop-opacity=".28"></stop><stop offset=".16" stop-color="#000000" stop-opacity="0"></stop></linearGradient>'
            f'<linearGradient id="{uid}k" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3B4048"></stop><stop offset="1" stop-color="#1E2126"></stop></linearGradient>'
            f'</defs>')


def face(uid, x=104, y=104, w=816, h=816, r=168):
    return (f'<rect x="{x}" y="{y + 16}" width="{w}" height="{h}" rx="{r}" fill="#000000" opacity=".28"></rect>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="url(#{uid}f)"></rect>'
            f'<rect x="{x + 3}" y="{y + 3}" width="{w - 6}" height="{h - 6}" rx="{r - 3}" fill="none" stroke="#FFFFFF" stroke-opacity=".10" stroke-width="6"></rect>')


def reading(x, y, s):
    """«On» a sette segmenti e la V dell'unità, allineata in basso come nei display dell'app. Rende il disegno e la sua larghezza."""
    dw = 22 * s
    o = digit('O', x, y, s) + digit('n', x + dw + 6.5 * s, y, s)
    vx = x + 2 * dw + 6.5 * s + 8.5 * s
    vh, vw = 18.5 * s, 13.5 * s
    return o + vee(vx, y + 36 * s - vh, vw, vh, 3.9 * s), vx + vw


def rocker(uid, x, y, w, h):
    """Il bilanciere dell'app, premuto su I: è lui che fa dire «On» al display."""
    hw = w / 2 - 26
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="62" fill="#0B0C0F"></rect>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="62" fill="none" stroke="#FFFFFF" stroke-opacity=".07" stroke-width="5"></rect>'
            f'<rect x="{x + 20}" y="{y + 20}" width="{hw}" height="{h - 40}" rx="44" fill="#262A30"></rect>'
            f'<rect x="{x + w / 2 + 6}" y="{y + 26}" width="{hw}" height="{h - 40}" rx="44" fill="#B07F00"></rect>'
            f'<rect x="{x + w / 2 + 6}" y="{y + 20}" width="{hw}" height="{h - 44}" rx="44" fill="url(#{uid}y)"></rect>'
            f'<circle cx="{x + 20 + hw / 2}" cy="{y + h / 2}" r="39" fill="none" stroke="#7B8089" stroke-width="19"></circle>'
            f'<line x1="{x + w / 2 + 6 + hw / 2}" y1="{y + h / 2 - 48}" x2="{x + w / 2 + 6 + hw / 2}" y2="{y + h / 2 + 44}" stroke="#1A1300" stroke-width="26" stroke-linecap="round"></line>')


def meter(uid):
    """Il frontale: display e bilanciere, dentro un quadrato di 816 di lato con l'angolo in (104, 104)."""
    s = 6.7
    r, right = reading(0, 0, s)
    return (face(uid) + lcd(180, 176, 664, 344, 54, uid)
            + f'<g transform="translate({512 - right / 2 - 4:.1f} {348 - 18 * s:.1f})">{r}</g>'
            + rocker(uid, 250, 604, 524, 222))


def icon(kind='square', uid='i'):
    """square: quadrato pieno, per iOS. round: angoli arrotondati e trasparenti. maskable: frontale ridotto nella zona sicura di Android."""
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" role="img" aria-label="LearnOnVolt">', defs(uid)]
    if kind == 'round':
        p.append(f'<clipPath id="{uid}c"><rect width="1024" height="1024" rx="230"></rect></clipPath><g clip-path="url(#{uid}c)">')
    p.append(f'<rect width="1024" height="1024" fill="url(#{uid}y)"></rect>')
    if kind == 'maskable':
        p.append(f'<g transform="translate(512 512) scale(.8) translate(-512 -512)">{meter(uid)}</g>')
    else:
        p.append(meter(uid))
    if kind == 'round':
        p.append('</g>')
    p.append('</svg>')
    return ''.join(p)


if __name__ == '__main__':
    for k in ('square', 'round', 'maskable'):
        open(f'logo/icon-{k}.svg', 'w').write(icon(k))
    print('ok')
