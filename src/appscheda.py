"""La sezione PCB del banco, dal vivo: si sceglie, si dispone, si traccia, si fabbrica, si accende. LOV_BROWSER=webkit per l'altro motore.
python3 appscheda.py [LxH …]"""
import asyncio, json, os, subprocess, sys, time
from playwright.async_api import async_playwright
APP = os.environ.get('LOV_APP', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); PORT = int(os.environ.get('LOV_PORT', 8831)); bad = []; SLOW = float(os.environ.get('LOV_SLOW', 1))
def ok(c, m):
    print(('ok   ' if c else 'NO   ') + m, flush=True)
    if not c: bad.append(m)
BOX = """() => { const app = document.getElementById('app'), sh = document.querySelector('section.glass'), say = document.querySelector('.say'); const S = sh.getBoundingClientRect(), k = app.getBoundingClientRect().width / app.offsetWidth;
  const vis = e => { const q = e.getBoundingClientRect(); return q.width > 0 && q.height > 0; }; const btn = [...sh.querySelectorAll('button, input')].filter(vis);
  const scr = e => e.closest('.scroll'); const out = btn.filter(e => !scr(e)).filter(e => { const q = e.getBoundingClientRect(); return q.bottom > S.bottom + 0.6 || q.right > S.right + 0.6 || q.left < S.left - 0.6; }).map(e => e.textContent.trim().slice(0, 20));
  const small = btn.filter(e => { const q = e.getBoundingClientRect(); return q.height / k < 35.5 || q.width / k < 43; }).map(e => e.textContent.trim().slice(0, 20) + ' ' + Math.round(e.getBoundingClientRect().width / k) + 'x' + Math.round(e.getBoundingClientRect().height / k));
  const cut = [...sh.querySelectorAll('button')].filter(vis).filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.trim().slice(0, 24));
  const acts = [...sh.querySelectorAll('.say > div:last-child > button')], p = sh.querySelector('.say > p'), slice = sh.querySelector('.fetta'), low = [p, slice, sh.querySelector('.scelte')].filter(Boolean).map(e => e.getBoundingClientRect().bottom), top = acts.length ? acts[0].getBoundingClientRect().top : 1e9;
  return { title: (sh.querySelector('h2') || {}).textContent, text: p ? p.textContent : '', acts: acts.map(e => e.textContent), over: low.some(b => b > top + 1.5), out, small, cut, sw: sh.scrollHeight - sh.clientHeight, mode: app.getAttribute('data-mode') }; }"""
class Page:
    def __init__(s, pg, w): s.pg, s.w, s.errs = pg, w, []
    async def look(s): return await s.pg.evaluate(BOX)
    async def st(s): return await s.pg.evaluate("() => { const P = LOV.__pcb, S = P.S, L = S && Pcb.links(S.D); return { phase: P.state.phase, n: S && S.n, tracks: S && S.D.tracks.length, miss: L && L.missing.length, err: S && Pcb.errors(S.D).length, clash: S && Pcb.clash(S.D), out: S && S.D.parts.filter(p => !Pcb.inside(S.D, p)).length, sel: P.state.sel, pin: P.state.pin, track: P.state.track, note: P.state.note, parts: S && S.D.parts.map(p => p.ref), W: S && S.D.W, H: S && S.D.H, at: P.at, on: P.on, made: S && S.made === P.sign() }; }")
    async def tap(s, name): await s.pg.locator('section.glass').get_by_role('button', name=name, exact=True).or_(s.pg.locator('section.glass button', has=s.pg.get_by_text(name, exact=True))).first.click(timeout=20000); await s.pg.wait_for_timeout(int(350 * SLOW))
    async def where(s, kind, x):
        return await s.pg.evaluate("""([c, x]) => { const P = LOV.__pcb, D = P.S.D, K = PcbScene.K; let u; if (c === 'xy') u = x; else { const [r, i] = x.split('.'), p = D.parts.find(q => q.ref === r); if (c === 'pad') { const z = Pcb.pads(p)[+i]; u = [z.x, z.y]; } else { const b = Pcb.box(p); u = [(b[0] + b[2]) / 2, (b[1] + b[3]) / 2]; } } return LOV3D.project((D.W - u[0]) * K, u[1] * K, 0); }""", [kind, x])
    async def pad(s, x): q = await s.where('pad', x); await s.pg.mouse.click(q['x'], q['y']); await s.pg.wait_for_timeout(int(350 * SLOW))
    async def at(s, x, y): q = await s.where('xy', [x, y]); await s.pg.mouse.click(q['x'], q['y']); await s.pg.wait_for_timeout(int(350 * SLOW))
    async def drag(s, a, b, n=12):
        m = s.pg.mouse; await m.move(a['x'], a['y']); await m.down()
        for k in range(1, n + 1): await m.move(a['x'] + (b['x'] - a['x']) * k / n, a['y'] + (b['y'] - a['y']) * k / n); await s.pg.wait_for_timeout(16)
        await s.pg.wait_for_timeout(60); await m.up(); await s.pg.wait_for_timeout(int(400 * SLOW))
