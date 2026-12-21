"""Compone l'app LearnOnVolt (pagina unica + file per installarla) a partire dalle stesse scene e dagli stessi modelli della tela.

    python3 src/app.py [cartella di uscita] [--senza-immagini]

Senza cartella scrive in quella sopra src/. Le immagini (icone, anteprima) si rifanno con Chrome tramite Playwright;
con --senza-immagini restano quelle che ci sono.

Schermate: Home, i tre laboratori, la lezione del deviatore, Atlante, Percorso. Il motore è appsrc/runtime.js.
"""
import json, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B
import scenes as S
import brand
import logo as LG
from iso3d import build as scene

ARGS = [x for x in sys.argv[1:] if not x.startswith('--')]
OUT = os.path.abspath(ARGS[0] if ARGS else os.path.join(HERE, '..'))       # nel repository: la cartella sopra src/
SITE = 'https://blfrlrnz.github.io/LearnonVolt/'
LABS = [('Lab-Circuiti', 'circuiti', 'Circuiti', 'Circuiti'), ('Lab-Elettricista', 'elettricista', 'Elettricista', 'Elettricista'), ('Lab-PCB', 'pcb', 'Schede', 'Schede e PCB')]
ENV = {'circuiti': 'Un banco di lavoro: pila, fili, componenti.', 'elettricista': 'La stanza di una casa: dal contatore alla luce.', 'pcb': 'Una scheda che nasce strato dopo strato.'}
SCENES = {'circuiti': 'banco', 'elettricista': 'casa', 'pcb': 'scheda'}
AFTER = {'circuiti': ('#/percorso', 'Vedi il percorso'), 'elettricista': ('#/elettricista/deviatore', 'Prossima lezione'), 'pcb': ('#/percorso', 'Vedi il percorso')}
# i pezzi che sono comandi non hanno una scheda nel laboratorio: nell'Atlante serve comunque una riga
ACT_DESC = {('circuiti', 'interruttore'): 'Apre o chiude l’anello del circuito: aperto, la corrente si ferma dappertutto.',
            ('elettricista', 'interruttore'): 'Interrompe la fase prima della lampada: a luce spenta al portalampada non arriva tensione.',
            ('pcb', 'morsetto'): 'Porta sulla scheda i 5 volt dell’alimentazione: da qui partono le piste.'}
VERSION = '0.3'
FH, FB, KEY, KEYY = B.FH, B.FB, B.KEY, B.KEYY
HI, MID, LOW = '#F4F2EC', '#C6C8CC', '#979BA3'
GRAPH = 'radial-gradient(120% 46% at 50% 0%,#2B2F36 0%,#17191D 62%,#0E0F12 100%)'
GEDGE = '#0E0F12'
ICON_GO = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex:none;color:#979BA3"><path d="m9 5 7 7-7 7"></path></svg>'
ICON_OK = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12.5 4.5 4.5L19 7.5"></path></svg>'
JS = lambda x: json.dumps(x, ensure_ascii=False)


def once(s, old, new):
    assert s.count(old) == 1, (s.count(old), old[:90])
    return s.replace(old, new)


def block(kind, name, body, **meta):
    attrs = ''.join(f' data-{k}="{v}"' for k, v in meta.items())
    assert '</script' not in body
    return f'<script type="text/x-lov" data-kind="{kind}" data-name="{name}"{attrs}>{body.strip()}</script>\n'


# ---------------------------------------------------------------------------
# I LABORATORI
# ---------------------------------------------------------------------------
def lab_body():
    t = B.LAB_BODY
    t = once(t, 'width:390px;height:844px;overflow:hidden;background:@@BG@@', 'width:390px;height:100%;overflow:hidden;background:@@BG@@')
    a = t.index('<div class="cam" ')
    b = t.index('@@SPOTS@@\n</div>') + len('@@SPOTS@@\n</div>')
    t = t[:a] + STAGE + '\n<div class="pins" style="position:absolute;left:0;top:0;right:0;bottom:@@VB@@px;pointer-events:none">\n@@SPOTS@@\n</div>' + t[b:]
    t = once(t, 'Tocca i punti nella scena per conoscere i pezzi.', 'Trascina per girare la scena. Tocca un pezzo per esplorarlo.')
    chips = '<div style="margin-top:auto;padding-top:10px;display:flex;flex-wrap:wrap;gap:8px">'
    a = t.index(chips)
    b = t.index('</div>', t.index('</sc-for>', a)) + len('</div>')
    opener = ('<sc-if value="{{ pOpenable }}" hint-placeholder-val="{{ false }}"><button type="button" role="switch" aria-checked="{{ pOpen }}" onClick="{{ pToggle }}" class="key" '
              'style="@@KEY@@;width:100%;height:52px;margin-top:auto;padding:0 10px 0 14px;justify-content:space-between;text-align:left">'
              '<span style="font:600 17px/20px @@FB@@">{{ pOpenLabel }}</span>' + B.rocker('po') + '</button></sc-if>')
    t = t[:a] + '<sc-if value="{{ pChipsOn }}" hint-placeholder-val="{{ true }}">' + t[a:b] + '</sc-if>' + opener + t[b:]
    nomi = '<button type="button" aria-pressed="{{ namesOn }}" onClick="{{ toggleNames }}"'
    a = t.index(nomi)
    b = t.index('</button>', a) + len('</button>')
    hint = ('<sc-if value="{{ isPiece }}" hint-placeholder-val="{{ false }}"><span style="position:absolute;right:14px;bottom:@@NB@@px;height:44px;box-sizing:border-box;display:flex;align-items:center;padding:0 14px;'
            'border-radius:13px;background:rgba(17,19,23,.62);font:500 15px/20px @@FB@@;color:#C6C8CC;pointer-events:none">Trascina per girarlo</span></sc-if>')
    t = t[:a] + '<sc-if value="{{ isLesson }}" hint-placeholder-val="{{ true }}">' + t[a:b] + '</sc-if>' + hint + t[b:]
    t = once(t, 'left:0;top:0;width:390px;height:@@STH@@px;pointer-events:none;background:radial-gradient(80% 64%', 'left:0;right:0;top:0;bottom:@@VB@@px;pointer-events:none;background:radial-gradient(80% 64%')
    t = once(t, 'position:absolute;right:14px;top:@@NTOP@@px;', 'position:absolute;right:14px;bottom:@@NB@@px;')
    assert t.count('@@NB@@') == 2
    t = once(t, 'href="Home.dc.html"', 'href="#/"')
    t = once(t, '<a href="@@AFTER@@" class="key"', '<a href="@@AFTER@@" onClick="{{ fin }}" class="key"')
    t = once(t, f'<button type="button" class="key" style="@@KEY@@;height:54px;padding:0 18px;font:600 18px/22px @@FH@@">Atlante</button>',
             f'<a href="#/atlante" class="key" style="@@KEY@@;height:54px;padding:0 18px;font:600 18px/22px @@FH@@">Atlante</a>')
    return t


