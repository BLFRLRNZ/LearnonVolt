"""Compone gli artboard .dc.html: stile «banco strumenti», scuro e immersivo.

Ogni laboratorio ha il suo piano di lavoro (tappetino, cianografia, schermo CAD);
sotto la scena c'è il frontalino di uno strumento: due display, il testo della
lezione, un comando da provare e i tasti.
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from iso3d import build
import scenes as S
import brand

OUT = os.environ.get('LOV_CANVAS', os.path.join(HERE, '..', 'project')) + '/'
FH = "'Barlow Semi Condensed',Arial,sans-serif"
FB = "Barlow,Arial,sans-serif"

WORLD = {
    'mat': dict(bg='radial-gradient(95% 58% at 50% 30%,#17604F 0%,#0D362C 54%,#081F19 100%)', edge='#081F19', ink='#B9E86B'),
    'blue': dict(bg='radial-gradient(95% 58% at 50% 30%,#1F5CA8 0%,#11376A 54%,#0A2040 100%)', edge='#0A2040', ink='#A9D2FF'),
    'cad': dict(bg='radial-gradient(95% 58% at 50% 30%,#372A57 0%,#1C1533 54%,#0F0B1C 100%)', edge='#0F0B1C', ink='#CDB2FF'),
}

KEY = ("box-sizing:border-box;display:flex;align-items:center;justify-content:center;gap:8px;padding:0;border:1px solid rgba(255,255,255,.13);"
       "border-radius:13px;background:linear-gradient(180deg,#30343B,#23262C);box-shadow:inset 0 1px 0 rgba(255,255,255,.1),0 2px 0 rgba(0,0,0,.55);"
       "color:#F4F2EC;cursor:pointer;text-decoration:none")
KEYY = ("box-sizing:border-box;display:flex;align-items:center;justify-content:center;gap:8px;padding:0;border:1px solid #FFE38A;"
        "border-radius:13px;background:linear-gradient(180deg,#FFD84A,#F7BB00);box-shadow:inset 0 1px 0 rgba(255,255,255,.6),0 2px 0 #8C6A00;"
        "color:#1A1300;cursor:pointer;text-decoration:none")
SHEET = ("position:absolute;left:0;right:0;bottom:0;box-sizing:border-box;padding:14px 16px 18px;border-radius:22px 22px 0 0;"
         "background:rgba(17,19,23,.74);border-top:1px solid rgba(255,255,255,.16);display:flex;flex-direction:column")
H2 = f"margin:0;font:700 26px/30px {FH}"
TXT = f"margin:6px 0 0;font:400 16px/22px {FB};color:#C6C8CC"
CTA_FONT = f"font:700 19px/22px {FH}"

ICON_BACK = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m15 5-7 7 7 7"></path></svg>'
ICON_X = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"></path></svg>'
ICON_PIN = '<svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true" style="flex:none"><circle cx="12" cy="12" r="9.5" fill="none" stroke="#979BA3" stroke-width="1.6"></circle><circle cx="12" cy="12" r="4.5" fill="#F4F2EC"></circle></svg>'

HEAD = '''<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<title>@@TITLE@@</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin="">
<link href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600;700&amp;family=Barlow+Semi+Condensed:wght@500;600;700&amp;display=swap" rel="stylesheet">
<style>
body{margin:0}
a{color:#F4F2EC}a:hover{color:#FFC918}
.key:active{transform:translateY(1px);filter:brightness(.9)}
.glass{-webkit-backdrop-filter:blur(16px);backdrop-filter:blur(16px)}
.flow{animation:flow 1.1s linear infinite}
@keyframes flow{to{stroke-dashoffset:-21}}
.pop{animation:pop .7s cubic-bezier(.2,1.2,.3,1) both}
@keyframes pop{from{opacity:0;transform:translateY(-26px)}}
.pulse{animation:pulse 1.7s ease-out infinite}
@keyframes pulse{from{transform:scale(.6);opacity:.9}to{transform:scale(1.8);opacity:0}}
.fa{animation:fa .3s ease both}.fb{animation:fb .3s ease both}
@keyframes fa{from{opacity:0;transform:translateY(8px)}}
@keyframes fb{from{opacity:0;transform:translateY(8px)}}
.blink{animation:blink 1s steps(1) infinite}
@keyframes blink{50%{opacity:0}}
@media (prefers-reduced-motion: reduce){.flow,.pop,.pulse,.fa,.fb,.blink{animation:none}.cam{transition:none!important}}
</style>
</helmet>
'''
TAIL = '''</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":@@W@@,"height":@@H@@}}'>
@@JS@@
</script>
</body>
</html>
'''
STATIC_JS = '''class Component extends DCLogic {
renderVals() {
return {};
}
}'''
LCD_JS = '''const SEG = { '-': 'g', '0': 'abcdef', '1': 'bc', '2': 'abdeg', '3': 'abcdg', '4': 'bcfg', '5': 'acdfg', '6': 'acdefg', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg' };
const lcd = (txt) => { const out = []; for (const ch of txt) { if (ch === '.') { if (out.length) out[out.length - 1].p = 1; continue; } const on = SEG[ch] || ''; const d = { p: 0.08 }; for (const q of 'abcdefg') d[q] = on.includes(q) ? 1 : 0.08; out.push(d); } return out; };'''


def page(title, body, js=STATIC_JS, w=390, h=844):
    return (HEAD.replace('@@TITLE@@', title) + body.strip() + '\n'
            + TAIL.replace('@@W@@', str(w)).replace('@@H@@', str(h)).replace('@@JS@@', js.strip()))


def fill(tpl, **kw):
    for k, v in kw.items():
        tpl = tpl.replace('@@' + k + '@@', str(v))
    left = re.findall(r'@@\w+@@', tpl)
    assert not left, left
    return tpl


def svg(inner, W, H, label):
    return f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label}" style="display:block">{inner}</svg>'


def holes(s):
    return sorted(set(re.findall(r'\{\{\s*([\w.]+)\s*\}\}', s)))


# il display a sette segmenti: una cifra, coi segmenti spenti appena visibili ----------
DIGIT = ('<svg width="20" height="28" viewBox="0 0 30 36" aria-hidden="true" style="flex:none"><g fill="#17231B" transform="skewX(-5) translate(3 0)">'
         '<rect x="5" y="0" width="12" height="5" rx="1.8" opacity="{{d.a}}"></rect>'
         '<rect x="17" y="3" width="5" height="14" rx="1.8" opacity="{{d.b}}"></rect>'
         '<rect x="17" y="19" width="5" height="14" rx="1.8" opacity="{{d.c}}"></rect>'
         '<rect x="5" y="31" width="12" height="5" rx="1.8" opacity="{{d.d}}"></rect>'
         '<rect x="0" y="19" width="5" height="14" rx="1.8" opacity="{{d.e}}"></rect>'
         '<rect x="0" y="3" width="5" height="14" rx="1.8" opacity="{{d.f}}"></rect>'
         '<rect x="5" y="15.5" width="12" height="5" rx="1.8" opacity="{{d.g}}"></rect>'
         '<rect x="24" y="31" width="5" height="5" rx="1.6" opacity="{{d.p}}"></rect></g></svg>')
LCD = ("height:42px;box-sizing:border-box;border-radius:8px;background:linear-gradient(180deg,#B9C5B2,#CDD8C6);"
       "box-shadow:inset 0 2px 4px rgba(0,0,0,.4),0 1px 0 rgba(255,255,255,.1);display:flex;align-items:center;justify-content:flex-end;gap:3px;padding:0 10px")
UNIT = f"margin-left:6px;align-self:flex-end;padding-bottom:7px;font:700 16px/16px {FH};color:#17231B"
MLAB = f"display:flex;align-items:center;gap:8px;font:500 14px/16px {FB};color:#C6C8CC"
METERS = fill('''<div style="flex:none;display:flex;gap:10px">
<div role="img" aria-label="{{ vAria }}" style="flex:1;min-width:0;display:flex;flex-direction:column;gap:5px">
<span style="@@MLAB@@"><span style="width:18px;height:8px;border-radius:4px;background:#FF7A1A;box-shadow:0 0 8px rgba(255,122,26,.8)"></span>Tensione</span>
<span style="@@LCD@@"><sc-for list="{{ vDigits }}" as="d" hint-placeholder-count="3">@@DIGIT@@</sc-for><span style="@@UNIT@@">V</span></span>
</div>
<div role="img" aria-label="{{ aAria }}" style="flex:1;min-width:0;display:flex;flex-direction:column;gap:5px">
<span style="@@MLAB@@"><svg width="22" height="8" viewBox="0 0 22 8" aria-hidden="true"><path d="M2 4h18" stroke="#FFF0B0" stroke-width="3" stroke-linecap="round" stroke-dasharray="1.5 5.5"></path></svg>Corrente</span>
<span style="@@LCD@@"><sc-for list="{{ aDigits }}" as="d" hint-placeholder-count="3">@@DIGIT@@</sc-for><span style="@@UNIT@@">{{ aUnit }}</span></span>
</div>
</div>''', MLAB=MLAB, LCD=LCD, DIGIT=DIGIT, UNIT=UNIT)

# i punti toccabili sopra la scena ------------------------------------------------
SPOTS = '''<sc-for list="{{ spots }}" as="sp" hint-placeholder-count="3">
<button type="button" aria-label="{{ sp.aria }}" onClick="{{ sp.tap }}" style="position:absolute;left:{{sp.left}};top:{{sp.top}};width:44px;height:44px;margin:-22px 0 0 -22px;padding:0;border:0;background:none;cursor:pointer">
<span class="{{ sp.ring }}" style="position:absolute;left:7px;top:7px;width:30px;height:30px;box-sizing:border-box;border-radius:50%;border:2px solid {{sp.rc}};box-shadow:0 0 0 1px rgba(0,0,0,.28);opacity:.6"></span>
<span style="position:absolute;left:14px;top:14px;width:16px;height:16px;box-sizing:border-box;border-radius:50%;background:{{sp.fill}};border:2px solid #16181C;box-shadow:0 1px 5px rgba(0,0,0,.55)"></span>
<sc-if value="{{ sp.lab }}" hint-placeholder-val="{{ false }}"><span style="position:absolute;{{sp.lpos}};white-space:nowrap;padding:3px 9px;border-radius:8px;font:600 14px/18px @@FB@@;background:{{sp.lbg}};color:{{sp.lfg}};box-shadow:0 2px 6px rgba(0,0,0,.45)">{{ sp.name }}</span></sc-if>
</button>
</sc-for>'''.replace('@@FB@@', FB)

def rocker(p):
    """Il bilanciere di un interruttore: due metà, quella premuta è accesa. p è il prefisso dei valori."""
    half = f"border-radius:6px;display:grid;place-items:center;font:700 15px/16px {FH}"
    return (f'<span aria-hidden="true" style="width:70px;height:34px;flex:none;box-sizing:border-box;padding:3px;border-radius:9px;background:#0C0D10;'
            f'box-shadow:inset 0 1px 3px rgba(0,0,0,.8),0 1px 0 rgba(255,255,255,.08);display:grid;grid-template-columns:repeat(2, minmax(0, 1fr));gap:2px">'
            f'<span style="{half};background:{{{{ {p}oBg }}}};color:{{{{ {p}oFg }}}}">{{{{ {p}A }}}}</span>'
            f'<span style="{half};background:{{{{ {p}iBg }}}};color:{{{{ {p}iFg }}}}">{{{{ {p}B }}}}</span></span>')


LED = '<span aria-hidden="true" style="position:absolute;right:8px;top:8px;width:7px;height:7px;border-radius:50%;background:{{@@O@@.led}};box-shadow:{{@@O@@.glow}}"></span>'

# ---------------------------------------------------------------------------
# I TRE LABORATORI
# ---------------------------------------------------------------------------
LAB_BODY = '''
<div style="position:relative;width:390px;height:844px;overflow:hidden;background:@@BG@@;color:#F4F2EC;font-family:@@FB@@">

<div class="cam" style="position:absolute;left:0;top:0;width:390px;height:@@STH@@px;transform-origin:0 0;transform:{{ cam }};transition:transform .7s cubic-bezier(.2,.8,.2,1)">
@@SVG@@
@@SPOTS@@
</div>
<div aria-hidden="true" style="position:absolute;left:0;top:0;width:390px;height:@@STH@@px;pointer-events:none;background:radial-gradient(80% 64% at 50% 50%,rgba(0,0,0,0) 56%,@@EDGE@@ 100%)"></div>

<div aria-hidden="true" style="position:absolute;left:0;right:0;top:0;height:132px;pointer-events:none;background:linear-gradient(180deg,@@EDGE@@ 0%,@@EDGE@@ 60%,@@EDGE0@@ 100%)"></div>
<header style="position:absolute;left:0;right:0;top:0;display:flex;align-items:center;gap:12px;padding:14px 16px 0">
<a href="Home.dc.html" aria-label="Torna ai laboratori" class="key" style="@@KEY@@;width:44px;height:44px;flex:none">@@BACK@@</a>
<h1 style="margin:0;flex:1;min-width:0;font:700 26px/28px @@FH@@">@@NAME@@</h1>
<span style="font:500 15px/20px @@FB@@;color:@@INK@@">{{ lessonLabel }}</span>
</header>
<div aria-hidden="true" style="position:absolute;left:16px;right:16px;top:68px;display:flex;gap:4px">
<sc-for list="{{ bars }}" as="b" hint-placeholder-count="12"><span style="flex:1;height:4px;border-radius:2px;background:{{b.bg}}"></span></sc-for>
</div>

<button type="button" aria-pressed="{{ namesOn }}" onClick="{{ toggleNames }}" class="key" style="@@KEY@@;position:absolute;right:14px;top:@@NTOP@@px;height:44px;padding:0 14px 0 12px;font:600 16px/20px @@FB@@"><span aria-hidden="true" style="width:7px;height:7px;border-radius:50%;background:{{ namesLed }};box-shadow:{{ namesGlow }}"></span>Nomi</button>

<section class="glass" style="@@SHEET@@;height:@@SH@@px">
@@METERS@@
<sc-if value="{{ isLesson }}" hint-placeholder-val="{{ true }}">
<div class="{{ fade }}" aria-live="polite" style="flex:1;min-height:0;display:flex;flex-direction:column;padding-top:14px">
<h2 style="@@H2@@">{{ title }}</h2>
<p style="@@TXT@@">{{ text }}</p>
<div style="margin-top:auto;padding-top:10px;display:flex;flex-direction:column;gap:6px">
<sc-if value="{{ hasSwitch }}" hint-placeholder-val="{{ false }}">
<button type="button" role="switch" aria-checked="{{ swOn }}" onClick="{{ swTap }}" class="key" style="@@KEY@@;width:100%;height:56px;padding:0 10px 0 14px;justify-content:space-between;text-align:left">
<span style="min-width:0;display:flex;flex-direction:column;gap:1px"><span style="font:600 17px/20px @@FB@@">{{ swLabel }}</span><span style="font:400 14px/17px @@FB@@;color:#C6C8CC">{{ swState }}</span></span>
@@ROCKER@@
</button>
</sc-if>
<sc-if value="{{ hasSeg }}" hint-placeholder-val="{{ false }}">
<div role="group" aria-label="{{ segAria }}" style="display:grid;grid-template-columns:repeat(3, minmax(0, 1fr));gap:8px">
<sc-for list="{{ segs }}" as="o" hint-placeholder-count="3">
<button type="button" aria-pressed="{{ o.pressed }}" onClick="{{ o.pick }}" class="key" style="@@KEY@@;position:relative;height:48px;font:700 18px/20px @@FH@@;background:{{o.bg}};box-shadow:{{o.sh}}">@@LED@@{{ o.label }}</button>
</sc-for>
</div>
<p style="margin:0;font:500 14px/18px @@FB@@;color:{{ segNoteColor }}">{{ segNote }}</p>
</sc-if>
<sc-if value="{{ hasTip }}" hint-placeholder-val="{{ false }}">
<p style="margin:0;display:flex;align-items:center;gap:10px;font:400 15px/19px @@FB@@;color:#979BA3">@@PIN@@Tocca i punti nella scena per conoscere i pezzi.</p>
</sc-if>
</div>
</div>
<div style="flex:none;display:flex;gap:10px;margin-top:12px">
<button type="button" aria-label="Lezione precedente" disabled="{{ noBack }}" onClick="{{ back }}" class="key" style="@@KEY@@;width:54px;height:54px;flex:none;opacity:{{ backOp }}">@@BACK@@</button>
<sc-if value="{{ nextBtn }}" hint-placeholder-val="{{ true }}"><button type="button" onClick="{{ next }}" class="key" style="@@KEYY@@;flex:1;height:54px;@@CTAF@@">{{ nextLabel }}</button></sc-if>
<sc-if value="{{ nextLink }}" hint-placeholder-val="{{ false }}"><a href="@@AFTER@@" class="key" style="@@KEYY@@;flex:1;height:54px;@@CTAF@@">@@AFTERLABEL@@</a></sc-if>
</div>
</sc-if>
<sc-if value="{{ isPiece }}" hint-placeholder-val="{{ false }}">
<div class="{{ fade }}" aria-live="polite" style="flex:1;min-height:0;display:flex;flex-direction:column;padding-top:14px">
<h2 style="@@H2@@">{{ pName }}</h2>
<p style="@@TXT@@">{{ pText }}</p>
<div style="margin-top:auto;padding-top:10px;display:flex;flex-wrap:wrap;gap:8px">
<sc-for list="{{ pChips }}" as="ch" hint-placeholder-count="3"><span style="padding:5px 11px;border-radius:8px;border:1px solid rgba(255,255,255,.2);font:600 15px/18px @@FH@@;color:#F4F2EC">{{ ch.c }}</span></sc-for>
</div>
</div>
<div style="flex:none;display:flex;gap:10px;margin-top:12px">
<button type="button" onClick="{{ close }}" class="key" style="@@KEYY@@;flex:1;height:54px;@@CTAF@@">Torna alla lezione</button>
<button type="button" class="key" style="@@KEY@@;height:54px;padding:0 18px;font:600 18px/22px @@FH@@">Atlante</button>
</div>
</sc-if>
</section>
</div>
'''

LAB_JS = '''class Component extends DCLogic {
constructor(props) {
super(props);
this.state = Object.assign({ s: @@INIT@@, r: 1, bk: false, names: false, f: null, k: 0 }, @@RESET@@);      // RESET: i comandi che tornano al loro posto a ogni cambio di lezione
}
renderVals() {
const st = this.state, s = st.s;
const L = @@LESSONS@@;
const P = @@PIECES@@;
const N = @@TOTAL@@, LAST = @@LAST@@, INK = '@@INK@@';      // LAST: l'ultima lezione che si fa qui dentro
const v = {};
for (let i = 1; i <= LAST; i++) { v['g' + i] = s >= i ? 1 : 0; v['cl' + i] = s === i ? 'pop' : ''; }
let volt = '', amp = '', unit = 'mA', ctl = null, hide = null;      // unit: mA sul banco e per le luci, A quando la corrente è quella delle prese; hide: i punti da non mostrare adesso, per nome del pezzo
@@LOGIC@@
@@LCDJS@@
v.vDigits = lcd(volt); v.aDigits = lcd(amp);
v.aUnit = unit;
v.vAria = 'Tensione: ' + volt.trim().replace('.', ',') + ' volt'; v.aAria = 'Corrente: ' + amp.trim().replace('.', ',') + (unit === 'A' ? ' ampere' : ' milliampere');
const fp = st.f ? P.find((p) => p.id === st.f) : null;
v.cam = fp ? 'translate(' + (195 - 1.6 * fp.x).toFixed(1) + 'px,' + (@@CY@@ - 1.6 * fp.y).toFixed(1) + 'px) scale(1.6)' : 'translate(0px,0px) scale(1)';
const jump = (n) => this.setState(Object.assign({ s: n, f: null, k: st.k + 1 }, @@RESET@@));
const LP = { t: 'bottom:38px;left:50%;transform:translateX(-50%)', b: 'top:38px;left:50%;transform:translateX(-50%)', r: 'left:38px;top:50%;transform:translateY(-50%)', l: 'right:38px;top:50%;transform:translateY(-50%)' };
v.spots = P.filter((p) => s >= p.from && (!p.until || s <= p.until) && (!p.quiet || s <= p.quiet) && !(hide && hide[p.id])).map((p) => {      // quiet: dopo quella lezione il punto sparisce, ma il pezzo si tocca ancora
const isNew = p.from === s, on = st.f === p.id;
return { aria: p.act ? p.aria : 'Apri la scheda: ' + p.name, left: p.x + 'px', top: p.y + 'px',
ring: isNew && !st.f ? 'pulse' : '', rc: p.act ? '#FFC918' : '#FFFFFF', fill: p.act || on ? '#FFC918' : '#FFFFFF',
lab: on || (!st.f && (isNew || st.names)), name: p.name, lpos: on ? LP.t : LP[p.side],
lbg: isNew ? '#FFC918' : 'rgba(22,24,28,.92)', lfg: isNew ? '#1A1300' : '#F4F2EC',
tap: p.act ? acts[p.act] : () => this.setState({ f: on ? null : p.id, k: st.k + 1 }) };
});
const cur = L[s];
v.isLesson = !fp; v.isPiece = !!fp;
v.fade = st.k % 2 ? 'fa' : 'fb';
v.title = cur.t; v.text = cur.d;
v.lessonLabel = s === 0 ? 'Si parte da zero' : 'Lezione ' + s + ' di ' + N;
v.bars = Array.from({ length: N }, (_, i) => ({ bg: i < s - 1 ? INK : i === s - 1 ? '#FFFFFF' : 'rgba(255,255,255,.2)' }));
const sw = ctl && ctl.kind === 'sw' ? ctl : null, sg = ctl && ctl.kind === 'seg' ? ctl : null;
v.hasSwitch = !!sw; v.hasSeg = !!sg; v.hasTip = !ctl && s > 0;
if (sw) {
v.swLabel = sw.label; v.swState = sw.state; v.swOn = String(sw.on); v.swTap = sw.tap; v.swA = 'O'; v.swB = 'I';
v.swoBg = sw.on ? '#1B1D22' : '#3B4048'; v.swoFg = sw.on ? '#6F747C' : '#F4F2EC'; v.swiBg = sw.on ? '#FFC918' : '#1B1D22'; v.swiFg = sw.on ? '#1A1300' : '#6F747C';
}
if (sg) {
v.segAria = sg.aria; v.segNote = sg.note; v.segNoteColor = sg.warn ? '#FF9B85' : '#C6C8CC';
v.segs = sg.opts.map((o, i) => ({ label: o, pressed: String(i === sg.sel), pick: () => sg.pick(i),
bg: i === sg.sel ? 'linear-gradient(180deg,#1B1D22,#24272D)' : 'linear-gradient(180deg,#30343B,#23262C)',
sh: i === sg.sel ? 'inset 0 2px 3px rgba(0,0,0,.65)' : 'inset 0 1px 0 rgba(255,255,255,.1),0 2px 0 rgba(0,0,0,.55)',
led: i === sg.sel ? '#FFC918' : '#4A4F57', glow: i === sg.sel ? '0 0 6px #FFC918' : 'none' }));
}
if (fp) { v.pName = fp.full; v.pText = fp.desc; v.pChips = fp.chips.map((c) => ({ c })); v.close = () => this.setState({ f: null, k: st.k + 1 }); }
v.noBack = s === 0; v.backOp = s === 0 ? '0.4' : '1';
v.nextLabel = s === 0 ? 'Inizia la lezione 1' : s < LAST ? 'Prossima lezione' : 'Ricomincia da zero';
v.next = () => jump(s < LAST ? s + 1 : 0); v.back = () => jump(Math.max(0, s - 1));
v.nextLink = @@HASAFTER@@ && s === LAST; v.nextBtn = !v.nextLink;
v.namesOn = String(st.names); v.namesLed = st.names ? '#FFC918' : '#4A4F57'; v.namesGlow = st.names ? '0 0 6px #FFC918' : 'none';
v.toggleNames = () => this.setState({ names: !st.names });
return v;
}
}'''

def reset_of(c):
    """I comandi di un laboratorio col valore che riprendono a ogni cambio di lezione."""
    return dict(dict(sw=True, pw=True), **c.get('reset', {}))


LABS = {
    'Lab-Circuiti': dict(
        title='Laboratorio Circuiti', name='Circuiti', world='mat', total=12, init=0, scene=S.banco, spots='banco', prefix='ba',
        label='Vista 3D del banco di lavoro: a ogni lezione compare un pezzo del circuito',
        reset=dict(m6=0, rv=False, tb=0, bm=0, mg=0, mt=0, t0=0, v0=9, ps=0),
        logic='''const s6 = s >= 6;      // dalla sesta lezione il banco si riordina: ogni lezione ha il suo circuito
let swTap = () => this.setState({ sw: !st.sw });
const closed = s < 3 || st.sw, lamp = s >= 2 && !s6 && closed, ledOn = s >= 4 && !s6 && closed;
const iLed = 7000 / [220, 470, 1000][st.r];
v.on = lamp ? 1 : 0; v.led = ledOn ? [1, 0.8, 0.45][st.r] : 0; v.k1 = closed ? 1 : 0; v.k0 = closed ? 0 : 1; v.f1 = v.on; v.f2 = ledOn ? 1 : 0;
v.rb0 = st.r === 0 ? 1 : 0; v.rb1 = st.r === 1 ? 1 : 0; v.rb2 = st.r === 2 ? 1 : 0;
volt = s >= 1 ? ' 9.0' : ' 0.0'; amp = String(Math.round((lamp ? 100 : 0) + (ledOn ? iLed : 0))).padStart(3, ' ');
if (s6) { for (let i = 2; i <= LAST; i++) v['g' + i] = s === i ? 1 : 0; v.g1 = s === 8 || s > 10 ? 0 : 1; }
const acts = { sw: () => swTap() };
if (s === 3 || s === 5) ctl = { kind: 'sw', label: 'Interruttore', on: st.sw, state: st.sw ? 'Chiuso: la corrente passa' : 'Aperto: tutto fermo', tap: acts.sw };
if (s === 4) ctl = { kind: 'seg', aria: 'Valore della resistenza', opts: ['220 Ω', '470 Ω', '1 kΩ'], sel: st.r, pick: (i) => this.setState({ r: i }), warn: st.r === 0,
note: ['Nel LED passano 32 mA: troppi, oltre i 20 si rovina.', 'Nel LED passano 15 mA: il valore giusto.', 'Nel LED passano 7 mA: fa meno luce.'][st.r] };
if (s === 6) { const m = st.m6;      // una lampadina sola, due in serie, due in parallelo
v.l6a = [1, 0.3, 1][m]; v.l6b = [0, 0.3, 1][m]; v.w6r = m === 1 ? 0 : 1; v.w6s = m === 1 ? 1 : 0; v.w6p = m === 2 ? 1 : 0; v.f61 = v.w6r; v.f6s = v.w6s; v.f6p = v.w6p;
amp = ['100', ' 50', '200'][m];
ctl = { kind: 'seg', aria: 'Come collegare le lampadine', opts: ['Una sola', 'In serie', 'Parallelo'], sel: m, pick: (i) => this.setState({ m6: i }),
note: ['Una lampadina: 9 V tutti per lei, 100 mA.', 'In serie si dividono i 9 V: 4,5 V a testa, 50 mA.', 'In parallelo 9 V a ciascuna: la pila dà 200 mA.'][m] }; }
if (s === 7) {      // il condensatore si scarica nel LED: la sua tensione cala nel tempo, e con lei la corrente
const el = (performance.now() - (st.t0 || 0)) / 1000, vc = st.sw ? 9 : 2 + ((st.v0 || 9) - 2) * Math.exp(-el / 1.03), i7 = Math.max(0, (vc - 2) / 0.47);
v.k71 = st.sw ? 1 : 0; v.k70 = st.sw ? 0 : 1; v.led7 = 0.8 * Math.min(1, i7 / 14.9); v.h7 = vc > 2.6 ? 1 : 0; v.f7 = v.k71; v.f7d = !st.sw && i7 > 0.8 ? 1 : 0;
volt = vc.toFixed(1).padStart(4, ' '); amp = String(Math.round(i7)).padStart(3, ' '); v.anim = !st.sw && i7 > 0.05;
swTap = () => this.setState({ sw: !st.sw, t0: performance.now(), v0: vc });
ctl = { kind: 'sw', label: 'Interruttore', on: st.sw, state: st.sw ? 'Chiuso: la pila lo carica' : i7 > 0.05 ? 'Aperto: il LED lo tiene lui' : 'A 2 V il LED si spegne', tap: acts.sw }; }
if (s === 8) { const rv = st.rv;      // la pila girata: il diodo da solo blocca, il ponte raddrizza
v.b8n = rv ? 0 : 1; v.b8f = rv ? 1 : 0; v.l8 = rv ? 0 : 0.95; v.led8 = 0.75; v.f8a = v.b8n; v.f8n = v.b8n; v.f8r = v.b8f;
amp = rv ? ' 12' : '104';
ctl = { kind: 'sw', label: 'Pila girata', on: rv, state: rv ? 'Girata: il diodo blocca, il ponte no' : 'Dritta: lampadina e LED accesi', tap: () => this.setState({ rv: !rv }) }; }
if (s === 9) { const b = st.tb;      // la corrente di base: niente, poca, abbastanza da aprirlo del tutto
v.l9 = [0, 0.3, 1][b]; v.bw9 = b ? 1 : 0; v.r9a = b === 2 ? 0 : 1; v.r9b = b === 2 ? 1 : 0; v.f9c = v.bw9; v.f9b = v.bw9;
amp = ['  0', ' 38', ' 98'][b];
ctl = { kind: 'seg', aria: 'Resistenza collegata alla base', opts: ['Staccata', '22 kΩ', '4,7 kΩ'], sel: b, pick: (i) => this.setState({ tb: i }),
note: ['Base a secco: transistor chiuso, lampadina spenta.', 'Alla base 0,4 mA: nel collettore ne passano 38.', 'Base 1,8 mA: tutto aperto, alla lampadina 98 mA.'][b] }; }
if (s === 10) { const m = st.bm, ok = m !== 2;      // la breadboard com'è, com'è dentro, e l'errore di un foro
v.bb10 = m === 0 ? 1 : 0.16; v.st10 = m ? 1 : 0; v.ro10 = ok ? 1 : 0; v.re10 = ok ? 0 : 1; v.led10 = ok ? 0.8 : 0; v.f10 = v.ro10;
amp = ok ? ' 15' : '  0';
ctl = { kind: 'seg', aria: 'Che cosa guardare', opts: ['Montata', 'Dentro', 'Errore'], sel: m, pick: (i) => this.setState({ bm: i }), warn: m === 2,
note: ['Niente saldature: i piedini si infilano nei fori.', 'Dentro, ogni fila di cinque fori è una striscia sola.', 'Un foro più in là è un’altra striscia: LED spento.'][m] }; }
if (s === 11) {      // il magnete cade (o risale piano) dentro la bobina: la tensione dipende da dove sta e da quanto corre
const ZT = 42, ZB = 7.1, ZC = 22, mt = st.mt || 0, el = (performance.now() - (st.t0 || 0)) / 1000;
let z = ZT, vz = 0, moving = false;
if (mt && st.mg) { const u = Math.min(1, el / 2.2); z = ZT - (ZT - ZB) * u * u; vz = u < 1 ? -2 * (ZT - ZB) * u / 2.2 : 0; moving = u < 1; }
if (mt && !st.mg) { const u = Math.min(1, el / 5); z = ZB + (ZT - ZB) * u * u * (3 - 2 * u); vz = u < 1 ? (ZT - ZB) * 6 * u * (1 - u) / 5 : 0; moving = u < 1; }
const q = (z - ZC) / 6, e11 = -0.5 * q * Math.pow(1 + q * q, -2.5) * vz, i11 = Math.max(0, Math.abs(e11) - 1.8) / 0.1;
v.mz = z - ZT; v.led11a = e11 > 1.8 ? Math.min(1, e11 - 1.8) : 0; v.led11b = e11 < -1.8 ? Math.min(1, -e11 - 1.8) : 0;
volt = (e11 < -0.05 ? '-' : ' ') + Math.abs(e11).toFixed(1); amp = String(Math.round(i11)).padStart(3, ' '); v.anim = moving; v.fit = 'bobina';
ctl = { kind: 'sw', label: 'Magnete', on: !!st.mg, tap: () => this.setState({ mg: st.mg ? 0 : 1, mt: mt + 1, t0: performance.now() }),
state: st.mg ? (moving ? 'Cade dentro la bobina, al rallentatore' : 'Caduto: passando ha acceso i LED') : !mt ? 'In alto: lascialo cadere' : moving ? 'Risale piano piano' : 'Risalito piano: poca tensione' }; }
if (s === 12) { const m = st.ps;      // l'oscilloscopio guarda dopo il trasformatore, dopo il ponte, e col condensatore
v.w1 = m === 0 ? 1 : 0; v.w2 = m === 1 ? 1 : 0; v.w3 = m === 2 ? 1 : 0; v.pr1 = v.w1; v.pr2 = m ? 1 : 0; v.c12 = v.w3; v.k12 = m === 2 ? 'pop' : ''; v.l12 = m === 2 ? 1 : 0.55; v.f12 = 1;
volt = [' 7.5', ' 5.4', ' 9.0'][m]; amp = [' 60', ' 60', '100'][m]; v.fit = 'alim';
ctl = { kind: 'seg', aria: 'Che cosa guardare con l’oscilloscopio', opts: ['Alternata', 'Col ponte', 'Spianata'], sel: m, pick: (i) => this.setState({ ps: i }),
note: ['Dal trasformatore escono 7,5 V alternati.', 'Dopo il ponte: sempre lo stesso verso, ma a gobbe.', 'Il condensatore riempie i vuoti: 9 V quasi fermi.'][m] }; }''',
        lessons=[
            dict(t='Un banco vuoto', d='Qui non c’è ancora niente. Ogni lezione appoggia un pezzo sul banco e te lo fa provare.'),
            dict(t='La pila', d='Tra i suoi poli ci sono 9 volt: è la spinta. Senza un percorso chiuso, però, non scorre nessuna corrente.'),
            dict(t='Il filo e la lampadina', d='L’anello è chiuso: la corrente esce dal +, attraversa la lampadina e rientra dal −. Segui i trattini.'),
            dict(t='L’interruttore', d='Apre e chiude l’anello. Basta un punto interrotto e la corrente si ferma dappertutto.'),
            dict(t='Resistenza e LED', d='La resistenza decide quanta corrente attraversa il LED. Cambiala e guarda il display.'),
            dict(t='Il multimetro', d='Puntali sui poli della pila: 9,0 V. La tensione si misura in parallelo a ciò che vuoi misurare.'),
            dict(t='Serie e parallelo', d='Due lampadine si collegano in due modi: una dopo l’altra, oppure fianco a fianco.'),
            dict(t='Il condensatore', d='Il condensatore è un piccolo serbatoio di carica. Apri l’interruttore: per un paio di secondi è lui a tenere acceso il LED.'),
            dict(t='Il diodo e il ponte', d='Il diodo fa passare la corrente in un verso solo. Quattro diodi a ponte la raddrizzano: al LED arriva sempre dal lato giusto.'),
            dict(t='Il transistor', d='Una corrente piccola sulla base ne comanda una cento volte più grande nel collettore.'),
            dict(t='La breadboard', d='Sulla breadboard i circuiti si montano senza saldare: i fori sono già collegati tra loro.'),
            dict(t='Il magnete e la bobina', d='Qui la pila non c’è. Un magnete che attraversa la bobina fa nascere una tensione nel filo: più corre, più è alta.'),
            dict(t='L’alimentatore', d='Tre passi dalla presa alla continua: abbassare, raddrizzare, spianare.'),
        ],
        pieces=[
            dict(id='pila', frm=1, quiet=5, max=5, side='t', name='Pila da 9 V', full='Pila da 9 V', desc='È la sorgente: tiene 9 volt tra i suoi due poli e spinge la corrente dal + verso il −.', chips=['9 V', 'corrente continua', 'sorgente']),
            dict(id='lampadina', frm=2, quiet=5, max=5, side='r', name='Lampadina', full='Lampadina', desc='Dentro c’è un filo sottilissimo: la corrente lo scalda fino a farlo brillare.', chips=['9 V', '100 mA', 'carico']),
            dict(id='interruttore', frm=3, quiet=5, max=5, side='b', name='Interruttore', act='sw', aria='Interruttore: apri o chiudi'),
            dict(id='resled', frm=4, quiet=5, max=5, side='t', name='Resistenza e LED', full='Resistenza e LED', desc='Al LED bastano pochi milliampere. La resistenza in serie li limita: senza, si brucerebbe.', chips=['2 V sul LED', 'in serie', 'bande colorate']),
            dict(id='multimetro', frm=5, quiet=5, max=5, side='b', name='Multimetro', full='Multimetro', desc='Misura tensione, corrente e resistenza. Qui fa da voltmetro, coi puntali sui poli della pila.', chips=['9,0 V', 'in parallelo']),
            dict(id='serie', frm=6, quiet=6, max=6, at='lampada2', side='t', name='Due lampadine', full='Serie e parallelo', desc='Due modi di collegare più pezzi alla stessa pila: uno dopo l’altro, oppure fianco a fianco.', chips=['in serie', 'in parallelo']),
            dict(id='condensatore', frm=7, quiet=7, max=7, side='t', name='Condensatore', full='Condensatore', desc='Un piccolo serbatoio di carica: si riempie in un attimo e la restituisce quando la pila non c’è.', chips=['2200 µF', '16 V', 'ha un verso']),
            dict(id='diodo', frm=8, quiet=8, max=8, side='t', name='Diodo', full='Diodo', desc='Una valvola per la corrente: la lascia passare in un verso e la blocca nell’altro.', chips=['0,7 V', 'la fascia è il catodo']),
            dict(id='ponte', frm=8, quiet=8, max=8, side='b', name='Ponte di diodi', full='Ponte di diodi', desc='Quattro diodi a rombo: da qualunque verso arrivi la tensione, in uscita il più sta sempre dallo stesso lato.', chips=['4 diodi', 'raddrizza', '−1,4 V']),
            dict(id='transistor', frm=9, quiet=9, max=9, side='r', name='Transistor', full='Transistor', desc='Un rubinetto comandato: una corrente piccola sulla base ne regola una grande tra collettore ed emettitore.', chips=['NPN', 'guadagno 100', 'tre piedini']),
            dict(id='breadboard', frm=10, quiet=10, max=10, side='b', name='Breadboard', full='Breadboard', desc='Una base piena di fori già collegati tra loro: ci si montano i circuiti senza saldare.', chips=['senza saldature', 'file da 5 fori', 'due binari']),
            dict(id='bobina', frm=11, quiet=11, max=11, side='r', name='Bobina', full='Bobina', desc='Filo di rame avvolto in tante spire: se il campo magnetico che la attraversa cambia, ai suoi capi nasce una tensione.', chips=['600 spire', 'rame smaltato']),
            dict(id='magnete', frm=11, quiet=11, max=11, side='t', name='Magnete', full='Magnete', desc='Un cilindretto di neodimio. Fermo non fa nulla: è muovendosi che fa nascere tensione nella bobina.', chips=['neodimio', 'nord e sud']),
            dict(id='trasformatore', frm=12, side='t', name='Trasformatore', full='Trasformatore', desc='Due bobine sullo stesso nucleo di ferro: cambia la tensione alternata, qui da 230 a 7,5 volt.', chips=['230 V → 7,5 V', 'solo alternata']),
            dict(id='oscilloscopio', frm=12, side='t', name='Oscilloscopio', full='Oscilloscopio', desc='Lo strumento che disegna come cambia la tensione nel tempo.', chips=['tensione nel tempo', '50 onde al secondo']),
        ]),
    'Lab-Elettricista': dict(
        title='Laboratorio Elettricista', name='Elettricista', world='blue', total=10, init=4, after=('Lezione-deviatore.dc.html', 'Prossima lezione'), scene=lambda sc: S.casa(sc, 'lab'), spots='casa', prefix='ca',
        reset=dict(c7=0, c8=0, c9=0, c10=0, fx=False, fnd=False, t0=0),
        label='Vista 3D di una stanza con le pareti aperte: a ogni lezione compare un pezzo dell’impianto',
        logic='''const el = (performance.now() - (st.t0 || 0)) / 1000, late = s >= 7;      // dalla settima lezione la luce resta accesa e si lavora sul resto dell'impianto
let trip = 0;      // chi ha staccato: 1 il differenziale (dal quadro in giù è tutto spento), 2 il contatore (tutta la casa)
if (s === 7 && st.c7 === 2 && el > 2.6) trip = 2;
if (s === 8 && st.c8 === 1 && el > 2.0) trip = 1;
const key = s === 10 || (late && st.sw);      // il tasto dell'interruttore nelle ultime lezioni: si può sempre premere, tranne nella decima dove resta acceso per cercare il guasto
const lit = s === 4 || (s === 5 && st.sw) || (late && s < 10 && key && !trip) || (s === 10 && st.fx);
v.on = lit ? 1 : 0; v.fa = s === 4 ? 1 : 0; v.fb = lit && s !== 4 ? 1 : 0;
v.ron = late ? (key ? 1 : 0) : v.on; v.roff = v.ron ? 0 : 1;      // quando salta la corrente la lampada si spegne, ma il tasto resta dov'è
v.lvq = trip === 2 ? 0 : 1; v.liv = trip ? 0 : 1; v.ret = late ? (v.liv && v.ron ? 1 : 0) : v.on;
v.g7x = s === 7 ? 1 : 0; v.g8x = s === 8 ? 1 : 0; v.g9 = s === 9 ? 1 : 0; v.pe8 = 1;
volt = s >= 1 ? '230' : '  0'; amp = lit ? ' 39' : '  0';
const acts = { sw: () => { if (s !== 10) this.setState({ sw: !st.sw }); }, fix: () => this.setState({ fx: true }) };
if (s === 5) ctl = { kind: 'sw', label: 'Interruttore', on: st.sw, state: st.sw ? 'Acceso: la fase arriva alla lampada' : 'Spento: alla lampada non arriva tensione', tap: acts.sw };
if (s === 7) { const c = st.c7, n = trip ? 0 : c;      // le stufette accese: nessuna, una, tutte e due (e allora il contatore stacca)
v.h7a = n >= 1 ? 1 : 0; v.h7b = n >= 2 ? 1 : 0; v.f7a = v.h7a; v.f7b = v.h7b;
unit = 'A'; volt = trip ? '  0' : '230'; amp = [' 0.0', ' 9.6', '19.1'][n]; v.anim = c === 2 && !trip;
ctl = { kind: 'seg', aria: 'Stufette accese', opts: ['Spente', 'Una', 'Due'], sel: c, pick: (i) => this.setState({ c7: i, t0: performance.now() }), warn: c === 2,
note: ['Le prese sono in parallelo: 230 V a ognuna.', 'Una stufetta da 2200 W: sulla linea 9,6 A.', trip ? 'Troppo per 3 kW: il contatore ha staccato tutto.' : 'Due stufette: 19 A, cioè 4,4 kW. Troppo…'][c] }; }
if (s === 8) { const c = st.c8;      // la lavatrice: a posto, col guasto verso la carcassa, e lo stesso guasto senza il filo di terra
v.g8f = c ? 1 : 0; v.pe8 = c === 2 ? 0 : 1; v.x8 = c === 2 ? 1 : 0; v.c8 = v.x8; v.p8 = v.x8;
v.f8n = trip ? 0 : 1; v.f8e = c === 1 && !trip ? 1 : 0; v.fit = 'terra';
unit = 'A'; volt = trip ? '  0' : '230'; amp = trip ? ' 0.0' : ' 8.7'; v.anim = c === 1 && !trip;
ctl = { kind: 'seg', aria: 'Che cosa succede alla lavatrice', opts: ['A posto', 'Guasto', 'Senza terra'], sel: c, pick: (i) => this.setState({ c8: i, t0: performance.now() }), warn: c === 2,
note: ['Tutto a posto: nel giallo-verde non passa niente.', trip ? 'Il differenziale ha staccato: nessuno si fa male.' : 'La dispersione corre a terra dal giallo-verde…', 'Senza terra la carcassa resta a 230 V: pericolo.'][c] }; }
if (s === 9) { const c = st.c9;      // la casa intera, poi il bagno e la cucina da vicino
v.h9 = c === 2 ? 1 : 0; v.f9 = v.h9; v.fit = ['casa9', 'bagno', 'cucina'][c];
hide = { dedicata: c === 1, zone: c === 2 };      // guardando una stanza da vicino, il punto dell'altra finirebbe sul bordo
unit = 'A'; amp = c === 2 ? ' 9.6' : ' 0.0';
ctl = { kind: 'seg', aria: 'Quale stanza guardare', opts: ['Insieme', 'Bagno', 'Cucina'], sel: c, pick: (i) => this.setState({ c9: i }),
note: ['Acqua da una parte, carichi grossi dall’altra.', 'Niente prese a meno di 60 cm da vasca e doccia.', 'Forno e piano cottura: una linea solo per loro.'][c] }; }
if (s === 10) { const c = st.c10, fx = !!st.fx, found = !!st.fnd;      // il tester al quadro, in scatola, alla lampada; trovato il punto, si stringe il morsetto
v.t10a = c === 0 ? 1 : 0; v.t10b = c === 1 ? 1 : 0; v.t10c = c === 2 ? 1 : 0; v.t10c0 = fx ? 0 : 1; v.t10c1 = fx ? 1 : 0; v.x10 = found && !fx ? 1 : 0; v.fit = 'terra';
volt = c === 2 && !fx ? '  0' : '230';
hide = { tester: true, guasto: !found || fx };
ctl = { kind: 'seg', aria: 'Dove misurare col tester', opts: ['Al quadro', 'In scatola', 'Lampada'], sel: c, pick: (i) => this.setState({ c10: i, fnd: found || i === 2 }), warn: c === 2 && !fx,
note: fx ? 'Morsetto stretto: 230 V fino alla lampada.' : ['Al quadro 230 V: la linea parte bene.', 'In scatola 230 V: fin qui la tensione arriva.', 'Alla lampada 0 V: si perde in scatola. Tocca il punto.'][c] }; }''',
        lessons=[
            dict(t='Una stanza vuota', d='Pareti aperte e nessun filo. Qui costruisci un impianto vero e vedi la corrente dentro i muri.'),
            dict(t='Il contatore', d='Dalla rete arrivano due fili: la fase, marrone, e il neutro, blu. Tra loro ci sono 230 volt.'),
            dict(t='Il quadro elettrico', d='Qui la linea viene divisa e protetta: il magnetotermico dalla troppa corrente, il differenziale dalle dispersioni.'),
            dict(t='Il primo cavo', d='Fase, neutro e terra nello stesso tubo. C’è tensione, lo dice l’alone, ma il circuito è aperto: niente corrente.'),
            dict(t='La lampada', d='Tra fase e neutro la lampada chiude il circuito: la corrente va e torna. Così però resta sempre accesa.'),
            dict(t='L’interruttore', d='Va sempre sulla fase: a luce spenta al portalampada non deve arrivare tensione. Premilo e guarda l’alone.'),
            dict(t='Il deviatore', d='Due comandi per la stessa luce: questa lezione si fa in una schermata tutta sua.'),
            dict(t='Le prese', d='Una linea tutta loro: fili più grossi e un magnetotermico da 16 A. Ogni stufetta aggiunge la sua corrente.'),
            dict(t='La messa a terra', d='Il giallo-verde lega le carcasse di metallo al terreno: un guasto scarica lì, non su chi tocca.'),
            dict(t='Bagno e cucina', d='Due stanze con regole in più: dove c’è acqua le prese stanno lontane, i carichi grossi hanno una linea loro.'),
            dict(t='Cerca il guasto', d='La luce non si accende. Segui la tensione col tester: dove sparisce, lì c’è il guasto.'),
        ],
        pieces=[
            dict(id='contatore', frm=1, quiet=5, side='b', name='Contatore', full='Contatore', desc='Misura l’energia che la casa prende dalla rete, in chilowattora. Da qui in poi l’impianto è tuo.', chips=['230 V', '3 kW', 'kWh'], apri='Coperchio', aperto='Dentro: la fase passa per lo shunt, che misura la corrente, e per il relè di distacco. Il neutro passa dritto. Quello vero è sigillato.'),
            dict(id='quadro', frm=2, quiet=5, side='t', name='Quadro', full='Quadro elettrico', desc='Divide l’impianto in linee e protegge ognuna. Nelle prossime lezioni lo apri e lo cabli.', chips=['C10 luci', 'C16 prese', '30 mA'], apri='Sportello', aperto='Dal differenziale la fase scende al pettine e sale nei due magnetotermici: C10 per le luci, C16 per le prese. In basso la barra di terra.'),
            dict(id='cavi', frm=3, quiet=5, side='t', name='Tubo e cavi', full='Tubo e cavi', desc='Marrone la fase, blu il neutro, giallo-verde la terra. Le giunzioni si fanno solo nelle scatole.', chips=['1,5 mm² luci', '2,5 mm² prese']),
            dict(id='lampada', frm=4, quiet=5, side='b', name='Punto luce', full='Punto luce', desc='La lampada sta tra fase e neutro. La terra arriva fin qui per i lampadari di metallo.', chips=['9 W', '39 mA']),
            dict(id='interruttore', frm=5, quiet=5, side='b', name='Interruttore', act='sw', aria='Interruttore: accendi o spegni la luce'),
            dict(id='presa', frm=7, quiet=7, max=7, side='t', name='Presa', full='Presa', desc='Tre fori in fila: fase e neutro ai lati, la terra al centro. Da qui i 230 volt arrivano agli apparecchi.', chips=['10/16 A', '2,5 mm²', 'terra al centro']),
            dict(id='stufetta', frm=7, until=7, side='r', name='Stufetta', full='Stufetta', desc='Un carico grosso: 2200 watt, quasi 10 ampere. Ne bastano due per superare quello che il contratto di casa concede.', chips=['2200 W', '9,6 A']),
            dict(id='terra', frm=8, quiet=8, max=8, side='t', name='Dispersore', full='Dispersore di terra', desc='Un picchetto di rame piantato nel terreno fuori casa: è lì che finisce il filo giallo-verde di tutto l’impianto.', chips=['picchetto', 'giallo-verde', 'nel terreno']),
            dict(id='differenziale', frm=8, quiet=8, max=8, side='t', name='Differenziale', full='Differenziale', desc='Il salvavita: confronta la corrente che va con quella che torna e, se ne manca un po’, stacca in un attimo.', chips=['30 mA', 'tasto di prova', 'salvavita']),
            dict(id='zone', frm=9, until=9, side='t', name='Zone del bagno', full='Zone del bagno', desc='Attorno a vasca e doccia lo spazio è diviso in zone: più sei vicino all’acqua, meno cose elettriche puoi mettere.', chips=['zona 1', 'zona 2', '60 cm']),
            dict(id='dedicata', frm=9, until=9, side='t', name='Linea dedicata', full='Linea dedicata', desc='Un cavo che dal quadro va a un solo apparecchio, con il suo magnetotermico: così forno e piano non pesano sulle altre prese.', chips=['forno', 'piano cottura', 'un cavo solo']),
            dict(id='tester', frm=10, side='t', name='Tester', full='Tester', desc='Il multimetro usato da voltmetro: coi due puntali dice quanta tensione c’è tra due fili.', chips=['230 V ~', 'due puntali']),
            dict(id='guasto', frm=10, side='b', name='Morsetto lento', act='fix', aria='Morsetto lento in scatola: stringilo'),
        ]),
    'Lab-PCB': dict(
        title='Laboratorio Schede e PCB', name='Schede e PCB', world='cad', total=10, init=5, scene=S.scheda, spots='scheda', prefix='sk',
        reset=dict(xr=True, fam=0, gp=True, net=0, ph=0),
        label='Vista 3D di una scheda elettronica che nasce strato dopo strato, una lezione alla volta',
        logic='''v.g0 = s === 0 ? 1 : 0; v.c1 = s === 1 ? 1 : 0; v.c2 = s === 2 ? 1 : 0;
const fam = s === 7 ? st.fam : 0, gp = s === 8 && st.gp, ph = s === 10 ? st.ph : 2;
const xr = !st.f && ((s === 6 && st.xr) || fam > 0 || s === 8);      // la vista in trasparenza: scheda di vetro, spessore ingrandito
const live = s >= 4 && s < 10 && st.pw;
v.c3 = s >= 3 && !xr ? 1 : 0; v.lam = xr ? 0 : 1; v.gls = xr ? 1 : 0; v.xt = v.gls; v.xv = v.gls; v.bx = v.gls;
v.xk = xr ? 5 : 1; v.xl = xr ? 9.6 : 0;
v.xg = xr && !gp ? 1 : 0; v.v6 = v.xg; v.b6 = v.xg; v.xs = xr && gp ? 1 : 0; v.v8 = v.xs; v.b8 = v.xs;
v.th = fam === 2 ? 0 : 1; v.sm = fam === 1 ? 0 : 1; v.tb = xr && v.th ? 1 : 0; v.bt = v.tb;
if (ph < 2) { v.g4 = 0; v.g5 = 0; } else if (s === 10) { v.cl4 = 'pop'; v.cl5 = 'pop'; }      // in fabbrica i pezzi compaiono solo alla fine, e arrivano dall'alto
v.g9 = s === 9 ? 1 : 0; v.wr = s < 10 ? 1 : 0;
v.p4 = live ? 1 : 0; v.p5 = s >= 5 && live ? 1 : 0; v.bk = s >= 5 && st.bk ? 'blink' : '';
v.f4 = v.p4 && !gp && fam !== 2 ? 1 : 0; v.f5 = v.p5 && !gp && fam !== 1 ? 1 : 0;
v.p6 = xr && live && !gp && fam === 0 ? 1 : 0; v.q4 = xr && gp && live ? 1 : 0; v.q5 = v.q4;
v.n1 = s === 9 && st.net === 0 ? 1 : 0; v.n2 = s === 9 && st.net === 1 ? 1 : 0; v.n3 = s === 9 && st.net === 2 ? 1 : 0;
v.pa = s === 10 && ph === 1 ? 1 : 0; v.sb = s === 10 && ph === 2 ? 1 : 0;
v.fit = s === 9 ? 'schema' : st.f ? null : xr ? 'xray' : s === 10 && ph === 0 ? 'panel' : null;      // alla lezione dello schema la scena resta girata verso il foglio, anche col pezzo isolato
hide = { piano: !gp, pasta: s === 10 && ph === 0, tht: fam === 2, smt: fam === 1 };
volt = live ? ' 5.0' : ' 0.0'; amp = live ? (s >= 5 ? ' 21' : '  9') : '  0';
const acts = { pw: () => this.setState({ pw: !st.pw }) };
if (s === 4) ctl = { kind: 'sw', label: 'Alimentazione', on: st.pw, state: st.pw ? 'Collegata: 5 V al morsetto' : 'Scollegata: scheda spenta', tap: acts.pw };
if (s === 5) ctl = { kind: 'sw', label: 'Programma: lampeggio', on: st.bk, state: st.bk ? 'Il chip accende e spegne il LED' : 'Il chip tiene il LED acceso', tap: () => this.setState({ bk: !st.bk }) };
if (s === 6) ctl = { kind: 'sw', label: 'Vista in trasparenza', on: st.xr, state: st.xr ? 'Rame sopra arancio, sotto azzurro' : 'Scheda vera: il rame sotto è nascosto', tap: () => this.setState({ xr: !st.xr }) };
if (s === 7) ctl = { kind: 'seg', aria: 'Componenti da mostrare', opts: ['Tutti', 'A foro', 'SMD'], sel: st.fam, pick: (i) => this.setState({ fam: i }),
note: ['Su questa scheda: 5 a foro passante e 6 SMD.', 'I piedini attraversano la scheda: saldati sotto.', 'Appoggiati sulle piazzole: saldati sopra.'][st.fam] };
if (s === 8) ctl = { kind: 'sw', label: 'Piano di massa', on: st.gp, state: st.gp ? 'Acceso: il ritorno passa dal piano' : 'Spento: il ritorno fa il giro lungo', tap: () => this.setState({ gp: !st.gp }) };
if (s === 9) ctl = { kind: 'seg', aria: 'Collegamento da accendere', opts: ['+5 V', '3,3 V', 'Massa'], sel: st.net, pick: (i) => this.setState({ net: i }),
note: ['I 5 volt: dal morsetto a R1 e al regolatore U1.', 'I 3,3 volt: da U1 al chip U2 e ai condensatori.', 'La massa: il ritorno comune di tutti i pezzi.'][st.net] };
if (s === 10) ctl = { kind: 'seg', aria: 'Fase della produzione', opts: ['Pannello', 'Pasta', 'Forno'], sel: st.ph, pick: (i) => this.setState({ ph: i }),
note: ['Quattro schede in una cornice, unite da ponticelli.', 'Con lo stencil la pasta va solo sulle piazzole.', 'Posati gli SMD, il forno li salda. Poi quelli a foro.'][st.ph] };''',
        lessons=[
            dict(t='Uno spazio vuoto', d='Solo il contorno della scheda che nascerà. La vedrai crescere uno strato alla volta.'),
            dict(t='Il laminato', d='La base di ogni scheda: vetroresina, detta FR-4, coperta da un foglio di rame più sottile di un capello.'),
            dict(t='Piste e piazzole', d='Si toglie il rame che non serve. Restano le piste, che fanno da fili, e le piazzole per saldare.'),
            dict(t='Solder mask e serigrafia', d='La vernice isola le piste e lascia scoperte le piazzole. Le scritte dicono dove va ogni componente.'),
            dict(t='I primi componenti', d='Saldati, chiudono il circuito: dal morsetto la corrente passa nella resistenza, accende il LED e torna.'),
            dict(t='Regolatore e chip', d='Il regolatore porta i 5 V a 3,3 V per il microcontrollore, che esegue il programma e comanda il secondo LED.'),
            dict(t='Fori e vie', d='Sotto c’è un secondo strato di rame. Le vie, fori ramati, portano una pista da una faccia all’altra. Qui lo spessore è ingrandito.'),
            dict(t='SMD e THT', d='I pezzi si montano in due modi: coi piedini dentro i fori, oppure appoggiati sulle piazzole.'),
            dict(t='Il piano di massa', d='Il rame libero di sotto diventa un piano unico collegato al negativo: ogni pezzo ci arriva con un piedino o una via.'),
            dict(t='Dallo schema al layout', d='Lo schema dice che cosa è collegato a che cosa. Il layout decide dove passa il rame.'),
            dict(t='Come si produce', d='In fabbrica le schede nascono a pannelli e si saldano tutte insieme, a macchina.'),
        ],
        pieces=[
            dict(id='laminato', frm=1, until=1, at='scheda', side='b', name='Laminato FR-4', full='Laminato FR-4', desc='Vetroresina rigida e isolante, con un foglio di rame incollato sopra. È la base di quasi tutte le schede.', chips=['spessore 1,6 mm', 'rame 35 µm']),
            dict(id='piste', frm=2, until=2, at='scheda', side='b', name='Piste e piazzole', full='Piste e piazzole', desc='Le piste sono i fili della scheda, le piazzole i punti dove si salda. I fori metallizzati sono le vie.', chips=['piste', 'piazzole', 'vie']),
            dict(id='mask', frm=3, quiet=5, at='scheda', side='b', name='Solder mask', full='Solder mask', desc='La vernice verde isola le piste ed evita ponti di stagno. Le scritte bianche sono la serigrafia.', chips=['vernice isolante', 'serigrafia']),
            dict(id='morsetto', frm=4, quiet=5, side='t', name='Morsetto 5 V', act='pw', aria='Morsetto: collega o scollega l’alimentazione'),
            dict(id='resled', frm=4, quiet=5, side='b', name='Resistenza e LED', full='Resistenza e LED', desc='Gli stessi del banco, saldati nei fori: la resistenza limita la corrente che accende il LED.', chips=['330 Ω', '9 mA', 'a foro passante']),
            dict(id='regcap', frm=5, quiet=5, side='t', name='Regolatore', full='Regolatore e condensatore', desc='Il regolatore abbassa i 5 V a 3,3 V per il chip. Il condensatore accanto assorbe gli sbalzi.', chips=['3,3 V', '100 µF']),
            dict(id='mcu', frm=5, quiet=5, side='r', name='Microcontrollore', full='Microcontrollore', desc='Un piccolo computer in un chip: esegue il programma e accende o spegne i suoi piedini.', chips=['3,3 V', '28 piedini', 'montaggio superficiale']),
            dict(id='via', frm=6, quiet=6, side='t', name='Via', full='Via', desc='Un forellino con la parete ramata: unisce una pista di sopra a una di sotto.', chips=['foro da 0,3 mm', 'parete ramata']),
            dict(id='sotto', frm=6, quiet=6, side='b', name='Strato di sotto', full='Strato di sotto', desc='La seconda faccia di rame: ci passano le piste che sopra non trovano strada.', chips=['secondo strato', 'vernice anche qui']),
            dict(id='tht', frm=7, quiet=7, side='t', name='A foro passante', full='Montaggio a foro passante (THT)', desc='I piedini attraversano la scheda dentro fori ramati e si saldano dall’altra parte.', chips=['THT', 'robusto', 'si salda anche a mano']),
            dict(id='smt', frm=7, quiet=7, side='b', name='In superficie', full='Montaggio superficiale (SMD)', desc='Il pezzo sta appoggiato sulle piazzole e si salda dallo stesso lato, senza fori.', chips=['SMD', 'minuscolo', 'lo posa una macchina']),
            dict(id='piano', frm=8, quiet=8, side='b', name='Piano di massa', full='Piano di massa', desc='Una distesa di rame collegata al negativo: fa da ritorno comune a tutta la scheda.', chips=['GND', '0 V', 'ritorno comune']),
            dict(id='schema', frm=9, until=9, side='r', name='Schema', full='Schema elettrico', desc='Il disegno dei collegamenti: simboli al posto dei pezzi, linee al posto del rame.', chips=['simboli', 'sigle', 'collegamenti']),
            dict(id='pannello', frm=10, until=10, side='t', name='Pannello', full='Pannello', desc='Più schede uguali in un’unica lastra: si lavorano insieme e si separano alla fine.', chips=['4 schede', 'cornice', 'ponticelli']),
            dict(id='pasta', frm=10, side='b', name='Pasta saldante', full='Pasta saldante', desc='Una crema di stagno in polvere: tiene fermi i pezzi e nel forno diventa la saldatura.', chips=['stencil', 'forno a 240 °C', 'rifusione']),
        ]),
}

STH, SH = 520, 348
BOX = (8, 88, 374, 392)


def rgba0(hexcol):
    h = hexcol.lstrip('#')
    return 'rgba(%d,%d,%d,0)' % tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lab(key):
    c = LABS[key]
    w = WORLD[c['world']]
    sc, defs, body = build(c['scene'], 390, STH, box=BOX, prefix=c['prefix'])
    pieces = []
    for p in c['pieces']:
        X, Y = sc.P(*S.SPOTS[c['spots']][p.get('at', p['id'])], track=False)
        q = dict(id=p['id'], x=round(X, 1), y=round(Y, 1), side=p['side'], name=p['name'])
        q['from'] = p['frm']
        for k in ('until', 'quiet', 'max', 'act', 'aria', 'full', 'desc', 'chips'):
            if k in p:
                q[k] = p[k]
        pieces.append(q)
    js = fill(LAB_JS, INIT=c['init'], LAST=len(c['lessons']) - 1, RESET=json.dumps(reset_of(c)), LESSONS=json.dumps(c['lessons'], ensure_ascii=False), PIECES=json.dumps(pieces, ensure_ascii=False),
              TOTAL=c['total'], INK=w['ink'], LOGIC=c['logic'], LCDJS=LCD_JS, CY=280, HASAFTER='true' if c.get('after') else 'false')
    html = fill(LAB_BODY, BG=w['bg'], EDGE=w['edge'], EDGE0=rgba0(w['edge']), INK=w['ink'], NAME=c['name'], STH=STH, SH=SH, NTOP=844 - SH - 56,
                SVG=svg(defs + body, 390, STH, c['label']), SPOTS=SPOTS, METERS=METERS, ROCKER=rocker('sw'), LED=LED.replace('@@O@@', 'o'),
                KEY=KEY, KEYY=KEYY, SHEET=SHEET, H2=H2, TXT=TXT, CTAF=CTA_FONT, BACK=ICON_BACK, PIN=ICON_PIN, FH=FH, FB=FB,
                AFTER=(c.get('after') or ('Home.dc.html', ''))[0], AFTERLABEL=(c.get('after') or ('', 'Prossima lezione'))[1])
    out = page(c['title'], html, js)
    open(OUT + key + '.dc.html', 'w').write(out)
    return key, len(out), [(p['id'], p['x'], p['y']) for p in pieces]



# ---------------------------------------------------------------------------
# scene ferme in uno stato, per la home e la tavola della struttura
# ---------------------------------------------------------------------------
def casa_vals(s, on=True):
    lit = s == 4 or (s == 5 and on)
    v = {f'g{i}': int(s >= i) for i in range(1, 6)}
    v.update(on=int(lit), off=int(not lit), fa=int(s == 4), fb=int(s == 5 and on))
    return v


def banco_vals(s, sw=True):
    closed = s < 3 or sw
    v = {f'g{i}': int(s >= i) for i in range(1, 6)}
    v.update(on=int(s >= 2 and closed), led=0.8 * int(s >= 4 and closed), k1=int(closed), k0=int(not closed), f1=int(s >= 2 and closed), f2=int(s >= 4 and closed), rb1=1)
    return v


def scheda_vals(s):
    v = {f'g{i}': int(s >= i) for i in range(1, 6)}
    v.update(g0=int(s == 0), c1=int(s == 1), c2=int(s == 2), c3=int(s >= 3), p4=int(s >= 4), p5=int(s >= 5))
    return v


def prune(svg_txt):
    """Toglie da una scena ferma quello che è invisibile: gruppi ed elementi con opacità zero."""
    out, i, n = [], 0, len(svg_txt)
    tok = re.compile(r'<g\b[^>]*>|</g>')
    skip_depth = None
    depth = 0
    pos = 0
    for m in tok.finditer(svg_txt):
        if skip_depth is None:
            out.append(svg_txt[pos:m.start()])
        pos = m.end()
        if m.group(0) == '</g>':
            if skip_depth is not None and depth == skip_depth:
                skip_depth = None
            elif skip_depth is None:
                out.append('</g>')
            depth -= 1
        else:
            depth += 1
            if skip_depth is None:
                if ' opacity="0"' in m.group(0):
                    skip_depth = depth
                else:
                    out.append(m.group(0))
    out.append(svg_txt[pos:])
    txt = ''.join(out)
    return re.sub(r'<(polygon|polyline|circle|rect|path)\b[^>]* opacity="0"[^>]*></\1>', '', txt)


def still(fn, vals, W, H, prefix, label, box=None, mini=False):
    sc, defs, body = build(fn, W, H, box=box, pad=8, prefix=prefix, mini=mini)
    return svg(prune(S.freeze(defs + body, vals)), W, H, label)


CASA = lambda sc: S.casa(sc, 'lab')
ICON_LABS = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="m12 3 9 5-9 5-9-5z"></path><path d="m3 13 9 5 9-5"></path></svg>'
ICON_BOOK = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M4 4h5v16H4z"></path><path d="M9 4h4v16H9z"></path><path d="m14.5 5 3.8-1 3.2 15-3.8 1z"></path></svg>'
ICON_BARS = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M3 21h18"></path><path d="M6 17v-5"></path><path d="M11 17V7"></path><path d="M16 17v-8"></path><path d="M21 17V4"></path></svg>'

# ---------------------------------------------------------------------------
# HOME
# ---------------------------------------------------------------------------
HOME_BODY = """
<div style="position:relative;width:390px;height:844px;overflow:hidden;background:{{ bg }};color:#F4F2EC;font-family:@@FB@@">
<div style="position:absolute;left:0;top:0;width:390px;height:570px">
<sc-if value="{{ is0 }}" hint-placeholder-val="{{ true }}">@@SVG0@@</sc-if>
<sc-if value="{{ is1 }}" hint-placeholder-val="{{ false }}">@@SVG1@@</sc-if>
<sc-if value="{{ is2 }}" hint-placeholder-val="{{ false }}">@@SVG2@@</sc-if>
</div>
<div aria-hidden="true" style="position:absolute;left:0;top:0;width:390px;height:570px;pointer-events:none;background:{{ vig }}"></div>
<header style="position:absolute;left:0;right:0;top:0;padding:18px 16px 0;display:flex;flex-direction:column;gap:14px">
<div style="display:flex;align-items:baseline;justify-content:space-between;gap:12px">
@@WORDMARK@@
<span style="font:500 15px/20px @@FB@@;color:#C6C8CC">5 lezioni su 32</span>
</div>
<div role="group" aria-label="Scegli il laboratorio" style="display:grid;grid-template-columns:repeat(3, minmax(0, 1fr));gap:8px">
<sc-for list="{{ tabs }}" as="o" hint-placeholder-count="3">
<button type="button" aria-pressed="{{ o.pressed }}" onClick="{{ o.pick }}" class="key" style="@@KEY@@;position:relative;height:48px;font:700 17px/20px @@FH@@;background:{{o.bg}};box-shadow:{{o.sh}}">@@LED@@{{ o.label }}</button>
</sc-for>
</div>
</header>
<section class="glass" style="@@SHEET@@;height:292px">
<div style="display:flex;align-items:baseline;justify-content:space-between;gap:12px">
<h2 style="margin:0;font:700 34px/36px @@FH@@">{{ name }}</h2>
<span style="font:500 15px/20px @@FB@@;color:{{ ink }}">{{ where }}</span>
</div>
<p style="margin:4px 0 0;font:400 16px/22px @@FB@@;color:#C6C8CC">{{ env }}</p>
<div aria-hidden="true" style="display:flex;gap:4px;margin-top:14px">
<sc-for list="{{ bars }}" as="b" hint-placeholder-count="12"><span style="flex:1;height:4px;border-radius:2px;background:{{b.bg}}"></span></sc-for>
</div>
<p style="margin:10px 0 0;font:400 15px/20px @@FB@@;color:#C6C8CC">{{ next }}</p>
<div style="margin-top:auto">
<sc-if value="{{ is0 }}" hint-placeholder-val="{{ true }}"><a href="Lab-Circuiti.dc.html" class="key" style="@@KEYY@@;height:54px;@@CTAF@@">Continua dalla lezione 4</a></sc-if>
<sc-if value="{{ is1 }}" hint-placeholder-val="{{ false }}"><a href="Lab-Elettricista.dc.html" class="key" style="@@KEYY@@;height:54px;@@CTAF@@">Continua dalla lezione 3</a></sc-if>
<sc-if value="{{ is2 }}" hint-placeholder-val="{{ false }}"><a href="Lab-PCB.dc.html" class="key" style="@@KEYY@@;height:54px;@@CTAF@@">Inizia la lezione 1</a></sc-if>
</div>
<nav aria-label="Sezioni" style="flex:none;margin-top:12px;padding-top:6px;border-top:1px solid rgba(255,255,255,.1);display:grid;grid-template-columns:repeat(3, minmax(0, 1fr))">
<a href="Home.dc.html" aria-current="page" style="height:48px;display:flex;align-items:center;justify-content:center;gap:8px;font:600 15px/20px @@FB@@;color:#F4F2EC;text-decoration:none">@@I1@@Laboratori</a>
<button type="button" style="height:48px;display:flex;align-items:center;justify-content:center;gap:8px;padding:0;border:0;background:none;font:600 15px/20px @@FB@@;color:#979BA3;cursor:pointer">@@I2@@Atlante</button>
<button type="button" style="height:48px;display:flex;align-items:center;justify-content:center;gap:8px;padding:0;border:0;background:none;font:600 15px/20px @@FB@@;color:#979BA3;cursor:pointer">@@I3@@Percorso</button>
</nav>
</section>
</div>
"""
HOME_JS = """class Component extends DCLogic {
constructor(props) {
super(props);
this.state = { i: 0 };
}
renderVals() {
const i = this.state.i;
const LABS = @@LABS@@;
const lab = LABS[i];
return {
bg: lab.bg, vig: 'radial-gradient(80% 62% at 50% 52%,rgba(0,0,0,0) 56%,' + lab.edge + ' 100%)', ink: lab.ink,
name: lab.name, env: lab.env, next: lab.next,
where: lab.done === 0 ? 'Ancora vuoto' : lab.done + ' di ' + lab.total + ' fatte',
bars: Array.from({ length: lab.total }, (_, n) => ({ bg: n < lab.done ? lab.ink : n === lab.done ? '#FFFFFF' : 'rgba(255,255,255,.2)' })),
is0: i === 0, is1: i === 1, is2: i === 2,
tabs: LABS.map((l, n) => ({ label: l.tab, pressed: String(n === i), pick: () => this.setState({ i: n }),
bg: n === i ? 'linear-gradient(180deg,#1B1D22,#24272D)' : 'linear-gradient(180deg,#30343B,#23262C)',
sh: n === i ? 'inset 0 2px 3px rgba(0,0,0,.65)' : 'inset 0 1px 0 rgba(255,255,255,.1),0 2px 0 rgba(0,0,0,.55)',
led: n === i ? '#FFC918' : '#4A4F57', glow: n === i ? '0 0 6px #FFC918' : 'none' }))
};
}
}"""


def home():
    box = (8, 128, 374, 414)
    labs = [
        dict(tab='Circuiti', name='Circuiti', env='Un banco di lavoro: pila, fili, componenti.', done=3, total=12, next='Prossima: Resistenza e LED', **WORLD['mat']),
        dict(tab='Elettricista', name='Elettricista', env='La stanza di una casa: dal contatore alla luce.', done=2, total=10, next='Prossima: Il primo cavo', **WORLD['blue']),
        dict(tab='Schede', name='Schede e PCB', env='Una scheda che nasce strato dopo strato.', done=0, total=10, next='Prima lezione: Il laminato', **WORLD['cad']),
    ]
    html = fill(HOME_BODY,
                SVG0=still(S.banco, banco_vals(3), 390, 570, 'hb', 'Il banco con pila, lampadina accesa e interruttore', box),
                SVG1=still(CASA, casa_vals(2), 390, 570, 'hc', 'La stanza con il contatore e il quadro', box),
                SVG2=still(S.scheda, scheda_vals(0), 390, 570, 'hs', 'Il contorno della scheda che nascerà', box),
                LED=LED.replace('@@O@@', 'o'), KEY=KEY, KEYY=KEYY, SHEET=SHEET, CTAF=CTA_FONT, FH=FH, FB=FB, I1=ICON_LABS, I2=ICON_BOOK, I3=ICON_BARS, WORDMARK=brand.wordmark('h1', 'margin:0;font-size:30px;line-height:32px'))
    out = page('LearnOnVolt: i tuoi laboratori', html, fill(HOME_JS, LABS=json.dumps(labs, ensure_ascii=False)))
    open(OUT + 'Home.dc.html', 'w').write(out)
    return 'Home', len(out)


# ---------------------------------------------------------------------------
# DENTRO UNA LEZIONE: il deviatore
# ---------------------------------------------------------------------------
def pin(x, y, aria, tap, ring):
    return (f'<button type="button" aria-label="{aria}" onClick="{{{{ {tap} }}}}" style="position:absolute;left:{x}px;top:{y}px;width:44px;height:44px;margin:-22px 0 0 -22px;padding:0;border:0;background:none;cursor:pointer">'
            f'<span class="{{{{ {ring} }}}}" style="position:absolute;left:7px;top:7px;width:30px;height:30px;box-sizing:border-box;border-radius:50%;border:2px solid #FFC918;box-shadow:0 0 0 1px rgba(0,0,0,.28);opacity:.6"></span>'
            '<span style="position:absolute;left:14px;top:14px;width:16px;height:16px;box-sizing:border-box;border-radius:50%;background:#FFC918;border:2px solid #16181C;box-shadow:0 1px 5px rgba(0,0,0,.55)"></span></button>')


def cell(k):
    return (f'<button type="button" aria-label="{{{{ {k}.aria }}}}" onClick="{{{{ {k}.pick }}}}" style="height:48px;box-sizing:border-box;padding:0;border-radius:10px;border:{{{{ {k}.bd }}}};background:{{{{ {k}.bg }}}};color:#F4F2EC;'
            f'display:flex;align-items:center;justify-content:center;gap:7px;font:600 15px/18px {FB};cursor:pointer">'
            f'<span aria-hidden="true" style="width:{{{{ {k}.dw }}}};height:11px;box-sizing:border-box;border-radius:50%;background:{{{{ {k}.dot }}}};border:{{{{ {k}.dbd }}}};box-shadow:{{{{ {k}.dsh }}}}"></span>{{{{ {k}.text }}}}</button>')


LEZ_BODY = """
<div style="position:relative;width:390px;height:844px;overflow:hidden;background:@@BG@@;color:#F4F2EC;font-family:@@FB@@">
<div style="position:absolute;left:0;top:0;width:390px;height:@@STH@@px">
@@SVG@@
@@PINA@@
@@PINB@@
</div>
<div aria-hidden="true" style="position:absolute;left:0;top:0;width:390px;height:@@STH@@px;pointer-events:none;background:radial-gradient(80% 64% at 50% 50%,rgba(0,0,0,0) 56%,@@EDGE@@ 100%)"></div>
<header style="position:absolute;left:0;right:0;top:0;display:flex;align-items:center;gap:12px;padding:14px 16px 0">
<a href="Lab-Elettricista.dc.html" aria-label="Chiudi la lezione e torna al laboratorio" class="key" style="@@KEY@@;width:44px;height:44px;flex:none">@@X@@</a>
<h1 style="margin:0;flex:1;min-width:0;font:700 26px/28px @@FH@@">Il deviatore</h1>
<span style="font:500 15px/20px @@FB@@;color:@@INK@@">Lezione 6 di 10</span>
</header>
<div aria-hidden="true" style="position:absolute;left:16px;right:16px;top:68px;display:flex;gap:4px">@@BARS@@</div>
<section class="glass" style="@@SHEET@@;height:@@SH@@px">
@@METERS@@
<div style="flex:1;min-height:0;display:flex;flex-direction:column;padding-top:14px">
<h2 style="@@H2@@">Una luce, due comandi</h2>
<p style="@@TXT@@">Ogni deviatore sceglie una delle due navette. Prova le quattro combinazioni e scopri la regola.</p>
<div style="margin-top:auto;padding-top:12px;display:flex;gap:10px;align-items:flex-end">
<div style="width:126px;flex:none;display:flex;flex-direction:column;gap:6px">
<button type="button" aria-label="{{ aBtn }}" onClick="{{ toggleA }}" class="key" style="@@KEY@@;height:48px;padding:0 9px 0 14px;justify-content:space-between"><span style="font:700 20px/22px @@FH@@">A</span>@@ROCKA@@</button>
<button type="button" aria-label="{{ bBtn }}" onClick="{{ toggleB }}" class="key" style="@@KEY@@;height:48px;padding:0 9px 0 14px;justify-content:space-between"><span style="font:700 20px/22px @@FH@@">B</span>@@ROCKB@@</button>
</div>
<div role="group" aria-label="Le quattro combinazioni" style="flex:1;min-width:0;display:grid;grid-template-columns:44px repeat(2, minmax(0, 1fr));gap:6px;align-items:center">
<span></span><span style="text-align:center;font:500 14px/16px @@FB@@;color:#C6C8CC">B su 1</span><span style="text-align:center;font:500 14px/16px @@FB@@;color:#C6C8CC">B su 2</span>
<span style="font:500 14px/16px @@FB@@;color:#C6C8CC">A su 1</span>@@C11@@@@C12@@
<span style="font:500 14px/16px @@FB@@;color:#C6C8CC">A su 2</span>@@C21@@@@C22@@
</div>
</div>
<p aria-live="polite" style="margin:10px 0 0;font:500 15px/20px @@FB@@;color:{{ ruleColor }}">{{ rule }}</p>
</div>
<div style="flex:none;display:flex;gap:10px;margin-top:12px">
<button type="button" aria-label="Passo precedente" class="key" style="@@KEY@@;width:54px;height:54px;flex:none">@@BACK@@</button>
<button type="button" disabled="{{ notDone }}" class="key" style="@@KEYY@@;flex:1;height:54px;@@CTAF@@;background:{{ ctaBg }};border:{{ ctaBd }};box-shadow:{{ ctaSh }};color:{{ ctaFg }}">{{ ctaLabel }}</button>
</div>
</section>
</div>
"""
LEZ_JS = """class Component extends DCLogic {
constructor(props) {
super(props);
this.state = { a: 1, b: 1, seen: { '11': true } };
}
renderVals() {
const st = this.state, a = st.a, b = st.b, on = a === b;
const set = (na, nb) => { const seen = Object.assign({}, st.seen); seen['' + na + nb] = true; this.setState({ a: na, b: nb, seen }); };
const n = Object.keys(st.seen).length, done = n >= 4;
const v = { on: on ? 1 : 0, a1: a === 1 ? 1 : 0, a2: a === 2 ? 1 : 0, b1: b === 1 ? 1 : 0, b2: b === 2 ? 1 : 0, h1: a === 1 ? 1 : 0, h2: a === 2 ? 1 : 0, f1: on && a === 1 ? 1 : 0, f2: on && a === 2 ? 1 : 0 };
@@LCDJS@@
v.vDigits = lcd('230'); v.aDigits = lcd(on ? ' 39' : '  0');
v.aUnit = 'mA';
v.vAria = 'Tensione: 230 volt'; v.aAria = 'Corrente: ' + (on ? 39 : 0) + ' milliampere';
v.toggleA = () => set(a === 1 ? 2 : 1, b); v.toggleB = () => set(a, b === 1 ? 2 : 1);
v.ring = n === 1 ? 'pulse' : '';
v.aBtn = 'Deviatore A, ora su ' + a + ': premi per scambiarlo'; v.bBtn = 'Deviatore B, ora su ' + b + ': premi per scambiarlo';
const DARK = '#1B1D22', LIT = '#FFC918';
v.aA = '1'; v.aB = '2'; v.bA = '1'; v.bB = '2';
v.aoBg = a === 1 ? LIT : DARK; v.aoFg = a === 1 ? '#1A1300' : '#6F747C'; v.aiBg = a === 2 ? LIT : DARK; v.aiFg = a === 2 ? '#1A1300' : '#6F747C';
v.boBg = b === 1 ? LIT : DARK; v.boFg = b === 1 ? '#1A1300' : '#6F747C'; v.biBg = b === 2 ? LIT : DARK; v.biFg = b === 2 ? '#1A1300' : '#6F747C';
for (const A of [1, 2]) for (const B of [1, 2]) {
const key = '' + A + B, seen = !!st.seen[key], cur = A === a && B === b, lit = A === B;
v['c' + key] = { text: seen ? (lit ? 'accesa' : 'spenta') : '?', pick: () => set(A, B),
aria: 'A su ' + A + ', B su ' + B + ': ' + (seen ? (lit ? 'accesa' : 'spenta') : 'da provare'),
bd: cur ? '2px solid #F4F2EC' : '1px solid rgba(255,255,255,.16)', bg: cur ? 'rgba(255,255,255,.12)' : 'rgba(255,255,255,.04)',
dot: seen && lit ? '#FFD45C' : 'transparent', dbd: seen && !lit ? '2px solid #979BA3' : '0', dsh: seen && lit ? '0 0 8px #FFD45C' : 'none', dw: seen ? '11px' : '0px' };
}
v.rule = done ? 'Accesa quando A e B scelgono la stessa navetta.' : 'Combinazioni provate: ' + n + ' su 4.';
v.ruleColor = done ? '@@INK@@' : '#C6C8CC';
v.notDone = !done; v.ctaLabel = done ? 'Avanti' : n === 3 ? 'Manca 1 combinazione' : 'Mancano ' + (4 - n) + ' combinazioni';
v.ctaBg = done ? 'linear-gradient(180deg,#FFD84A,#F7BB00)' : 'linear-gradient(180deg,#30343B,#23262C)'; v.ctaBd = done ? '1px solid #FFE38A' : '1px solid rgba(255,255,255,.13)';
v.ctaSh = done ? 'inset 0 1px 0 rgba(255,255,255,.6),0 2px 0 #8C6A00' : 'inset 0 1px 0 rgba(255,255,255,.1),0 2px 0 rgba(0,0,0,.55)'; v.ctaFg = done ? '#1A1300' : '#C6C8CC';
return v;
}
}"""


def lezione():
    sth, sh = 440, 434
    w = WORLD['blue']
    sc, defs, body = build(lambda s: S.casa(s, 'dev'), 390, sth, box=(8, 86, 374, 312), prefix='dv')
    ax, ay = sc.P(*S.SPOTS['dev']['A'], track=False)
    bx, by = sc.P(*S.SPOTS['dev']['B'], track=False)
    bars = ''.join(f'<span style="flex:1;height:4px;border-radius:2px;background:{w["ink"] if i < 5 else "#FFFFFF" if i == 5 else "rgba(255,255,255,.2)"}"></span>' for i in range(10))
    html = fill(LEZ_BODY, BG=w['bg'], EDGE=w['edge'], INK=w['ink'], STH=sth, SH=sh, BARS=bars,
                SVG=svg(defs + body, 390, sth, 'Vista 3D della stanza: due deviatori, A e B, collegati da due navette comandano la stessa lampada'),
                PINA=pin(round(ax, 1), round(ay, 1), 'Deviatore A sulla parete: premi per scambiarlo', 'toggleA', 'ring'),
                PINB=pin(round(bx, 1), round(by, 1), 'Deviatore B sulla parete: premi per scambiarlo', 'toggleB', 'ring'),
                METERS=METERS, ROCKA=rocker('a'), ROCKB=rocker('b'), C11=cell('c11'), C12=cell('c12'), C21=cell('c21'), C22=cell('c22'),
                KEY=KEY, KEYY=KEYY, SHEET=SHEET, H2=H2, TXT=TXT, CTAF=CTA_FONT, BACK=ICON_BACK, X=ICON_X, FH=FH, FB=FB)
    out = page('Lezione: il deviatore', html, fill(LEZ_JS, LCDJS=LCD_JS, INK=w['ink']))
    open(OUT + 'Lezione-deviatore.dc.html', 'w').write(out)
    return 'Lezione-deviatore', len(out), holes(defs + body)



# ---------------------------------------------------------------------------
# LA TAVOLA DELLA STRUTTURA
# ---------------------------------------------------------------------------
SEGS = {'0': 'abcdef', '1': 'bc', '2': 'abdeg', '3': 'abcdg', '4': 'bcfg', '5': 'acdfg', '6': 'acdefg', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg', ' ': ''}


def lcd_static(txt, unit, width=''):
    cells = []
    for ch in txt:
        if ch == '.':
            cells[-1]['p'] = 1
            continue
        d = {k: (1 if k in SEGS[ch] else 0.08) for k in 'abcdefg'}
        d['p'] = 0.08
        cells.append(d)
    digits = ''.join(re.sub(r'\{\{d\.(\w)\}\}', lambda m: str(d[m.group(1)]), DIGIT) for d in cells)
    return f'<span style="{LCD}{width}">{digits}<span style="{UNIT}">{unit}</span></span>'


def rocker_static(on=True, a='O', b='I'):
    r = rocker('x')
    vals = dict(xoBg='#1B1D22' if on else '#3B4048', xoFg='#6F747C' if on else '#F4F2EC', xiBg='#FFC918' if on else '#1B1D22', xiFg='#1A1300' if on else '#6F747C', xA=a, xB=b)
    return re.sub(r'\{\{\s*(\w+)\s*\}\}', lambda m: vals[m.group(1)], r)


def pin_static(x, y, act=False, label=None, new=False, side='t'):
    col = '#FFC918' if act else '#FFFFFF'
    pos = {'t': 'bottom:32px;left:50%;transform:translateX(-50%)', 'b': 'top:32px;left:50%;transform:translateX(-50%)', 'r': 'left:34px;top:50%;transform:translateY(-50%)'}[side]
    lab = ''
    if label:
        bg, fg = ('#FFC918', '#1A1300') if new else ('rgba(22,24,28,.92)', '#F4F2EC')
        lab = f'<span style="position:absolute;{pos};white-space:nowrap;padding:3px 9px;border-radius:8px;font:600 14px/18px {FB};background:{bg};color:{fg};box-shadow:0 2px 6px rgba(0,0,0,.45)">{label}</span>'
    return (f'<span style="position:absolute;left:{x:.1f}px;top:{y:.1f}px;width:30px;height:30px;margin:-15px 0 0 -15px">'
            f'<span style="position:absolute;inset:0;box-sizing:border-box;border-radius:50%;border:2px solid {col};box-shadow:0 0 0 1px rgba(0,0,0,.28);opacity:.6"></span>'
            f'<span style="position:absolute;left:7px;top:7px;width:16px;height:16px;box-sizing:border-box;border-radius:50%;background:{col};border:2px solid #16181C;box-shadow:0 1px 5px rgba(0,0,0,.55)"></span>{lab}</span>')


LISTS = {
    'Circuiti': [('La pila', 'pila da 9 V'), ('Il filo e la lampadina', 'fili, lampadina'), ('L’interruttore', 'interruttore'), ('Resistenza e LED', 'LED, resistenza'),
                 ('Il multimetro', 'multimetro'), ('Serie e parallelo', 'seconda lampadina'), ('Il condensatore', 'condensatore'), ('Il diodo e il ponte', 'quattro diodi'),
                 ('Il transistor', 'transistor'), ('La breadboard', 'breadboard'), ('Il magnete e la bobina', 'la bobina'), ('L’alimentatore', 'trasformatore')],
    'Elettricista': [('Il contatore', 'linea e contatore'), ('Il quadro elettrico', 'quadro, che si apre'), ('Il primo cavo', 'tubo, cavi, scatole'), ('La lampada', 'punto luce'),
                     ('L’interruttore', 'interruttore sulla fase'), ('Il deviatore', 'comando A, navette'), ('Le prese', 'linea da 16 A, prese'), ('La messa a terra', 'dispersore, differenziale'),
                     ('Bagno e cucina', 'zone, linea dedicata'), ('Cerca il guasto', 'tester, morsetto lento')],
    'Schede e PCB': [('Il laminato', 'FR-4 ramato'), ('Piste e piazzole', 'rame inciso'), ('Solder mask e serigrafia', 'vernice'), ('I primi componenti', 'morsetto, LED'),
                     ('Regolatore e chip', 'regolatore, chip'), ('Fori e vie', 'secondo strato, vie'), ('SMD e THT', 'componenti in miniatura'), ('Il piano di massa', 'rame di massa'),
                     ('Dallo schema al layout', 'lo schema'), ('Come si produce', 'pannello, saldatura')],
}
CARD = "background:#1D2025;border:1px solid rgba(255,255,255,.09);border-radius:18px"
HI, MID, LOW = '#F4F2EC', '#C6C8CC', '#979BA3'


def lab_col(name, world, env, tile, note):
    w = WORLD[world]
    rows = ''.join(f'<li style="display:flex;gap:12px;align-items:baseline;padding:8px 0;border-top:1px solid rgba(255,255,255,.08)"><span style="flex:none;width:20px;font:600 15px/20px {FH};color:{LOW}">{i + 1}</span>'
                   f'<span style="flex:1;font:600 17px/22px {FB};color:{HI}">{t}</span><span style="flex:none;max-width:50%;text-align:right;font:400 15px/20px {FB};color:{MID}">{c}</span></li>' for i, (t, c) in enumerate(LISTS[name]))
    return f"""<div style="{CARD};padding:12px 12px 18px;display:flex;flex-direction:column;gap:14px">
