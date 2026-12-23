/* LearnOnVolt: i pezzi, modellati una volta sola e usati dappertutto (banco libero, schede, laboratori).
   Ogni funzione rende un elenco di solidi per lov3d.js, in un sistema suo: z in alto, il piano d'appoggio a z = 0,
   i piedini nei punti o.pins = [[x, y], …]. Un'unità vale mezzo millimetro: su una scheda il gruppo si ingrandisce due volte.
   o.dip: di quanto i piedini scendono sotto il piano (i fori di una scheda); o.run: la quota a cui corrono in piano fino al corpo (sul banco). */
var Parts = (function () {
  'use strict';
  var TIN = '#BDC3CA', STEEL = '#C9CED6', BRASS = '#C9A227', COPPER = '#C8752F', INK = '#1E2228', GREY = '#39424F', RED = '#D93A2B';
  var PI = Math.PI;
  function wire(pts, r, col, m) {                        // un filo di metallo nudo: reofori, piedini, lamelle sottili
    var out = [], i; for (i = 0; i < pts.length; i++) if (!i || Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], pts[i][2] - pts[i - 1][2]) > 0.02) out.push(pts[i]);
    return { t: 'cable', pts: out, w: 2 * r, thin: 1, col: col || TIN, metal: 1, m: m || '' };
  }
  function lead(o, pin, to, r, col) {                    // dal foro (o dall'occhiello) fino al corpo: giù dritto, poi in piano, poi su
    if (o.bare) return null;                             // solo il corpo: i fili li mette chi lo usa
    var z = o.run || 0, pts = [[pin[0], pin[1], -(o.dip || 0)]];
    if (z > 0 && Math.hypot(to[0] - pin[0], to[1] - pin[1]) > 0.3) { pts.push([pin[0], pin[1], z]); pts.push([to[0], to[1], z]); }
    else if (Math.hypot(to[0] - pin[0], to[1] - pin[1]) > 0.3) pts.push([pin[0], pin[1], to[2]]);
    pts.push(to);
    return wire(pts, r || 0.4, col);
  }
  function arc(r, zc, a0, a1, n) { var p = [], i, a; for (i = 0; i <= n; i++) { a = a0 + (a1 - a0) * i / n; p.push([r * Math.cos(a), zc + r * Math.sin(a)]); } return p; }      // un pezzo di cerchio nel profilo di un tornio
  function lathe(c, prof, col, ex) { var q = { t: 'lathe', c: c, prof: prof, col: col }, k; for (k in (ex || {})) q[k] = ex[k]; return q; }
  function box(x0, y0, z0, x1, y1, z1, col, ex) { var q = { t: 'box', p: [x0, y0, z0], s: [x1 - x0, y1 - y0, z1 - z0], c: col }, k; for (k in (ex || {})) q[k] = ex[k]; return q; }
  function cyl(x, y, z, r, h, col, ex) { var q = { t: 'cyl', c: [x, y, z], r: r, len: h, axis: 'z', col: col }, k; for (k in (ex || {})) q[k] = ex[k]; return q; }
  function mid(o) { var p = o.pins, n = p.length; return [(p[0][0] + p[n - 1][0]) / 2, (p[0][1] + p[n - 1][1]) / 2]; }
  function post(x, y, z0, h, r) {                        // una colonnina d'ottone con la testa a vite: il morsetto dei pezzi da banco
    r = r || 1.05;
    return [lathe([x, y, z0], [[0, 0, 1], [r * 1.5, 0, 1], [r * 1.5, 0.35, 1], [r, 0.35, 1], [r, h - 0.75, 1], [r * 1.35, h - 0.75, 1], [r * 1.35, h - 0.12], [r * 1.2, h, 1], [0, h]], BRASS, { metal: 1, seg: 16 }),
      box(x - r * 1.05, y - 0.13, z0 + h - 0.02, x + r * 1.05, y + 0.13, z0 + h + 0.05, '#6E5712')];      // il taglio del cacciavite
  }
  function winding(x, y, z0, z1, r, n, col) {            // un avvolgimento di rame smaltato su un rocchetto, con le due guance
    return [cyl(x, y, z0 - 0.5, r + 0.75, 0.5, '#23272E', { m: 's' }), cyl(x, y, z1, r + 0.75, 0.5, '#23272E', { m: 's' }), cyl(x, y, z0, r - 0.28, z1 - z0, '#8F4F1C'),
      { t: 'coil', a: [x, y, z0 + 0.3], b: [x, y, z1 - 0.3], r: r, w: Math.min(0.62, (z1 - z0) / n * 1.02), n: n, seg: 14, col: col || COPPER, metal: 1, m: 'b' }];
  }

  // ---------------------------------------------------------------- pezzi con due reofori in asse
  function resistor(o) {
    var p = o.pins, L = p[1][0] - p[0][0], h = o.h == null ? 2.6 : o.h, bl = o.bl || Math.min(11, L - 3), x0 = p[0][0] + (L - bl) / 2, y = p[0][1], r = 1.95, R = 2.42, ops = [], bands = (o.bands || ['#E6C619', '#7B4BB7', '#8B5A2B']).concat([o.gold || '#C9A227']), k;
    var ring = function (q, col, i) { return lathe([x0, y, h], [[q[2] + 0.035, q[0]], [q[2] + 0.035, q[1]]], col, { axis: 'x', m: i === 3 ? 'g' : 's', seg: 20 }); }, at = [[0.95, 1.6, R], [3.15, 3.95, r], [4.75, 5.55, r], [bl - 1.6, bl - 0.95, R]];
    var prof = [[0, 0, 1], [1.2, 0.04], [2.1, 0.32], [R, 0.95], [R, 1.55], [2.2, 2.05], [r, 2.5], [r, bl - 2.5], [2.2, bl - 2.05], [R, bl - 1.55], [R, bl - 0.95], [2.1, bl - 0.32], [1.2, bl - 0.04], [0, bl]];
    ops.push(lead(o, p[0], [x0 + 0.2, y, h]), lead(o, p[1], [x0 + bl - 0.2, y, h]));
    ops.push(lathe([x0, y, h], prof, o.col || '#DDBF8A', { axis: 'x', m: 's', seg: 20 }));
    if (o.variants) { ops.push(ring(at[3], bands[3], 3)); for (k in o.variants) ops.push({ t: 'g', hole: k, kids: o.variants[k].slice(0, 3).map(function (col, i) { return ring(at[i], col, i); }) }); }      // le fasce che cambiano col valore: un gruppo per ogni valore
    else at.forEach(function (q, i) { ops.push(ring(q, bands[i], i)); });
    return ops;
  }
  function diode(o) {
    var p = o.pins, L = p[1][0] - p[0][0], h = o.h || 2.4, bl = Math.min(9.4, L - 3), x0 = p[0][0] + (L - bl) / 2, y = p[0][1], r = 2.15, ops = [], k = o.dir < 0 ? [0.9, 2.3] : [bl - 2.3, bl - 0.9];
    ops.push(lead(o, p[0], [x0 + 0.2, y, h], 0.45), lead(o, p[1], [x0 + bl - 0.2, y, h], 0.45));
    ops.push(lathe([x0, y, h], [[0, 0, 1], [r - 0.45, 0], [r, 0.4], [r, bl - 0.4], [r - 0.45, bl], [0, bl]], o.col || '#17191D', { axis: 'x', m: 'g', seg: 20 }));
    ops.push(lathe([x0, y, h], [[r + 0.03, k[0]], [r + 0.03, k[1]]], '#C9CED6', { axis: 'x', m: 's', seg: 20 }));      // la fascia dal lato da cui la corrente esce
    return ops;
  }
  function fuse(o) {
    var p = o.pins, L = p[1][0] - p[0][0], h = o.h || 2.4, bl = Math.min(10, L - 3), x0 = p[0][0] + (L - bl) / 2, y = p[0][1], ops = [], cap = { axis: 'x', metal: 1, m: 'c', seg: 20 };
    ops.push(lead(o, p[0], [x0 + 0.2, y, h]), lead(o, p[1], [x0 + bl - 0.2, y, h]));
    ops.push(lathe([x0, y, h], [[0, 0, 1], [1.75, 0], [2.0, 0.25], [2.0, 2.3, 1], [1.75, 2.3]], STEEL, cap), lathe([x0, y, h], [[1.75, bl - 2.3, 1], [2.0, bl - 2.3, 1], [2.0, bl - 0.25], [1.75, bl], [0, bl]], STEEL, cap));
    if (!o.burnt) ops.push(wire([[x0 + 2.2, y, h], [x0 + bl - 2.2, y, h]], 0.13, '#B98B45'));
    else ops.push(wire([[x0 + 2.2, y, h], [x0 + bl * 0.38, y, h - 0.5]], 0.13, '#3B3F46'), wire([[x0 + bl - 2.2, y, h], [x0 + bl * 0.62, y, h - 0.6]], 0.13, '#3B3F46'), { t: 'sph', c: [x0 + bl / 2, y, h], r: 1.5, col: '#15171A', op: 0.75 });
    ops.push(lathe([x0, y, h], [[1.72, 2.2], [1.72, bl - 2.2]], o.burnt ? '#7C7468' : '#B4C4CF', { axis: 'x', m: 'x', op: o.burnt ? 0.5 : 0.24, seg: 20 }));      // il vetro, per ultimo: dentro si vede il filo
    return ops;
  }

  // ---------------------------------------------------------------- pezzi in piedi
  function ledShape(z0, r, k) { k = k || 1; var f = r / 2.8; return [[0, z0, 1], [(r + 0.5 * f) * k, z0, 1], [(r + 0.5 * f) * k, z0 + 0.9 * f, 1], [r * k, z0 + 0.9 * f, 1]].concat(arc(r * k, z0 + 4.4 * f, 0, PI / 2, 7)); }
  function led(o) {
    var c = mid(o), z0 = o.z0 == null ? 1.7 : o.z0, r = o.r || 2.8, f = r / 2.8, lc = o.col || ['#D93A2B', '#E0453A', '#FFD9D2', '#FF5A4D', '#B0281C'], dead = o.burnt, s = o.dir < 0 ? -1 : 1, ops = [], p = o.pins, sp = Math.min(Math.abs(p[1][0] - p[0][0]) / 2, 1.3 * f);
    ops.push(lead(o, p[0], [c[0] - sp, c[1], z0 + 0.2], 0.36), lead(o, p[1], [c[0] + sp, c[1], z0 + 0.2], 0.36));
    ops.push(box(c[0] - (1.3 * s + 0.3) * f, c[1] - 0.32 * f, z0 + 0.1, c[0] - (1.3 * s - 0.3) * f, c[1] + 0.32 * f, z0 + 3.5 * f, TIN, { metal: 1 }));              // l'asta dell'anodo
    ops.push(box(c[0] + (0.25 * s - 0.95) * f, c[1] - 0.38 * f, z0 + 0.1, c[0] + (0.25 * s + 1.35) * f, c[1] + 0.38 * f, z0 + 3.0 * f, TIN, { metal: 1 }));          // l'incudine del catodo, più larga: regge il cristallo
    ops.push(lathe([c[0], c[1], 0], ledShape(z0, r), dead ? '#4A4F57' : lc[0], { m: 'g', op: dead ? 0.94 : 0.9 }));
    if (o.lit) ops.push({ t: 'g', hole: o.lit, kids: [lathe([c[0], c[1], 0], ledShape(z0, r, 1.03), lc[3], { unlit: 1 }), { t: 'glow', over: 1, c: [c[0], c[1], z0 + 4.4 * f], r: o.glow || 11, col: lc[3] }, { t: 'glow', over: 1, c: [c[0], c[1], z0 + 4.6 * f], r: 3.4 * f, col: '#FFFFFF' }] });
    if (o.over) ops.push({ t: 'g', hole: o.over, kids: [lathe([c[0], c[1], 0], ledShape(z0, r, 1.08), '#FFFFFF', { unlit: 1 }), { t: 'glow', over: 1, c: [c[0], c[1], z0 + 4.4 * f], r: (o.glow || 11) * 1.7, col: '#FFF3C4' }] });      // troppa corrente: bianco abbagliante
    return ops;
  }
  function cap(o) {                                      // condensatore elettrolitico: lattina d'alluminio nella sua guaina, con la fascia del meno
    var c = mid(o), r = o.r || 3.2, hh = o.hh || 8.2, z0 = o.z0 == null ? 1.5 : o.z0, s = o.dir < 0 ? -1 : 1, ops = [], p = o.pins, zt = z0 + hh, sp = Math.min(Math.abs(p[1][0] - p[0][0]) / 2, r - 1.0);
    ops.push(lead(o, p[0], [c[0] - sp, c[1], z0 + 0.1], 0.36), lead(o, p[1], [c[0] + sp, c[1], z0 + 0.1], 0.36));
    ops.push(cyl(c[0], c[1], z0, r - 0.45, 0.4, '#14161A', { m: 'd' }));                                                                        // il tappo di gomma
    ops.push(lathe([c[0], c[1], 0], [[r - 0.4, z0 + 0.15, 1], [r - 0.08, z0 + 0.3], [r, z0 + 0.65], [r, z0 + 1.25], [r - 0.24, z0 + 1.5], [r - 0.24, z0 + 1.8], [r, z0 + 2.05], [r, zt - 0.45], [r - 0.14, zt - 0.14], [r - 0.5, zt, 1]], o.col || '#1D2B52', { m: 's' }));
    ops.push(lathe([c[0], c[1], 0], [[r - 0.5, zt - 0.03], [0, zt - 0.03]], '#C4C9D0', { metal: 1, m: 'b' }));                                 // il fondello d'alluminio
    [[-1, 0, 1, 0], [0, -1, 0, 1]].forEach(function (q) { ops.push({ t: 'line', pts: [[c[0] + q[0] * (r - 1.1), c[1] + q[1] * (r - 1.1), zt + 0.01], [c[0] + q[2] * (r - 1.1), c[1] + q[3] * (r - 1.1), zt + 0.01]], col: '#6A717B', w: 0.1 }); });      // l'incisione di sicurezza
    ops.push(lathe([c[0], c[1], 0], [[r + 0.025, z0 + 2.2], [r + 0.025, zt - 0.55]], '#AEB9CF', { m: 's', phi: [(s > 0 ? 0 : PI) - 0.42, 0.84] }));   // la fascia chiara: da questa parte c'è il meno
    [0.34, 0.52, 0.7].forEach(function (t) { ops.push(lathe([c[0], c[1], 0], [[r + 0.04, z0 + hh * t], [r + 0.04, z0 + hh * t + 0.32]], '#1D2B52', { m: 's', phi: [(s > 0 ? 0 : PI) - 0.2, 0.4] })); });
    return ops;
  }
  function transistor(o) {                               // TO-92: mezzo cilindro nero con una faccia piatta; o.face = 1 la gira verso le y positive
    var p = o.pins, c = [p[1][0], p[1][1]], r = o.r || 3.4, z0 = o.z0 == null ? 3.6 : o.z0, hh = o.hh || 6.2, ops = [], pts = [], i, a, n = 14, f = o.face > 0 ? -1 : 1;
    for (i = 0; i <= n; i++) { a = -0.36 + (PI + 0.72) * i / n; pts.push([c[0] + r * Math.cos(a), c[1] + f * (0.55 + r * Math.sin(a))]); }
    [-1, 0, 1].forEach(function (q) { var to = [c[0] + q * Math.min(r - 1.2, 2.3), c[1] + f * 0.4, z0 + 0.2]; ops.push(o.run ? lead(o, p[q + 1], to, 0.34) : wire([[p[q + 1][0], p[q + 1][1], -(o.dip || 0)], [p[q + 1][0], p[q + 1][1], 0.8], to], 0.34)); });
    ops.push({ t: 'slab', pts: pts, z: z0, h: hh, c: o.col || '#17191D', m: 's' });
    return ops;
  }
  function buzzer(o) {
    var c = mid(o), r = o.r || 4.3, hh = o.hh || 3.9, z0 = o.z0 == null ? 0.25 : o.z0, zt = z0 + hh, ops = [], p = o.pins, sp = Math.min(Math.abs(p[1][0] - p[0][0]) / 2, r - 1.2), hr = r * 0.23;
    ops.push(lead(o, p[0], [c[0] - sp, c[1], z0 + 0.1], 0.36), lead(o, p[1], [c[0] + sp, c[1], z0 + 0.1], 0.36));
    ops.push(lathe([c[0], c[1], 0], [[0, z0, 1], [r - 0.2, z0], [r, z0 + 0.25], [r, zt - 0.5], [r - 0.14, zt - 0.14], [r - 0.5, zt, 1], [hr, zt, 1], [hr, zt - 1.2, 1], [0, zt - 1.2]], '#15171A', { m: 's' }));
    ops.push({ t: 'disc', c: [c[0], c[1], zt - 1.19], r: hr - 0.02, fill: '#050607', up: 0.01 });
    return ops;
  }
  function ntc(o) {                                      // una pastiglia: goccia di resina su due fili
    var c = mid(o), z = o.z == null ? 5.2 : o.z, ops = [], p = o.pins;
    var rn = o.r || 3.1; ops.push(lead(o, p[0], [c[0] - rn * 0.36, c[1], z - rn * 0.5], 0.34), lead(o, p[1], [c[0] + rn * 0.36, c[1], z - rn * 0.5], 0.34));
    ops.push({ t: 'sph', c: [c[0], c[1], z], r: o.r || 3.1, sq: [1, 0.3, 1], col: o.hot ? '#D2452C' : '#2E6B5E', m: 'g' });
    return ops;
  }
  function ldr(o) {                                      // la serpentina sensibile su un dischetto di ceramica, sotto una goccia trasparente
    var c = mid(o), z0 = o.z0 == null ? 1.6 : o.z0, r = o.r || 3.3, ops = [], p = o.pins, zz = [], j, sp = Math.min(Math.abs(p[1][0] - p[0][0]) / 2, r - 1.3), f = r / 3.3;
    ops.push(lead(o, p[0], [c[0] - sp, c[1], z0 + 0.1], 0.34), lead(o, p[1], [c[0] + sp, c[1], z0 + 0.1], 0.34));
    ops.push(lathe([c[0], c[1], 0], [[0, z0, 1], [r - 0.15, z0], [r, z0 + 0.15], [r, z0 + 1.3], [r - 0.2, z0 + 1.5, 1], [0, z0 + 1.5]], '#C8B79C', { m: 'd' }));
    ops.push({ t: 'disc', c: [c[0], c[1], z0 + 1.5], r: r - 0.45, fill: '#D5702A', up: 0.01 });
    for (j = 0; j < 9; j++) zz.push([c[0] + (-2.0 + j * 0.5) * f, c[1] + (j % 2 ? 1.5 : -1.5) * f * Math.sqrt(Math.max(0.1, 1 - Math.pow((j - 4) / 5.2, 2))), z0 + 1.56]);
    ops.push({ t: 'line', pts: zz, col: '#FBE9C0', w: 0.3 });
    if (o.dark) ops.push(lathe([c[0], c[1], 0], [[r + 0.5, z0 + 0.6, 1], [r + 0.5, z0 + 3.3], [r + 0.3, z0 + 3.5, 1], [0, z0 + 3.5]], '#15171A', { m: 'd' }));      // un cappuccio che fa buio
    else ops.push({ t: 'sph', c: [c[0], c[1], z0 + 1.5], r: r - 0.3, sq: [1, 1, 0.3], col: '#F3F7FA', m: 'x', op: 0.14 });
    return ops;
  }
  function bulb(o) {                                     // portalampada, virola a vite, bulbo di vetro col suo filamento
    var c = mid(o), z0 = o.z0 == null ? 1.6 : o.z0, R = o.R || 4.1, zc = z0 + 6.4, ops = [], dead = o.burnt, thr = [[0, z0, 1], [2.2, z0, 1]], i;
    for (i = 0; i < 5; i++) thr.push([i % 2 ? 2.02 : 2.3, z0 + 0.25 + i * 0.5]);
    thr.push([2.3, z0 + 2.6, 1], [1.7, z0 + 2.6]);
    ops.push(lathe([c[0], c[1], 0], thr, BRASS, { metal: 1, seg: 20 }));
    ops.push(cyl(c[0], c[1], z0 + 2.6, 0.55, 2.0, '#DCEBF2', { m: 'g', op: 0.45 }));                                                              // lo stelo di vetro
    ops.push(wire([[c[0] - 0.3, c[1], z0 + 4.4], [c[0] - 1.25, c[1], zc + 0.4]], 0.09, '#9AA1AA'), wire([[c[0] + 0.3, c[1], z0 + 4.4], [c[0] + 1.25, c[1], zc + 0.4]], 0.09, '#9AA1AA'));
    if (!dead) ops.push({ t: 'coil', a: [c[0] - 1.25, c[1], zc + 0.4], b: [c[0] + 1.25, c[1], zc + 0.4], r: 0.3, w: 0.14, n: 7, seg: 8, col: '#5E5246', metal: 1, m: 'b' });
    else ops.push(wire([[c[0] - 1.25, c[1], zc + 0.4], [c[0] - 0.5, c[1], zc - 0.1]], 0.07, '#3B3F46'));
    ops.push(lathe([c[0], c[1], 0], [[1.7, z0 + 2.6], [1.75, z0 + 3.2], [2.3, z0 + 3.9]].concat(arc(R, zc, -0.72, PI / 2, 12)), dead ? '#6A6660' : '#B4C4CF', { m: 'x', op: dead ? 0.55 : 0.26, seg: 28 }));
    if (o.lit) ops.push({ t: 'g', hole: o.lit, kids: [{ t: 'sph', c: [c[0], c[1], zc], r: R * 0.93, col: '#FFE9A6', unlit: 1 }, { t: 'glow', over: 1, c: [c[0], c[1], zc], r: o.glow || 13, col: '#FFD45C' }] });
    return ops;
  }
  function lamp(o) {                                     // la lampadina sul suo zoccolo, coi due morsetti
    var c = mid(o), p = o.pins, ops = [box(c[0] - 4, c[1] - 3.6, 0, c[0] + 4, c[1] + 3.6, 1.6, '#2F3742', { rd: 0.35, m: 's' })];
    ops.push(lead(o, p[0], [c[0] - 3.6, c[1], 1.0], 0.4), lead(o, p[1], [c[0] + 3.6, c[1], 1.0], 0.4));
    return ops.concat(bulb({ pins: p, z0: 1.6, burnt: o.burnt, lit: o.lit, glow: o.glow }));
  }

  // ---------------------------------------------------------------- comandi
  function knife(o) {                                    // interruttore a coltello: la lama d'ottone gira sul perno e si posa sull'altro morsetto. o.n = 3: un deviatore
    var p = o.pins, x0 = p[0][0], x1 = p[p.length - 1][0], y = p[0][1], L = x1 - x0, three = p.length > 2, xa = x0 + (three ? L / 2 : L * 0.3), xs = three ? [x0 + L * 0.15, x0 + L * 0.85] : [x0 + L * 0.7], ops = [], z = 3.5;
    var to = three ? (o.pos === 2 ? xs[1] : xs[0]) : xs[0], len = Math.abs(to - xa), sg = to > xa ? 1 : -1, up = three ? 0 : (o.on ? 0 : 0.62);
    ops.push(box(x0 + L * (three ? 0.11 : 0.22) - 1, y - 3, 0, x1 - L * (three ? 0.11 : 0.22) + 1, y + 3, 1.2, '#2F3742', { rd: 0.35, m: 's' }));
    ops.push(lead(o, p[0], [three ? xs[0] : xa, y, 0.9], 0.4), lead(o, p[p.length - 1], [three ? xs[1] : xs[0], y, 0.9], 0.4)); if (three) ops.push(lead(o, p[1], [xa, y, 0.9], 0.4));
    ops = ops.concat(post(xa, y, 1.2, 2.6)); xs.forEach(function (x) { ops = ops.concat(post(x, y, 1.2, 2.0)); });
    ops.push({ t: 'g', pos: [xa, y, z + 0.35], rot: [0, -up * sg, sg > 0 ? 0 : PI], kids: [                                                    // la lama, con la sua impugnatura
      box(-0.5, -0.55, -0.16, len + 0.7, 0.55, 0.16, '#D9B645', { metal: 1, rd: 0.12 }),
      lathe([len * 0.72, 0, 0.16], [[0, 0, 1], [0.5, 0], [0.5, 0.9], [1.25, 1.2], [1.45, 2.1], [1.2, 3.0], [0.5, 3.4], [0, 3.45]], RED, { m: 'g', seg: 16 })] });
    return ops;
  }
  function button(o) {                                   // pulsante: quattro zampe, coperchio d'acciaio, cappuccio che scende quando lo premi
    var c = mid(o), p = o.pins, ops = [], z0 = o.z0 || 0, f = o.f || 1, k = (o.on ? 0.75 : 2.3) * f;      // o.f: quanto è più grande (sulle schede)
    ops.push(lead(o, p[0], [c[0] - 3.1 * f, c[1], z0 + 0.9], 0.4), lead(o, p[1], [c[0] + 3.1 * f, c[1], z0 + 0.9], 0.4));
    ops.push(box(c[0] - 3.4 * f, c[1] - 3.4 * f, z0, c[0] + 3.4 * f, c[1] + 3.4 * f, z0 + 1.9 * f, '#23272E', { rd: 0.3, m: 's' }));
    ops.push(box(c[0] - 3.1 * f, c[1] - 3.1 * f, z0 + 1.9 * f, c[0] + 3.1 * f, c[1] + 3.1 * f, z0 + 2.2 * f, STEEL, { metal: 1, m: 'b', rd: 0.1 }));
    [[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(function (q) { ops.push(cyl(c[0] + q[0] * 2.45 * f, c[1] + q[1] * 2.45 * f, z0 + 2.2 * f, 0.33 * f, 0.1, '#7D848E', { metal: 1, seg: 10 })); });
    ops.push(lathe([c[0], c[1], z0 + 2.2 * f], [[0, 0, 1], [2.2 * f, 0, 1], [2.2 * f, k - 0.3], [1.95 * f, k, 1], [0, k]], o.col || '#2F7FE0', { m: 'g', seg: 22 }));
    return ops;
  }
  function pot(o) {                                      // potenziometro: corpo tondo, ghiera di metallo, manopola con la tacca
    var c = mid(o), p = o.pins, ops = [], z0 = o.z0 == null ? 0.2 : o.z0, an = (-135 + 270 * Math.max(0, Math.min(1, o.turn == null ? 0.5 : o.turn))) * PI / 180, sx = o.flip ? -1 : 1;
    ops.push(lead(o, p[0], [c[0] - 3.2, c[1], z0 + 0.8], 0.4), lead(o, p[1], [c[0] + 3.2, c[1], z0 + 0.8], 0.4));
    ops.push(lathe([c[0], c[1], z0], [[0, 0, 1], [3.75, 0], [3.95, 0.2], [3.95, 2.1], [3.7, 2.35, 1], [0, 2.35]], '#2B5FBF', { m: 's' }));
    ops.push(cyl(c[0], c[1], z0 + 2.35, 1.9, 0.55, STEEL, { metal: 1, m: 'b', seg: 6 }));
    ops.push({ t: 'g', pos: [c[0], c[1], z0 + 2.9], rz: -an * sx, kids: [
      lathe([0, 0, 0], [[0, 0, 1], [2.45, 0], [2.55, 0.25], [2.4, 2.3], [2.15, 2.6, 1], [0, 2.6]], '#E9ECEF', { m: 's', seg: 28 }),
      box(-0.22, 0.5, 2.55, 0.22, 2.35, 2.68, RED, { rd: 0.05 })] });
    return ops;
  }

  // ---------------------------------------------------------------- sorgenti e carichi
  function battery(o) {                                  // v <= 1.5: una stilo; fino a 4.5: un pacco piatto; 9: la pila a blocchetto coi due bottoni a pressione
    var p = o.pins, x0 = p[0][0], x1 = p[1][0], y = p[0][1], L = x1 - x0, a = x0 + L * 0.2, b = x1 - L * 0.2, s = o.dir < 0 ? -1 : 1, ops = [], xp = s > 0 ? b : a, len = b - a;
    if (o.v <= 1.5) {
      var z = 2.75, r = 2.6, w = { axis: 'x', seg: 22 }, g0 = s > 0 ? a : b, d = s;      // g0: il fondo piatto (il meno); d: verso il più
      ops.push(lead(o, p[0], [a - 0.3, y, z], 0.42), lead(o, p[1], [b + 0.3, y, z], 0.42));
      var P = function (q) { return q.map(function (e) { return [e[0], d > 0 ? e[1] : len - e[1], e[2]]; }).sort(function (m, n) { return m[1] - n[1]; }); };
      ops.push(lathe([a, y, z], P([[0, 0.05, 1], [r - 0.3, 0.05], [r, 0.3], [r, len - 1.5], [r - 0.2, len - 1.3, 1]]), o.col || '#2E8B57', Object.assign({ m: 's' }, w)));
      ops.push(lathe([a, y, z], P([[r - 0.2, len - 1.5, 1], [r + 0.02, len - 1.5], [r + 0.02, len - 0.8], [r - 0.15, len - 0.55, 1]]), '#1B1E23', Object.assign({ m: 's' }, w)));
      ops.push(lathe([a, y, z], P([[r - 0.15, len - 0.8, 1], [r - 0.15, len - 0.5], [1.05, len - 0.5, 1], [1.05, len - 0.05], [0.8, len + 0.15, 1], [0, len + 0.15]]), STEEL, Object.assign({ metal: 1, m: 'c' }, w)));
      ops.push(lathe([a, y, z], P([[0, 0, 1], [r - 0.3, 0]]), STEEL, Object.assign({ metal: 1 }, w)));
      return ops;
    }
    var hw = 3.5, h = o.v < 9 ? 6.4 : 5.6, capx = s > 0 ? b - 2.5 : a, body = o.v < 9 ? '#27508F' : '#252A32';
    ops.push(box(a, y - hw, 0.15, b, y + hw, h, body, { rd: 0.5, m: 's' }));
    ops.push(box(capx, y - hw - 0.03, 0.12, capx + 2.5, y + hw + 0.03, h + 0.03, o.v < 9 ? '#E8C547' : '#F08A3C', { rd: 0.5, m: 's' }));      // la fascia colorata dal lato del più
    if (o.v >= 9) {                                      // i due bottoni sulla testa: tondo il più, a corona il meno; da lì i fili vanno ai morsetti
      ops.push({ t: 'cyl', c: [s > 0 ? b : a - 0.7, y + 1.55, h / 2 + 0.1], r: 0.95, len: 0.7, axis: 'x', col: STEEL, metal: 1, m: 'c', seg: 18 });
      ops.push({ t: 'cyl', c: [s > 0 ? b : a - 0.7, y - 1.55, h / 2 + 0.1], r: 1.25, len: 0.7, axis: 'x', col: STEEL, metal: 1, m: 'c', seg: 6 });
      ops.push(lead(o, p[s > 0 ? 1 : 0], [xp + s * 0.6, y + 1.55, h / 2 + 0.1], 0.42));
      ops.push(wire([[p[s > 0 ? 0 : 1][0], y, -(o.dip || 0)], [p[s > 0 ? 0 : 1][0], y, 1.0], [s > 0 ? a - 0.9 : b + 0.9, y - hw - 0.8, 1.0], [xp + s * 1.3, y - hw - 0.8, 1.0], [xp + s * 1.3, y - 1.55, h / 2 + 0.1], [xp + s * 0.6, y - 1.55, h / 2 + 0.1]], 0.42));
    } else { ops.push(lead(o, p[0], [a + 0.3, y, 1.2], 0.42), lead(o, p[1], [b - 0.3, y, 1.2], 0.42)); }
    return ops;
  }
  function acbox(o) {                                    // l'alimentatore in alternata: una scatola con la sua fascia gialla
    var p = o.pins, x0 = p[0][0], x1 = p[1][0], y = p[0][1], L = x1 - x0, a = x0 + L * 0.2, b = x1 - L * 0.2;
    return [lead(o, p[0], [a + 0.3, y, 1.2], 0.42), lead(o, p[1], [b - 0.3, y, 1.2], 0.42), box(a, y - 3.8, 0.15, b, y + 3.8, 6, '#4B5563', { rd: 0.5, m: 's' }), box(a - 0.03, y - 3.83, 4.3, b + 0.03, y + 3.83, 4.9, '#FFC918', { m: 's' })];
  }
  function motor(o) {                                    // motorino: la cassa d'acciaio, il tappo di plastica coi due capicorda, l'alberino
    var c = mid(o), p = o.pins, ops = [];
    ops.push(lead(o, p[0], [c[0] - 2.6, c[1], 0.7], 0.4), lead(o, p[1], [c[0] + 2.6, c[1], 0.7], 0.4));
    ops.push(lathe([c[0], c[1], 0], [[0, 0.1, 1], [3.45, 0.1], [3.6, 0.25], [3.6, 1.5, 1]], '#1E2228', { m: 's' }));
    ops.push(lathe([c[0], c[1], 0], [[3.72, 1.4, 1], [3.72, 5.6], [3.5, 5.95, 1], [1.55, 5.95, 1], [1.55, 6.6], [1.35, 6.75, 1], [0, 6.75]], '#BFC5CD', { metal: 1, m: 'b' }));
    [0, 1, 2, 3].forEach(function (i) { var a = i * PI / 2 + PI / 4; ops.push(box(c[0] + 2.55 * Math.cos(a) - 0.45, c[1] + 2.55 * Math.sin(a) - 0.45, 5.96, c[0] + 2.55 * Math.cos(a) + 0.45, c[1] + 2.55 * Math.sin(a) + 0.45, 5.99, '#15171A')); });      // le feritoie
    ops.push(cyl(c[0], c[1], 6.75, 0.5, 2.9, STEEL, { metal: 1, m: 'c', seg: 12 }));
    return ops;
  }
  function prop() { return [box(-6.5, -0.95, 0, 6.5, 0.95, 0.42, '#FFC918', { rd: 0.2, m: 's' }), box(-0.95, -6.5, 0, 0.95, 6.5, 0.42, '#F0B400', { rd: 0.2, m: 's' }), cyl(0, 0, -0.3, 1.25, 1.05, '#23272E', { m: 's', seg: 16 })]; }      // l'elica, attorno al suo mozzo
  function heater(o) {                                   // una spirale di filo resistente tra due colonnine, su una base di ceramica
    var p = o.pins, x0 = p[0][0], x1 = p[1][0], y = p[0][1], L = x1 - x0, a = x0 + L * 0.25, b = x1 - L * 0.25, ops = [];
    ops.push(lead(o, p[0], [a, y, 0.9], 0.4), lead(o, p[1], [b, y, 0.9], 0.4));
    ops.push(box(a - 1.6, y - 3.5, 0, b + 1.6, y + 3.5, 1.3, '#E9E4DA', { rd: 0.3, m: 'd' }));
    ops = ops.concat(post(a, y, 1.3, 4.5, 0.9), post(b, y, 1.3, 4.5, 0.9));
    ops.push({ t: 'coil', a: [a, y, 5.0], b: [b, y, 5.0], r: 1.45, w: 0.5, n: 8, seg: 12, col: '#8B8F96', metal: 1, m: 'b' });
    if (o.hot) ops.push({ t: 'g', hole: o.hot, kids: [{ t: 'coil', a: [a, y, 5.0], b: [b, y, 5.0], r: 1.45, w: 0.64, n: 8, seg: 12, col: '#FF6A1A', unlit: 1 }, { t: 'glow', over: 1, c: [(a + b) / 2, y, 5.2], r: 13, col: '#FF7A1A' }] });      // più watt, più è rovente
    return ops;
  }
  function magnetCoil(o) {                               // elettrocalamita: un bullone di ferro avvolto di rame
    var c = mid(o), p = o.pins, ops = [box(c[0] - 4.3, c[1] - 4.3, 0, c[0] + 4.3, c[1] + 4.3, 1.4, '#2F3742', { rd: 0.35, m: 's' })];
    ops.push(cyl(c[0], c[1], 1.4, 1.5, 8.2, '#9A9FA7', { metal: 1, m: 'b' }), cyl(c[0], c[1], 9.6, 2.45, 0.85, '#A9AEB6', { metal: 1, m: 'b', seg: 6 }));
    ops = ops.concat(winding(c[0], c[1], 2.4, 7.4, 3.3, 9));
    ops.push(wire([[p[0][0], p[0][1], -(o.dip || 0)], [p[0][0], p[0][1], 1.5], [c[0] - 3.3, c[1], 1.5], [c[0] - 3.3, c[1], 2.7]], 0.24, COPPER, 'b'), wire([[p[1][0], p[1][1], -(o.dip || 0)], [p[1][0], p[1][1], 1.5], [c[0] + 4.25, c[1], 1.5], [c[0] + 4.25, c[1], 7.1], [c[0] + 3.3, c[1], 7.1]], 0.3, COPPER, 'b'));
    return ops;
  }
  function solar(o) {                                    // celletta solare: un pannello inclinato su un piede; o.rot = come pende (di solito verso chi guarda)
    var c = mid(o), p = o.pins, ops = [], sun = o.sun | 0, cell = sun === 0 ? '#27489B' : sun === 1 ? '#1D3877' : '#131F3A', ln = sun === 2 ? '#34466C' : '#9DB9EE', i, kids = [];
    ops.push(lead(o, p[0], [c[0] - 3.6, c[1], 0.8], 0.4), lead(o, p[1], [c[0] + 3.6, c[1], 0.8], 0.4));
    ops.push(lathe([c[0], c[1], 0], [[0, 0, 1], [4.4, 0], [4.6, 0.2], [4.6, 1.0], [4.3, 1.25, 1], [0, 1.25]], '#2F3742', { m: 's' }));
    ops.push(cyl(c[0], c[1], 1.25, 0.85, 3.4, STEEL, { metal: 1, m: 'b', seg: 12 }));
    kids.push(box(-5.9, -4.6, -0.35, 5.9, 4.6, 0.2, '#C4C9D0', { metal: 1, m: 'b', rd: 0.25 }), box(-5.5, -4.2, 0.2, 5.5, 4.2, 0.3, cell, { m: 'g' }));
    for (i = 1; i < 4; i++) kids.push({ t: 'line', pts: [[-5.5 + i * 2.75, -4.2, 0.32], [-5.5 + i * 2.75, 4.2, 0.32]], col: ln, w: 0.12 });
    kids.push({ t: 'line', pts: [[-5.5, 0, 0.32], [5.5, 0, 0.32]], col: ln, w: 0.12 });
    ops.push({ t: 'g', pos: [c[0], c[1], 5.0], rot: o.rot || [-0.5, 0, 0], kids: kids });
    return ops;
  }
  function tubeCoil(o) {                                 // la bobina col tubo in cui cade il magnete: o.top la cima del tubo, o.zc il centro dell'avvolgimento, o.rr il suo raggio
    var c = mid(o), p = o.pins, ops = [box(c[0] - 4.6, c[1] - 4.6, 0, c[0] + 4.6, c[1] + 4.6, 1.6, '#2F3742', { rd: 0.4, m: 's' })], rr = o.rr || 4.8, zc = o.zc || 16, top = o.top || 47, n = o.n || 8;
    ops = ops.concat(winding(c[0], c[1], zc - 3, zc + 3, rr, n));
    ops.push(wire([[p[0][0], p[0][1], -(o.dip || 0)], [p[0][0], p[0][1], 1.9], [c[0] - rr, c[1], 1.9], [c[0] - rr, c[1], zc - 2.7]], 0.3, COPPER, 'b'), wire([[p[1][0], p[1][1], -(o.dip || 0)], [p[1][0], p[1][1], 1.9], [c[0] + rr + 1, c[1], 1.9], [c[0] + rr + 1, c[1], zc + 2.7], [c[0] + rr, c[1], zc + 2.7]], 0.3, COPPER, 'b'));
    ops.push(lathe([c[0], c[1], 0], [[3.05, top, 1], [3.65, top, 1], [3.65, top + 0.9], [3.4, top + 1.1, 1], [0, top + 1.1]], '#23272E', { m: 's' }));      // il tappo
    ops.push(lathe([c[0], c[1], 0], [[3.3, 1.6], [3.3, top]], '#B4C4CF', { m: 'x', op: 0.2, seg: 28 }));                                                    // il tubo di vetro: dentro si vede il magnete
    return ops;
  }
  function magnet() { return [{ t: 'sph', c: [0, 0, 0], r: 2.6, col: '#D4D9DF', metal: 1, m: 'c' }, lathe([0, 0, 0], [[2.56, -0.45], [2.64, 0], [2.56, 0.45]], RED, { m: 'g', seg: 24 })]; }      // la sfera al neodimio, con la fascia rossa dell'equatore

  // ---------------------------------------------------------------- strumenti e pezzi composti
  function meter(o) {                                    // lo strumento da banco: scocca arrotondata, cornice e schermo (il numero lo scrive chi lo usa)
    var c = o.c, w = o.w || 7.6, d = o.d || 5.2;
    return [box(c[0] - w, c[1] - d, 0, c[0] + w, c[1] + d, 3.3, o.col || '#F08A3C', { rd: 0.55, m: 's' }), box(c[0] - w + 0.8, c[1] - d + 0.8, 3.3, c[0] + w - 0.8, c[1] + d - 0.8, 3.75, '#23272E', { rd: 0.15, m: 's' }),
      { t: 'poly', pts: [[c[0] - 6.2, c[1] - 3.6, 3.75], [c[0] + 6.2, c[1] - 3.6, 3.75], [c[0] + 6.2, c[1] + 1.7, 3.75], [c[0] - 6.2, c[1] + 1.7, 3.75]], fill: '#C3CFBC', up: 0.03 }];
  }
  function relay(o) {                                    // relè: bobina, giogo e ancora da un lato, la lamella coi contatti dall'altro. pins: [bobina, bobina, comune, contatto]
    var p = o.pins, y = p[0][1], x0 = p[0][0], x3 = p[3][0], cx = (p[0][0] + p[1][0]) / 2, ops = [], zf = o.nc ? 8.3 : 4.5;
    ops.push(box(x0 + 1, y - 4.6, 0, x3 - 1, y + 4.6, 1.2, '#2F3742', { rd: 0.35, m: 's' }));
    ops.push(cyl(cx, y, 1.2, 1.4, 7.2, '#9A9FA7', { metal: 1, m: 'b' }));
    ops = ops.concat(winding(cx, y, 2.1, 6.9, 3.25, 9));
    ops.push(wire([[p[0][0], y, -(o.dip || 0)], [p[0][0], y, 1.5], [cx - 3.25, y, 1.5], [cx - 3.25, y, 2.4]], 0.3, COPPER, 'b'), wire([[p[1][0], y, -(o.dip || 0)], [p[1][0], y, 1.5], [cx + 4.2, y, 1.5], [cx + 4.2, y, 6.6], [cx + 3.25, y, 6.6]], 0.3, COPPER, 'b'));
    ops.push(box(x0 + 1.8, y - 3.2, 1.2, x0 + 3.8, y + 3.2, 9.9, '#9A9FA7', { metal: 1, m: 'b', rd: 0.15 }));                                   // il giogo di ferro che regge l'ancora
    ops = ops.concat(post(p[2][0] + 3.2, y, 1.2, 5.2, 0.9), post(p[3][0] - 3.2, y, 1.2, zf - 1.2, 0.9));
    ops.push(lead(o, p[2], [p[2][0] + 3.2, y, 0.9], 0.4), lead(o, p[3], [p[3][0] - 3.2, y, 0.9], 0.4));
    return ops;
  }
  function cover(x0, y0, z0, x1, y1, z1) {               // un coperchio trasparente con gli spigoli che prendono luce
    return [box(x0, y0, z0, x1, y1, z1, '#A9C6E6', { op: 0.2, m: 'g', rd: 0.5 })];
  }
  function hookup(o) {                                   // un ponticello: filo isolato con le punte spellate
    var p = o.pins, x0 = p[0][0], x1 = p[1][0], y = p[0][1], z = o.z || 1.3, d = x1 > x0 ? 1 : -1;
    return [wire([[x0, y, -(o.dip || 0)], [x0, y, z], [x0 + d * 2.2, y, z]], 0.3, '#C8752F', 'b'), wire([[x1, y, -(o.dip || 0)], [x1, y, z], [x1 - d * 2.2, y, z]], 0.3, '#C8752F', 'b'),
      { t: 'cable', pts: [[x0 + d * 1.5, y, z], [x1 - d * 1.5, y, z]], col: o.col || GREY, w: 1.5, m: 's' }];
  }

  // ---------------------------------------------------------------- per chi li usa
  function stamp(ops, tag, det) { ops.forEach(function (q) { if (tag && q.tag == null) q.tag = tag; if (det && q.det == null) q.det = det; if (q.kids) stamp(q.kids, tag, det); }); return ops; }      // ogni solido porta il nome del suo pezzo
  var MAKE = { resistor: resistor, diode: diode, fuse: fuse, led: led, cap: cap, transistor: transistor, buzzer: buzzer, ntc: ntc, ldr: ldr, bulb: bulb, lamp: lamp, knife: knife, button: button, pot: pot, battery: battery, acbox: acbox,
    motor: motor, prop: prop, heater: heater, magnetCoil: magnetCoil, solar: solar, tubeCoil: tubeCoil, magnet: magnet, meter: meter, relay: relay, hookup: hookup };
  function group(ops, pos, rz, sc, tag, det) { var g = { t: 'g', kids: stamp(ops.filter(Boolean), tag, det) }; if (pos) g.pos = pos; if (rz) g.rz = rz; if (sc) g.sc = sc; return g; }
  function build(op) { var f = MAKE[op.k], g = group(f ? f(op.o || {}) : [], op.pos, op.rz, op.sc, op.tag, op.det); if (op.rot) g.rot = op.rot; return g; }      // un solido {t: 'part', k, o, pos, rz, sc}: così i laboratori (scenes.py) chiamano i pezzi per nome
  var out = { build: build, group: group, stamp: stamp, wire: wire, lead: lead, post: post, winding: winding, cover: cover, box: box, cyl: cyl, lathe: lathe, arc: arc, TIN: TIN, STEEL: STEEL, BRASS: BRASS, COPPER: COPPER };
  for (var k in MAKE) out[k] = MAKE[k];
  return out;
})();
if (typeof module !== 'undefined') module.exports = Parts;