STAGE = '<div class="stage3d" data-keep="1" style="position:absolute;left:0;top:0;right:0;bottom:@@VB@@px"></div>'
SPOTS3D = once(once(once(B.SPOTS, 'white-space:nowrap;padding:3px 9px;', 'white-space:nowrap;pointer-events:none;padding:3px 9px;'), 'left:{{sp.left}};top:{{sp.top}};', 'left:0;top:0;pointer-events:auto;'),
               '<button type="button" aria-label="{{ sp.aria }}"', '<button type="button" data-at="{{ sp.at }}" aria-label="{{ sp.aria }}"')
NO3D = ("function no3d(host) { const s = host.querySelector('.stage3d'); if (s && !s.firstChild) { const p = document.createElement('p'); "
        "p.textContent = 'Su questo dispositivo la scena 3D non parte.'; p.style.cssText = 'position:absolute;left:24px;right:24px;top:38%;margin:0;text-align:center;font:500 17px/24px Barlow,Arial,sans-serif;color:#C6C8CC'; s.appendChild(p); } }\n")


def lab_js():
    t = B.LAB_JS
    t = once(t, "return { aria: p.act ? p.aria : 'Apri la scheda: ' + p.name, left: p.x + 'px', top: p.y + 'px',", "return { id: p.id, at: p.tag || p.id, aria: p.act ? p.aria : 'Apri la scheda: ' + p.name,")
    t = once(t, "v.toggleNames = () => this.setState({ names: !st.names });\nreturn v;\n}\n}", """v.toggleNames = () => this.setState({ names: !st.names });
if (st.f) v.spots = [];
this.__v = v; this.__acts = acts;
return v;
}
afterDraw(host) {
if (this.props && this.props.anteprima) return;
const st = this.state;
if (!window.LOV3D || !LOV3D.mount(host.querySelector('.stage3d'), SCENE, host.querySelector('.pins'), { top: 84, bottom: 30, onPick: (tag) => this.pick(tag) })) { no3d(host); return; }
LOV3D.set(this.__v);
const fp = st.f ? PIECES.find((p) => p.id === st.f) : null;
LOV3D.focus(fp ? (fp.tag || fp.id) : null);
LOV3D.sync();
}
pick(tag) {
const st = this.state, s = st.s;
const p = PIECES.find((q) => (q.tag || q.id) === tag && s >= q.from && (!q.until || s <= q.until));
if (!p) return;
if (p.act) { const f = this.__acts && this.__acts[p.act]; if (f) f(); } else if (st.f !== p.id) this.setState({ f: p.id, k: st.k + 1, op: false });
}
}""")
    t = once(t, "this.state = { s: @@INIT@@, sw: true, r: 1, pw: true, bk: false, names: false, f: null, k: 0 };",
             """const q = props || {}, far = LOV.far(ID);
let s0 = q.anteprima ? Math.max(0, Math.min(5, q.lezione | 0)) : q.lezione != null ? Math.max(0, Math.min(5, far, q.lezione | 0)) : Math.min(5, LOV.at(ID)), f0 = null;
const pz = q.pezzo ? PIECES.find((p) => p.id === q.pezzo && !p.act && p.from <= far) : null;
if (pz) { s0 = Math.max(pz.from, Math.min(s0, pz.until || 5)); f0 = pz.id; }
if (!q.anteprima) LOV.reach(ID, s0);
this.state = { s: s0, sw: true, r: 1, pw: true, bk: false, names: false, f: f0, k: 0, op: false };""")
    t = once(t, "tap: p.act ? acts[p.act] : () => this.setState({ f: on ? null : p.id, k: st.k + 1 }) };", "tap: p.act ? acts[p.act] : () => this.setState({ f: on ? null : p.id, k: st.k + 1, op: false }) };")
    t = once(t, "v.close = () => this.setState({ f: null, k: st.k + 1 }); }", """v.close = () => this.setState({ f: null, k: st.k + 1, op: false });
v.pOpenable = !!fp.apri; v.pChipsOn = !fp.apri; v.pOpen = String(!!st.op); v.pOpenLabel = fp.apri ? fp.apri + (st.op ? ': aperto' : ': chiuso') : '';
v.pToggle = () => this.setState({ op: !st.op });
if (fp.apri && st.op) v.pText = fp.aperto;
v.poA = 'O'; v.poB = 'I'; v.pooBg = st.op ? '#1B1D22' : '#3B4048'; v.pooFg = st.op ? '#6F747C' : '#F4F2EC'; v.poiBg = st.op ? '#FFC918' : '#1B1D22'; v.poiFg = st.op ? '#1A1300' : '#6F747C'; }
v.xo = fp && st.op ? 1 : 0; v.xc = v.xo ? 0 : 1;""")
    t = once(t, 'const P = @@PIECES@@;', 'const P = PIECES;')
    t = once(t, "const jump = (n) => this.setState({ s: n, f: null, k: st.k + 1, sw: true, pw: true });",
             "const jump = (n) => { LOV.reach(ID, n); this.setState({ s: n, f: null, k: st.k + 1, sw: true, pw: true }); };")
    t = once(t, "v.nextLink = @@HASAFTER@@ && s === 5; v.nextBtn = !v.nextLink;", "v.nextLink = s === 5; v.nextBtn = !v.nextLink; v.fin = () => LOV.finish(ID, 5);")
    return t


def labs():
    blocks, logic, data = '', '', []
    for key, lid, tab, name in LABS:
        c = B.LABS[key]
        w = B.WORLD[c['world']]
        sc, defs, body = scene(c['scene'], 390, B.STH, box=B.BOX, prefix=c['prefix'])
        pieces = []
        for p in c['pieces']:
            X, Y = sc.P(*S.SPOTS[c['spots']][p.get('at', p['id'])], track=False)
            q = dict(id=p['id'], x=round(X, 1), y=round(Y, 1), side=p['side'], name=p['name'])
            q['from'] = p['frm']
            for k in ('until', 'act', 'aria', 'full', 'desc', 'chips'):
                if k in p:
                    q[k] = p[k]
            if 'at' in p:
                q['tag'] = p['at']
            for k in ('apri', 'aperto'):
                if k in p:
                    q[k] = p[k]
            pieces.append(q)
        html = B.fill(lab_body(), BG=w['bg'], EDGE=w['edge'], EDGE0=B.rgba0(w['edge']), INK=w['ink'], NAME=c['name'], STH=B.STH, SH=B.SH, NB=B.SH + 12, VB=B.SH - 24,
                      SPOTS=SPOTS3D, METERS=B.METERS, ROCKER=B.rocker('sw'), LED=B.LED.replace('@@O@@', 'o'),
                      KEY=KEY, KEYY=KEYY, SHEET=B.SHEET, H2=B.H2, TXT=B.TXT, CTAF=B.CTA_FONT, BACK=B.ICON_BACK, PIN=B.ICON_PIN, FH=FH, FB=FB,
                      AFTER=AFTER[lid][0], AFTERLABEL=AFTER[lid][1])
        blocks += block('screen', 'lab-' + lid, html, title=name, edge=w['edge'])
        js = B.fill(lab_js(), LESSONS=JS(c['lessons']), TOTAL=c['total'], INK=w['ink'], LOGIC=c['logic'], LCDJS=B.LCD_JS, CY=280)
        logic += f"(function () {{\nconst ID = '{lid}', SCENE = '{SCENES[lid]}';\nconst PIECES = {JS(pieces)};\n{js}\nLOV.logic['lab-{lid}'] = Component;\n}})();\n"
        full = B.LISTS[name]
        assert [t for t, _ in full[:5]] == [l['t'] for l in c['lessons'][1:]], name
        atl = [dict(id=p['id'], name=p.get('full', p['name']), desc=p.get('desc') or ACT_DESC[(lid, p['id'])], frm=p['frm'], act=bool(p.get('act'))) for p in c['pieces']]
        data.append(dict(id=lid, scene=SCENES[lid], tab=tab, name=name, env=ENV[lid], total=c['total'], titles=[t for t, _ in full], pieces=atl, **w))
    return blocks, logic, data


