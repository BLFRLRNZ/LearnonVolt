/* LearnOnVolt: la scheda in 3D. plan: il progetto (pezzi, piazzole, piste, collegamenti da fare); fab: la fabbrica, strato dopo strato, con le
   macchine che passano sulla scheda; power: la scheda finita e accesa. Tutto nasce dagli stessi dati: quello che si disegna è quello che si fabbrica.
   Misure vere (1 mm = 3,94 unità), tranne il rame, disegnato cinque volte più spesso perché si veda, e l'altezza dei pezzi, un po' ridotta. */
const PcbScene = (function () {
'use strict';
var K = 5, Q = K / Pcb.MM, T = 6.3, CU = 0.7, FI = 0.4, MB = 0.5, MT = 1.02, MG = 3, DROP = 9;      // unità di disegno per mezzo passo e per millimetro; laminato, rame, film, vernice sul laminato e sul rame, margine del pannello, altezza dei piedini di appoggio
var STEEL = '#C9CED6', TIN = '#BCC3CC', GOLD = '#E6BF56', COPPER = '#A35C37', BRASS = '#C9A227', DARK = '#20262E', GREY = '#39424F', RED = '#D93A2B', FR4 = '#A39866', SILK = '#F2F5F3';
var MASKS = { verde: ['#15734C', '#2FA36B'], blu: ['#1B4E9B', '#3D7FD6'], rosso: ['#A3262A', '#D4574F'], nero: ['#1C1F24', '#40464F'], viola: ['#4B2A86', '#7F56C8'], bianco: ['#C4CAD1', '#DCE1E7'] };
var LAMPS = [['#FFFFFF', 0.13, 0.12, -0.8, 0.6], ['#FFFFFF', 0.62, 0.25, 0.4, -0.88]];      // una da dietro, che fa brillare il metallo, e una da sotto, per quando si guarda il piano di massa
var OUT = -T - CU;                                       // la quota della faccia di sotto

function Ctx(D) {                                        // da coordinate della scheda (x a destra, y verso chi guarda) a quelle della scena
  var c = { D: D, ops: [], X: function (x) { return (D.W - x) * K; }, Y: function (y) { return y * K; } };
  c.add = function (o, tag) { if (tag) o.tag = tag; c.ops.push(o); return o; };
  c.group = function (o, f) { var was = c.ops, g = o; g.t = 'g'; c.ops = g.kids = []; f(); c.ops = was; was.push(g); return g; };
  return c;
}
function round(x0, y0, x1, y1, r) {                      // un rettangolo con gli angoli tondi
  var o = [], i, q = [[x1 - r, y1 - r, 0], [x0 + r, y1 - r, 1], [x0 + r, y0 + r, 2], [x1 - r, y0 + r, 3]];
  q.forEach(function (c) { for (i = 0; i <= 5; i++) { var a = (c[2] + i / 5) * Math.PI / 2; o.push([c[0] + r * Math.cos(a), c[1] + r * Math.sin(a)]); } });
  return o;
}
var rect = function (x0, y0, x1, y1) { return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]; };

// ------------------------------------------------------------------ i pezzi montati
// Le coordinate dei pezzi sono quelle della loro impronta (mezzi passi dal primo piedino); qui diventano punti della scena, girati come il pezzo.
function body(c, p, st, o) {
  o = o || {};
  var it = p.it, k = p.id, D = c.D, add = function (q) { return c.add(q, k); };
  var L = function (x, y, z) { var a = Pcb.turn(p.r, x, y); return [c.X(p.x + a[0]), c.Y(p.y + a[1]), z]; };
  var box = function (x0, y0, x1, y1, z, h, col, ex) { var a = L(x0, y0, z), b = L(x1, y1, z), q = { t: 'box', p: [Math.min(a[0], b[0]), Math.min(a[1], b[1]), z], s: [Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1]), h], c: col }; for (var e in (ex || {})) q[e] = ex[e]; return add(q); };
  var cyl = function (x, y, r, z, h, col, metal) { add({ t: 'cyl', c: L(x, y, z), r: r, len: h, axis: 'z', col: col, metal: metal ? 1 : 0 }); };
  var rod = function (a, b, r, col, metal) { add({ t: 'rod', a: a, b: b, r: r, col: col, metal: metal ? 1 : 0 }); };
  var line = function (pts, w, col) { add({ t: 'line', pts: pts, w: w, col: col }); };
  var text = function (x, y, z, txt, size, col, id) { var q = L(x, y, z); add({ t: 'text', o: [q[0], q[1] + size * 0.34, z], u: [-1, 0, 0], v: [0, 1, 0], txt: txt, size: size, col: col, weight: 700, anchor: 'middle', id: id }); };
  var glow = function (x, y, z, r, col) { c.ops.push({ t: 'glow', over: 1, c: L(x, y, z), r: r, col: col }); };
  var leg = function (x, y, z) { line([L(x, y, OUT - 3), L(x, y, z)], 1.3, STEEL); };      // un piedino dritto, da sotto la scheda fino al pezzo
  switch (p.t) {
    case 'R':
      line([L(0, 0, OUT - 3), L(0, 0, 5), L(1.8, 0, 5)], 1.3, STEEL); line([L(8, 0, OUT - 3), L(8, 0, 5), L(6.2, 0, 5)], 1.3, STEEL);
      rod(L(1.7, 0, 5), L(6.3, 0, 5), 3.5, '#E0C894'); rod(L(1.6, 0, 5), L(2.35, 0, 5), 4.1, '#E0C894'); rod(L(5.65, 0, 5), L(6.4, 0, 5), 4.1, '#E0C894');
      ((o.bands || {})[p.id] || ['#E6C619', '#7B4BB7', '#8B5A2B']).concat(['#C9A227']).forEach(function (col, i) { var x = [1.85, 2.75, 3.55, 5.9][i]; rod(L(x, 0, 5), L(x + 0.32, 0, 5), i === 0 || i === 3 ? 4.18 : 3.6, col); });
      break;
    case 'D':
      line([L(0, 0, OUT - 3), L(0, 0, 4.4), L(1.9, 0, 4.4)], 1.3, STEEL); line([L(6, 0, OUT - 3), L(6, 0, 4.4), L(4.1, 0, 4.4)], 1.3, STEEL);
      rod(L(1.8, 0, 4.4), L(4.2, 0, 4.4), 3.3, DARK); rod(L(it.dir > 0 ? 3.55 : 2.05, 0, 4.4), L(it.dir > 0 ? 3.95 : 2.45, 0, 4.4), 3.42, STEEL); break;
    case 'LED':
      var lc = (o.led || {})[it.col] || ['#D93A2B', '#E0453A', '#FFD9D2', '#FF5A4D', '#B0281C'], burnt = st && st.burnt;
      leg(0, 0, 3); leg(2, 0, 3);
      cyl(1, 0, 8.6, 2.6, 2, burnt ? '#3B3F46' : lc[4]); cyl(1, 0, 7.4, 4.6, 8, burnt ? '#4A4F57' : lc[0]); add({ t: 'sph', c: L(1, 0, 12.6), r: 7.4, col: burnt ? '#4A4F57' : lc[1] });
      c.ops.push({ t: 'g', hole: 'L' + k, kids: [{ t: 'sph', c: L(1, 0, 12.6), r: 7.5, col: lc[2], unlit: 1, tag: k }, { t: 'glow', over: 1, c: L(1, 0, 12), r: 34, col: lc[3] }] });
      c.ops.push({ t: 'g', hole: 'O' + k, kids: [{ t: 'sph', c: L(1, 0, 12.6), r: 7.7, col: '#FFFFFF', unlit: 1, tag: k }, { t: 'glow', over: 1, c: L(1, 0, 12), r: 52, col: '#FFF3C4' }] });
      break;
    case 'C':
      leg(0, 0, 3); leg(4, 0, 3);
      cyl(2, 0, 12.6, 1.6, 21, '#1F2A44'); cyl(2, 0, 12.75, 3.4, 0.9, '#121A2C'); cyl(2, 0, 11.6, 22.6, 0.4, STEEL);
      box(4.28, -0.75, 4.6, 0.75, 2.2, 20, '#A9B8D6'); line([L(0.6, 0, 23.1), L(3.4, 0, 23.1)], 0.6, '#8A929C'); line([L(2, -1.4, 23.1), L(2, 1.4, 23.1)], 0.6, '#8A929C');
      c.ops.push({ t: 'g', hole: 'C' + k, kids: [{ t: 'glow', over: 1, c: L(2, 0, 14), r: 40, col: '#6FB6FF' }] }); break;
    case 'Q':
      leg(0, 0, 7); leg(2, 0, 7); leg(4, 0, 7);
      cyl(2, -0.5, 8.2, 7, 13, DARK); box(0.45, -0.3, 3.55, 1.15, 7, 13, DARK); box(0.5, 1.1, 3.5, 1.2, 7.4, 12.2, '#39424F');
      ['C', 'B', 'E'].forEach(function (n, i) { text(0.95 + i * 1.05, 0.4, 20.1, n, 4, '#C9CED6'); });
      c.ops.push({ t: 'g', hole: 'T' + k, kids: [{ t: 'glow', over: 1, c: L(2, 0, 16), r: 28, col: '#7CF29A' }] }); break;
    case 'LDR':
      leg(0, 0, 4); leg(4, 0, 4);
      cyl(2, 0, 9.4, 4, 4.4, STEEL); cyl(2, 0, 8.4, 8.4, 0.25, '#D9772B');
      var zz = [], j; for (j = 0; j < 7; j++) zz.push(L(2 + (j - 3) * 0.42, j % 2 ? 0.85 : -0.85, 8.9)); line(zz, 0.8, '#FBE9C0');
      if (it.dark) { cyl(2, 0, 10.6, 5, 8, DARK); cyl(2, 0, 4, 13, 1.6, '#2B323C'); } break;
    case 'NTC':
      line([L(0, 0, OUT - 3), L(0, 0, 3), L(1, 0, 6)], 1.3, STEEL); line([L(4, 0, OUT - 3), L(4, 0, 3), L(3, 0, 6)], 1.3, STEEL);
      rod(L(2, -0.42, 11.5), L(2, 0.42, 11.5), 8.4, it.hot ? '#D2452C' : '#2E6B5E'); if (it.hot) glow(2, 0, 12, 26, '#FF6A3C'); break;
    case 'BUZ':
      leg(0, 0, 3); leg(6, 0, 3);
      cyl(3, 0, 18.6, 1.4, 15, DARK); cyl(3, 0, 4.4, 16.4, 0.25, '#0B0D10'); text(it.dir > 0 ? 0.6 : 5.4, 0, 16.5, '+', 9, '#F4F2EC');
      c.ops.push({ t: 'g', hole: 'Y' + k, kids: [{ t: 'ring', c: L(3, 0, 20), r: 20, col: '#FFC918' }] }); c.ops.push({ t: 'g', hole: 'Z' + k, kids: [{ t: 'ring', c: L(3, 0, 27), r: 28, col: '#FFC918' }] }); break;
    case 'POT':
      leg(0, 0, 3); leg(4, 0, 3);
      box(-0.75, -4.7, 4.75, 0.75, 1.4, 12, '#2F66C8'); cyl(2, -2, 9.4, 13.4, 4.4, '#E6EAEE');
      var an = (-135 + 270 * Math.min(1, it.v / 1000)) * Math.PI / 180, q0 = L(2, -2, 18.3); line([[q0[0], q0[1], 18.3], [q0[0] - 8.4 * Math.sin(an), q0[1] - 8.4 * Math.cos(an), 18.3]], 1.8, RED); break;
    case 'SW': case 'DV':
      var far = p.t === 'SW' ? 6 : 8, at = p.t === 'SW' ? (it.on ? 4.5 : 1.5) : it.pos === 2 ? 6 : 2; leg(0, 0, 3); leg(far, 0, 3); if (far === 8) leg(4, 0, 3);
      box(-0.85, -1.7, far + 0.85, 1.7, 1.4, 9, '#AEB6C1'); box(-0.6, -1.25, far + 0.6, 1.25, 10.4, 0.4, DARK); box(at - 0.95, -0.95, at + 0.95, 0.95, 10.4, 7.4, RED); box(at - 0.5, -0.95, at + 0.5, 0.95, 17.8, 0.5, '#F06A5C'); break;
    case 'PB':
      leg(0, 0, 3); leg(6, 0, 3);
      box(0.35, -2.65, 5.65, 2.65, 1.4, 7, GREY); box(0.6, -2.4, 5.4, 2.4, 8.4, 0.5, '#AEB6C1'); cyl(3, 0, 7.8, 8.9, it.on ? 1.8 : 5.4, '#2F7FE0'); break;
    case 'FUSE':
      leg(0, 0, 3); leg(4, 0, 3);
      cyl(2, 0, 11.4, 1.6, 12, st && st.burnt ? '#4A4F57' : '#B7BEC8'); cyl(2, 0, 10.4, 13.6, 0.3, st && st.burnt ? '#2A2D33' : '#E6EAEE'); text(2, 0, 14, '0,5 A', 5.4, st && st.burnt ? '#9AA3AF' : '#20262E'); break;
    case 'LAMP':
      leg(0, 0, 3); leg(4, 0, 3);
      box(-0.4, -1.7, 4.4, 1.7, 1.4, 4, GREY); cyl(2, 0, 7.4, 5.4, 6.4, BRASS, 1); add({ t: 'sph', c: L(2, 0, 19.6), r: 11.4, col: st && st.burnt ? '#4A4F57' : '#E6EAEE' });
      c.ops.push({ t: 'g', hole: 'L' + k, kids: [{ t: 'sph', c: L(2, 0, 19.6), r: 11.5, col: '#FFE08A', unlit: 1, tag: k }, { t: 'glow', over: 1, c: L(2, 0, 19), r: 44, col: '#FFD45C' }] }); break;
    case 'RL':
      leg(0, 0, 3); leg(0, 6, 3); leg(12, 0, 3); leg(12, 6, 3);
      box(-1.6, -0.75, 13.6, 6.75, 1.4, 3, '#2F66C8');
      cyl(3.4, 3, 4, 4.4, 17, '#8E9299', 1); cyl(3.4, 3, 11, 5, 1.2, '#2B323C'); cyl(3.4, 3, 11, 17.6, 1.2, '#2B323C'); cyl(3.4, 3, 9.6, 6.2, 11.4, '#C8752F'); for (j = 0; j < 4; j++) cyl(3.4, 3, 9.75, 7.4 + j * 2.6, 0.7, '#9F5A1F');
      box(-0.9, 1.6, -0.3, 4.4, 4.4, 20, '#8E9299'); cyl(12, 6, 2, 4.4, 10, BRASS, 1); cyl(12, 0, 2, 4.4, it.nc ? 15 : 7, BRASS, 1);
      [['J', 24, 19], ['K', 20.6, 12.6]].forEach(function (z) { c.ops.push({ t: 'g', hole: z[0] + k, kids: [{ t: 'line', pts: [L(-0.6, 3, 24), L(7.4, 3, z[1])], w: 3.4, col: '#B9C0CA', tag: k }, { t: 'line', pts: [L(7.4, 3, z[1]), L(10.6, 3, z[2])], w: 2.4, col: '#F4F2EC', tag: k }, { t: 'line', pts: [L(12, 6, 14.4), L(12, 0.2, z[2] - 0.4)], w: 2.2, col: '#E2C068', tag: k }] }); });
      box(-1.6, -0.75, 13.6, 6.75, 4.4, 23, '#7FB0FF', { op: 0.2 });
      var e = [L(-1.6, -0.75, 27.4), L(13.6, -0.75, 27.4), L(13.6, 6.75, 27.4), L(-1.6, 6.75, 27.4)]; line(e.concat([e[0]]), 0.6, '#BFD8FF'); e.forEach(function (g) { line([g, [g[0], g[1], 4.4]], 0.6, '#BFD8FF'); }); break;
    case 'J':
      leg(0, 0, 3); leg(4, 0, 3);
      box(-1.85, -2.85, 5.85, 2.3, 1.4, 12, '#2E8B63'); box(-1.85, -1.5, 5.85, 1.9, 13.4, 5, '#2E8B63');
      [0, 4].forEach(function (x) { cyl(x, 0.2, 6.2, 18.4, 0.4, STEEL, 1); line([L(x - 0.85, -0.45, 19.1), L(x + 0.85, 0.85, 19.1)], 1.3, '#6B7585'); box(x - 1.25, -2.93, x + 1.25, -2.8, 3.4, 8, '#10151C'); });
      break;
  }
}
// quello che sta fuori dalla scheda e arriva al morsetto con due fili: poggia sul tavolo, davanti alla bocca del morsetto
function device(c, p, st, o) {
  var it = p.it, k = p.id, z0 = OUT - DROP, add = function (q) { return c.add(q, k); }, far = o.far == null ? 0 : o.far;
  var L = function (x, y, z) { var a = Pcb.turn(p.r, x, y - far); return [c.X(p.x + a[0]), c.Y(p.y + a[1]), z]; }, P = function (x, y, z) { var a = Pcb.turn(p.r, x, y); return [c.X(p.x + a[0]), c.Y(p.y + a[1]), z]; };
  var box = function (x0, y0, x1, y1, z, h, col, ex) { var a = L(x0, y0, z), b = L(x1, y1, z), q = { t: 'box', p: [Math.min(a[0], b[0]), Math.min(a[1], b[1]), z], s: [Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1]), h], c: col }; for (var e in (ex || {})) q[e] = ex[e]; return add(q); };
  var cyl = function (x, y, r, z, h, col, metal) { add({ t: 'cyl', c: L(x, y, z), r: r, len: h, axis: 'z', col: col, metal: metal ? 1 : 0 }); };
  var line = function (pts, w, col) { add({ t: 'line', pts: pts, w: w, col: col }); };
  var text = function (x, y, z, txt, size, col) { var q = L(x, y, z); add({ t: 'text', o: [q[0], q[1] + size * 0.34, z], u: [-1, 0, 0], v: [0, 1, 0], txt: txt, size: size, col: col, weight: 700, anchor: 'middle' }); };
  var polar = it.t === 'BAT' || it.t === 'SOL', pos = it.dir > 0 ? 1 : 0, cols = polar ? (pos ? [DARK, RED] : [RED, DARK]) : ['#F4F2EC', '#8FA3C8'], ends = o.ends || [[0.6, -8.4], [3.4, -8.4]], zw = z0 + 8;
  [0, 1].forEach(function (i) {                          // i due fili: dalla bocca del morsetto giù fino all'oggetto
    var a = P(i * 4, -2.6, 7), b = P(i * 4, -4.6, 7), e = L(ends[i][0], ends[i][1], zw), m = L(i * 4 * 0.7 + 0.6, -6.6, zw);
    add({ t: 'cable', pts: [a, b, m, e], col: cols[i], w: 2.6 });
    c.ops.push({ t: 'g', hole: 'W' + i + k, kids: [{ t: 'flow', pts: [e, m, b, a].map(function (q) { return [q[0], q[1], q[2] + 1.4]; }), gap: 1.6 }] }); c.ops.push({ t: 'g', hole: 'X' + i + k, kids: [{ t: 'flow', pts: [a, b, m, e].map(function (q) { return [q[0], q[1], q[2] + 1.4]; }), gap: 1.6 }] });
  });
  switch (it.t) {
    case 'BAT':
      box(-2.4, -15.4, 6.4, -9, z0, 17, '#2B323C'); box(-2.42, -15.42, 6.42, -13.4, z0 + 0.02, 17.02, '#F08A3C');
      [0, 1].forEach(function (i) { var q = L(i * 2.8 + 0.6, -9, z0 + 8), r = L(i * 2.8 + 0.6, -8.2, z0 + 8); add({ t: 'rod', a: q, b: r, r: i === pos ? 3 : 3.9, col: STEEL, metal: 1 }); });
      text(2, -11.2, z0 + 17.1, String(it.v).replace('.', ',') + ' V', 13, '#F4F2EC'); text(pos ? 4.6 : -0.6, -14.4, z0 + 17.1, '+', 10, '#20262E'); text(pos ? -0.6 : 4.6, -14.4, z0 + 17.1, '−', 10, '#20262E'); break;
    case 'AC':
      box(-2.4, -15.4, 6.4, -9, z0, 17, '#4B5563'); box(-2.42, -15.42, 6.42, -8.98, z0 + 12, 1.6, '#FFC918'); text(2, -12.2, z0 + 17.1, '~ ' + it.v + ' V', 11, '#F4F2EC'); break;
    case 'SOL':
      var sun = it.sun | 0, face = sun === 0 ? '#2B5CC4' : sun === 1 ? '#1F4394' : '#152440', gl = sun === 2 ? '#3A4E77' : '#8FB2F2', g;
      box(-4, -17, 8, -8.6, z0, 4, GREY); box(-3.7, -16.7, 7.7, -8.9, z0 + 4, 0.6, face); for (g = 1; g < 5; g++) line([L(-3.7 + g * 2.28, -16.7, z0 + 4.9), L(-3.7 + g * 2.28, -8.9, z0 + 4.9)], 0.5, gl); line([L(-3.7, -12.8, z0 + 4.9), L(7.7, -12.8, z0 + 4.9)], 0.5, gl);
      if (sun < 2) c.ops.push({ t: 'glow', over: 1, c: L(2, -12.8, z0 + 14), r: sun ? 24 : 44, col: sun ? '#D5DCE6' : '#FFE27A' }); break;
    case 'MOT':
      cyl(2, -12.6, 15, z0, 22, '#B9C0CA', 1); cyl(2, -12.6, 11, z0 + 22, 3, '#2B323C'); cyl(2, -12.6, 2, z0 + 25, 9, STEEL, 1);
      c.ops.push({ t: 'g', dyn: 'P' + k, pos: L(2, -12.6, z0 + 32), kids: [{ t: 'box', p: [-24, -3.4, 0], s: [48, 6.8, 1.6], c: '#FFC918', tag: k }, { t: 'box', p: [-3.4, -24, 0], s: [6.8, 48, 1.6], c: '#F0B400', tag: k }, { t: 'cyl', c: [0, 0, -1], r: 4.4, len: 3.6, axis: 'z', col: '#2B323C', tag: k }] }); break;
    case 'HEAT':
      box(-2.4, -15, 6.4, -9.2, z0, 5, '#E6E1D6'); cyl(-1.4, -12.1, 2.6, z0 + 5, 13, BRASS, 1); cyl(5.4, -12.1, 2.6, z0 + 5, 13, BRASS, 1);
      var hp = [], i2, a2; for (i2 = 0; i2 <= 72; i2++) { a2 = i2 / 72 * 9 * 6.2832; var hq = L(-1.4 + 6.8 * i2 / 72, -12.1 + 0.95 * Math.cos(a2), z0 + 16 + 4.6 * Math.sin(a2)); hp.push(hq); }
      line(hp, 1.6, '#8B8F96'); c.ops.push({ t: 'g', hole: 'N' + k, kids: [{ t: 'line', pts: hp, w: 2, col: '#FF6A1A', tag: k }, { t: 'glow', over: 1, c: L(2, -12.1, z0 + 16), r: 44, col: '#FF7A1A' }] }); break;
    case 'EM':
      box(-1.6, -15, 5.6, -9.4, z0, 4, GREY); cyl(2, -12.2, 5, z0 + 4, 27, '#8E9299', 1); cyl(2, -12.2, 7.6, z0 + 31, 2.2, '#A4A8AF', 1); cyl(2, -12.2, 13, z0 + 5, 1.8, '#2B323C'); cyl(2, -12.2, 13, z0 + 24, 1.8, '#2B323C'); cyl(2, -12.2, 11.2, z0 + 6.8, 17.2, '#C8752F');
      for (i2 = 0; i2 < 5; i2++) cyl(2, -12.2, 11.4, z0 + 8.4 + i2 * 3.3, 0.9, '#9F5A1F'); var eb = L(7, -12.2, z0 + 5.6); c.ops.push({ t: 'g', dyn: 'E' + k, kids: [{ t: 'sph', c: eb, r: 5.6, col: '#DADFE5', tag: k }] }); break;
    case 'GEN':
      box(-1.6, -15, 5.6, -9.4, z0, 4, GREY); add({ t: 'line', pts: [L(2, -12.2, z0 + 4), L(2, -12.2, z0 + 84)], w: 17, col: '#DCE6EE' }); cyl(2, -12.2, 14.6, z0 + 14, 1.8, '#2B323C'); cyl(2, -12.2, 14.6, z0 + 32, 1.8, '#2B323C'); cyl(2, -12.2, 12.6, z0 + 15.8, 16.2, '#C8752F');
      for (i2 = 0; i2 < 4; i2++) cyl(2, -12.2, 12.8, z0 + 17.6 + i2 * 3.9, 0.9, '#9F5A1F'); c.ops.push({ t: 'g', dyn: 'M' + k, kids: [{ t: 'sph', c: L(2, -12.2, z0 + 76), r: 6.8, col: '#DADFE5', tag: k }, { t: 'cyl', c: L(2, -12.2, z0 + 75), r: 6.95, len: 1.8, axis: 'z', col: RED, tag: k }] }); break;
  }
}