<div style="height:212px;border-radius:12px;overflow:hidden;background:{w['bg']}">{tile}</div>
<div style="padding:0 10px;display:flex;flex-direction:column;gap:6px">
<h3 style="margin:0;font:700 32px/34px {FH};color:{HI}">{name}</h3>
<p style="margin:0;font:400 17px/24px {FB};color:{MID}">{env}</p>
</div>
<div style="padding:0 10px;display:flex;justify-content:space-between;font:500 14px/18px {FB};color:{w['ink']}"><span>Lezione</span><span>Cosa compare</span></div>
<ol style="margin:-8px 0 0;padding:0 10px;list-style:none">{rows}</ol>
<p style="margin:0;padding:0 10px;font:400 15px/21px {FB};color:{MID}">{note}</p>
</div>"""


def swatch(col, name, use, border=False):
    bd = ';border:1px solid rgba(255,255,255,.18)' if border else ''
    return (f'<div style="display:flex;gap:12px;align-items:center"><span style="width:56px;height:44px;flex:none;border-radius:10px;background:{col}{bd}"></span>'
            f'<span style="display:flex;flex-direction:column"><span style="font:600 16px/20px {FB};color:{HI}">{name}</span><span style="font:400 14px/18px {FB};color:{MID}">{use}</span></span></div>')


def main_board(h=None):
    # come funziona: la stanza che si riempie
    steps = [
        (0, 'Entri in un laboratorio vuoto', 'Una stanza, un banco o il contorno di una scheda. Nient’altro.'),
        (1, 'La lezione fa comparire un pezzo', 'Arriva al suo posto con un’etichetta gialla, e la lezione te lo spiega.'),
        (3, 'Il laboratorio cresce', 'I pezzi restano dove sono: lezione dopo lezione l’impianto prende forma.'),
        (4, 'Tocchi, provi, misuri', 'Ogni pezzo si tocca, i comandi funzionano e i display mostrano tensione e corrente.'),
    ]
    TW, TH = 269, 250
    tiles = ''
    for i, (st, t, d) in enumerate(steps):
        sc, defs, body = build(CASA, TW, TH, pad=10, prefix=f'm{i}')
        pic = svg(prune(S.freeze(defs + body, casa_vals(st))), TW, TH, t)
        over = ''
        P = lambda k: sc.P(*S.SPOTS['casa'][k], track=False)
        if st == 1:
            over = pin_static(*P('contatore'), label='Contatore', new=True, side='r')
        if st == 3:
            over = pin_static(*P('contatore')) + pin_static(*P('quadro')) + pin_static(*P('cavi'), label='Tubo e cavi', new=True)
        if st == 4:
            over = pin_static(*P('contatore')) + pin_static(*P('quadro')) + pin_static(*P('cavi')) + pin_static(*P('lampada'), label='Punto luce', new=True, side='b')
        tiles += f"""<div style="display:flex;flex-direction:column;gap:14px">