# ---------------------------------------------------------------------------
# LA LEZIONE DEL DEVIATORE
# ---------------------------------------------------------------------------
def pin3d(at, aria, tap):
    return once(once(B.pin(0, 0, aria, tap, 'ring'), '<button type="button" aria-label=', f'<button type="button" data-at="{at}" aria-label='), 'left:0px;top:0px;', 'left:0;top:0;pointer-events:auto;')


def deviatore():
    sth, sh = 440, 434
    w = B.WORLD['blue']
    bars = ''.join(f'<span style="flex:1;height:4px;border-radius:2px;background:{w["ink"] if i < 5 else "#FFFFFF" if i == 5 else "rgba(255,255,255,.2)"}"></span>' for i in range(10))
    t = B.LEZ_BODY
    t = once(t, 'width:390px;height:844px;overflow:hidden;background:@@BG@@', 'width:390px;height:100%;overflow:hidden;background:@@BG@@')
    a = t.index('<div style="position:absolute;left:0;top:0;width:390px;height:@@STH@@px">\n@@SVG@@')
    b = t.index('@@PINB@@\n</div>') + len('@@PINB@@\n</div>')
    t = t[:a] + STAGE + '\n<div class="pins" style="position:absolute;left:0;top:0;right:0;bottom:@@VB@@px;pointer-events:none">\n@@PINA@@\n@@PINB@@\n</div>' + t[b:]
    t = once(t, 'left:0;top:0;width:390px;height:@@STH@@px;pointer-events:none;background:radial-gradient(80% 64%', 'left:0;right:0;top:0;bottom:@@VB@@px;pointer-events:none;background:radial-gradient(80% 64%')
    t = once(t, 'href="Lab-Elettricista.dc.html"', 'href="#/elettricista"')
    t = once(t, '<button type="button" aria-label="Passo precedente" class="key" style="@@KEY@@;width:54px;height:54px;flex:none">@@BACK@@</button>',
             '<a href="#/elettricista?lezione=5" aria-label="Lezione precedente" class="key" style="@@KEY@@;width:54px;height:54px;flex:none">@@BACK@@</a>')
    t = once(t, '<button type="button" disabled="{{ notDone }}" class="key"', '<button type="button" disabled="{{ notDone }}" onClick="{{ avanti }}" class="key"')
    html = B.fill(t, BG=w['bg'], EDGE=w['edge'], INK=w['ink'], STH=sth, SH=sh, VB=sh - 24, BARS=bars,
                  PINA=pin3d('A', 'Deviatore A sulla parete: premi per scambiarlo', 'toggleA'),
                  PINB=pin3d('B', 'Deviatore B sulla parete: premi per scambiarlo', 'toggleB'),
                  METERS=B.METERS, ROCKA=B.rocker('a'), ROCKB=B.rocker('b'), C11=B.cell('c11'), C12=B.cell('c12'), C21=B.cell('c21'), C22=B.cell('c22'),
                  KEY=KEY, KEYY=KEYY, SHEET=B.SHEET, H2=B.H2, TXT=B.TXT, CTAF=B.CTA_FONT, BACK=B.ICON_BACK, X=B.ICON_X, FH=FH, FB=FB)
    js = B.fill(B.LEZ_JS, LCDJS=B.LCD_JS, INK=w['ink'])
    js = once(js, "this.state = { a: 1, b: 1, seen: { '11': true } };", "this.state = { a: 1, b: 1, seen: { '11': true } };\nLOV.reach('elettricista', 6);")
    js = once(js, "return v;\n}\n}", """v.avanti = () => { LOV.finish('elettricista', 6); LOV.go('#/percorso'); };
this.__v = v;
return v;
}
afterDraw(host) {
const v = this.__v;
if (!window.LOV3D || !LOV3D.mount(host.querySelector('.stage3d'), 'dev', host.querySelector('.pins'), { top: 84, bottom: 30, onPick: (tag) => { if (tag === 'A') v.toggleA(); else if (tag === 'B') v.toggleB(); } })) { no3d(host); return; }
LOV3D.set(v); LOV3D.focus(null); LOV3D.sync();
}
}""")
    return (block('screen', 'deviatore', html, title='Il deviatore', edge=w['edge']),
            f"(function () {{\n{js}\nLOV.logic['deviatore'] = Component;\n}})();\n")


# ---------------------------------------------------------------------------
# HOME
# ---------------------------------------------------------------------------
ICON_BENCH = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="M3 8h18v4H3zM6 12v8M18 12v8"></path></svg>'


def nav(cur):
    items = [('#/', B.ICON_LABS, 'Laboratori'), ('#/banco', ICON_BENCH, 'Banco'), ('#/atlante', B.ICON_BOOK, 'Atlante'), ('#/percorso', B.ICON_BARS, 'Percorso')]
    out = ''
    for i, (href, icon, label) in enumerate(items):
        on = i == cur
        out += (f'<a href="{href}"{" aria-current=\"page\"" if on else ""} style="height:48px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;'
                f'font:600 13px/16px {FB};color:{HI if on else LOW};text-decoration:none">{icon}{label}</a>')
    return out


