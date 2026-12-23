/* LearnOnVolt: il banco libero. Un ripiano con una griglia di punti: scegli un pezzo dal pannello che scorre e tocchi
   il banco tra due punti per appoggiarlo. Il circuito vive nel tempo: il motore del banco di prova (Bench) fa un passo dopo l'altro, così un
   condensatore si carica piano, la corrente alternata va e viene, un LED senza resistenza brilla troppo e poi si brucia.
   La bobina col magnete è una sorgente che dà tensione solo mentre il magnete cade (Magnete). */
(function () {
'use strict';
var S = 20, X0 = 13, Y0 = 12, NX = 5, NY = 4, W = 0, D = 0;
var SIZES = [[5, 4], [7, 5], [9, 7], [12, 9]];           // le grandezze del banco, in punti
function setSize(i) { NX = SIZES[i][0]; NY = SIZES[i][1]; W = 2 * X0 + (NX - 1) * S; D = 2 * Y0 + (NY - 1) * S; }
setSize(0);
var SAVE = 'learnonvolt-banco-v1';
var DARK = '#39424F', RED = '#D93A2B', BRASS = '#C9A227', STEEL = '#C9CED6';
var TOOLS = @@TOOLS@@, INFO = @@INFO@@;
var NAME = { X2: '' }; TOOLS.forEach(function (t) { NAME[t.t] = t.name; });
var VALS = { R: [100, 220, 470, 1000, 10000], BAT: [1.5, 4.5, 9], GEN: [500, 1500, 3000], C: [100, 1000, 4700], POT: [0, 250, 500, 750, 1000], AC: [3, 6, 9], LAMP: [4.5, 9] };
var LCOL = ['rosso', 'verde', 'blu'], SUNS = ['Al sole', 'Con le nuvole', 'Al buio'];
var LHEX = { rosso: ['#D93A2B', '#E0453A', '#FFD9D2', '#FF5A4D', '#B0281C'], verde: ['#2FA84F', '#3CC463', '#E2FFE9', '#5CF08F', '#1F7A38'], blu: ['#2F6FE0', '#4D8BFF', '#E0EAFF', '#7FB0FF', '#1F4FA8'] };   // corpo, cupola, accesa, alone, base
var BAND = { 100: ['#8B5A2B', '#20262E', '#8B5A2B'], 220: ['#D93A2B', '#D93A2B', '#8B5A2B'], 470: ['#E6C619', '#7B4BB7', '#8B5A2B'], 1000: ['#8B5A2B', '#20262E', '#D93A2B'], 10000: ['#8B5A2B', '#20262E', '#F08A3C'] };
function num(x, d) { return x.toFixed(d).replace('.', ','); }
function under(x, lim) { var m = x * 1000; return m < lim && Math.round(m) >= lim ? num(Math.floor(m * 10) / 10, 1) : String(Math.round(m)); }      // milliampere sotto una soglia: 19,9 non diventa 20, se no «ne arrivano 20 e ne servono 20» non si capisce
function fmt(t, v) { return t === 'R' || t === 'POT' ? (v >= 1000 ? num(v / 1000, 0) + ' kΩ' : v + ' Ω') : t === 'GEN' ? v + ' spire' : t === 'C' ? v + ' µF' : String(v).replace('.', ',') + ' V'; }
function make(t, id) {
  switch (t) {
    case 'R': return { id: id, t: t, v: 470 }; case 'BAT': return { id: id, t: t, v: 9, dir: 1 }; case 'GEN': return { id: id, t: t, v: 1500, dir: 1 };
    case 'LAMP': return { id: id, t: t, v: 9 }; case 'LED': return { id: id, t: t, col: 'rosso', dir: 1 }; case 'SW': return { id: id, t: t, on: true };
    case 'PB': return { id: id, t: t, on: false }; case 'POT': return { id: id, t: t, v: 500 }; case 'C': return { id: id, t: t, v: 1000 };
    case 'D': case 'BUZ': case 'Q': case 'V': case 'A': return { id: id, t: t, dir: 1 }; case 'DV': return { id: id, t: t, pos: 1 }; case 'LDR': return { id: id, t: t, dark: false }; case 'AC': return { id: id, t: t, v: 6, f: 1, dir: 1 };
    case 'SOL': return { id: id, t: t, sun: 0, dir: 1 }; case 'NTC': return { id: id, t: t, hot: false }; case 'RL': return { id: id, t: t, nc: false };
    default: return { id: id, t: t };
  }
}

function ends(k) { var q = k.split(','), x = +q[1], y = +q[2]; return q[0] === 'h' ? [[x, y], [x + 1, y]] : [[x, y], [x, y + 1]]; }
// i pezzi a tre piedini (deviatore, transistor) occupano un lato e quello dopo; il relè, con quattro piedini, ne occupa tre.
// Sui lati in più sta un segnaposto X2 che rimanda al primo.
function next(k) { var q = k.split(','); return q[0] === 'h' ? 'h,' + (+q[1] + 1) + ',' + q[2] : 'v,' + q[1] + ',' + (+q[2] + 1); }
function prev(k) { var q = k.split(','); return q[0] === 'h' ? (+q[1] > 0 ? 'h,' + (+q[1] - 1) + ',' + q[2] : null) : (+q[2] > 0 ? 'v,' + q[1] + ',' + (+q[2] - 1) : null); }
function span(it) { return !it ? 1 : it.t === 'RL' ? 3 : it.t === 'DV' || it.t === 'Q' ? 2 : 1; }      // quanti lati occupa
function wide(it) { return span(it) > 1; }
function nextN(k, n) { while (k && n-- > 0) k = next(k); return k; }
function prevN(k, n) { while (k && n-- > 0) k = prev(k); return k; }
function part(m, k) { var of = m[k].of, o = m[of], j; if (!o || !wide(o)) return false; for (j = 1; j < span(o); j++) if (nextN(of, j) === k) return true; return false; }      // il segnaposto k appartiene davvero a un pezzo lungo?
function hold(id, j) { return id + (j === 1 ? 'x' : 'y'); }
function wipe(m, k) { var it = m[k], j; if (!it) return; if (it.t === 'X2') { k = it.of; it = m[k]; if (!it) return; } for (j = span(it) - 1; j > 0; j--) delete m[nextN(k, j)]; delete m[k]; }
function repair(m) {                                     // dopo un caricamento: ogni pezzo lungo ha i suoi segnaposto, e nessun segnaposto resta orfano
  var k, j, q, good;
  for (k in m) if (m[k].t === 'X2' && !part(m, k)) delete m[k];
  for (k in m) if (wide(m[k])) {
    good = true;
    for (j = 1; j < span(m[k]); j++) { q = nextN(k, j); if (!Bench.keyOK(q) || (m[q] && m[q].t !== 'X2')) good = false; }
    if (good) for (j = 1; j < span(m[k]); j++) m[nextN(k, j)] = { id: hold(m[k].id, j), t: 'X2', of: k }; else delete m[k];
  }
  for (k in m) if (m[k].t === 'X2' && !part(m, k)) delete m[k];
}
// quello che segna uno strumento: i volt tra i puntali o la corrente che lo attraversa, col segno visto dal puntale rosso
function reading(it, st) {
  var x = (it.t === 'V' ? (st.v || 0) : (st.i || 0)) * (it.dir || 1), a = Math.abs(x), sg = x < 0 ? '−' : '';
  if (it.t === 'V') return a < 0.005 ? '0,00 V' : sg + num(a, a < 9.995 ? 2 : 1) + ' V';
  if (a < 5e-5) return '0 mA';
  if (a < 0.00995) return sg + num(a * 1000, 1) + ' mA';
  if (a < 0.9995) return sg + Math.round(a * 1000) + ' mA';
  return sg + num(a, 2) + ' A';
}
function fits(k, i) { var e = ends(k)[1]; return e[0] < SIZES[i][0] && e[1] < SIZES[i][1]; }
function pos(n, z) { return [X0 + n[0] * S, Y0 + n[1] * S, z]; }
var EMX = 7.4, EMZ = 10.3;                               // la sferetta dell'elettrocalamita: quanto sta di lato a riposo, e quanto sale quando viene attratta
function shut(B, k) { var it = B.items[k]; return !!it && (!!(B.st[it.id] || {}).on) !== !!it.nc; }      // il contatto di un relè è chiuso?
var UNIT = 225, ZC = 16, TUBE = 47;                      // unità di disegno per metro, quota del centro della bobina, cima del tubo
function zOf(x) { return ZC + x * UNIT; }                // la quota a cui disegnare il magnete che sta a x metri dal centro della bobina
function mid(k) { var e = ends(k); return [X0 + (e[0][0] + e[1][0]) / 2 * S, Y0 + (e[0][1] + e[1][1]) / 2 * S]; }
function turns(it) { return VALS.GEN.indexOf(it.v) >= 0 ? it.v : 1500; }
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
  add({ t: 'poly', pts: [[3, 3, 0], [W - 3, 3, 0], [W - 3, D - 3, 0], [3, D - 3, 0]], fill: '#F4F6F9', stroke: '#D9DFE7', sw: 0.3, up: 0.02 });
  var x, y;
  for (y = 0; y < NY; y++) for (x = 0; x < NX; x++) {
    if (x < NX - 1) add({ t: 'line', pts: [pos([x, y], 0.05), pos([x + 1, y], 0.05)], col: '#C9D2DC', w: 0.2, dash: [1.2, 1.6] });
    if (y < NY - 1) add({ t: 'line', pts: [pos([x, y], 0.05), pos([x, y + 1], 0.05)], col: '#C9D2DC', w: 0.2, dash: [1.2, 1.6] });
    add({ t: 'disc', c: pos([x, y], 0), r: 1.7, fill: '#AEB8C4', up: 0.07 });      // quote fisse: lasciate al caso, ogni tanto un punto finiva sotto il ripiano
    add({ t: 'disc', c: pos([x, y], 0), r: 0.8, fill: '#5B6675', up: 0.12 });
  }
  var V = B.net ? B.net.V : null, i, tall = false, isl = {}, low = {}, fed = {};
  // la tensione si misura dentro ogni isola di pezzi collegati, a partire dal suo punto più basso; senza una pila, niente alone
  function root(q) { while (isl[q] !== q) { isl[q] = isl[isl[q]]; q = isl[q]; } return q; }
  if (V) {
    B.net.nodes.forEach(function (ix, key) { isl[key] = key; });
    for (k in B.items) {
      it = B.items[k]; if (((it.t === 'SW' || it.t === 'PB') && !it.on) || it.t === 'V') continue;      // un interruttore aperto e un voltmetro non uniscono le due parti
      if (it.t === 'X2' && B.items[it.of] && B.items[it.of].t === 'RL' && (nextN(it.of, 1) === k || !shut(B, it.of))) continue;      // nel relè: niente tra bobina e contatto, e il contatto solo se è chiuso
      var en = ends(k), ra = root(en[0][0] + ',' + en[0][1]), rb = root(en[1][0] + ',' + en[1][1]); if (ra !== rb) isl[ra] = rb;
    }
    B.net.nodes.forEach(function (ix, key) { var r0 = root(key); low[r0] = low[r0] == null ? V[ix] : Math.min(low[r0], V[ix]); });
    for (k in B.items) if (B.items[k].t === 'BAT' || (B.items[k].t === 'SOL' && (B.items[k].sun | 0) < 2)) { var eb = ends(k); fed[root(eb[0][0] + ',' + eb[0][1])] = 1; }
  }
  function volt(n) { if (!V) return 0; var key = n[0] + ',' + n[1], ix = B.net.nodes.get(key); if (ix == null) return 0; var r0 = root(key); return fed[r0] ? V[ix] - low[r0] : 0; }
  for (k in B.items) {
    it = B.items[k];
    if (it.t === 'X2') continue;
    var e = ends(k), a = e[0], b = e[1], hor = k.charAt(0) === 'h', st = B.st[it.id] || { i: 0, p: 0 }, far = ends(nextN(k, span(it) - 1))[1], ux = hor ? 1 : 0, uy = hor ? 0 : 1, px = hor ? 0 : 1, py = hor ? 1 : 0;      // ux,uy: lungo il lato; px,py: di traverso
    var A = pos(a, 1.2), Bp = pos(b, 1.2), ax = hor ? 0 : 1, axn = hor ? 'x' : 'y';
    var at = function (t, z) { var p = [A[0] + (Bp[0] - A[0]) * t, A[1] + (Bp[1] - A[1]) * t, z]; return p; };
    var box = function (t0, t1, half, z0, h, c, extra) {   // un blocco lungo il lato, da t0 a t1
      var p0 = at(t0, z0), p1 = at(t1, z0), o = { t: 'box', p: hor ? [p0[0], p0[1] - half, z0] : [p0[0] - half, p0[1], z0], s: hor ? [p1[0] - p0[0], 2 * half, h] : [2 * half, p1[1] - p0[1], h], c: c };
      for (var q in (extra || {})) o[q] = extra[q];
      add(o, k);
    };
    var Z = pos(far, 1.2);
    if (sel === k) add({ t: 'poly', pts: hor ? [[A[0] - 2, A[1] - 5, 0], [Z[0] + 2, A[1] - 5, 0], [Z[0] + 2, A[1] + 5, 0], [A[0] - 2, A[1] + 5, 0]] : [[A[0] - 5, A[1] - 2, 0], [A[0] + 5, A[1] - 2, 0], [A[0] + 5, Z[1] + 2, 0], [A[0] - 5, Z[1] + 2, 0]], fill: '#FFC918', fo: 0.5 });
    var live = Math.max(volt(a), volt(b)) > 0.3;
    var lead = function (t0, t1) { if (live && Math.min(volt(a), volt(b)) > 0.3) add({ t: 'halo', pts: [at(t0, 1.2), at(t1, 1.2)], col: '#FF7A1A', w: 1.5 }); add({ t: 'cable', pts: [at(t0, 1.2), at(t1, 1.2)], col: DARK, w: 1.5 }, k); };
    var half = function (t0, t1, n, col) { if (volt(n) > 0.3) add({ t: 'halo', pts: [at(t0, 1.2), at(t1, 1.2)], col: '#FF7A1A', w: 1.5 }); add({ t: 'cable', pts: [at(t0, 1.2), at(t1, 1.2)], col: col || DARK, w: 1.5 }, k); };
    var side = function (t, d, z) { var q = at(t, z); return [q[0] + px * d, q[1] + py * d, z]; };      // un punto spostato di traverso rispetto al lato
    var flat = function (o3, txt, size, col) {             // una scritta stesa sul ripiano, lungo il lato, col suo cartellino: del colore del ripiano, così sul banco non si nota e a pezzo isolato, sul fondo scuro, si legge
      var hw = size * (0.32 + 0.235 * txt.length), up1 = size * 0.92, dn = size * 0.36, X = hor ? [1, 0] : [0, 1], Y = hor ? [0, 1] : [1, 0], z0 = o3[2];
      add({ t: 'poly', pts: [[-hw, -up1], [hw, -up1], [hw, dn], [-hw, dn]].map(function (q) { return [o3[0] + X[0] * q[0] + Y[0] * q[1], o3[1] + X[1] * q[0] + Y[1] * q[1], z0]; }), fill: '#F4F6F9', up: 0.02 }, k);
      add({ t: 'text', o: [o3[0], o3[1], z0 + 0.1], u: hor ? [-1, 0, 0] : [0, 1, 0], v: hor ? [0, 1, 0] : [1, 0, 0], txt: txt, size: size, col: col, weight: 700, anchor: 'middle' }, k);
    };
    switch (it.t) {
      case 'W': lead(0, 1); break;
      case 'BAT':
        half(0, 0.2, a); half(0.8, 1, b);
        var plusFirst = hor ? it.dir > 0 : it.dir < 0, top = 7.1;      // sui lati orizzontali la scritta corre da b verso a
        if (it.v <= 1.5) {                                 // una stilo: un cilindro col bottoncino del +
          top = 5.3;
          add({ t: 'cyl', c: at(0.22, 2.7), r: 2.6, len: 0.56 * S, axis: axn, col: '#2E8B57' }, k);
          add({ t: 'cyl', c: at(it.dir > 0 ? 0.22 : 0.68, 2.7), r: 2.66, len: 0.1 * S, axis: axn, col: '#20262E' }, k);
          add({ t: 'cyl', c: at(it.dir > 0 ? 0.78 : 0.18, 2.7), r: 1, len: 0.04 * S, axis: axn, col: STEEL }, k);
        } else {
          box(0.2, 0.8, 3.6, 0, 7, it.v < 9 ? '#27508F' : '#2B323C');
          if (it.dir > 0) box(0.66, 0.8, 3.65, 0, 7.05, '#F08A3C'); else box(0.2, 0.34, 3.65, 0, 7.05, '#F08A3C');
        }
        add({ t: 'text', o: at(0.5, top), u: hor ? [-1, 0, 0] : [0, 1, 0], v: hor ? [0, 1, 0] : [1, 0, 0], txt: (plusFirst ? '+  ' : '−  ') + String(it.v).replace('.', ',') + ' V' + (plusFirst ? '  −' : '  +'), size: 2.6, col: '#F4F2EC', weight: 700, anchor: 'middle' }, k);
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
      case 'DV':                                           // tre morsetti: i due laterali e, in mezzo, il comune con la leva
        half(0, 0.26, a); half(1.74, 2, far);
        box(0.22, 1.78, 3, 0, 1.2, '#39424F');
        [0.3, 1, 1.7].forEach(function (q) { add({ t: 'cyl', c: at(q, 1.2), r: 1.15, len: 2.2, axis: 'z', col: BRASS }, k); });
        add({ t: 'line', pts: [at(1, 3.6), at(it.pos === 2 ? 1.7 : 0.3, 3.6)], col: '#E2C068', w: 1.5 }, k);
        add({ t: 'sph', c: at(it.pos === 2 ? 1.45 : 0.55, 4.1), r: 1.5, col: RED }, k);
        add({ t: 'g', hole: 'H' + k, kids: [{ t: 'flow', pts: [at(1, 1.3), at(2, 1.3)] }] });
        add({ t: 'g', hole: 'I' + k, kids: [{ t: 'flow', pts: [at(2, 1.3), at(1, 1.3)] }] });
        break;
      case 'Q':                                            // capsula nera con tre piedini in fila: C, B, E
        var qc = at(1, 0), names = it.dir > 0 ? ['C', 'B', 'E'] : ['E', 'B', 'C'];
        half(0, 0.5, a); half(1.5, 2, far);
        add({ t: 'line', pts: [at(0.5, 1.2), [qc[0] - ux * 1.7, qc[1] - uy * 1.7, 4.2]], col: STEEL, w: 0.7 }, k);
        add({ t: 'line', pts: [at(1, 0.3), [qc[0], qc[1], 4.2]], col: STEEL, w: 0.7 }, k);
        add({ t: 'line', pts: [at(1.5, 1.2), [qc[0] + ux * 1.7, qc[1] + uy * 1.7, 4.2]], col: STEEL, w: 0.7 }, k);
        add({ t: 'cyl', c: [qc[0], qc[1], 4], r: 3.3, len: 5.4, axis: 'z', col: '#20262E' }, k);
        add({ t: 'box', p: [qc[0] - (hor ? 2.9 : 0.3) + px * 2.9, qc[1] - (hor ? 0.3 : 2.9) + py * 2.9, 4], s: [hor ? 5.8 : 0.6, hor ? 0.6 : 5.8, 5.4], c: '#39424F' }, k);
        [0.5, 1, 1.5].forEach(function (q, n3) { flat(side(q, hor ? 7.8 : -6.5, 0.12), names[n3], 3, '#5B6675'); });      // dalla parte di chi guarda: dietro, la B finiva nascosta dalla capsula
        add({ t: 'g', hole: 'T' + k, kids: [{ t: 'glow', over: 1, c: [qc[0], qc[1], 8.6], r: 10, col: '#7CF29A' }] });      // più conduce, più l'alone è forte
        break;
      case 'AC':
        half(0, 0.2, a); half(0.8, 1, b);
        box(0.2, 0.8, 3.8, 0, 6, '#4B5563'); box(0.2, 0.8, 3.85, 4.4, 0.6, '#FFC918');
        add({ t: 'text', o: at(0.5, 6.1), u: hor ? [-1, 0, 0] : [0, 1, 0], v: hor ? [0, 1, 0] : [1, 0, 0], txt: '~ ' + it.v + ' V', size: 2.8, col: '#F4F2EC', weight: 700, anchor: 'middle' }, k);
        break;
      case 'PB':
        half(0, 0.26, a); half(0.74, 1, b);
        box(0.24, 0.76, 3.4, 0, 1.6, '#39424F');
        var cp = at(0.5, 1.6);
        add({ t: 'cyl', c: cp, r: 2.8, len: 0.5, axis: 'z', col: '#20262E' }, k);
        add({ t: 'cyl', c: [cp[0], cp[1], 2.0], r: 2.25, len: it.on ? 0.6 : 2.1, axis: 'z', col: '#2F7FE0' }, k);
        break;
      case 'POT':
        half(0, 0.28, a); half(0.72, 1, b);
        var c1 = at(0.5, 0), an = (-135 + 270 * Math.min(1, it.v / 1000)) * Math.PI / 180;
        add({ t: 'cyl', c: c1, r: 3.9, len: 2.2, axis: 'z', col: '#2F66C8' }, k);
        add({ t: 'cyl', c: [c1[0], c1[1], 2.2], r: 2.4, len: 2.6, axis: 'z', col: '#E6EAEE' }, k);
        add({ t: 'line', pts: [[c1[0], c1[1], 4.95], [c1[0] + 2.2 * Math.sin(an), c1[1] + 2.2 * Math.cos(an), 4.95]], col: RED, w: 0.8 }, k);
        break;
      case 'C':
        half(0, 0.34, a); half(0.66, 1, b);
        var cc = at(0.5, 0);
        add({ t: 'cyl', c: cc, r: 3.1, len: 7.4, axis: 'z', col: '#1F2A44' }, k);
        add({ t: 'cyl', c: [cc[0], cc[1], 4.6], r: 3.16, len: 1.3, axis: 'z', col: '#8FA3C8' }, k);
        add({ t: 'cyl', c: [cc[0], cc[1], 7.4], r: 2.9, len: 0.25, axis: 'z', col: STEEL }, k);
        add({ t: 'g', hole: 'C' + k, kids: [{ t: 'glow', over: 1, c: [cc[0], cc[1], 5], r: 13, col: '#6FB6FF' }] });      // più è carico, più l'alone è forte
        break;
      case 'D':
        half(0, 0.3, a); half(0.7, 1, b);
        add({ t: 'cyl', c: at(0.3, 2.2), r: 1.8, len: 0.4 * S, axis: axn, col: '#20262E' }, k);
        add({ t: 'cyl', c: at(it.dir > 0 ? 0.6 : 0.33, 2.2), r: 1.87, len: 0.07 * S, axis: axn, col: STEEL }, k);      // la fascia chiara segna il lato da cui la corrente esce
        break;
      case 'BUZ':
        half(0, 0.3, a); half(0.7, 1, b);
        var cb = at(0.5, 0), pl = at(it.dir > 0 ? 0.34 : 0.66, 3.45);
        add({ t: 'cyl', c: cb, r: 4.2, len: 3.4, axis: 'z', col: '#20262E' }, k);
        add({ t: 'disc', c: [cb[0], cb[1], 3.42], r: 1, fill: '#0B0D10' }, k);
        add({ t: 'text', o: pl, u: hor ? [-1, 0, 0] : [0, 1, 0], v: hor ? [0, 1, 0] : [1, 0, 0], txt: '+', size: 2.6, col: '#F4F2EC', weight: 700, anchor: 'middle' }, k);
        add({ t: 'g', hole: 'Y' + k, kids: [{ t: 'ring', c: [cb[0], cb[1], 5.2], r: 5.4, col: '#FFC918' }] });
        add({ t: 'g', hole: 'Z' + k, kids: [{ t: 'ring', c: [cb[0], cb[1], 7.4], r: 8.2, col: '#FFC918' }] });
        break;
      case 'SOL':                                          // un pannellino su un piede, sempre inclinato verso chi guarda
        half(0, 0.24, a); half(0.76, 1, b);
        var cs = at(0.5, 0), sun = it.sun | 0, sx = 5.6, sy = 4.3, sz0 = 2.6, sz1 = 7.2, g1;
        add({ t: 'cyl', c: cs, r: 4.6, len: 1.2, axis: 'z', col: '#39424F' }, k);
        add({ t: 'cyl', c: [cs[0], cs[1] - 1.6, 1.2], r: 0.9, len: 3.1, axis: 'z', col: STEEL }, k);
        var sp = [[cs[0] - sx, cs[1] + sy, sz0], [cs[0] + sx, cs[1] + sy, sz0], [cs[0] + sx, cs[1] - sy, sz1], [cs[0] - sx, cs[1] - sy, sz1]];
        add({ t: 'poly', pts: sp.map(function (q) { return [q[0], q[1], q[2] - 0.5]; }), fill: '#20262E', up: 0 }, k);          // il fondo
        add({ t: 'poly', pts: sp, fill: sun === 0 ? '#2B5CC4' : sun === 1 ? '#1F4394' : '#152440', up: 0.02 }, k);
        for (g1 = 1; g1 < 4; g1++) add({ t: 'line', pts: [[cs[0] - sx + g1 * sx / 2, cs[1] + sy, sz0 + 0.06], [cs[0] - sx + g1 * sx / 2, cs[1] - sy, sz1 + 0.06]], col: sun === 2 ? '#3A4E77' : '#8FB2F2', w: 0.2 }, k);
        add({ t: 'line', pts: [[cs[0] - sx, cs[1], (sz0 + sz1) / 2 + 0.06], [cs[0] + sx, cs[1], (sz0 + sz1) / 2 + 0.06]], col: sun === 2 ? '#3A4E77' : '#8FB2F2', w: 0.2 }, k);
        add({ t: 'line', pts: sp.concat([sp[0]]), col: STEEL, w: 0.55 }, k);
        add({ t: 'rod', a: at(0.1, 1.2), b: at(0.24, 1.2), r: 1.15, col: it.dir > 0 ? '#20262E' : RED }, k);      // un manicotto rosso sul +, uno nero sul −
        add({ t: 'rod', a: at(0.76, 1.2), b: at(0.9, 1.2), r: 1.15, col: it.dir > 0 ? RED : '#20262E' }, k);
        flat(side(it.dir > 0 ? 0.89 : 0.11, hor || it.dir > 0 ? 4.8 : 8, 0.12), '+', 3.4, '#5B6675');      // se il + sta dietro il pannello, il segno si sposta di lato
        if (sun === 0) add({ t: 'glow', over: 1, c: [cs[0], cs[1], 9.5], r: 12, col: '#FFE27A' });
        if (sun === 1) add({ t: 'glow', over: 1, c: [cs[0], cs[1], 9.5], r: 7, col: '#D5DCE6' });
        break;
      case 'NTC':                                          // una pastiglia in piedi su due piedini
        half(0, 0.36, a); half(0.64, 1, b);
        var cn = at(0.5, 4.9);
        add({ t: 'line', pts: [at(0.36, 1.2), [cn[0] - ux * 1.2, cn[1] - uy * 1.2, 2.6]], col: STEEL, w: 0.7 }, k);
        add({ t: 'line', pts: [at(0.64, 1.2), [cn[0] + ux * 1.2, cn[1] + uy * 1.2, 2.6]], col: STEEL, w: 0.7 }, k);
        add({ t: 'rod', a: [cn[0], cn[1] - 0.75, cn[2]], b: [cn[0], cn[1] + 0.75, cn[2]], r: 3.1, col: it.hot ? '#D2452C' : '#2E6B5E' }, k);
        if (it.hot) add({ t: 'glow', over: 1, c: [cn[0], cn[1], cn[2]], r: 10, col: '#FF6A3C' });
        break;
      case 'HEAT':                                         // una spirale di filo tra due colonnine, su una base di ceramica
        half(0, 0.24, a); half(0.76, 1, b);
        box(0.2, 0.8, 3.5, 0, 1.3, '#E6E1D6');
        add({ t: 'cyl', c: at(0.25, 1.3), r: 0.95, len: 4.4, axis: 'z', col: BRASS }, k);
        add({ t: 'cyl', c: at(0.75, 1.3), r: 0.95, len: 4.4, axis: 'z', col: BRASS }, k);
        var hp = [], hj, ha, hq;
        for (hj = 0; hj <= 64; hj++) { ha = hj / 64 * 8 * 6.2832; hq = at(0.25 + 0.5 * hj / 64, 5.2 + 1.5 * Math.sin(ha)); hp.push([hq[0] + px * 1.5 * Math.cos(ha), hq[1] + py * 1.5 * Math.cos(ha), hq[2]]); }
        add({ t: 'line', pts: hp, col: '#8B8F96', w: 0.6 }, k);
        add({ t: 'g', hole: 'N' + k, kids: [{ t: 'line', pts: hp, col: '#FF6A1A', w: 0.78, tag: k }, { t: 'glow', over: 1, c: at(0.5, 5.4), r: 13, col: '#FF7A1A' }] });      // più watt, più è rovente
        break;
      case 'EM':                                           // un bullone di ferro avvolto di rame, e una sferetta d'acciaio che aspetta lì accanto
        half(0, 0.3, a); half(0.7, 1, b);
        box(0.3, 0.7, 4.3, 0, 1.4, '#39424F');
        var ce = at(0.5, 0), ej;
        add({ t: 'cyl', c: [ce[0], ce[1], 1.4], r: 1.5, len: 8.2, axis: 'z', col: '#8E9299' }, k);
        add({ t: 'cyl', c: [ce[0], ce[1], 9.6], r: 2.3, len: 0.7, axis: 'z', col: '#A4A8AF' }, k);
        add({ t: 'cyl', c: [ce[0], ce[1], 1.8], r: 4, len: 0.55, axis: 'z', col: '#2B323C' }, k);
        add({ t: 'cyl', c: [ce[0], ce[1], 7.5], r: 4, len: 0.55, axis: 'z', col: '#2B323C' }, k);
        add({ t: 'cyl', c: [ce[0], ce[1], 2.35], r: 3.4, len: 5.15, axis: 'z', col: '#C8752F' }, k);
        for (ej = 0; ej < 4; ej++) add({ t: 'cyl', c: [ce[0], ce[1], 2.9 + ej * 1.25], r: 3.45, len: 0.28, axis: 'z', col: '#9F5A1F' }, k);
        add({ t: 'cable', pts: [at(0.3, 1.5), [ce[0] - ux * 3.4, ce[1] - uy * 3.4, 2.7]], col: '#C8752F', w: 1.1 }, k);
        add({ t: 'cable', pts: [at(0.7, 1.5), [ce[0] + ux * 3.4, ce[1] + uy * 3.4, 7.1]], col: '#C8752F', w: 1.1 }, k);
        add({ t: 'g', dyn: 'E' + k, kids: [{ t: 'sph', c: [ce[0] + px * EMX, ce[1] + py * EMX, 1.75], r: 1.75, col: '#DADFE5', tag: k }] });
        break;
      case 'RL':                                           // quattro piedini: bobina tra i primi due, contatto tra gli ultimi due, sotto un coperchio trasparente
        var r1 = ends(k)[1], r2 = ends(nextN(k, 2))[0], cr = at(0.5, 0), rj, zf = it.nc ? 8.3 : 4.5;
        half(0, 0.3, a); half(0.7, 1, r1); half(2, 2.16, r2); half(2.84, 3, far);      // sotto il corpo i piedini arrivano fino ai morsetti
        box(0.05, 2.95, 4.6, 0, 1.2, '#39424F');
        add({ t: 'cyl', c: [cr[0], cr[1], 1.2], r: 1.4, len: 7.2, axis: 'z', col: '#8E9299' }, k);
        add({ t: 'cyl', c: [cr[0], cr[1], 1.6], r: 3.9, len: 0.5, axis: 'z', col: '#2B323C' }, k);
        add({ t: 'cyl', c: [cr[0], cr[1], 6.9], r: 3.9, len: 0.5, axis: 'z', col: '#2B323C' }, k);
        add({ t: 'cyl', c: [cr[0], cr[1], 2.1], r: 3.3, len: 4.8, axis: 'z', col: '#C8752F' }, k);
        for (rj = 0; rj < 4; rj++) add({ t: 'cyl', c: [cr[0], cr[1], 2.6 + rj * 1.15], r: 3.35, len: 0.28, axis: 'z', col: '#9F5A1F' }, k);
        add({ t: 'cable', pts: [at(0.3, 1.5), [cr[0] - ux * 3.3, cr[1] - uy * 3.3, 2.5]], col: '#C8752F', w: 1.1 }, k);
        add({ t: 'cable', pts: [at(0.7, 1.5), [cr[0] + ux * 3.3, cr[1] + uy * 3.3, 6.5]], col: '#C8752F', w: 1.1 }, k);
        box(0.09, 0.19, 3.2, 1.2, 8.7, '#8E9299');                                                           // la staffa di ferro che regge l'ancora
        add({ t: 'cyl', c: at(2.16, 1.2), r: 0.95, len: 5.2, axis: 'z', col: BRASS }, k);                     // la colonnina della lamella
        add({ t: 'cyl', c: at(2.84, 1.2), r: 0.95, len: zf - 1.2, axis: 'z', col: BRASS }, k);                // il contatto fisso: sotto la lamella, oppure sopra se è «a riposo chiuso»
        add({ t: 'sph', c: at(2.84, zf), r: 1.15, col: '#E2C068' }, k);
        // l'ancora, l'asta di plastica e la lamella in due pose: rilasciata (J) e attratta (K)
        [['J', 9.9, 8.6, 7.4], ['K', 8.75, 7.0, 5.4]].forEach(function (q) {
          add({ t: 'g', hole: q[0] + k, kids: [
            { t: 'line', pts: [at(0.14, 9.95), at(1.55, q[1])], col: '#B9C0CA', w: 1.5, tag: k },
            { t: 'line', pts: [at(1.55, q[1]), at(2.36, q[2])], col: '#F4F2EC', w: 1.1, tag: k },
            { t: 'line', pts: [at(2.16, 6.4), at(2.84, q[3])], col: '#E2C068', w: 0.9, tag: k },
            { t: 'sph', c: at(2.84, q[3]), r: 0.95, col: '#E2C068', tag: k }] });
        });
        box(0.05, 2.95, 4.6, 1.2, 10.6, '#A9D2FF', { op: 0.14 });                                            // il coperchio trasparente, con gli spigoli segnati
        var c0 = side(0.05, -4.6, 11.8), c1 = side(2.95, -4.6, 11.8), c2 = side(2.95, 4.6, 11.8), c3 = side(0.05, 4.6, 11.8);
        add({ t: 'line', pts: [c0, c1, c2, c3, c0], col: '#CFE4FF', w: 0.2, op: 0.9 }, k);
        [c0, c1, c2, c3].forEach(function (q) { add({ t: 'line', pts: [q, [q[0], q[1], 1.2]], col: '#CFE4FF', w: 0.2, op: 0.9 }, k); });
        flat(side(0.5, 8.6, 0.12), 'bobina', 2.6, '#5B6675'); flat(side(2.5, 8.6, 0.12), 'contatto', 2.6, '#5B6675');
        add({ t: 'g', hole: 'H' + k, kids: [{ t: 'flow', pts: [at(2, 1.3), at(3, 1.3)] }] });
        add({ t: 'g', hole: 'I' + k, kids: [{ t: 'flow', pts: [at(3, 1.3), at(2, 1.3)] }] });
        break;
      case 'V': case 'A':                                  // uno strumento col suo numero: la scritta guarda sempre chi sta davanti al banco
        var cv = at(0.5, 0), isV = it.t === 'V', vw = 7.6, vd = 5.2, red = it.dir > 0, t0 = 0.5 - (hor ? vw : vd) / S, INK = '#20262E';
        half(0, t0, a, red ? RED : INK); half(1 - t0, 1, b, red ? INK : RED);                          // il puntale rosso e quello nero, ognuno con la sua spina
        add({ t: 'rod', a: at(t0 - 0.09, 1.5), b: at(t0 + 0.02, 1.5), r: 1.25, col: red ? RED : INK }, k);
        add({ t: 'rod', a: at(1 - t0 - 0.02, 1.5), b: at(1 - t0 + 0.09, 1.5), r: 1.25, col: red ? INK : RED }, k);
        add({ t: 'box', p: [cv[0] - vw, cv[1] - vd, 0], s: [2 * vw, 2 * vd, 3.3], c: isV ? '#F08A3C' : '#E8C547' }, k);
        add({ t: 'box', p: [cv[0] - vw + 0.8, cv[1] - vd + 0.8, 3.3], s: [2 * vw - 1.6, 2 * vd - 1.6, 0.45], c: '#2B323C' }, k);
        add({ t: 'poly', pts: [[cv[0] - 6.2, cv[1] - 3.6, 3.75], [cv[0] + 6.2, cv[1] - 3.6, 3.75], [cv[0] + 6.2, cv[1] + 1.7, 3.75], [cv[0] - 6.2, cv[1] + 1.7, 3.75]], fill: '#C3CFBC', up: 0.03 }, k);
        add({ t: 'text', id: 'W' + k, o: [cv[0] - 5.6, cv[1] + 0.55, 3.8], u: [-1, 0, 0], v: [0, 1, 0], txt: reading(it, st), fix: isV ? '−88,88 V' : '−888 mA', size: 3.5, col: '#17231B', weight: 700, anchor: 'end' }, k);      // al più sette caratteri: «−9,99 V», «−999 mA»
        add({ t: 'text', o: [cv[0], cv[1] + 3.95, 3.8], u: [-1, 0, 0], v: [0, 1, 0], txt: isV ? 'volt' : 'ampere', size: 2, col: '#C6C8CC', weight: 600, anchor: 'middle' }, k);
        break;
      case 'MOT':
        half(0, 0.3, a); half(0.7, 1, b);
        var cm = at(0.5, 0);
        add({ t: 'cyl', c: cm, r: 3.7, len: 6.2, axis: 'z', col: '#B9C0CA' }, k);
        add({ t: 'cyl', c: [cm[0], cm[1], 6.2], r: 3, len: 0.8, axis: 'z', col: '#2B323C' }, k);
        add({ t: 'cyl', c: [cm[0], cm[1], 7], r: 0.55, len: 2.6, axis: 'z', col: STEEL }, k);
        add({ t: 'g', dyn: 'P' + k, pos: [cm[0], cm[1], 9.4], kids: [{ t: 'box', p: [-6.5, -0.9, 0], s: [13, 1.8, 0.45], c: '#FFC918', tag: k }, { t: 'box', p: [-0.9, -6.5, 0], s: [1.8, 13, 0.45], c: '#F0B400', tag: k }, { t: 'cyl', c: [0, 0, -0.25], r: 1.2, len: 0.95, axis: 'z', col: '#2B323C', tag: k }] });
        break;
      case 'FUSE':
        half(0, 0.26, a); half(0.74, 1, b);
        add({ t: 'cyl', c: at(0.26, 2), r: 2, len: 0.07 * S, axis: axn, col: STEEL }, k);
        add({ t: 'cyl', c: at(0.67, 2), r: 2, len: 0.07 * S, axis: axn, col: STEEL }, k);
        add({ t: 'line', pts: [at(0.3, 2), at(0.7, 2)], col: '#DCE6EE', w: 4 }, k);
        if (!st.burnt) add({ t: 'line', pts: [at(0.3, 2), at(0.7, 2)], col: '#9A6B1F', w: 0.6 }, k);
        else { add({ t: 'line', pts: [at(0.3, 2), at(0.43, 2)], col: '#3B3F46', w: 0.6 }, k); add({ t: 'line', pts: [at(0.57, 2), at(0.7, 2)], col: '#3B3F46', w: 0.6 }, k); add({ t: 'sph', c: at(0.5, 2), r: 1.5, col: '#2A2A2A' }, k); }
        break;
      case 'LDR':
        half(0, 0.32, a); half(0.68, 1, b);
        var cq = at(0.5, 0), zz = [], j2;
        add({ t: 'cyl', c: cq, r: 3.3, len: 1.8, axis: 'z', col: STEEL }, k);
        add({ t: 'disc', c: [cq[0], cq[1], 1.82], r: 2.9, fill: '#D9772B' }, k);
        for (j2 = 0; j2 < 7; j2++) zz.push([cq[0] - 2.1 + j2 * 0.7, cq[1] + (j2 % 2 ? 1.5 : -1.5), 1.9]);
        add({ t: 'line', pts: zz, col: '#FBE9C0', w: 0.3 }, k);
        if (it.dark) add({ t: 'cyl', c: [cq[0], cq[1], 2.4], r: 3.7, len: 1.7, axis: 'z', col: '#20262E' }, k);      // un cappuccio che fa buio
        break;
      case 'LAMP':
        half(0, 0.3, a); half(0.7, 1, b);
        box(0.3, 0.7, 3.6, 0, 1.6, '#39424F');
        var c0 = at(0.5, 1.6);
        add({ t: 'cyl', c: c0, r: 2.2, len: 2.6, axis: 'z', col: BRASS }, k);
        add({ t: 'sph', c: [c0[0], c0[1], 7.6], r: 4.1, col: st.burnt ? '#4A4F57' : '#E6EAEE' }, k);
        add({ t: 'g', hole: 'L' + k, kids: [{ t: 'sph', c: [c0[0], c0[1], 7.6], r: 4.1, col: '#FFE08A', unlit: 1, tag: k }, { t: 'glow', over: 1, c: [c0[0], c0[1], 7.6], r: 13, col: '#FFD45C' }] });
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
        (BAND[it.v] || BAND[470]).forEach(function (col, n) { var cb = at(0.36 + n * 0.09, 2.3); add({ t: 'cyl', c: cb, r: 2.2, len: 0.9, axis: hor ? 'x' : 'y', col: col }, k); });
        break;
      case 'LED':
        half(0, 0.36, a); half(0.64, 1, b);
        var cl = at(0.5, 1.2), lc = LHEX[it.col] || LHEX.rosso;
        add({ t: 'cyl', c: cl, r: 2.7, len: 0.7, axis: 'z', col: st.burnt ? '#3B3F46' : lc[4] }, k);
        add({ t: 'cyl', c: [cl[0], cl[1], 1.9], r: 2.3, len: 2.6, axis: 'z', col: st.burnt ? '#4A4F57' : lc[0] }, k);
        add({ t: 'sph', c: [cl[0], cl[1], 4.5], r: 2.3, col: st.burnt ? '#4A4F57' : lc[1] }, k);
        var kat = at(it.dir > 0 ? 0.64 : 0.36, 1.2);
        add({ t: 'box', p: [kat[0] - 0.8, kat[1] - 0.8, 0], s: [1.6, 1.6, 2.4], c: '#20262E' }, k);     // il catodo: da qui la corrente esce
        add({ t: 'g', hole: 'L' + k, kids: [{ t: 'sph', c: [cl[0], cl[1], 4.5], r: 2.3, col: lc[2], unlit: 1, tag: k }, { t: 'glow', over: 1, c: [cl[0], cl[1], 4.5], r: 11, col: lc[3] }] });
        add({ t: 'g', hole: 'O' + k, kids: [{ t: 'sph', c: [cl[0], cl[1], 4.5], r: 2.5, col: '#FFFFFF', unlit: 1, tag: k }, { t: 'glow', over: 1, c: [cl[0], cl[1], 4.5], r: 19, col: '#FFF3C4' }] });      // troppa corrente: bianco abbagliante
        break;
    }
    if (it.t === 'Q') { add({ t: 'g', hole: 'F' + k, kids: [{ t: 'flow', pts: it.dir > 0 ? [at(0, 1.3), at(2, 1.3)] : [at(2, 1.3), at(0, 1.3)] }] }); continue; }      // dal collettore all'emettitore
    if (it.t === 'V') continue;                            // nel voltmetro non passa niente che valga la pena di mostrare
    add({ t: 'g', hole: 'F' + k, kids: [{ t: 'flow', pts: [at(0, 1.3), at(1, 1.3)] }] });              // i trattini della corrente, nei due versi
    add({ t: 'g', hole: 'G' + k, kids: [{ t: 'flow', pts: [at(1, 1.3), at(0, 1.3)] }] });
  }
  return { ops: ops, lo: [0, 0, -5], hi: [W, D, tall ? 44 : 10], center: [W / 2, D / 2, 0], ink: '#B9E86B', edge: '#081F19', anchors: {}, az: 90, pol: tall ? 54 : 38 };   // con un tubo in piedi il banco si guarda più di lato
}
// quello che cambia senza ridisegnare: luci accese, verso dei trattini, condensatori carichi, cicalini che suonano
function lights(B, now, warm) {
  var v = {}, k, it, st, i, flows, on;
  for (k in B.items) {
    it = B.items[k]; st = B.st[it.id] || {}; i = st.i || 0;
    if (it.t === 'X2') continue;
    if (it.t === 'Q') { i = (B.st[it.id + ':c'] || {}).i || 0; v['F' + k] = i > 0.0006 ? 1 : 0; v['T' + k] = Math.min(1, Math.max(0, i) / 0.02); continue; }
    if (it.t === 'DV') { var i2 = (B.st[it.id + ':b'] || {}).i || 0; v['H' + k] = i2 > 0.0006 ? 1 : 0; v['I' + k] = i2 < -0.0006 ? 1 : 0; }
    flows = Math.abs(i) > 0.0006 && ((it.t !== 'SW' && it.t !== 'PB') || it.on);
    v['F' + k] = flows && i > 0 ? 1 : 0; v['G' + k] = flows && i < 0 ? 1 : 0;
    if (it.t === 'LAMP') { var lit = st.burnt ? 0 : Math.max(0, Math.min(1, (st.p || 0) / 0.5)); v['L' + k] = lit > 0.04 ? Math.min(1, 0.25 + lit) : 0; }
    if (it.t === 'LED') {
      on = !st.burnt && Math.abs(i) > 0.001;
      v['L' + k] = on ? 0.3 + 0.7 * Math.min(1, Math.abs(i) / 0.015) : 0;
      v['O' + k] = on && Math.abs(i) > Bench.I_LED ? Math.min(1, 0.45 + (Math.abs(i) - Bench.I_LED) / 0.08) : 0;
    }
    if (it.t === 'C') v['C' + k] = Math.min(1, Math.abs(st.vc || 0) / 9);
    if (it.t === 'HEAT') v['N' + k] = Math.max(0, Math.min(1, ((warm[k] || 0) - 0.3) / 2.4));      // warm: i watt con l'inerzia del filo, che si arroventa e si raffredda in un attimo ma non di colpo
    if (it.t === 'RL') { var i3 = (B.st[it.id + ':k'] || {}).i || 0; v['K' + k] = st.on ? 1 : 0; v['J' + k] = st.on ? 0 : 1; v['H' + k] = i3 > 0.0006 ? 1 : 0; v['I' + k] = i3 < -0.0006 ? 1 : 0; }
    if (it.t === 'BUZ') { on = sounding(it, st); v['Y' + k] = on && (now % 360) < 180 ? 0.9 : 0; v['Z' + k] = on && (now % 360) >= 180 ? 0.7 : 0; }
  }
  return v;
}
// le cifre di un display a sette segmenti
var SEG = { '0': 'abcdef', '1': 'bc', '2': 'abdeg', '3': 'abcdg', '4': 'bcfg', '5': 'acdfg', '6': 'acdefg', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg' };
function lcd(txt) { var out = [], q, ch, d, on; for (q = 0; q < txt.length; q++) { ch = txt.charAt(q); if (ch === '.') { if (out.length) out[out.length - 1].p = 1; continue; } on = SEG[ch] || ''; d = { p: 0.08 }; 'abcdefg'.split('').forEach(function (g) { d[g] = on.indexOf(g) >= 0 ? 1 : 0.08; }); out.push(d); } return out; }
function sounding(it, st) { return (st.v || 0) * it.dir >= 2.5; }

// Capire che cosa si sta montando: i fili e gli interruttori chiusi uniscono i punti in un solo nodo; due pezzi sono
// in serie (in fila) se condividono un nodo dove non arriva nient'altro, in parallelo (affiancati) se uniscono gli stessi due nodi.
function story(B) {
  var par = {}, k, it, e, comp = [], deg = {}, lines = [], by = {}, clash = null, i, j, x, y, r, sh, a, b;
  function find(q) { while (par[q] !== q) { par[q] = par[par[q]]; q = par[q]; } return q; }
  function node(p) { var q = p[0] + ',' + p[1]; if (par[q] == null) par[q] = q; return q; }
  for (k in B.items) { e = ends(k); node(e[0]); node(e[1]); }
  for (k in B.items) {
    it = B.items[k];
    if (it.t === 'W' || it.t === 'A' || ((it.t === 'SW' || it.t === 'PB') && it.on) || (it.t === 'FUSE' && !(B.st[it.id] || {}).burnt)) { e = ends(k); par[find(node(e[0]))] = find(node(e[1])); }
    if (it.t === 'RL' && shut(B, k)) { e = ends(nextN(k, 2)); par[find(node(e[0]))] = find(node(e[1])); }
    if (it.t === 'DV') { e = it.pos === 2 ? ends(next(k)) : ends(k); node(e[0]); node(e[1]); par[find(node(e[0]))] = find(node(e[1])); }
  }
  for (k in B.items) {
    it = B.items[k]; if (it.t === 'W' || it.t === 'SW' || it.t === 'PB' || it.t === 'FUSE' || it.t === 'DV' || it.t === 'Q' || it.t === 'X2' || it.t === 'V' || it.t === 'A') continue;
    e = ends(k); a = find(node(e[0])); b = find(node(e[1])); if (a === b) continue;
    comp.push({ k: k, it: it, a: a, b: b }); deg[a] = (deg[a] || 0) + 1; deg[b] = (deg[b] || 0) + 1;
  }
  function rel(p, q) {                                   // 'par', oppure il nodo in comune se sono in serie
    if ((p.a === q.a && p.b === q.b) || (p.a === q.b && p.b === q.a)) return 'par';
    var s = p.a === q.a || p.a === q.b ? p.a : p.b === q.a || p.b === q.b ? p.b : null;
    return s && deg[s] === 2 ? s : null;
  }
  function plus(p) { return p.it.dir > 0 ? p.b : p.a; }
  function say(txt, p, q, bad) { lines.push(txt); if (!by[p.k]) by[p.k] = txt; if (!by[q.k]) by[q.k] = txt; if (bad && !clash) clash = txt; }
  var V = function (z) { return String(z).replace('.', ','); }, LOAD = { LAMP: 1, LED: 1, MOT: 1, BUZ: 1 }, RES = { R: 1, POT: 1 };
  for (i = 0; i < comp.length; i++) for (j = i + 1; j < comp.length; j++) {
    x = comp[i]; y = comp[j]; r = rel(x, y); if (!r) continue;
    if (x.it.t === 'BAT' && y.it.t === 'BAT') {
      if (r === 'par') {
        if (plus(x) !== plus(y)) say('Due pile affiancate ma girate al contrario: si scaricano una nell’altra, è un cortocircuito. Girane una.', x, y, true);
        else if (x.it.v !== y.it.v) say('Pile affiancate con tensioni diverse (' + V(x.it.v) + ' e ' + V(y.it.v) + ' V): la più forte si scarica nell’altra. In parallelo si mettono solo pile uguali.', x, y, true);
        else say('Pile affiancate, in parallelo: la tensione resta ' + V(x.it.v) + ' V, ma si dividono il lavoro e durano il doppio.', x, y);
      } else {
        sh = (r === plus(x)) !== (r === plus(y));        // il + di una tocca il − dell'altra
        if (sh) say('Pile in fila, in serie: le tensioni si sommano, ' + V(x.it.v) + ' + ' + V(y.it.v) + ' = ' + V(x.it.v + y.it.v) + ' V.', x, y);
        else say('Due pile in fila ma una contro l’altra: ' + V(Math.max(x.it.v, y.it.v)) + ' − ' + V(Math.min(x.it.v, y.it.v)) + ' = ' + V(Math.abs(x.it.v - y.it.v)) + ' V. Girane una.', x, y);
      }
    }
    else if (x.it.t === 'LAMP' && y.it.t === 'LAMP') say(r === 'par' ? 'Lampadine affiancate, in parallelo: ognuna riceve tutta la tensione e la pila dà il doppio della corrente.' : 'Lampadine in fila, in serie: si dividono la tensione e fanno meno luce. Se una si brucia si spengono tutte.', x, y);
    else if (x.it.t === 'LED' && y.it.t === 'LED') say(r === 'par' ? 'LED affiancati, in parallelo: ognuno dovrebbe avere la sua resistenza.' : 'LED in fila, in serie: le loro soglie si sommano, serve più tensione per accenderli.', x, y);
    else if (RES[x.it.t] && RES[y.it.t]) say(r === 'par' ? 'Resistenze affiancate, in parallelo: la corrente ha due strade e ne passa di più.' : 'Resistenze in fila, in serie: gli ohm si sommano e la corrente cala.', x, y);
    else if (r !== 'par' && ((RES[x.it.t] && y.it.t === 'LED') || (x.it.t === 'LED' && RES[y.it.t]))) say('Resistenza e LED in fila: la resistenza tiene bassa la corrente e salva il LED.', x, y);
    else if (r === 'par' && ((x.it.t === 'C' && LOAD[y.it.t]) || (LOAD[x.it.t] && y.it.t === 'C'))) say('Condensatore affiancato al carico: fa da serbatoio e lo tiene acceso un attimo anche senza pila.', x, y);
  }
  return { lines: lines, by: by, clash: clash };
}

// Dove sta un voltmetro. 'par': a cavallo di un pezzo o di un tratto in cui scorre corrente; 'open': a cavallo di un interruttore aperto;
// 'ser': in fila, cioè è lui a chiudere il percorso e da uno dei suoi puntali non passa altro che la sua corrente; 'air': un puntale non tocca niente.
// Fili, amperometri, interruttori chiusi e fusibili interi uniscono i punti che toccano in un nodo solo.
function meterPlace(B, k) {
  var par = {}, q, it, o, e, me = ends(k), a, b, cur, gap, same;
  function find(x) { while (par[x] !== x) { par[x] = par[par[x]]; x = par[x]; } return x; }
  function node(p) { var x = p[0] + ',' + p[1]; if (par[x] == null) par[x] = x; return x; }
  function amp(id) { return Math.abs((B.st[id] || {}).i || 0); }
  for (q in B.items) {
    it = B.items[q]; e = ends(q); node(e[0]); node(e[1]);
    if (it.t === 'W' || it.t === 'A' || ((it.t === 'SW' || it.t === 'PB') && it.on) || (it.t === 'FUSE' && !(B.st[it.id] || {}).burnt) || (it.t === 'DV' && it.pos !== 2)) par[find(node(e[0]))] = find(node(e[1]));
    if (it.t === 'X2') { o = B.items[it.of]; if (o && ((o.t === 'DV' && o.pos === 2) || (o.t === 'RL' && nextN(it.of, 2) === q && shut(B, it.of)))) par[find(node(e[0]))] = find(node(e[1])); }
  }
  var A = find(node(me[0])), Z = find(node(me[1])), iv = amp(B.items[k].id), sum = {}, cnt = {}, across = false, open = false;
  sum[A] = sum[Z] = 0; cnt[A] = cnt[Z] = 0;
  for (q in B.items) {
    it = B.items[q]; if (q === k) continue;
    e = ends(q); a = find(node(e[0])); b = find(node(e[1]));
    if (a === b) { if (a === A || a === Z) cnt[a]++; continue; }                     // un collegamento, oppure un pezzo scavalcato da un filo
    if (it.t === 'X2') {
      o = B.items[it.of]; if (!o || (o.t === 'RL' && nextN(it.of, 1) === q)) continue;      // tra la bobina e il contatto di un relè non c'è niente
      cur = Math.max(amp(o.id), amp(o.id + (o.t === 'Q' ? ':c' : o.t === 'RL' ? ':k' : ':b'))); gap = o.t === 'RL' || o.t === 'DV';
    } else { cur = Math.max(amp(it.id), it.t === 'Q' ? amp(it.id + ':c') : 0); gap = it.t === 'SW' || it.t === 'PB' || it.t === 'DV' || it.t === 'FUSE'; }      // arrivati qui, questi sono aperti
    same = (a === A && b === Z) || (a === Z && b === A);
    if (same && gap) open = true; else if (same && it.t !== 'V') across = true;
    if (a === A || a === Z) { cnt[a]++; sum[a] += cur; }
    if (b === A || b === Z) { cnt[b]++; sum[b] += cur; }
  }
  if (!cnt[A] || !cnt[Z]) return 'air';
  if (across) return 'par';
  if (open) return 'open';
  return sum[A] <= iv * 1.5 + 1e-7 || sum[Z] <= iv * 1.5 + 1e-7 ? 'ser' : 'par';
}

// Con l'alternata la corrente cambia di continuo: invece di rincorrerla con una frase diversa ogni mezzo secondo, una frase sola che dice
// che cosa succede in un'onda intera. w: gli estremi della corrente nell'ultima onda (volt per il voltmetro); heat: i watt medi del filo caldo.
function waveText(it, w, heat) {
  var mA = Math.round(w.max * 1000), both = Math.min(-w.lo, w.hi) > 0.2 * w.max, X = it.t === 'V' ? num(w.max, 1) + ' V' : mA + ' mA';
  switch (it.t) {
    case 'LED': return w.max > Bench.I_LED ? 'Troppa corrente a ogni onda: fino a ' + mA + ' mA, e ne regge 30. Mettigli una resistenza in fila.' : 'Lampeggia: si accende solo quando la corrente va nel suo verso, cioè per metà di ogni onda. Nell’altra metà la blocca.';
    case 'D': return 'Taglia l’onda a metà: lascia passare la corrente in un verso e la blocca nell’altro. È il primo passo per farne una continua.';
    case 'LAMP': return 'Con l’alternata la luce va e viene a ogni onda. In casa le onde sono cinquanta al secondo, e l’occhio vede una luce ferma.';
    case 'BUZ': return w.max * Bench.R_BUZ >= 2.5 ? 'Suona a colpi: solo nella parte dell’onda in cui il + gli arriva dal lato giusto.' : null;
    case 'MOT': return w.max * Bench.R_MOT < 0.8 ? null : both ? 'Non riesce a girare: la spinta cambia verso a ogni mezza onda, e l’elica dondola avanti e indietro. Gli serve una corrente continua.' : 'Gira a strappi: la corrente gli arriva a colpi, ma sempre nello stesso verso.';
    case 'C': return 'A ogni onda si carica e si scarica: la corrente va e viene, senza mai attraversarlo davvero.';
    case 'HEAT': return 'Si scalda lo stesso: al calore non importa il verso della corrente. In media sono ' + num(heat || 0, 1) + ' watt.';
    case 'EM': return w.max >= Bench.I_EM ? 'Con l’alternata la corrente va e viene: a ogni mezza onda la calamita si accende, la sferetta sale e poi ricade.' : 'Passano al massimo ' + under(w.max, 80) + ' mA: troppo pochi per sollevare la sferetta. Gliene servono 80.';
    case 'RL': return w.max >= Bench.I_PULL ? 'Con l’alternata la corrente nella bobina va e viene: a ogni mezza onda il relè scatta e poi rilascia.' : 'Alla bobina arrivano al massimo ' + under(w.max, 20) + ' mA: per scattare gliene servono 20. Dalle più tensione.';
    case 'V': return both ? 'Il numero va da −' + X + ' a +' + X + ': con l’alternata la tensione si inverte di continuo.' : 'Il numero sale e scende a onde, fino a ' + X + ': la tensione arriva a colpi, ma sempre dallo stesso verso.';
    case 'A': return both ? 'Il numero va da −' + X + ' a +' + X + ': con l’alternata la corrente va avanti e indietro, e il segno lo racconta.' : 'Il numero sale e scende a onde, fino a ' + X + ': la corrente arriva a colpi, ma sempre nello stesso verso.';
  }
  return null;
}

// il cicalino suona davvero, piano
var AU = null, GAIN = null;
function audio(make) { try { if (!AU && make) { var C = window.AudioContext || window.webkitAudioContext; if (!C) return; AU = new C(); var o = AU.createOscillator(); GAIN = AU.createGain(); o.type = 'square'; o.frequency.value = 2300; GAIN.gain.value = 0; o.connect(GAIN); GAIN.connect(AU.destination); o.start(); } if (AU && make && AU.state === 'suspended') AU.resume(); } catch (e) {} }
function beep(on) { try { if (AU && GAIN) GAIN.gain.setTargetAtTime(on ? 0.03 : 0, AU.currentTime, 0.012); } catch (e) {} }
document.addEventListener('visibilitychange', function () { if (document.hidden) beep(false); });

// ------------------------------------------------------------------ la schermata
function load() { try { var d = JSON.parse(localStorage.getItem(SAVE)); if (d && d.items && typeof d.items === 'object') return d; } catch (e) {} return { items: {}, n: 1 }; }
var STILL = false; try { STILL = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}
var ON = 'linear-gradient(180deg,#1B1D22,#24272D)', OFF = 'linear-gradient(180deg,#30343B,#23262C)', SHON = 'inset 0 2px 3px rgba(0,0,0,.65)', SHOFF = 'inset 0 1px 0 rgba(255,255,255,.1),0 2px 0 rgba(0,0,0,.55)';
// la caduta di un magnete nella bobina `id` del circuito B, passo passo insieme alla corrente che nasce: la usano il banco e la scheda
function fallIn(B, id, n, dir, flash) {
  var H = 1 / 8000, gs = B.st[id], f = { s: Magnete.start(), n: n, pv: 0, pi: 0, acc: 0, bounce: false, dc: Math.abs(gs.i || 0) };      // dc: la corrente che una pila fa già girare nella bobina
  f.run = function (budget) {                          // fa avanzare caduta e circuito insieme, a passi di 1/8000 di secondo
    var guard = 0, q, x;
    f.acc += budget;
    while (f.acc >= H && !f.s.end && guard++ < 20000) {
      gs.e = Magnete.emf(f.s, n);
      Bench.step(B, H);
      Magnete.push(f.s, n, dir * gs.i, H);
      f.acc -= H;
      if (f.s.v > 0.05) f.bounce = true;               // risale: una corrente continua nella bobina lo sta respingendo
      if (Math.abs(gs.v) > f.pv) f.pv = Math.abs(gs.v);
      if (Math.abs(gs.i) > f.pi) f.pi = Math.abs(gs.i);
      for (q in B.items) { x = B.items[q]; if (x.t === 'LED' || x.t === 'LAMP') { if (Math.abs(B.st[x.id || q].i) > (flash[x.id || q] || 0)) flash[x.id || q] = Math.abs(B.st[x.id || q].i); } }
    }
  };
  f.settle = function () {                             // il magnete balla sospeso: lo porto alla quiete senza mostrarlo
    var guard = 0;
    while (!f.s.end && guard++ < 8000) { gs.e = Magnete.emf(f.s, n); Bench.step(B, 2 * H); Magnete.push(f.s, n, dir * gs.i, 2 * H, 0.4); }
    if (!f.s.end) f.s.end = 'sospeso';
  };
  f.fruit = function () { return { v: f.pv, i: f.pi, t: f.s.t, end: f.s.end, x: f.s.x, dc: f.dc }; };
  return f;
}
function fallSay(pk, n, falling) {                     // che cosa è successo nell'ultima caduta, a parole
  var late = pk ? (pk.t - Magnete.FREE) * 1000 : 0;
  if (falling) return 'Al rallentatore. Mentre il magnete attraversa le spire il suo campo cambia, e questo spinge la corrente nel filo.';
  if (pk && pk.end === 'sospeso') return 'Il magnete non arriva in fondo: la corrente che la pila fa girare nella bobina lo ' + (pk.x > Magnete.LEN / 2 ? 'respinge e lo tiene sospeso.' : 'trattiene tra le spire.');
  if (pk && pk.dc > 0.001) return 'Con la pila la bobina fa anche da elettrocalamita. Stavolta il magnete passa e arriva ' + (late >= 1 ? Math.round(late) + ' millesimi di secondo dopo' : late <= -1 ? Math.round(-late) + ' millesimi di secondo prima di' : 'insieme a') + ' una caduta libera.';
  if (pk && pk.v < 0.3 && pk.i > 0.003) return 'I due capi sono uniti da un filo: ' + Math.round(pk.i * 1000) + ' mA girano solo nella bobina e frenano il magnete, che arriva ' + (late >= 1 ? Math.round(late) + ' millesimi di secondo dopo' : 'un soffio più tardi di') + ' una caduta libera.';
  if (pk && pk.i < 0.0005) return 'Picco di ' + num(pk.v, 1) + ' V, ma il percorso è aperto: niente corrente, e il magnete cade libero in ' + num(pk.t, 2) + ' s.';
  if (pk) return 'Picco di ' + num(pk.v, 1) + ' V e ' + Math.round(pk.i * 1000) + ' mA. La corrente frena il magnete: arriva ' + (late >= 1 ? Math.round(late) + ' millesimi di secondo dopo' : 'un soffio più tardi di') + ' una caduta libera.';
  return 'Un magnete in cima a un tubo avvolto da ' + n + ' spire di rame. Lascialo cadere: mentre attraversa le spire spinge la corrente nel circuito.';
}
class Component extends DCLogic {
  constructor(props) {
    super(props);
    var d = load(), k, sz = d.size | 0;
    this.B = Bench.create();
    for (k in d.items) if (Bench.keyOK(k) && NAME[d.items[k].t] != null) { this.B.items[k] = d.items[k]; if (d.items[k].t === 'PB') d.items[k].on = false; }
    repair(this.B.items);
    sz = Math.max(0, Math.min(SIZES.length - 1, sz));
    for (k in this.B.items) while (!fits(k, sz)) sz++;
    this.size = sz; setSize(sz);
    this.n = (d.n | 0) + 1;
    this.rest = {};                                      // dove sta fermo il magnete di ogni bobina (metri dal centro); in cima se manca
    this.peak = {};                                      // l'ultima caduta di ogni bobina: picchi, durata, com'è finita
    this.flash = {};                                     // la corrente massima passata in ogni LED o lampadina durante l'ultima caduta
    this.fall = null;                                    // la caduta in corso
    this.press = {}; this.spd = {}; this.ang = {};       // pulsanti premuti (millisecondi che restano), velocità e angolo delle eliche
    this.pull = {}; this.click = {}; this.wrote = {};    // sferette delle elettrocalamite (0 giù, 1 attratta), scatti recenti dei relè, ultimo aggiornamento dei numeri sugli strumenti
    this.warm = {};                                      // quanto è caldo ogni filo caldo, in watt
    this.old = null;                                     // il banco com'era prima di svuotarlo, per poterlo rimettere
    this.bayX = 0; this.bayY = 0;                        // dov'è arrivato a scorrere il pannello dei pezzi
    this.live = false; this.note = null;
    this.state = { tool: null, sel: null, rev: 0, tick: 0, look: null };
    LOV.__banco = this;                                  // per le prove
    this.solve();
  }
  save() { try { localStorage.setItem(SAVE, JSON.stringify({ items: this.B.items, n: this.n, size: this.size })); } catch (e) {} }
  solve() {                                              // il circuito è cambiato: si riparte da qui e il tempo riprende a scorrere
    var B = this.B, i, k;
    B.warn = {};
    for (k in B.items) if (B.items[k].t === 'GEN' && B.st[B.items[k].id]) B.st[B.items[k].id].e = 0;
    if (Object.keys(B.items).length) { Bench.prepare(B); for (i = 0; i < 4; i++) Bench.step(B, 1 / 240); } else B.net = null;
    this.save();
    this.kick();
  }
  change(f) {
    var k;
    if (this.fall) { cancelAnimationFrame(this.raf); this.fall = null; }
    f(this.B.items);
    this.peak = {}; this.flash = {};
    for (k in this.rest) if (!this.B.items[k] || this.B.items[k].t !== 'GEN') delete this.rest[k];
    for (k in this.press) if (!this.B.items[k] || this.B.items[k].t !== 'PB') delete this.press[k];
    for (k in this.pull) if (!this.B.items[k] || this.B.items[k].t !== 'EM') delete this.pull[k];
    for (k in this.click) if (!this.B.items[k] || this.B.items[k].t !== 'RL') delete this.click[k];
    for (k in this.warm) if (!this.B.items[k] || this.B.items[k].t !== 'HEAT') delete this.warm[k];
    this.solve();
  }
  // ---------------------------------------------------------------- il tempo che scorre
  count() { var n = 0, k, it = this.B.items; for (k in it) if (!/^(W|A|V|X2)$/.test(it[k].t)) n++; return n; }      // i pezzi veri, senza fili e strumenti: quelli che possono finire su una scheda
  burnt() { var B = this.B, n = 0, k; for (k in B.items) if ((B.st[B.items[k].id] || {}).burnt) n++; return n; }
  busy() {                                               // c'è qualcosa che si muove o sta per cambiare?
    var B = this.B, k, it, st;
    for (k in B.items) {
      it = B.items[k]; st = B.st[it.id] || {};
      if (it.t === 'AC' || (it.t === 'PB' && it.on) || st.burnT > 0) return true;
      if (it.t === 'MOT' && (Math.abs(st.v || 0) > 0.5 || Math.abs(this.spd[k] || 0) > 0.02)) return true;
      if (it.t === 'BUZ' && sounding(it, st)) return true;
      if (it.t === 'C' && Math.abs(st.i || 0) > 2e-5) return true;
      if (it.t === 'RL' && st.tm > 0) return true;                                                  // l'ancora sta per muoversi
      if (it.t === 'EM' && Math.abs((this.pull[k] || 0) - (Math.abs(st.i || 0) >= Bench.I_EM ? 1 : 0)) > 0.01) return true;      // la sferetta è in viaggio
      if (it.t === 'HEAT' && Math.abs((this.warm[k] || 0) - (st.p || 0)) > 0.02) return true;      // il filo si sta scaldando o raffreddando
    }
    return false;
  }
  sign() {
    var B = this.B, q = '', k, it, st, sub;
    for (k in B.items) {
      it = B.items[k]; st = B.st[it.id] || {}; sub = it.t === 'Q' ? ':c' : it.t === 'DV' ? ':b' : it.t === 'RL' ? ':k' : null;
      q += Math.round((st.i || 0) * 2e4) + ',' + Math.round((st.v || 0) * 50) + (st.burnt ? 'x' : '') + (sub ? Math.round(((B.st[it.id + sub] || {}).i || 0) * 2e4) : '') + (it.t === 'RL' && st.on ? 'k' : '') + ';';
    }
    return q + (B.warn && B.warn.short ? 'S' : '');
  }
  kick() {
    var self = this, B = this.B;
    if (this.live || this.fall) return;
    this.live = true; this.calm = 0; this.lastT = 0; this.lastSig = ''; this.shownSig = ''; this.shownT = 0; this.nb = this.burnt();
    function frame(now) {
      if (!self.live || self.fall) { self.live = false; return; }
      if (self.__host && !self.__host.isConnected) { self.live = false; beep(false); return; }
      var dt = self.lastT ? Math.min(50, now - self.lastT) : 16, n = Math.max(1, Math.min(12, Math.round(dt * 0.24))), i, k, it, st, q, redraw = false, loud = false;
      self.lastT = now;
      if (B.net) for (i = 0; i < n; i++) Bench.step(B, 1 / 240);
      for (k in B.items) {
        it = B.items[k]; st = B.st[it.id] || {};
        if (it.t === 'PB' && it.on) { self.press[k] = (self.press[k] || 0) - dt; if (self.press[k] <= 0) { it.on = false; delete self.press[k]; redraw = true; } }
        if (it.t === 'MOT') { q = Math.abs(st.v || 0) > 0.8 ? Math.max(-1.5, Math.min(1.5, (st.v || 0) / 6)) : 0; self.spd[k] = (self.spd[k] || 0) + (q - (self.spd[k] || 0)) * (1 - Math.exp(-dt / 320)); self.ang[k] = ((self.ang[k] || 0) + self.spd[k] * dt * 0.028) % 6.2832; }
        if (it.t === 'BUZ' && !it.mute && sounding(it, st)) loud = true;
        if (it.t === 'EM') { q = Math.abs(st.i || 0) >= Bench.I_EM ? 1 : 0; self.pull[k] = (self.pull[k] || 0) + (q - (self.pull[k] || 0)) * (1 - Math.exp(-dt / (q ? 60 : 110))); if (Math.abs(self.pull[k] - q) < 0.004) self.pull[k] = q; }
        if (it.t === 'HEAT') self.warm[k] = (self.warm[k] || 0) + ((st.p || 0) - (self.warm[k] || 0)) * (1 - Math.exp(-dt / 600));
        if (it.t === 'RL') { q = self.click[k] || (self.click[k] = { on: !!st.on, n: 0, t: 0 }); if (q.on !== !!st.on) { q.on = !!st.on; q.n = now - q.t < 350 ? q.n + 1 : 1; q.t = now; } }      // quanti scatti uno dopo l'altro: così si riconosce un relè che vibra
      }
      beep(loud);
      if (self.burnt() !== self.nb) { self.nb = self.burnt(); redraw = true; }
      q = self.sign();
      self.calm = q === self.lastSig ? self.calm + 1 : 0; self.lastSig = q;
      if (redraw) { self.shownSig = q; self.shownT = now; self.setState({ rev: self.state.rev + 1 }); }
      else { self.paint(now); if (q !== self.shownSig && now - self.shownT > 150) { self.shownSig = q; self.shownT = now; self.setState({ tick: self.state.tick + 1 }); } }
      if (self.calm > 50 && !self.busy()) { self.live = false; if (q !== self.shownSig) self.setState({ tick: self.state.tick + 1 }); return; }
      self.raf = requestAnimationFrame(frame);
    }
    this.raf = requestAnimationFrame(frame);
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
  push(k) { var it = this.B.items[k]; if (!it || it.t !== 'PB') return; it.on = true; this.press[k] = 1500; this.kick(); this.setState({ sel: k, rev: this.state.rev + 1 }); }
  tap(tag, pt, ray) {
    var st = this.state, B = this.B, self = this;
    audio(true);                                         // il primo tocco dà il permesso di suonare
    if (st.look) return;
    var k = (tag && B.items[tag] ? tag : null) || (st.tool ? null : this.tubeAt(ray)) || nearest(pt);      // con un attrezzo in mano il tubo trasparente non copre i lati che gli stanno dietro
    if (!k) { if (st.sel) this.setState({ sel: null }); return; }
    if (B.items[k] && B.items[k].t === 'X2') k = B.items[k].of;      // la seconda metà di un pezzo a tre piedini
    var it = B.items[k];
    if (st.tool === 'X') { if (it) { this.change(function (m) { wipe(m, k); }); this.setState({ sel: null, rev: st.rev + 1 }); } return; }
    if (st.tool && (!it || it.t !== st.tool)) {
      var t = st.tool, id = 'e' + (this.n++), k0 = k;
      var len = span({ t: t }), j;
      if (len > 1) {                                       // servono tre punti in fila (quattro per il relè): da questo lato in avanti, oppure arrivando qui da prima
        var mine = {}; for (j = 0; j < span(it); j++) mine[nextN(k, j)] = 1;      // i lati che si liberano togliendo quello che c'è sotto il dito
        var room = function (q) { var z, e2; if (!q) return false; for (z = 0; z < len; z++) { e2 = nextN(q, z); if (!e2 || !Bench.keyOK(e2) || !fits(e2, self.size) || (B.items[e2] && !mine[e2])) return false; } return true; };
        k0 = null;
        if (!(it && it.t === 'X2')) for (j = 0; j < (wide(it) ? 1 : len) && !k0; j++) if (room(prevN(k, j))) k0 = prevN(k, j);      // al posto di un altro pezzo lungo si parte dallo stesso lato
        if (!k0) { this.note = 'A questo pezzo servono ' + (len > 2 ? 'quattro' : 'tre') + ' punti in fila liberi: prova più in là, o allarga il banco.'; this.setState({ sel: null, tick: st.tick + 1 }); return; }
        this.note = null;
        this.change(function (m) { wipe(m, k); m[k0] = make(t, id); for (j = 1; j < len; j++) m[nextN(k0, j)] = { id: hold(id, j), t: 'X2', of: k0 }; });
        this.setState({ sel: k0, rev: st.rev + 1 });
        return;
      }
      this.change(function (m) { wipe(m, k); m[k] = make(t, id); });
      this.setState({ sel: t === 'W' ? null : k, rev: st.rev + 1 });
      return;
    }
    if (!it) { if (st.sel) this.setState({ sel: null }); return; }
    if (it.t === 'SW') { this.change(function (m) { m[k].on = !m[k].on; }); this.setState({ sel: k, rev: st.rev + 1 }); return; }
    if (it.t === 'PB') { this.push(k); return; }
    if (it.t === 'DV') { this.change(function (m) { m[k].pos = m[k].pos === 2 ? 1 : 2; }); this.setState({ sel: k, rev: st.rev + 1 }); return; }
    if (it.t === 'GEN' && st.sel === k) { this.drop(k); return; }
    this.setState({ sel: st.sel === k ? null : k });
  }
  // ---------------------------------------------------------------- la caduta del magnete, al rallentatore
  drop(k) {
    var self = this, B = this.B, it = B.items[k];
    if (!it || it.t !== 'GEN') return;
    if (this.fall) { cancelAnimationFrame(this.raf); this.fall = null; }
    this.live = false; cancelAnimationFrame(this.raf);
    if (!B.net) Bench.prepare(B);
    var f = this.fall = fallIn(B, it.id, turns(it), it.dir, this.flash = {}), gs = B.st[it.id]; f.k = k; f.last = 0; f.shown = 0;
    delete this.rest[k]; delete this.peak[k];
    function done() {
      self.rest[k] = f.s.x; self.peak[k] = f.fruit();
      self.fall = null; gs.e = 0; self.solve();
      self.setState({ tick: self.state.tick + 1, rev: self.state.rev + 1 });
    }
    if (STILL) { while (!f.s.end && !f.bounce) f.run(0.05); f.settle(); done(); return; }      // chi ha chiesto meno movimento vede subito il risultato
    function frame(now) {
      if (self.fall !== f) return;
      if (!self.__host || !self.__host.isConnected) { self.fall = null; return; }
      if (window.__lovNow != null) now = window.__lovNow;                       // per filmare la caduta un fotogramma alla volta
      var dt = f.last ? Math.max(0, Math.min(34, now - f.last)) : 16; f.last = now;
      f.run(dt / 1000 * (f.bounce ? 1 / 7 : Magnete.pace(f.s.x)));
      if (f.bounce && !f.b0) f.b0 = now;
      if (f.b0 && now - f.b0 > 2400) f.settle();           // dopo qualche rimbalzo basta: si ferma dov'è l'equilibrio
      if (f.s.end) { done(); return; }
      self.paint(now);
      if (now - f.shown > 90) { f.shown = now; self.setState({ tick: self.state.tick + 1 }); }
      self.raf = requestAnimationFrame(frame);
    }
    this.setState({ sel: k, tick: this.state.tick + 1 });
    this.raf = requestAnimationFrame(frame);
  }
  paint(now) {                                           // luci, trattini, magneti ed eliche: quello che si muove senza ridisegnare
    var B = this.B, k, x;
    if (!window.LOV3D || !this.__ok) return;
    var L = lights(B, now || performance.now(), this.warm), g = this.glow || (this.glow = {});
    if (this.fall) { for (k in L) if (k.charAt(0) === 'L') { g[k] = Math.max(L[k], (g[k] || 0) * 0.9); L[k] = g[k] > 0.03 ? g[k] : 0; } }   // il lampo dura un attimo di più, come nell'occhio
    else this.glow = {};
    LOV3D.set(L);
    for (k in B.items) {
      if (B.items[k].t === 'GEN') { x = this.fall && this.fall.k === k ? this.fall.s.x : (this.rest[k] == null ? Magnete.TOP : this.rest[k]); LOV3D.move('M' + k, 0, 0, (x - Magnete.TOP) * UNIT); }
      if (B.items[k].t === 'MOT') LOV3D.turn('P' + k, this.ang[k] || 0);
      if (B.items[k].t === 'EM') { x = this.pull[k] || 0; var hz = k.charAt(0) === 'h'; LOV3D.move('E' + k, (hz ? 0 : -EMX) * x, (hz ? -EMX : 0) * x, EMZ * x + 2.6 * Math.sin(Math.PI * x)); }      // la sferetta sale ad arco fin sopra il bullone
      if ((B.items[k].t === 'V' || B.items[k].t === 'A') && ((now || 0) - (this.wrote[k] || 0) > 110 || !now)) { this.wrote[k] = now || 0; LOV3D.write('W' + k, reading(B.items[k], B.st[B.items[k].id] || {})); }      // il numero cambia al più nove volte al secondo: si deve poter leggere
    }
  }
  wave(it) {                                             // che cosa ha fatto la corrente di un pezzo nell'ultima onda intera; niente se non c'è un'alternata, o se la corrente sta ferma
    var B = this.B, w = this.alt ? B.win.last[it.id] : null, u = it.t === 'V' ? 1 / Bench.G_VM : 1, lo, hi;
    if (!w) return null;
    lo = w[0] * u; hi = w[1] * u;
    return hi - lo > (it.t === 'V' ? 0.5 : 0.002) ? { lo: lo, hi: hi, max: Math.max(-lo, hi) } : null;
  }
  // ---------------------------------------------------------------- che cosa non va, detto in chiaro
  diagnose(ma) {
    var B = this.B, k, it, st, src = 0, bat = null, n = 0, led, vf, r = null, coil = false, live = false, dark = false, alt = this.alt, w, aw = null, now;
    for (k in B.items) {
      it = B.items[k]; n++;
      if (it.t === 'AC') { w = this.wave(it); if (w && (!aw || w.max > aw.max)) aw = w; }
      if (it.t === 'BAT' || it.t === 'AC' || it.t === 'GEN' || it.t === 'SOL') src++;
      if (it.t === 'BAT' && (!bat || it.v > bat.v)) bat = it;
      if (it.t === 'GEN') coil = true;
      if (it.t === 'SOL' && (it.sun | 0) === 2) dark = true; else if (it.t === 'BAT' || it.t === 'AC' || it.t === 'SOL') live = true;      // una sorgente che spinge anche senza far niente
    }
    for (k in B.items) {
      it = B.items[k]; st = B.st[it.id] || {};
      if (st.burnt) return { title: it.t === 'FUSE' ? 'Il fusibile è saltato' : it.t === 'LED' ? 'Un LED si è bruciato' : 'Una lampadina si è bruciata', text: it.t === 'FUSE' ? 'Ha interrotto una corrente più forte dei 500 mA che regge, e ha protetto tutto il resto. Trova la causa, poi toccalo e cambialo.' : 'È passata troppa corrente. Toccalo per capire perché e cambiarlo.', warn: true };
    }
    for (k in B.items) {
      it = B.items[k]; st = B.st[it.id] || {};
      w = this.wave(it);
      if (it.t === 'LED' && w && w.max > Bench.I_LED) return { title: 'Troppa corrente nel LED', text: 'A ogni onda ne passano fino a ' + Math.round(w.max * 1000) + ' mA, e ne regge 30. Mettigli una resistenza in fila, per esempio da 470 Ω.', warn: true };
      if (it.t === 'LED' && !w && Math.abs(st.i || 0) > Bench.I_LED) return { title: 'Troppa corrente nel LED', text: 'Ne passano ' + Math.round(Math.abs(st.i) * 1000) + ' mA e ne regge 30: tra un attimo si brucia. Mettigli una resistenza in fila, per esempio da 470 Ω.', warn: true };
      if (it.t === 'LAMP' && (st.p || 0) > 2 * Bench.P_LAMP) return { title: 'La lampadina è sotto sforzo', text: 'È fatta per ' + fmt('LAMP', it.v) + ' e ne riceve ' + num(Math.abs(st.v), 1) + ': tra un attimo si brucia.', warn: true };
    }
    for (k in B.items) {
      it = B.items[k]; st = B.st[it.id] || {}; w = this.wave(it);
      if (alt) {                                         // con l'alternata nessuno è «al contrario»: contano gli estremi dell'onda, non l'istante
        if (r || !w) continue;
        if (it.t === 'V' && meterPlace(B, k) === 'ser') r = { title: 'Il tuo circuito', text: 'Il voltmetro è in fila e fa da tappo: lascia passare quasi niente, e tutto il resto resta spento. Mettilo a cavallo di un pezzo.' };
        if ((it.t === 'RL' && w.max < Bench.I_PULL) || (it.t === 'EM' && w.max < Bench.I_EM)) r = { title: 'Il tuo circuito', text: (it.t === 'RL' ? 'Alla bobina del relè arrivano al massimo ' : 'Nell’elettrocalamita passano al massimo ') + under(w.max, it.t === 'RL' ? 20 : 80) + ' mA: ' + (it.t === 'RL' ? 'per scattare gliene servono 20. Dalle più tensione.' : 'per sollevare la sferetta ne servono 80. Alza la tensione.') };
        continue;
      }
      if ((it.t === 'LED' || it.t === 'D') && Math.abs(st.i || 0) < 1e-4) {
        vf = (st.v || 0) * it.dir;
        if (vf < -0.8 && !r) r = { title: 'Il tuo circuito', text: (it.t === 'LED' ? 'Un LED' : 'Un diodo') + ' è montato al contrario e blocca la corrente. Toccalo e premi Gira.' };
        led = Bench.vonOf(it);
        if (it.t === 'LED' && vf > 0.4 && vf < led - 0.02 && !r) r = { title: 'Il tuo circuito', text: 'Al LED ' + it.col + ' servono almeno ' + num(led, 1) + ' V e gliene arrivano ' + num(vf, 1) + '. Usa una pila più forte, o mettine due in fila.' };
      }
      if (it.t === 'BUZ' && (st.v || 0) * it.dir < -2 && !r) r = { title: 'Il tuo circuito', text: 'Il cicalino è al contrario: ha un + e un −. Toccalo e premi Gira.' };
      if (it.t === 'V' && Math.abs(st.v || 0) > 0.5 && !r && meterPlace(B, k) === 'ser') r = { title: 'Il tuo circuito', text: 'Il voltmetro è in fila e fa da tappo: lascia passare quasi niente, e tutto il resto resta spento. Mettilo a cavallo di un pezzo.' };
      if (it.t === 'RL' && !st.on && Math.abs(st.i || 0) > 0.002 && !r) r = { title: 'Il tuo circuito', text: 'Alla bobina del relè arrivano ' + under(Math.abs(st.i), 20) + ' mA: per scattare gliene servono 20. Dalle più tensione.' };
      if (it.t === 'EM' && Math.abs(st.i || 0) > 0.002 && Math.abs(st.i) < Bench.I_EM && !r) r = { title: 'Il tuo circuito', text: 'Nell’elettrocalamita passano ' + under(Math.abs(st.i), 80) + ' mA: troppo pochi per sollevare la sferetta. Usa una pila più forte.' };
    }
    if (r) return r;
    if (dark && !live && !coil) return { title: 'Il tuo circuito', text: 'La cella solare è al buio e non spinge niente. Toccala e riportala al sole.' };      // inutile raccontare chi sta in fila con chi, se nessuno spinge
    for (k in B.items) { it = B.items[k]; if (it.t === 'Q') { var qi = ((B.st[it.id + ':c'] || {}).i || 0), qb = ((B.st[it.id] || {}).i || 0); if (qi > 0.001) return { title: 'Il tuo circuito', text: 'Il transistor conduce: ' + num(qb * 1000, 1) + ' mA in base comandano ' + Math.round(qi * 1000) + ' mA tra collettore ed emettitore. Togli la corrente di base e si spegne tutto.' }; } }
    var tale = this.tale || story(B), tx = tale.lines[0] || '';
    if (aw) ma = aw.max * 1000;                          // con l'alternata conta la cresta dell'onda, non l'istante
    now = (aw ? 'fino a ' : '') + Math.round(ma) + ' mA';
    if (tx) { if (tale.lines[1] && (tx + tale.lines[1]).length < 150) tx += ' ' + tale.lines[1]; else if (ma > 0.5 && tx.length < 118) tx += ' Scorrono ' + now + '.'; return { title: 'Il tuo circuito', text: tx, warn: !!tale.clash }; }
    if (!src) return { title: 'Il tuo circuito', text: 'Manca chi spinge la corrente: aggiungi una pila e chiudi l’anello.' };
    if (ma > 0.5) return { title: 'Il tuo circuito', text: aw ? 'L’anello è chiuso: la corrente va avanti e indietro, ' + now + '. Tocca un pezzo per vedere che cosa gli succede.' : 'L’anello è chiuso: scorrono ' + now + '. Tocca un pezzo per misurarlo, cambiarlo o aprire la sua scheda.' };
    if (coil && !live) return { title: 'Il tuo circuito', text: 'Tocca la bobina e lascia cadere il magnete: la corrente scorre solo mentre attraversa le spire.' };
    return { title: 'Il tuo circuito', text: 'La corrente non scorre: il percorso dal + al − non è chiuso, oppure un interruttore è aperto.' };
  }
  renderVals() {
    var st = this.state, B = this.B, self = this, v = {}, sel = st.sel && B.items[st.sel] ? st.sel : null, it = sel ? B.items[sel] : null, s = it ? (B.st[it.id] || {}) : null;
    var n = Object.keys(B.items).length, k, bat = null, gen = null, sol = null, fall = this.fall, look = st.look && B.items[st.look] ? st.look : null, acts = [];
    this.alt = false;
    for (k in B.items) { if (B.items[k].t === 'AC') this.alt = true; if ((B.items[k].t === 'BAT' || B.items[k].t === 'AC') && !bat) bat = B.items[k]; if (B.items[k].t === 'GEN' && !gen) gen = k; if (B.items[k].t === 'SOL' && !sol) sol = B.items[k]; }
    var w = it ? this.wave(it) : null, upto = w ? 'fino a ' : '';
    var coil = function (q) {                            // quello che segnano gli strumenti per una bobina: dal vivo se sta cadendo, altrimenti i picchi dell'ultima caduta
      var g = B.st[B.items[q].id] || {}, pk = self.peak[q];
      return fall && fall.k === q ? [Math.abs(g.v || 0), Math.abs(g.i || 0) * 1000] : pk ? [pk.v, pk.i * 1000] : [Math.abs(g.v || 0), Math.abs(g.i || 0) * 1000];
    };
    var volts, ma, rd;
    if (it && it.t === 'GEN') { rd = coil(sel); volts = rd[0]; ma = rd[1]; }
    else if (it && it.t === 'Q') { rd = B.st[it.id + ':c'] || {}; volts = Math.abs(rd.v || 0); ma = Math.abs(rd.i || 0) * 1000; }
    else if (it) { volts = Math.abs(it.t === 'BAT' ? it.v - Math.abs(s.i || 0) * Bench.rint(it) : (s.v || 0)); ma = Math.abs(s.i || 0) * 1000; }
    else if (bat) { volts = Math.abs(bat.t === 'AC' ? (B.st[bat.id] || {}).v || 0 : bat.v); ma = Math.abs((B.st[bat.id] || {}).i || 0) * 1000; }
    else if (sol) { volts = Math.abs((B.st[sol.id] || {}).v || 0); ma = Math.abs((B.st[sol.id] || {}).i || 0) * 1000; }
    else if (gen) { rd = coil(gen); volts = rd[0]; ma = rd[1]; }
    else { volts = 0; ma = 0; }
    var vt = (Math.min(99.9, volts)).toFixed(1), at = String(Math.min(999, Math.round(ma)));
    v.vDigits = lcd((vt.length < 4 ? ' ' : '') + vt); v.aDigits = lcd(('   ' + at).slice(-3));
    v.aUnit = 'mA';
    v.vAria = 'Tensione: ' + vt.replace('.', ',') + ' volt'; v.aAria = 'Corrente: ' + at + ' milliampere';
    v.sizeLabel = NX + ' × ' + NY; v.sizeAria = 'Banco da ' + NX + ' per ' + NY + ' punti. Tocca per cambiare grandezza';
    v.grow = function () {
      var i = (self.size + 1) % SIZES.length, q, okk;
      for (;;) { okk = true; for (q in B.items) if (!fits(q, i)) okk = false; if (okk) break; i = (i + 1) % SIZES.length; }
      if (i === self.size) { self.note = 'Per rimpicciolire il banco togli prima i pezzi più lontani.'; self.setState({ tick: st.tick + 1 }); return; }
      self.note = null; self.size = i; setSize(i); self.save(); self.setState({ rev: st.rev + 1 });
    };
    var act = function (label, pick, o) { o = o || {}; acts.push({ label: label, pick: pick, aria: o.aria || label, flex: o.main ? '1 1 0' : 'none', pad: o.main ? '0 8px' : '0 11px', font: o.main ? '700 17px/20px' : '600 16px/20px',
      bg: o.main ? 'linear-gradient(180deg,#FFD84A,#F7BB00)' : OFF, fg: o.main ? '#1A1300' : '#F4F2EC', bd: o.main ? '#FFE38A' : 'rgba(255,255,255,.13)', sh: o.main ? 'inset 0 1px 0 rgba(255,255,255,.6),0 2px 0 #8C6A00' : SHOFF, ml: o.right ? 'auto' : '0' }); };
    var cycle = function (list, cur, set) { return function () { var q = list.indexOf(cur); self.change(function (m) { set(m[sel], list[(q + 1) % list.length]); }); self.setState({ rev: self.state.rev + 1 }); }; };
    var flip = function () { self.change(function (m) { m[sel].dir = -m[sel].dir; }); self.setState({ rev: self.state.rev + 1 }); };
    v.warn = false; v.hasLook = false; v.info = [];
    var tale = this.tale = story(B), mine = sel ? tale.by[sel] : null;
    if (look) {
      it = B.items[look];
      v.title = NAME[it.t]; v.text = ''; v.info = (INFO[it.t] || []).map(function (q) { return { k: q[0], t: q[1] }; });
      act('Torna al banco', function () { self.setState({ look: null }); }, { main: true });
    }
    else if (B.warn && B.warn.short) {
      var amm = false; for (k in B.items) if (B.items[k].t === 'A' && Math.abs((B.st[B.items[k].id] || {}).i || 0) > 2) amm = true;
      v.title = 'Cortocircuito'; v.warn = true;
      v.text = tale.clash || (amm ? 'L’amperometro è quasi un filo: messo così unisce il + e il − della pila senza niente che freni la corrente. Va in fila con un carico, mai a cavallo.' : 'La corrente va dal + al − senza incontrare niente che la freni: la pila si scalda e si scarica in fretta. Metti un carico sul percorso, oppure un fusibile che salti al posto suo.'); if (it) act('Togli', function () { self.change(function (m) { wipe(m, sel); }); self.setState({ sel: null, rev: st.rev + 1 }); }); }
    else if (it) {
      var mA = Math.round((w && it.t !== 'V' ? w.max : Math.abs(s.i || 0)) * 1000), vv = num(w && it.t === 'R' ? w.max * it.v : Math.abs(s.v || 0), 1), fl = Math.round((this.flash[it.id] || 0) * 1000), vf = (s.v || 0) * (it.dir || 1);
      v.title = NAME[it.t]; v.hasLook = true;
      if (s.burnt) act('Cambia', function () { B.st[it.id].burnt = false; B.st[it.id].burnT = 0; self.solve(); self.setState({ rev: st.rev + 1 }); }, { main: true, aria: 'Cambia il pezzo con uno nuovo' });
      switch (it.t) {
        case 'BAT':
          v.text = mA ? 'Spinge ' + mA + ' mA nel circuito, dal polo + verso il −.' : 'Tiene ' + fmt('BAT', it.v) + ' tra i poli, ma il percorso non è chiuso: niente corrente.';
          act(fmt('BAT', it.v), cycle(VALS.BAT, it.v, function (x, q) { x.v = q; }), { aria: 'Cambia la tensione della pila' }); act('Gira', flip); break;
        case 'AC':
          v.text = 'Scambia il + e il − una volta al secondo: la corrente va avanti e indietro. Un LED si accende solo per metà del tempo.';
          act(fmt('AC', it.v), cycle(VALS.AC, it.v, function (x, q) { x.v = q; }), { aria: 'Cambia la tensione' }); break;
        case 'GEN':
          var pk = this.peak[sel], falling = !!(fall && fall.k === sel); v.text = fallSay(pk, turns(it), falling);
          act(falling ? 'Sta cadendo' : pk ? 'Di nuovo' : 'Lascia cadere', function () { self.drop(sel); }, { main: true });
          act(turns(it) + ' spire', cycle(VALS.GEN, turns(it), function (x, q) { x.v = q; }), { aria: 'Cambia il numero di spire' }); act('Gira', flip); break;
        case 'R':
          v.text = mA ? 'Frena la corrente: ne passano ' + upto + mA + ' mA e ai suoi capi cadono ' + upto + vv + ' V. Più ohm, meno corrente.' : 'Frena la corrente. Per ora non ne passa.';
          act(fmt('R', it.v), cycle(VALS.R, it.v, function (x, q) { x.v = q; }), { aria: 'Cambia il valore della resistenza' }); break;
        case 'POT':
          v.text = 'Una resistenza che regoli tu: ora vale ' + fmt('POT', it.v) + (mA ? ' e lascia passare ' + upto + mA + ' mA.' : '.') + ' Cambiala e guarda la luce alzarsi o abbassarsi.';
          act(fmt('POT', it.v), cycle(VALS.POT, it.v, function (x, q) { x.v = q; }), { aria: 'Gira la manopola' }); break;
        case 'LAMP':
          v.text = s.burnt ? 'Bruciata: è fatta per ' + fmt('LAMP', it.v) + ' e ne ha ricevuti troppi. Cambiala e abbassa la tensione.' : mA ? 'Passano ' + mA + ' mA: ' + (s.p > 1 ? 'troppa luce, sta per bruciarsi!' : s.p > 0.35 ? 'luce piena.' : s.p > 0.08 ? 'luce debole.' : 'troppo pochi per fare luce.') : fl ? 'Ha fatto un lampo: ' + fl + ' mA mentre il magnete attraversava la bobina.' : 'Spenta: di qui non passa corrente.';
          act(fmt('LAMP', it.v), cycle(VALS.LAMP, it.v, function (x, q) { x.v = q; }), { aria: 'Cambia il tipo di lampadina' }); break;
        case 'LED':
          v.text = s.burnt ? 'Bruciato: senza una resistenza in fila è passata troppa corrente. Cambialo e mettigli accanto una resistenza.' : mA > 30 ? 'Troppa corrente: ' + mA + ' mA, e ne regge 30. Brilla fortissimo, ma tra un attimo si brucia!' : mA ? 'Acceso con ' + mA + ' mA. La resistenza in fila lo tiene sotto i 30 che può reggere.' : fl ? 'Ha fatto un lampo da ' + fl + ' mA. Si accende solo in metà dell’impulso: la corrente lo attraversa in un verso solo.' : this.alt ? 'Spento: le onde non arrivano ai ' + num(Bench.vonOf(it), 1) + ' V che gli servono, oppure l’anello è aperto.' : vf < -0.8 ? 'Spento: è al contrario. La corrente lo attraversa in un verso solo: premi Gira.' : vf > 0.4 ? 'Spento: gli arrivano ' + num(vf, 1) + ' V e per accendersi ne vuole ' + num(Bench.vonOf(it), 1) + '.' : gen && !bat && !sol ? 'Spento. Con la bobina fa solo un lampo, mentre il magnete attraversa le spire: tocca la bobina e lascialo cadere.' : 'Spento: di qui non arriva corrente. Controlla che l’anello sia chiuso.';
          act(it.col, cycle(LCOL, it.col, function (x, q) { x.col = q; }), { aria: 'Cambia il colore del LED' }); act('Gira', flip); break;
        case 'D':
          v.text = mA ? 'Lascia passare ' + mA + ' mA e si tiene per sé 0,7 V.' : vf < -0.5 && !this.alt ? 'Blocca: la corrente prova a entrare dal lato della fascia chiara, e da lì non passa.' : 'Una valvola: la corrente passa solo verso il lato con la fascia chiara.';
          act('Gira', flip); break;
        case 'DV': v.text = 'Il contatto di mezzo ora tocca il lato ' + (it.pos === 2 ? '2' : '1') + ': la corrente può passare solo da lì. Toccalo sul banco per scambiarlo.'; break;
        case 'Q':
          var qb = Math.max(0, s.i || 0), qcs = B.st[it.id + ':c'] || {}, qi = Math.max(0, qcs.i || 0);
          v.text = qi > 0.0005 ? 'Acceso: ' + (qb * 1000 < 0.95 ? num(qb * 1000, 1) : Math.round(qb * 1000)) + ' mA in base aprono la strada a ' + Math.round(qi * 1000) + ' mA tra collettore ed emettitore' + (Math.abs(qcs.v || 0) < 0.3 ? ': è tutto aperto.' : '.') : qb > 2e-5 ? 'In base entra corrente, ma dal collettore non ne arriva: manca il carico, o il percorso è aperto.' : 'Spento: in base (B) non entra corrente, e tra collettore (C) ed emettitore (E) non passa niente.';
          act('Gira', flip); break;
        case 'SW': v.text = it.on ? 'Chiuso: la corrente passa. Toccalo sul banco per aprirlo.' : 'Aperto: il percorso è interrotto. Toccalo sul banco per chiuderlo.'; break;
        case 'PB': v.text = it.on ? 'Premuto: la corrente passa finché resta giù.' : 'Rilasciato: il percorso è aperto. Toccalo sul banco per premerlo: torna su da solo, come un campanello.'; act('Premi', function () { self.push(sel); }, { main: true }); break;
        case 'C':
          v.text = Math.abs(s.i || 0) > 2e-4 ? (Math.abs(s.vc || 0) < Math.abs(s.v || 0) - 0.01 || (s.i * s.v) > 0 ? 'Si sta caricando' : 'Si sta scaricando') + ': ora è a ' + num(Math.abs(s.vc || 0), 1) + ' V e passano ' + Math.max(1, mA) + ' mA, sempre meno.' : Math.abs(s.vc || 0) > 0.2 ? 'Carico a ' + num(Math.abs(s.vc), 1) + ' V: un piccolo serbatoio. Apri l’interruttore della pila e guarda la luce spegnersi piano.' : 'Scarico. Mettilo accanto a una luce, in parallelo: quando togli la pila la tiene accesa ancora un po’.';
          act(fmt('C', it.v), cycle(VALS.C, it.v, function (x, q) { x.v = q; }), { aria: 'Cambia la capacità' }); break;
        case 'BUZ':
          v.text = sounding(it, s) ? 'Suona: gli arrivano ' + vv + ' V e consuma ' + mA + ' mA.' : (s.v || 0) * it.dir < -2 && !this.alt ? 'Muto: è al contrario. Ha un + e un −: premi Gira.' : 'Muto: per suonare gli servono almeno 2,5 V dal lato del +.';
          act(it.mute ? 'Suono: no' : 'Suono: sì', function () { self.change(function (m) { m[sel].mute = !m[sel].mute; }); self.setState({ tick: st.tick + 1 }); }, { aria: 'Accendi o spegni il suono' }); act('Gira', flip); break;
        case 'MOT': v.text = Math.abs(s.v || 0) > 0.8 ? 'Gira con ' + vv + ' V e ' + mA + ' mA. Più volt, più veloce; scambia i poli della pila e gira all’indietro.' : 'Fermo: gli serve corrente per girare.'; break;
        case 'FUSE': v.text = s.burnt ? 'Saltato: è passata più corrente dei 500 mA che regge. Si è sacrificato per proteggere il resto: togli la causa e cambialo.' : 'Un filo sottile che regge fino a 500 mA' + (mA ? ': ora ne passano ' + upto + mA + '.' : '.') + ' Se la corrente esagera, fonde e apre il circuito.'; break;
        case 'LDR':
          v.text = it.dark ? 'Al buio frena molto: 20 kΩ' + (mA ? ', passano appena ' + mA + ' mA.' : ', non passa quasi niente.') : 'Alla luce frena poco: 300 Ω' + (mA ? ', passano ' + mA + ' mA.' : '.') + ' Coprila e guarda che cosa cambia.';
          act(it.dark ? 'Al buio' : 'Alla luce', function () { self.change(function (m) { m[sel].dark = !m[sel].dark; }); self.setState({ rev: st.rev + 1 }); }, { aria: 'Copri o scopri la fotoresistenza' }); break;
        case 'SOL':
          var sn = it.sun | 0;
          v.text = sn === 2 ? 'Al buio non produce niente: è la luce a mettere in moto le cariche. Riportala al sole.'
            : sn === 1 ? 'Con le nuvole la tensione c’è ancora, ma la corrente è poca' + (mA ? ': ' + mA + ' mA.' : '.') + ' Basta per un LED, non per un motorino.'
            : mA ? 'Al sole spinge ' + mA + ' mA e ai suoi capi restano ' + vv + ' V. Più corrente le chiedi, più la tensione cala.' : 'Al sole tiene 5 V tra i poli, ma il percorso non è chiuso: niente corrente.';
          act(SUNS[sn], function () { self.change(function (m) { m[sel].sun = ((m[sel].sun | 0) + 1) % 3; }); self.setState({ rev: self.state.rev + 1 }); }, { aria: 'Cambia la luce che arriva sulla cella' }); act('Gira', flip); break;
        case 'NTC':
          v.text = it.hot ? 'Da caldo frena poco: 800 Ω' + (mA ? ', passano ' + mA + ' mA.' : '.') + ' È così che un termostato sente la temperatura.'
            : 'A freddo frena molto: 10 kΩ' + (Math.abs(s.i || 0) > 5e-5 ? ', passa appena ' + num(Math.abs(s.i) * 1000, 1) + ' mA.' : '.') + ' Scaldalo e guarda che cosa cambia.';
          act(it.hot ? 'Caldo' : 'Freddo', function () { self.change(function (m) { m[sel].hot = !m[sel].hot; }); self.setState({ rev: st.rev + 1 }); }, { aria: 'Scalda o raffredda il termistore' }); break;
        case 'HEAT':
          var hw = Math.abs(s.p || 0);
          v.text = hw >= 2 ? 'Rovente: ' + num(hw, 1) + ' watt diventano calore. Frenando la corrente il filo si scalda: è l’effetto Joule di phon e tostapane.'
            : hw >= 0.3 ? 'Tiepido: ' + num(hw, 1) + ' watt. Con il doppio dei volt passa il doppio della corrente, e il calore diventa quattro volte tanto.'
            : mA ? 'Passano ' + mA + ' mA: troppo pochi per scaldarlo davvero. Prova con una pila più forte.' : 'Freddo: di qui non passa corrente.';
          break;
        case 'EM':
          v.text = Math.abs(s.i || 0) >= Bench.I_EM ? 'Attira: con ' + mA + ' mA la bobina diventa una calamita e tiene su la sferetta. Togli la corrente e la lascia cadere.'
            : mA ? 'Passano ' + under(Math.abs(s.i || 0), 80) + ' mA: una calamita troppo debole per sollevare la sferetta. Gliene servono 80: usa una pila più forte.'
            : 'Un bullone di ferro avvolto di filo di rame. Senza corrente non attira niente, e la sferetta resta giù.';
          break;
        case 'RL':
          var kc = Math.round(Math.abs((B.st[it.id + ':k'] || {}).i || 0) * 1000), ck = this.click[sel], buzz = !!ck && ck.n >= 3 && performance.now() - ck.t < 400;
          v.text = buzz ? 'Vibra: appena scatta si toglie la corrente da solo, rilascia e ricomincia. Così suonavano i vecchi campanelli.'
            : s.on ? 'Scattato: ' + mA + ' mA nella bobina tirano giù l’ancora e il contatto si ' + (it.nc ? 'apre.' : 'chiude' + (kc ? ': di là passano ' + kc + ' mA.' : '.'))
            : mA ? 'Alla bobina arrivano ' + under(Math.abs(s.i || 0), 20) + ' mA: per scattare gliene servono 20. Dalle più tensione.'
            : 'A riposo: senza corrente nella bobina il contatto resta ' + (it.nc ? 'chiuso' + (kc ? ' e fa passare ' + kc + ' mA.' : '.') : 'aperto.') + ' Bobina e contatto sono due circuiti separati.';
          act(it.nc ? 'A riposo: chiuso' : 'A riposo: aperto', function () { self.change(function (m) { m[sel].nc = !m[sel].nc; }); self.setState({ rev: st.rev + 1 }); }, { aria: 'Scegli se il contatto a riposo è aperto o chiuso' }); break;
        case 'V':
          var rv = reading(it, s), vx = (s.v || 0) * it.dir, where = Math.abs(vx) < 0.005 ? '' : meterPlace(B, sel);
          v.text = !where ? 'Segna zero: tra i due puntali non c’è differenza di tensione. Mettilo a cavallo di un pezzo in cui passa corrente.'
            : where === 'ser' ? 'Segna ' + rv + ', ma messo in fila fa da tappo: non lascia passare quasi niente. Va a cavallo di un pezzo, in parallelo.'
            : where === 'open' ? 'Segna ' + rv + ': ai capi di un interruttore aperto si ritrova tutta la tensione che nessun altro pezzo sta usando.'
            : vx < 0 ? 'Segna ' + rv + ': il meno dice che il puntale rosso sta sul lato più basso. Premi Gira per scambiarli.'
            : 'Segna ' + rv + ' tra i suoi puntali. Sta a cavallo del pezzo, in parallelo, e non disturba: lo attraversa pochissima corrente.';
          act('Gira', flip); break;
        case 'A':
          var ra = reading(it, s), ax = (s.i || 0) * it.dir;
          v.text = Math.abs(ax) < 5e-5 ? 'Segna zero: di qui non passa corrente. Va messo in fila, sul percorso: la corrente lo deve attraversare.'
            : ax < 0 ? 'Segna ' + ra + ': il meno dice che la corrente entra dal puntale nero. Premi Gira per scambiarli.'
            : 'Segna ' + ra + ': tutta la corrente che passa in questo punto. Sta in fila, sul percorso; per la corrente è come un filo.';
          act('Gira', flip); break;
        default: v.text = 'Un filo collega due punti senza frenare la corrente.';
      }
      var wt = w && !s.burnt ? waveText(it, w, this.warm[sel]) : null;
      if (wt) v.text = wt;
      else if (mine && !s.burnt && (it.t === 'BAT' || it.t === 'LAMP' || it.t === 'R' || it.t === 'POT' || it.t === 'C' || (it.t === 'LED' && mA > 0 && mA <= 30))) v.text = mine + (mA && mine.length < 110 ? ' Qui passano ' + upto + mA + ' mA.' : '');      // che cosa sta facendo insieme agli altri
      if (s.burnt && it.t !== 'FUSE') v.warn = true;
      act('Togli', function () { self.change(function (m) { wipe(m, sel); }); self.setState({ sel: null, rev: st.rev + 1 }); });
    }
    else {
      var tool = st.tool ? TOOLS.filter(function (t) { return t.t === st.tool; })[0] : null, dg;
      if (this.note) { v.title = 'Banco libero'; v.text = this.note; }
      else if (tool) { v.title = tool.name; v.text = tool.t === 'X' ? 'Tocca un pezzo sul banco per toglierlo.' : tool.hint + ' Tocca il banco tra due punti vicini per appoggiarlo.'; }
      else if (!n) { v.title = 'Un banco vuoto'; v.text = 'Scegli un pezzo qui sotto e tocca il banco tra due punti. Per far scorrere la corrente il percorso deve chiudersi ad anello.'; }
      else if (fall) { v.title = 'Il magnete cade'; v.text = 'Al rallentatore. La corrente scorre solo mentre il magnete attraversa le spire.'; }
      else { dg = this.diagnose(ma); v.title = dg.title; v.text = dg.text; v.warn = !!dg.warn; }
      if (!n && this.old) act('Rimetti com’era', function () {
        var o = self.old, q; self.old = null; self.note = null;
        if (o.size > self.size) { self.size = o.size; setSize(o.size); }
        self.change(function (m) { for (q in o.items) m[q] = o.items[q]; }); self.setState({ sel: null, tool: null, rev: self.state.rev + 1 });
      }, { right: true, aria: 'Rimetti i pezzi com’erano prima di svuotare il banco' });
      if (!tool && !fall && this.count() > 1) act('Fanne una scheda', function () { LOV.daBanco = true; location.hash = '#/banco/pcb'; }, { aria: 'Trasforma questo circuito in una scheda PCB' });
      if (n) act('Svuota il banco', function () { self.old = { items: JSON.parse(JSON.stringify(B.items)), size: self.size }; self.change(function (m) { for (var q in m) delete m[q]; }); self.B.st = {}; self.B.warn = {}; self.rest = {}; self.note = null; self.setState({ sel: null, tool: null, rev: st.rev + 1 }); }, { right: true });
    }
    v.titleColor = v.warn ? '#FF9B85' : '#F4F2EC';
    v.acts = acts;
    v.look = function () { self.setState({ look: sel, tool: null }); };
    v.looking = !!look; v.plain = !look;
    v.tools = TOOLS.map(function (t) {                     // tutti i pezzi stanno nel pannello che scorre: un tocco prende l'attrezzo, un altro lo posa
      var on = st.tool === t.t;
      return { pressed: String(on), pick: function () { self.note = null; self.setState({ tool: on ? null : t.t, sel: null }); },
        bg: on ? ON : OFF, sh: on ? SHON : SHOFF, led: on ? '#FFC918' : '#4A4F57', glow: on ? '0 0 6px #FFC918' : 'none', fg: on ? '#FFC918' : '#F4F2EC' };
    });
    this.__sel = sel; this.__look = look;
    return v;
  }
  afterDraw(host) {
    var self = this, st = this.state, key = st.rev + '|' + (this.__sel || '') + '|' + this.size;
    this.__host = host;
    var bay = host.querySelector('.bay');
    if (bay && !bay.__lov) {                               // il pannello dei pezzi ricorda dov'era arrivato, anche dopo essere stato nascosto dalla scheda di un pezzo
      bay.__lov = true; bay.scrollLeft = this.bayX; bay.scrollTop = this.bayY;
      bay.addEventListener('scroll', function () { self.bayX = bay.scrollLeft; self.bayY = bay.scrollTop; }, { passive: true });
      bay.addEventListener('wheel', function (e) { if (LOV.mode !== 'wide' && Math.abs(e.deltaY) > Math.abs(e.deltaX)) { bay.scrollLeft += e.deltaY; e.preventDefault(); } }, { passive: false });      // con la rotella del mouse scorre di lato
    }
    if (!window.LOV3D) { no3d(host); return; }
    if (this.__drawn !== key || !this.__ok) {
      this.__ok = LOV3D.show(host.querySelector('.stage3d'), drawing(this.B, this.__look ? null : this.__sel), null, { top: 84, bottom: 30, planeZ: 0, onTap: function (tag, pt, ray) { self.tap(tag, pt, ray); } });
      this.__drawn = key;
      if (!this.__ok) { no3d(host); return; }
    }
    this.paint();
    LOV3D.focus(this.__look || null); LOV3D.sync();
  }
}
LOV.logic['banco'] = Component;
LOV.banco = { SAVE: SAVE, TOOLS: TOOLS, NAME: NAME, VALS: VALS, LCOL: LCOL, SUNS: SUNS, LHEX: LHEX, BAND: BAND, num: num, fmt: fmt, make: make, lights: lights, sounding: sounding, lcd: lcd, audio: audio, beep: beep, turns: turns, fallIn: fallIn, fallSay: fallSay, STILL: STILL, ON: ON, OFF: OFF, SHON: SHON, SHOFF: SHOFF };      // la sezione PCB lavora con gli stessi pezzi
})();