<div style="position:relative;height:{TH}px;border-radius:16px;overflow:hidden;background:{WORLD['blue']['bg']}">{pic}{over}</div>
<div style="display:flex;gap:12px;align-items:flex-start"><span style="width:30px;height:30px;flex:none;border-radius:8px;background:#FFC918;color:#1A1300;display:grid;place-items:center;font:700 17px/18px {FH}">{i + 1}</span>
<div><h3 style="margin:2px 0 4px;font:600 22px/26px {FH};color:{HI}">{t}</h3><p style="margin:0;font:400 16px/23px {FB};color:{MID}">{d}</p></div></div></div>"""

    # lo stile
    world_chip = lambda k, name: f'<div style="flex:1;display:flex;flex-direction:column;gap:6px"><span style="height:64px;border-radius:10px;background:{WORLD[k]["bg"]};border:1px solid rgba(255,255,255,.1)"></span><span style="font:600 15px/18px {FB};color:{WORLD[k]["ink"]}">{name}</span></div>'
    colori = f"""<div style="{CARD};padding:22px 24px;display:flex;flex-direction:column;gap:16px">
<h3 style="margin:0;font:700 24px/28px {FH};color:{HI}">Colori</h3>
<p style="margin:0;font:400 16px/23px {FB};color:{MID}">Ogni laboratorio ha il suo piano di lavoro: capisci dove sei senza leggere.</p>
<div style="display:flex;gap:10px">{world_chip('mat', 'Tappetino')}{world_chip('blue', 'Cianografia')}{world_chip('cad', 'Schermo CAD')}</div>
{swatch('#FFC918', 'Giallo segnale', 'Il tasto che ti fa andare avanti, e i comandi da azionare')}
{swatch('#16181C', 'Grafite', 'Il frontalino con tasti e display', True)}
{swatch('#FF7A1A', 'Alone arancione', 'Lì c’è tensione, anche se non scorre corrente')}
{swatch('#FFF0B0', 'Trattini chiari', 'Il percorso della corrente, andata e ritorno')}
</div>"""
    caratteri = f"""<div style="{CARD};padding:22px 24px;display:flex;flex-direction:column;gap:16px">