def home():
    t = B.HOME_BODY
    t = once(t, 'width:390px;height:844px;overflow:hidden;background:{{ bg }}', 'width:390px;height:100%;overflow:hidden;background:{{ bg }}')
    a = t.index('<div style="position:absolute;left:0;top:0;width:390px;height:570px">')
    b = t.index('<div aria-hidden="true" style="position:absolute;left:0;top:0;width:390px;height:570px;pointer-events:none;background:{{ vig }}"></div>')
    stage = '<div class="stage3d" data-keep="1" style="position:absolute;left:0;top:0;right:0;bottom:268px"></div>\n'
    t = t[:a] + stage + t[b:]
    t = once(t, 'left:0;top:0;width:390px;height:570px;pointer-events:none;background:{{ vig }}', 'left:0;right:0;top:0;bottom:268px;pointer-events:none;background:{{ vig }}')
    t = once(t, '>5 lezioni su 32</span>', '>{{ total }}</span>')
    t = once(t, '<div style="margin-top:auto">', '<div class="go" style="margin-top:auto">')      # su schermo largo il tasto sta sotto il testo, non in fondo
    a = t.index('<sc-if value="{{ is0 }}" hint-placeholder-val="{{ true }}"><a href="Lab-Circuiti.dc.html"')
    b = t.index('</div>\n<nav aria-label="Sezioni"')
    t = t[:a] + '<a href="{{ href }}" class="key" style="@@KEYY@@;height:54px;@@CTAF@@">{{ cta }}</a>\n' + t[b:]
    t = once(t, 'border-top:1px solid rgba(255,255,255,.1);display:grid;grid-template-columns:repeat(3, minmax(0, 1fr))">', 'border-top:1px solid rgba(255,255,255,.1);display:grid;grid-template-columns:repeat(4, minmax(0, 1fr))">')
    a = t.index('<a href="Home.dc.html" aria-current="page"')
    b = t.index('</nav>')
    t = t[:a] + nav(0) + '\n' + t[b:]
    html = B.fill(t, LED=B.LED.replace('@@O@@', 'o'), KEY=KEY, KEYY=KEYY, SHEET=B.SHEET, CTAF=B.CTA_FONT, FH=FH, FB=FB,
                  WORDMARK=brand.wordmark('h1', 'margin:0;font-size:30px;line-height:32px'))
    assert 'dc.html' not in html and '@@' not in html
    js = """(function () {
class Component extends DCLogic {
constructor(props) {
super(props);
this.state = { i: LOV.tab() };
}
renderVals() {
const i = this.state.i, LABS = LOV.data, lab = LABS[i];
const far = LOV.far(lab.id), done = LOV.done(lab.id), at = LOV.at(lab.id), avail = LOV.avail(lab.id), started = far > 0;
const all = LABS.reduce((n, l) => n + LOV.done(l.id), 0), sum = LABS.reduce((n, l) => n + l.total, 0);
const resume = Math.max(1, Math.min(at || done + 1, avail)), review = done >= avail;
LOV.tint(lab.edge);
return this.__v = {
bg: lab.bg, vig: 'radial-gradient(80% 62% at 50% 52%,rgba(0,0,0,0) 56%,' + lab.edge + ' 100%)', ink: lab.ink,
name: lab.name, env: lab.env,
total: all === 1 ? '1 lezione su ' + sum : all + ' lezioni su ' + sum,
where: !started ? 'Ancora vuoto' : done + ' di ' + lab.total + (done === 1 ? ' fatta' : ' fatte'),
next: review ? 'Le lezioni pronte sono finite: le prossime sono in arrivo.' : (started ? 'Prossima: ' : 'Prima lezione: ') + lab.titles[done],
bars: Array.from({ length: lab.total }, (_, n) => ({ bg: n < done ? lab.ink : n === done ? '#FFFFFF' : 'rgba(255,255,255,.2)' })),
cta: !started ? 'Inizia la lezione 1' : review ? 'Ripassa le lezioni' : 'Continua dalla lezione ' + resume,
href: !started ? '#/' + lab.id : review ? '#/' + lab.id + '?lezione=1' : lab.id === 'elettricista' && resume === 6 ? '#/elettricista/deviatore' : '#/' + lab.id + '?lezione=' + resume,
scene3d: { name: lab.scene, vals: LOV.sceneVals('lab-' + lab.id, !started ? 0 : review ? 5 : Math.min(5, resume)) },
is0: i === 0, is1: i === 1, is2: i === 2,
tabs: LABS.map((l, n) => ({ label: l.tab, pressed: String(n === i), pick: () => { LOV.tab(n); this.setState({ i: n }); },
bg: n === i ? 'linear-gradient(180deg,#1B1D22,#24272D)' : 'linear-gradient(180deg,#30343B,#23262C)',
sh: n === i ? 'inset 0 2px 3px rgba(0,0,0,.65)' : 'inset 0 1px 0 rgba(255,255,255,.1),0 2px 0 rgba(0,0,0,.55)',
led: n === i ? '#FFC918' : '#4A4F57', glow: n === i ? '0 0 6px #FFC918' : 'none' }))
};
}
afterDraw(host) {
const s = this.__v.scene3d;
if (!window.LOV3D || !LOV3D.mount(host.querySelector('.stage3d'), s.name, null, { top: 132, bottom: 30, spin: true })) { no3d(host); return; }
LOV3D.set(s.vals); LOV3D.focus(null); LOV3D.sync();
}
}
LOV.logic['home'] = Component;
})();
"""
    return block('screen', 'home', html, title='', edge=B.WORLD['mat']['edge']), js


# ---------------------------------------------------------------------------
# IL BANCO LIBERO
# ---------------------------------------------------------------------------
TOOLS = [('W', 'Filo', '<path d="M3 13h20"></path>'),
         ('BAT', 'Pila', '<path d="M3 13h7M16 13h7M10 6v14M16 9.5v7"></path>'),
         ('GEN', 'Bobina col magnete', '<path d="M2.5 18H6a2.35 2.35 0 0 1 4.7 0a2.35 2.35 0 0 1 4.7 0a2.35 2.35 0 0 1 4.7 0h3.4"></path><circle cx="13" cy="6" r="3" fill="currentColor" stroke="none"></circle><path d="M13 11.5v1.6"></path>'),
         ('LAMP', 'Lampadina', '<circle cx="13" cy="13" r="6.5"></circle><path d="M3 13h3.5M19.5 13H23M8.4 8.4l9.2 9.2M17.6 8.4l-9.2 9.2"></path>'),
         ('SW', 'Interruttore', '<path d="M3 13h5M18 13h5M8 13l9-5.5"></path><circle cx="8" cy="13" r="1.3"></circle><circle cx="18" cy="13" r="1.3"></circle>'),
         ('R', 'Resistenza', '<path d="M3 13h4M19 13h4"></path><rect x="7" y="9.5" width="12" height="7" rx="1"></rect>'),
         ('LED', 'LED', '<path d="M3 13h6M17 13h6M9 8v10l8-5zM17 8v10M15 5.5l3-3M19 7.5l3-3"></path>'),
         ('X', 'Gomma', '<path d="m7 21 12-12-5-5L4 14l4 7zM11 21h10"></path>')]


