"""Marchio LearnOnVolt: la scritta (Learn + «On» sul display + Volt) e i fogli di presentazione."""
import asyncio, sys, base64
import logo as L

import os
HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, 'fonts', 'node_modules', '@fontsource') + '/'   # i pacchetti da cui copiare i caratteri, se ci sono
FONTS = os.environ.get('LOV_FONTS', os.path.join(HERE, '..', 'fonts'))    # i .woff2 dell'app, per le immagini
FACES = [('Barlow', 'barlow', w) for w in (400, 500, 600, 700)] + [('Barlow Semi Condensed', 'barlow-semi-condensed', w) for w in (500, 600, 700)]
FH = "'Barlow Semi Condensed', sans-serif"
FB = "'Barlow', sans-serif"


def font_css(url=lambda pkg, w: f'file://{os.path.abspath(FONTS)}/{pkg}-{w}.woff2'):
    return ''.join(f"@font-face{{font-family:'{fam}';font-style:normal;font-weight:{w};font-display:swap;src:url({url(pkg, w)}) format('woff2')}}" for fam, pkg, w in FACES)


def seg_digit(ch, h, ghost=0.08):
    """Una cifra a sette segmenti alta h (in em o px, con l'unità dentro h)."""
    rects = ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{hh}" rx="1.8" opacity="{1 if k in L.GLYPH[ch] else ghost}"></rect>' for k, (x, y, w, hh) in L.SEG.items())
    return (f'<svg viewBox="0 0 26 36" aria-hidden="true" style="height:{h};width:auto;flex:none;display:block">'
            f'<g fill="{L.INK}" transform="skewX(-5) translate(3 0)">{rects}</g></svg>')


def wordmark(tag='span', style='', color='#F4F2EC'):
    """La scritta: va dentro un elemento col corpo già deciso; tutto è in em. Il nome intero resta leggibile dai lettori di schermo."""
    chip = ('<span aria-hidden="true" style="display:inline-flex;align-items:center;gap:.05em;height:.92em;box-sizing:border-box;padding:0 .13em 0 .11em;margin:0 .1em 0 .11em;'
            'border-radius:.17em;background:linear-gradient(180deg,#B9C5B2,#D2DDCB);box-shadow:inset 0 .05em .09em rgba(0,0,0,.42);vertical-align:-.11em">'
            + seg_digit('O', '.62em') + seg_digit('n', '.62em') + '</span>')
    return (f'<{tag} aria-label="LearnOnVolt" style="font-family:{FH};font-weight:700;letter-spacing:-.005em;white-space:nowrap;color:{color};{style}">'
            f'<span aria-hidden="true">Learn</span>{chip}<span aria-hidden="true">Volt</span></{tag}>')


def sheet_body():
    """Il foglio di presentazione del logo, 1600 x 1000, senza la testata della pagina."""
    ic = L.icon('round', 'a')
    small = ''.join(f'<div style="width:{s}px;height:{s}px;flex:none">{L.icon("round", "s%d" % s)}</div>' for s in (120, 76, 60, 40))
    lab = f'margin:0 0 18px;font:600 24px/28px {FB};color:#5A5F68'
    return f"""<div style="width:1600px;height:1000px;display:grid;grid-template-columns:repeat(2, minmax(0, 1fr));font-family:{FB}">
<div style="background:radial-gradient(120% 90% at 50% 40%,#17604F 0%,#0D362C 55%,#081F19 100%);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:54px">
<div style="width:420px;height:420px;filter:drop-shadow(0 26px 30px rgba(0,0,0,.45))">{ic}</div>
<div style="font-size:112px;line-height:1">{wordmark()}</div>
<p style="margin:0;font:500 30px/36px {FB};color:#C6C8CC">Impara l’elettricità in tre laboratori 3D</p>
</div>
<div style="background:#F3F1EA;display:flex;flex-direction:column;justify-content:center;gap:64px;padding:0 90px">
<div><p style="{lab}">Sulla schermata del telefono</p>
<div style="display:flex;align-items:flex-end;gap:34px;padding:34px 38px;border-radius:28px;background:linear-gradient(160deg,#274B6E,#16283C)">{small}</div></div>
<div><p style="{lab}">Su fondo chiaro</p>
<div style="font-size:92px;line-height:1">{wordmark(color='#16181C')}</div></div>
<div><p style="margin:0 0 12px;font:600 24px/28px {FB};color:#5A5F68">L’idea</p>
<p style="margin:0;font:400 28px/38px {FB};color:#23262C;max-width:600px">Un tester tascabile: l’interruttore è su I e il display dice «On», in volt. Sono gli stessi comandi che usi dentro l’app.</p></div>
</div></div>"""


def sheet_html():
    return f'<!doctype html><html lang="it"><head><meta charset="utf-8"><style>{font_css()}body{{margin:0}}</style></head><body>{sheet_body()}</body></html>'


async def shoot(html, path, w, h, scale=1, omit_bg=False, jpeg=None):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(**({'executable_path': '/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}))
        pg = await b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=scale)
        import tempfile
        tmp = os.path.join(tempfile.mkdtemp(prefix='lov-'), 'pagina.html'); open(tmp, 'w').write(html)
        await pg.goto('file://' + tmp); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(300)
        kw = dict(type='jpeg', quality=jpeg) if jpeg else dict(omit_background=omit_bg)
        await pg.screenshot(path=path, **kw); await b.close()


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'logo'), exist_ok=True)
    asyncio.run(shoot(sheet_html(), os.path.join(HERE, 'logo', 'foglio-logo.png'), 1600, 1000))
    print('foglio fatto')