// ------------------------------------------------------------------ le scritte bianche: contorno di ogni pezzo e sigla
function outline(p) {                                    // spezzate in coordinate del pezzo; at: dove va la sigla
  var ring = function (x, y, r, a0, a1) { var o = [], i, n = 26; a0 = a0 || 0; a1 = a1 == null ? 6.2832 : a1; for (i = 0; i <= n; i++) o.push([x + r * Math.cos(a0 + (a1 - a0) * i / n), y + r * Math.sin(a0 + (a1 - a0) * i / n)]); return o; };
  var r4 = function (x0, y0, x1, y1) { return [[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]]; }, d = p.it.dir > 0;
  switch (p.t) {
    case 'R': return { l: [r4(1.55, -0.9, 6.45, 0.9), [[0.85, 0], [1.55, 0]], [[6.45, 0], [7.15, 0]]], at: [4, 0], s: 1.25 };
    case 'D': return { l: [r4(1.6, -0.9, 4.4, 0.9), [[d ? 3.85 : 2.15, -0.9], [d ? 3.85 : 2.15, 0.9]], [[0.85, 0], [1.6, 0]], [[4.4, 0], [5.15, 0]]], at: [d ? 2.7 : 3.3, 0], s: 1.2 };
    case 'LED': return { l: [d ? ring(1, 0, 1.95, 0.5, 5.78) : ring(1, 0, 1.95, 3.64, 8.92), d ? [[2.71, -0.94], [2.71, 0.94]] : [[-0.71, -0.94], [-0.71, 0.94]]], at: [1, -1.28], s: 0.95 };
    case 'C': return { l: [ring(2, 0, 2.9)], at: [2, -1.7], s: 1.25 };
    case 'Q': return { l: [ring(2, 0, 1.85, 2.6, 6.82).concat([[0.4, 0.95]])], at: [2, -1.2], s: 0.95 };
    case 'LDR': return { l: [ring(2, 0, 1.95)], at: [2, 0], s: 1 };
    case 'NTC': return { l: [r4(0.9, -0.8, 3.1, 0.8)], at: [2, 0], s: 0.85 };
    case 'BUZ': return { l: [ring(3, 0, 3.85), [[d ? 0 : 6, -2], [d ? 0 : 6, -1.1]], [[(d ? 0 : 6) - 0.45, -1.55], [(d ? 0 : 6) + 0.45, -1.55]]], at: [3, 1.6], s: 1.3 };
    case 'POT': return { l: [r4(-0.9, -4.85, 4.9, 0.9), ring(2, -2, 1.7)], at: [2, -4.1], s: 1.15 };
    case 'FUSE': return { l: [ring(2, 0, 2.6)], at: [2, -1.4], s: 1.2 };
    case 'LAMP': return { l: [ring(2, 0, 2.6), [[0.9, 1.1], [3.1, -1.1]], [[0.9, -1.1], [3.1, 1.1]]], at: [2, -1.75], s: 1.1 };
    case 'RL': return { l: [r4(-1.75, -0.9, 13.75, 6.9), [[1.4, 0], [4.6, 0]], [[1.4, 6], [4.6, 6]], r4(1.8, 1.6, 4.2, 4.4), [[7.4, 6], [10.6, 6]], [[9, 5.6], [9.9, 1.4]]], at: [6.6, 3], s: 1.7 };
    case 'J': return { l: [r4(-1.95, -2.95, 5.95, 2.45), [[-1.95, -1.7], [5.95, -1.7]]], at: [2, 0.15], s: 1.2 };
    case 'SW': return { l: [r4(-0.95, -1.8, 6.95, 1.8)], at: [3, 0], s: 1.25 };
    case 'DV': return { l: [r4(-0.95, -1.8, 8.95, 1.8)], at: [2, 0], s: 1.25 };
    case 'PB': return { l: [r4(0.25, -2.75, 5.75, 2.75), ring(3, 0, 1.55)], at: [3, -2.1], s: 1.1 };
  }
  return { l: [], at: [0, 0], s: 1 };
}
function silk(c, p, col, z, h, w) {
  var o = outline(p), L = function (q) { var a = Pcb.turn(p.r, q[0], q[1]); return [c.X(p.x + a[0]), c.Y(p.y + a[1])]; }, a = L(o.at), size = o.s * K;
  o.l.forEach(function (s) { c.add({ t: 'track', pts: s.map(L), w: w || 0.8, z: z, h: h, c: col }); });
  if (p.t === 'J' && /BAT|SOL/.test(p.it.t)) [['+', p.it.dir > 0 ? 4 : 0], ['−', p.it.dir > 0 ? 0 : 4]].forEach(function (s) { var q = L([s[1] + (s[1] ? 1.35 : -1.35), 1.6]); c.add({ t: 'text', o: [q[0], q[1] + 2.2, z + h], u: [-1, 0, 0], v: [0, 1, 0], txt: s[0], size: 6.4, col: col, weight: 700, anchor: 'middle', up: 0.1, order: 3 }); });
  c.add({ t: 'text', o: [a[0], a[1] + size * 0.36, z + h], u: [-1, 0, 0], v: [0, 1, 0], txt: p.ref, size: size, col: col, weight: 700, anchor: 'middle', up: 0.1, order: 3 });
}