def banco_libero():
    w = B.WORLD['mat']
    sh = 348
    keys = ''.join(
        f'<button type="button" aria-label="{name}" aria-pressed="{{{{ tools.{i}.pressed }}}}" onClick="{{{{ tools.{i}.pick }}}}" class="key" '
        f'style="{KEY};position:relative;height:48px;background:{{{{ tools.{i}.bg }}}};box-shadow:{{{{ tools.{i}.sh }}}};color:{{{{ tools.{i}.fg }}}}">'
        f'<span aria-hidden="true" style="position:absolute;right:5px;top:5px;width:6px;height:6px;border-radius:50%;background:{{{{ tools.{i}.led }}}};box-shadow:{{{{ tools.{i}.glow }}}}"></span>'
        f'<svg width="26" height="26" viewBox="0 0 26 26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{icon}</svg></button>'
        for i, (t, name, icon) in enumerate(TOOLS))
    small = f"{KEY};height:48px;padding:0 14px;flex:none;font:600 16px/20px {FB}"
    html = f"""
<div style="position:relative;width:390px;height:100%;overflow:hidden;background:{w['bg']};color:{HI};font-family:{FB}">
{STAGE.replace('@@VB@@', str(sh - 24))}
<div aria-hidden="true" style="position:absolute;left:0;right:0;top:0;bottom:{sh - 24}px;pointer-events:none;background:radial-gradient(80% 64% at 50% 50%,rgba(0,0,0,0) 56%,{w['edge']} 100%)"></div>
<div aria-hidden="true" style="position:absolute;left:0;right:0;top:0;height:132px;pointer-events:none;background:linear-gradient(180deg,{w['edge']} 0%,{w['edge']} 60%,{B.rgba0(w['edge'])} 100%)"></div>
<header style="position:absolute;left:0;right:0;top:0;display:flex;align-items:center;gap:12px;padding:14px 16px 0">
<a href="#/" aria-label="Torna ai laboratori" class="key" style="{KEY};width:44px;height:44px;flex:none">{B.ICON_BACK}</a>
<h1 style="margin:0;flex:1;min-width:0;font:700 26px/28px {FH}">Banco libero</h1>
<span style="font:500 15px/20px {FB};color:{w['ink']}">{{{{ count }}}}</span>
</header>
<section class="glass" style="{B.SHEET};height:{sh}px">
{B.METERS}
<div aria-live="polite" style="flex:1;min-height:0;display:flex;flex-direction:column;padding-top:14px">
<h2 style="{B.H2};color:{{{{ titleColor }}}}">{{{{ title }}}}</h2>
<p style="{B.TXT}">{{{{ text }}}}</p>
<div style="margin-top:auto;padding-top:10px;display:flex;gap:8px;min-height:48px">
<sc-if value="{{{{ hasSeg }}}}" hint-placeholder-val="{{{{ false }}}}"><sc-for list="{{{{ segs }}}}" as="o" hint-placeholder-count="3">
<button type="button" aria-pressed="{{{{ o.pressed }}}}" onClick="{{{{ o.pick }}}}" class="key" style="{KEY};position:relative;flex:1;min-width:0;height:48px;font:700 17px/20px {FH};background:{{{{o.bg}}}};box-shadow:{{{{o.sh}}}}">{B.LED.replace('@@O@@', 'o')}{{{{ o.label }}}}</button>
</sc-for></sc-if>
<sc-if value="{{{{ hasDrop }}}}" hint-placeholder-val="{{{{ false }}}}"><button type="button" onClick="{{{{ drop }}}}" class="key" style="{KEYY};flex:1;min-width:0;height:48px;font:700 17px/20px {FH}">{{{{ dropLabel }}}}</button></sc-if>
<sc-if value="{{{{ hasTurns }}}}" hint-placeholder-val="{{{{ false }}}}"><button type="button" onClick="{{{{ nextTurns }}}}" aria-label="Cambia il numero di spire" class="key" style="{small};padding:0 11px">{{{{ turns }}}}</button></sc-if>
<sc-if value="{{{{ hasFlip }}}}" hint-placeholder-val="{{{{ false }}}}"><button type="button" onClick="{{{{ flip }}}}" class="key" style="{small};padding:0 11px">Gira</button></sc-if>
<sc-if value="{{{{ hasDel }}}}" hint-placeholder-val="{{{{ false }}}}"><button type="button" onClick="{{{{ del }}}}" class="key" style="{small};padding:0 11px">Togli</button></sc-if>
<sc-if value="{{{{ hasClear }}}}" hint-placeholder-val="{{{{ false }}}}"><button type="button" onClick="{{{{ clear }}}}" class="key" style="{small};margin-left:auto">Svuota il banco</button></sc-if>
</div>
</div>
<div role="group" aria-label="Pezzi da appoggiare" style="flex:none;display:grid;grid-template-columns:repeat(8, minmax(0, 1fr));gap:5px;margin-top:12px">{keys}</div>
</section>
</div>
"""
    js = open(os.path.join(HERE, 'appsrc', 'banco_libero.js')).read().replace('@@TOOLS@@', JS([dict(t=t, name=n) for t, n, _ in TOOLS]))
    bench = open(os.path.join(HERE, 'banco', 'bench.js')).read()
    magnet = open(os.path.join(HERE, 'appsrc', 'magnete.js')).read()
    return block('screen', 'banco', html, title='Banco libero', edge=w['edge']), bench + '\n' + magnet + '\n' + js


# ---------------------------------------------------------------------------
# ATLANTE E PERCORSO: due elenchi sul frontalino grafite
# ---------------------------------------------------------------------------
def listing(title, count_hole, content, cur):
    return f"""
<div style="position:relative;width:390px;height:100%;overflow:hidden;background:{GRAPH};color:{HI};font-family:{FB}">
<header style="position:absolute;left:0;right:0;top:0;height:70px;box-sizing:border-box;display:flex;align-items:baseline;justify-content:space-between;gap:12px;padding:20px 16px 0">
<h1 style="margin:0;font:700 30px/32px {FH}">{title}</h1>
<span style="font:500 15px/20px {FB};color:{MID}">{{{{ {count_hole} }}}}</span>
</header>
<div class="scroll" style="position:absolute;left:0;right:0;top:70px;bottom:67px;overflow-y:auto;padding:0 16px 24px">
{content}
</div>
<nav aria-label="Sezioni" style="position:absolute;left:0;right:0;bottom:0;height:67px;box-sizing:border-box;padding:6px 16px 12px;background:rgba(17,19,23,.92);border-top:1px solid rgba(255,255,255,.12);display:grid;grid-template-columns:repeat(4, minmax(0, 1fr))">{nav(cur)}</nav>
</div>
"""


GROUP_H = (f'<h2 style="margin:0 0 10px;display:flex;align-items:center;gap:10px;font:700 21px/26px {FH}"><span aria-hidden="true" style="width:10px;height:10px;flex:none;border-radius:50%;background:{{{{ g.ink }}}}"></span>'
           f'<span style="flex:1;min-width:0">{{{{ g.name }}}}</span><span style="font:500 14px/18px {FB};color:{LOW}">{{{{ g.count }}}}</span></h2>')
ROW = f"{KEY};justify-content:flex-start;gap:12px;text-align:left"
OFF = "box-sizing:border-box;display:flex;align-items:center;gap:12px;border-radius:13px;border:1px dashed rgba(255,255,255,.17)"