<h3 style="margin:0;font:700 24px/28px {FH};color:{HI}">Caratteri e display</h3>
<div style="display:flex;flex-direction:column;gap:4px"><span style="font:700 46px/48px {FH};color:{HI}">Il deviatore</span><span style="font:400 15px/20px {FB};color:{MID}">Barlow Semi Condensed per titoli e tasti: stretto e tecnico, come le scritte sugli apparecchi.</span></div>
<div style="display:flex;flex-direction:column;gap:4px"><span style="font:400 19px/27px {FB};color:{HI}">Va sempre sulla fase: a luce spenta al portalampada non deve arrivare tensione.</span><span style="font:400 15px/20px {FB};color:{MID}">Barlow per i testi delle lezioni: frasi corte, una cosa alla volta.</span></div>
<div style="display:flex;flex-direction:column;gap:8px"><div style="display:flex;gap:10px">{lcd_static('230', 'V', ';flex:1')}{lcd_static(' 39', 'mA', ';flex:1')}</div><span style="font:400 15px/20px {FB};color:{MID}">Tensione e corrente si leggono su due display a sette segmenti, come su un tester. Cambiano mentre tocchi.</span></div>
</div>"""
    keyy = f'<span style="{KEYY};height:48px;padding:0 22px;white-space:nowrap;{CTA_FONT};cursor:default">Prossima lezione</span>'
    led_on = '<span style="width:7px;height:7px;border-radius:50%;background:#FFC918;box-shadow:0 0 6px #FFC918"></span>'
    key_led = f'<span style="{KEY};height:44px;padding:0 14px 0 12px;font:600 16px/20px {FB};cursor:default">{led_on}Nomi</span>'
    sel = ''.join(f'<span style="{KEY};position:relative;width:68px;height:44px;font:700 17px/20px {FH};cursor:default;{"background:linear-gradient(180deg,#1B1D22,#24272D);box-shadow:inset 0 2px 3px rgba(0,0,0,.65)" if on else ""}">'
                  f'<span style="position:absolute;right:7px;top:7px;width:6px;height:6px;border-radius:50%;background:{"#FFC918" if on else "#4A4F57"};{"box-shadow:0 0 6px #FFC918" if on else ""}"></span>{t}</span>'
                  for t, on in (('220 Ω', False), ('470 Ω', True), ('1 kΩ', False)))
    row = lambda sample, title, text: (f'<div style="display:flex;flex-direction:column;gap:8px"><div style="display:flex;gap:8px;align-items:center">{sample}'
                                        f'<span style="margin-left:6px;white-space:nowrap;font:600 17px/20px {FB};color:{HI}">{title}</span></div>'
                                        f'<span style="font:400 15px/20px {FB};color:{MID}">{text}</span></div>')
    pin_box = lambda act: f'<span style="position:relative;width:30px;height:30px;flex:none">{pin_static(15, 15, act)}</span>'
    gesti = f"""<div style="{CARD};padding:22px 24px;display:flex;flex-direction:column;gap:16px">