// ------------------------------------------------------------------ il rame della faccia di sotto, come immagine
// Un'unica maschera bianca: il piano di massa con le sue isole attorno a ciò che non è massa, i ponticelli termici, le piste di sotto e le piazzole.
function planeArt(D, L) {
  var s = Math.min(56, 1700 / Math.max(D.W, D.H)), cv = document.createElement('canvas'), g, q = s / Pcb.MM, i;
  cv.width = Math.round(D.W * s); cv.height = Math.round(D.H * s); g = cv.getContext('2d'); g.lineCap = 'round'; g.lineJoin = 'round';
  var disc = function (x, y, r) { g.beginPath(); g.arc(x * s, y * s, r * q, 0, 7); g.fill(); };
  var run = function (t, w) { for (i = 1; i < t.pts.length; i++) { var a = t.pts[i - 1], b = t.pts[i]; if (a[2] === 1 && b[2] === 1) { g.lineWidth = w * q; g.beginPath(); g.moveTo(a[0] * s, a[1] * s); g.lineTo(b[0] * s, b[1] * s); g.stroke(); } } };
  g.fillStyle = g.strokeStyle = '#FFFFFF';
  if (D.gnd >= 0 && !D.noPlane) {
    var e = Pcb.EDGE * q, r = 1.2 * q; g.beginPath(); g.moveTo(e + r, e); g.arcTo(cv.width - e, e, cv.width - e, cv.height - e, r); g.arcTo(cv.width - e, cv.height - e, e, cv.height - e, r); g.arcTo(e, cv.height - e, e, e, r); g.arcTo(e, e, cv.width - e, e, r); g.closePath(); g.fill();
    g.globalCompositeOperation = 'destination-out';
    L.pads.forEach(function (p) { disc(p.x, p.y, p.rad + Pcb.GAP); });
    D.tracks.forEach(function (t) { if (t.n === D.gnd) return; run(t, t.w + 2 * Pcb.GAP); Pcb.vias(t).forEach(function (v) { disc(v[0], v[1], Pcb.VIA + Pcb.GAP); }); });
    g.globalCompositeOperation = 'source-over';
    L.pads.forEach(function (p) { if (p.n !== D.gnd || !L.plane || p.isl !== L.plane.main) return; var k = (p.rad + Pcb.GAP + 0.25) * q; g.lineWidth = 0.45 * q; [[1, 0], [0, 1]].forEach(function (d) { g.beginPath(); g.moveTo(p.x * s - d[0] * k, p.y * s - d[1] * k); g.lineTo(p.x * s + d[0] * k, p.y * s + d[1] * k); g.stroke(); }); });      // quattro ponticelli sottili: il calore del saldatore non scappa nel piano
  }
  D.tracks.forEach(function (t) { run(t, t.w); Pcb.vias(t).forEach(function (v) { disc(v[0], v[1], Pcb.VIA); }); });
  L.pads.forEach(function (p) { disc(p.x, p.y, p.rad); });
  g.globalCompositeOperation = 'destination-out'; Pcb.holes(D).forEach(function (h) { disc(h[0], h[1], h[2]); });
  return cv;
}
function under(c, img, z, col, metal, over) { var D = c.D; c.add({ t: 'tex', img: img, q: [[c.X(0), c.Y(0), z], [c.X(D.W), c.Y(0), z], [c.X(D.W), c.Y(D.H), z], [c.X(0), c.Y(D.H), z]], col: col, metal: metal ? 1 : 0, over: over || 1 }); }
// piste e piazzole della faccia di sopra; grow: quanto più larghe (in unità); full: piazzole senza foro (il film copre i fori)
function art(c, L, z, h, col, o) {
  o = o || {}; var g = o.grow || 0, D = c.D;
  D.tracks.forEach(function (t) { for (var i = 1; i < t.pts.length; i++) { var a = t.pts[i - 1], b = t.pts[i]; if (!a[2] && !b[2]) c.add({ t: 'track', pts: [[c.X(a[0]), c.Y(a[1])], [c.X(b[0]), c.Y(b[1])]], w: t.w * Q + g, z: z, h: h, c: col, metal: o.metal ? 1 : 0 }); } });
  if (o.pads === 0) return;
  Pcb.holes(D).forEach(function (p) { if (o.pads === 'via' && !p[5]) return; c.add({ t: 'pad', at: [c.X(p[0]), c.Y(p[1])], r: p[3] * Q + g / 2, ri: o.full ? 0 : p[2] * Q, z: z, h: h, c: col, metal: o.metal ? 1 : 0 }); });
}
function rings(c, z, h, col, grow, vias) { Pcb.holes(c.D).forEach(function (p) { if (p[5] && !vias) return; c.add({ t: 'pad', at: [c.X(p[0]), c.Y(p[1])], r: p[3] * Q + (grow || 0), ri: p[2] * Q, z: z, h: h, c: col, metal: 1, both: 1 }); }); }
function drills(c) { return Pcb.holes(c.D).map(function (p) { return [c.X(p[0]), c.Y(p[1]), p[2] * Q]; }); }