def atlante():
    content = f"""<p style="margin:2px 0 0;font:400 16px/22px {FB};color:{MID}">I pezzi che hai incontrato nelle lezioni. Toccane uno per rivederlo nel suo laboratorio.</p>
<sc-for list="{{{{ groups }}}}" as="g" hint-placeholder-count="3">
<section style="margin-top:22px">
{GROUP_H}
<div style="display:flex;flex-direction:column;gap:8px">
<sc-for list="{{{{ g.items }}}}" as="p" hint-placeholder-count="5">
<sc-if value="{{{{ p.open }}}}" hint-placeholder-val="{{{{ true }}}}"><a href="{{{{ p.href }}}}" class="key" style="{ROW};padding:11px 12px 12px 14px">
<span style="flex:1;min-width:0;display:flex;flex-direction:column;gap:3px"><span style="font:600 17px/21px {FB}">{{{{ p.name }}}}</span><span style="font:400 15px/20px {FB};color:{MID}">{{{{ p.desc }}}}</span></span>{ICON_GO}</a></sc-if>
<sc-if value="{{{{ p.locked }}}}" hint-placeholder-val="{{{{ false }}}}"><div style="{OFF};min-height:48px;padding:10px 14px;color:{LOW}">
<span style="flex:1;min-width:0;font:600 17px/21px {FB}">{{{{ p.name }}}}</span><span style="flex:none;font:500 14px/18px {FB}">{{{{ p.when }}}}</span></div></sc-if>
</sc-for>
</div>
</section>
</sc-for>"""
    js = """(function () {
class Component extends DCLogic {
renderVals() {
LOV.tint('""" + GEDGE + """');
let seen = 0, all = 0;
const groups = LOV.data.map((l) => {
const far = LOV.far(l.id);
let n = 0;
const items = l.pieces.map((p) => { const open = p.frm <= far; all++; if (open) { n++; seen++; }
return { name: p.name, desc: p.desc, open, locked: !open, when: 'Lezione ' + p.frm, href: '#/' + l.id + (p.act ? '?lezione=' + p.frm : '?pezzo=' + p.id) }; });
return { name: l.name, ink: l.ink, count: n + ' di ' + items.length, items };
});
return { groups, count: seen === 1 ? '1 pezzo su ' + all : seen + ' pezzi su ' + all };
}
}
LOV.logic['atlante'] = Component;
})();
"""
    return block('screen', 'atlante', listing('Atlante', 'count', content, 2), title='Atlante', edge=GEDGE), js


def percorso():
    num = f"flex:none;width:22px;font:600 16px/20px {FH};color:{LOW}"
    content = f"""<p style="margin:2px 0 0;font:400 16px/22px {FB};color:{MID}">Tutte le lezioni, in ordine. Quelle fatte si possono riaprire.</p>
<sc-for list="{{{{ groups }}}}" as="g" hint-placeholder-count="3">
<section style="margin-top:22px">
{GROUP_H}
<ol style="margin:0;padding:0;list-style:none;display:flex;flex-direction:column;gap:6px">
<sc-for list="{{{{ g.items }}}}" as="l" hint-placeholder-count="10">
<sc-if value="{{{{ l.open }}}}" hint-placeholder-val="{{{{ true }}}}"><li><a href="{{{{ l.href }}}}" class="key" style="{ROW};min-height:50px;padding:6px 12px 6px 14px">
<span style="{num}">{{{{ l.n }}}}</span><span style="flex:1;min-width:0;font:600 17px/21px {FB}">{{{{ l.title }}}}</span>
<span style="flex:none;display:flex;align-items:center;gap:6px;font:500 14px/18px {FB};color:{{{{ l.fg }}}}"><sc-if value="{{{{ l.done }}}}" hint-placeholder-val="{{{{ true }}}}">{ICON_OK}</sc-if>{{{{ l.state }}}}</span></a></li></sc-if>
<sc-if value="{{{{ l.locked }}}}" hint-placeholder-val="{{{{ false }}}}"><li style="{OFF};min-height:50px;padding:6px 14px;color:{LOW}">
<span style="{num}">{{{{ l.n }}}}</span><span style="flex:1;min-width:0;font:600 17px/21px {FB}">{{{{ l.title }}}}</span><span style="flex:none;font:500 14px/18px {FB}">{{{{ l.state }}}}</span></li></sc-if>
</sc-for>
</ol>
</section>
</sc-for>
<section style="margin-top:28px">
<h2 style="margin:0 0 10px;font:700 21px/26px {FH}">Esperimenti liberi</h2>
<a href="#/banco" class="key" style="{ROW};padding:11px 12px 12px 14px">
<span style="flex:1;min-width:0;display:flex;flex-direction:column;gap:3px"><span style="font:600 17px/21px {FB}">Banco libero</span>
<span style="font:400 15px/20px {FB};color:{MID}">Un ripiano vuoto e i pezzi da appoggiare come vuoi: pila, bobina col magnete che cade, fili, lampadine, interruttori, resistenze, LED.</span></span>{ICON_GO}</a>
</section>
<section style="margin-top:28px">
<button type="button" onClick="{{{{ reset }}}}" class="key" style="{KEY};width:100%;min-height:48px;padding:0 14px;font:600 16px/20px {FB};color:{{{{ resetFg }}}}">{{{{ resetLabel }}}}</button>
<p style="margin:18px 0 0;text-align:center;font:400 14px/18px {FB};color:{LOW}">LearnOnVolt, versione {VERSION}</p>
</section>"""
    js = """(function () {
class Component extends DCLogic {
constructor(props) {
super(props);
this.state = { ask: false, n: 0 };
}
renderVals() {
LOV.tint('""" + GEDGE + """');
let all = 0, sum = 0;
const groups = LOV.data.map((l) => {
const far = LOV.far(l.id), done = LOV.done(l.id), avail = LOV.avail(l.id);
all += done; sum += l.total;
const items = l.titles.map((title, i) => { const n = i + 1, isDone = n <= done, cur = n === Math.max(far, 1) && !isDone, open = isDone || cur, soon = n > avail;
return { n, title, open, locked: !open, done: isDone, state: isDone ? 'fatta' : cur ? (far === 0 ? 'da iniziare' : 'in corso') : soon ? 'in arrivo' : 'più avanti', fg: isDone ? l.ink : '#F4F2EC',
href: l.id === 'elettricista' && n === 6 ? '#/elettricista/deviatore' : '#/' + l.id + '?lezione=' + n }; });
return { name: l.name, ink: l.ink, count: done + ' di ' + l.total + (done === 1 ? ' fatta' : ' fatte'), items };
});
const st = this.state;
return { groups, count: all === 1 ? '1 lezione su ' + sum : all + ' lezioni su ' + sum,
resetLabel: st.ask ? 'Tocca ancora per azzerare tutto' : 'Azzera i progressi', resetFg: st.ask ? '#FF9B85' : '#C6C8CC',
reset: () => { if (!st.ask) { const n = st.n + 1; this.setState({ ask: true, n }); setTimeout(() => { if (this.state.n === n) this.setState({ ask: false }); }, 4000); } else { LOV.reset(); this.setState({ ask: false, n: st.n + 1 }); } } };
}
}
LOV.logic['percorso'] = Component;
})();
"""
    return block('screen', 'percorso', listing('Percorso', 'count', content, 3), title='Percorso', edge=GEDGE), js