<h3 style="margin:0;font:700 24px/28px {FH};color:{HI}">Cosa puoi toccare</h3>
{row(pin_box(False) + pin_box(True), 'I punti nella scena', 'Bianco: la vista si avvicina e si apre la scheda del pezzo. Giallo: azioni un comando vero.')}
{row(rocker_static(True), 'Interruttori', 'Li apri e li chiudi, nella scena o dal frontalino: corrente e display cambiano subito.')}
{row(sel, 'Valori da provare', 'Scegli una resistenza diversa e guardi quanta corrente passa nel LED.')}
{row(key_led, 'Etichette', 'Accende i nomi di tutti i pezzi che hai già messo.')}
{row(keyy, 'Un solo tasto giallo', 'Fa comparire il pezzo della lezione successiva.')}
</div>"""

    c1 = lab_col('Circuiti', 'mat', 'Un banco di lavoro. Qui si imparano le basi: tensione, corrente, resistenza, e poi i componenti uno per uno.',
                 still(S.banco, banco_vals(5), 338, 212, 'mb', 'Il banco con tutti i pezzi delle prime cinque lezioni'),
                 'Il simulatore di oggi diventa il motore di questo banco; il magnete nella bobina è la lezione 11.')
    c2 = lab_col('Elettricista', 'blue', 'La stanza di una casa con le pareti aperte: dal contatore al quadro, ai cavi nei muri, a luci e prese.',
                 still(CASA, casa_vals(5), 338, 212, 'mc', 'La stanza con l’impianto delle prime cinque lezioni'),
                 'Alcuni pezzi si aprono: toccando il quadro ci entri e lo cabli modulo per modulo.')
    c3 = lab_col('Schede e PCB', 'cad', 'Una scheda che nasce strato dopo strato: laminato, rame, vernice, componenti, fino al microcontrollore.',
                 still(S.scheda, scheda_vals(5), 338, 212, 'ms', 'La scheda completa delle prime cinque lezioni'),
                 'I componenti sono gli stessi del banco: qui li ritrovi saldati, in versione da scheda.')
    fl = lambda t, d: f'<span style="flex:1;padding:14px 12px;border-radius:12px;background:#16181C;border:1px solid rgba(255,255,255,.08);text-align:center;font:400 15px/20px {FB};color:{MID}"><b style="display:block;font:700 19px/22px {FH};color:{HI};margin-bottom:2px">{t}</b>{d}</span>'
    arrow = f'<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="{LOW}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex:none;align-self:center"><path d="M5 12h14"></path><path d="m13 6 6 6-6 6"></path></svg>'
    bx = f"{CARD};padding:22px 24px;display:flex;flex-direction:column;gap:12px"
    par = f"margin:0;font:400 16px/23px {FB};color:{MID}"
    hh = f'height:{h}px;' if h else ''
    sec = f"margin:0;font:700 38px/42px {FH};color:{HI}"
    body = f"""