// ------------------------------------------------------------------ il progetto
// V: { mode: 'pezzi' o 'piste', sel: pezzo scelto, net: collegamento in evidenza, pin: la piazzola toccata, track: pista scelta, L: Pcb.links(D), img: il piano di massa, led, bands }
function plan(D, V) {
  var c = Ctx(D), W = D.W * K, H = D.H * K, L = V.L, up = 0.25, route = V.mode === 'piste', dots = [], x, y;
  c.add({ t: 'floor', kind: 'cad', z: -16 });
  c.add({ t: 'shadow', pts: [[0, 0, -16], [W, 0, -16], [W, H, -16], [0, H, -16]], op: 0.22, col: '#05030B' });
  c.add({ t: 'slab', pts: round(0, 0, W, H, 7), z: -T, h: T, c: '#2A2147' });
  var rim = round(0, 0, W, H, 7).map(function (q) { return [q[0], q[1], 0.1]; }); c.add({ t: 'line', pts: rim.concat([rim[0]]), col: '#CDB2FF', w: 0.7 });
  for (y = 2; y < D.H; y += 2) for (x = 2; x < D.W; x += 2) dots.push([c.X(x), c.Y(y), 0.55]);
  c.add({ t: 'dots', list: dots, z: 0, h: 0.16, c: '#7D69B5', unlit: 1, n: 8 });
  if (V.img) under(c, V.img, 0.12, '#1C3C80', 0, 1);      // in trasparenza, il piano di massa della faccia di sotto, con le isole attorno a ciò che non è massa
  var hot = V.net == null ? null : V.net;
  D.tracks.forEach(function (t, i) {                     // arancio sopra, azzurro sotto, come nei programmi di progetto
    for (var j = 1; j < t.pts.length; j++) {
      var a = t.pts[j - 1], b = t.pts[j]; if (a[2] !== b[2]) continue;
      var on = V.track === i, w = t.w * Q, pts = [[c.X(a[0]), c.Y(a[1])], [c.X(b[0]), c.Y(b[1])]];
      if (on || hot === t.n) c.add({ t: 'track', pts: pts, w: w + 2.4, z: 0, h: a[2] ? 0.2 : 0.45, c: on ? '#FFFFFF' : '#FFC918' });
      c.add({ t: 'track', pts: pts, w: w, z: 0, h: a[2] ? 0.32 : 0.75, c: a[2] ? '#4D9BFF' : '#F08A3C', metal: a[2] ? 0 : 1 });
    }
    Pcb.vias(t).forEach(function (v) { c.add({ t: 'pad', at: [c.X(v[0]), c.Y(v[1])], r: Pcb.VIA * Q, ri: Pcb.VHOLE * Q, z: 0, h: 0.95, c: '#E2C068', metal: 1 }); });
  });
  function pad(p) {
    var gnd = p.n === D.gnd && L.plane && p.isl === L.plane.main, at = [c.X(p.x), c.Y(p.y)];
    if (V.pin === p.p.id + '.' + p.i) c.add({ t: 'pad', at: at, r: p.rad * Q + 4.6, ri: p.rad * Q + 3.2, z: 0, h: 0.7, c: '#FFFFFF' });
    if (hot === p.n && !(gnd && V.pin)) c.add({ t: 'pad', at: at, r: p.rad * Q + 2.6, ri: p.rad * Q, z: 0, h: 0.6, c: '#FFC918' });
    else if (gnd) c.add({ t: 'pad', at: at, r: p.rad * Q + 1.5, ri: p.rad * Q, z: 0, h: 0.4, c: '#4D9BFF' });      // il bordo azzurro: questa piazzola tocca il piano di massa, qui sotto
    c.add({ t: 'pad', at: at, r: p.rad * Q, ri: p.hole * Q, z: 0, h: 0.9, c: '#C9A646', metal: 1 });
    c.add({ t: 'disc', c: [at[0], at[1], 0], r: p.hole * Q, fill: '#0F0B1C', up: 0.2 });
  }
  D.parts.forEach(function (p) {
    c.group({ dyn: 'B' + p.id }, function () {
      var b = Pcb.box(p, -0.12), q = [[c.X(b[0]), c.Y(b[1]), 0], [c.X(b[2]), c.Y(b[1]), 0], [c.X(b[2]), c.Y(b[3]), 0], [c.X(b[0]), c.Y(b[3]), 0]];
      if (V.sel === p.id) c.add({ t: 'poly', pts: q, fill: '#FFC918', fo: 0.42, up: up });
      if (!route) c.add({ t: 'poly', pts: q, fill: '#3A2E63', fo: 0.55, up: 0.14, tag: p.id });
      Pcb.pads(p).forEach(function (z) { var m = L.pads.filter(function (w) { return w.p.id === p.id && w.i === z.i; })[0]; pad(m || z); });
      if (route) silk(c, p, '#B9A6E6', 0.05, 0.12, 0.55); else body(c, p, null, V);
    });
  });
  c.add({ t: 'sticks', id: 'rats', col: '#FFF1A6', r: 0.42, max: 220, over: 1, op: 0.95 });
  c.add({ t: 'sticks', id: 'prev', col: '#FFC918', r: 1, flat: 1.1, max: 120, over: 1 });
  c.add({ t: 'sticks', id: 'prevB', col: '#8CC2FF', r: 1, flat: 1.1, max: 120, over: 1 });
  return { ops: c.ops, lo: [0, 0, -T], hi: [W, H, 4], center: [W / 2, H / 2, 0], ink: '#CDB2FF', edge: '#0F0B1C', anchors: {}, lamps: LAMPS, az: 90, pol: route ? 16 : 32 };
}
function rats(D, L) { return L.missing.map(function (m) { return [(D.W - m.a.x) * K, m.a.y * K, 1.6, (D.W - m.b.x) * K, m.b.y * K, 1.6]; }); }
function strip(D, pts, w) {                              // la pista in anteprima, divisa per faccia
  var o = [[], []], i; for (i = 1; i < pts.length; i++) { var a = pts[i - 1], b = pts[i]; if (a[2] === b[2]) o[a[2]].push([(D.W - a[0]) * K, a[1] * K, 1.1, (D.W - b[0]) * K, b[1] * K, 1.1]); }
  return o;
}

