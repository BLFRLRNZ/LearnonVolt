/* LearnOnVolt: la breadboard. Una basetta coi fori a passo 2,54 mm (qui 5 unità: mezzo millimetro l'una, come i pezzi).
   Sotto la plastica, una lamella unisce i cinque fori di ogni mezza colonna; i binari in alto e in basso sono lamelle lunghe quanto la basetta.
   I pezzi si infilano da foro a foro. Il circuito lo calcola lo stesso motore del banco: ogni lamella è un nodo, ogni pezzo un elemento (Bench.link). */
(function () {
'use strict';
var BL = LOV.banco, P3 = Parts, SAVE = 'learnonvolt-breadboard-v1';
var TOOLS = @@TOOLS@@, GUIDE = @@GUIDE@@;
var NAME = {}; TOOLS.forEach(function (t) { NAME[t.t] = t.name; });
var num = BL.num, fmt = BL.fmt, ON = BL.ON, OFF = BL.OFF, SHON = BL.SHON, SHOFF = BL.SHOFF;
var PT = 5, COLS = [17, 23, 29], YR = [0, 1, 3, 4, 5, 6, 7, 10, 11, 12, 13, 14, 16, 17], MX = 8, MY = 7, TH = 12, LET = 'abcdefghij';
var N = 17, W = 0, D = 17 * PT + 2 * MY, GY0 = MY + 8.5 * PT - 2.6, GY1 = MY + 8.5 * PT + 2.6;      // GY0, GY1: il solco al centro
var BODY = '#F1EFE9', COPPER = '#C8752F', RED = '#D93A2B', BLUE = '#2F6FE0';
var JUMP = ['#E8B500', '#2FA84F', '#F08A3C', '#3C8DFF', '#E9E9E4', '#8A5BD1'];
var SPAN = { W: [1, 99], R: [2, 9], D: [2, 8], LED: [1, 3], C: [1, 3], BUZ: [1, 4], LDR: [1, 3] };      // quanto possono stare lontane le due gambe, in fori
function setSize(i) { N = COLS[i]; W = (N - 1) * PT + 2 * MX; }
function hx(c) { return W - MX - c * PT; }                 // la colonna 1 sta a sinistra per chi guarda
function hy(r) { return MY + YR[r] * PT; }
function rail(r) { return r < 2 || r > 11; }
function isHole(r, c) { return r >= 0 && r < 14 && c >= 0 && c < N && (!rail(r) || c % 6 !== 5); }      // nei binari i fori vanno a gruppi di cinque
function netOf(h) { var r = h[0]; return r === 0 ? 'P1' : r === 1 ? 'M1' : r === 12 ? 'P2' : r === 13 ? 'M2' : (r < 7 ? 'T' : 'B') + h[1]; }
function key(h) { return h[0] + ',' + h[1]; }
function same(a, b) { return !!a && !!b && a[0] === b[0] && a[1] === b[1]; }
function railName(n) { return 'binario ' + (n.charAt(0) === 'P' ? '+' : '−') + (n.charAt(1) === '1' ? ' in alto' : ' in basso'); }
function holeName(h) { return rail(h[0]) ? railName(netOf(h)) : LET.charAt(h[0] - 2) + (h[1] + 1); }
function at(h) { return [hx(h[1]), hy(h[0])]; }
function dist(a, b) { return Math.hypot(hx(a[1]) - hx(b[1]), hy(a[0]) - hy(b[0])) / PT; }
function holeAt(pt, tol) {                                 // il foro più vicino al dito
  if (!pt) return null;
  var c0 = Math.round((W - MX - pt.x) / PT), best = null, bd = (tol || 0.62) * PT, r, c, d;
  for (c = c0 - 1; c <= c0 + 1; c++) for (r = 0; r < 14; r++) if (isHole(r, c)) { d = Math.hypot(hx(c) - pt.x, hy(r) - pt.y); if (d < bd) { bd = d; best = [r, c]; } }
  return best;
}
function legs(it) {                                        // i fori dove entrano le gambe di un pezzo
  if (it.t === 'PB') return [[6, it.a[1]], [7, it.a[1]], [6, it.a[1] + 2], [7, it.a[1] + 2]];      // a cavallo del solco: due zampe sopra e due sotto
  if (it.t === 'Q') return [it.a, [it.a[0], it.a[1] + 1], [it.a[0], it.a[1] + 2]];
  return [it.a, it.b];
}
function load() { try { var d = JSON.parse(localStorage.getItem(SAVE)); if (d && d.items && typeof d.items === 'object') return d; } catch (e) {} return null; }
function sound(it) {                                       // un pezzo salvato che sta ancora in piedi
  if (!it || !it.id || NAME[it.t] == null || it.t === 'X' || !Array.isArray(it.a)) return false;
  if (it.t !== 'PB' && it.t !== 'Q' && !Array.isArray(it.b)) return false;
  return legs(it).every(function (h) { return isHole(h[0] | 0, h[1] | 0); });
}
function ma(i) { var m = Math.abs(i) * 1000; return m < 10 ? num(m, 1) : String(Math.round(m)); }
function cap(s) { return s.charAt(0).toUpperCase() + s.slice(1); }
var ART = { W: 'il cavetto', R: 'la resistenza', LED: 'il LED', PB: 'il pulsante', BUZ: 'il cicalino', C: 'il condensatore', D: 'il diodo', LDR: 'la fotoresistenza', Q: 'il transistor' };

// ---------------------------------------------------------------- il disegno della faccia: fori, righe dei binari, lettere e numeri
var FACE = {};
function face() {
  if (FACE[N]) return FACE[N];
  var Q = 12, cv = document.createElement('canvas'), g, r, c, x, y, s = 2.1 * Q;
  cv.width = Math.round(W * Q); cv.height = Math.round(D * Q); g = cv.getContext('2d');
  var X = function (c) { return (MX + c * PT) * Q; }, Y = function (r) { return (MY + YR[r] * PT) * Q; };
  [[0, -1, RED], [1, 1, BLUE], [12, -1, RED], [13, 1, BLUE]].forEach(function (q) {        // la riga rossa del + e quella blu del −
    g.strokeStyle = q[2]; g.lineWidth = 0.34 * Q; g.globalAlpha = 0.85; g.beginPath(); g.moveTo(X(0) - 1.6 * Q, Y(q[0]) + q[1] * 2.45 * Q); g.lineTo(X(N - 1) + 1.6 * Q, Y(q[0]) + q[1] * 2.45 * Q); g.stroke(); g.globalAlpha = 1;
  });
  for (r = 0; r < 14; r++) for (c = 0; c < N; c++) if (isHole(r, c)) {
    x = X(c); y = Y(r);
    g.fillStyle = 'rgba(120,120,112,.55)'; g.fillRect(x - s / 2 - 2.5, y - s / 2 - 2.5, s + 5, s + 5);      // lo smusso attorno al foro
    g.fillStyle = '#17191D'; g.fillRect(x - s / 2, y - s / 2, s, s);
    g.fillStyle = '#6F757D'; g.fillRect(x - s / 2 + 3, y - s / 2 + 3, s - 6, s * 0.3);                 // un riflesso della molletta, in fondo
  }
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#7E858F'; g.font = "600 " + Math.round(2.9 * Q) + "px 'Barlow Semi Condensed', Arial, sans-serif";
  for (r = 2; r < 12; r++) { g.fillText(LET.charAt(r - 2), X(0) - 4.6 * Q, Y(r) + 1); g.fillText(LET.charAt(r - 2), X(N - 1) + 4.6 * Q, Y(r) + 1); }
  for (c = 0; c < N; c++) if (c === 0 || (c + 1) % 5 === 0) { g.fillText(String(c + 1), X(c), MY * Q + 2 * PT * Q + 1); g.fillText(String(c + 1), X(c), MY * Q + 15 * PT * Q + 1); }
  g.font = "700 " + Math.round(3.6 * Q) + "px 'Barlow Semi Condensed', Arial, sans-serif";
  [[0, '+', RED], [1, '−', BLUE], [12, '+', RED], [13, '−', BLUE]].forEach(function (q) { g.fillStyle = q[2]; g.fillText(q[1], X(0) - 4.6 * Q, Y(q[0])); g.fillText(q[1], X(N - 1) + 4.6 * Q, Y(q[0])); });
  return (FACE[N] = cv);
}
function arc(a, b, lift) {                                 // un cavetto morbido da foro a foro: esce dritto, fa l'arco e rientra
  var pts = [], i, n = 12, len = Math.hypot(b[0] - a[0], b[1] - a[1]), h = Math.min(15, 3.2 + 0.4 * len) + (lift || 0), t;
  for (i = 0; i <= n; i++) { t = i / n; pts.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 1.5 + h * Math.pow(Math.sin(Math.PI * t), 0.75)]); }
  return pts;
}
function strip(n) {                                        // dove sta una lamella: [x0, y0, x1, y1]
  if (n.charAt(0) === 'T' || n.charAt(0) === 'B') { var c = +n.slice(1), r0 = n.charAt(0) === 'T' ? 2 : 7; return [hx(c) - 1.9, hy(r0) - 2.1, hx(c) + 1.9, hy(r0 + 4) + 2.1]; }
  var r = n === 'P1' ? 0 : n === 'M1' ? 1 : n === 'P2' ? 12 : 13; return [hx(N - 1) - 2.2, hy(r) - 1.9, hx(0) + 2.2, hy(r) + 1.9];
}
function nets() { var l = ['P1', 'M1', 'P2', 'M2'], c; for (c = 0; c < N; c++) l.push('T' + c, 'B' + c); return l; }
function wireCol(it) { var a = netOf(it.a).charAt(0), b = netOf(it.b).charAt(0); return a === 'P' || b === 'P' ? RED : a === 'M' || b === 'M' ? '#22262E' : JUMP[(parseInt(it.id.slice(1), 10) || 0) % JUMP.length]; }

