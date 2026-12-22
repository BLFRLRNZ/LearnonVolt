"""Percorre le lezioni 5-10 di Schede e PCB come farebbe una persona e controlla progressi, etichette, Home, Percorso e Atlante.
   python3 src/appwalk.py   (servono Playwright e Chrome; LOV_APP = cartella dell'app, LOV_PORT = porta)"""
import asyncio, json, os, subprocess, sys, time
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.environ.get('LOV_APP', os.path.join(HERE, '..')); PORT = int(os.environ.get('LOV_PORT', 8793))
async def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--directory', APP, '--bind', '127.0.0.1'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(0.8)
    bad = []
    def ok(cond, what):
        print(('ok   ' if cond else 'NO   ') + what)
        if not cond: bad.append(what)
    try:
        async with async_playwright() as p:
            b = await (p.webkit.launch() if os.environ.get('LOV_BROWSER') == 'webkit' else p.chromium.launch(**({'executable_path': '/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {})))
            ctx = await b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True)
            store = json.dumps({'labs': {'circuiti': {'at': 5, 'far': 6}, 'elettricista': {'at': 6, 'far': 7}, 'pcb': {'at': 5, 'far': 6}}, 'tab': 2})
            await ctx.add_init_script("try { if (!sessionStorage.getItem('s')) { localStorage.setItem('learnonvolt-v1', %s); sessionStorage.setItem('s', '1'); } } catch (e) {}" % json.dumps(store))
            pg = await ctx.new_page(); errs = []
            pg.on('console', lambda m: m.type == 'error' and errs.append(m.text[:200])); pg.on('pageerror', lambda e: errs.append('ERRORE ' + str(e)[:300]))
            U = f'http://127.0.0.1:{PORT}/'
            txt = lambda sel: pg.locator(sel).first.inner_text()
            rec = lambda: pg.evaluate("() => JSON.parse(localStorage.getItem('learnonvolt-v1')).labs.pcb")
            await pg.goto(U + '#/'); await pg.wait_for_timeout(900)
            body = await txt('#app')
            ok('5 di 10 fatte' in body, 'home: 5 di 10 fatte prima di cominciare')
            ok('Prossima: Fori e vie' in body, 'home: la prossima è Fori e vie')
            ok('16 lezioni su 32' in body, 'home: 16 lezioni su 32 (' + ' '.join(x for x in body.split('\n') if 'lezioni su' in x) + ')')
            await pg.goto(U + '#/percorso'); await pg.wait_for_timeout(600)
            body = await txt('#app')
            ok('in arrivo' in body, 'percorso: restano lezioni in arrivo negli altri laboratori')
            rows = await pg.evaluate("() => [...document.querySelectorAll('#app section')].filter(s => /Schede e PCB/.test(s.textContent)).map(s => [...s.querySelectorAll('li')].map(l => l.textContent.replace(/\\s+/g, ' ').trim()))[0]")
            ok(rows and not any('in arrivo' in r for r in rows), 'percorso: in Schede e PCB nessuna lezione «in arrivo»: ' + str(rows[5:] if rows else rows))
            await pg.goto(U + '#/pcb'); await pg.wait_for_timeout(1200)
            ok('Lezione 5 di 10' in await txt('header'), 'si riprende dalla lezione 5')
            titles = ['Fori e vie', 'SMD e THT', 'Il piano di massa', 'Dallo schema al layout', 'Come si produce']
            for n, t in zip(range(6, 11), titles):
                await pg.locator('section.glass button:has-text("Prossima lezione")').click(); await pg.wait_for_timeout(1100)
                ok(f'Lezione {n} di 10' in await txt('header'), f'lezione {n}: etichetta')
                ok(t == (await txt('section.glass h2')).strip(), f'lezione {n}: titolo «{t}»')
                r = await rec(); ok(r['at'] == n and r['far'] == n, f'lezione {n}: progressi {r}')
                d = await pg.evaluate("() => LOV3D.debug()"); ok(d and d['tris'] > 1000, f'lezione {n}: il 3D disegna ({d and d["tris"]} triangoli)')
                pins = await pg.locator('.pins button').count(); ok(1 <= pins <= 2, f'lezione {n}: {pins} punti nella scena')
            ok(await pg.locator('section.glass a:has-text("Vedi il percorso")').count() == 1, 'lezione 10: il tasto porta al percorso')
            await pg.locator('section.glass a:has-text("Vedi il percorso")').click(); await pg.wait_for_timeout(700)
            ok((await pg.evaluate('location.hash')) == '#/percorso', 'dopo la 10 si arriva al percorso')
            r = await rec(); ok(r['far'] == 11, f'progressi finali {r}')
            body = await txt('#app'); ok('21 lezioni su 32' in body, 'percorso: 21 lezioni su 32')
            await pg.goto(U + '#/'); await pg.wait_for_timeout(900)
            body = await txt('#app')
            ok('10 di 10 fatte' in body, 'home: 10 di 10 fatte'); ok('Le hai fatte tutte' in body, 'home: messaggio di laboratorio finito'); ok('Ripassa le lezioni' in body, 'home: tasto per ripassare')
            await pg.goto(U + '#/atlante'); await pg.wait_for_timeout(600)
            body = await txt('#app')
            for name in ('Via', 'Strato di sotto', 'Montaggio a foro passante (THT)', 'Montaggio superficiale (SMD)', 'Piano di massa', 'Schema elettrico', 'Pannello', 'Pasta saldante'):
                ok(name in body, f'atlante: c’è «{name}»')
            ok('18 di 18' in body, 'atlante: 18 pezzi di Schede e PCB')
            # un pezzo aperto dall'Atlante e poi chiuso
            await pg.locator('a:has-text("Schema elettrico")').click(); await pg.wait_for_timeout(1200)
            ok('Lezione 9 di 10' in await txt('header'), 'atlante → schema: apre la lezione 9')
            ok((await txt('section.glass h2')).strip() == 'Schema elettrico', 'atlante → schema: la scheda è aperta')
            await pg.locator('section.glass button:has-text("Torna alla lezione")').click(); await pg.wait_for_timeout(900)
            ok((await txt('section.glass h2')).strip() == 'Dallo schema al layout', 'chiusa la scheda si torna alla lezione')
            # dalla lezione 10 si torna indietro e si ricomincia
            await pg.goto(U + '#/pcb?lezione=10'); await pg.reload(); await pg.wait_for_timeout(1200)
            await pg.locator('section.glass button[aria-label="Lezione precedente"]').click(); await pg.wait_for_timeout(1000)
            ok('Lezione 9 di 10' in await txt('header'), 'indietro dalla 10: lezione 9')
            print('errori', errs); ok(not errs, 'nessun errore in console')
            await b.close()
    finally:
        srv.terminate()
    print('problemi', len(bad), bad)
    sys.exit(1 if bad else 0)
asyncio.run(main())
