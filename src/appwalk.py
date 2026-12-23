"""Percorre le lezioni 5-10 di Schede e PCB, 5-12 di Circuiti e 6-10 di Elettricista come farebbe una persona,
   e controlla progressi, etichette, comandi, valori dei display, Home, Percorso e Atlante.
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
            if os.environ.get('LOV_FULL'): await ctx.add_init_script('window.__lovFull = true;')      # la resa piena anche senza scheda grafica: più lenta
            store = json.dumps({'labs': {'circuiti': {'at': 5, 'far': 6}, 'elettricista': {'at': 6, 'far': 7}, 'pcb': {'at': 5, 'far': 6}}, 'tab': 2})
            await ctx.add_init_script("try { if (!sessionStorage.getItem('s')) { localStorage.setItem('learnonvolt-v1', %s); sessionStorage.setItem('s', '1'); } } catch (e) {}" % json.dumps(store))
            pg = await ctx.new_page(); errs = []
            pg.on('console', lambda m: m.type == 'error' and errs.append(m.text[:200])); pg.on('pageerror', lambda e: errs.append('ERRORE ' + str(e)[:300]))
            U = f'http://127.0.0.1:{PORT}/'
            txt = lambda sel: pg.locator(sel).first.inner_text()
            rec = lambda lab='pcb': pg.evaluate("(lab) => JSON.parse(localStorage.getItem('learnonvolt-v1')).labs[lab]", lab)
            NEXT = 'section.glass button:has-text("Prossima lezione")'
            SEG = 'section.glass [role=group] .key >> nth=%d'; SW = 'section.glass [role=switch]'
            async def meters():
                """Che cosa segnano i due display: (volt, milliampere), letti dalle etichette per chi non vede."""
                v = await pg.locator('[role=img][aria-label^="Tensione"]').first.get_attribute('aria-label')
                a = await pg.locator('[role=img][aria-label^="Corrente"]').first.get_attribute('aria-label')
                a = a.split(': ')[1]      # «39 milliampere» sul banco e per le luci, «9,6 ampere» per le prese
                return v.split(': ')[1].replace(' volt', ''), int(a.replace(' milliampere', '')) if 'milli' in a else float(a.replace(' ampere', '').replace(',', '.'))
            async def seg(k, wait=450):
                await pg.locator(SEG % k).click(); await pg.wait_for_timeout(wait)
            async def lesson(lab, n, total, title):
                ok(f'Lezione {n} di {total}' in await txt('header'), f'{lab} {n}: etichetta')
                ok(title == (await txt('section.glass h2')).strip(), f'{lab} {n}: titolo «{title}»')
                r = await rec(lab); ok(r['at'] == n and r['far'] == n, f'{lab} {n}: progressi {r}')
                d = await pg.evaluate("() => LOV3D.debug()"); ok(d and d['tris'] > 1000, f'{lab} {n}: il 3D disegna ({d and d["tris"]} triangoli)')
                pins = await pg.locator('.pins button').count(); ok(1 <= pins <= 2, f'{lab} {n}: {pins} punti nella scena')

            # ---------------- Schede e PCB: dalla 5 alla 10 ----------------
            await pg.goto(U + '#/'); await pg.wait_for_timeout(900)
            body = await txt('#app')
            ok('5 di 10 fatte' in body, 'home: 5 di 10 fatte prima di cominciare')
            ok('Prossima: Fori e vie' in body, 'home: la prossima è Fori e vie')
            ok('16 lezioni su 32' in body, 'home: 16 lezioni su 32 (' + ' '.join(x for x in body.split('\n') if 'lezioni su' in x) + ')')
            await pg.goto(U + '#/percorso'); await pg.wait_for_timeout(600)
            body = await txt('#app')
            ok('in arrivo' not in body, 'percorso: nessuna lezione «in arrivo», in nessun laboratorio')
            rows_of = "(name) => [...document.querySelectorAll('#app section')].filter(s => s.textContent.includes(name)).map(s => [...s.querySelectorAll('li')].map(l => l.textContent.replace(/\\s+/g, ' ').trim()))[0]"
            for name, n in (('Schede e PCB', 10), ('Circuiti', 12), ('Elettricista', 10)):
                rows = await pg.evaluate(rows_of, name)
                ok(rows and len(rows) == n and not any('in arrivo' in r for r in rows), f'percorso: in {name} {n} lezioni, nessuna «in arrivo»: ' + str(rows[5:] if rows else rows))
            await pg.goto(U + '#/pcb'); await pg.wait_for_timeout(1200)
            ok('Lezione 5 di 10' in await txt('header'), 'pcb: si riprende dalla lezione 5')
            for n, t in zip(range(6, 11), ['Fori e vie', 'SMD e THT', 'Il piano di massa', 'Dallo schema al layout', 'Come si produce']):
                await pg.locator(NEXT).click(); await pg.wait_for_timeout(1100)
                await lesson('pcb', n, 10, t)
            ok(await pg.locator('section.glass a:has-text("Vedi il percorso")').count() == 1, 'pcb 10: il tasto porta al percorso')
            await pg.locator('section.glass a:has-text("Vedi il percorso")').click(); await pg.wait_for_timeout(700)
            ok((await pg.evaluate('location.hash')) == '#/percorso', 'dopo la 10 si arriva al percorso')
            r = await rec(); ok(r['far'] == 11, f'pcb: progressi finali {r}')
            body = await txt('#app'); ok('21 lezioni su 32' in body, 'percorso: 21 lezioni su 32')
            await pg.goto(U + '#/'); await pg.wait_for_timeout(900)
            body = await txt('#app')
            ok('10 di 10 fatte' in body, 'home: 10 di 10 fatte'); ok('Le hai fatte tutte' in body, 'home: messaggio di laboratorio finito'); ok('Ripassa le lezioni' in body, 'home: tasto per ripassare')
            await pg.goto(U + '#/atlante'); await pg.wait_for_timeout(600)
            body = await txt('#app')
            for name in ('Via', 'Strato di sotto', 'Montaggio a foro passante (THT)', 'Montaggio superficiale (SMD)', 'Piano di massa', 'Schema elettrico', 'Pannello', 'Pasta saldante'):
                ok(name in body, f'atlante: c’è «{name}»')
            ok('18 di 18' in body, 'atlante: 18 pezzi di Schede e PCB')
            await pg.locator('a:has-text("Schema elettrico")').click(); await pg.wait_for_timeout(1200)      # un pezzo aperto dall'Atlante e poi chiuso
            ok('Lezione 9 di 10' in await txt('header'), 'atlante → schema: apre la lezione 9')
            ok((await txt('section.glass h2')).strip() == 'Schema elettrico', 'atlante → schema: la scheda è aperta')
            await pg.locator('section.glass button:has-text("Torna alla lezione")').click(); await pg.wait_for_timeout(900)
            ok((await txt('section.glass h2')).strip() == 'Dallo schema al layout', 'chiusa la scheda si torna alla lezione')
            await pg.goto(U + '#/pcb?lezione=10'); await pg.reload(); await pg.wait_for_timeout(1200)      # dalla lezione 10 si torna indietro
            await pg.locator('section.glass button[aria-label="Lezione precedente"]').click(); await pg.wait_for_timeout(1000)
            ok('Lezione 9 di 10' in await txt('header'), 'indietro dalla 10: lezione 9')

            # ---------------- Circuiti: dalla 5 alla 12 ----------------
            await pg.goto(U + '#/'); await pg.wait_for_timeout(900)
            await pg.locator('#app .key:has-text("Circuiti")').first.click(); await pg.wait_for_timeout(700)
            body = await txt('#app')
            ok('5 di 12 fatte' in body, 'home: Circuiti, 5 di 12 fatte prima di cominciare')
            ok('Prossima: Serie e parallelo' in body, 'home: la prossima è Serie e parallelo')
            await pg.goto(U + '#/circuiti'); await pg.wait_for_timeout(1200)
            ok('Lezione 5 di 12' in await txt('header'), 'circuiti: si riprende dalla lezione 5')
            C = 'circuiti'
            # 6 · serie e parallelo
            await pg.locator(NEXT).click(); await pg.wait_for_timeout(1100); await lesson(C, 6, 12, 'Serie e parallelo')
            ok(await meters() == ('9,0', 100), f'circuiti 6: una lampadina, {await meters()}')
            await seg(1); ok((await meters())[1] == 50, f'circuiti 6: in serie 50 mA ({await meters()})')
            await seg(2); ok((await meters())[1] == 200, f'circuiti 6: in parallelo 200 mA ({await meters()})')
            # 7 · il condensatore: aperto l'interruttore la tensione cala piano, e poi resta a 2 V (la soglia del LED)
            await pg.locator(NEXT).click(); await pg.wait_for_timeout(1100); await lesson(C, 7, 12, 'Il condensatore')
            ok(await meters() == ('9,0', 15), f'circuiti 7: chiuso, {await meters()}')
            await pg.locator(SW).click(); await pg.wait_for_timeout(900); v1, a1 = await meters()
            ok(2.5 < float(v1.replace(',', '.')) < 8 and 1 <= a1 < 15, f'circuiti 7: si sta scaricando ({v1} V, {a1} mA)')
            await pg.wait_for_timeout(5600); v2, a2 = await meters()
            ok(v2 == '2,0' and a2 == 0, f'circuiti 7: scarico ({v2} V, {a2} mA)')
            await pg.locator(SW).click(); await pg.wait_for_timeout(500); ok(await meters() == ('9,0', 15), f'circuiti 7: richiuso si ricarica ({await meters()})')
            # 8 · il diodo e il ponte
            await pg.locator(NEXT).click(); await pg.wait_for_timeout(1100); await lesson(C, 8, 12, 'Il diodo e il ponte')
            ok((await meters())[1] == 104, f'circuiti 8: pila dritta 104 mA ({await meters()})')
            await pg.locator(SW).click(); await pg.wait_for_timeout(500); ok((await meters())[1] == 12, f'circuiti 8: pila girata 12 mA ({await meters()})')
            # 9 · il transistor
            await pg.locator(NEXT).click(); await pg.wait_for_timeout(1100); await lesson(C, 9, 12, 'Il transistor')
            ok((await meters())[1] == 0, 'circuiti 9: base staccata, 0 mA')
            await seg(1); ok((await meters())[1] == 38, f'circuiti 9: 22 kΩ, 38 mA ({await meters()})')
            await seg(2); ok((await meters())[1] == 98, f'circuiti 9: 4,7 kΩ, 98 mA ({await meters()})')
            # 10 · la breadboard
            await pg.locator(NEXT).click(); await pg.wait_for_timeout(1100); await lesson(C, 10, 12, 'La breadboard')
            ok((await meters())[1] == 15, 'circuiti 10: montata, 15 mA')
            await seg(1); ok((await meters())[1] == 15, 'circuiti 10: dentro, sempre 15 mA')
            await seg(2); ok((await meters())[1] == 0, f'circuiti 10: un foro più in là, 0 mA ({await meters()})')
            # 11 · il magnete e la bobina: fermo non dà tensione; cadendo sì, prima da un verso e poi dall'altro
            await pg.locator(NEXT).click(); await pg.wait_for_timeout(1100); await lesson(C, 11, 12, 'Il magnete e la bobina')
            ok(await meters() == ('0,0', 0), f'circuiti 11: magnete fermo, {await meters()}')
            await pg.locator(SW).click(); seen = []
            for _ in range(24):
                await pg.wait_for_timeout(110); seen.append(float((await meters())[0].replace(',', '.')))
            ok(max(seen) > 2 and min(seen) < -2, f'circuiti 11: cadendo la tensione va da un verso e poi dall’altro (da {min(seen)} a {max(seen)} V)')
            await pg.wait_for_timeout(600); ok(await meters() == ('0,0', 0), f'circuiti 11: caduto, di nuovo fermo ({await meters()})')
            await pg.locator(SW).click(); slow = []
            for _ in range(20):
                await pg.wait_for_timeout(260); slow.append(abs(float((await meters())[0].replace(',', '.'))))
            ok(0.5 < max(slow) < 1.8, f'circuiti 11: risalendo piano la tensione resta sotto la soglia dei LED (al più {max(slow)} V)')
            # 12 · l'alimentatore
            await pg.locator(NEXT).click(); await pg.wait_for_timeout(1300); await lesson(C, 12, 12, 'L’alimentatore')
            ok(await meters() == ('7,5', 60), f'circuiti 12: alternata, {await meters()}')
            await seg(1); ok(await meters() == ('5,4', 60), f'circuiti 12: col ponte, {await meters()}')
            await seg(2); ok(await meters() == ('9,0', 100), f'circuiti 12: spianata, {await meters()}')
            ok(await pg.locator(NEXT).count() == 0 and await pg.locator('section.glass a:has-text("Vedi il percorso")').count() == 1, 'circuiti 12: il tasto porta al percorso')
            await pg.locator('section.glass a:has-text("Vedi il percorso")').click(); await pg.wait_for_timeout(700)
            ok((await pg.evaluate('location.hash')) == '#/percorso', 'dopo la 12 si arriva al percorso')
            r = await rec(C); ok(r['far'] == 13, f'circuiti: progressi finali {r}')
            body = await txt('#app'); ok('28 lezioni su 32' in body, 'percorso: 28 lezioni su 32'); ok('12 di 12 fatte' in body, 'percorso: Circuiti 12 di 12')
            await pg.goto(U + '#/'); await pg.wait_for_timeout(900)
            await pg.locator('#app .key:has-text("Circuiti")').first.click(); await pg.wait_for_timeout(700)
            body = await txt('#app')
            ok('12 di 12 fatte' in body, 'home: Circuiti 12 di 12 fatte'); ok('Le hai fatte tutte' in body, 'home: messaggio di laboratorio finito'); ok('Ripassa le lezioni' in body, 'home: tasto per ripassare')
            await pg.goto(U + '#/atlante'); await pg.wait_for_timeout(600)
            body = await txt('#app')
            for name in ('Serie e parallelo', 'Condensatore', 'Diodo', 'Ponte di diodi', 'Transistor', 'Breadboard', 'Bobina', 'Magnete', 'Trasformatore', 'Oscilloscopio'):
                ok(name in body, f'atlante: c’è «{name}»')
            ok('16 di 16' in body, 'atlante: 16 pezzi di Circuiti')
            await pg.locator('a:has-text("Transistor")').click(); await pg.wait_for_timeout(1200)
            ok('Lezione 9 di 12' in await txt('header'), 'atlante → transistor: apre la lezione 9')
            ok((await txt('section.glass h2')).strip() == 'Transistor', 'atlante → transistor: la scheda è aperta')
            await pg.locator('section.glass button:has-text("Torna alla lezione")').click(); await pg.wait_for_timeout(900)
            ok((await txt('section.glass h2')).strip() == 'Il transistor', 'chiusa la scheda si torna alla lezione')
            # un pezzo delle prime lezioni aperto dall'Atlante quando si è già oltre: deve aprire una lezione in cui c'è ancora
            await pg.goto(U + '#/atlante'); await pg.wait_for_timeout(600)
            await pg.locator('a:has-text("Multimetro")').click(); await pg.wait_for_timeout(1200)
            ok('Lezione 5 di 12' in await txt('header'), 'atlante → multimetro: apre la lezione 5 (' + (await txt('header')).replace('\n', ' ') + ')')
            ok((await txt('section.glass h2')).strip() == 'Multimetro', 'atlante → multimetro: la scheda è aperta')
            # indietro e avanti tra lezioni che riordinano il banco
            await pg.goto(U + '#/circuiti?lezione=12'); await pg.reload(); await pg.wait_for_timeout(1300)
            await pg.locator('section.glass button[aria-label="Lezione precedente"]').click(); await pg.wait_for_timeout(1000)
            ok('Lezione 11 di 12' in await txt('header'), 'indietro dalla 12: lezione 11')
            for _ in range(6):
                await pg.locator('section.glass button[aria-label="Lezione precedente"]').click(); await pg.wait_for_timeout(700)
            ok('Lezione 5 di 12' in await txt('header'), 'indietro fino alla 5')
            ok(await meters() == ('9,0', 115), f'circuiti 5 dopo il giro: {await meters()}')
            d = await pg.evaluate("() => LOV3D.debug()"); ok(d and d['tris'] > 1000, f'circuiti 5 dopo il giro: il 3D disegna ({d and d["tris"]} triangoli)')

            # ---------------- Elettricista: dal deviatore (6) alla 10 ----------------
            E = 'elettricista'
            await pg.goto(U + '#/'); await pg.wait_for_timeout(900)
            await pg.locator('#app .key:has-text("Elettricista")').first.click(); await pg.wait_for_timeout(700)
            body = await txt('#app')
            ok('6 di 10 fatte' in body, 'home: Elettricista, 6 di 10 fatte prima di cominciare')
            ok('Prossima: Le prese' in body, 'home: la prossima è Le prese')
            await pg.goto(U + '#/elettricista'); await pg.wait_for_timeout(1300)
            ok((await pg.evaluate('location.hash')) == '#/elettricista/deviatore', 'elettricista: si riprende dalla lezione del deviatore (' + await pg.evaluate('location.hash') + ')')
            ok(await pg.locator('section.glass button:has-text("Avanti")').is_enabled(), 'deviatore: già fatto, si può andare avanti senza rifare le prove')
            await pg.locator('section.glass button:has-text("Avanti")').click(); await pg.wait_for_timeout(1300)
            ok((await pg.evaluate('location.hash')) == '#/elettricista?lezione=7', 'dal deviatore si passa alla lezione 7')
            await lesson(E, 7, 10, 'Le prese')
            ok(await meters() == ('230', 0.0), f'elettricista 7: stufette spente, {await meters()}')
            await seg(1); ok(await meters() == ('230', 9.6), f'elettricista 7: una stufetta, {await meters()}')
            await seg(2); ok(await meters() == ('230', 19.1), f'elettricista 7: due stufette, {await meters()}')
            await pg.wait_for_timeout(2900); ok(await meters() == ('0', 0.0), f'elettricista 7: il contatore stacca ({await meters()})')
            ok('contatore ha staccato' in await txt('section.glass'), 'elettricista 7: lo dice')
            await seg(0); ok(await meters() == ('230', 0.0), f'elettricista 7: tolte le stufette torna la corrente ({await meters()})')
            await pg.locator('section.glass button[aria-label="Lezione precedente"]').click(); await pg.wait_for_timeout(1200)
            ok((await pg.evaluate('location.hash')) == '#/elettricista/deviatore', 'indietro dalla 7: la lezione del deviatore')
            await pg.locator('section.glass button:has-text("Avanti")').click(); await pg.wait_for_timeout(1300)
            ok('Lezione 7 di 10' in await txt('header'), 'e di nuovo avanti: lezione 7')
            await pg.locator(NEXT).click(); await pg.wait_for_timeout(1300); await lesson(E, 8, 10, 'La messa a terra')
            ok(await meters() == ('230', 8.7), f'elettricista 8: lavatrice a posto, {await meters()}')
            await seg(1, 300); ok(await meters() == ('230', 8.7), f'elettricista 8: appena dopo il guasto c’è ancora tensione ({await meters()})')
            await pg.wait_for_timeout(2300); ok(await meters() == ('0', 0.0), f'elettricista 8: il differenziale stacca ({await meters()})')
            await seg(2); ok(await meters() == ('230', 8.7), f'elettricista 8: senza terra non stacca nessuno ({await meters()})')
            ok('pericolo' in await txt('section.glass'), 'elettricista 8: avverte del pericolo')
            await pg.locator(NEXT).click(); await pg.wait_for_timeout(1500); await lesson(E, 9, 10, 'Bagno e cucina')
            ok(await meters() == ('230', 0.0), f'elettricista 9: insieme, {await meters()}')
            await seg(1, 900); ok(await pg.locator('.pins button').count() == 1, 'elettricista 9: nel bagno resta un punto solo')
            await seg(2, 900); ok(await meters() == ('230', 9.6), f'elettricista 9: in cucina il forno acceso, {await meters()}')
            await pg.locator(NEXT).click(); await pg.wait_for_timeout(1500)
            ok('Lezione 10 di 10' in await txt('header') and (await txt('section.glass h2')).strip() == 'Cerca il guasto', 'elettricista 10: etichetta e titolo')
            ok(await meters() == ('230', 0), f'elettricista 10: al quadro 230 V, lampada spenta ({await meters()})')
            ok(await pg.locator('.pins button').count() == 0, 'elettricista 10: nessun punto finché il guasto non è trovato')
            await seg(1); ok(await meters() == ('230', 0), f'elettricista 10: in scatola 230 V ({await meters()})')
            await seg(2); ok(await meters() == ('0', 0), f'elettricista 10: alla lampada 0 V ({await meters()})')
            ok(await pg.locator('.pins button[aria-label^="Morsetto lento"]').count() == 1, 'elettricista 10: compare il morsetto lento')
            await seg(0); ok(await pg.locator('.pins button[aria-label^="Morsetto lento"]').count() == 1, 'elettricista 10: trovato una volta, il punto resta')
            await pg.locator('.pins button[aria-label^="Morsetto lento"]').click(); await pg.wait_for_timeout(700)
            ok(await meters() == ('230', 39), f'elettricista 10: stretto il morsetto la lampada si accende ({await meters()})')
            ok(await pg.locator('.pins button').count() == 0, 'elettricista 10: riparato, il punto sparisce')
            await seg(2); ok(await meters() == ('230', 39), f'elettricista 10: ora alla lampada 230 V ({await meters()})')
            ok(await pg.locator('section.glass a:has-text("Vedi il percorso")').count() == 1, 'elettricista 10: il tasto porta al percorso')
            await pg.locator('section.glass a:has-text("Vedi il percorso")').click(); await pg.wait_for_timeout(700)
            r = await rec(E); ok(r['far'] == 11, f'elettricista: progressi finali {r}')
            body = await txt('#app'); ok('32 lezioni su 32' in body, 'percorso: 32 lezioni su 32'); ok('in arrivo' not in body and 'più avanti' not in body, 'percorso: tutte fatte')
            await pg.goto(U + '#/atlante'); await pg.wait_for_timeout(600)
            body = await txt('#app')
            for name in ('Presa', 'Stufetta', 'Dispersore di terra', 'Differenziale', 'Zone del bagno', 'Linea dedicata', 'Tester', 'Morsetto lento'):
                ok(name in body, f'atlante: c’è «{name}»')
            ok('14 di 14' in body, 'atlante: 14 pezzi di Elettricista (' + ' '.join(x for x in body.split('\n') if ' di ' in x and len(x) < 12) + ')')
            await pg.locator('a:has-text("Differenziale")').click(); await pg.wait_for_timeout(1300)
            ok('Lezione 8 di 10' in await txt('header'), 'atlante → differenziale: apre la lezione 8')
            ok((await txt('section.glass h2')).strip() == 'Differenziale', 'atlante → differenziale: la scheda è aperta')
            await pg.goto(U + '#/atlante'); await pg.wait_for_timeout(600)
            await pg.locator('a:has-text("Contatore")').click(); await pg.wait_for_timeout(1300)
            ok((await txt('section.glass h2')).strip() == 'Contatore', 'atlante → contatore: la scheda si apre anche a laboratorio finito (' + (await txt('header')).replace('\n', ' ') + ')')
            await pg.goto(U + '#/elettricista?lezione=6'); await pg.wait_for_timeout(1200)
            ok((await pg.evaluate('location.hash')) == '#/elettricista/deviatore', 'la lezione 6 chiesta al laboratorio manda al deviatore')
            await pg.goto(U + '#/elettricista?lezione=5'); await pg.reload(); await pg.wait_for_timeout(1300)
            ok(await meters() == ('230', 39), f'elettricista 5: come prima ({await meters()})')
            await pg.locator('section.glass [role=switch]').click(); await pg.wait_for_timeout(500); ok(await meters() == ('230', 0), f'elettricista 5: spento, {await meters()}')
            await pg.locator(NEXT).click(); await pg.wait_for_timeout(1200)
            ok((await pg.evaluate('location.hash')) == '#/elettricista/deviatore', 'dalla 5 «Prossima lezione» porta al deviatore')
            print('errori', errs); ok(not errs, 'nessun errore in console')
            await b.close()
    finally:
        srv.terminate()
    print('problemi', len(bad), bad)
    sys.exit(1 if bad else 0)
asyncio.run(main())