function drawing(S) {
  var B = S.B, ops = [], k, it, xr = S.xray;
  function add(o, tag) { if (tag) o.tag = tag; ops.push(o); return o; }
  add({ t: 'floor', kind: 'mat', z: -TH });
  add({ t: 'shadow', pts: [[0, 0, -TH], [W, 0, -TH], [W, D, -TH], [0, D, -TH]], op: 0.22, grow: 3, col: '#02140E' });
  // il corpo di plastica: due metà e il solco in mezzo. In trasparenza si vedono le lamelle
  var skin = xr ? { rd: 0.7, m: 'g', op: 0.2 } : { rd: 0.7, m: 's' };
  add(Object.assign({ t: 'box', p: [0, 0, -TH], s: [W, GY0, TH], c: BODY }, skin));
  add(Object.assign({ t: 'box', p: [0, GY1, -TH], s: [W, D - GY1, TH], c: BODY }, skin));
  add(Object.assign({ t: 'box', p: [0.5, GY0 - 0.6, -TH], s: [W - 1, GY1 - GY0 + 1.2, TH - 3.2], c: '#DAD7CF' }, xr ? { m: 'g', op: 0.2 } : { m: 's' }));
  if (xr) nets().forEach(function (n) { var q = strip(n), railN = n.length === 2 && /^[PM][12]$/.test(n); add({ t: 'box', p: [q[0] + 0.55, q[1] + 0.5, -8.5], s: [q[2] - q[0] - 1.1, q[3] - q[1] - 1, 7.6], c: railN ? (n.charAt(0) === 'P' ? '#D9B8A8' : '#AEB9CF') : '#C9CED6', metal: 1, m: 'b', rd: 0.25 }); });
  nets().forEach(function (n) {                            // gli aloni: arancione dove arriva la tensione, giallo la lamella che stai guardando
    var q = strip(n), pts = [[q[0], q[1], 0], [q[2], q[1], 0], [q[2], q[3], 0], [q[0], q[3], 0]];
    add({ t: 'poly', pts: pts, fill: '#FF7A1A', fo: 0.34, up: 0.03, hole: 'V' + n });
    add({ t: 'poly', pts: pts, fill: '#FFC918', fo: 0.62, up: 0.05, hole: 'S' + n });
  });
  add({ t: 'tex', img: face(), q: [[W, 0, 0.08], [0, 0, 0.08], [0, D, 0.08], [W, D, 0.08]] });
  // la pila da 9 V, dietro: il filo rosso entra nel binario +, il nero nel −
  var bx1 = W - 2, bx0 = bx1 - 97, by1 = -5, by0 = by1 - 53, bz = -TH, bt = bz + 35, cy = (by0 + by1) / 2;
  add({ t: 'box', p: [bx0, by0, bz], s: [97, 53, 35], c: '#252A32', rd: 2.2, m: 's' }, 'bat');
  add({ t: 'box', p: [bx1 - 20, by0 - 0.05, bz - 0.02], s: [20.05, 53.1, 35.06], c: '#F08A3C', rd: 2.2, m: 's' }, 'bat');
  add({ t: 'text', o: [(bx0 + bx1) / 2 - 10, cy, bt + 0.1], u: [-1, 0, 0], v: [0, 1, 0], txt: '9 V', size: 15, col: '#F4F2EC', weight: 700, anchor: 'middle' }, 'bat');
  add({ t: 'box', p: [bx1, cy - 13, bz + 9], s: [5, 26, 17], c: '#17191D', rd: 1.2, m: 's' }, 'bat');       // il cappuccio a pressione coi suoi due fili
  [[0, RED, 7], [1, '#22262E', -7]].forEach(function (q) {
    var h = [hx(0), hy(q[0])], a = [bx1 + 5, cy + q[2], bz + 17], pts = [a], i, t, m = [W + 7, -2 + q[0] * 3, 9];
    for (i = 1; i <= 10; i++) { t = i / 10; pts.push([(1 - t) * (1 - t) * a[0] + 2 * t * (1 - t) * m[0] + t * t * h[0], (1 - t) * (1 - t) * a[1] + 2 * t * (1 - t) * m[1] + t * t * h[1], (1 - t) * (1 - t) * a[2] + 2 * t * (1 - t) * m[2] + t * t * 3.2]); }
    add({ t: 'cable', pts: pts, col: q[1], w: 1.7, m: 's' }, 'bat');
    add(P3.wire([[h[0], h[1], -4], [h[0], h[1], 3.4]], 0.34, COPPER, 'b'), 'bat');
  });
  // il segno giallo sul foro scelto e il filo che segue il dito
  add({ t: 'g', dyn: 'cur', hole: 'cur', kids: [{ t: 'disc', c: [0, 0, 0], r: 2.3, fill: '#FFC918', fo: 0.9, up: 0.12 }, { t: 'cyl', c: [0, 0, 0.1], r: 0.9, len: 5, axis: 'z', col: '#FFC918', unlit: 1 }] });
  add({ t: 'sticks', id: 'prev', col: '#FFC918', r: 0.55, max: 4, over: 1 });
  for (k in B.items) {
    it = B.items[k]; var L = legs(it), A = at(L[0]), Z = at(L[L.length - 1]), st = B.st[it.id] || {}, len = Math.hypot(Z[0] - A[0], Z[1] - A[1]), ang = Math.atan2(Z[1] - A[1], Z[0] - A[0]), G = [], pins = [[0, 0], [len, 0]], path = [[A[0], A[1], 2.4], [Z[0], Z[1], 2.4]];
    var plus = function () { G.push({ t: 'cyl', c: [0, 0, 0.1], r: 0.78, len: 1.5, axis: 'z', col: RED, m: 's' }); };      // il segno rosso alla base della gamba +
    switch (it.t) {
      case 'W':
        path = arc(A, Z, ((parseInt(it.id.slice(1), 10) || 0) % 3) * 1.3);
        add(P3.wire([[A[0], A[1], -4], [A[0], A[1], 2]], 0.32, COPPER, 'b'), k); add(P3.wire([[Z[0], Z[1], -4], [Z[0], Z[1], 2]], 0.32, COPPER, 'b'), k);
        add({ t: 'cable', pts: path, col: wireCol(it), w: 1.6, m: 's' }, k); break;
      case 'R': G = P3.resistor({ pins: pins, dip: 4, run: 3, h: 3, bands: BL.BAND[it.v] }); break;
      case 'D': G = P3.diode({ pins: pins, dip: 4, run: 2.8, h: 2.8, dir: 1 }); break;
      case 'LED': G = P3.led({ pins: pins, dip: 4, z0: 4.6, r: 4, col: BL.LHEX[it.col] || BL.LHEX.rosso, lit: 'L' + k, over: 'O' + k, burnt: st.burnt, dir: 1, glow: 15 }); plus(); break;
      case 'C': G = P3.cap({ pins: pins, dip: 4, z0: 1.4, r: 4, hh: 10, dir: 1 }); plus(); break;
      case 'BUZ': G = P3.buzzer({ pins: pins, dip: 4, z0: 0.9, r: 6.4, hh: 8.5 }); plus();
        G.push({ t: 'ring', c: [len / 2, 0, 11], r: 8.5, col: '#FFC918', hole: 'Y' + k }, { t: 'ring', c: [len / 2, 0, 11], r: 11.5, col: '#FFC918', hole: 'Z' + k }); break;
      case 'LDR': G = P3.ldr({ pins: pins, dip: 4, z0: 4.5, r: 4.2 }); break;
      case 'Q': G = P3.transistor({ pins: [[0, 0], [PT, 0], [2 * PT, 0]], dip: 4, z0: 5, r: 4.5, hh: 8.5 }); break;      // la faccia piatta guarda chi sta davanti alla basetta
      case 'PB':                                           // sei millimetri di lato, quattro zampe: due sopra il solco e due sotto
        var c0 = [(hx(it.a[1]) + hx(it.a[1] + 2)) / 2, (hy(6) + hy(7)) / 2];
        ops.push(P3.group(P3.button({ pins: [[-5, 0], [5, 0]], bare: 1, f: 1.7, on: it.on, z0: 0.5 }), [c0[0], c0[1], 0], 0, 0, k));
        L.forEach(function (h) { var p = at(h), sy = p[1] < c0[1] ? -1 : 1; add(P3.wire([[p[0], p[1], -4], [p[0], p[1], 1.6], [p[0], c0[1] + sy * 5.6, 1.6]], 0.42), k); });
        path = [[at(L[0])[0], c0[1], 4.5], [at(L[2])[0], c0[1], 4.5]]; break;
    }
    if (G.length) ops.push(P3.group(G, [A[0], A[1], 0], ang, 0, k));
    if (S.sel === k) L.forEach(function (h) { var p = at(h); add({ t: 'disc', c: [p[0], p[1], 0], r: 2.2, fill: '#FFC918', fo: 0.75, up: 0.1 }); });
    if (it.t === 'Q') { add({ t: 'g', hole: 'F' + k, kids: [{ t: 'flow', pts: [[A[0], A[1], 2.4], [Z[0], Z[1], 2.4]] }] }); continue; }
    add({ t: 'g', hole: 'F' + k, kids: [{ t: 'flow', pts: path }] });
    add({ t: 'g', hole: 'G' + k, kids: [{ t: 'flow', pts: path.slice().reverse() }] });
  }
  return { ops: ops, lo: [-1, -3, -TH], hi: [W + 1, D, 7], center: [W / 2, D / 2 - 3, 0], ink: '#B9E86B', edge: '#081F19', anchors: {}, az: 90, pol: 30 };
}

