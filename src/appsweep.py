"""Passa gli stati dell'app (lezioni, nomi, pezzo a fuoco, elenchi) su più schermi e segnala testo che esce o viene tagliato."""
import asyncio, json, os, subprocess, sys, time
APP = os.environ.get('LOV_APP', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from playwright.async_api import async_playwright
PORT = int(os.environ.get('LOV_PORT', 8768))
SOLO = os.environ.get('LOV_SOLO', '')      # un laboratorio soltanto (circuiti, elettricista, pcb): per riprovare in fretta le sue lezioni
CHECK = """() => { const app = document.getElementById('app'), s = app.querySelector('.screen'), out = [];
  const A = app.getBoundingClientRect();
  s.querySelectorAll('*').forEach(e => { if (e.closest('svg') || e.closest('.scroll')) return; const cs = getComputedStyle(e);
    if (cs.overflow !== 'visible' && (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1) && e !== s.firstElementChild) out.push('ESCE ' + e.tagName + ' ' + (e.textContent || '').trim().slice(0, 26)); });
  const sh = s.querySelector('section.glass');
  if (sh) { const b = sh.getBoundingClientRect(); sh.querySelectorAll('*').forEach(e => { if (e.parentElement && e.parentElement.closest('.scroll')) return; const q = e.getBoundingClientRect(); if (q.width && (q.bottom > b.bottom + 0.6 || q.right > b.right + 0.6 || q.left < b.left - 0.6)) out.push('FUORI DAL FOGLIO ' + e.tagName + ' ' + (e.textContent || '').trim().slice(0, 22)); });
    // i blocchi del foglio non si devono sovrapporre in verticale
    const kids = [...sh.children].filter(e => e.getBoundingClientRect().height > 0);
    for (let i = 1; i < kids.length; i++) { const p = kids[i - 1].getBoundingClientRect(), q = kids[i].getBoundingClientRect(); if (q.top < p.bottom - 0.6) out.push('SOVRAPPOSTI ' + (kids[i].textContent || '').trim().slice(0, 20)); }
    const flex = sh.querySelector('[aria-live]'); if (flex) { const ks = [...flex.children]; for (let i = 1; i < ks.length; i++) { const p = ks[i - 1].getBoundingClientRect(), q = ks[i].getBoundingClientRect(); if (q.top < p.bottom - 0.6) out.push('TESTO SUI COMANDI ' + (ks[i].textContent || '').trim().slice(0, 20)); } } }
  s.querySelectorAll('.pins button > span:last-child').forEach(e => { if (!e.textContent.trim()) return; const q = e.getBoundingClientRect(); if (q.left < A.left + 2 || q.right > A.right - 2) out.push('ETICHETTA ' + e.textContent); });
  // i tasti non devono finire sotto il foglio o fuori dallo schermo
  s.querySelectorAll('.key').forEach(e => { const q = e.getBoundingClientRect(); if (q.width && (q.left < A.left - 0.6 || q.right > A.right + 0.6 || q.bottom > A.bottom + 0.6 || q.top < A.top - 0.6) && !e.closest('.scroll')) out.push('TASTO FUORI ' + (e.textContent || e.getAttribute('aria-label') || '').trim().slice(0, 18)); });
  const nomi = [...s.querySelectorAll('.key')].find(e => e.textContent.trim() === 'Nomi');
  const hit = (q, b) => q.width > 0 && q.bottom > b.top + 0.6 && q.top < b.bottom - 0.6 && q.right > b.left + 0.6 && q.left < b.right - 0.6;
  if (sh) { const b = sh.getBoundingClientRect();
    if (nomi && hit(nomi.getBoundingClientRect(), b)) out.push('NOMI SUL FOGLIO');
    // su schermo largo il foglio è una colonna a destra: titolo, barre e tasti della scena non devono finirci sotto
    s.querySelectorAll('header *, .key').forEach(e => { if (!sh.contains(e) && hit(e.getBoundingClientRect(), b) && !e.children.length) out.push('SOTTO IL FOGLIO ' + (e.textContent || e.getAttribute('aria-label') || e.tagName).trim().slice(0, 18)); });
    if (app.getAttribute('data-mode') === 'wide') { const st = s.querySelector('.stage3d'); if (st) { const q = st.getBoundingClientRect(); if (Math.abs(q.bottom - A.bottom) > 1 || Math.abs(q.right - A.right) > 1) out.push('LA SCENA NON RIEMPIE LO SCHERMO'); if (Math.abs(b.right - (A.right - 16 * A.width / app.offsetWidth)) > 1.5) out.push('COLONNA FUORI POSTO'); } } }
  const mode = app.getAttribute('data-mode'), want = innerWidth >= 560 && innerWidth >= innerHeight * 1.08 ? 'wide' : innerWidth >= 600 ? 'tall' : 'phone';
  if (mode !== want) out.push('IMPAGINAZIONE ' + mode + ' invece di ' + want);
  if (Math.abs(A.width - innerWidth) > 1.5 && mode !== 'phone') out.push('NON RIEMPIE LA LARGHEZZA ' + A.width.toFixed(0));
  return out.slice(0, 6); }"""

async def main(sizes):
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--directory', APP, '--bind', '127.0.0.1'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.8)
    store = json.dumps({'labs': {'circuiti': {'at': 12, 'far': 13}, 'elettricista': {'at': 10, 'far': 11}, 'pcb': {'at': 10, 'far': 11}}, 'tab': 0})
    bad = 0; n = 0
    try:
        async with async_playwright() as p:
            b = await (p.webkit.launch() if os.environ.get('LOV_BROWSER') == 'webkit' else p.chromium.launch(**({'executable_path': '/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {})))
            for size in sizes:
                w, h = map(int, size.split('x'))
                ctx = await b.new_context(viewport={'width': w, 'height': h}, has_touch=True, is_mobile=True)
                await ctx.add_init_script("try { localStorage.setItem('learnonvolt-v1', %s); } catch (e) {}" % json.dumps(store))
                pg = await ctx.new_page(); errs = []
                pg.on('console', lambda m: m.type == 'error' and errs.append(m.text[:160]))
                pg.on('pageerror', lambda e: errs.append('ERRORE ' + str(e)[:200]))
                async def case(label, url, acts=()):
                    nonlocal bad, n
                    await pg.goto(f'http://127.0.0.1:{PORT}/{url}'); await pg.reload(); await pg.wait_for_timeout(260)
                    try:
                        for a in acts:
                            if a.startswith('@'):            # un punto della scena 3D: @x,y,z   oppure una pausa: @attesa millisecondi
                                if a.startswith('@attesa'): await pg.wait_for_timeout(int(a.split()[1])); continue
                                pt = await pg.evaluate("(q) => LOV3D.project(q[0], q[1], q[2])", [float(v) for v in a[1:].split(',')])
                                await pg.mouse.click(pt['x'], pt['y']); await pg.wait_for_timeout(380); continue
                            await pg.locator(a).first.click(timeout=3000); await pg.wait_for_timeout(820 if 'pins' in a else 380)
                    except Exception as e:
                        bad += 1; n += 1; print(size, label, 'TOCCO FALLITO', a, type(e).__name__); return
                    r = await pg.evaluate(CHECK); n += 1
                    if r or errs: bad += 1; print(size, label, r, errs[:2]); errs.clear()
                for lab, last_lesson in (('circuiti', 12), ('elettricista', 10), ('pcb', 10)):
                    if SOLO and lab != SOLO: continue
                    for s in range(last_lesson + 1):
                        if lab == 'elettricista' and s == 6: continue      # la lezione del deviatore ha la sua schermata: si prova più sotto
                        u = f'#/{lab}?lezione={s}'
                        await case(f'{lab} L{s}', u)
                        cnt = await pg.locator('.pins button[aria-label^="Apri"]').count()
                        sw = await pg.locator('[role=switch]').count(); sg = await pg.locator('[role=group] .key').count()
                        await case(f'{lab} L{s} nomi', u, ['.key >> nth=1'])
                        for k in (range(cnt) if s > 5 else [-1] if cnt else []):      # dalla sesta lezione i punti sono pochi: si aprono tutti
                            last = '.pins button[aria-label^="Apri"] >> nth=%d' % k
                            await case(f'{lab} L{s} pezzo {k}', u, [last])
                            if await pg.locator('section [role=switch]').count(): await case(f'{lab} L{s} pezzo aperto', u, [last, 'section [role=switch]'])
                        if sw: await case(f'{lab} L{s} comando', u, ['[role=switch]'])
                        if await pg.locator('section.glass button:text-is("Scheda")').count(): await case(f'{lab} L{s} scheda dal comando', u, ['section.glass button:text-is("Scheda")'])
                        for k in range(3 if sg else 0):
                            await case(f'{lab} L{s} selettore {k}', u, ['[role=group] .key >> nth=%d' % k])
                            if k and await pg.locator('.pins button[aria-label^="Apri"]').count(): await case(f'{lab} L{s} selettore {k} pezzo', u, ['[role=group] .key >> nth=%d' % k, '.pins button[aria-label^="Apri"] >> nth=-1'])
                if SOLO in ('', 'circuiti'):
                    SW = '[role=switch]'
                    await case('circuiti L7 si scarica', '#/circuiti?lezione=7', [SW, '@attesa 1200'])
                    await case('circuiti L7 scarico', '#/circuiti?lezione=7', [SW, '@attesa 5200'])
                    await case('circuiti L7 ricarica', '#/circuiti?lezione=7', [SW, '@attesa 700', SW])
                    await case('circuiti L7 scarica col pezzo', '#/circuiti?lezione=7', [SW, '@attesa 500', '.pins button[aria-label^="Apri"] >> nth=0'])
                    await case('circuiti L11 in caduta', '#/circuiti?lezione=11', [SW, '@attesa 900'])
                    await case('circuiti L11 caduto', '#/circuiti?lezione=11', [SW, '@attesa 2700'])
                    await case('circuiti L11 risale', '#/circuiti?lezione=11', [SW, '@attesa 2700', SW, '@attesa 1500'])
                    await case('circuiti L11 risalito', '#/circuiti?lezione=11', [SW, '@attesa 2700', SW, '@attesa 5400'])
                    await case('circuiti L11 caduta col pezzo', '#/circuiti?lezione=11', [SW, '@attesa 600', '.pins button[aria-label^="Apri"] >> nth=-1'])
                    await case('circuiti L11 caduto, scheda della bobina', '#/circuiti?lezione=11', [SW, '@attesa 2700', '.pins button[aria-label="Apri la scheda: Bobina"]'])      # i due punti stanno vicini: devono restare toccabili tutti e due
                    await case('circuiti L11 caduto, scheda del magnete', '#/circuiti?lezione=11', [SW, '@attesa 2700', '.pins button[aria-label="Apri la scheda: Magnete"]'])
                    await case('circuiti L11 cambio lezione in caduta', '#/circuiti?lezione=11', [SW, '@attesa 500', 'button[aria-label="Lezione precedente"]'])
                if SOLO in ('', 'elettricista'):
                    SG = '[role=group] .key >> nth=%d'
                    await case('elettricista L7 sovraccarico', '#/elettricista?lezione=7', [SG % 2, '@attesa 600'])
                    await case('elettricista L7 contatore staccato', '#/elettricista?lezione=7', [SG % 2, '@attesa 3100'])
                    await case('elettricista L7 riarmato', '#/elettricista?lezione=7', [SG % 2, '@attesa 3100', SG % 1])
                    await case('elettricista L7 staccato, scheda della presa', '#/elettricista?lezione=7', [SG % 2, '@attesa 3100', '.pins button[aria-label="Apri la scheda: Presa"]'])
                    await case('elettricista L8 dispersione', '#/elettricista?lezione=8', [SG % 1, '@attesa 500'])
                    await case('elettricista L8 differenziale staccato', '#/elettricista?lezione=8', [SG % 1, '@attesa 2500'])
                    await case('elettricista L8 senza terra dopo il guasto', '#/elettricista?lezione=8', [SG % 1, '@attesa 2500', SG % 2])
                    await case('elettricista L9 cucina, linea dedicata', '#/elettricista?lezione=9', [SG % 2, '.pins button[aria-label="Apri la scheda: Linea dedicata"]'])
                    await case('elettricista L10 guasto trovato', '#/elettricista?lezione=10', [SG % 2])
                    await case('elettricista L10 riparato', '#/elettricista?lezione=10', [SG % 2, '.pins button[aria-label^="Morsetto lento"]'])
                    await case('elettricista L10 riparato, al quadro', '#/elettricista?lezione=10', [SG % 2, '.pins button[aria-label^="Morsetto lento"]', SG % 0])
                    await case('elettricista scheda del tester', '#/elettricista?pezzo=tester')
                    await case('elettricista scheda del morsetto', '#/elettricista?pezzo=guasto')
                    await case('elettricista L6 manda al deviatore', '#/elettricista?lezione=6')
                    await case('deviatore già fatto: avanti', '#/elettricista/deviatore', ['section.glass button:has-text("Avanti")'])
                    await case('elettricista L7 indietro: deviatore', '#/elettricista?lezione=7', ['button[aria-label="Lezione precedente"]'])
                if SOLO: await ctx.close(); continue
                await case('home 0', '#/'); await case('home 1', '#/', ['.key >> nth=1']); await case('home 2', '#/', ['.key >> nth=2'])
                await case('deviatore', '#/elettricista/deviatore'); await case('deviatore A', '#/elettricista/deviatore', ['section .key >> nth=0'])
                await case('deviatore scheda', '#/elettricista/deviatore', ['button:has-text("Scheda")'])
                await case('deviatore fine', '#/elettricista/deviatore', ['section .key >> nth=0', 'section .key >> nth=1', 'section .key >> nth=0'])
                await case('atlante', '#/atlante'); await case('percorso', '#/percorso'); await case('percorso azzera', '#/percorso', ['.scroll button.key'])
                await case('banco vuoto', '#/banco'); await case('banco pila', '#/banco', ['[aria-label=Pila]']); await case('banco gomma', '#/banco', ['[aria-label=Gomma]'])
                DRAWER = 'section.glass [role=group][aria-label="Tutti i pezzi"] button:has-text("%s")'
                await case('banco cassetto', '#/banco', ['[aria-label="Tutti i pezzi"]'])
                await case('banco attrezzo bobina', '#/banco', ['[aria-label="Tutti i pezzi"]', DRAWER % 'Bobina'])
                await case('banco attrezzo fotoresistenza', '#/banco', ['[aria-label="Tutti i pezzi"]', DRAWER % 'Fotoresistenza'])
                await case('banco grande', '#/banco', ['header button', 'header button', 'header button'])
                parts = {'h,0,0': {'t': 'BAT', 'v': 9, 'dir': 1}, 'h,2,0': {'t': 'AC', 'v': 6, 'f': 1, 'dir': 1}, 'h,0,1': {'t': 'LAMP', 'v': 9}, 'h,2,1': {'t': 'LED', 'col': 'verde', 'dir': 1}, 'h,0,2': {'t': 'MOT'}, 'h,2,2': {'t': 'PB', 'on': False},
                         'h,0,3': {'t': 'R', 'v': 10000}, 'h,2,3': {'t': 'POT', 'v': 750}, 'v,4,0': {'t': 'LDR', 'dark': False}, 'v,4,1': {'t': 'C', 'v': 1000}, 'v,4,2': {'t': 'D', 'dir': 1}, 'v,0,0': {'t': 'FUSE'}, 'v,3,0': {'t': 'BUZ', 'dir': 1}, 'v,1,0': {'t': 'DV', 'pos': 1}, 'v,2,0': {'t': 'Q', 'dir': 1}}
                await pg.evaluate("(v) => localStorage.setItem('learnonvolt-banco-v1', v)", json.dumps({'items': {k: dict(v, id='p%d' % n) for n, (k, v) in enumerate(parts.items())}, 'n': 40}))
                for k in parts:
                    o, gx, gy = k.split(','); gx = int(gx); gy = int(gy)
                    at = '@%s,%s,2' % ((13 + (gx + 0.5) * 20, 12 + gy * 20) if o == 'h' else (13 + gx * 20, 12 + (gy + 0.5) * 20))
                    await case(f'banco pezzo {parts[k]["t"]}', '#/banco', [at])
                    if parts[k]['t'] in ('MOT', 'LED', 'C', 'Q'): await case(f'banco scheda {parts[k]["t"]}', '#/banco', [at, 'button:has-text("Scheda")'])
                loop = {'h,1,1': {'id': 'e1', 't': 'GEN', 'v': 1500, 'dir': 1}, 'v,1,1': {'id': 'e2', 't': 'W'}, 'v,2,1': {'id': 'e3', 't': 'W'}, 'h,1,2': {'id': 'e4', 't': 'LED', 'col': 'rosso', 'dir': 1}}
                COIL = '@43,32,2'
                for label, last in (('LED', loop['h,1,2']), ('pila', {'id': 'e4', 't': 'BAT', 'v': 9, 'dir': -1}), ('pila girata', {'id': 'e4', 't': 'BAT', 'v': 9, 'dir': 1}), ('filo', {'id': 'e4', 't': 'W'})):
                    await pg.evaluate("(v) => localStorage.setItem('learnonvolt-banco-v1', v)", json.dumps({'items': dict(loop, **{'h,1,2': last}), 'n': 9}))
                    await case(f'banco bobina {label}', '#/banco'); await case(f'banco bobina {label} scelta', '#/banco', [COIL])
                    await case(f'banco bobina {label} in caduta', '#/banco', [COIL, COIL, '@attesa 700'])
                    await case(f'banco bobina {label} caduta', '#/banco', [COIL, COIL, '@attesa 5200'])
                    if label == 'LED': await case('banco LED dopo il lampo', '#/banco', [COIL, COIL, '@attesa 3200', '@53,52,3'])
                await pg.evaluate("() => localStorage.removeItem('learnonvolt-banco-v1')")
                g3 = await pg.evaluate("window.LOV3D && LOV3D.ok ? (LOV3D.debug() || {}).tris || 0 : -1")
                if g3 <= 0: bad += 1; print(size, 'IL 3D NON DISEGNA', g3)
                await ctx.close()
            await b.close()
    finally:
        srv.terminate()
    print('casi', n, 'con problemi', bad)
asyncio.run(main(sys.argv[1:] or ['390x844']))