// ------------------------------------------------------------------ la fabbrica
// Diciassette lavorazioni. Ogni strato è un gruppo tagliato da un piano che scorre insieme alla macchina: dietro il rullo il film c'è, davanti
// non ancora. pose(n, t) mette in scena la lavorazione n al punto t (da 0 a 1): non dipende da quello che è successo prima, così si va avanti e indietro.
var STEPS = ['massa', 'isolante', 'rame', 'pressa', 'fori', 'bagno', 'film', 'luce', 'sviluppo', 'acido', 'pulizia', 'vernice', 'scritte', 'stagno', 'taglio', 'collaudo', 'montaggio'];
var SECS = [0.9, 0.9, 0.9, 2.2, 3, 2.2, 1.9, 2.3, 1.9, 2.4, 1.8, 3.4, 1.9, 1.9, 3, 3.2, 3.6];
function tall(p) { return { R: 1, D: 0, J: 5, LED: 4, Q: 3, C: 8, BUZ: 6, RL: 9, LAMP: 7, PB: 2, SW: 3, DV: 3, POT: 5, FUSE: 5, LDR: 2, NTC: 4 }[p.t] || 3; }      // si montano per primi i pezzi bassi
function windows(D, img) {                               // il rame di sotto visto attraverso la vernice: senza le piazzole, che restano scoperte
  var cv = document.createElement('canvas'), g, s = img.width / D.W; cv.width = img.width; cv.height = img.height; g = cv.getContext('2d'); g.drawImage(img, 0, 0); g.globalCompositeOperation = 'destination-out';
  Pcb.holes(D).forEach(function (h) { if (h[5]) return; g.beginPath(); g.arc(h[0] * s, h[1] * s, (h[3] + 0.1) * s / Pcb.MM, 0, 7); g.fill(); }); return cv;
}
function title(c, name, col, id) { var D = c.D; c.add({ t: 'text', id: id, fix: id ? 'MMMMMMMMMMMMMMMMMM' : null, o: [c.X(D.W / 2), c.Y(D.H) - 3.4, MT + 0.12], u: [-1, 0, 0], v: [0, 1, 0], txt: name || '', size: 6.6, fit: D.W * K - 14, col: col, weight: 700, anchor: 'middle', up: 0.1 }); }
function coat(c, L, hs, win, m0, m1) {                    // la vernice di sopra: più chiara e più alta dove sotto c'è il rame; win: con le finestre sulle piazzole
  var D = c.D, W = D.W * K, H = D.H * K, holes = win ? Pcb.holes(D).filter(function (h) { return !h[5]; }).map(function (h) { return [c.X(h[0]), c.Y(h[1]), (h[3] + 0.08) * Q]; }) : [];
  c.group({ paint: 'mask' }, function () { c.add({ t: 'slab', pts: round(0, 0, W, H, 7), holes: holes, z: 0, h: MB, c: m0 }); });
  c.group({ paint: 'maskCu' }, function () { art(c, L, MB - 0.02, MT - MB, m1, { grow: 0.7, full: 1, pads: win ? 'via' : 1 }); });
}
function coatB(c, hs, win, img, m0, m1) {
  var D = c.D, W = D.W * K, H = D.H * K, holes = win ? Pcb.holes(D).filter(function (h) { return !h[5]; }).map(function (h) { return [c.X(h[0]), c.Y(h[1]), (h[3] + 0.08) * Q]; }) : [];
  c.group({ paint: 'mask' }, function () { c.add({ t: 'slab', pts: round(0, 0, W, H, 7), holes: holes, z: OUT - 0.2, h: CU + 0.2, c: m0 }); });
  c.group({ paint: 'maskCu' }, function () { under(c, img, OUT - 0.32, m1, 0, 2); });
}
function solder(c, col) {                                // un cono di stagno per piedino, sotto; sopra un piccolo raccordo
  Pcb.holes(c.D).forEach(function (h) { if (h[5]) return; var x = c.X(h[0]), y = c.Y(h[1]); c.add({ t: 'rod', a: [x, y, OUT - 0.3], b: [x, y, OUT - 3.6], r: h[3] * Q * 0.92, r2: 1.2, col: TIN, metal: 1 }); c.add({ t: 'rod', a: [x, y, CU], b: [x, y, CU + 1.7], r: h[3] * Q * 0.74, r2: 1, col: TIN, metal: 1 }); });
}
function feet(c) { var W = c.D.W * K, H = c.D.H * K; [[5.5, 5.5], [W - 5.5, 5.5], [W - 5.5, H - 5.5], [5.5, H - 5.5]].forEach(function (q) { c.add({ t: 'cyl', c: [q[0], q[1], OUT - DROP], r: 2.8, len: DROP - 0.4, axis: 'z', col: BRASS, metal: 1 }); }); }