class Component extends DCLogic {
  constructor(props) {
    super(props);
    var d = load() || {}, k, sz = Math.max(0, Math.min(COLS.length - 1, d.size | 0)), self = this;
    setSize(COLS.length - 1);                              // i pezzi salvati si controllano sulla basetta più lunga, poi si sceglie la più corta che li tiene
    this.B = Bench.create(); this.BAT = { id: 'bat', t: 'BAT', v: 9, dir: 1 };
    for (k in (d.items || {})) if (sound(d.items[k])) { this.B.items[d.items[k].id] = d.items[k]; if (d.items[k].t === 'PB') d.items[k].on = false; }
    while (sz < COLS.length - 1 && !this.fitsIn(sz)) sz++;
    this.size = sz; setSize(sz);
    this.n = (d.n | 0) + 1; this.seen = !!d.seen;
    this.press = {}; this.live = false; this.note = null; this.old = null; this.map = {};
    this.state = { tool: null, sel: null, probe: null, pend: null, hover: null, xray: false, rev: 0, tick: 0, guide: this.seen ? null : 'ask' };
    LOV.__bread = this;                                    // per le prove
    this.hist = new BL.History(function () { return { items: self.B.items, size: self.size }; }, function (q) { self.putBack(q); });
    this.solve();
  }
  fitsIn(sz) { var k, ok = true, n = COLS[sz], items = this.B.items; for (k in items) legs(items[k]).forEach(function (h) { if (h[1] >= n || (rail(h[0]) && h[1] % 6 === 5)) ok = false; }); return ok; }
  save() { try { localStorage.setItem(SAVE, JSON.stringify({ items: this.B.items, n: this.n, size: this.size, seen: this.seen ? 1 : 0 })); } catch (e) {} if (this.hist) this.hist.track(); }
  putBack(d) {                                             // rimette la basetta com'era in un momento della storia
    var items = this.B.items, k;
    for (k in items) { delete items[k]; delete this.press[k]; }
    for (k in d.items) { items[k] = d.items[k]; if (items[k].t === 'PB') items[k].on = false; }
    this.size = d.size; setSize(d.size); this.old = null;
    this.changed({ sel: null, probe: null });
  }
  back(fwd) { BL.audio(true); if (!this.hist.step(fwd)) this.say(fwd ? 'Non c’è niente da rifare.' : 'Non c’è niente da annullare.'); }
  occ() { var o = { '0,0': 'bat', '1,0': 'bat' }, k, items = this.B.items; for (k in items) legs(items[k]).forEach(function (h) { o[key(h)] = k; }); return o; }
  build() {                                                // le lamelle diventano nodi, i pezzi elementi tra i nodi
    var B = this.B, map = {}, n = 0, els = [], k, it, L;
    var nd = function (h) { var q = typeof h === 'string' ? h : netOf(h); if (map[q] == null) map[q] = n++; return map[q]; };
    els.push({ k: 'bat', it: this.BAT, a: nd('M1'), b: nd('P1'), s: null });
    for (k in B.items) {
      it = B.items[k]; L = legs(it);
      if (it.t === 'PB') {                                 // le zampe della stessa colonna sono unite dentro il pulsante; premuto, unisce le due colonne
        els.push({ k: k, it: it, a: nd(L[0]), b: nd(L[2]), s: null });
        els.push({ k: k, it: { id: it.id + ':l', t: 'W' }, a: nd(L[0]), b: nd(L[1]), s: null }); els.push({ k: k, it: { id: it.id + ':r', t: 'W' }, a: nd(L[2]), b: nd(L[3]), s: null });
      } else if (it.t === 'Q') { els.push({ k: k, it: it, a: nd(L[1]), b: nd(L[2]), s: null, kind: 'QBE' }); els.push({ k: k, it: it, a: nd(L[0]), b: nd(L[2]), s: null, kind: 'QCE', sub: ':c' }); }
      else els.push({ k: k, it: it, a: nd(L[0]), b: nd(L[1]), s: null });
    }
    Bench.link(B, n, els); this.map = map;
  }
  solve() {
    var i; this.B.warn = {}; this.build();
    for (i = 0; i < 4; i++) Bench.step(this.B, 1 / 240);
    this.save(); this.kick();
  }
  groups(mode) {                                           // quali lamelle sono unite tra loro: 'w' dai soli cavetti, 'c' da qualunque pezzo che conduce, 'b' anche attraverso la pila
    var p = {}, els = this.B.net ? this.B.net.els : [], inv = {}, k;
    var root = function (q) { if (p[q] == null) p[q] = q; while (p[q] !== q) { p[q] = p[p[q]]; q = p[q]; } return q; };
    for (k in this.map) inv[this.map[k]] = k;
    els.forEach(function (e) {
      var t = e.kind || e.it.t;
      if (mode === 'w' ? t !== 'W' : ((t === 'PB' && !e.it.on) || (t === 'BAT' && mode !== 'b'))) return;
      var a = root(inv[e.a]), b = root(inv[e.b]); if (a !== b) p[a] = b;
    });
    return root;
  }
  volt(n) { var V = this.B.net && this.B.net.V, m = this.map; return V && m[n] != null && m.M1 != null ? V[m[n]] - V[m.M1] : 0; }
  liveNets() { var root = this.groups('b'), base = root('M1'), o = {}, k; for (k in this.map) if (root(k) === base && this.volt(k) > 0.3) o[k] = 1; return o; }
  sign() { var B = this.B, s = '', k, q; for (k in B.st) { q = B.st[k]; s += Math.round((q.i || 0) * 2e3) + (q.burnt ? 'x' : '') + (q.on ? 'o' : '') + ','; } return s + (B.warn.short ? 'S' : ''); }
  busy() { var k; for (k in this.press) return true; for (k in this.B.items) { var it = this.B.items[k], q = this.B.st[it.id] || {}; if ((it.t === 'C' && Math.abs(q.i || 0) > 2e-5) || (it.t === 'LED' && !q.burnt && Math.abs(q.i || 0) > Bench.I_LED)) return true; } return false; }
  kick() {
    var self = this, B = this.B;
    if (this.live) return;
    this.live = true; this.calm = 0; this.lastT = 0; this.lastSig = ''; this.shownSig = '';
    function frame(now) {
      if (!self.live) return;
      if (self.__host && !self.__host.isConnected) { self.live = false; BL.beep(false); return; }
      var dt = self.lastT ? Math.min(50, now - self.lastT) : 16, n = Math.max(1, Math.min(12, Math.round(dt * 0.24))), i, k, it, loud = false, redraw = false, q;
      self.lastT = now;
      for (i = 0; i < n; i++) Bench.step(B, 1 / 240);
      for (k in B.items) {
        it = B.items[k];
        if (it.t === 'PB' && it.on && !(now < self.press[k])) { it.on = false; delete self.press[k]; redraw = true; }      // il dito si alza dopo un secondo e mezzo vero, anche se lo schermo va piano
        if (it.t === 'BUZ' && BL.sounding(it, B.st[it.id] || {})) loud = true;
      }
      BL.beep(loud);
      q = self.sign(); self.calm = q === self.lastSig ? self.calm + 1 : 0; self.lastSig = q;
      if (redraw) { self.calm = 0; self.shownSig = ''; self.setState({ rev: self.state.rev + 1 }); }      // il pulsante si è rialzato: il calcolo riparte da lì
      else if (q !== self.shownSig && self.calm > 2) { self.shownSig = q; self.setState({ rev: /x/.test(q) !== /x/.test(self.drawnSig || '') ? self.state.rev + 1 : self.state.rev, tick: self.state.tick + 1 }); self.drawnSig = q; }
      else self.paint(now);
      if (self.calm > 50 && !self.busy()) { self.live = false; BL.beep(false); self.paint(now); return; }
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }
  shown() {                                                // le lamelle da accendere di giallo: quella del foro toccato, quelle dove entra il pezzo scelto
    var st = this.state, B = this.B, l = [];
    if (st.probe) l.push(netOf(st.probe));
    if (st.pend) l.push(netOf(st.pend));
    if (st.hover) l.push(netOf(st.hover));
    if (st.sel && B.items[st.sel]) legs(B.items[st.sel]).forEach(function (h) { l.push(netOf(h)); });
    if (st.sel === 'bat') l.push('P1', 'M1');
    return l;
  }
  paint(now) {
    if (!window.LOV3D || !this.__ok) return;
    var v = BL.lights(this.B, now || 0, {}), st = this.state, k, p = st.hover || st.pend;
    for (k in this.liveNets()) v['V' + k] = 1;
    this.shown().forEach(function (n) { v['S' + n] = 1; });
    v.cur = p ? 1 : 0; if (p) LOV3D.move('cur', hx(p[1]), hy(p[0]), 0);
    LOV3D.set(v);
  }
  say(txt) { this.note = txt; this.setState({ tick: this.state.tick + 1 }); }
  changed(extra) { this.note = null; this.solve(); var s = { rev: this.state.rev + 1, pend: null, hover: null }, k; for (k in (extra || {})) s[k] = extra[k]; this.setState(s); }
  drop(k) { var it = this.B.items[k], st = this.B.st; if (!it) return; delete this.B.items[k]; delete st[it.id]; delete st[it.id + ':c']; delete st[it.id + ':l']; delete st[it.id + ':r']; delete this.press[k]; }
  place(t, a, b) {                                         // un pezzo a due gambe, da foro a foro
    var occ = this.occ(), d = dist(a, b), lim = SPAN[t], it;
    if (!isHole(a[0], a[1]) || !isHole(b[0], b[1]) || same(a, b)) return false;
    if (occ[key(a)] || occ[key(b)]) { this.say('In quel foro c’è già una gamba: ogni foro ne tiene una sola. Usa un altro foro della stessa colonna, tanto sono uniti.'); return false; }
    if (d < lim[0] - 0.01) { this.say('Troppo vicino: le due gambe devono stare ad almeno ' + lim[0] + ' fori l’una dall’altra.'); return false; }
    if (d > lim[1] + 0.01) { this.say('Troppo lontano: le gambe di questo pezzo arrivano al massimo a ' + lim[1] + ' fori di distanza. Per andare più in là usa un cavetto.'); return false; }
    it = BL.make(t, 'b' + (this.n++)); it.a = a; it.b = b; if (it.dir != null) it.dir = 1;
    this.B.items[it.id] = it; this.changed({ sel: null, probe: null });
    return true;
  }
  placeAt(t, h) {                                          // un pezzo con più zampe: basta un tocco
    var occ = this.occ(), it = BL.make(t, 'b' + this.n), L;
    if (t === 'PB') { it.a = [6, Math.min(h[1], N - 3)]; }
    else { if (rail(h[0])) { this.say('Il transistor va nelle colonne: tre zampe in tre colonne vicine, mai nei binari.'); return false; } it.a = [h[0], Math.min(h[1], N - 3)]; it.dir = 1; }
    L = legs(it);
    if (L.some(function (q) { return occ[key(q)]; })) { this.say('Lì non c’è posto: ' + (t === 'PB' ? 'al pulsante servono i fori e ed f di due colonne, una sì e una no.' : 'al transistor servono tre fori liberi in fila.')); return false; }
    this.n++; this.B.items[it.id] = it; this.changed({ sel: null, probe: null });
    return true;
  }
  near(pt) {                                               // un pezzo a due gambe che passa sotto il dito
    var items = this.B.items, best = null, bd = 0.5 * PT, k, L, a, b, t, d, dx, dy;
    if (!pt) return null;
    for (k in items) { L = legs(items[k]); a = at(L[0]); b = at(L[L.length - 1]); dx = b[0] - a[0]; dy = b[1] - a[1]; t = Math.max(0, Math.min(1, ((pt.x - a[0]) * dx + (pt.y - a[1]) * dy) / (dx * dx + dy * dy || 1))); d = Math.hypot(pt.x - a[0] - dx * t, pt.y - a[1] - dy * t); if (d < bd) { bd = d; best = k; } }
    return best;
  }
  push(k) { var it = this.B.items[k]; if (!it || it.t !== 'PB') return; it.on = true; this.press[k] = performance.now() + 1600; this.note = null; this.kick(); this.setState({ sel: k, probe: null, rev: this.state.rev + 1 }); }
  tap(tag, pt) {
    var st = this.state, B = this.B, h = holeAt(pt), occ = this.occ(), it = tag && (B.items[tag] || tag === 'bat') ? tag : null, t = st.tool;
    BL.audio(true);                                        // il primo tocco dà il permesso di suonare
    if (t && t !== 'X') {
      if (!h) { this.say('Tocca un foro della basetta.'); return; }
      if (t === 'PB' || t === 'Q') { this.placeAt(t, h); return; }
      if (occ[key(h)]) { this.say('In quel foro c’è già una gamba: ogni foro ne tiene una sola. Usa un altro foro della stessa colonna, tanto sono uniti.'); return; }
      if (!st.pend) { this.note = null; this.setState({ pend: h, probe: null, sel: null }); return; }
      if (same(st.pend, h)) { this.note = null; this.setState({ pend: null }); return; }
      if (!this.place(t, st.pend, h)) this.setState({ pend: null });
      return;
    }
    if (!it && h && occ[key(h)]) it = occ[key(h)];           // un foro con dentro una gamba: è il suo pezzo
    if (!it && (t === 'X' || !h || Math.hypot(hx(h[1]) - pt.x, hy(h[0]) - pt.y) > 0.3 * PT)) it = this.near(pt);      // tra un foro e l'altro: il pezzo che passa lì sopra
    if (t === 'X') {
      if (it && it !== 'bat') { this.drop(it); this.changed({ sel: null, probe: null }); }
      else this.say(it === 'bat' ? 'La pila resta: è lei che fa girare la corrente.' : 'Tocca un pezzo o un cavetto per toglierlo.');
      return;
    }
    this.note = null;
    if (it && it !== 'bat' && B.items[it].t === 'PB') { this.push(it); return; }
    if (it) { this.setState({ sel: it, probe: null }); return; }
    this.setState({ sel: null, probe: h || null });
  }
  grab(pt) { var t = this.state.tool, h; if (!t || !SPAN[t]) return null; h = holeAt(pt, 0.55); return h && !this.occ()[key(h)] ? { a: h } : null; }      // col pezzo in mano, un dito che parte da un foro lo stende fino a dove si alza
  drag(g, pt) {
    var h = holeAt(pt, 0.7), a = at(g.a), self = this;
    if (!pt) return;
    LOV3D.sticks('prev', [[a[0], a[1], 2.2, h ? hx(h[1]) : pt.x, h ? hy(h[0]) : pt.y, 2.2]]);
    if (!same(h, g.to) || !this.state.pend) { g.to = h; self.note = null; self.setState({ pend: g.a, hover: h && !same(h, g.a) ? h : null, probe: null, sel: null }); }
  }
  leave(g, pt) {
    var h = holeAt(pt, 0.7);
    LOV3D.sticks('prev', []);
    if (h && !same(h, g.a)) { if (!this.place(this.state.tool, g.a, h)) this.setState({ pend: null, hover: null }); }
    else this.setState({ pend: null, hover: null });
  }
  // ---------------------------------------------------------------- che cosa sta succedendo sulla basetta
  diagnose() {
    var B = this.B, items = B.items, self = this, k, it, st, L, n = Object.keys(items).length, lit = null, buzz = false, m, wr = this.groups('w'), all = this.groups('c'), use = {}, lone = null;
    if (!n) return { title: 'La tua breadboard', text: 'Scegli un pezzo e infilalo: tocca il foro della prima gamba, poi quello della seconda. Oppure tocca un foro per vedere con quali è unito.' };
    if (B.warn.short) return { warn: 1, title: 'Cortocircuito!', text: 'Il + e il − della pila sono uniti senza niente in mezzo: la pila si scarica di colpo e scalda. Togli il cavetto che li unisce.' };
    for (k in items) { it = items[k]; st = B.st[it.id] || {}; if (it.t === 'LED' && st.burnt) return { warn: 1, title: 'LED bruciato', text: 'Ha preso troppa corrente: niente la frenava. Tocca il LED per metterne uno nuovo e dagli una resistenza in fila, almeno 220 Ω.' }; }
    for (k in items) {
      it = items[k]; L = legs(it);
      if (it.t !== 'PB' && it.t !== 'Q' && netOf(L[0]) === netOf(L[1])) return { warn: 1, title: 'Gambe sulla stessa lamella', text: cap(ART[it.t]) + ' tra ' + holeName(L[0]) + ' e ' + holeName(L[1]) + ' ha le due gambe sulla stessa lamella: ' + (it.t === 'W' ? 'non unisce niente di nuovo.' : 'la corrente passa dal metallo e salta il pezzo.') + ' Sposta una gamba in un’altra colonna.' };
      if (it.t === 'Q' && rail(L[0][0])) continue;
    }
    for (k in items) { it = items[k]; st = B.st[it.id] || {}; if (it.t === 'LED' && !st.on && (st.v || 0) < -1.5) return { warn: 1, title: 'LED al contrario', text: 'La gamba col segno rosso, il +, deve stare dalla parte da cui arriva il + della pila. Tocca il LED e scegli Gira.' }; }
    for (k in items) { it = items[k]; st = B.st[it.id] || {}; if (it.t === 'LED' && Math.abs(st.i || 0) > 0.001) lit = lit && Math.abs((B.st[lit.id] || {}).i) >= Math.abs(st.i) ? lit : it; if (it.t === 'BUZ' && BL.sounding(it, st)) buzz = true; }
    m = Math.abs((B.st.bat || {}).i || 0);
    if (lit) { st = B.st[lit.id]; return Math.abs(st.i) > Bench.I_LED ? { warn: 1, title: 'Troppa corrente nel LED', text: 'Ci passano ' + ma(st.i) + ' mA: regge poco e poi si brucia. Mettigli in fila una resistenza più grande.' } : { title: 'Il LED è acceso', text: 'Ci passano ' + ma(st.i) + ' mA. La corrente esce dal +, attraversa i pezzi una colonna dopo l’altra e torna al −.' + (buzz ? ' E il cicalino suona.' : '') }; }
    if (buzz) return { title: 'Il cicalino suona', text: 'Gli arrivano più di 2,5 V nel verso giusto. Dalla pila escono ' + ma(m) + ' mA.' };
    if (m > 0.0005) return { title: 'La corrente gira', text: 'Dalla pila escono ' + ma(m) + ' mA: il giro è chiuso dal + al −.' };
    // niente corrente: perché?
    for (k in items) legs(items[k]).forEach(function (h) { var q = netOf(h); (use[q] = use[q] || []).push(items[k].t === 'PB' ? null : h); });
    if ((use.P2 || use.M2) && ((use.P2 && wr('P2') !== wr('P1')) || (use.M2 && wr('M2') !== wr('M1')))) return { warn: 1, title: 'Binari in basso senza pila', text: 'La pila è attaccata solo ai binari in alto. Per usare quelli in basso uniscili con due cavetti: + con + e − con −.' };
    if (!use.P1 && !(use.P2 && wr('P2') === wr('P1'))) return { title: 'Manca il +', text: 'Nessun pezzo prende corrente dal binario +. Porta un cavetto dal binario + alla colonna da cui parte il circuito.' };
    if (!use.M1 && !(use.M2 && wr('M2') === wr('M1'))) return { title: 'Manca il ritorno', text: 'La corrente non ha la strada per tornare alla pila. Porta un cavetto dall’ultima colonna del circuito al binario −.' };
    for (k in use) if (!lone && use[k].length === 1 && use[k][0] && /^[TB]/.test(k)) lone = use[k][0];
    if (lone) return { title: 'Una gamba è sola', text: 'La gamba in ' + holeName(lone) + ' è sola nella sua colonna: lì deve entrare anche il pezzo che viene dopo, se no la corrente si ferma.' };
    if (all('P1') !== all('M1')) return { title: 'Il giro è aperto', text: 'Dal + al − non c’è una strada continua. Segui i pezzi: ognuno deve finire nella colonna dove comincia il successivo.' };
    return { title: 'Niente corrente', text: 'Il giro c’è, ma qualcosa lo blocca: un LED o un diodo girati, oppure un pulsante non premuto.' };
  }
  // ---------------------------------------------------------------- la guida: a che punto siamo
  stepDone(g) {
    var B = this.B, items = B.items, st = this.state, k, it, L, wr = this.groups('w'), plus = wr('P1'), self = this, far = {}, ok = false, a, b;
    switch (g.k) {
      case 'strisce': return !!st.probe && !rail(st.probe[0]);
      case 'binari': return !!st.probe && rail(st.probe[0]);
      case 'solco': for (k in items) { it = items[k]; if (it.t === 'W' && /^[TB]/.test(netOf(it.a)) && /^[TB]/.test(netOf(it.b)) && netOf(it.a).charAt(0) !== netOf(it.b).charAt(0)) return true; } return false;
      case 'piu': for (k in this.map) if (/^[TB]/.test(k) && wr(k) === plus) return true; return false;
    }
    for (k in items) { it = items[k]; if (it.t !== 'R') continue; a = wr(netOf(it.a)); b = wr(netOf(it.b)); if ((a === plus) !== (b === plus)) far[a === plus ? b : a] = 1; }      // le resistenze che partono dal +: dove finiscono
    if (g.k === 'res') { for (k in far) return true; return false; }
    if (g.k === 'led') { for (k in items) { it = items[k]; if (it.t === 'LED' && far[wr(netOf(it.a))] && wr(netOf(it.b)) !== wr(netOf(it.a))) ok = true; } return ok; }
    if (g.k === 'meno') { for (k in items) { it = items[k]; if (it.t === 'LED' && !(B.st[it.id] || {}).burnt && Math.abs((B.st[it.id] || {}).i || 0) > 0.001) ok = true; } return ok; }
    return false;
  }
  stepHint(g) {                                            // l'errore tipico di questo passo, se c'è
    var items = this.B.items, wr = this.groups('w'), plus = wr('P1'), far = {}, k, it, a, b;
    if (g.k !== 'led' && g.k !== 'meno') return null;
    for (k in items) { it = items[k]; if (it.t !== 'R') continue; a = wr(netOf(it.a)); b = wr(netOf(it.b)); if ((a === plus) !== (b === plus)) far[a === plus ? b : a] = 1; }
    for (k in items) { it = items[k]; if (it.t === 'LED' && far[wr(netOf(it.b))] && !far[wr(netOf(it.a))]) return 'Il LED è girato: la gamba col segno rosso deve stare nella colonna dove finisce la resistenza. Toccalo e scegli Gira.'; }
    return null;
  }
  renderVals() {
    var st = this.state, B = this.B, self = this, v = {}, items = B.items, sel = st.sel && (items[st.sel] || st.sel === 'bat') ? st.sel : null, it = sel && sel !== 'bat' ? items[sel] : null, s = it ? (B.st[it.id] || {}) : null, acts = [], n = Object.keys(items).length;
    var act = function (label, pick, o) { o = o || {}; acts.push({ label: label, pick: pick, aria: o.aria || label, flex: o.main ? '1 1 0' : 'none', pad: o.main ? '0 8px' : '0 11px', font: o.main ? '700 17px/20px' : '600 16px/20px',
      bg: o.main ? 'linear-gradient(180deg,#FFD84A,#F7BB00)' : OFF, fg: o.main ? '#1A1300' : '#F4F2EC', bd: o.main ? '#FFE38A' : 'rgba(255,255,255,.13)', sh: o.main ? 'inset 0 1px 0 rgba(255,255,255,.6),0 2px 0 #8C6A00' : SHOFF, ml: o.right ? 'auto' : '0' }); };
    var edit = function (f) { return function () { f(items[sel]); self.changed({}); }; };
    var cycle = function (list, cur) { return list[(list.indexOf(cur) + 1) % list.length]; };
    var guide = typeof st.guide === 'number' ? GUIDE[st.guide] : null, done, hint, dg, L, tool = st.tool, volts, amps, bs = B.st.bat || {};
    var leave = function () { self.seen = true; self.save(); self.note = null; self.setState({ guide: null, tool: null, probe: null, pend: null }); };
    this.xr = st.xray || !!(guide && guide.xray);
    // gli strumenti: il pezzo scelto, altrimenti la pila
    if (it) { if (it.t === 'Q') s = B.st[it.id + ':c'] || {}; volts = Math.abs(s.v || 0); amps = Math.abs(s.i || 0); }
    else { amps = Math.abs(bs.i || 0); volts = Math.max(0, 9 - amps * Bench.rint(this.BAT)); }
    var vt = Math.min(99.9, volts).toFixed(1), at2 = String(Math.min(999, Math.round(amps * 1000)));
    v.vDigits = BL.lcd((vt.length < 4 ? ' ' : '') + vt); v.aDigits = BL.lcd(('   ' + at2).slice(-3)); v.aUnit = 'mA';
    v.vAria = 'Tensione: ' + vt.replace('.', ',') + ' volt'; v.aAria = 'Corrente: ' + at2 + ' milliampere';
    v.sizeLabel = N + ' col.'; v.sizeUnit = ''; v.sizeAria = 'Basetta da ' + N + ' colonne. Tocca per cambiare lunghezza';
    v.grow = function () { var i = self.size; do { i = (i + 1) % COLS.length; } while (!self.fitsIn(i) && i !== self.size); self.size = i; setSize(i); self.note = null; self.changed({ probe: null, sel: null }); };
    v.warn = false;
    if (st.guide === 'ask') {
      v.title = 'Breadboard'; v.text = 'Una basetta piena di fori dove i pezzi si infilano e si tolgono senza saldare: è così che si prova un circuito prima di farne una scheda. La pila da 9 V è già attaccata ai binari in alto.';
      act('Impara a usarla', function () { self.seen = true; self.save(); self.setState({ guide: 0, tool: null, sel: null, probe: null, pend: null }); }, { main: true });
      act('Prova da te', leave);
    } else if (this.note) { v.title = tool ? NAME[tool] : 'Così no'; v.text = this.note; v.warn = true; }
    else if (it) {
      L = legs(it);
      var A = holeName(L[0]), Z = holeName(L[L.length - 1]), flow = Math.abs(s.i || 0) > 0.0005;
      switch (it.t) {
        case 'W': v.title = 'Cavetto'; v.text = 'Unisce ' + A + ' e ' + Z + ': adesso sono un punto solo.' + (flow ? ' Ci passano ' + ma(s.i) + ' mA.' : ''); break;
        case 'R': v.title = 'Resistenza da ' + fmt('R', it.v); v.text = 'Tra ' + A + ' e ' + Z + '. ' + (flow ? 'Ci passano ' + ma(s.i) + ' mA e ai suoi capi cadono ' + num(Math.abs(s.v), 1) + ' V.' : 'Adesso non ci passa corrente.');
          act(fmt('R', it.v), edit(function (q) { q.v = cycle(BL.VALS.R, q.v); }), { aria: 'Cambia il valore: adesso ' + fmt('R', it.v) }); break;
        case 'LED': v.title = 'LED ' + it.col;
          v.text = 'Gamba + (segno rosso) in ' + A + ', gamba − in ' + Z + '. ' + (s.burnt ? 'È bruciato: ha preso troppa corrente.' : flow ? 'Acceso: ci passano ' + ma(s.i) + ' mA.' : (s.v || 0) < -1.5 ? 'È al contrario: girato così non lascia passare niente.' : 'Spento: la corrente non gli arriva.');
          if (s.burnt) act('Mettine uno nuovo', function () { delete B.st[it.id]; self.changed({}); }, { main: true });
          act('Gira', edit(function (q) { var x = q.a; q.a = q.b; q.b = x; }), { aria: 'Gira il LED: scambia le due gambe' });
          act(cap(it.col), edit(function (q) { q.col = cycle(BL.LCOL, q.col); }), { aria: 'Cambia colore: adesso ' + it.col }); break;
        case 'PB': v.title = 'Pulsante'; v.text = 'A cavallo del solco: dentro, le zampe della stessa colonna sono già unite. Premuto, unisce la colonna ' + (it.a[1] + 1) + ' alla ' + (it.a[1] + 3) + '.' + (it.on ? ' Adesso è premuto.' : '');
          act('Premi', function () { self.push(sel); }, { main: true }); break;
        case 'BUZ': v.title = 'Cicalino'; v.text = 'Gamba + (segno rosso) in ' + A + ', gamba − in ' + Z + '. ' + (BL.sounding(it, s) ? 'Suona: gli arrivano ' + num(Math.abs(s.v), 1) + ' V.' : 'Zitto: gli servono almeno 2,5 V, e nel verso giusto.');
          act('Gira', edit(function (q) { var x = q.a; q.a = q.b; q.b = x; })); break;
        case 'C': v.title = 'Condensatore da ' + fmt('C', it.v); v.text = 'Gamba + (segno rosso) in ' + A + ', gamba − (fascia chiara) in ' + Z + '. Adesso è carico a ' + num(Math.abs(s.vc || 0), 1) + ' V.';
          act(fmt('C', it.v), edit(function (q) { q.v = cycle(BL.VALS.C, q.v); }), { aria: 'Cambia il valore: adesso ' + fmt('C', it.v) }); act('Gira', edit(function (q) { var x = q.a; q.a = q.b; q.b = x; })); break;
        case 'D': v.title = 'Diodo'; v.text = 'Lascia passare la corrente solo da ' + A + ' verso ' + Z + ': la fascia chiara segna l’uscita.' + (flow ? ' Adesso ci passano ' + ma(s.i) + ' mA.' : '');
          act('Gira', edit(function (q) { var x = q.a; q.a = q.b; q.b = x; })); break;
        case 'LDR': v.title = 'Fotoresistenza'; v.text = 'Tra ' + A + ' e ' + Z + '. ' + (it.dark ? 'Al buio fa molta resistenza' : 'Alla luce fa poca resistenza') + (flow ? ': ci passano ' + ma(s.i) + ' mA.' : '.');
          act(it.dark ? 'Fai luce' : 'Fai buio', edit(function (q) { q.dark = !q.dark; })); break;
        case 'Q': v.title = 'Transistor'; v.text = 'Tre zampe in tre colonne: collettore in ' + holeName(L[it.dir > 0 ? 0 : 2]) + ', base in ' + holeName(L[1]) + ', emettitore in ' + holeName(L[it.dir > 0 ? 2 : 0]) + '. ' + (amps > 0.0005 ? 'Conduce: ' + ma(amps) + ' mA dal collettore all’emettitore.' : 'Spento: alla base non arriva corrente.');
          act('Gira', edit(function (q) { q.dir = -q.dir; }), { aria: 'Gira il transistor: scambia collettore ed emettitore' }); break;
      }
      act('Togli', function () { self.drop(sel); self.changed({ sel: null }); }, { right: true });
    } else if (sel === 'bat') { v.title = 'Pila da 9 V'; v.text = 'Il filo rosso entra nel binario + in alto, il nero nel binario −: da lì la tensione arriva a tutti i fori di quelle due file. Adesso dà ' + ma(amps) + ' mA.'; }
    else if (guide) {
      done = this.stepDone(guide); hint = done ? null : this.stepHint(guide); dg = done || hint ? null : this.diagnose();
      v.title = (st.guide + 1) + ' di ' + GUIDE.length + ' · ' + guide.name;
      if (done) v.text = guide.done;
      else if (hint) { v.text = hint; v.warn = true; }
      else if (dg && dg.warn) { v.title = dg.title; v.text = dg.text; v.warn = true; }
      else v.text = st.pend ? 'Prima gamba in ' + holeName(st.pend) + (st.hover ? ', seconda in ' + holeName(st.hover) + '.' : '. Ora tocca il foro per la seconda.') : guide.text;
      if (done) act(st.guide === GUIDE.length - 1 ? 'Ora prova da te' : 'Avanti', function () { if (st.guide === GUIDE.length - 1) leave(); else { self.note = null; self.setState({ guide: st.guide + 1, probe: null, pend: null }); } }, { main: true });
      act('Esci dalla guida', leave, { right: true });
    } else if (tool) {
      v.title = NAME[tool];
      v.text = st.pend ? 'Prima gamba in ' + holeName(st.pend) + (st.hover ? ', seconda in ' + holeName(st.hover) + '.' : '. Ora tocca il foro per la seconda.') : (TOOLS.filter(function (q) { return q.t === tool; })[0] || {}).hint || '';
    } else if (st.probe) {
      var pn = netOf(st.probe), pv = this.liveNets()[pn] ? this.volt(pn) : 0;
      if (rail(st.probe[0])) { v.title = cap(railName(pn)); v.text = 'Tutta la fila è una sola lamella, da un capo all’altro della basetta. ' + (pn === 'P1' ? 'Qui entra il filo rosso della pila.' : pn === 'M1' ? 'Qui entra il filo nero della pila.' : this.groups('w')(pn) === this.groups('w')(pn.charAt(0) + '1') ? 'Un cavetto la unisce al binario in alto, quindi la pila arriva anche qui.' : 'La pila qui non arriva finché non la unisci al binario in alto con un cavetto.'); }
      else {
        var r0 = st.probe[0] < 7 ? 2 : 7, others = [0, 1, 2, 3, 4].map(function (q) { return [r0 + q, st.probe[1]]; }).filter(function (q) { return !same(q, st.probe); }).map(holeName);
        v.title = 'Foro ' + holeName(st.probe); v.text = 'Sta sulla stessa lamella di ' + others.slice(0, 3).join(', ') + (others[3].charAt(0) === 'e' ? ' ed ' : ' e ') + others[3] + '. Le colonne vicine e quella oltre il solco non le tocca.' + (pv > 0.3 ? ' Qui adesso ci sono ' + num(pv, 1) + ' V.' : '');
      }
    } else { dg = this.diagnose(); v.title = dg.title; v.text = dg.text; v.warn = !!dg.warn; }
    if (!guide && st.guide !== 'ask' && !it && !tool) {
      act(st.xray ? 'Richiudi' : 'Guarda dentro', function () { self.setState({ xray: !st.xray, rev: st.rev + 1 }); }, { aria: st.xray ? 'Rimetti la plastica opaca' : 'Guarda le lamelle sotto la plastica' });
      act('Guida', function () { self.note = null; self.setState({ guide: 0, tool: null, sel: null, probe: null, pend: null }); }, { aria: 'Impara a usare la breadboard passo passo' });
      if (n) act('Svuota', function () { self.old = JSON.parse(JSON.stringify(items)); Object.keys(items).forEach(function (q) { self.drop(q); }); self.changed({ sel: null, probe: null }); }, { right: true, aria: 'Togli tutti i pezzi dalla basetta' });
      else if (this.old) act('Rimetti', function () { var o = self.old, q; self.old = null; for (q in o) if (sound(o[q]) && self.fitsIn(self.size)) items[q] = o[q]; self.changed({}); }, { right: true, aria: 'Rimetti i pezzi com’erano prima di svuotare' });
    }
    BL.undoVals(v, this);
    v.plain = !guide && st.guide !== 'ask';            // durante la guida gli strumenti lasciano il posto alle spiegazioni
    v.titleColor = v.warn ? '#FF9B85' : '#F4F2EC';
    v.acts = acts;
    v.tools = TOOLS.map(function (t) {
      var on = st.tool === t.t;
      return { pressed: String(on), pick: function () { self.note = null; self.setState({ tool: on ? null : t.t, sel: null, pend: null, hover: null, probe: null }); },
        bg: on ? ON : OFF, sh: on ? SHON : SHOFF, led: on ? '#FFC918' : '#4A4F57', glow: on ? '0 0 6px #FFC918' : 'none', fg: on ? '#FFC918' : '#F4F2EC' };
    });
    this.__sel = sel;
    return v;
  }
  afterDraw(host) {
    var self = this, st = this.state, k = st.rev + '|' + (this.__sel || '') + '|' + this.size + '|' + (this.xr ? 1 : 0);
    this.__host = host; BL.keys(this);
    if (!window.LOV3D) { no3d(host); return; }
    if (this.__drawn !== k || !this.__ok) {
      this.__ok = LOV3D.show(host.querySelector('.stage3d'), drawing({ B: this.B, sel: this.__sel, xray: this.xr }), null, { top: 84, bottom: 30, planeZ: 0, polMin: 4,
        onTap: function (tag, pt) { self.tap(tag, pt); }, onGrab: function (tag, pt) { return self.grab(pt); }, onDrag: function (g, pt) { self.drag(g, pt); }, onDrop: function (g, pt) { self.leave(g, pt); } });
      this.__drawn = k;
      if (!this.__ok) { no3d(host); return; }
    }
    this.paint(performance.now());
    LOV3D.sync();
  }
}
LOV.logic['breadboard'] = Component;
LOV.bread = { holeName: holeName, netOf: netOf, legs: legs, hx: hx, hy: hy, COLS: COLS };
})();