async def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--directory', APP, '--bind', '127.0.0.1'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(0.8)
    sizes = [tuple(map(int, a.split('x'))) for a in sys.argv[1:]] or [(390, 844), (360, 640), (820, 1180), (1180, 820)]
    try:
        async with async_playwright() as p:
            b = await (p.webkit.launch() if os.environ.get('LOV_BROWSER') == 'webkit' else p.chromium.launch(executable_path='/usr/bin/google-chrome'))
            async def page(w, h, store=None):
                ctx = await b.new_context(viewport={'width': w, 'height': h}, has_touch=True, is_mobile=w < 700)
                if os.environ.get('LOV_FULL'): await ctx.add_init_script('window.__lovFull = true;')      # la resa piena anche senza scheda grafica: più lenta
                if store: await ctx.add_init_script("try { if (!sessionStorage.getItem('s')) { %s sessionStorage.setItem('s', '1'); } } catch (e) {}" % ''.join(f'localStorage.setItem({json.dumps(k)}, {json.dumps(v)});' for k, v in store.items()))
                pg = await ctx.new_page(); P = Page(pg, w)
                pg.on('console', lambda m: m.type == 'error' and P.errs.append(m.text[:200])); pg.on('pageerror', lambda e: P.errs.append('ERRORE ' + str(e)[:300]))
                await pg.goto(f'http://127.0.0.1:{PORT}/#/banco/pcb'); await pg.wait_for_timeout(int(1300 * SLOW)); return ctx, P
            def fits(q, m): ok(not q['over'] and not q['out'] and not q['small'] and not q['cut'] and q['sw'] <= 1, f"{m}: «{q['title']}», tutto dentro il foglio {[k for k in ('over', 'out', 'small', 'cut') if q[k]] and {k: q[k] for k in ('over', 'out', 'small', 'cut', 'sw')} or ''}")
            for w, h in sizes:
                T = f'{w}x{h}'; ctx, P = await page(w, h); pg = P.pg
                # ---------------- scegliere: ogni circuito mostra la sua scheda, accesa
                names = await pg.evaluate("() => [...document.querySelectorAll('.kits button')].map(e => e.querySelector('span span').textContent)")
                ok(len(names) == 10 and names[0] == 'Il circuito sul banco' and names[1] == 'Una scheda vuota', f'{T}: dieci punti di partenza'); fits(await P.look(), T)
                if (w, h) == sizes[0]:
                    for n in names[2:]:
                        await pg.locator('.kits button', has=pg.get_by_text(n, exact=True)).click(); await pg.wait_for_timeout(int(900 * SLOW))
                        q = await pg.evaluate("() => { const P = LOV.__pcb, k = P.kits[P.state.pick], d = LOV3D.debug(); return { n: k.D.parts.length, miss: k.L.missing.length, err: Pcb.errors(k.D).length, tris: d.tris, live: !!P.C, burnt: Object.values(P.C.B.st).some(s => s.burnt), short: P.C.B.warn.short }; }")
                        ok(q['n'] >= 4 and not q['miss'] and not q['err'] and q['tris'] > 3000 and q['live'] and not q['burnt'] and not q['short'] and not P.errs, f'{T}: anteprima di «{n}» {q} {P.errs}')
                # ---------------- disporre
                await pg.locator('.kits button', has=pg.get_by_text('Un LED con l’interruttore', exact=True)).click(); await pg.wait_for_timeout(300); await P.tap('Comincia'); s = await P.st(); q = await P.look()
                ok(s['phase'] == 'pezzi' and s['parts'] == ['J1', 'SW1', 'R1', 'D1'] and s['miss'] == 3 and s['tracks'] == 0, f'{T}: quattro pezzi disposti, tre collegamenti da fare'); fits(q, T)
                await pg.locator('header button').click(); await pg.wait_for_timeout(500); s2 = await P.st(); ok(s2['W'] > s['W'] and s2['H'] > s['H'] and not s2['out'], f"{T}: la scheda si allarga da {s['W']}x{s['H']} a {s2['W']}x{s2['H']}")
                a = await P.where('pezzo', 'R1'); old = await pg.evaluate("() => { const p = LOV.__pcb.S.D.parts.find(q => q.ref === 'R1'); return [p.x, p.y, p.r]; }"); z = await P.where('xy', [s2['W'] / 2, s2['H'] - 3]); await P.drag(a, z)
                new = await pg.evaluate("() => { const p = LOV.__pcb.S.D.parts.find(q => q.ref === 'R1'); return [p.x, p.y, p.r]; }"); s = await P.st(); ok(new != old and s['clash'] == 0 and s['out'] == 0 and s['sel'] and not P.errs, f'{T}: trascinata R1 da {old} a {new}, senza pestare gli altri'); fits(await P.look(), T)
                await P.tap('Gira'); r2 = await pg.evaluate("() => { const p = LOV.__pcb.S.D.parts.find(q => q.ref === 'R1'); return [p.x, p.y, p.r]; }"); s = await P.st(); ok(r2[2] != new[2] and s['clash'] == 0 and s['out'] == 0, f'{T}: girata {r2}')
                await P.tap('Fatto'); await P.tap('Annulla'); await P.tap('Annulla'); r3 = await pg.evaluate("() => { const p = LOV.__pcb.S.D.parts.find(q => q.ref === 'R1'); return [p.x, p.y, p.r]; }"); ok(r3 == old, f'{T}: annullati i due passi {r3}')
                await P.tap('Disponi tu'); s = await P.st(); ok(s['clash'] == 0 and s['out'] == 0 and s['miss'] == 3, f'{T}: disposizione nuova, in ordine')
                # un dito sul vuoto gira la vista, non sposta i pezzi
                v0 = await pg.evaluate("() => LOV3D.debug().az"); st = await pg.evaluate("() => { const r = document.querySelector('.stage3d').getBoundingClientRect(); return { x: r.left + 14, y: r.top + r.height * 0.9, x2: r.left + 120, y2: r.top + r.height * 0.9 }; }"); await P.drag({'x': st['x'], 'y': st['y']}, {'x': st['x2'], 'y': st['y2']}); v1 = await pg.evaluate("() => LOV3D.debug().az"); ok(abs(v1 - v0) > 0.2, f'{T}: trascinando il vuoto si gira la vista')
                await pg.evaluate("() => LOV3D.view(90, 32)")
                # ---------------- tracciare
                await P.tap('Piste'); s = await P.st(); q = await P.look(); ok(s['phase'] == 'piste' and q['title'] == 'Mancano 3 collegamenti', f"{T}: {q['title']}"); fits(q, T)
                await P.pad('R1.0'); q = await P.look(); ok(q['title'] == 'R1, piedino 1' and 'Va unita a' in q['text'] and 'SW1' in q['text'], f"{T}: {q['title']}: {q['text']}"); fits(q, T)
                await P.pad('D1.0'); s = await P.st(); ok(s['note'] and 'cortocircuito' in s['note'] and s['tracks'] == 0, f"{T}: due collegamenti diversi non si uniscono: {s['note']}")
                await P.pad('R1.1'); s = await P.st(); ok(s['tracks'] == 1 and s['miss'] == 2 and s['err'] == 0 and not s['pin'], f"{T}: toccate due piazzole giuste, la pista è fatta ({s})")
                a, z = await P.where('pad', 'SW1.1'), await P.where('pad', 'R1.0'); await P.drag(a, z, 18); s = await P.st(); ok(s['tracks'] == 2 and s['miss'] == 1 and s['err'] == 0, f"{T}: tirata una pista col dito da SW1 a R1 ({s['note']})")
                await P.pad('J1.0'); q = await P.look(); ok('massa' in q['text'], f"{T}: {q['title']}: {q['text']}"); fits(q, T); await P.tap('Fatto')
                m = await pg.evaluate("() => { const D = LOV.__pcb.S.D, t = D.tracks[0], P = Pcb.allPads(D); let best = null, bd = 0; for (let i = 1; i < t.pts.length; i++) for (const f of [0.3, 0.5, 0.7]) { const x = t.pts[i-1][0] + (t.pts[i][0] - t.pts[i-1][0]) * f, y = t.pts[i-1][1] + (t.pts[i][1] - t.pts[i-1][1]) * f, d = Math.min(...P.map(p => Math.hypot(p.x - x, p.y - y))); if (d > bd) { bd = d; best = [x, y]; } } return [best, bd]; }")
                if m[1] > 1.3:
                    await P.at(*m[0]); q = await P.look(); s = await P.st(); ok(s['track'] is not None and 'Pista sottile' in q['title'], f"{T}: {q['title']}: {q['text']}"); fits(q, T); await P.tap('Larga'); s = await P.st(); ok(s['err'] == 0 and s['tracks'] == 2, f"{T}: allargata, o lasciata com’era se non ci sta ({s['note']})"); await P.tap('Fatto')
                else: print('     pista troppo corta per toccarla:', m)
                await P.tap('Fai tu'); await pg.wait_for_timeout(int(900 * SLOW)); s = await P.st(); q = await P.look(); ok(s['miss'] == 0 and s['err'] == 0 and q['title'] == 'Tutto collegato', f"{T}: {q['title']}, {s['tracks']} piste"); fits(q, T)
                # ---------------- fabbricare: diciassette passaggi
                await P.tap('Fabbrica') if False else await pg.locator('.say button', has_text='Fabbrica').click(); await pg.wait_for_timeout(int(800 * SLOW)); titles = []
                for n in range(0, 18):
                    q = await P.look(); titles.append(q['title']); s = await P.st()
                    if s['n'] != n: ok(False, f'{T}: atteso il passaggio {n}, sono al {s["n"]}'); break
                    if q['over'] or q['out'] or q['small'] or q['cut'] or q['sw'] > 1: fits(q, f'{T} passaggio {n}')
                    if n < 17:
                        await pg.locator('.say > div:last-child > button').last.click(); await pg.wait_for_timeout(int(260 * SLOW))
                        if n % 4 == 0: await pg.wait_for_function("() => LOV.__pcb.at >= 1 && !LOV.__pcb.anim", timeout=60000)
                await pg.wait_for_function("() => LOV.__pcb.at >= 1 && !LOV.__pcb.anim", timeout=60000); await pg.wait_for_timeout(300)
                ok(len(titles) == 18 and titles[1] == 'Il piano di massa' and titles[17] == 'Il montaggio' and not P.errs, f'{T}: {len(titles) - 1} passaggi, dal piano di massa al montaggio {P.errs}')
                await pg.locator('.say button', has_text='17 di 17').click(); await pg.wait_for_timeout(400); q = await P.look(); ns = await pg.evaluate("() => document.querySelectorAll('.kits button').length"); ok(ns == 17 and q['title'] == 'Tutti i passaggi', f'{T}: l’elenco dei {ns} passaggi'); fits(q, T)
                await pg.locator('.kits button', has=pg.get_by_text('La vernice', exact=False)).click(); await pg.wait_for_function("() => LOV.__pcb.at >= 1 && !LOV.__pcb.anim", timeout=60000); await pg.wait_for_timeout(300); s = await P.st(); ok(s['n'] == 12, f'{T}: tornato alla vernice con un tocco')
                await pg.locator('[aria-label="Vernice color rosso"]').click(); await pg.wait_for_timeout(200); await P.tap('Stampa le scritte'); await pg.wait_for_function("() => LOV.__pcb.at >= 1", timeout=60000); await pg.locator('.nome input').fill('MARTA 1'); await pg.wait_for_timeout(200)
                nm = await pg.evaluate("() => [LOV.__pcb.S.name, LOV3D.debug().said.nome, LOV.__pcb.S.color]"); ok(nm == ['MARTA 1', 'MARTA 1', 'rosso'], f'{T}: vernice rossa, e il nome scritto si legge sulla scheda {nm}')
                await P.tap('Strati'); await pg.wait_for_timeout(int(1200 * SLOW)); q = await P.look(); fan = await pg.evaluate("() => [LOV.__pcb.fan, LOV3D.debug().at.eM[2], LOV3D.debug().at.eP[2]]"); ok(q['title'] == 'Gli strati' and fan[0] > 0.98 and fan[1] > 30 and fan[2] < -15, f'{T}: gli strati si aprono {fan}'); fits(q, T); await P.tap('Chiudi')
                await pg.locator('header button').click(); await pg.wait_for_timeout(int(900 * SLOW)); pol = await pg.evaluate("() => LOV3D.debug().pol * 180 / Math.PI"); ok(pol > 110, f'{T}: capovolta, si guarda da sotto ({pol:.0f} gradi)'); await pg.locator('header button').click(); await pg.wait_for_timeout(500)
                # ---------------- accendere
                await pg.evaluate("() => { const P = LOV.__pcb; P.step(17); P.anim = null; P.at = 1; P.setState({ tick: 9999 }); }"); await pg.wait_for_timeout(300); await P.tap('Accendi'); await pg.wait_for_timeout(int(900 * SLOW)); s = await P.st(); q = await P.look()
                I = "() => { const P = LOV.__pcb, B = P.C.B, id = P.S.D.parts.find(p => p.ref === 'D1').id; return Math.abs(B.st[id].i) * 1000; }"; i1 = await pg.evaluate(I); ok(s['phase'] == 'prova' and q['title'] == 'La tua scheda è accesa' and i1 > 10, f"{T}: accesa, nel LED {i1:.1f} mA"); fits(q, T)
                lit = await pg.evaluate("() => { const l = LOV3D.debug().lit; return Object.keys(l).filter(k => /^[fgh]\\d/.test(k) && l[k]).length; }"); ok(lit >= 3, f'{T}: la corrente si vede in {lit} tratti')
                a = await P.where('pezzo', 'SW1'); await pg.mouse.click(a['x'], a['y'] - 6); await pg.wait_for_timeout(int(700 * SLOW)); i2 = await pg.evaluate(I); q = await P.look(); ok(i2 < 0.1 and q['title'] == 'SW1, interruttore', f"{T}: toccato l’interruttore, {i2:.2f} mA: {q['text']}"); fits(q, T); await P.tap('Chiudi'); await pg.wait_for_timeout(500); ok(await pg.evaluate(I) > 10, f'{T}: richiuso, si riaccende')
                # ---------------- ricaricare la pagina: tutto è ancora lì
                await pg.reload(); await pg.wait_for_timeout(int(1500 * SLOW)); s = await P.st(); q = await P.look(); nm = await pg.evaluate("() => [LOV.__pcb.S.name, LOV.__pcb.S.color]"); ok(s['phase'] == 'prova' and s['n'] == 17 and nm == ['MARTA 1', 'rosso'] and not P.errs, f'{T}: dopo aver ricaricato la pagina la scheda è ancora accesa {nm} {P.errs}')
                # cambiare una pista fa ripartire la fabbrica
                await pg.locator('.fasi button', has_text='Piste').click(); await pg.wait_for_timeout(400); await P.tap('Togli tutte'); s = await P.st(); q = await P.look(); ok(s['tracks'] == 0 and s['miss'] == 3 and not s['made'], f"{T}: tolte le piste, {q['title']}"); await pg.locator('.fasi button', has_text='Prova').click(); await pg.wait_for_timeout(300); s = await P.st(); ok(s['phase'] == 'piste' and 'fabbrica' in (s['note'] or ''), f"{T}: una scheda cambiata non si accende: {s['note']}")
                await ctx.close()
            # ---------------- una scheda vuota: i collegamenti li decidi tu
            w, h = sizes[0]; T = f'{w}x{h} vuota'; ctx, P = await page(w, h); pg = P.pg
            await pg.locator('.kits button', has=pg.get_by_text('Una scheda vuota', exact=True)).click(); await pg.wait_for_timeout(300); await P.tap('Comincia'); fits(await P.look(), T)
            for name, x, y in (('Pila', 8, 5), ('Resistenza', 20, 12), ('LED', 9, 18)):
                await pg.locator(f'.pal [aria-label="{name}"]').click(); await pg.wait_for_timeout(250); await P.at(x, y); s = await P.st(); q = await P.look(); fits(q, T)
            ok(s['parts'] == ['J1', 'R1', 'D1'] and s['clash'] == 0, f"{T}: messi {s['parts']}")
            await P.tap('Fatto'); fits(await P.look(), T); await P.tap('Piste'); q = await P.look(); fits(q, T); ok('Traccia' in q['title'], f"{T}: {q['title']}: {q['text']}")
            plus = await pg.evaluate("() => { const p = LOV.__pcb.S.D.parts[0]; return p.pins.findIndex(n => n !== LOV.__pcb.S.D.gnd); }")
            await P.pad(f'J1.{plus}'); q = await P.look(); fits(q, T); await P.pad('R1.0'); a, z = await P.where('pad', 'R1.1'), await P.where('pad', 'D1.0'); await P.drag(a, z, 16); s = await P.st(); ok(s['tracks'] == 2 and s['err'] == 0, f"{T}: due piste, una toccata e una tirata ({s['note']})")
            await P.pad('D1.1'); q = await P.look(); ok('A massa' in q['acts'], f"{T}: {q['title']}: {q['text']} {q['acts']}"); await P.tap('A massa'); s = await P.st()
            pins = await pg.evaluate("() => LOV.__pcb.S.D.parts.map(p => p.pins)"); ok(pins[2][1] == 0 and s['miss'] == 0, f'{T}: il − del LED è a massa {pins}')
            await pg.evaluate("() => { const P = LOV.__pcb; P.go('fabbrica'); P.S.n = 17; P.at = 1; P.go('prova'); }"); await pg.wait_for_timeout(int(1000 * SLOW)); i = await pg.evaluate("() => { const P = LOV.__pcb, B = P.C.B, id = P.S.D.parts.find(p => p.ref === 'D1').id; return B.st[id].i * 1000; }"); ok(i > 10, f'{T}: accesa, {i:.1f} mA nel LED')
            await pg.evaluate("() => { const P = LOV.__pcb; P.go('piste'); }"); await pg.wait_for_timeout(400); await pg.evaluate("() => { const P = LOV.__pcb, D = P.S.D; P.mark(); D.tracks.splice(0, 1); Pcb.tidy(D); Pcb.renet(D); P.done(); }"); await pg.wait_for_timeout(300); pins = await pg.evaluate("() => LOV.__pcb.S.D.parts.map(p => p.pins)"); s = await P.st(); ok(pins[0][plus] != pins[1][0] and s['miss'] == 0 and not P.errs, f'{T}: tolta una pista i due piedini tornano separati {pins} {P.errs}'); await ctx.close()
            # ---------------- dal banco: il circuito montato diventa una scheda; una pista dimenticata si scopre al collaudo
            items = json.loads(subprocess.run(['node', 'banco/progetti.js', 'json', 'tempo'], capture_output=True, text=True, cwd=os.path.dirname(os.path.abspath(__file__))).stdout); T = f'{w}x{h} dal banco'
            ctx, P = await page(w, h, {'learnonvolt-banco-v1': json.dumps(items)}); pg = P.pg; q = await pg.evaluate("() => [LOV.__pcb.state.pick, document.querySelector('.kits button').textContent]"); ok(q[0] == 'banco' and '7 pezzi' in q[1], f'{T}: {q}')
            await P.tap('Comincia'); await P.tap('Piste'); await P.tap('Fai tu'); await pg.wait_for_timeout(int(1800 * SLOW)); s = await P.st(); ok(s['miss'] == 0 and len(s['parts']) == 7 and s['err'] == 0, f"{T}: {s['parts']}, {s['tracks']} piste")
            await pg.evaluate("() => { const P = LOV.__pcb, D = P.S.D; const i = D.tracks.findIndex(t => { const q = D.tracks.slice(); q.splice(q.indexOf(t), 1); return Pcb.links(Object.assign({}, D, { tracks: q })).missing.length === 1; }); D.tracks.splice(i, 1); P.done(); P.go('fabbrica'); P.S.n = 16; P.at = 1; P.setState({ rev: 9999 }); }"); await pg.wait_for_timeout(600); q = await P.look(); ok('manca' in q['text'], f"{T}: al collaudo: {q['text']}")
            await pg.evaluate("() => { const P = LOV.__pcb; P.S.n = 17; P.at = 1; P.go('prova'); }"); await pg.wait_for_timeout(700); q = await P.look(); ok(q['title'] == 'Manca un collegamento' and 'non si toccano' in q['text'], f"{T}: {q['title']}: {q['text']}"); fits(q, T); ok(not P.errs, f'{T}: nessun errore {P.errs}'); await ctx.close()
            # ---------------- dal banco si passa alla scheda e ritorno
            ctx, P = await page(w, h); pg = P.pg; await pg.locator('.duo a', has_text='Circuito').click(); await pg.wait_for_timeout(int(900 * SLOW)); u = await pg.evaluate("() => [location.hash, document.querySelectorAll('.pal .bay button').length, LOV3D.debug().tris]"); ok(u[0] == '#/banco' and u[1] == 24, f'passato al circuito {u}'); await pg.locator('.duo a', has_text='PCB').click(); await pg.wait_for_timeout(int(900 * SLOW)); u = await pg.evaluate("() => [location.hash, document.title]"); ok(u[0] == '#/banco/pcb' and not P.errs, f'e di nuovo alla scheda {u} {P.errs}'); await ctx.close()
            await b.close()
    finally: srv.terminate()
    print('PROBLEMI ' + str(len(bad)) if bad else 'tutto bene'); [print('  -', m) for m in bad]; sys.exit(1 if bad else 0)
asyncio.run(main())
