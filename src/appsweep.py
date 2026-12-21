"""Passa gli stati dell'app (lezioni, nomi, pezzo a fuoco, elenchi) su più schermi e segnala testo che esce o viene tagliato."""
import asyncio, json, os, subprocess, sys, time
APP = os.environ.get('LOV_APP', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from playwright.async_api import async_playwright
PORT = 8768
CHECK = """() => { const app = document.getElementById('app'), s = app.querySelector('.screen'), out = [];
  const A = app.getBoundingClientRect();
  s.querySelectorAll('*').forEach(e => { if (e.closest('svg') || e.closest('.scroll')) return; const cs = getComputedStyle(e);
    if (cs.overflow !== 'visible' && (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1) && e !== s.firstElementChild) out.push('ESCE ' + e.tagName + ' ' + (e.textContent || '').trim().slice(0, 26)); });
  const sh = s.querySelector('section.glass');
  if (sh) { const b = sh.getBoundingClientRect(); sh.querySelectorAll('*').forEach(e => { const q = e.getBoundingClientRect(); if (q.width && (q.bottom > b.bottom + 0.6 || q.right > b.right + 0.6 || q.left < b.left - 0.6)) out.push('FUORI DAL FOGLIO ' + e.tagName + ' ' + (e.textContent || '').trim().slice(0, 22)); });
    // i blocchi del foglio non si devono sovrapporre in verticale
    const kids = [...sh.children].filter(e => e.getBoundingClientRect().height > 0);
    for (let i = 1; i < kids.length; i++) { const p = kids[i - 1].getBoundingClientRect(), q = kids[i].getBoundingClientRect(); if (q.top < p.bottom - 0.6) out.push('SOVRAPPOSTI ' + (kids[i].textContent || '').trim().slice(0, 20)); }
    const flex = sh.querySelector('[aria-live]'); if (flex) { const ks = [...flex.children]; for (let i = 1; i < ks.length; i++) { const p = ks[i - 1].getBoundingClientRect(), q = ks[i].getBoundingClientRect(); if (q.top < p.bottom - 0.6) out.push('TESTO SUI COMANDI ' + (ks[i].textContent || '').trim().slice(0, 20)); } } }
  s.querySelectorAll('.cam button > span:last-child').forEach(e => { if (!e.textContent.trim()) return; const q = e.getBoundingClientRect(); if (q.left < A.left + 2 || q.right > A.right - 2) out.push('ETICHETTA ' + e.textContent); });
  // i tasti non devono finire sotto il foglio o fuori dallo schermo
  s.querySelectorAll('.key').forEach(e => { const q = e.getBoundingClientRect(); if (q.width && (q.left < A.left - 0.6 || q.right > A.right + 0.6 || q.bottom > A.bottom + 0.6 || q.top < A.top - 0.6) && !e.closest('.scroll')) out.push('TASTO FUORI ' + (e.textContent || e.getAttribute('aria-label') || '').trim().slice(0, 18)); });
  const nomi = [...s.querySelectorAll('.key')].find(e => e.textContent.trim() === 'Nomi');
  if (nomi && sh) { const q = nomi.getBoundingClientRect(), b = sh.getBoundingClientRect(); if (q.bottom > b.top + 0.6) out.push('NOMI SUL FOGLIO'); }
  return out.slice(0, 6); }"""

async def main(sizes):
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--directory', APP, '--bind', '127.0.0.1'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.8)
    store = json.dumps({'labs': {k: {'at': 5, 'far': 6} for k in ('circuiti', 'elettricista', 'pcb')}, 'tab': 0})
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
                    for a in acts:
                        await pg.locator(a).first.click(timeout=3000); await pg.wait_for_timeout(820 if 'cam' in a else 380)
                    r = await pg.evaluate(CHECK); n += 1
                    if r or errs: bad += 1; print(size, label, r, errs[:2]); errs.clear()
                for lab in ('circuiti', 'elettricista', 'pcb'):
                    for s in range(6):
                        u = f'#/{lab}?lezione={s}'
                        await case(f'{lab} L{s}', u)
                        await case(f'{lab} L{s} nomi', u, ['.key >> nth=1'])
                        cnt = await pg.locator('.cam button[aria-label^="Apri"]').count()
                        if cnt: await case(f'{lab} L{s} pezzo', u, ['.cam button[aria-label^="Apri"] >> nth=-1'])
                        if await pg.locator('[role=switch]').count(): await case(f'{lab} L{s} comando', u, ['[role=switch]'])
                        if await pg.locator('[role=group] .key').count(): await case(f'{lab} L{s} selettore', u, ['[role=group] .key >> nth=0'])
                await case('home 0', '#/'); await case('home 1', '#/', ['.key >> nth=1']); await case('home 2', '#/', ['.key >> nth=2'])
                await case('deviatore', '#/elettricista/deviatore'); await case('deviatore A', '#/elettricista/deviatore', ['section .key >> nth=0'])
                await case('deviatore fine', '#/elettricista/deviatore', ['section .key >> nth=0', 'section .key >> nth=1', 'section .key >> nth=0'])
                await case('atlante', '#/atlante'); await case('percorso', '#/percorso'); await case('percorso azzera', '#/percorso', ['.scroll button.key'])
                await ctx.close()
            await b.close()
    finally:
        srv.terminate()
    print('casi', n, 'con problemi', bad)
asyncio.run(main(sys.argv[1:] or ['390x844']))
