"""Passa gli stati dell'app (lezioni, nomi, pezzo a fuoco, elenchi) su più schermi e segnala testo che esce o viene tagliato."""
import asyncio, json, os, subprocess, sys, time
APP = os.environ.get('LOV_APP', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from playwright.async_api import async_playwright
PORT = int(os.environ.get('LOV_PORT', 8768))
SOLO = os.environ.get('LOV_SOLO', '')      # un laboratorio soltanto (circuiti, elettricista, pcb) oppure solo il banco libero (banco), la sezione PCB del banco (scheda) o la breadboard (bread): per riprovare in fretta
CHECK = """() => { const app = document.getElementById('app'), s = app.querySelector('.screen'), out = [];
  const A = app.getBoundingClientRect();
  s.querySelectorAll('*').forEach(e => { if (e.closest('svg') || e.closest('.scroll')) return; const cs = getComputedStyle(e);
    if (e.clientWidth <= 1) return;                      // un titolo che c'è solo per chi ascolta la pagina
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
  // il pannello dei pezzi del banco: nomi interi, tasti grandi abbastanza per un dito, filo e gomma sempre in vista, il resto che scorre nel verso giusto
  const pal = s.querySelector('.pal');
  if (pal) { const bay = pal.querySelector('.bay'), k = A.width / app.offsetWidth, sb = sh.getBoundingClientRect();
    pal.querySelectorAll('button > span').forEach(e => { if (getComputedStyle(e).display !== 'none' && e.scrollWidth > e.clientWidth + 0.5) out.push('NOME TAGLIATO ' + e.textContent); });
    pal.querySelectorAll('button').forEach(e => { const q = e.getBoundingClientRect(); if (q.width / k < 44 || q.height / k < 44) out.push('TASTO PICCOLO ' + e.getAttribute('aria-label')); });
    pal.querySelectorAll('.fix button').forEach(e => { const q = e.getBoundingClientRect(); if (q.left < sb.left - 0.6 || q.right > sb.right + 0.6 || q.bottom > sb.bottom + 0.6 || q.top < sb.top - 0.6) out.push('FERMO FUORI DAL FOGLIO ' + e.getAttribute('aria-label')); });
    const bb = bay.getBoundingClientRect(); if (bb.bottom > sb.bottom + 0.6 || bb.right > sb.right + 0.6 || bb.height / k < 46) out.push('PANNELLO FUORI POSTO');
    if (mode === 'wide' ? bay.scrollWidth > bay.clientWidth + 1 : bay.scrollHeight > bay.clientHeight + 1) out.push('IL PANNELLO SCORRE NEL VERSO SBAGLIATO');
    if (pal.querySelectorAll('button').length !== (s.querySelector('.pcb') ? 22 : s.querySelector('.bread') ? 10 : 26)) out.push('PEZZI NEL PANNELLO ' + pal.querySelectorAll('button').length); }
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
                if os.environ.get('LOV_FULL'): await ctx.add_init_script('window.__lovFull = true;')      # la resa piena anche senza scheda grafica: più lenta
                await ctx.add_init_script("try { localStorage.setItem('learnonvolt-v1', %s); } catch (e) {}" % json.dumps(store))
                pg = await ctx.new_page(); errs = []
                pg.on('console', lambda m: m.type == 'error' and errs.append(m.text[:160]))
                pg.on('pageerror', lambda e: errs.append('ERRORE ' + str(e)[:200]))
                async def case(label, url, acts=()):
                    nonlocal bad, n
                    await pg.goto(f'http://127.0.0.1:{PORT}/{url}'); await pg.reload(); await pg.wait_for_timeout(260)
                    try:
                        for a in acts:
                            if a.startswith('@'):            # un punto della scena 3D: @x,y,z   oppure una pausa: @attesa millisecondi   oppure del codice: @js …
                                if a.startswith('@attesa'): await pg.wait_for_timeout(int(a.split()[1])); continue
                                if a.startswith('@js'): await pg.evaluate(a[4:]); await pg.wait_for_timeout(300); continue
                                pt = await pg.evaluate("(q) => LOV3D.project(q[0], q[1], q[2])", [float(v) for v in a[1:].split(',')])
                                await pg.mouse.click(pt['x'], pt['y']); await pg.wait_for_timeout(380); continue
                            await pg.locator(a).first.click(timeout=3000); await pg.wait_for_timeout(820 if 'pins' in a else 380)
                    except Exception as e:
                        bad += 1; n += 1; print(size, label, 'TOCCO FALLITO', a, type(e).__name__); return
                    r = await pg.evaluate(CHECK); n += 1
                    if r or errs: bad += 1; print(size, label, r, errs[:2]); errs.clear()
                async def many(label, url, items):            # più stati di fila senza ricaricare la pagina: [(nome, codice)]
                    nonlocal bad, n
                    await pg.goto(f'http://127.0.0.1:{PORT}/{url}'); await pg.evaluate("() => localStorage.removeItem('learnonvolt-pcb-v1')"); await pg.reload(); await pg.wait_for_timeout(400)
                    for name, js in items:
                        try: await pg.evaluate(js)
                        except Exception as e: bad += 1; n += 1; print(size, label, name, 'CODICE FALLITO', str(e)[:200]); continue
                        await pg.wait_for_timeout(140); r = await pg.evaluate(CHECK); n += 1
                        if r or errs: bad += 1; print(size, label, name, r, errs[:2]); errs.clear()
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
                if SOLO in ('', 'scheda'):                    # dal circuito al PCB: scelta, pezzi, piste, fabbrica, prova
                    P = 'const P = LOV.__pcb, S = P.S, D = S && S.D, R = { rev: P.state.rev + 1 };'; J = lambda c: '() => { %s %s }' % (P, c); LIB = ['led', 'buio', 'tempo', 'turno', 'caldo', 'rele', 'ponte', 'solare']
                    await many('scheda scelta', '#/banco/pcb', [(k, J(f"P.setState(Object.assign(R, {{ pick: '{k}' }}));")) for k in ['banco', 'vuota'] + LIB])
                    for kit in ('turno', 'ponte', 'rele'):
                        parts = {'turno': 11, 'ponte': 8, 'rele': 4}[kit]
                        await many(f'scheda pezzi {kit}', '#/banco/pcb', [('avvio', J(f"P.start('{kit}');")), ('larga', J('P.grow();')), ('più larga', J('P.grow();'))] + [(f'pezzo {i}', J(f"P.setState(Object.assign(R, {{ sel: D.parts[{i}].id, note: null }}));")) for i in range(parts)] +
                                   [('piste', J("P.go('piste');"))] + [(f'piazzola {i}', J(f"const q = P.L.pads[{i}]; if (q) P.setState(Object.assign(R, {{ pin: q.p.id + '.' + q.i }}));")) for i in range(0, 24, 2)] + [('tracciate', J('Pcb.auto(D); P.done({ pin: null });')), ('pista', J('P.setState(Object.assign(R, { track: 0 }));')), ('pista larga', J('P.redo(0, { w: 1.2 });')), ('pista sotto', J('P.redo(P.state.track == null ? 0 : P.state.track, { side: 1 });')), ('due collegamenti', J("P.setState(Object.assign(R, { track: null, note: null }));"))])
                    notes = ['Tra queste due piazzole non c’è più spazio: togli o sposta una pista vicina.', 'Sopra non c’era posto: la pista scende sotto in un foro di passaggio, una via, e poi risale.', 'Sopra non c’era posto: questa pista passa sotto, da un piedino all’altro. Il piano di massa le si apre attorno.', 'SW1 (piedino 1) e Q1 (collettore) appartengono a due collegamenti diversi: unirli sarebbe un cortocircuito.', 'Prima finisci la fabbrica: la scheda si accende quando i pezzi sono saldati.', 'Qui non c’è posto per girarlo: spostalo, o allarga la scheda.', 'Di qui non si passa: gira al largo, o togli una pista che dà fastidio.', 'Le prossime piste saranno larghe 1,2 mm: per correnti fino a 2,7 ampere.']
                    await many('scheda avvisi', '#/banco/pcb', [('avvio', J("P.start('tempo'); P.go('piste');"))] + [(q[:24], J('P.mark(); P.setState(Object.assign(R, { note: %s }));' % json.dumps(q))) for q in notes])
                    TP = ['BAT', 'LED', 'LAMP', 'BUZ', 'MOT', 'SOL', 'AC', 'EM', 'HEAT', 'RL', 'FUSE', 'R', 'SW', 'PB', 'Q', 'C', 'D', 'POT', 'LDR', 'NTC', 'DV', 'X']
                    await many('scheda vuota', '#/banco/pcb', [('avvio', J("P.start('vuota');"))] + [(f'attrezzo {t}', J(f"P.setState(Object.assign(R, {{ tool: '{t}', sel: null }}));")) for t in TP] + [(f'pezzo {t}', J(f"D.parts = []; D.tracks = []; const z = Pcb.add(D, LOV.banco.make('{t}', 'x'), 8, 10, 0); P.mark(); P.setState(Object.assign(R, {{ tool: null, sel: z.id }}));")) for t in TP[:-1]] + [('piste', J("P.go('piste');")), ('piazzola libera', J("P.setState(Object.assign(R, { pin: D.parts[0].id + '.0' }));"))])
                    await many('scheda fabbrica', '#/banco/pcb', [('avvio', J("P.start('turno'); Pcb.auto(P.S.D); P.go('fabbrica');"))] + [(f'passaggio {k}', J(f"S.n = {k}; P.at = {0.5 if k % 2 else 1}; P.setState(R);")) for k in range(18)] + [('strati', J('S.n = 14; P.at = 1; P.fan = 1; P.setState(Object.assign(R, { open: true }));')), ('elenco', J('P.setState(Object.assign(R, { open: false, list: true }));'))])
                    on = lambda k: J(f"P.start('{k}'); Pcb.auto(P.S.D); P.go('fabbrica'); P.S.n = 17; P.at = 1; P.go('prova');")
                    for kit in LIB: await many(f'scheda accesa {kit}', '#/banco/pcb', [('avvio', on(kit)), ('ferma', J('P.setState(R);'))] + [(f'pezzo {i}', J(f"if (D.parts[{i}]) P.setState(Object.assign(R, {{ sel: D.parts[{i}].id }}));")) for i in range(0, 11, 1 if kit != 'turno' else 3)])
                    await many('scheda che non va', '#/banco/pcb', [('avvio', on('tempo')), ('bruciato', J("const z = D.parts.find((p) => p.t === 'LED'); P.C.B.st[z.id].burnt = true; P.setState(Object.assign(R, { sel: z.id }));")), ('manca', J("D.tracks.splice(0, 1); S.made = P.sign(); P.go('prova');")), ('mancano', J("D.tracks.splice(0, 3); S.made = P.sign(); P.go('prova');")), ('collaudo', J("P.go('fabbrica'); P.S.n = 16; P.at = 1; P.setState(R);"))])
                    await pg.evaluate("() => localStorage.removeItem('learnonvolt-pcb-v1')")
                if SOLO in ('', 'bread'):                     # la breadboard: l'invito, la guida, gli attrezzi, i pezzi scelti, quello che dice quando qualcosa non va
                    ROW = 'abcdefghij'
                    def H(name):
                        if name[0] in '+-': return [{'+1': 0, '-1': 1, '+2': 12, '-2': 13}[name[:2]], int(name[3:]) - 1]
                        return [2 + ROW.index(name[0]), int(name[1:]) - 1]
                    Wr = lambda i, a, b: {'id': 'b%d' % i, 't': 'W', 'a': H(a), 'b': H(b)}
                    It = lambda i, t, a, b, **kw: dict({'id': 'b%d' % i, 't': t, 'a': H(a), 'b': H(b)}, **kw)
                    C = "const c = LOV.__bread, R = () => ({ rev: c.state.rev + 1, sel: null, probe: null, pend: null, hover: null, tool: null, guide: null }); const put = (o) => { for (const k in c.B.items) c.drop(k); Object.assign(c.B.items, o); c.note = null; c.solve(); for (let i = 0; i < 40; i++) Bench.step(c.B, 1 / 240); c.setState(R()); };"
                    JB = lambda code: '() => { %s %s }' % (C, code); PUT = lambda o, more='': JB('put(%s); %s' % (json.dumps(o), more))
                    loop = {'b1': Wr(1, '+1:3', 'a3'), 'b2': It(2, 'R', 'c3', 'c7', v=470), 'b3': It(3, 'LED', 'd7', 'd9', col='verde', dir=1), 'b4': Wr(4, 'a9', '-1:9')}
                    swap = lambda o, k, **kw: {q: (dict(v, **kw) if q == k else v) for q, v in o.items()}
                    less = lambda o, *ks: {q: v for q, v in o.items() if q not in ks}
                    await pg.goto(f'http://127.0.0.1:{PORT}/#/banco/breadboard'); await pg.evaluate("() => localStorage.removeItem('learnonvolt-breadboard-v1')")
                    items = [('invito', '() => {}')]
                    items += [(f'guida {i}', JB(f"c.stepDone = () => false; c.setState(Object.assign(R(), {{ guide: {i} }}));")) for i in range(7)]
                    items += [(f'guida {i} fatta', JB(f"c.stepDone = () => true; c.setState(Object.assign(R(), {{ guide: {i} }}));")) for i in range(7)]
                    items += [('guida, LED girato', JB("delete c.stepDone; put(%s); c.setState(Object.assign(R(), { guide: 5 }));" % json.dumps(swap(less(loop, 'b4'), 'b3', a=H('d9'), b=H('d7'))))),
                              ('guida, prima gamba', JB("c.setState(Object.assign(R(), { guide: 4, tool: 'R', pend: [3, 2] }));")), ('guida, seconda gamba', JB("c.setState(Object.assign(R(), { guide: 4, tool: 'R', pend: [3, 2], hover: [3, 9] }));"))]
                    items += [('vuota', PUT({})), ('acceso', PUT(loop)), ('in trasparenza', PUT(loop, 'c.setState(Object.assign(R(), { xray: true }));')), ('opaca', JB('c.setState(Object.assign(R(), { xray: false }));'))]
                    items += [(f'attrezzo {t}', JB(f"c.setState(Object.assign(R(), {{ tool: '{t}' }}));")) for t in ['W', 'R', 'LED', 'PB', 'BUZ', 'C', 'D', 'LDR', 'Q', 'X']]
                    items += [('prima gamba', JB("c.setState(Object.assign(R(), { tool: 'W', pend: [13, 16] }));")), ('seconda gamba', JB("c.setState(Object.assign(R(), { tool: 'W', pend: [13, 16], hover: [12, 16] }));"))]
                    items += [('avviso: foro occupato', JB("c.setState(Object.assign(R(), { tool: 'LED' })); c.tap(null, { x: LOV.bread.hx(2), y: LOV.bread.hy(2) });")), ('avviso: troppo vicino', JB("c.setState(Object.assign(R(), { tool: 'R' })); c.place('R', [9, 12], [9, 13]);")),
                              ('avviso: troppo lontano', JB("c.setState(Object.assign(R(), { tool: 'LED' })); c.place('LED', [9, 2], [9, 14]);")), ('avviso: transistor nel binario', JB("c.setState(Object.assign(R(), { tool: 'Q' })); c.placeAt('Q', [0, 8]);")),
                              ('avviso: niente posto', JB("c.setState(Object.assign(R(), { tool: 'Q' })); c.placeAt('Q', [5, 5]);")), ('avviso: gomma a vuoto', JB("c.note = null; c.setState(Object.assign(R(), { tool: 'X' })); c.tap(null, { x: LOV.bread.hx(14), y: LOV.bread.hy(9) });")),
                              ('avviso: gomma sulla pila', JB("c.note = null; c.setState(Object.assign(R(), { tool: 'X' })); c.tap('bat', { x: -20, y: -20 });"))]
                    items += [('foro', JB("c.note = null; c.setState(Object.assign(R(), { probe: [6, 4] }));")), ('foro sotto tensione', JB("c.setState(Object.assign(R(), { probe: [6, 2] }));")), ('binario +', JB("c.setState(Object.assign(R(), { probe: [0, 4] }));")),
                              ('binario − in basso', JB("c.setState(Object.assign(R(), { probe: [13, 4] }));")), ('pila', JB("c.setState(Object.assign(R(), { sel: 'bat' }));"))]
                    every = dict(loop, b5={'id': 'b5', 't': 'PB', 'on': False, 'a': [6, 11]}, b6=It(6, 'BUZ', 'g3', 'g6', dir=1), b7=It(7, 'C', 'h8', 'h9', v=4700), b8=It(8, 'D', 'i2', 'i6', dir=1), b9=It(9, 'LDR', 'b13', 'b15', dark=True), b10={'id': 'b10', 't': 'Q', 'dir': 1, 'a': H('j14')})
                    items += [('tutti i pezzi', PUT(every))] + [(f'scelto {k}', JB(f"c.setState(Object.assign(R(), {{ sel: '{k}' }}));")) for k in every] + [('pulsante premuto', JB("c.push('b5');"))]
                    items += [('LED sulla stessa lamella', PUT(swap(loop, 'b3', a=H('d7'), b=H('e7')))), ('cavetto sulla stessa lamella', PUT(dict(loop, b5=Wr(5, 'f16', 'j16')))), ('LED al contrario', PUT(swap(loop, 'b3', a=H('d9'), b=H('d7')))),
                              ('cortocircuito', PUT(dict(loop, b5=Wr(5, '+1:13', '-1:13')))), ('binari in basso senza pila', PUT(swap(loop, 'b4', b=H('-2:9')))), ('manca il +', PUT(less(loop, 'b1'))), ('manca il ritorno', PUT(less(loop, 'b4', 'b3'))),
                              ('gamba sola', PUT(swap(loop, 'b3', a=H('d8'), b=H('d10')))), ('giro aperto', PUT(dict(less(loop, 'b3'), b5=It(5, 'LED', 'g7', 'g9', col='blu', dir=1), b6=Wr(6, 'd7', 'h12'), b7=Wr(7, 'i9', 'e9'), b8=Wr(8, 'j7', 'j12')))),
                              ('cicalino che suona', PUT({'b1': Wr(1, '+1:3', 'a3'), 'b2': It(2, 'BUZ', 'c3', 'c6', dir=1), 'b3': Wr(3, 'a6', '-1:7')})), ('corrente che gira', PUT({'b1': Wr(1, '+1:3', 'a3'), 'b2': It(2, 'R', 'c3', 'c7', v=1000), 'b3': Wr(3, 'a7', '-1:7')})),
                              ('troppa corrente', PUT(swap(loop, 'b2', v=100))), ('LED bruciato', JB("c.B.st.b3.burnt = true; c.B.warn.burnt = true; c.setState(R());")), ('LED bruciato, scelto', JB("c.setState(Object.assign(R(), { sel: 'b3' }));"))]
                    items += [('basetta media', JB('c.renderVals().grow();')), ('basetta lunga', JB('c.renderVals().grow();')), ('svuotata', PUT({}))]
                    await many('breadboard', '#/banco/breadboard', items)
                    await pg.evaluate("() => localStorage.removeItem('learnonvolt-breadboard-v1')")
                if SOLO and SOLO != 'banco': await ctx.close(); continue
                if not SOLO:
                    await case('home 0', '#/'); await case('home 1', '#/', ['.key >> nth=1']); await case('home 2', '#/', ['.key >> nth=2'])
                    await case('deviatore', '#/elettricista/deviatore'); await case('deviatore A', '#/elettricista/deviatore', ['section .key >> nth=0'])
                    await case('deviatore scheda', '#/elettricista/deviatore', ['button:has-text("Scheda")'])
                    await case('deviatore fine', '#/elettricista/deviatore', ['section .key >> nth=0', 'section .key >> nth=1', 'section .key >> nth=0'])
                    await case('atlante', '#/atlante'); await case('percorso', '#/percorso'); await case('percorso azzera', '#/percorso', ['.scroll button.key'])
                await case('banco vuoto', '#/banco'); await case('banco gomma', '#/banco', ['[aria-label=Gomma]']); await case('banco filo', '#/banco', ['[aria-label=Filo]'])
                # ogni pezzo del pannello preso in mano: il suo nome, la sua riga di spiegazione
                TOOLS = ['Pila', 'Cella solare', 'Alternata', 'Bobina col magnete', 'Lampadina', 'LED', 'Cicalino', 'Motorino', 'Interruttore', 'Pulsante', 'Deviatore', 'Relè', 'Resistenza', 'Potenziometro', 'Fotoresistenza', 'Termistore',
                         'Condensatore', 'Diodo', 'Transistor', 'Fusibile', 'Filo caldo', 'Elettrocalamita', 'Voltmetro', 'Amperometro']
                for t in TOOLS: await case(f'banco attrezzo {t}', '#/banco', [f'[aria-label="{t}"]'])
                await case('banco pannello in fondo', '#/banco', ['@js (() => { const b = document.querySelector(".bay"); b.scrollLeft = b.scrollWidth; b.scrollTop = b.scrollHeight; })()'])
                await case('banco grande', '#/banco', ['header button', 'header button', 'header button'])
                async def put(items, size=0): await pg.evaluate("(v) => localStorage.setItem('learnonvolt-banco-v1', v)", json.dumps({'items': {k: dict(v, id='p%d' % n) for n, (k, v) in enumerate(items.items())}, 'n': 60, 'size': size}))
                def spot(k, z=2):
                    o, gx, gy = k.split(','); gx = int(gx); gy = int(gy)
                    return '@%s,%s,%s' % ((13 + (gx + 0.5) * 20, 12 + gy * 20, z) if o == 'h' else (13 + gx * 20, 12 + (gy + 0.5) * 20, z))
                parts = {'h,0,0': {'t': 'BAT', 'v': 9, 'dir': 1}, 'h,2,0': {'t': 'AC', 'v': 6, 'f': 1, 'dir': 1}, 'h,0,1': {'t': 'LAMP', 'v': 9}, 'h,2,1': {'t': 'LED', 'col': 'verde', 'dir': 1}, 'h,0,2': {'t': 'MOT'}, 'h,2,2': {'t': 'PB', 'on': False},
                         'h,0,3': {'t': 'R', 'v': 10000}, 'h,2,3': {'t': 'POT', 'v': 750}, 'v,4,0': {'t': 'LDR', 'dark': False}, 'v,4,1': {'t': 'C', 'v': 1000}, 'v,4,2': {'t': 'D', 'dir': 1}, 'v,0,0': {'t': 'FUSE'}, 'v,3,0': {'t': 'BUZ', 'dir': 1}, 'v,1,0': {'t': 'DV', 'pos': 1}, 'v,2,0': {'t': 'Q', 'dir': 1}}
                await put(parts)
                for k in parts:
                    await case(f'banco pezzo {parts[k]["t"]}', '#/banco', [spot(k)])
                    if parts[k]['t'] in ('MOT', 'LED', 'C', 'Q'): await case(f'banco scheda {parts[k]["t"]}', '#/banco', [spot(k), 'button:has-text("Scheda")'])
                # i pezzi della versione 0.9, appoggiati senza circuito: nome, testo, tasti, scheda
                more = {'h,0,0': {'t': 'SOL', 'sun': 0, 'dir': 1}, 'h,2,0': {'t': 'SOL', 'sun': 1, 'dir': 1}, 'h,4,0': {'t': 'SOL', 'sun': 2, 'dir': -1}, 'h,0,1': {'t': 'NTC', 'hot': False}, 'h,2,1': {'t': 'NTC', 'hot': True}, 'h,4,1': {'t': 'HEAT'},
                        'h,0,2': {'t': 'EM'}, 'h,2,2': {'t': 'V', 'dir': 1}, 'h,4,2': {'t': 'A', 'dir': -1}, 'h,0,3': {'t': 'RL', 'nc': False}, 'h,3,3': {'t': 'RL', 'nc': True}, 'v,6,0': {'t': 'V', 'dir': -1}, 'v,6,2': {'t': 'A', 'dir': 1}}
                await put(more, 1); seen = set()
                for k in more:
                    await case(f'banco pezzo {more[k]["t"]} {k}', '#/banco', [spot(k, 3)])
                    if more[k]['t'] not in seen: seen.add(more[k]['t']); await case(f'banco scheda {more[k]["t"]}', '#/banco', [spot(k, 3), 'button:has-text("Scheda")'])
                await case('banco relè, tocco sul contatto', '#/banco', [spot('h,2,3', 3)]); await case('banco cella: nuvole', '#/banco', [spot('h,0,0', 3), 'section.glass .say button:has-text("Al sole")'])
                await case('banco relè: a riposo chiuso', '#/banco', [spot('h,0,3', 3), 'section.glass .say button:has-text("A riposo")']); await case('banco voltmetro girato', '#/banco', [spot('h,2,2', 3), 'section.glass .say button:has-text("Gira")'])
                # gli stessi pezzi al lavoro: i testi più lunghi escono quando succede qualcosa
                W_ = {'t': 'W'}; B9 = {'t': 'BAT', 'v': 9, 'dir': 1}
                ring = lambda src, load, right=W_: {'h,1,1': src, 'v,1,1': W_, 'v,2,1': right, 'h,1,2': load}
                live = [('cella e motorino', ring({'t': 'SOL', 'sun': 0, 'dir': 1}, {'t': 'MOT'}), 'h,1,1', []), ('cella con le nuvole e LED', ring({'t': 'SOL', 'sun': 1, 'dir': 1}, {'t': 'LED', 'col': 'rosso', 'dir': -1}, {'t': 'R', 'v': 470}), 'h,1,1', []),
                        ('cella al buio', ring({'t': 'SOL', 'sun': 2, 'dir': 1}, {'t': 'LAMP', 'v': 9}), None, []), ('termistore freddo e LED', ring(B9, {'t': 'LED', 'col': 'rosso', 'dir': -1}, {'t': 'NTC', 'hot': False}), 'v,2,1', []),
                        ('termistore caldo e LED', ring(B9, {'t': 'LED', 'col': 'rosso', 'dir': -1}, {'t': 'NTC', 'hot': True}), 'v,2,1', []), ('filo caldo rovente', ring(B9, {'t': 'HEAT'}), 'h,1,2', []),
                        ('filo caldo tiepido', ring({'t': 'BAT', 'v': 4.5, 'dir': 1}, {'t': 'HEAT'}), 'h,1,2', []), ('filo caldo freddo', ring({'t': 'BAT', 'v': 1.5, 'dir': 1}, {'t': 'HEAT'}), 'h,1,2', []),
                        ('elettrocalamita che attira', ring(B9, {'t': 'EM'}), 'h,1,2', ['@attesa 500']), ('elettrocalamita debole', ring({'t': 'BAT', 'v': 1.5, 'dir': 1}, {'t': 'EM'}), 'h,1,2', []), ('elettrocalamita debole, senza scelta', ring({'t': 'BAT', 'v': 1.5, 'dir': 1}, {'t': 'EM'}), None, []),
                        ('voltmetro in fila', ring(B9, {'t': 'LAMP', 'v': 9}, {'t': 'V', 'dir': 1}), 'v,2,1', []), ('voltmetro in fila, senza scelta', ring(B9, {'t': 'LAMP', 'v': 9}, {'t': 'V', 'dir': 1}), None, []),
                        ('voltmetro sulla pila', {'h,1,1': B9, 'v,1,1': W_, 'v,2,1': W_, 'h,1,2': {'t': 'V', 'dir': -1}}, 'h,1,2', []), ('voltmetro al contrario', {'h,1,1': B9, 'v,1,1': W_, 'v,2,1': W_, 'h,1,2': {'t': 'V', 'dir': 1}}, 'h,1,2', []),
                        ('voltmetro su un interruttore aperto', {'h,1,1': B9, 'v,1,1': W_, 'v,2,1': {'t': 'SW', 'on': False}, 'h,1,2': {'t': 'LAMP', 'v': 9}, 'h,2,1': W_, 'h,2,2': W_, 'v,3,1': {'t': 'V', 'dir': 1}}, 'v,3,1', []),
                        ('amperometro in fila', ring(B9, {'t': 'R', 'v': 470}, {'t': 'A', 'dir': 1}), 'v,2,1', []), ('amperometro al contrario', ring(B9, {'t': 'R', 'v': 470}, {'t': 'A', 'dir': -1}), 'v,2,1', []),
                        ('amperometro in corto', ring(B9, {'t': 'A', 'dir': 1}), None, []), ('amperometro in corto, scelto', ring(B9, {'t': 'A', 'dir': 1}), 'h,1,2', [])]
                for label, items, pick, extra in live:
                    await put(items); await case('banco ' + label, '#/banco', ['@attesa 350'] + ([spot(pick, 3)] if pick else []) + extra)
                # con l'alternata le spiegazioni sono altre, e più lunghe: si aspetta un'onda intera
                AC_ = {'t': 'AC', 'v': 6, 'f': 1, 'dir': 1}; R4 = {'t': 'R', 'v': 470}; WAVE = '@attesa 2300'
                for label, items, pick in [('LED', ring(AC_, {'t': 'LED', 'col': 'rosso', 'dir': 1}, R4), 'h,1,2'), ('LED senza resistenza', ring(AC_, {'t': 'LED', 'col': 'rosso', 'dir': 1}), 'h,1,2'), ('diodo', ring(AC_, R4, {'t': 'D', 'dir': 1}), 'v,2,1'), ('lampadina', ring(AC_, {'t': 'LAMP', 'v': 9}), 'h,1,2'),
                                          ('cicalino', ring(AC_, {'t': 'BUZ', 'dir': 1, 'mute': True}), 'h,1,2'), ('motorino', ring(AC_, {'t': 'MOT'}), 'h,1,2'), ('condensatore', ring(AC_, {'t': 'C', 'v': 1000}, R4), 'h,1,2'), ('resistenza', ring(AC_, R4), 'h,1,2'), ('filo caldo', ring(AC_, {'t': 'HEAT'}), 'h,1,2'),
                                          ('elettrocalamita', ring(AC_, {'t': 'EM'}), 'h,1,2'), ('relè', {'h,0,1': {'t': 'RL', 'nc': False}, 'v,0,1': W_, 'h,0,2': AC_, 'v,1,1': W_}, 'h,0,1'), ('voltmetro', dict(ring(AC_, R4), **{'v,1,2': W_, 'v,2,2': W_, 'h,1,3': {'t': 'V', 'dir': 1}}), 'h,1,3'),
                                          ('amperometro', ring(AC_, R4, {'t': 'A', 'dir': 1}), 'v,2,1'), ('nessuna scelta', ring(AC_, R4), None)]:
                    await put(items); await case('banco alternata: ' + label, '#/banco', ['@attesa 300'] + ([spot(pick, 3)] if pick else []) + [WAVE])
                await put(ring(B9, R4)); await case('banco svuotato, si può rimettere', '#/banco', ['section.glass .say button:has-text("Svuota il banco")']); await put(ring(B9, R4)); await case('banco rimesso com’era', '#/banco', ['section.glass .say button:has-text("Svuota il banco")', 'section.glass .say button:has-text("Rimetti")'])
                rl = {'v,0,1': B9, 'h,0,1': {'t': 'SW', 'on': True}, 'h,1,1': {'t': 'RL', 'nc': False}, 'v,2,1': W_, 'h,1,2': W_, 'h,0,2': W_, 'v,3,1': W_, 'h,3,2': B9, 'v,4,1': {'t': 'LAMP', 'v': 9}}
                await put(rl, 1); await case('banco relè scattato', '#/banco', ['@attesa 400', spot('h,1,1', 3)]); await case('banco relè scattato, senza scelta', '#/banco', ['@attesa 400'])
                await put(dict(rl, **{'h,1,1': {'t': 'RL', 'nc': True}}), 1); await case('banco relè a riposo chiuso, scattato', '#/banco', ['@attesa 400', spot('h,1,1', 3)]); await case('banco relè a riposo chiuso, rilasciato', '#/banco', ['@attesa 300', spot('h,0,1'), '@attesa 400', spot('h,1,1', 3)])
                await put(dict(rl, **{'v,0,1': {'t': 'BAT', 'v': 1.5, 'dir': 1}}), 1); await case('banco relè debole', '#/banco', ['@attesa 400', spot('h,1,1', 3)]); await case('banco relè debole, senza scelta', '#/banco', ['@attesa 400'])
                await put({'v,0,0': B9, 'h,0,1': W_, 'h,1,1': {'t': 'RL', 'nc': True}, 'v,2,1': W_, 'h,2,2': W_, 'v,3,1': W_, 'v,4,0': W_, 'h,3,0': W_, 'h,2,0': W_, 'h,1,0': W_, 'h,0,0': W_}, 1)
                await case('banco relè che vibra', '#/banco', ['@attesa 900', spot('h,1,1', 3), '@attesa 500'])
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
