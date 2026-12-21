/* LearnOnVolt: il banco libero. Un ripiano vuoto con una griglia di punti: scegli un pezzo e tocchi il banco
   tra due punti per appoggiarlo. Il circuito è risolto dal motore del banco di prova (Bench); la bobina col
   magnete è una sorgente che dà tensione solo mentre il magnete cade (Magnete). */
(function () {
'use strict';
var NX = 5, NY = 4, S = 20, X0 = 13, Y0 = 12, W = 2 * X0 + (NX - 1) * S, D = 2 * Y0 + (NY - 1) * S;
var SAVE = 'learnonvolt-banco-v1';
var DARK = '#39424F', RED = '#D93A2B', BRASS = '#C9A227', STEEL = '#C9CED6';
var TOOLS = @@TOOLS@@;
var NAME = { W: 'Filo', BAT: 'Pila', GEN: 'Bobina col magnete', LAMP: 'Lampadina', SW: 'Interruttore', R: 'Resistenza', LED: 'LED' };
var RVAL = [220, 470, 1000], BVAL = [4.5, 9], NVAL = [500, 1500, 3000], BAND = { 220: ['#D93A2B', '#D93A2B', '#8B5A2B'], 470: ['#E6C619', '#7B4BB7', '#8B5A2B'], 1000: ['#8B5A2B', '#20262E', '#D93A2B'] };

function ends(k) { var q = k.split(','), x = +q[1], y = +q[2]; return q[0] === 'h' ? [[x, y], [x + 1, y]] : [[x, y], [x, y + 1]]; }
function pos(n, z) { return [X0 + n[0] * S, Y0 + n[1] * S, z]; }
var UNIT = 225, ZC = 16, TUBE = 47;                      // unità di disegno per metro, quota del centro della bobina, cima del tubo
function zOf(x) { return ZC + x * UNIT; }                // la quota a cui disegnare il magnete che sta a x metri dal centro della bobina
function mid(k) { var e = ends(k); return [X0 + (e[0][0] + e[1][0]) / 2 * S, Y0 + (e[0][1] + e[1][1]) / 2 * S]; }
function turns(it) { return NVAL.indexOf(it.v) >= 0 ? it.v : 1500; }
function nearest(pt) {                                   // il lato della griglia più vicino a un punto del ripiano
  if (!pt) return null;
  var gx = (pt.x - X0) / S, gy = (pt.y - Y0) / S, best = null, d;
  var ry = Math.round(gy), fx = Math.floor(gx);
  if (ry >= 0 && ry < NY && fx >= 0 && fx < NX - 1) { d = Math.abs(gy - ry); if (d < 0.42) best = { k: 'h,' + fx + ',' + ry, d: d }; }
  var rx = Math.round(gx), fy = Math.floor(gy);
  if (rx >= 0 && rx < NX && fy >= 0 && fy < NY - 1) { d = Math.abs(gx - rx); if (d < 0.42 && (!best || d < best.d)) best = { k: 'v,' + rx + ',' + fy, d: d }; }
  return best ? best.k : null;
}

// ------------------------------------------------------------------ il disegno del banco come elenco di solidi
function drawing(B, sel) {
  var ops = [], k, it;
  function add(o, tag) { if (tag) o.tag = tag; ops.push(o); }
  add({ t: 'floor', kind: 'mat', z: -5 });
  add({ t: 'shadow', pts: [[0, 0, -5], [W, 0, -5], [W, D, -5], [0, D, -5]], op: 0.2, grow: 3, col: '#02140E' });
  add({ t: 'box', p: [0, 0, -5], s: [W, D, 5], c: '#FFFFFF' });
  add({ t: 'poly', pts: [[3, 3, 0], [W - 3, 3, 0], [W - 3, D - 3, 0], [3, D - 3, 0]], fill: '#F4F6F9', stroke: '#D9DFE7', sw: 0.3 });
  var x, y;
  for (y = 0; y < NY; y++) for (x = 0; x < NX; x++) {
    if (x < NX - 1) add({ t: 'line', pts: [pos([x, y], 0.05), pos([x + 1, y], 0.05)], col: '#C9D2DC', w: 0.2, dash: [1.2, 1.6] });
    if (y < NY - 1) add({ t: 'line', pts: [pos([x, y], 0.05), pos([x, y + 1], 0.05)], col: '#C9D2DC', w: 0.2, dash: [1.2, 1.6] });
    add({ t: 'disc', c: pos([x, y], 0), r: 1.7, fill: '#AEB8C4' });
    add({ t: 'disc', c: pos([x, y], 0), r: 0.8, fill: '#5B6675' });
  }
  var V = B.net ? B.net.V : null, vmin = 0, i, tall = false;
  if (V && V.length) { vmin = Infinity; for (i = 0; i < V.length; i++) vmin = Math.min(vmin, V[i]); }
  function volt(n) { if (!V) return 0; var ix = B.net.nodes.get(n[0] + ',' + n[1]); return ix == null ? 0 : V[ix] - vmin; }
  for (k in B.items) {
    it = B.items[k];
    var e = ends(k), a = e[0], b = e[1], hor = k.charAt(0) === 'h', st = B.st[it.id] || { i: 0, p: 0 };
    var A = pos(a, 1.2), Bp = pos(b, 1.2), ax = hor ? 0 : 1;
    var at = function (t, z) { var p = [A[0] + (Bp[0] - A[0]) * t, A[1] + (Bp[1] - A[1]) * t, z]; return p; };
    var box = function (t0, t1, half, z0, h, c, extra) {   // un blocco lungo il lato, da t0 a t1
      var p0 = at(t0, z0), p1 = at(t1, z0), o = { t: 'box', p: hor ? [p0[0], p0[1] - half, z0] : [p0[0] - half, p0[1], z0], s: hor ? [p1[0] - p0[0], 2 * half, h] : [2 * half, p1[1] - p0[1], h], c: c };
      for (var q in (extra || {})) o[q] = extra[q];
      add(o, k);
    };
    if (sel === k) add({ t: 'poly', pts: hor ? [[A[0] - 2, A[1] - 5, 0], [Bp[0] + 2, A[1] - 5, 0], [Bp[0] + 2, A[1] + 5, 0], [A[0] - 2, A[1] + 5, 0]] : [[A[0] - 5, A[1] - 2, 0], [A[0] + 5, A[1] - 2, 0], [A[0] + 5, Bp[1] + 2, 0], [A[0] - 5, Bp[1] + 2, 0]], fill: '#FFC918', fo: 0.5 });
    var live = Math.max(volt(a), volt(b)) > 0.3;
    var lead = function (t0, t1) { if (live && Math.min(volt(a), volt(b)) > 0.3) add({ t: 'halo', pts: [at(t0, 1.2), at(t1, 1.2)], col: '#FF7A1A', w: 1.5 }); add({ t: 'cable', pts: [at(t0, 1.2), at(t1, 1.2)], col: DARK, w: 1.5 }, k); };
    var half = function (t0, t1, n) { if (volt(n) > 0.3) add({ t: 'halo', pts: [at(t0, 1.2), at(t1, 1.2)], col: '#FF7A1A', w: 1.5 }); add({ t: 'cable', pts: [at(t0, 1.2), at(t1, 1.2)], col: DARK, w: 1.5 }, k); };
    switch (it.t) {
      case 'W': lead(0, 1); break;
      case 'BAT':
        half(0, 0.2, a); half(0.8, 1, b);
        box(0.2, 0.8, 3.6, 0, 7, '#2B323C');
        if (it.dir > 0) box(0.66, 0.8, 3.65, 0, 7.05, '#F08A3C'); else box(0.2, 0.34, 3.65, 0, 7.05, '#F08A3C');
        var plusFirst = hor ? it.dir > 0 : it.dir < 0;      // sui lati orizzontali la scritta corre da b verso a
        add({ t: 'text', o: at(0.5, 7.1), u: hor ? [-1, 0, 0] : [0, 1, 0], v: hor ? [0, 1, 0] : [1, 0, 0], txt: (plusFirst ? '+  ' : '−  ') + String(it.v).replace('.', ',') + ' V' + (plusFirst ? '  −' : '  +'), size: 2.6, col: '#F4F2EC', weight: 700, anchor: 'middle' }, k);
        break;
      case 'GEN':
        tall = true;
        half(0, 0.3, a); half(0.7, 1, b);
        box(0.3, 0.7, 4.6, 0, 1.6, '#39424F');
        var cg = at(0.5, 0), nt = turns(it), rr = nt >= 3000 ? 5.5 : nt >= 1500 ? 4.8 : 4.1, j;      // più spire, avvolgimento più spesso
        add({ t: 'line', pts: [[cg[0], cg[1], 1.6], [cg[0], cg[1], TUBE]], col: '#DCE6EE', w: 6.6 }, k);          // il tubo: si vede dentro
        add({ t: 'cyl', c: [cg[0], cg[1], TUBE], r: 3.9, len: 0.9, axis: 'z', col: '#2B323C' }, k);
        add({ t: 'cyl', c: [cg[0], cg[1], ZC - 3.7], r: rr + 0.9, len: 0.7, axis: 'z', col: '#2B323C' }, k);
        add({ t: 'cyl', c: [cg[0], cg[1], ZC + 3], r: rr + 0.9, len: 0.7, axis: 'z', col: '#2B323C' }, k);
        add({ t: 'cyl', c: [cg[0], cg[1], ZC - 3], r: rr, len: 6, axis: 'z', col: '#C8752F' }, k);
        for (j = 0; j < 4; j++) add({ t: 'cyl', c: [cg[0], cg[1], ZC - 2.3 + j * 1.5], r: rr + 0.05, len: 0.3, axis: 'z', col: '#9F5A1F' }, k);
        var w0 = at(0.3, 1.5), w1 = at(0.7, 1.5), ux = hor ? 1 : 0, uy = hor ? 0 : 1;                // i due capi del filo scendono ai morsetti
        add({ t: 'cable', pts: [w0, [cg[0] - ux * rr, cg[1] - uy * rr, ZC - 3.3]], col: '#C8752F', w: 1.1 }, k);
        add({ t: 'cable', pts: [w1, [cg[0] + ux * rr, cg[1] + uy * rr, ZC + 3.3]], col: '#C8752F', w: 1.1 }, k);
        add({ t: 'g', dyn: 'M' + k, kids: [{ t: 'sph', c: [cg[0], cg[1], zOf(Magnete.TOP)], r: 2.6, col: '#DADFE5', tag: k }, { t: 'cyl', c: [cg[0], cg[1], zOf(Magnete.TOP) - 0.35], r: 2.66, len: 0.7, axis: 'z', col: '#D93A2B', tag: k }] });
        break;
      case 'LAMP':
        half(0, 0.3, a); half(0.7, 1, b);
        box(0.3, 0.7, 3.6, 0, 1.6, '#39424F');
        var c0 = at(0.5, 1.6);
        add({ t: 'cyl', c: c0, r: 2.2, len: 2.6, axis: 'z', col: BRASS }, k);
        add({ t: 'sph', c: [c0[0], c0[1], 7.6], r: 4.1, col: st.burnt ? '#4A4F57' : '#E6EAEE' }, k);
        add({ t: 'g', hole: 'L' + k, kids: [{ t: 'sph', c: [c0[0], c0[1], 7.6], r: 4.1, col: '#FFE08A', unlit: 1, tag: k }, { t: 'glow', c: [c0[0], c0[1], 7.6], r: 13, col: '#FFD45C' }] });
        break;
      case 'SW':
        half(0, 0.26, a); half(0.74, 1, b);
        box(0.22, 0.78, 3, 0, 1.2, '#39424F');
        add({ t: 'cyl', c: at(0.3, 1.2), r: 1.1, len: 2.2, axis: 'z', col: BRASS }, k);
        add({ t: 'cyl', c: at(0.7, 1.2), r: 1.1, len: 2.2, axis: 'z', col: BRASS }, k);
        add({ t: 'line', pts: [at(0.3, 3.6), it.on ? at(0.7, 3.6) : at(0.62, 8.4)], col: '#E2C068', w: 1.5 }, k);
        add({ t: 'sph', c: it.on ? at(0.7, 3.8) : at(0.62, 8.6), r: 1.5, col: RED }, k);
        break;
      case 'R':
        half(0, 0.28, a); half(0.72, 1, b);
        var cr = at(0.28, 1.6);
        add({ t: 'cyl', c: [cr[0], cr[1], 2.3], r: 2.1, len: 0.44 * S, axis: hor ? 'x' : 'y', col: '#E0C894' }, k);
        (BAND[it.v] || BAND[220]).forEach(function (col, n) { var cb = at(0.36 + n * 0.09, 2.3); add({ t: 'cyl', c: cb, r: 2.2, len: 0.9, axis: hor ? 'x' : 'y', col: col }, k); });
        break;
      case 'LED':
        half(0, 0.36, a); half(0.64, 1, b);
        var cl = at(0.5, 1.2);
        add({ t: 'cyl', c: cl, r: 2.7, len: 0.7, axis: 'z', col: st.burnt ? '#3B3F46' : '#B0281C' }, k);
        add({ t: 'cyl', c: [cl[0], cl[1], 1.9], r: 2.3, len: 2.6, axis: 'z', col: st.burnt ? '#4A4F57' : '#D93A2B' }, k);
        add({ t: 'sph', c: [cl[0], cl[1], 4.5], r: 2.3, col: st.burnt ? '#4A4F57' : '#E0453A' }, k);
        var kat = at(it.dir > 0 ? 0.64 : 0.36, 1.2);
        add({ t: 'box', p: [kat[0] - 0.8, kat[1] - 0.8, 0], s: [1.6, 1.6, 2.4], c: '#20262E' }, k);     // il catodo: da qui la corrente esce
        add({ t: 'g', hole: 'L' + k, kids: [{ t: 'sph', c: [cl[0], cl[1], 4.5], r: 2.3, col: '#FFD9D2', unlit: 1, tag: k }, { t: 'glow', c: [cl[0], cl[1], 4.5], r: 11, col: '#FF5A4D' }] });
        break;
    }
    add({ t: 'g', hole: 'F' + k, kids: [{ t: 'flow', pts: [at(0, 1.3), at(1, 1.3)] }] });              // i trattini della corrente, nei due versi
    add({ t: 'g', hole: 'G' + k, kids: [{ t: 'flow', pts: [at(1, 1.3), at(0, 1.3)] }] });
  }
  return { ops: ops, lo: [0, 0, -5], hi: [W, D, tall ? 44 : 10], center: [W / 2, D / 2, 0], ink: '#B9E86B', edge: '#081F19', anchors: {}, az: 90, pol: tall ? 54 : 38 };   // con un tubo in piedi il banco si guarda più di lato
}
// quello che cambia senza ridisegnare: luci accese e verso dei trattini
function lights(B) {
  var v = {}, k, it, st, i, flows;
  for (k in B.items) {
    it = B.items[k]; st = B.st[it.id] || {}; i = st.i || 0;
    flows = Math.abs(i) > 0.0006 && (it.t !== 'SW' || it.on);
    v['F' + k] = flows && i > 0 ? 1 : 0; v['G' + k] = flows && i < 0 ? 1 : 0;
    if (it.t === 'LAMP') { var lit = st.burnt ? 0 : Math.max(0, Math.min(1, (st.p || 0) / 0.5)); v['L' + k] = lit > 0.04 ? Math.min(1, 0.25 + lit) : 0; }
    if (it.t === 'LED') v['L' + k] = !st.burnt && Math.abs(i) > 0.001 ? 0.3 + 0.7 * Math.min(1, Math.abs(i) / 0.015) : 0;
  }
  return v;
}

// ------------------------------------------------------------------ la schermata
function load() { try { var d = JSON.parse(localStorage.getItem(SAVE)); if (d && d.items && typeof d.items === 'object') return d; } catch (e) {} return { items: {}, n: 1 }; }
function num(x, d) { return x.toFixed(d).replace('.', ','); }
var STILL = false; try { STILL = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}
class Component extends DCLogic {
  constructor(props) {
    super(props);
    var d = load(), k;
    this.B = Bench.create();
    for (k in d.items) if (Bench.keyOK(k) && NAME[d.items[k].t]) this.B.items[k] = d.items[k];
    this.n = (d.n | 0) + 1;
    this.rest = {};                                      // dove sta fermo il magnete di ogni bobina (metri dal centro); in cima se manca
    this.peak = {};                                      // l'ultima caduta di ogni bobina: picchi, durata, com'è finita
    this.flash = {};                                     // la corrente massima passata in ogni LED o lampadina durante l'ultima caduta
    this.fall = null;                                    // la caduta in corso
    this.state = { tool: null, sel: null, rev: 0, tick: 0 };
    LOV.__banco = this;                                  // per le prove
    this.solve();
  }
  solve() {
    var B = this.B, i, k;
    B.warn = {};
    for (k in B.items) if (B.items[k].t === 'GEN' && B.st[B.items[k].id]) B.st[B.items[k].id].e = 0;
    if (Object.keys(B.items).length) { Bench.prepare(B); for (i = 0; i < 110; i++) Bench.step(B, 1 / 200); } else B.net = null;
    try { localStorage.setItem(SAVE, JSON.stringify({ items: B.items, n: this.n })); } catch (e) {}
  }
  change(f) {
    var k;
    if (this.fall) { cancelAnimationFrame(this.raf); this.fall = null; }
    f(this.B.items);
    this.peak = {}; this.flash = {};
    for (k in this.rest) if (!this.B.items[k] || this.B.items[k].t !== 'GEN') delete this.rest[k];
    this.solve();
  }
  tubeAt(ray) {                                          // il tubo trasparente non ferma il tocco: lo cerco lungo il raggio
    var B = this.B, k, best = null, bt = Infinity;
    if (!ray) return null;
    for (k in B.items) {
      if (B.items[k].t !== 'GEN') continue;
      var c = mid(k), dx = ray.d[0], dy = ray.d[1], q = dx * dx + dy * dy;
      if (q < 1e-9) continue;
      var t = ((c[0] - ray.o[0]) * dx + (c[1] - ray.o[1]) * dy) / q, hx = ray.o[0] + t * dx - c[0], hy = ray.o[1] + t * dy - c[1], z = ray.o[2] + t * ray.d[2];
      if (t > 0 && hx * hx + hy * hy < 16 && z > 1 && z < TUBE + 3 && t < bt) { bt = t; best = k; }
    }
    return best;
  }
  tap(tag, pt, ray) {
    var st = this.state, B = this.B, self = this;
    var k = (tag && B.items[tag] ? tag : null) || (st.tool ? null : this.tubeAt(ray)) || nearest(pt);      // con un attrezzo in mano il tubo trasparente non copre i lati che gli stanno dietro
    if (!k) { if (st.sel) this.setState({ sel: null }); return; }
    var it = B.items[k];
    if (st.tool === 'X') { if (it) { this.change(function (m) { delete m[k]; }); this.setState({ sel: null, rev: st.rev + 1 }); } return; }
    if (st.tool && (!it || it.t !== st.tool)) {
      var t = st.tool, id = 'e' + (this.n++);
      this.change(function (m) { m[k] = t === 'R' ? { id: id, t: t, v: 470 } : t === 'BAT' ? { id: id, t: t, v: 9, dir: 1 } : t === 'GEN' ? { id: id, t: t, v: 1500, dir: 1 } : t === 'LAMP' ? { id: id, t: t, v: 9 } : t === 'LED' ? { id: id, t: t, col: 'rosso', dir: 1 } : t === 'SW' ? { id: id, t: t, on: true } : { id: id, t: t }; });
      this.setState({ sel: t === 'W' ? null : k, rev: st.rev + 1 });
      return;
    }
    if (!it) { if (st.sel) this.setState({ sel: null }); return; }
    if (it.t === 'SW') { this.change(function (m) { m[k].on = !m[k].on; }); this.setState({ sel: k, rev: st.rev + 1 }); return; }
    if (it.t === 'GEN' && st.sel === k) { this.drop(k); return; }
    this.setState({ sel: st.sel === k ? null : k });
  }
  // ---------------------------------------------------------------- la caduta del magnete, al rallentatore
  drop(k) {
    var self = this, B = this.B, it = B.items[k];
    if (!it || it.t !== 'GEN') return;
    if (this.fall) { cancelAnimationFrame(this.raf); this.fall = null; this.solve(); }
    if (!B.net) Bench.prepare(B);
    var f = this.fall = { k: k, s: Magnete.start(), n: turns(it), pv: 0, pi: 0, acc: 0, last: 0, shown: 0 }, H = 1 / 8000, gs = B.st[it.id];
    delete this.rest[k]; delete this.peak[k]; this.flash = {};
    function run(budget) {                               // fa avanzare caduta e circuito insieme, a passi di 1/8000 di secondo
      var guard = 0, id, q, x;
      f.acc += budget;
      while (f.acc >= H && !f.s.end && guard++ < 20000) {
        gs.e = Magnete.emf(f.s, f.n);
        Bench.step(B, H);
        Magnete.push(f.s, f.n, it.dir * gs.i, H);
        f.acc -= H;
        if (f.s.v > 0.05) f.bounce = true;               // risale: una corrente continua nella bobina lo sta respingendo
        if (Math.abs(gs.v) > f.pv) f.pv = Math.abs(gs.v);
        if (Math.abs(gs.i) > f.pi) f.pi = Math.abs(gs.i);
        for (q in B.items) { x = B.items[q]; if (x.t === 'LED' || x.t === 'LAMP') { id = x.id; if (Math.abs(B.st[id].i) > (self.flash[id] || 0)) self.flash[id] = Math.abs(B.st[id].i); } }
      }
    }
    function settle() {                                  // il magnete balla sospeso: lo porto alla quiete senza mostrarlo
      var guard = 0;
      while (!f.s.end && guard++ < 8000) { gs.e = Magnete.emf(f.s, f.n); Bench.step(B, 2 * H); Magnete.push(f.s, f.n, it.dir * gs.i, 2 * H, 0.4); }
      if (!f.s.end) f.s.end = 'sospeso';
    }
    function done() {
      var burnt = !!(B.warn && B.warn.burnt);
      self.rest[k] = f.s.x; self.peak[k] = { v: f.pv, i: f.pi, t: f.s.t, end: f.s.end, x: f.s.x, dc: f.dc };
      self.fall = null; gs.e = 0; self.solve();
      self.setState({ tick: self.state.tick + 1, rev: self.state.rev + (burnt ? 1 : 0) });
    }
    f.dc = Math.abs(gs.i || 0);                          // la corrente che una pila fa già girare nella bobina
    if (STILL) { while (!f.s.end && !f.bounce) run(0.05); settle(); done(); return; }      // chi ha chiesto meno movimento vede subito il risultato
    function frame(now) {
      if (self.fall !== f) return;
      if (!self.__host || !self.__host.isConnected) { self.fall = null; return; }
      if (window.__lovNow != null) now = window.__lovNow;                       // per filmare la caduta un fotogramma alla volta
      var dt = f.last ? Math.max(0, Math.min(34, now - f.last)) : 16; f.last = now;
      run(dt / 1000 * (f.bounce ? 1 / 7 : Magnete.pace(f.s.x)));
      if (f.bounce && !f.b0) f.b0 = now;
      if (f.b0 && now - f.b0 > 2400) settle();           // dopo qualche rimbalzo basta: si ferma dov'è l'equilibrio
      if (f.s.end) { done(); return; }
      self.paint();
      if (now - f.shown > 90) { f.shown = now; self.setState({ tick: self.state.tick + 1 }); }
      self.raf = requestAnimationFrame(frame);
    }
    this.setState({ sel: k, tick: this.state.tick + 1 });
    this.raf = requestAnimationFrame(frame);
  }
  paint() {                                              // luci, trattini e magneti: quello che si muove senza ridisegnare
    var B = this.B, k, x;
    if (!window.LOV3D || !this.__ok) return;
    var L = lights(B), g = this.glow || (this.glow = {});
    if (this.fall) { for (k in L) if (k.charAt(0) === 'L') { g[k] = Math.max(L[k], (g[k] || 0) * 0.9); L[k] = g[k] > 0.03 ? g[k] : 0; } }   // il lampo dura un attimo di più, come nell'occhio
    else this.glow = {};
    LOV3D.set(L);
    for (k in B.items) if (B.items[k].t === 'GEN') { x = this.fall && this.fall.k === k ? this.fall.s.x : (this.rest[k] == null ? Magnete.TOP : this.rest[k]); LOV3D.move('M' + k, 0, 0, (x - Magnete.TOP) * UNIT); }
  }
  renderVals() {
    var st = this.state, B = this.B, self = this, v = {}, sel = st.sel && B.items[st.sel] ? st.sel : null, it = sel ? B.items[sel] : null, s = it ? (B.st[it.id] || {}) : null;
    var n = Object.keys(B.items).length, k, bat = null, gen = null, burnt = null, fall = this.fall;
    for (k in B.items) { if (B.items[k].t === 'BAT' && !bat) bat = B.items[k]; if (B.items[k].t === 'GEN' && !gen) gen = k; if ((B.st[B.items[k].id] || {}).burnt && !burnt) burnt = B.items[k]; }
    var SEG = { '0': 'abcdef', '1': 'bc', '2': 'abdeg', '3': 'abcdg', '4': 'bcfg', '5': 'acdfg', '6': 'acdefg', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg' };
    var lcd = function (txt) { var out = [], q, ch, d, on; for (q = 0; q < txt.length; q++) { ch = txt.charAt(q); if (ch === '.') { if (out.length) out[out.length - 1].p = 1; continue; } on = SEG[ch] || ''; d = { p: 0.08 }; 'abcdefg'.split('').forEach(function (g) { d[g] = on.indexOf(g) >= 0 ? 1 : 0.08; }); out.push(d); } return out; };
    var coil = function (q) {                            // quello che segnano gli strumenti per una bobina: dal vivo se sta cadendo, altrimenti i picchi dell'ultima caduta
      var g = B.st[B.items[q].id] || {}, pk = self.peak[q];
      return fall && fall.k === q ? [Math.abs(g.v || 0), Math.abs(g.i || 0) * 1000] : pk ? [pk.v, pk.i * 1000] : [Math.abs(g.v || 0), Math.abs(g.i || 0) * 1000];
    };
    var volts, ma, rd;
    if (it && it.t === 'GEN') { rd = coil(sel); volts = rd[0]; ma = rd[1]; }
    else if (it) { volts = Math.abs(it.t === 'BAT' ? it.v - Math.abs(s.i || 0) * Bench.rint(it) : (s.v || 0)); ma = Math.abs(s.i || 0) * 1000; }
    else if (bat) { volts = bat.v; ma = Math.abs((B.st[bat.id] || {}).i || 0) * 1000; }
    else if (gen) { rd = coil(gen); volts = rd[0]; ma = rd[1]; }
    else { volts = 0; ma = 0; }
    var vt = (Math.min(99.9, volts)).toFixed(1), at = String(Math.min(999, Math.round(ma)));
    v.vDigits = lcd((vt.length < 4 ? ' ' : '') + vt); v.aDigits = lcd(('   ' + at).slice(-3));
    v.vAria = 'Tensione: ' + vt.replace('.', ',') + ' volt'; v.aAria = 'Corrente: ' + at + ' milliampere';
    v.count = n === 1 ? '1 pezzo' : n + ' pezzi';
    v.tools = TOOLS.map(function (t) { var on = st.tool === t.t; return { name: t.name, pressed: String(on), pick: function () { self.setState({ tool: on ? null : t.t, sel: null }); },
      bg: on ? 'linear-gradient(180deg,#1B1D22,#24272D)' : 'linear-gradient(180deg,#30343B,#23262C)', sh: on ? 'inset 0 2px 3px rgba(0,0,0,.65)' : 'inset 0 1px 0 rgba(255,255,255,.1),0 2px 0 rgba(0,0,0,.55)',
      led: on ? '#FFC918' : '#4A4F57', glow: on ? '0 0 6px #FFC918' : 'none', fg: on ? '#FFC918' : '#F4F2EC' }; });
    var tool = st.tool ? TOOLS.filter(function (t) { return t.t === st.tool; })[0] : null;
    v.hasSeg = false; v.hasFlip = false; v.hasDrop = false; v.hasTurns = false; v.hasDel = !!it; v.hasClear = !it && n > 0; v.warn = false;
    if (B.warn && B.warn.short) { v.title = 'Cortocircuito'; v.text = 'La corrente va dal + al − senza incontrare niente che la freni. Metti un carico sul percorso oppure togli un filo.'; v.warn = true; }
    else if (it) {
      var mA = Math.round(Math.abs(s.i || 0) * 1000), vv = Math.abs(s.v || 0).toFixed(1).replace('.', ','), fl = Math.round((this.flash[it.id] || 0) * 1000);
      v.title = NAME[it.t];
      if (it.t === 'BAT') { v.text = mA ? 'Spinge ' + mA + ' mA nel circuito, dal polo + verso il −.' : 'Tiene ' + String(it.v).replace('.', ',') + ' volt tra i poli, ma il percorso non è chiuso: niente corrente.'; v.hasSeg = true; v.segs = BVAL.map(function (x) { return { label: String(x).replace('.', ',') + ' V', val: x }; }); v.hasFlip = true; }
      else if (it.t === 'GEN') {
        var pk = this.peak[sel], falling = !!(fall && fall.k === sel), late = pk ? (pk.t - Magnete.FREE) * 1000 : 0;
        if (falling) v.text = 'Al rallentatore. Mentre il magnete attraversa le spire il suo campo cambia, e questo spinge la corrente nel filo.';
        else if (pk && pk.end === 'sospeso') v.text = 'Il magnete non arriva in fondo: la corrente che la pila fa girare nella bobina lo ' + (pk.x > Magnete.LEN / 2 ? 'respinge e lo tiene sospeso.' : 'trattiene tra le spire.');
        else if (pk && pk.dc > 0.001) v.text = 'Con la pila la bobina fa anche da elettrocalamita. Stavolta il magnete passa e arriva ' + (late >= 1 ? Math.round(late) + ' millesimi di secondo dopo' : late <= -1 ? Math.round(-late) + ' millesimi di secondo prima di' : 'insieme a') + ' una caduta libera.';
        else if (pk && pk.v < 0.3 && pk.i > 0.003) v.text = 'I due capi sono uniti da un filo: ' + Math.round(pk.i * 1000) + ' mA girano solo nella bobina e frenano il magnete, che arriva ' + (late >= 1 ? Math.round(late) + ' millesimi di secondo dopo' : 'un soffio più tardi di') + ' una caduta libera.';
        else if (pk && pk.i < 0.0005) v.text = 'Picco di ' + num(pk.v, 1) + ' V, ma il percorso è aperto: niente corrente, e il magnete cade libero in ' + num(pk.t, 2) + ' s.';
        else if (pk) v.text = 'Picco di ' + num(pk.v, 1) + ' V e ' + Math.round(pk.i * 1000) + ' mA. La corrente frena il magnete: arriva ' + (late >= 1 ? Math.round(late) + ' millesimi di secondo dopo' : 'un soffio più tardi di') + ' una caduta libera.';
        else v.text = 'Un magnete in cima a un tubo avvolto da ' + turns(it) + ' spire di rame. Lascialo cadere: mentre attraversa le spire spinge la corrente nel circuito.';
        v.hasDrop = true; v.dropLabel = falling ? 'Sta cadendo' : pk ? 'Di nuovo' : 'Lascia cadere'; v.hasTurns = true; v.turns = turns(it) + ' spire'; v.hasFlip = true;
      }
      else if (it.t === 'R') { v.text = mA ? 'Frena la corrente: ne passano ' + mA + ' mA e ai suoi capi cadono ' + vv + ' V.' : 'Frena la corrente. Per ora non ne passa.'; v.hasSeg = true; v.segs = RVAL.map(function (x) { return { label: x >= 1000 ? '1 kΩ' : x + ' Ω', val: x }; }); }
      else if (it.t === 'LAMP') v.text = s.burnt ? 'Bruciata: troppa potenza. Toglila e rimettila, ma con meno tensione.' : mA ? 'Passano ' + mA + ' mA: ' + (s.p > 0.35 ? 'luce piena.' : s.p > 0.08 ? 'luce debole.' : 'troppo pochi per fare luce.') : fl ? 'Ha fatto un lampo: ' + fl + ' mA mentre il magnete attraversava la bobina.' : 'Spenta: di qui non passa corrente.';
      else if (it.t === 'LED') { v.text = s.burnt ? 'Bruciato: senza una resistenza in serie passa troppa corrente. Toglilo e riprova.' : mA ? 'Acceso con ' + mA + ' mA. Oltre i 20 si rovina: serve sempre una resistenza in serie.' : fl ? 'Ha fatto un lampo da ' + fl + ' mA. Si accende solo in metà dell’impulso: la corrente lo attraversa in un verso solo.' : gen && !bat ? 'Spento. Con la bobina fa solo un lampo, mentre il magnete attraversa le spire: tocca la bobina e lascialo cadere.' : 'Spento. La corrente lo attraversa in un verso solo: prova a girarlo.'; v.hasFlip = true; }
      else if (it.t === 'SW') v.text = it.on ? 'Chiuso: la corrente passa. Toccalo sul banco per aprirlo.' : 'Aperto: il percorso è interrotto. Toccalo sul banco per chiuderlo.';
      else v.text = 'Un filo collega due punti senza frenare la corrente.';
      if (v.hasSeg) v.segs = v.segs.map(function (o) { var on = it.v === o.val; return { label: o.label, pressed: String(on), pick: function () { self.change(function (m) { m[sel].v = o.val; }); self.setState({ rev: st.rev + 1 }); },
        bg: on ? 'linear-gradient(180deg,#1B1D22,#24272D)' : 'linear-gradient(180deg,#30343B,#23262C)', sh: on ? 'inset 0 2px 3px rgba(0,0,0,.65)' : 'inset 0 1px 0 rgba(255,255,255,.1),0 2px 0 rgba(0,0,0,.55)', led: on ? '#FFC918' : '#4A4F57', glow: on ? '0 0 6px #FFC918' : 'none' }; });
    }
    else if (burnt) { v.title = burnt.t === 'LED' ? 'Un LED si è bruciato' : 'Una lampadina si è bruciata'; v.text = 'Toccalo per capire perché, poi toglilo con la gomma.'; v.warn = true; }
    else if (tool) { v.title = tool.name; v.text = tool.t === 'X' ? 'Tocca un pezzo sul banco per toglierlo.' : tool.t === 'GEN' ? 'Tocca il banco tra due punti vicini per appoggiarla lì. Da sola non basta: chiudi un anello con un LED o una lampadina.' : 'Tocca il banco tra due punti vicini per appoggiarlo lì.'; }
    else if (!n) { v.title = 'Un banco vuoto'; v.text = 'Scegli un pezzo qui sotto e tocca il banco tra due punti. Per far scorrere la corrente il percorso deve chiudersi ad anello.'; }
    else if (fall) { v.title = 'Il magnete cade'; v.text = 'Al rallentatore. La corrente scorre solo mentre il magnete attraversa le spire.'; }
    else if (gen && !bat) { v.title = 'Il tuo circuito'; v.text = 'Tocca la bobina e lascia cadere il magnete: la corrente scorre solo mentre attraversa le spire. Trascina per girare il banco.'; }
    else { v.title = 'Il tuo circuito'; v.text = ma > 0.5 ? 'L’anello è chiuso: scorrono ' + Math.round(ma) + ' mA. Tocca un pezzo per misurarlo o cambiarlo.' : 'La corrente non scorre: il percorso dal + al − non è ancora chiuso. Trascina per girare il banco.'; }
    v.titleColor = v.warn ? '#FF9B85' : '#F4F2EC';
    v.flip = function () { self.change(function (m) { m[sel].dir = -m[sel].dir; }); self.setState({ rev: st.rev + 1 }); };
    v.del = function () { self.change(function (m) { delete m[sel]; }); self.setState({ sel: null, rev: st.rev + 1 }); };
    v.clear = function () { self.change(function (m) { for (var q in m) delete m[q]; }); self.B.st = {}; self.B.warn = {}; self.rest = {}; self.setState({ sel: null, tool: null, rev: st.rev + 1 }); };
    v.drop = function () { self.drop(sel); };
    v.nextTurns = function () { self.change(function (m) { m[sel].v = NVAL[(NVAL.indexOf(turns(m[sel])) + 1) % NVAL.length]; }); self.setState({ rev: st.rev + 1 }); };
    v.hasRow = v.hasSeg || v.hasFlip || v.hasDel || v.hasClear;
    this.__sel = sel;
    return v;
  }
  afterDraw(host) {
    var self = this, st = this.state, key = st.rev + '|' + (this.__sel || '');
    this.__host = host;
    if (!window.LOV3D) { no3d(host); return; }
    if (this.__drawn !== key || !this.__ok) {
      this.__ok = LOV3D.show(host.querySelector('.stage3d'), drawing(this.B, this.__sel), null, { top: 84, bottom: 30, planeZ: 0, onTap: function (tag, pt, ray) { self.tap(tag, pt, ray); } });
      this.__drawn = key;
      if (!this.__ok) { no3d(host); return; }
    }
    this.paint();
    LOV3D.focus(null); LOV3D.sync();
  }
}
LOV.logic['banco'] = Component;
})();