<div style="width:1280px;{hh}box-sizing:border-box;padding:64px 72px;background:#16181C;color:{HI};font-family:{FB};display:flex;flex-direction:column;gap:56px">
<header style="display:flex;flex-direction:column;gap:18px;max-width:1040px">
<h1 style="margin:0;font:700 72px/72px {FH};letter-spacing:-0.005em">Tre laboratori 3D che si riempiono una lezione alla volta</h1>
<p style="margin:0;font:400 21px/31px {FB};color:{MID}">Circuiti, Elettricista, Schede e PCB: ognuno è un ambiente 3D a sé, sul suo piano di lavoro. Si parte da zero e ogni lezione fa comparire un pezzo nuovo, che resta lì, funziona e si può toccare.</p>
</header>
<section aria-label="Come funziona un laboratorio" style="display:flex;flex-direction:column;gap:22px">
<h2 style="{sec}">Come funziona un laboratorio</h2>
<div style="display:grid;grid-template-columns:repeat(4, minmax(0, 1fr));gap:20px">{tiles}</div>
</section>
<section aria-label="Lo stile" style="display:flex;flex-direction:column;gap:22px">
<h2 style="{sec}">Lo stile: un banco di strumenti</h2>
<div style="display:grid;grid-template-columns:repeat(3, minmax(0, 1fr));gap:20px;align-items:stretch">{colori}{caratteri}{gesti}</div>
</section>
<section aria-label="I tre laboratori" style="display:flex;flex-direction:column;gap:22px">
<h2 style="{sec}">I tre laboratori e le loro lezioni</h2>
<div style="display:grid;grid-template-columns:repeat(3, minmax(0, 1fr));gap:20px;align-items:start">{c1}{c2}{c3}</div>
</section>
<section aria-label="Il resto dell’app" style="display:grid;grid-template-columns:repeat(2, minmax(0, 1fr));gap:20px;align-items:stretch">
<div style="{bx}"><h3 style="margin:0;font:700 24px/28px {FH};color:{HI}">Il percorso dentro l’app</h3>
<div style="display:flex;gap:8px;align-items:stretch">{fl('Home', 'scegli il laboratorio')}{arrow}{fl('Laboratorio', 'scena 3D e lezioni')}{arrow}{fl('Lezione', 'compare un pezzo, lo provi')}{arrow}{fl('Atlante', 'i pezzi sbloccati')}</div>
<p style="{par}">Dal laboratorio tocchi un pezzo e leggi la sua scheda; dall’Atlante la ritrovi con modello 3D, simbolo e a cosa serve.</p></div>
<div style="{bx}"><h3 style="margin:0;font:700 24px/28px {FH};color:{HI}">Cosa resta dell’app di oggi</h3>
<p style="{par}"><b style="color:{HI}">Il banco per costruire circuiti</b> diventa il motore del laboratorio Circuiti.</p>
<p style="{par}"><b style="color:{HI}">Il magnete nella bobina</b> diventa una lezione, con la sua scena 3D.</p>
<p style="{par}"><b style="color:{HI}">Simboli e sfide</b> passano nell’Atlante e nelle prove a fine lezione.</p></div>
</section>
</div>"""
    out = page('Tre laboratori 3D: struttura e stile', body, w=1280, h=h or 2700)
    open(OUT + 'Main.dc.html', 'w').write(out)
    return 'Main', len(out)


def logo_board():
    body = (f'<div style="width:1280px;height:800px;overflow:hidden;background:#F3F1EA"><div style="width:1600px;height:1000px;transform:scale(.8);transform-origin:0 0">'
            f'{brand.sheet_body()}</div></div>')
    out = page('Logo e icona di LearnOnVolt', body, w=1280, h=800)
    open(OUT + 'Logo.dc.html', 'w').write(out)
    return 'Logo', len(out)


if __name__ == '__main__':
    for k in LABS:
        print(lab(k))
    print(home())
    print(lezione())
    print(main_board(int(sys.argv[1]) if len(sys.argv) > 1 else None))
    print(logo_board())
