"""Prova l'app vera in Chrome: apptest.py nome LxA 'percorso|selettore selettore …' …
Ogni voce apre l'app (con i progressi dati, se ci sono) e fa i tocchi in fila; scatta una foto dopo ogni tocco oppure solo alla fine (con FINE)."""
import asyncio, json, subprocess, sys, time, os
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); G = HERE + '/'
APP = os.environ.get('LOV_APP', os.path.join(HERE, '..')); PORT = 8765

async def main(name, size, specs, store=None, every=True, scale=1):
    w, h = map(int, size.split('x'))
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--directory', APP, '--bind', '127.0.0.1'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.8)
    shots, log = [], []
    try:
        async with async_playwright() as p:
            b = await (p.webkit.launch() if os.environ.get('LOV_BROWSER') == 'webkit' else p.chromium.launch(**({'executable_path': '/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {})))
            for si, spec in enumerate(specs):
                path, _, acts = spec.partition('|')
                ctx = await b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=scale, has_touch=True, is_mobile=True)
                pg = await ctx.new_page()
                errs = []
                pg.on('console', lambda m: m.type == 'error' and errs.append(m.text[:200]))
                pg.on('pageerror', lambda e: errs.append('ERRORE ' + str(e)[:300]))
                if store is not None:
                    await pg.add_init_script("try { if (!sessionStorage.getItem('seeded')) { localStorage.setItem('learnonvolt-v1', %s); sessionStorage.setItem('seeded', '1'); } } catch (e) {}" % json.dumps(json.dumps(store)))
                await pg.goto(f'http://127.0.0.1:{PORT}/{path}'); await pg.wait_for_timeout(700)
                async def snap(tag):
                    f = f'{G}appshots/{name}_{si}_{tag}.png'; await pg.screenshot(path=f); shots.append(f)
                steps = [a for a in acts.split(' ; ') if a.strip()] if acts else []
                if every or not steps: await snap('00')
                for ti, a in enumerate(steps, 1):
                    a = a.strip()
                    try:
                        if a.startswith('WAIT'): await pg.wait_for_timeout(int(a[4:] or 500))
                        elif a.startswith('GOTO '): await pg.goto(f'http://127.0.0.1:{PORT}/{a[5:]}'); await pg.wait_for_timeout(500)
                        elif a == 'BACK': await pg.go_back(); await pg.wait_for_timeout(400)
                        elif a.startswith('DRAG '):
                            x0, y0, dx, dy = map(float, a[5:].split(','))
                            await pg.mouse.move(x0, y0); await pg.mouse.down()
                            for k in range(1, 9): await pg.mouse.move(x0 + dx * k / 8, y0 + dy * k / 8); await pg.wait_for_timeout(16)
                            await pg.mouse.up(); await pg.wait_for_timeout(700)
                        elif a.startswith('EDGE '):
                            o, ex, ey = a[5:].split(','); ex = float(ex); ey = float(ey)
                            pt = await pg.evaluate("(q) => LOV3D.project(q[0], q[1], 0)", [13 + (ex + 0.5) * 20, 12 + ey * 20] if o == 'h' else [13 + ex * 20, 12 + (ey + 0.5) * 20])
                            await pg.mouse.click(pt['x'], pt['y']); await pg.wait_for_timeout(450)
                        elif a.startswith('TAP '):
                            x0, y0 = map(float, a[4:].split(',')); await pg.mouse.click(x0, y0); await pg.wait_for_timeout(900)
                        else: await pg.locator(a).first.click(timeout=4000); await pg.wait_for_timeout(950)
                    except Exception as e:
                        log.append(f'{spec[:40]} passo {ti} FALLITO: {a} ({type(e).__name__})'); break
                    if every: await snap(f'{ti:02d}')
                if not every and steps: await snap('fine')
                info = await pg.evaluate("""() => { const app = document.getElementById('app'); const s = app.querySelector('.screen');
                    const out = []; if (s) s.querySelectorAll('*').forEach(e => { if (e.closest('svg') || e.closest('.scroll')) return; const cs = getComputedStyle(e);
                      if (cs.overflow !== 'visible' && (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1) && e !== s.firstElementChild) out.push((e.tagName + ' ' + (e.textContent || '').trim().slice(0, 28))); });
                    const sh = s && s.querySelector('section.glass'); const cut = [];
                    if (sh) { const b = sh.getBoundingClientRect(); sh.querySelectorAll('*').forEach(e => { const q = e.getBoundingClientRect(); if (q.width && (q.bottom > b.bottom + 0.5 || q.right > b.right + 0.5 || q.left < b.left - 0.5)) cut.push(e.tagName + ' ' + (e.textContent || '').trim().slice(0, 24)); }); }
                    return { v3: window.LOV3D && LOV3D.debug ? (d => d && { az: Math.round(d.az * 57.3), pol: Math.round(d.pol * 57.3), calls: d.calls, tris: d.tris })(LOV3D.debug()) : null, hash: location.hash, title: document.title, k: getComputedStyle(app).getPropertyValue('--k'), tr: app.style.transform, h: app.style.height, over: out.slice(0, 5), cut: cut.slice(0, 5),
                      store: localStorage.getItem('learnonvolt-v1') }; }""")
                log.append(f'{spec[:60]} -> {info} {"ERRORI " + str(errs[:4]) if errs else "senza errori"}')
                await ctx.close()
            await b.close()
    finally:
        srv.terminate()
    from PIL import Image
    if shots:
        ims = [Image.open(s).convert('RGB') for s in shots]
        per = 5 if w < 500 else 2
        for r in range(0, len(ims), per):
            row = ims[r:r + per]
            W = sum(i.width for i in row) + 12 * (len(row) - 1); H = max(i.height for i in row)
            sheet = Image.new('RGB', (W, H), '#777777'); x = 0
            for im in row: sheet.paste(im, (x, 0)); x += im.width + 12
            f = f'{G}appshots/foglio_{name}_{r // per}.png'; sheet.save(f); print('foglio', f, sheet.size)
    print('\n'.join(log))

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    store = None; every = True; scale = 1
    for a in sys.argv[1:]:
        if a.startswith('--store='): store = json.loads(a[8:])
        if a == '--fine': every = False
        if a.startswith('--scale='): scale = float(a[8:])
    os.makedirs(G + 'appshots', exist_ok=True)
    asyncio.run(main(args[0], args[1], args[2:], store, every, scale))