# ---------------------------------------------------------------------------
# LA PAGINA
# ---------------------------------------------------------------------------
CSS = """
html,body{height:100%;margin:0;background:#081F19;overflow:hidden;overscroll-behavior:none}
body{font-family:Barlow,Arial,sans-serif;color:#F4F2EC;-webkit-text-size-adjust:100%;text-size-adjust:100%;-webkit-tap-highlight-color:transparent;touch-action:manipulation;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
#frame{position:fixed;left:0;top:0;right:0;bottom:0;box-sizing:border-box;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)}
#strip{position:fixed;left:0;right:0;bottom:0;height:env(safe-area-inset-bottom);background:rgba(17,19,23,.8)}
#area{position:relative;width:100%;height:100%;overflow:hidden}
#app{position:absolute;left:0;top:0;width:390px;height:844px;transform-origin:0 0;--k:1;--dy:0px}
.screen{position:absolute;left:0;top:0;width:100%;height:100%;outline:none;animation:in .22s ease both}
.screen>div{width:100%!important}
.listed>div>header,.listed .scroll,.listed>div>nav{padding-left:max(16px,calc(50% - 360px))!important;padding-right:max(16px,calc(50% - 360px))!important}
#app[data-mode=wide] .stage3d,#app[data-mode=wide] .pins,#app[data-mode=wide] .stage3d+div:not(.pins),#app[data-mode=wide] .pins+div{bottom:0!important}
#app[data-mode=wide] .staged section.glass{left:auto!important;right:16px!important;top:16px!important;bottom:16px!important;width:384px!important;height:auto!important;border-radius:22px!important;border:1px solid rgba(255,255,255,.16)!important;box-shadow:0 18px 50px rgba(0,0,0,.38)}
#app[data-mode=wide] .staged section.glass>nav{margin-top:auto!important}
#app[data-mode=wide] .staged section.glass>.go{margin-top:26px!important}
#app[data-mode=wide] .staged>div>header{right:416px!important}
#app[data-mode=wide] .staged>div>div[style*="left:16px;right:16px;top:68px"]{right:432px!important}
#app[data-mode=wide] .staged>div>[style*="right:14px;bottom:"]{right:430px!important;bottom:16px!important}
@keyframes in{from{opacity:0}}
a{color:#F4F2EC}
button{font:inherit;color:inherit}
a.key,button.key{cursor:pointer}
@media (hover:hover){a.key:hover,button.key:not([disabled]):hover{filter:brightness(1.12)}}
.key:active{transform:translateY(1px);filter:brightness(.9)}
.key[disabled]{cursor:default}
a:focus-visible,button:focus-visible{outline:3px solid #FFC918;outline-offset:2px}
.glass{-webkit-backdrop-filter:blur(16px);backdrop-filter:blur(16px)}
.stage3d{touch-action:none;cursor:grab}
.stage3d:active{cursor:grabbing}
body[data-mode=wide] #strip{display:none}
.pins [data-at]{will-change:transform}
.scroll{-webkit-overflow-scrolling:touch;overscroll-behavior:contain;touch-action:pan-y;scrollbar-width:none}
.scroll::-webkit-scrollbar{display:none}
.flow{animation:flow 1.1s linear infinite}
@keyframes flow{to{stroke-dashoffset:-21}}
[opacity="0"] .flow{animation:none}
.pop{animation:pop .7s cubic-bezier(.2,1.2,.3,1) both}
@keyframes pop{from{opacity:0;transform:translateY(-26px)}}
.pulse{animation:pulse 1.7s ease-out infinite}
@keyframes pulse{from{transform:scale(.6);opacity:.9}to{transform:scale(1.8);opacity:0}}
.fa{animation:fa .3s ease both}.fb{animation:fb .3s ease both}
@keyframes fa{from{opacity:0;transform:translateY(8px)}}
@keyframes fb{from{opacity:0;transform:translateY(8px)}}
.blink{animation:blink 1s steps(1) infinite}
@keyframes blink{50%{opacity:0}}
@media (prefers-reduced-motion: reduce){.flow,.pop,.pulse,.fa,.fb,.blink,.screen{animation:none}.cam{transition:none!important}}
noscript p{position:fixed;left:0;right:0;top:40%;margin:0;padding:0 24px;text-align:center;font:500 18px/26px Barlow,Arial,sans-serif}
"""
DESC = 'Impara l’elettricità in tre laboratori 3D: i circuiti sul banco, l’impianto di casa e le schede elettroniche. Ogni lezione fa comparire un pezzo e te lo fa provare.'


def fonts_css():
    return brand.font_css(lambda pkg, w: f'fonts/{pkg}-{w}.woff2')


def page():
    lab_blocks, lab_logic, data = labs()
    dev_block, dev_logic = deviatore()
    home_block, home_logic = home()
    atl_block, atl_logic = atlante()
    per_block, per_logic = percorso()
    ban_block, ban_logic = banco_libero()
    runtime = open(os.path.join(HERE, 'appsrc', 'runtime.js')).read() + '\n' + open(os.path.join(HERE, 'appsrc', 'lov3d.js')).read()
    import defs3d
    scenes3d = json.dumps(defs3d.defs(), ensure_ascii=False, separators=(',', ':'))
    boot = ("LOV.data = " + JS(data) + ";\nif (window.LOV3D) LOV3D.defs = " + scenes3d + ";\n" + NO3D + lab_logic + dev_logic + home_logic + atl_logic + per_logic + ban_logic +
            "LOV.boot();\nif ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === '127.0.0.1' || location.hostname === 'localhost') && window.top === window) { window.addEventListener('load', function () { navigator.serviceWorker.register('sw.js').catch(function () {}); }); }\n")
    assert '</script' not in runtime + boot
    html = f"""<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>LearnOnVolt</title>
<meta name="description" content="{DESC}">
<meta name="theme-color" content="#081F19">
<meta name="color-scheme" content="dark">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icons/icon.svg" type="image/svg+xml">
<link rel="icon" href="icons/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="LearnOnVolt">
<meta property="og:type" content="website">
<meta property="og:title" content="LearnOnVolt">
<meta property="og:description" content="{DESC}">
<meta property="og:url" content="{SITE}">
<meta property="og:image" content="{SITE}anteprima.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="fonts/barlow-semi-condensed-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/barlow-400.woff2" as="font" type="font/woff2" crossorigin>
<style>{fonts_css()}{CSS}</style>
</head>
<body>
<div id="strip"></div>
<div id="frame"><div id="area"><div id="app"></div></div></div>
<noscript><p>LearnOnVolt ha bisogno di JavaScript per funzionare: attivalo nel browser e ricarica la pagina.</p></noscript>
{lab_blocks}{dev_block}{home_block}{atl_block}{per_block}{ban_block}<script src="vendor/three.min.js"></script>
<script>
{runtime}
{boot}</script>
</body>
</html>
"""
    return html