function fab(D, o) {
  var c = Ctx(D), L = o.L, W = D.W * K, H = D.H * K, M = MG * K, hs = drills(c), img = o.img, win = o.win || windows(D, img), mk = MASKS[o.color] || MASKS.verde, fin = o.finish === 'oro' ? GOLD : TIN, ink = o.color === 'bianco' ? '#20262E' : SILK;
  var PR = rect(-M, -M, W + M, H + M), BR = round(0, 0, W, H, 7), y0 = -M - 5, y1 = H + M + 5, i, x, y;
  var tool = [[-M + 5, -M + 5], [W + M - 5, -M + 5], [W + M - 5, H + M - 5], [-M + 5, H + M - 5]].map(function (q) { return [q[0], q[1], 2.6]; });      // i fori di riferimento agli angoli del pannello
  c.add({ t: 'floor', kind: 'cad', z: OUT - DROP });
  c.add({ t: 'shadow', pts: [[-M, -M, OUT - DROP], [W + M, -M, OUT - DROP], [W + M, H + M, OUT - DROP], [-M, H + M, OUT - DROP]], op: 0.2, col: '#05030B' });
  c.group({ hole: 'bed' }, function () { c.group({ above: OUT }, function () {                  // il piano della macchina: da sotto sparisce
    c.add({ t: 'box', p: [-M - 6, -M - 6, OUT - 3.4], s: [W + 2 * M + 12, H + 2 * M + 12, 3.3], c: '#465061' });
    [[-M - 2, -M - 2], [W + M + 2, -M - 2], [W + M + 2, H + M + 2], [-M - 2, H + M + 2]].forEach(function (q) { c.add({ t: 'cyl', c: [q[0], q[1], OUT - DROP], r: 3, len: DROP - 3.4, axis: 'z', col: '#2B323C' }); });
  }); });
  // i tre fogli, ancora interi
  c.group({ hole: 'raw' }, function () {
    c.group({ dyn: 'sB', hole: 'r1' }, function () { c.add({ t: 'slab', pts: PR, z: OUT, h: CU, c: COPPER, metal: 1 }); });
    c.group({ dyn: 'sF', hole: 'r2' }, function () { c.add({ t: 'slab', pts: PR, z: -T, h: T, c: FR4 }); });
    c.group({ dyn: 'sT', hole: 'r3' }, function () { c.add({ t: 'slab', pts: PR, z: 0, h: CU, c: COPPER, metal: 1 }); });
  });
  // il pannello forato, con tutto quello che ci si costruisce sopra
  c.group({ hole: 'dr' }, function () {
    c.group({ dyn: 'eF' }, function () {
      c.add({ t: 'slab', pts: BR, holes: hs, z: -T, h: T, c: FR4 });
      c.group({ clip: 'cu' }, function () { hs.forEach(function (h) { c.add({ t: 'barrel', at: [h[0], h[1]], r: h[2] - 0.05, z: OUT + 0.02, h: T + 2 * CU - 0.04, c: COPPER }); }); });
      c.group({ clip: 'tin', paint: 'tin' }, function () { hs.forEach(function (h) { c.add({ t: 'barrel', at: [h[0], h[1]], r: h[2] - 0.12, z: OUT + 0.02, h: T + 2 * CU - 0.04, c: fin }); }); });
    });
    c.group({ dyn: 'frame', hole: 'frm' }, function () {
      c.add({ t: 'slab', pts: PR, cut: BR, holes: tool, z: -T, h: T, c: FR4 });
      c.group({ clip: 'ink', paint: 'mask' }, function () { c.add({ t: 'slab', pts: PR, cut: BR, holes: tool, z: 0, h: MB, c: mk[0] }); c.add({ t: 'slab', pts: PR, cut: BR, holes: tool, z: -T - MB, h: MB, c: mk[0] }); });
    });
    c.group({ clip: 'etch', keep: -1 }, function () { c.add({ t: 'slab', pts: PR, holes: hs, z: 0, h: CU, c: COPPER, metal: 1 }); c.add({ t: 'slab', pts: PR, holes: hs, z: OUT, h: CU, c: COPPER, metal: 1 }); });
    c.add({ t: 'dots', id: 'plug', list: hs, z: OUT - 0.03, h: T + 2 * CU + 0.06, c: COPPER, metal: 1 });      // il materiale che la punta porta via
    c.group({ dyn: 'eC' }, function () {
      art(c, L, 0, CU - 0.03, COPPER, { metal: 1 });
      c.group({ clip: 'tin', paint: 'tin' }, function () { rings(c, 0, CU + 0.55, fin, 0.05); });
    });
    c.group({ dyn: 'eP' }, function () {
      under(c, img, OUT + 0.12, COPPER, 1);
      c.group({ clip: 'tin', paint: 'tin' }, function () { rings(c, OUT - 0.55, CU, fin, 0.05); });
    });
    c.group({ clip: 'lam' }, function () { c.group({ clip: 'dev', keep: -1 }, function () { c.add({ t: 'slab', pts: PR, z: CU + 0.02, h: FI, c: '#9CCBF7', op: 0.8 }); c.add({ t: 'slab', pts: PR, z: OUT - FI - 0.02, h: FI, c: '#9CCBF7', op: 0.8 }); }); });
    c.group({ clip: 'las' }, function () { c.group({ clip: 'strip', keep: -1 }, function () { art(c, L, CU, FI + 0.12, '#2B50C8', { full: 1, grow: 0.3 }); under(c, img, OUT - FI - 0.12, '#2B50C8', 0, 3); hs.forEach(function (h) { c.add({ t: 'pad', at: [h[0], h[1]], r: h[2] + 0.2, z: OUT - FI - 0.1, h: 0.2, c: '#2B50C8', both: 1 }); }); }); });
    c.group({ clip: 'ink' }, function () {
      c.group({ clip: 'win', keep: -1 }, function () { coat(c, L, hs, 0, mk[0], mk[1]); coatB(c, hs, 0, img, mk[0], mk[1]); });
      c.group({ clip: 'win' }, function () { c.group({ dyn: 'eM' }, function () { coat(c, L, hs, 1, mk[0], mk[1]); }); c.group({ dyn: 'eB' }, function () { coatB(c, hs, 1, win, mk[0], mk[1]); }); });
    });
    c.group({ clip: 'silk', dyn: 'eS', paint: 'silk' }, function () { D.parts.forEach(function (p) { silk(c, p, ink, MT, 0.14, 0.85); }); title(c, o.name, '#FFFFFF', 'nome'); });
  });
  c.add({ t: 'sticks', id: 'groove', col: '#120D20', r: 1.5, flat: 0.5, max: 40 });
  L.pads.reduce(function (s, p) { if (s.indexOf(p.n) < 0) s.push(p.n); return s; }, []).forEach(function (n) {      // un collegamento alla volta si accende durante il collaudo
    c.group({ hole: 'n' + n }, function () {
      D.tracks.forEach(function (t) { if (t.n === n) for (i = 1; i < t.pts.length; i++) { var a = t.pts[i - 1], b = t.pts[i]; if (!a[2] && !b[2]) c.add({ t: 'track', pts: [[c.X(a[0]), c.Y(a[1])], [c.X(b[0]), c.Y(b[1])]], w: t.w * Q + 1.6, z: MT, h: 0.4, c: '#8CFFB0' }); } });
      L.pads.forEach(function (p) { if (p.n === n) c.add({ t: 'pad', at: [c.X(p.x), c.Y(p.y)], r: p.rad * Q + 1.8, ri: p.hole * Q, z: CU + 0.6, h: 0.5, c: '#8CFFB0' }); });
    });
  });
  D.parts.forEach(function (p) { c.group({ dyn: 'B' + p.id, hole: 'b' + p.id }, function () { body(c, p, null, o); }); });
  c.group({ clip: 'wave' }, function () { solder(c); });
  c.group({ hole: 'feet' }, function () { feet(c); });

  // le macchine: ognuna lunga quanto il pannello, disegnata a x = 0 e portata in giro da pose()
  var bar = function (z, r, col, metal, a, b) { c.add({ t: 'rod', a: [0, a == null ? y0 : a, z], b: [0, b == null ? y1 : b, z], r: r, col: col, metal: metal ? 1 : 0 }); };
  c.group({ hole: 'mRoll', dyn: 'mRoll' }, function () { bar(CU + 8.4, 7.6, '#C3C9D2', 1); bar(CU + 34, 10, '#8FC3F5'); bar(CU + 34, 3, DARK, 0, y0 - 5, y1 + 5); c.add({ t: 'poly', pts: [[7, y0 + 5, CU + 5], [7, y1 - 5, CU + 5], [9.4, y1 - 5, CU + 32], [9.4, y0 + 5, CU + 32]], fill: '#9CCBF7', fo: 0.7, up: 0 }); });
  c.group({ hole: 'mLas', dyn: 'mLas' }, function () {
    c.add({ t: 'box', p: [-5.4, y0, 26], s: [10.8, y1 - y0, 8], c: '#56606F' }); c.add({ t: 'box', p: [-5.5, y0 - 0.1, 28], s: [11, y1 - y0 + 0.2, 1.4], c: '#2B323C' });
    c.group({ paint: 'beam' }, function () { [-1, 1].forEach(function (s) { c.add({ t: 'poly', pts: [[s * 5, y0 + 5, 26], [s * 5, y1 - 5, 26], [s * 0.7, y1 - 5, CU + 0.8], [s * 0.7, y0 + 5, CU + 0.8]], fill: '#A06BFF', fo: 0.5, up: 0 }); }); c.add({ t: 'poly', pts: [[-5, y1 - 5, 26], [5, y1 - 5, 26], [0.7, y1 - 5, CU + 0.8], [-0.7, y1 - 5, CU + 0.8]], fill: '#A06BFF', fo: 0.5, up: 0 }); c.add({ t: 'box', p: [-7, y0 + 5, CU + 0.62], s: [14, y1 - y0 - 10, 0.3], c: '#A06BFF', unlit: 1, op: 0.35 }); c.add({ t: 'box', p: [-1, y0 + 5, CU + 0.6], s: [2, y1 - y0 - 10, 0.9], c: '#E9DBFF', unlit: 1 }); });
  });
  c.group({ hole: 'mSpray', dyn: 'mSpray' }, function () {
    bar(30, 3.4, '#AEB6C1', 1); for (y = y0 + 9; y < y1 - 5; y += 11) c.add({ t: 'cyl', c: [0, y, 24], r: 2.1, len: 4, axis: 'z', col: '#56606F' });
    c.group({ paint: 'spray' }, function () { for (y = y0 + 9; y < y1 - 5; y += 11) c.add({ t: 'rod', a: [0, y, 24], b: [0, y, CU + 0.4], r: 1, r2: 7, col: '#8FD6FF', op: 0.42 }); });
  });
  c.group({ hole: 'mSq', dyn: 'mSq' }, function () { c.add({ t: 'box', p: [-1.4, y0 + 3, MT + 0.2], s: [2.8, y1 - y0 - 6, 14], c: '#E7D7A2' }); c.add({ t: 'box', p: [-5, y0 - 1, MT + 13], s: [10, y1 - y0 + 2, 9], c: '#AEB6C1' }); c.group({ paint: 'mask' }, function () { c.add({ t: 'rod', a: [-4.4, y0 + 5, MT + 2.6], b: [-4.4, y1 - 5, MT + 2.6], r: 3, col: mk[0] }); }); });
  c.group({ hole: 'mTin', dyn: 'mTin' }, function () { c.group({ paint: 'tin' }, function () { bar(CU + 3.6, 3.9, fin, 1, y0 + 4, y1 - 4); }); [-7, 7].forEach(function (q) { c.add({ t: 'box', p: [q - 1.6, y0, 9], s: [3.2, y1 - y0, 15], c: '#56606F' }); }); });
  c.group({ hole: 'mDrill', dyn: 'mDrill' }, function () { c.add({ t: 'cyl', c: [0, 0, 0], r: 1.8, len: 16, axis: 'z', col: '#E6EAEE', metal: 1 }); c.add({ t: 'cyl', c: [0, 0, 15], r: 5, len: 7, axis: 'z', col: '#8A929C', metal: 1 }); c.add({ t: 'cyl', c: [0, 0, 22], r: 9.5, len: 26, axis: 'z', col: '#56606F' }); c.add({ t: 'cyl', c: [0, 0, 26], r: 9.7, len: 2, axis: 'z', col: '#FFC918' }); });
  c.group({ hole: 'mPress', dyn: 'mPress' }, function () { c.add({ t: 'box', p: [-M - 6, -M - 6, 0.3], s: [W + 2 * M + 12, H + 2 * M + 12, 9], c: '#7D8794', metal: 1 }); c.add({ t: 'box', p: [W * 0.18, H * 0.18, 9.3], s: [W * 0.64, H * 0.64, 8], c: '#56606F' }); c.add({ t: 'cyl', c: [W / 2, H / 2, 17], r: 12, len: 60, axis: 'z', col: '#AEB6C1', metal: 1 }); });
  c.group({ hole: 'heat', dyn: 'heat' }, function () { c.add({ t: 'box', p: [-M - 6.4, -M - 6.4, 0.2], s: [W + 2 * M + 12.8, H + 2 * M + 12.8, 2.2], c: '#FF7A2E', unlit: 1, op: 0.85 }); c.add({ t: 'glow', over: 1, c: [W / 2, H + M, 2], r: Math.max(W, H) * 0.7, col: '#FF7A1A' }); });
  c.group({ hole: 'mTank', dyn: 'mTank' }, function () { c.add({ t: 'box', p: [-M - 11, -M - 11, 0], s: [W + 2 * M + 22, H + 2 * M + 22, 24], c: '#4FB9DD', op: 0.34 }); });
  c.group({ hole: 'mMill', dyn: 'mMill' }, function () { c.add({ t: 'cyl', c: [0, 0, 0], r: 2.4, len: 14, axis: 'z', col: '#E6EAEE', metal: 1 }); c.add({ t: 'cyl', c: [0, 0, 13], r: 6, len: 7, axis: 'z', col: '#8A929C', metal: 1 }); c.add({ t: 'cyl', c: [0, 0, 20], r: 10.5, len: 26, axis: 'z', col: '#56606F' }); c.add({ t: 'cyl', c: [0, 0, 24], r: 10.7, len: 2, axis: 'z', col: '#FFC918' }); });
  [['mPa', -1], ['mPb', 1]].forEach(function (q) { c.group({ hole: q[0], dyn: q[0] }, function () { var s = q[1]; c.add({ t: 'rod', a: [0, 0, 0], b: [s * 5, -6, 16], r: 0.5, r2: 1.2, col: '#FFE9A8', metal: 1 }); c.add({ t: 'rod', a: [s * 5, -6, 16], b: [s * 13, -15.6, 41], r: 2.6, r2: 4.4, col: s < 0 ? RED : DARK }); c.add({ t: 'rod', a: [s * 13, -15.6, 41], b: [s * 15, -18, 47], r: 4.6, r2: 4.6, col: '#AEB6C1', metal: 1 }); }); });
  c.group({ hole: 'mWave', dyn: 'mWave' }, function () { c.add({ t: 'rod', a: [0, -3, OUT - 5.2], b: [0, H + 3, OUT - 5.2], r: 3.6, col: '#EEF2F6', metal: 1 }); c.add({ t: 'box', p: [-7, -5, OUT - DROP + 0.1], s: [14, H + 10, 2.4], c: '#56606F' }); });

  var ld = { lo: [-M - 6, -M - 6, OUT - 2], hi: [W + M + 6, H + M + 6, 14] };
  return { ops: c.ops, lo: ld.lo, hi: ld.hi, center: [W / 2, H / 2, 0], ink: '#CDB2FF', edge: '#0F0B1C', anchors: {}, lamps: LAMPS, az: 90, pol: 50, fits: { scheda: { lo: [-4, -4, OUT - 2], hi: [W + 4, H + 4, 10] }, strati: { lo: [-4, -4, OUT - 46], hi: [W + 4, H + 4, 60], az: 62, pol: 64 }, montata: { lo: [-4, -4, OUT - DROP], hi: [W + 4, H + 4, 20] } } };
}
// quello che serve a muovere la fabbrica, calcolato una volta
function crew(D, L) {
  var c = Ctx(D), W = D.W * K, H = D.H * K, by = {}, jobs = [], out = round(-1.4, -1.4, W + 1.4, H + 1.4, 8), len = 0, acc = [0], i;
  L.pads.forEach(function (p) { (by[p.n] = by[p.n] || []).push([c.X(p.x), c.Y(p.y)]); });
  for (var n in by) for (i = 1; i < by[n].length; i++) jobs.push({ n: n, a: by[n][i - 1], b: by[n][i] });
  out.push(out[0]); for (i = 1; i < out.length; i++) { len += Math.hypot(out[i][0] - out[i - 1][0], out[i][1] - out[i - 1][1]); acc.push(len); }
  return { D: D, W: W, H: H, M: MG * K, hs: drills(c), jobs: jobs, rim: out, acc: acc, len: len, order: D.parts.slice().sort(function (a, b) { return tall(a) - tall(b) || a.x - b.x; }) };
}
var smooth = function (t) { return t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t); }, part = function (t, a, b) { return Math.max(0, Math.min(1, (t - a) / (b - a))); };
function pose(S, n, t, o) {
  o = o || {};
  var v = {}, W = S.W, H = S.H, M = S.M, A = W + M + 12, Z = -M - 12, mv = LOV3D.move, i, q, k, e;
  var done = function (s) { return n > s || (n === s && t >= 1); }, run = function (s) { return n === s && t > 0 && t < 1; };
  var sweep = function (name, s, a, b) { var u = a == null ? t : part(t, a, b), x = done(s) || (n === s && u >= 1) ? -1e5 : n === s && u > 0 ? A + (Z - A) * u : 1e5; LOV3D.clip(name, x); return n === s && u > 0 && u < 1 ? x : null; };
  var pass = function (tool, x, z) { v[tool] = x == null ? v[tool] || 0 : 1; if (x != null) mv(tool, x, 0, z || 0); };
  v.bed = n < 17 ? 1 : 0; v.raw = n < 5 ? 1 : 0; v.dr = n >= 5 ? 1 : 0; v.r1 = n >= 1 ? 1 : 0; v.r2 = n >= 2 ? 1 : 0; v.r3 = n >= 3 ? 1 : 0;
  // i fogli scendono uno sull'altro, ancora staccati; la pressa li unisce
  e = n > 4 ? 0 : n === 4 ? 1 - smooth(part(t, 0.34, 0.6)) : 1;
  var fall = function (s) { return n === s ? 62 * Math.pow(1 - smooth(t), 1.6) : 0; };
  mv('sB', 0, 0, fall(1)); mv('sF', 0, 0, 2.6 * e + fall(2)); mv('sT', 0, 0, 5.4 * e + fall(3));
  if (run(4)) { q = 5.4 * e + CU + 70 * (1 - smooth(part(t, 0, 0.34))) + 90 * smooth(part(t, 0.78, 1)); v.mPress = 1; mv('mPress', 0, 0, q); k = smooth(part(t, 0.34, 0.5)) * (1 - smooth(part(t, 0.72, 0.84))); v.heat = k > 0.02 ? 1 : 0; mv('heat', 0, 0, q); }
  // la punta va di foro in foro
  k = S.hs.length;
  if (run(5) && k) {
    i = Math.min(k - 1, Math.floor(t * k)); e = t * k - i; q = S.hs[i]; var was = S.hs[Math.max(0, i - 1)], g = smooth(part(e, 0, 0.45)), dz = e < 0.45 ? 9 : 9 - (T + 11) * Math.sin(Math.PI * part(e, 0.45, 1));
    v.mDrill = 1; mv('mDrill', was[0] + (q[0] - was[0]) * g, was[1] + (q[1] - was[1]) * g, CU + dz); LOV3D.count('plug', k - i - (e > 0.6 ? 1 : 0));
  } else LOV3D.count('plug', n > 5 || done(5) ? 0 : k);
  if (n === 6) { q = smooth(part(t, 0, 0.3)) * (1 - smooth(part(t, 0.72, 1))); v.mTank = q > 0.01 ? 1 : 0; mv('mTank', 0, 0, OUT - 27 + 22 * q); LOV3D.clip('cu', t >= 0.5 ? -1e5 : 1e5); } else LOV3D.clip('cu', n > 6 ? -1e5 : 1e5);
  pass('mRoll', sweep('lam', 7)); pass('mLas', sweep('las', 8)); q = sweep('dev', 9); pass('mSpray', q); if (q != null) LOV3D.tint('spray', '#8FD6FF');
  q = sweep('etch', 10); pass('mSpray', q); if (q != null) LOV3D.tint('spray', '#7BE08A'); q = sweep('strip', 11); pass('mSpray', q); if (q != null) LOV3D.tint('spray', '#F1E6FF');
  pass('mSq', sweep('ink', 12, 0, 0.5)); q = sweep('win', 12, 0.55, 1); pass('mSpray', q); if (q != null) LOV3D.tint('spray', '#8FD6FF');
  q = sweep('silk', 13); if (q != null) { v.mLas = 1; mv('mLas', q, 0, 0); } LOV3D.tint('beam', n === 13 ? '#FFFFFF' : '#A06BFF');
  pass('mTin', sweep('tin', 14));
  // la fresa segue il bordo, poi il telaio si solleva e se ne va
  v.frm = n < 15 || (n === 15 && t < 1) ? 1 : 0; e = n === 15 ? part(t, 0, 0.78) : 0; q = [];
  if (run(15) && e > 0) {
    var d = e * S.len, p = S.rim[0], r, z2; for (i = 1; i < S.rim.length; i++) { r = S.rim[i]; if (S.acc[i] <= d) { q.push([p[0], p[1], MB + 0.3, r[0], r[1], MB + 0.3]); p = r; } else { z2 = (d - S.acc[i - 1]) / (S.acc[i] - S.acc[i - 1]); r = [p[0] + (r[0] - p[0]) * z2, p[1] + (r[1] - p[1]) * z2]; q.push([p[0], p[1], MB + 0.3, r[0], r[1], MB + 0.3]); p = r; break; } }
    if (e < 1) { v.mMill = 1; mv('mMill', p[0], p[1], -T - 1); }
  }
  LOV3D.sticks('groove', q); mv('frame', 0, 0, n === 15 ? 120 * Math.pow(part(t, 0.8, 1), 2) : 0);
  // due sonde, un collegamento alla volta
  if (run(16) && S.jobs.length) { i = Math.min(S.jobs.length - 1, Math.floor(t * S.jobs.length)); e = t * S.jobs.length - i; q = S.jobs[i]; var w = S.jobs[Math.max(0, i - 1)], u = smooth(part(e, 0, 0.42)), up = CU + 0.8 + 12 * Math.sin(Math.PI * part(e, 0, 0.5)) * (e < 0.5 ? 1 : 0), lft = function (a, b) { return a[0] >= b[0]; }, pa = lft(q.a, q.b) ? q.a : q.b, pb = lft(q.a, q.b) ? q.b : q.a, wa = lft(w.a, w.b) ? w.a : w.b, wb = lft(w.a, w.b) ? w.b : w.a;
    v.mPa = v.mPb = 1; mv('mPb', wa[0] + (pa[0] - wa[0]) * u, wa[1] + (pa[1] - wa[1]) * u, up); mv('mPa', wb[0] + (pb[0] - wb[0]) * u, wb[1] + (pb[1] - wb[1]) * u, up); if (e > 0.5) v['n' + q.n] = 1; }
  // i pezzi scendono dal più basso al più alto, poi l'onda di stagno passa sotto
  v.feet = n >= 17 ? 1 : 0; k = S.order.length;
  S.order.forEach(function (z, i) { var u = n > 17 ? 1 : n < 17 ? 0 : part(t, 0.7 * i / k, 0.7 * (i + 1.6) / (k + 0.6)); v['b' + z.id] = u > 0 ? 1 : 0; mv('B' + z.id, 0, 0, 46 * Math.pow(1 - smooth(u), 1.5)); });
  q = sweep('wave', 17, 0.74, 1); pass('mWave', q);
  // gli strati aperti a ventaglio: o.open da 0 a 1
  e = smooth(o.open || 0); mv('eS', 0, 0, 54 * e); mv('eM', 0, 0, 36 * e); mv('eC', 0, 0, 18 * e); mv('eF', 0, 0, 0); mv('eP', 0, 0, -18 * e); mv('eB', 0, 0, -36 * e);
  if (e > 0.01) v.bed = 0;
  LOV3D.set(v);
}