MANIFEST = {
    "name": "LearnOnVolt", "short_name": "LearnOnVolt", "description": DESC, "lang": "it", "dir": "ltr",
    "start_url": "./", "scope": "./", "id": "./", "display": "standalone", "orientation": "any",
    "background_color": "#081F19", "theme_color": "#081F19", "categories": ["education"],
    "icons": [
        {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        {"src": "icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
    ],
}
SW = """// LearnOnVolt: prima la rete, così vedi sempre l'ultima versione; se manca la linea, l'ultima copia salvata.
const CACHE = 'learnonvolt';
const CORE = ['./', 'manifest.webmanifest', 'vendor/three.min.js', 'icons/icon-192.png', 'icons/icon.svg', @@FONTS@@];
self.addEventListener('install', (e) => { self.skipWaiting(); e.waitUntil(caches.open(CACHE).then((c) => c.addAll(CORE)).catch(() => {})); });
self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== self.location.origin) return;
  e.respondWith(
    fetch(req).then((res) => {
      if (res && res.ok && res.type === 'basic') { const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req, copy)).catch(() => {}); }
      return res;
    }).catch(() => caches.match(req, { ignoreSearch: true }).then((hit) => hit || (req.mode === 'navigate' ? caches.match('./') : Response.error())))
  );
});
"""


def assets():
    os.makedirs(os.path.join(OUT, 'fonts'), exist_ok=True)
    os.makedirs(os.path.join(OUT, 'icons'), exist_ok=True)
    os.makedirs(os.path.join(OUT, 'vendor'), exist_ok=True)
    for f in ('three.min.js', 'three.LICENSE.txt'):      # dalla cartella dei sorgenti, se c'è; altrimenti resta quella già al suo posto
        if os.path.exists(os.path.join(HERE, 'vendor', f)) and os.path.abspath(os.path.join(HERE, 'vendor')) != os.path.abspath(os.path.join(OUT, 'vendor')):
            shutil.copyfile(os.path.join(HERE, 'vendor', f), os.path.join(OUT, 'vendor', f))
        assert os.path.exists(os.path.join(OUT, 'vendor', f)), 'manca ' + f
    for fam, pkg, w in brand.FACES:      # dai pacchetti, se ci sono; altrimenti restano quelli già nella cartella
        src = f'{brand.FD}{pkg}/files/{pkg}-latin-{w}-normal.woff2'
        dst = os.path.join(OUT, 'fonts', f'{pkg}-{w}.woff2')
        if os.path.exists(src):
            shutil.copyfile(src, dst)
        assert os.path.exists(dst), 'manca il carattere ' + dst
    if os.path.exists(f'{brand.FD}barlow/LICENSE'):
        shutil.copyfile(f'{brand.FD}barlow/LICENSE', os.path.join(OUT, 'fonts', 'LICENSE.txt'))
    brand.FONTS = os.path.join(OUT, 'fonts')
    open(os.path.join(OUT, 'icons', 'icon.svg'), 'w').write(LG.icon('round'))
    open(os.path.join(OUT, 'manifest.webmanifest'), 'w').write(json.dumps(MANIFEST, ensure_ascii=False, indent=2) + '\n')
    open(os.path.join(OUT, 'sw.js'), 'w').write(SW.replace('@@FONTS@@', ', '.join(f"'fonts/{pkg}-{w}.woff2'" for _, pkg, w in brand.FACES)))
    open(os.path.join(OUT, '.nojekyll'), 'w').write('')


def preview_html():
    """L'immagine che accompagna il link dell'app: 1200 x 630."""
    scene_svg = B.still(S.banco, B.banco_vals(4), 1200, 630, 'pv', 'Il banco con pila, lampadina e LED accesi', (640, 60, 520, 510))
    w = B.WORLD['mat']
    chip = lambda t, ink: (f'<span style="display:inline-flex;align-items:center;gap:10px;height:54px;padding:0 20px 0 16px;border-radius:14px;border:1px solid rgba(255,255,255,.14);'
                           f'background:linear-gradient(180deg,#30343B,#23262C);box-shadow:inset 0 1px 0 rgba(255,255,255,.1),0 3px 0 rgba(0,0,0,.55);font:600 26px/30px {brand.FH};color:#F4F2EC">'
                           f'<span style="width:11px;height:11px;border-radius:50%;background:{ink};box-shadow:0 0 8px {ink}"></span>{t}</span>')
    return f"""<!doctype html><html lang="it"><head><meta charset="utf-8"><style>{brand.font_css()}body{{margin:0}}</style></head><body>
<div style="position:relative;width:1200px;height:630px;overflow:hidden;background:radial-gradient(70% 90% at 72% 46%,#17604F 0%,#0D362C 56%,#081F19 100%);font-family:{brand.FB};color:#F4F2EC">
<div style="position:absolute;left:0;top:0;width:1200px;height:630px">{scene_svg}</div>
<div style="position:absolute;left:0;top:0;right:0;bottom:0;background:radial-gradient(60% 80% at 75% 48%,rgba(8,31,25,0) 55%,rgba(8,31,25,.9) 100%),linear-gradient(90deg,#081F19 0%,rgba(8,31,25,.9) 38%,rgba(8,31,25,0) 62%)"></div>
<div style="position:absolute;left:72px;top:132px;width:600px;display:flex;flex-direction:column;gap:34px">
<div style="display:flex;align-items:center;gap:26px"><div style="width:132px;height:132px;flex:none;filter:drop-shadow(0 12px 16px rgba(0,0,0,.45))">{LG.icon('round', 'pv')}</div>
<div style="font-size:78px;line-height:1">{brand.wordmark()}</div></div>
<p style="margin:0;font:500 40px/48px {brand.FH};color:#F4F2EC">Impara l’elettricità<br>in tre laboratori 3D</p>
<div style="display:flex;gap:14px;flex-wrap:wrap">{chip('Circuiti', '#B9E86B')}{chip('Elettricista', '#A9D2FF')}{chip('Schede e PCB', '#CDB2FF')}</div>
</div></div></body></html>"""


def images():
    import asyncio
    ic = os.path.join(OUT, 'icons')
    page_of = lambda svg_txt: f'<!doctype html><html><head><style>html,body{{margin:0;background:transparent}}svg{{display:block;width:100vw;height:100vh}}</style></head><body>{svg_txt}</body></html>'
    jobs = [(page_of(LG.icon('round', 'a')), 'icon-192.png', 192, True), (page_of(LG.icon('round', 'b')), 'icon-512.png', 512, True),
            (page_of(LG.icon('maskable', 'c')), 'icon-maskable-512.png', 512, False), (page_of(LG.icon('square', 'd')), 'apple-touch-icon.png', 180, False),
            (page_of(LG.icon('round', 'e')), 'favicon-32.png', 32, True)]

    async def run():
        for html, name, size, clear in jobs:
            await brand.shoot(html, os.path.join(ic, name), size, size, omit_bg=clear)
        await brand.shoot(preview_html(), os.path.join(OUT, 'anteprima.jpg'), 1200, 630, jpeg=88)
    asyncio.run(run())


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    assets()
    if os.path.exists(os.path.join(OUT, 'banco.html')):      # la pagina della prima versione non fa più parte dell'app
        os.remove(os.path.join(OUT, 'banco.html'))
    if '--senza-immagini' not in sys.argv:
        images()
    html = page()
    open(os.path.join(OUT, 'index.html'), 'w').write(html)
    print('index.html', len(html))