// ------------------------------------------------------------------ la scheda finita e accesa
// o: { L, img, C: Pcb.circuit, color, finish, name, led, bands, sel }
function power(D, o) {
  var c = Ctx(D), L = o.L, W = D.W * K, H = D.H * K, hs = drills(c), mk = MASKS[o.color] || MASKS.verde, fin = o.finish === 'oro' ? GOLD : TIN, win = o.win || windows(D, o.img), lo = [-4, -4, OUT - DROP], hi = [W + 4, H + 4, 22], z = MT + 0.5, zb = OUT - 1.4;
  c.add({ t: 'floor', kind: 'cad', z: OUT - DROP }); c.add({ t: 'shadow', pts: [[0, 0, OUT - DROP], [W, 0, OUT - DROP], [W, H, OUT - DROP], [0, H, OUT - DROP]], op: 0.24, col: '#05030B' });
  c.add({ t: 'slab', pts: round(0, 0, W, H, 7), holes: hs, z: -T, h: T, c: FR4 });
  coat(c, L, hs, 1, mk[0], mk[1]); coatB(c, hs, 1, win, mk[0], mk[1]); rings(c, 0, CU + 0.55, fin, 0.05); rings(c, OUT - 0.55, CU, fin, 0.05);
  D.parts.forEach(function (p) { silk(c, p, o.color === 'bianco' ? '#20262E' : SILK, MT, 0.14, 0.85); }); title(c, o.name, o.color === 'bianco' ? '#20262E' : '#FFFFFF');
  solder(c); feet(c);
  D.parts.forEach(function (p) {
    var st = o.C ? o.C.B.st[p.it.id] : null, b = Pcb.box(p, 0.2);
    if (o.sel === p.id) c.add({ t: 'track', pts: [[b[0], b[1]], [b[2], b[1]], [b[2], b[3]], [b[0], b[3]], [b[0], b[1]]].map(function (q) { return [c.X(q[0]), c.Y(q[1])]; }), w: 1.6, z: MT, h: 0.9, c: '#FFC918' });
    body(c, p, st, o);
    if (p.t === 'J') { device(c, p, st, o); var a = Pcb.turn(p.r, -4.5, -17.5), e = Pcb.turn(p.r, 8.5, -3); [[a[0], a[1]], [e[0], e[1]]].forEach(function (q) { var x = c.X(p.x + q[0]), y = c.Y(p.y + q[1]); lo[0] = Math.min(lo[0], x); hi[0] = Math.max(hi[0], x); lo[1] = Math.min(lo[1], y); hi[1] = Math.max(hi[1], y); }); if (p.it.t === 'GEN') hi[2] = 78; }
  });
  if (o.C) {
    o.C.flows.forEach(function (f, i) { var pts = f.pts.map(function (q) { return [c.X(q[0]), c.Y(q[1]), q[2] ? zb : z]; }); c.group({ hole: 'f' + i }, function () { c.add({ t: 'flow', pts: pts, gap: 1.7 }); }); c.group({ hole: 'g' + i }, function () { c.add({ t: 'flow', pts: pts.slice().reverse(), gap: 1.7 }); }); });
    (o.C.back || []).forEach(function (f, i) { var a = [c.X(f.a.x), c.Y(f.a.y), zb], b = [c.X(f.b.x), c.Y(f.b.y), zb]; c.group({ hole: 'h' + i }, function () { c.add({ t: 'flow', pts: [a, b], gap: 1.7 }); }); c.group({ hole: 'i' + i }, function () { c.add({ t: 'flow', pts: [b, a], gap: 1.7 }); }); });
  }
  return { ops: c.ops, lo: lo, hi: hi, center: [W / 2, H / 2, 0], ink: '#CDB2FF', edge: '#0F0B1C', anchors: {}, lamps: LAMPS, az: 90, pol: 46 };
}
return { STEPS: STEPS, SECS: SECS, fab: fab, crew: crew, pose: pose, power: power, windows: windows, K: K, Q: Q, T: T, CU: CU, FI: FI, MB: MB, MT: MT, MG: MG, DROP: DROP, OUT: OUT, MASKS: MASKS, TIN: TIN, GOLD: GOLD, COPPER: COPPER, FR4: FR4, SILK: SILK, STEEL: STEEL, BRASS: BRASS, DARK: DARK, GREY: GREY,
  Ctx: Ctx, round: round, rect: rect, body: body, device: device, silk: silk, planeArt: planeArt, under: under, art: art, rings: rings, drills: drills, plan: plan, rats: rats, strip: strip };
})();
