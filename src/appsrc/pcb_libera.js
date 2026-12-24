/* LearnOnVolt: dal circuito alla scheda. Si sceglie un circuito (quello sul banco, uno pronto, o una scheda vuota), si dispongono i pezzi, si tracciano
   le piste, si fabbrica la scheda un passaggio alla volta e alla fine la si accende. Il modello sta in pcb_model.js, il disegno in pcb_scene.js. */
(function () {
'use strict';
var B = LOV.banco, PS = PcbScene, K = PS.K, SAVE = 'learnonvolt-pcb-v1', LAST = PS.STEPS.length;
var KITS = @@KITS@@, FAB = @@FAB@@, WHY = @@WHY@@, TOOLS = @@TOOLS@@;
var PHASES = [['pezzi', 'Pezzi'], ['piste', 'Piste'], ['fabbrica', 'Fabbrica'], ['prova', 'Prova']];
var COLORS = ['verde', 'blu', 'rosso', 'nero', 'viola', 'bianco'];
var THIN = Pcb.THIN, WIDE = Pcb.WIDE, num = B.num;
var mmOf = function (u) { return Math.round(u * Pcb.MM); };
function copy(o) { return JSON.parse(JSON.stringify(o)); }
function sound(D) { return D && Array.isArray(D.parts) && Array.isArray(D.tracks) && D.W > 0 && D.H > 0 && D.parts.every(function (p) { return p && Pcb.FP[p.t] && p.it && Array.isArray(p.pins) && p.pins.length === Pcb.FP[p.t].pads.length && isFinite(p.x) && isFinite(p.y); }) && D.tracks.every(function (t) { return t && Array.isArray(t.pts) && t.pts.length > 1; }); }
function load() { try { var d = JSON.parse(localStorage.getItem(SAVE)); if (d && sound(d.D)) return d; } catch (e) {} return null; }
function onBench() {                                     // i pezzi del banco che possono finire su una scheda
  var raw = null, d, k, n = 0, it = {}; try { raw = localStorage.getItem(B.SAVE); d = JSON.parse(raw); } catch (e) {}
  if (d && d.items) for (k in d.items) if (d.items[k] && B.NAME[d.items[k].t] != null) { it[k] = d.items[k]; if (!/^(W|A|V|X2)$/.test(d.items[k].t)) n++; }
  return { raw: raw || '', items: it, n: n };
}
var low = function (t) { var n = B.NAME[t] || ''; return n === 'LED' ? n : n.charAt(0).toLowerCase() + n.slice(1); };
function pinName(p, i) {
  var it = p.it, t = it.t;
  if (/^(BAT|SOL)$/.test(t)) return (it.dir > 0) === (i === 1) ? '+' : '−';
  if (/^(LED|D|BUZ)$/.test(t)) return (it.dir > 0) === (i === 0) ? '+' : '−';
  if (t === 'Q') return ['collettore', 'base', 'emettitore'][i];
  if (t === 'RL') return i < 2 ? 'bobina' : 'contatto';
  if (t === 'DV') return ['lato 1', 'centro', 'lato 2'][i];
  return String(i + 1);
}
function pinSay(q) { var n = pinName(q.p, q.i); return q.p.ref + (/^\d$/.test(n) ? ' (piedino ' + n + ')' : ' (' + n + ')'); }
function many(l) { return l.length < 2 ? l.join('') : l.slice(0, -1).join(', ') + ' e ' + l[l.length - 1]; }

// ------------------------------------------------------------------ la scheda vista di taglio: uno strato in più a ogni passaggio
function slice(n, color, finish) {
  var o = [], XA = 50, XT = 131, XB = 208, X1 = 262, hw = 7, pd = 19, tw = 13, mk = PS.MASKS[color] || PS.MASKS.verde, fin = finish === 'oro' ? '#E6BF56' : '#CDD3DB', g = n < 4 ? 4 : 0, x0 = n >= 15 ? 12 : 0, x1 = n >= 15 ? X1 - 12 : X1;
  var CU = '#C9774A', FR = '#A89D6B', r = function (a, y, b, h, c, rx) { if (b > a) o.push('<rect x="' + a + '" y="' + y + '" width="' + (b - a) + '" height="' + h + '" fill="' + c + '"' + (rx ? ' rx="' + rx + '"' : '') + '/>'); };
  var spans = function (y, h, c, l) { l.forEach(function (q) { r(q[0], y, q[1], h, c); }); };
  var holes = n >= 5 ? [[x0, XA - hw], [XA + hw, XB - hw], [XB + hw, x1]] : [[x0, x1]];                      // quello che i fori lasciano
  var top = [[XA - pd, XA + pd], [XT - tw, XT + tw], [XB - pd, XB + pd]], bot = [[x0 + 5, XB - pd - 12], [XB - pd, XB + pd], [XB + pd + 12, x1 - 5]];
  var drill = function (l) { if (n < 5) return l; var a = []; l.forEach(function (q) { [XA, XB].forEach(function (c) { if (q[0] < c - hw && q[1] > c + hw) { a.push([q[0], c - hw]); q = [c + hw, q[1]]; } }); a.push(q); }); return a; };
  if (n >= 2) spans(30, 28, FR, holes);
  if (n >= 2) for (var i = 0; i < 9; i++) holes.forEach(function (q) { r(q[0], 33 + i * 2.8, q[1], 0.6, 'rgba(255,255,255,.16)'); });      // le trame di vetro
  if (n >= 3) spans(23 - g, 7, CU, n >= 10 ? drill(top) : holes);
  if (n >= 1) spans(58 + (n >= 2 ? g : 0), 7, CU, n >= 10 ? drill(bot) : holes);
  if (n >= 6) [XA, XB].forEach(function (c) { r(c - hw, 23, c - hw + 2.6, 42, CU); r(c + hw - 2.6, 23, c + hw, 42, CU); });
  if (n >= 7 && n < 9) { r(x0, 18, x1, 5, '#9CCBF7'); r(x0, 65, x1, 5, '#9CCBF7'); }
  if (n >= 8 && n < 11) { spans(18, 5, '#3A63E0', top); spans(65, 5, '#3A63E0', bot); }
  if (n >= 12) {
    var w = pd + 2; spans(26, 4, mk[0], [[x0, XA - w], [XA + w, XT - tw - 3], [XT + tw + 3, XB - w], [XB + w, x1]]);
    o.push('<path d="M' + (XT - tw - 3) + ' 30v-7a4 4 0 0 1 4-4h' + (2 * tw - 2) + 'a4 4 0 0 1 4 4v7h-3.4v-5.5a1.6 1.6 0 0 0-1.6-1.6h' + (3.2 - 2 * tw) + 'a1.6 1.6 0 0 0-1.6 1.6v5.500z" fill="' + mk[1] + '"/>');
    spans(58, 4, mk[0], [[x0, x0 + 5], [XB - pd - 12, XB - pd - 3], [XB + pd + 3, XB + pd + 12], [x1 - 5, x1]]); spans(65, 4, mk[1], [[x0 + 3, XA - w], [XA + w, XB - pd - 9], [XB + pd + 9, x1 - 3]]);
  }
  if (n >= 13) r(XA + w + 6, 23.4, XT - tw - 9, 2.6, color === 'bianco' ? '#20262E' : '#FFFFFF');
  if (n >= 14) [XA, XB].forEach(function (c) { [[c - pd, c - hw], [c + hw, c + pd]].forEach(function (q) { r(q[0], 20, q[1], 3.4, fin, 1.4); r(q[0], 64.8, q[1], 3.4, fin, 1.4); }); r(c - hw + 2.4, 20, c - hw + 4, 48, fin); r(c + hw - 4, 20, c + hw - 2.4, 48, fin); });
  if (n >= 17) [XA, XB].forEach(function (c) { o.push('<path d="M' + (c - pd) + ' 67.500Q' + (c - 5) + ' 69 ' + (c - 2.6) + ' 79h5.200Q' + (c + 5) + ' 69 ' + (c + pd) + ' 67.500z" fill="#CDD3DB"/>'); r(c - hw + 2.4, 20, c + hw - 2.4, 48, '#CDD3DB'); r(c - 2.2, 0, c + 2.2, 82, '#F2F4F7'); });
  // i nomi, a destra di quello che c'è già
  var tag = function (y, a, b) { o.push('<path d="M' + (x1 + 2) + ' ' + y + 'H' + (X1 + 9) + '" stroke="#7F848E" stroke-width="1"/><text x="' + (X1 + 13) + '" y="' + (y + 4) + '" fill="#C6C8CC" font-size="12.500">' + a + (b ? '<tspan fill="#979BA3"> ' + b + '</tspan>' : '') + '</text>'); };
  if (n >= 13) tag(13, 'scritte'); else if (n >= 12) tag(13, 'vernice'); else if (n >= 7 && n < 11) tag(13, 'film');
  if (n >= 3) tag(28 - (n < 4 ? 5 : 0), n >= 12 ? 'rame e vernice' : 'rame', n >= 12 ? '' : '35 µm'); if (n >= 2) tag(46, 'isolante', ''); if (n >= 1) tag(n < 4 && n > 1 ? 66 : 64, n >= 12 ? 'massa e vernice' : 'massa', n >= 12 ? '' : '35 µm');
  return '<svg viewBox="0 0 370 84" width="100%" height="84" preserveAspectRatio="xMinYMid meet" style="display:block;font-family:Barlow Semi Condensed,Arial,sans-serif" aria-hidden="true">' + (n ? o.join('') : '<path d="M0 66h370" stroke="#4A4F57" stroke-width="2" stroke-dasharray="4 5"/><text x="0" y="52" fill="#979BA3" font-size="14">Qui vedrai la scheda di taglio, strato dopo strato.</text>') + '</svg>';
}

class Component extends DCLogic {
  constructor(props) {
    super(props);
    var d = load(), bench = onBench();
    this.S = d ? { src: d.src, D: d.D, n: Math.max(0, Math.min(LAST, d.n | 0)), made: d.made || '', color: PS.MASKS[d.color] ? d.color : 'verde', finish: d.finish === 'oro' ? 'oro' : 'stagno', name: String(d.name || '').slice(0, 18), wide: !!d.wide } : null;
    if (this.S && this.S.D.fix == null) this.S.D.fix = this.S.D.nets;
    this.kits = {}; this.warm = {}; this.spd = {}; this.ang = {}; this.pull = {}; this.press = {}; this.click = {};
    this.undo = [];                                      // i passi indietro nel progetto
    this.C = null; this.at = 1; this.anim = null; this.fall = null; this.on = false; this.drag = null;
    var ph = d && /^(pezzi|piste|fabbrica|prova)$/.test(d.phase) ? d.phase : 'scegli';
    if (ph === 'prova' && !(this.S.n === LAST && this.S.made === this.sign())) ph = 'fabbrica';
    if (LOV.daBanco && bench.n > 1) { ph = 'scegli'; d = null; } LOV.daBanco = false;      // si arriva dal banco con «Fanne una scheda»
    this.state = { phase: ph, pick: d ? null : bench.n > 1 ? 'banco' : 'led', sel: null, pin: null, track: null, tool: null, rev: 0, tick: 0, note: null, open: false, list: false, show: null, sure: false };
    LOV.__pcb = this;                                    // per le prove
  }
  save() { var S = this.S; try { if (S) localStorage.setItem(SAVE, JSON.stringify({ src: S.src, D: S.D, n: S.n, made: S.made, color: S.color, finish: S.finish, name: S.name, wide: S.wide, phase: this.state.phase === 'scegli' ? 'pezzi' : this.state.phase })); } catch (e) {} }
  sign() { var D = this.S.D; return JSON.stringify([D.W, D.H, D.parts.map(function (p) { return [p.id, p.x, p.y, p.r, p.pins]; }), D.tracks.map(function (t) { return [t.n, t.w, t.pts]; })]); }      // l'impronta del progetto: se cambia, la scheda va rifatta
  // ---------------------------------------------------------------- i circuiti tra cui scegliere, già disposti e tracciati per l'anteprima
  kit(id) {
    var b = id === 'banco' ? onBench() : null, key = b ? b.raw : id, q = this.kits[id], D, L;
    if (q && q.key === key) return q;
    if (id === 'vuota') D = { W: 32, H: 26, parts: [], nets: 1, gnd: 0, fix: 0, tracks: [], left: {} };
    else {
      if (b) {                                           // del circuito sul banco si provano più disposizioni e si tiene la migliore
        for (var j = 0, z; j < (b.n > 12 ? 1 : 4); j++) { z = Pcb.fromBench(b.items); Pcb.place(z, { seed: 7 + 13 * j }); if (!D || z.cost < D.cost) D = z; }
      } else D = Pcb.fromKit(id);
      D.fix = D.nets; Pcb.auto(D);
    }
    L = Pcb.links(D);
    return (this.kits[id] = { key: key, D: D, L: L, img: PS.planeArt(D, L) });
  }
  slow() { var b = onBench(), q = this.kits.banco; return b.n > 14 && !(q && q.key === b.raw); }      // un circuito grande sul banco, ancora da disporre: ci vuole qualche istante
  start(id) {
    var q = this.kit(id), D = copy(q.D); D.tracks = [];
    this.S = { src: id, D: D, n: 0, made: '', color: 'verde', finish: 'stagno', name: (KITS[id] || {}).label || 'LearnOnVolt', wide: false };
    this.undo = []; this.C = null; this.go('pezzi', { pick: null, note: D.left && D.left.A ? 'L’amperometro resta sul banco: al suo posto passerà una pista.' : D.left && D.left.V ? 'Il voltmetro resta sul banco: sulla scheda vanno solo i pezzi del circuito.' : null });
  }
  go(phase, more) {
    var S = this.S, s = { phase: phase, sel: null, pin: null, track: null, tool: null, note: null, open: false, list: false, show: null, sure: false, rev: this.state.rev + 1 }, k;
    for (k in (more || {})) s[k] = more[k];
    if (S && !S.D.parts.length && /^(piste|fabbrica|prova)$/.test(phase)) { this.setState({ note: 'Prima metti qualche pezzo sulla scheda.' }); return; }
    this.stop(); B.audio(true); this.undo = [];
    if (phase === 'fabbrica') { var g = this.sign(); if (S.made !== g) { S.n = 0; S.made = g; } this.at = 1; this.lastPose = null; }
    if (phase === 'prova' && !(S.n === LAST && S.made === this.sign())) { this.setState({ note: 'Prima finisci la fabbrica: la scheda si accende quando i pezzi sono saldati.' }); return; }
    if (phase === 'prova') this.fresh();
    this.setState(s); this.save();
  }
  stop() { this.anim = null; this.fall = null; this.drag = null; B.beep(false); }
  // ---------------------------------------------------------------- il progetto: ogni modifica si può annullare
  mark() { var D = this.S.D; this.undo.push(JSON.stringify({ W: D.W, H: D.H, m: D.m, nets: D.nets, parts: D.parts, tracks: D.tracks })); if (this.undo.length > 40) this.undo.shift(); }
  back() { var q = this.undo.pop(), D = this.S.D, k; if (!q) return; q = JSON.parse(q); for (k in q) D[k] = q[k]; this.setState({ sel: null, pin: null, track: null, note: null, rev: this.state.rev + 1 }); this.save(); }
  done(more) { var s = { rev: this.state.rev + 1, note: null }, k; for (k in (more || {})) s[k] = more[k]; this.save(); this.setState(s); }
  spin(p) {                                              // gira un pezzo attorno al suo centro; se lì non ci sta, cerca il posto libero più vicino
    var D = this.S.D, was = Pcb.pads(p), b = Pcb.box(p), cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2, o = { x: p.x, y: p.y, r: p.r }, self = this;
    this.mark();
    for (var k = 1; k < 4; k++) { p.r = (o.r + k) % 4; if (this.nearFree(p, cx, cy)) { Pcb.moved(D, was, p); self.done(); return; } }
    p.x = o.x; p.y = o.y; p.r = o.r; this.undo.pop(); this.setState({ note: 'Qui non c’è posto per girarlo: spostalo, o allarga la scheda.' });
  }
  nearFree(p, cx, cy, reach) {                           // mette p col centro il più vicino possibile a (cx, cy), senza pestare gli altri
    var D = this.S.D, best = null, bd = 1e9, x, y, b, d; reach = reach == null ? 6 : reach; p.x = 0; p.y = 0; b = Pcb.box(p);
    var x0 = 2 * Math.round((cx - (b[0] + b[2]) / 2) / 2), y0 = 2 * Math.round((cy - (b[1] + b[3]) / 2) / 2);
    for (y = y0 - reach; y <= y0 + reach; y += 2) for (x = x0 - reach; x <= x0 + reach; x += 2) { d = Math.hypot(x + (b[0] + b[2]) / 2 - cx, y + (b[1] + b[3]) / 2 - cy); if (d < bd) { p.x = x; p.y = y; if (Pcb.free(D, p)) { bd = d; best = [x, y]; } } }
    if (!best) return false; p.x = best[0]; p.y = best[1]; return true;
  }
  shuffle() {                                            // una disposizione nuova, sempre ordinata
    var D = this.S.D, self = this, best = null, k, q; if (D.parts.length < 2) return;
    this.mark(); this.seed = (this.seed || 7) + 1;
    for (k = 0; k < 3; k++) { q = copy(D); q.tracks = []; q.parts.forEach(function (p) { p.at = null; }); Pcb.place(q, { seed: self.seed * 31 + k }); if (!best || q.cost < best.cost) best = q; }
    D.parts = best.parts; D.W = best.W; D.H = best.H; D.m = best.m; D.tracks = [];
    if (D.fix < D.nets) Pcb.renet(D);
    this.done({ sel: null });
  }
  grow() { var D = this.S.D, l = [1, 3, 6], i = l.indexOf(D.m || 0); if (!D.parts.length) { var w = [32, 40, 48], j = (w.indexOf(D.W) + 1) % 3; D.W = w[j]; D.H = [26, 32, 38][j]; } else { this.mark(); Pcb.frame(D, l[(i + 1) % 3]); } this.done(); }
  // ---------------------------------------------------------------- le dita sul progetto
  spot(pt) { return pt ? { x: this.S.D.W - pt.x / K, y: pt.y / K } : null; }
  padNear(q, r, f) { var best = null, bd = r; this.L.pads.forEach(function (p) { var d = Math.hypot(p.x - q.x, p.y - q.y); if (d < bd && (!f || f(p))) { bd = d; best = p; } }); return best; }
  trackNear(q, r) { var best = null, bd = r; this.S.D.tracks.forEach(function (t, i) { for (var j = 1; j < t.pts.length; j++) { var a = t.pts[j - 1], b = t.pts[j]; if (a[2] !== b[2]) continue; var d = Pcb.segDist(q.x, q.y, a[0], a[1], b[0], b[1]) - (a[2] ? 0 : 0.12); if (d < bd) { bd = d; best = i; } } }); return best; }
  grab(tag, pt, ray, kind) {
    var st = this.state, D = this.S && this.S.D, q = this.spot(pt), p; if (!D || !q || this.reveal) return null;
    if (st.phase === 'pezzi') {
      if (st.tool) return null;
      p = tag && D.parts.filter(function (z) { return z.id === tag; })[0] || D.parts.filter(function (z) { var b = Pcb.box(z); return q.x > b[0] && q.x < b[2] && q.y > b[1] && q.y < b[3]; })[0];
      return p ? { k: 'p', p: p, ox: p.x - q.x, oy: p.y - q.y, x0: p.x, y0: p.y, was: Pcb.pads(p) } : null;
    }
    if (st.phase === 'piste') { p = this.padNear(q, kind === 'mouse' ? 1.3 : 2); return p ? { k: 't', a: p, trail: new Uint8Array((D.W + 1) * (D.H + 1)), pts: null } : null; }
    return null;
  }
  move(g, pt) {
    var D = this.S.D, q = this.spot(pt), self = this; if (!q) return;
    if (g.k === 'p') {
      if (!g.live) { g.live = true; this.mark(); if (this.state.sel !== g.p.id) this.setState({ sel: g.p.id, note: null }); }
      var x = 2 * Math.round((q.x + g.ox) / 2), y = 2 * Math.round((q.y + g.oy) / 2), o = [g.p.x, g.p.y];
      if (x === o[0] && y === o[1]) return;
      g.p.x = x; g.p.y = y; if (!Pcb.free(D, g.p)) { var b = Pcb.box(g.p); if (!this.nearFree(g.p, (b[0] + b[2]) / 2, (b[1] + b[3]) / 2, 2)) { g.p.x = o[0]; g.p.y = o[1]; return; } }      // si aggancia al posto libero più vicino al dito
      if (g.p.x === o[0] && g.p.y === o[1]) return;
      LOV3D.move('B' + g.p.id, (this.base[g.p.id][0] - g.p.x) * K, (g.p.y - this.base[g.p.id][1]) * K, 0);
      var T = D.tracks; D.tracks = T.filter(function (t) { var a = t.pts[0], z = t.pts[t.pts.length - 1]; return !g.was.some(function (w) { return (w.x === a[0] && w.y === a[1]) || (w.x === z[0] && w.y === z[1]); }); }); this.L = Pcb.links(D); D.tracks = T;
      LOV3D.sticks('rats', PS.rats(D, this.L)); return;
    }
    // una pista che segue il dito: passa vicino alla sua traccia e si aggancia a una piazzola dello stesso collegamento
    if (!g.live) { g.live = true; this.drag = g; if (this.state.pin !== g.a.p.id + '.' + g.a.i) this.setState({ pin: g.a.p.id + '.' + g.a.i, track: null, note: null }); }
    var a = this.L.pads.filter(function (z) { return z.p.id === g.a.p.id && z.i === g.a.i; })[0], nx = Math.max(1, Math.min(D.W - 1, Math.round(q.x))), ny = Math.max(1, Math.min(D.H - 1, Math.round(q.y))), i, j;
    for (i = -1; i <= 1; i++) for (j = -1; j <= 1; j++) if (nx + i >= 0 && ny + j >= 0 && nx + i <= D.W && ny + j <= D.H) g.trail[(ny + j) * (D.W + 1) + nx + i] = 1;
    var goal = this.padNear(q, 2.1, function (z) { return z !== a && z.c !== a.c && self.mate(a, z); }), key = goal ? goal.p.id + '.' + goal.i : nx + ',' + ny; if (key === g.key) return; g.key = key; g.goal = goal;
    var w = this.S.wide ? WIDE : THIN, r = Pcb.route(D, a.n, w, [[a.x, a.y, 0], [a.x, a.y, 1]], goal ? [[goal.x, goal.y, 0], [goal.x, goal.y, 1]] : [[nx, ny, 0]], { pads: this.L.pads, trail: g.trail, n2: goal ? goal.n : null });
    g.pts = r ? r.pts : null; var s = PS.strip(D, g.pts || [], w); LOV3D.sticks('prev', s[0], w * PS.Q / 2); LOV3D.sticks('prevB', s[1], w * PS.Q / 2);
  }
  mate(a, b) { return a.n === b.n || Pcb.loose(this.S.D, a.n) || Pcb.loose(this.S.D, b.n); }      // queste due piazzole si possono unire?
  leave(g, pt, off) {
    var D = this.S.D; this.drag = null;
    if (g.k === 'p') { if (off) { g.p.x = g.x0; g.p.y = g.y0; } if (g.p.x === g.x0 && g.p.y === g.y0) { this.undo.pop(); this.done(); } else { Pcb.moved(D, g.was, g.p); this.done(); } return; }
    LOV3D.sticks('prev', []); LOV3D.sticks('prevB', []);
    if (off) return;
    if (g.goal && g.pts) { this.lay(g.a, g.goal, g.pts); return; }
    var q = this.spot(pt), z = q && this.padNear(q, 1.6), a = this.L.pads.filter(function (w) { return w.p.id === g.a.p.id && w.i === g.a.i; })[0];
    this.setState({ note: z && z !== a && z.c === a.c ? 'Queste due piazzole sono già unite dal rame.' : z && z !== a && !this.mate(a, z) ? pinSay(a) + ' e ' + pinSay(z) + ' appartengono a due collegamenti diversi: unirli sarebbe un cortocircuito.' : g.goal ? 'Di qui non si passa: gira al largo, o togli una pista che dà fastidio.' : 'La pista deve finire su una piazzola accesa di giallo.' });
  }
  lay(a, b, pts) {                                       // posa una pista tra due piazzole
    var D = this.S.D, n; this.mark(); n = Pcb.join(D, a.n, b.n); if (n < 0) { this.undo.pop(); return; }
    D.tracks.push({ n: n, w: this.S.wide ? WIDE : THIN, pts: pts, by: 'u' }); this.done({ pin: null, track: null });
  }
  connect(a, b) {                                        // tocchi una piazzola, poi un'altra: la strada la trova il programma
    var D = this.S.D, w = this.S.wide ? WIDE : THIN, r, thin = false, ends = [[a.x, a.y, 0], [a.x, a.y, 1]], to = [[b.x, b.y, 0], [b.x, b.y, 1]], o = { pads: this.L.pads, n2: b.n };
    r = Pcb.route(D, a.n, w, ends, to, o); if (!r && w === WIDE) { r = Pcb.route(D, a.n, THIN, ends, to, o); thin = !!r; }
    if (!r) { this.setState({ note: 'Tra queste due piazzole non c’è più spazio: togli o sposta una pista vicina.' }); return; }
    var was = this.S.wide; if (thin) this.S.wide = false; this.lay(a, b, r.pts); this.S.wide = was;
    var under = r.pts.some(function (q) { return q[2]; }), via = Pcb.vias({ pts: r.pts }).length;
    if (thin) this.setState({ note: 'Larga non ci stava: l’ho fatta sottile.' }); else if (under) this.setState({ note: via ? 'Sopra non c’era posto: la pista scende sotto in un foro di passaggio, una via, e poi risale.' : 'Sopra non c’era posto: questa pista passa sotto, da un piedino all’altro. Il piano di massa le si apre attorno.' });
  }
  touch(tag, pt) {
    var st = this.state, S = this.S, D = S && S.D, q = this.spot(pt), self = this, p, i, z; B.audio(true); if (this.reveal) return;
    if (st.phase === 'scegli') return;
    if (st.phase === 'prova') { p = D.parts.filter(function (w) { return w.id === tag; })[0]; if (p) this.poke(p); else if (st.sel) this.setState({ sel: null, rev: st.rev + 1 }); return; }
    if (st.phase === 'fabbrica' || !q) return;
    if (st.phase === 'pezzi') {
      p = D.parts.filter(function (w) { return w.id === tag; })[0] || D.parts.filter(function (w) { var b = Pcb.box(w); return q.x > b[0] && q.x < b[2] && q.y > b[1] && q.y < b[3]; })[0];
      if (st.tool === 'X') { if (p) { this.mark(); Pcb.drop(D, p); this.done({ sel: null }); } return; }
      if (st.tool && !p) {
        this.mark(); z = Pcb.add(D, B.make(st.tool, 'x'), 0, 0, Pcb.OFF[st.tool] && q.y > D.H * 0.6 ? 2 : 0); if (z.it.t === 'BAT') z.it.dir = 1;
        if (!this.nearFree(z, q.x, q.y)) { this.back(); this.setState({ note: 'Qui non c’è posto: prova più in là, o allarga la scheda.' }); return; }
        this.done({ sel: z.id }); return;
      }
      this.setState({ sel: p && st.sel !== p.id ? p.id : null, tool: p ? null : st.tool, note: null, rev: st.rev + 1 }); return;
    }
    // piste
    z = this.padNear(q, 1.9); i = this.trackNear(q, 0.9);
    if (z && (i == null || Math.hypot(z.x - q.x, z.y - q.y) < 1.05)) {
      var a = st.pin ? this.L.pads.filter(function (w) { return w.p.id + '.' + w.i === st.pin; })[0] : null;
      if (a === z) { this.setState({ pin: null, note: null, rev: st.rev + 1 }); return; }
      if (a && a.c !== z.c && this.mate(a, z)) { this.connect(a, z); return; }
      this.setState({ pin: z.p.id + '.' + z.i, track: null, rev: st.rev + 1, note: a && a.c === z.c && a.n === z.n && a.n !== D.gnd ? 'Queste due piazzole sono già unite dal rame.' : a && !this.mate(a, z) ? pinSay(a) + ' e ' + pinSay(z) + ' appartengono a due collegamenti diversi: unirli sarebbe un cortocircuito.' : null }); return;
    }
    this.setState({ track: i != null && st.track !== i ? i : null, pin: null, note: null, rev: st.rev + 1 });
  }
  autoRoute() {                                          // «Fai tu»: calcola tutto subito, poi mostra le piste una alla volta
    var D = this.S.D, self = this, n0 = D.tracks.length; this.mark();
    Pcb.auto(D, { w: this.S.wide ? WIDE : THIN }); if (this.S.wide && Pcb.links(D).missing.length) Pcb.auto(D);
    this.save(); if (B.STILL || D.tracks.length - n0 < 2) { this.done({ pin: null, track: null }); return; }
    var k = Math.min(n0, D.tracks.length); clearInterval(this.reveal); this.setState({ pin: null, track: null, note: null, show: k, rev: this.state.rev + 1 });
    this.reveal = setInterval(function () { k++; if (!self.__host || !self.__host.isConnected || self.state.phase !== 'piste' || k >= D.tracks.length) { clearInterval(self.reveal); self.reveal = null; self.setState({ show: null, rev: self.state.rev + 1 }); return; } self.setState({ show: k, rev: self.state.rev + 1 }); }, 130);
  }
  wipeTracks() { this.mark(); this.S.D.tracks = []; if (this.S.D.fix < this.S.D.nets) Pcb.renet(this.S.D); this.done({ pin: null, track: null }); }
  redo(i, o) {                                           // rifà la pista i con un'altra larghezza o sull'altra faccia
    var D = this.S.D, t = D.tracks[i], a = t.pts[0], b = t.pts[t.pts.length - 1], rest = D.tracks.filter(function (q, j) { return j !== i; }), w = o.w || t.w, side = o.side, r, was = D.tracks; this.mark();
    D.tracks = rest; r = Pcb.route(D, t.n, w, side == null ? [a] : [[a[0], a[1], side]], side == null ? [b] : [[b[0], b[1], side]], side == null ? {} : side ? { top: 0, under: 1, via: 0 } : { under: 0, via: 0 });
    if (!r) { D.tracks = was; this.undo.pop(); this.setState({ note: o.w === WIDE ? 'Larga qui non ci sta: passerebbe troppo vicina al rame accanto.' : o.side ? 'Sotto non c’è una strada libera.' : 'Sopra non c’è una strada libera.' }); return; }
    D.tracks.push({ n: t.n, w: w, pts: r.pts, by: 'u' }); this.done({ track: D.tracks.length - 1 });
  }
  // ---------------------------------------------------------------- la fabbrica
  step(n, play) {                                        // va alla lavorazione n: in avanti (o se play) con la macchina in moto, indietro di colpo
    var S = this.S, fwd = play || n === S.n + 1; if (n < 0 || n > LAST) return;
    S.n = n; this.save(); this.anim = null; this.at = 1;
    if (fwd && !B.STILL) { this.at = 0; this.anim = { n: n, t0: 0, ms: PS.SECS[n - 1] * 1000 }; }
    this.setState({ open: false, list: false, note: null }); this.look(); this.run();
  }
  look() {                                               // il punto di vista adatto a questa lavorazione, se nel frattempo non l'hai cambiato tu
    var n = this.S.n, p = LOV3D.pose && LOV3D.pose(), want = this.state.open ? null : n < 5 ? 66 : n === 15 ? 42 : n > 16 ? 54 : 48, l = this.lastPose; if (!p || want == null) return;
    if (!l || (Math.abs(p.pol - l.pol) < 1.5 && Math.abs(p.az - l.az) < 1.5)) { LOV3D.goTo(null, want); this.lastPose = { az: p.az, pol: want }; }
  }
  stage() { if (this.crew && this.state.phase === 'fabbrica') PS.pose(this.crew, this.S.n, this.at, { open: this.fan || 0 }); }
  // ---------------------------------------------------------------- la scheda accesa
  fresh() { this.C = null; this.said = this.sig = null; this.saidT = 0; this.nb = 0; this.warm = {}; this.spd = {}; this.ang = {}; this.pull = {}; this.press = {}; this.click = {}; this.rest = {}; this.peak = {}; this.flash = {}; this.glow = {}; this.fall = null; }
  poke(p) {                                              // un tocco su un pezzo acceso: i comandi funzionano come sul banco
    var it = p.it, st = this.state, s = this.C.B.st[p.id] || {};
    if (it.t === 'PB') { it.on = true; this.press[p.id] = 1500; } else if (it.t === 'SW') it.on = !it.on; else if (it.t === 'DV') it.pos = it.pos === 2 ? 1 : 2; else if (it.t === 'LDR') it.dark = !it.dark; else if (it.t === 'NTC') it.hot = !it.hot;
    else if (it.t === 'SOL') it.sun = ((it.sun | 0) + 1) % 3; else if (it.t === 'POT') it.v = B.VALS.POT[(B.VALS.POT.indexOf(it.v) + 1) % B.VALS.POT.length]; else if (it.t === 'GEN') { this.fall = B.fallIn(this.C.B, p.id, B.turns(it), this.C.B.items[p.id].dir, this.flash = {}); this.fall.k = p.id; delete this.peak[p.id]; delete this.rest[p.id]; }
    else if (s.burnt) { s.burnt = false; s.burnT = 0; } else { this.setState({ sel: st.sel === p.id ? null : p.id, rev: st.rev + 1 }); this.run(); return; }
    this.save(); this.setState({ sel: p.id, rev: st.rev + 1 }); this.run();
  }
  sim(now) {
    var C = this.C, Bn = C.B, dt = this.lastT ? Math.min(50, now - this.lastT) : 16, n = Math.max(1, Math.min(12, Math.round(dt * 0.24))), i, k, it, st, q, loud = false, redraw = false, f = this.fall, busy = false, sig = '';
    this.lastT = now;
    if (f) {                                             // il magnete cade nella bobina, al rallentatore
      if (B.STILL) { while (!f.s.end && !f.bounce) f.run(0.05); f.settle(); }                 // chi ha chiesto meno movimento vede subito il risultato
      else { f.run(dt / 1000 * (f.bounce ? 1 / 7 : Magnete.pace(f.s.x))); if (f.bounce && (f.up = (f.up || 0) + dt) > 2400) f.settle(); }
      if (f.s.end) { this.rest[f.k] = f.s.x; this.peak[f.k] = f.fruit(); Bn.st[f.k].e = 0; this.fall = null; redraw = true; } busy = true;
    } else for (i = 0; i < n; i++) Bench.step(Bn, 1 / 240);
    for (k in Bn.items) {
      it = Bn.items[k]; st = Bn.st[k] || {}; sig += Math.round((st.i || 0) * 2e4) + ',' + Math.round((st.v || 0) * 20) + (st.burnt ? 'x' : '') + ';';
      if (it.t === 'PB' && it.on) { this.press[k] = (this.press[k] || 0) - dt; busy = true; if (this.press[k] <= 0) { it.on = false; delete this.press[k]; redraw = true; } }
      if (it.t === 'MOT') { q = Math.abs(st.v || 0) > 0.8 ? Math.max(-1.5, Math.min(1.5, (st.v || 0) / 6)) : 0; this.spd[k] = (this.spd[k] || 0) + (q - (this.spd[k] || 0)) * (1 - Math.exp(-dt / 320)); this.ang[k] = ((this.ang[k] || 0) + this.spd[k] * dt * 0.028) % 6.2832; if (Math.abs(this.spd[k]) > 0.02 || q) busy = true; }
      if (it.t === 'BUZ' && B.sounding(it, st)) { loud = true; busy = true; }
      if (it.t === 'EM') { q = Math.abs(st.i || 0) >= Bench.I_EM ? 1 : 0; if (Math.abs((this.pull[k] || 0) - q) > 0.004) busy = true; this.pull[k] = (this.pull[k] || 0) + (q - (this.pull[k] || 0)) * (1 - Math.exp(-dt / (q ? 60 : 110))); }
      if (it.t === 'HEAT') { if (Math.abs((this.warm[k] || 0) - (st.p || 0)) > 0.02) busy = true; this.warm[k] = (this.warm[k] || 0) + ((st.p || 0) - (this.warm[k] || 0)) * (1 - Math.exp(-dt / 600)); }
      if (it.t === 'AC' || (it.t === 'C' && Math.abs(st.i || 0) > 2e-5) || st.burnT > 0 || (it.t === 'RL' && st.tm > 0)) busy = true;
    }
    B.beep(loud && this.state.phase === 'prova');
    q = 0; for (k in Bn.items) if ((Bn.st[k] || {}).burnt) q++; if (q !== (this.nb || 0)) { this.nb = q; redraw = true; }
    this.calm = sig === this.sig ? (this.calm || 0) + 1 : 0; this.sig = sig; this.paint(now);
    if (redraw) this.setState({ rev: this.state.rev + 1 }); else if (sig !== this.said && now - (this.saidT || 0) > 160) { this.said = sig; this.saidT = now; this.setState({ tick: this.state.tick + 1 }); }
    if (this.calm > 50 && !busy) { if (sig !== this.said) { this.said = sig; this.setState({ tick: this.state.tick + 1 }); } return false; }
    return true;
  }
  paint(now) {
    var C = this.C, Bn = C && C.B, v, k, it, i, x, W = 6e-4; if (!C || !this.ok) return;
    v = B.lights(Bn, now || performance.now(), this.warm);
    if (this.fall) { for (k in v) if (k.charAt(0) === 'L') { this.glow[k] = Math.max(v[k], (this.glow[k] || 0) * 0.9); v[k] = this.glow[k] > 0.03 ? this.glow[k] : 0; } } else this.glow = {};      // il lampo dura un attimo di più, come nell'occhio
    C.flows.forEach(function (f, j) { i = Pcb.flow(Bn, f); v['f' + j] = i > W ? 1 : 0; v['g' + j] = i < -W ? 1 : 0; });
    C.back.forEach(function (f, j) { i = Pcb.flow(Bn, f); v['h' + j] = i > W ? 1 : 0; v['i' + j] = i < -W ? 1 : 0; });
    for (k in Bn.items) {
      it = Bn.items[k]; if (!Pcb.OFF[it.t]) continue; i = (Bn.st[k] || {}).i || 0;
      v['X0' + k] = v['W1' + k] = i > W ? 1 : 0; v['W0' + k] = v['X1' + k] = i < -W ? 1 : 0;
      if (it.t === 'MOT') LOV3D.turn('P' + k, this.ang[k] || 0);
      if (it.t === 'EM') { x = this.pull[k] || 0; var a = this.turnOf(k, -5, 0); LOV3D.move('E' + k, a[0] * x, a[1] * x, 33 * x + 7 * Math.sin(Math.PI * x)); }
      if (it.t === 'GEN') { x = this.fall && this.fall.k === k ? this.fall.s.x : this.rest && this.rest[k] != null ? this.rest[k] : Magnete.TOP; LOV3D.move('M' + k, 0, 0, (x - Magnete.TOP) * 52 / Magnete.TOP); }
    }
    LOV3D.set(v);
  }
  turnOf(k, x, y) { var p = this.shown.parts.filter(function (q) { return q.id === k; })[0], a = Pcb.turn(p.r, x, y); return [-a[0] * K, a[1] * K]; }
  run() {                                                // un solo giro di orologio per tutto: le macchine della fabbrica, la scheda accesa
    var self = this; this.calm = 0; if (this.on) return; this.on = true; this.lastT = 0;
    function frame(now) {
      if (!self.__host || !self.__host.isConnected) { self.on = false; B.beep(false); clearInterval(self.reveal); self.reveal = null; return; }
      var ph = self.state.phase, go = false, a = self.anim, want = self.state.open ? 1 : 0, dt = self.lastF ? Math.min(60, now - self.lastF) : 16; self.lastF = now;
      if (window.__lovNow != null) now = window.__lovNow;                          // per filmare una lavorazione un fotogramma alla volta
      if (ph === 'fabbrica') {
        if (a) { if (!a.t0) a.t0 = now; self.at = Math.min(1, (now - a.t0) / a.ms); go = true; if (self.at >= 1) { self.anim = null; self.setState({ tick: self.state.tick + 1 }); } }
        if (Math.abs((self.fan || 0) - want) > 0.001) { self.fan = B.STILL ? want : Math.max(0, Math.min(1, (self.fan || 0) + Math.sign(want - (self.fan || 0)) * dt / 700)); go = true; }
        if (go) self.stage();
      }
      if (self.C && (ph === 'scegli' || ph === 'prova')) go = self.sim(now) || go;
      if (!go) { self.on = false; self.lastF = 0; return; }
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }
  // ---------------------------------------------------------------- quello che si legge
  renderVals() {
    var st = this.state, S = this.S, D = S && S.D, self = this, v = {}, ph = st.phase, acts = [], made = S && S.n === LAST && S.made === this.sign(), L, p, k;
    var act = function (label, pick, o) { o = o || {}; acts.push({ label: label, pick: pick, aria: o.aria || label, flex: o.main ? '1 1 0' : 'none', pad: o.main ? '0 8px' : '0 11px', font: o.main ? '700 17px/20px' : '600 16px/20px',
      bg: o.main ? 'linear-gradient(180deg,#FFD84A,#F7BB00)' : B.OFF, fg: o.main ? '#1A1300' : '#F4F2EC', bd: o.main ? '#FFE38A' : 'rgba(255,255,255,.13)', sh: o.main ? 'inset 0 1px 0 rgba(255,255,255,.6),0 2px 0 #8C6A00' : B.SHOFF, ml: o.right ? 'auto' : '0' }); };
    v.picking = ph === 'scegli'; v.working = !v.picking; v.making = ph === 'fabbrica'; v.testing = ph === 'prova'; v.bare = ph === 'pezzi' && S.src === 'vuota'; v.warn = false; v.hasColors = v.hasFinish = v.hasName = v.listing = false; v.told = true; v.steps = []; v.kits = []; v.text = ''; v.title = '';
    v.sh = v.picking ? 394 : v.making ? 394 : v.testing ? 330 : v.bare ? 344 : 240;
    v.cls = v.bare ? 'libera' : '';                       // col pannello dei pezzi il foglio è più alto, e ancora di più dove i pezzi stanno su tre file
    v.hasSize = ph === 'pezzi'; v.hasFlip = v.making || v.testing; v.sizeLabel = D ? mmOf(D.W) + ' × ' + mmOf(D.H) : ''; v.sizeUnit = 'mm'; v.sizeAria = 'Scheda da ' + (D ? mmOf(D.W) + ' per ' + mmOf(D.H) : '') + ' millimetri. Tocca per allargarla o stringerla';
    v.grow = function () { self.grow(); };
    v.flip = function () { var q = LOV3D.pose(); LOV3D.goTo(null, q && q.pol > 90 ? 48 : 138); self.lastPose = null; };
    var i0 = PHASES.map(function (q) { return q[0]; }).indexOf(ph);
    v.tabs = PHASES.map(function (q, i) {
      var on = q[0] === ph, dim = !S || (i === 3 && !made), past = S && (i < i0 || (i === 2 && made) || (i === 3 && made && ph !== 'prova'));
      return { name: q[1], cur: on ? 'step' : 'false', pick: function () { if (!on && S) self.go(q[0]); }, bg: on ? B.ON : B.OFF, sh: on ? B.SHON : B.SHOFF, fg: on ? '#FFC918' : dim ? '#8A8F98' : '#F4F2EC', led: on ? '#FFC918' : past ? '#8BD450' : '#4A4F57', glow: on ? '0 0 6px #FFC918' : 'none' };
    });
    v.tools = TOOLS.map(function (t) { var on = st.tool === t; return { pressed: String(on), pick: function () { self.setState({ tool: on ? null : t, sel: null, note: null, rev: st.rev + 1 }); }, bg: on ? B.ON : B.OFF, sh: on ? B.SHON : B.SHOFF, led: on ? '#FFC918' : '#4A4F57', glow: on ? '0 0 6px #FFC918' : 'none', fg: on ? '#FFC918' : '#F4F2EC' }; });
    if (v.picking) {
      var bench = onBench(), sel = st.pick;
      v.title = st.sure ? 'La scheda di adesso si perde' : 'Che scheda vuoi fare?';
      v.kits = ['banco', 'vuota'].concat(Object.keys(Pcb.LIB)).map(function (id) {
        var q = KITS[id], on = sel === id, off = id === 'banco' && bench.n < 2, text = id === 'banco' ? (on && self.slow() ? 'Sto disponendo i ' + bench.n + ' pezzi…' : off ? 'Il banco è vuoto: prima monta lì un circuito.' : bench.n + ' pezzi, così come li hai montati.') : q.text;
        return { name: q.name, text: text, cur: String(on), pick: function () { if (off) { LOV.go ? LOV.go('banco') : (location.hash = '#/banco'); return; } if (!on) self.setState({ pick: id, sure: false, rev: st.rev + 1 }); }, bg: on ? B.ON : 'transparent', sh: on ? B.SHON : 'none', fg: on ? '#FFC918' : off ? '#8A8F98' : '#F4F2EC', led: on ? '#FFC918' : '#4A4F57', glow: on ? '0 0 6px #FFC918' : 'none' };
      });
      if (S) act('Torna alla tua', function () { self.setState({ pick: null }); self.go('pezzi'); }, { aria: 'Torna alla scheda che stavi facendo' });
      act(st.sure ? 'Comincia lo stesso' : 'Comincia', function () { if (S && S.D.tracks.length && !st.sure) self.setState({ sure: true }); else self.start(sel || 'led'); }, { main: true });      // una scheda già tracciata non si butta con un tocco solo
    } else {
      L = this.L = this.__L && this.__Lr === st.rev && this.__Lp === ph ? this.__L : Pcb.links(D); this.__L = L; this.__Lr = st.rev; this.__Lp = ph;
      var miss = L.missing.length, a, others;
      if (ph === 'pezzi') {
        p = st.sel ? D.parts.filter(function (q) { return q.id === st.sel; })[0] : null;
        if (p) {
          v.title = p.ref + ', ' + low(p.it.t);
          others = {}; L.pads.forEach(function (q) { if (p.pins.indexOf(q.n) >= 0 && q.p !== p && q.n !== D.gnd) others[q.p.ref] = 1; }); others = Object.keys(others);
          v.text = (Pcb.OFF[p.it.t] ? 'Sulla scheda va il suo morsetto a vite: ' + (/^(BAT|AC|SOL|GEN)$/.test(p.it.t) ? 'la sorgente resta fuori.' : 'il pezzo resta fuori.') + ' ' : '') + (others.length ? 'Va collegato con ' + many(others) + '. ' : '') + 'Trascinalo dove vuoi.';
          var val = p.it.v != null && B.VALS[p.it.t] ? B.fmt(p.it.t, p.it.v) : null;
          act('Gira', function () { self.spin(p); });
          if (val && S.src === 'vuota') act(val, function () { var l = B.VALS[p.it.t]; self.mark(); p.it.v = l[(l.indexOf(p.it.v) + 1) % l.length]; self.done(); }, { aria: 'Cambia il valore' });
          if (p.it.t === 'LED' && S.src === 'vuota') act(p.it.col, function () { p.it.col = B.LCOL[(B.LCOL.indexOf(p.it.col) + 1) % B.LCOL.length]; self.done(); }, { aria: 'Cambia il colore del LED' });
          if (S.src === 'vuota') act('Togli', function () { self.mark(); Pcb.drop(D, p); self.done({ sel: null }); });
          act('Fatto', function () { self.setState({ sel: null, note: null, rev: st.rev + 1 }); }, { main: true });
        } else {
          var tl = st.tool && st.tool !== 'X' ? B.TOOLS.filter(function (q) { return q.t === st.tool; })[0] : null;
          v.title = tl ? tl.name : st.tool === 'X' ? 'Gomma' : 'Disponi i pezzi';
          v.text = tl ? (Pcb.OFF[tl.t] ? 'Sulla scheda va il suo morsetto. ' : tl.hint + ' ') + 'Tocca la scheda dove lo vuoi.' : st.tool === 'X' ? 'Tocca un pezzo per toglierlo.' : !D.parts.length ? 'Scegli un pezzo qui sotto e tocca la scheda per appoggiarlo. Comincia dalla pila.' : S.src === 'vuota' ? 'Trascina i pezzi dove vuoi. Quando ci sono tutti, passa alle piste: sarai tu a decidere chi va unito a chi.' : 'Trascinali dove vuoi: le righe gialle dicono chi va unito a chi. Più sono corte, più facili saranno le piste.';
          if (this.undo.length) act('Annulla', function () { self.back(); }); act(D.parts.length ? 'Disponi tu' : 'Altra scheda', function () { if (D.parts.length) self.shuffle(); else self.go('scegli'); }, { aria: D.parts.length ? 'Disponi i pezzi in automatico' : 'Scegli un’altra scheda' });
          if (D.parts.length && !this.undo.length) act('Altra scheda', function () { self.go('scegli', { pick: S.src }); }, { aria: 'Scegli un’altra scheda' });
          if (D.parts.length) act('Piste', function () { self.go('piste'); }, { main: true, aria: 'Passa alle piste' });
        }
      }
      else if (ph === 'piste') {
        a = st.pin ? L.pads.filter(function (q) { return q.p.id + '.' + q.i === st.pin; })[0] : null; var t = st.track != null ? D.tracks[st.track] : null, gnd = a && a.n === D.gnd && L.plane && a.isl === L.plane.main;
        if (a) {
          others = L.pads.filter(function (q) { return q !== a && q.n === a.n; }); v.title = a.p.ref + ', ' + (/^\d$/.test(pinName(a.p, a.i)) ? 'piedino ' : '') + pinName(a.p, a.i);
          v.text = gnd ? 'È a massa: tocca già il piano di rame della faccia di sotto. Non le serve nessuna pista.' : Pcb.loose(D, a.n) && others.length === 0 ? 'Non è ancora unita a niente. Tocca un’altra piazzola, oppure mandala a massa.' : !others.length ? 'Questo piedino non è collegato a niente: può restare così.' : others.every(function (q) { return q.c === a.c; }) ? 'Già unita dal rame a ' + many(others.map(pinSay)) + '.' : 'Va unita a ' + many(others.filter(function (q) { return q.c !== a.c; }).map(pinSay)) + '. Tocca l’altra piazzola, o tira la pista col dito.';
          if (Pcb.loose(D, a.n) && D.gnd >= 0) act('A massa', function () { self.mark(); Pcb.join(D, a.n, D.gnd); self.done({ pin: null }); }, { aria: 'Collega questa piazzola al piano di massa' });
          act('Fatto', function () { self.setState({ pin: null, note: null, rev: st.rev + 1 }); }, { main: true });
        } else if (t) {
          var fat = t.w > 1, side = t.pts.every(function (q) { return q[2]; }), mixed = !side && t.pts.some(function (q) { return q[2]; });
          v.title = (fat ? 'Pista larga, ' : 'Pista sottile, ') + num(t.w, 1) + ' mm'; v.text = 'Lunga ' + Math.round(Pcb.len(t)) + ' mm' + (side ? ', passa sotto' : mixed ? ', passa sotto e risale' : '') + '. Regge circa ' + num(Pcb.amps(t.w), 1) + ' ampere prima di scaldarsi di 10 gradi.';
          act(fat ? 'Sottile' : 'Larga', function () { self.redo(st.track, { w: fat ? THIN : WIDE }); }); act(side ? 'Sopra' : 'Sotto', function () { self.redo(st.track, { side: side ? 0 : 1 }); }, { aria: side ? 'Fai passare la pista sopra' : 'Fai passare la pista sotto' });
          act('Togli', function () { self.mark(); D.tracks.splice(st.track, 1); Pcb.tidy(D); if (D.fix < D.nets) Pcb.renet(D); self.done({ track: null }); }); act('Fatto', function () { self.setState({ track: null, note: null, rev: st.rev + 1 }); }, { main: true });
        } else {
          var some = D.tracks.length > 0, all = !miss && some, first = !some;
          v.title = st.show != null ? 'Traccio le piste' : all ? 'Tutto collegato' : miss === 1 ? 'Manca un collegamento' : miss ? 'Mancano ' + miss + ' collegamenti' : 'Traccia le piste';
          v.text = st.show != null ? 'Prima le più corte, poi quelle che devono girare attorno alle altre.' : all ? 'Nessuna pista ne tocca un’altra e non manca niente. Il resto torna dal piano di massa, sotto.' : miss ? (first ? 'Tocca una piazzola e poi l’altra, o tira la pista col dito. Quelle col bordo azzurro sono già a posto: toccano il piano di massa.' : 'Segui le righe gialle: tocca una piazzola e poi l’altra, oppure tira la pista col dito.') : 'Tocca una piazzola e poi un’altra per unirle. Quelle col bordo azzurro toccano il piano di massa.';
          if (st.show == null) {
            if (this.undo.length) act('Annulla', function () { self.back(); });
            act(S.wide ? 'Larga' : 'Sottile', function () { S.wide = !S.wide; self.save(); self.setState({ tick: st.tick + 1, note: S.wide ? 'Le prossime piste saranno larghe 1,2 mm: per correnti fino a 2,7 ampere.' : 'Le prossime piste saranno larghe 0,4 mm: bastano fino a 1,2 ampere.' }); }, { aria: 'Larghezza delle prossime piste: ' + (S.wide ? '1,2' : '0,4') + ' millimetri' });
            if (miss) act('Fai tu', function () { self.autoRoute(); }, { right: true, aria: 'Traccia da solo le piste che mancano' });
            else if (some && !this.undo.length) act('Togli tutte', function () { self.wipeTracks(); });
            if (!miss) act('Fabbrica', function () { self.go('fabbrica'); }, { main: true, aria: 'Porta la scheda in fabbrica' });
          }
        }
      }
      else if (ph === 'fabbrica') {
        var n = S.n, f = FAB[n], next = FAB[n + 1], holes = Pcb.holes(D), via = holes.filter(function (q) { return q[5]; }).length;
        v.listing = !!st.list; v.told = !st.list; v.toggle = function () { self.setState({ list: !st.list, open: false }); };
        v.steps = FAB.slice(1).map(function (q, i) { var on = i + 1 === n; return { n: String(i + 1), name: q.t, cur: on ? 'step' : 'false', bg: on ? B.ON : 'transparent', sh: on ? B.SHON : 'none', fg: on ? '#FFC918' : i + 1 < n ? '#F4F2EC' : '#A9ADB5', pick: function () { self.step(i + 1, true); } }; });
        v.title = st.list ? 'Tutti i passaggi' : st.open ? 'Gli strati' : f.t; v.count = n + ' di ' + LAST; v.countAria = 'Passaggio ' + n + ' di ' + LAST + '. Tocca per vedere tutti i passaggi'; v.fill = (100 * n / LAST).toFixed(1) + '%';
        v.text = st.open ? 'Dall’alto: ' + (n > 12 ? 'le scritte, ' : '') + 'la vernice, le piste di rame, l’isolante, il piano di massa e, sotto, altra vernice.'
          : f.d.replace('{fori}', holes.length + (via ? ' fori: uno per ogni piedino, più ' + (via === 1 ? 'un foro' : via + ' fori') + ' di passaggio per le piste che scendono sotto' : ' fori, uno per ogni piedino')).replace('{ink}', S.color === 'bianco' ? 'nero' : 'bianco').replace('{esito}', miss ? (miss === 1 ? 'Qui ne manca uno' : 'Qui ne mancano ' + miss) + ': la scheda non funzionerà del tutto.' : 'Qui è tutto a posto.');
        v.hasColors = n === 12 && !st.open && !st.list; v.hasFinish = n === 14 && !st.open && !st.list; v.hasName = n === 13 && !st.open && !st.list;
        v.colors = COLORS.map(function (c) { var on = S.color === c; return { cur: String(on), aria: 'Vernice color ' + c, bg: PS.MASKS[c][0], ring: on ? '#FFC918' : 'rgba(255,255,255,.28)', pick: function () { S.color = c; self.save(); self.tints(); self.setState({ tick: st.tick + 1 }); } }; });
        v.finishes = [['stagno', 'Stagno', PS.TIN], ['oro', 'Oro', PS.GOLD]].map(function (c) { var on = S.finish === c[0]; return { name: c[1], cur: String(on), dot: c[2], bg: on ? B.ON : B.OFF, sh: on ? B.SHON : B.SHOFF, fg: on ? '#FFC918' : '#F4F2EC', pick: function () { S.finish = c[0]; self.save(); self.tints(); self.setState({ tick: st.tick + 1 }); } }; });
        act('Indietro', function () { if (n) self.step(n - 1); else self.go('piste'); }, { aria: n ? 'Torna al passaggio prima' : 'Torna alle piste' });
        if (n >= 12 && n < 16) act(st.open ? 'Chiudi' : 'Strati', function () { self.setState({ open: !st.open }); LOV3D.fit(!st.open ? 'strati' : self.fitOf()); self.lastPose = null; self.run(); }, { aria: st.open ? 'Richiudi gli strati' : 'Apri gli strati a ventaglio' });
        if (n < LAST) act(next.go, function () { self.step(n + 1); }, { main: true }); else act('Accendi', function () { self.go('prova'); }, { main: true });
      }
      else {
        var C = this.C, Bn = C && C.B, src = D.parts.filter(function (q) { return /^(BAT|SOL|AC|GEN)$/.test(q.it.t); })[0], s, volts = 0, ma = 0, dead;
        p = st.sel ? D.parts.filter(function (q) { return q.id === st.sel; })[0] : null; k = p || src;
        if (Bn && k) { s = Bn.st[k.id] || {}; if (k.it.t === 'Q') s = Bn.st[k.id + ':c'] || {}; volts = Math.abs(k.it.t === 'BAT' ? k.it.v - Math.abs(s.i || 0) * Bench.rint(k.it) : s.v || 0); ma = Math.abs(s.i || 0) * 1000; }
        if (k && k.it.t === 'GEN' && this.peak[k.id]) { volts = this.peak[k.id].v; ma = this.peak[k.id].i * 1000; }      // a caduta finita gli strumenti tengono il picco
        var vt = Math.min(99.9, volts).toFixed(1), at = String(Math.min(999, Math.round(ma)));
        v.vDigits = B.lcd((vt.length < 4 ? ' ' : '') + vt); v.aDigits = B.lcd(('   ' + at).slice(-3)); v.aUnit = 'mA'; v.vAria = 'Tensione: ' + vt.replace('.', ',') + ' volt'; v.aAria = 'Corrente: ' + at + ' milliampere';
        if (Bn && Bn.warn && Bn.warn.short) { v.title = 'Cortocircuito'; v.warn = true; v.text = 'La corrente va dal + al − senza niente che la freni. Il difetto è nel circuito, non nelle piste: torna al banco e metti un carico.'; }
        else if (p) { a = this.about(p, s || {}, ma, volts); v.title = p.ref + ', ' + low(p.it.t); v.text = a[0]; if (a[1]) act(a[1], function () { self.poke(p); }, { main: true }); act('Fatto', function () { self.setState({ sel: null, rev: st.rev + 1 }); }, a[1] ? {} : { main: true }); }
        else if (!src) { v.title = 'Manca la pila'; v.warn = true; v.text = 'Su questa scheda non c’è niente che spinga la corrente. ' + (S.src === 'vuota' ? 'Torna ai pezzi e aggiungi una pila.' : 'Aggiungi una pila al circuito sul banco, poi rifai la scheda.'); act(S.src === 'vuota' ? 'Pezzi' : 'Nuova scheda', function () { if (S.src === 'vuota') self.go('pezzi'); else self.go('scegli', { pick: S.src }); }, { main: true }); }
        else {
          dead = miss > 0; v.warn = dead; v.title = dead ? (miss === 1 ? 'Manca un collegamento' : 'Mancano ' + miss + ' collegamenti') : 'La tua scheda è accesa';
          v.text = dead ? many(L.missing.slice(0, 2).map(function (q) { return pinSay(q.a) + ' e ' + pinSay(q.b) + ' non si toccano'; })) + ': di lì la corrente non passa. Torna alle piste e rifalla.' : ((KITS[S.src] || {}).live || (D.parts.some(function (q) { return /^(SW|PB|DV|LDR|NTC|SOL|POT|GEN)$/.test(q.it.t); }) ? WHY.touch : '') + WHY.flow);
          if (dead) act('Piste', function () { self.go('piste'); }, { main: true, aria: 'Torna alle piste' }); else { act('Cambia le piste', function () { self.go('piste'); }); act('Nuova scheda', function () { self.go('scegli', { pick: S.src }); }, { main: true }); }
        }
      }
      if (st.note) { v.text = st.note; }
    }
    v.titleColor = v.warn ? '#FF9B85' : '#F4F2EC'; v.acts = acts;
    return v;
  }
  about(p, s, ma, volts) {                               // un pezzo della scheda accesa: che cosa sta facendo, e il comando se ne ha uno
    var it = p.it, m = Math.round(ma), fl = Math.round((this.flash[p.id] || 0) * 1000), here = m ? 'Passano ' + m + ' mA, e ai suoi capi ci sono ' + num(volts, 1) + ' V.' : 'Adesso qui non passa corrente.';
    switch (it.t) {
      case 'SW': return [it.on ? 'Chiuso: la corrente passa.' : 'Aperto: il percorso è interrotto.', it.on ? 'Apri' : 'Chiudi'];
      case 'PB': return [it.on ? 'Premuto: la corrente passa finché resta giù.' : 'Rilasciato. Premilo: torna su da solo.', 'Premi'];
      case 'DV': return ['Il piedino centrale ora tocca il lato ' + (it.pos === 2 ? '2' : '1') + '.', 'Scambia'];
      case 'LDR': return [it.dark ? 'Coperta: al buio frena molto. ' + here : 'Alla luce frena poco. ' + here, it.dark ? 'Scoprila' : 'Coprila'];
      case 'NTC': return [it.hot ? 'Caldo: frena poco. ' + here : 'Freddo: frena molto. ' + here, it.hot ? 'Raffredda' : 'Scalda'];
      case 'SOL': return [B.SUNS[it.sun | 0] + '. ' + here, 'Cambia la luce'];
      case 'POT': return ['Ora vale ' + B.fmt('POT', it.v) + '. ' + here, 'Gira la manopola'];
      case 'GEN': var pk = this.peak[p.id], now = !!(this.fall && this.fall.k === p.id); return [B.fallSay(pk, B.turns(it), now), now ? 'Sta cadendo' : pk ? 'Di nuovo' : 'Lascia cadere'];
      case 'LED': case 'LAMP': case 'FUSE': if (s.burnt) return [it.t === 'FUSE' ? 'Saltato: è passata troppa corrente. Si è sacrificato per proteggere il resto.' : 'Bruciato: è passata troppa corrente. Cambialo, e controlla la sua resistenza.', 'Cambia']; if (!m && fl) return ['Ha fatto un lampo da ' + fl + ' mA mentre il magnete attraversava la bobina.', null]; return [(it.t === 'FUSE' ? '' : m ? 'Acceso. ' : 'Spento. ') + here, null];
      case 'BAT': return [m ? 'Spinge ' + m + ' mA nel circuito e tiene ' + num(volts, 1) + ' V tra i morsetti.' : 'Tiene ' + B.fmt('BAT', it.v) + ' tra i morsetti, ma nessuno le chiede corrente.', null];
      case 'Q': return [m ? 'Acceso: tra collettore ed emettitore passano ' + m + ' mA.' : 'Spento: in base non arriva abbastanza corrente.', null];
      case 'RL': return [(this.C.B.st[p.id] || {}).on ? 'Scattato: la bobina tiene giù l’ancora.' : 'A riposo: la bobina non attira l’ancora.', null];
      default: return [here, null];
    }
  }
  fitOf() { var n = this.S.n; return n > 16 ? 'montata' : n > 15 || (n === 15 && this.at >= 1) ? 'scheda' : null; }
  tints() { var S = this.S, m = PS.MASKS[S.color]; LOV3D.tint('mask', m[0]); LOV3D.tint('maskCu', m[1]); LOV3D.tint('silk', S.color === 'bianco' ? '#20262E' : PS.SILK); LOV3D.tint('tin', S.finish === 'oro' ? PS.GOLD : PS.TIN); }
  // ---------------------------------------------------------------- il 3D
  bandOf(D) { var o = {}; D.parts.forEach(function (p) { if (p.t === 'R') o[p.id] = B.BAND[p.it.v] || B.BAND[470]; }); return o; }
  afterDraw(host) {
    var st = this.state, S = this.S, ph = st.phase, self = this, key, D, L, def, opts, box = host.querySelector('.fetta'), q, inp = host.querySelector('.nome input');
    this.__host = host;
    if (box) { q = S.n + '|' + S.color + '|' + S.finish; if (box.__q !== q) { box.__q = q; box.innerHTML = slice(S.n, S.color, S.finish); } }
    if (inp && !inp.__lov) { inp.__lov = 1; inp.value = S.name; inp.addEventListener('input', function () { S.name = inp.value.slice(0, 18); LOV3D.write('nome', S.name); self.save(); }); inp.addEventListener('keydown', function (e) { if (e.key === 'Enter') inp.blur(); }); inp.addEventListener('blur', function () { window.scrollTo(0, 0); }); }      // su iPhone la tastiera sposta la pagina in su: chiusa quella, la pagina torna al suo posto
    var bay = host.querySelector('.bay'); if (bay && !bay.__lov) { bay.__lov = 1; bay.scrollLeft = this.bayX || 0; bay.addEventListener('scroll', function () { self.bayX = bay.scrollLeft; }, { passive: true }); bay.addEventListener('wheel', function (e) { if (LOV.mode !== 'wide' && Math.abs(e.deltaY) > Math.abs(e.deltaX)) { bay.scrollLeft += e.deltaY; e.preventDefault(); } }, { passive: false }); }
    if (!window.LOV3D) { no3d(host); return; }
    key = ph === 'scegli' ? 's' + st.pick + st.rev : ph === 'pezzi' ? 'p' + st.rev + st.sel : ph === 'piste' ? 'r' + st.rev + st.pin + st.track + st.show : ph === 'fabbrica' ? 'f' + st.rev : 't' + st.rev + st.sel;
    opts = { top: 74, bottom: 30, planeZ: ph === 'prova' || ph === 'scegli' ? PS.MT : 0, polMin: 4, polMax: 172, onTap: function (tag, pt) { self.touch(tag, pt); }, onGrab: function (a, b, c, d) { return self.grab(a, b, c, d); }, onDrag: function (g, pt) { self.move(g, pt); }, onDrop: function (g, pt, off) { self.leave(g, pt, off); } };
    var stage = host.querySelector('.stage3d'), led = B.LHEX, fromPlan = this.__ph === 'pezzi' || this.__ph === 'piste';
    if (this.__key !== key || !this.ok) {
      var heavy = ph === 'scegli' && st.pick === 'banco' && this.slow();      // un circuito grande: prima si mostra la scheda vuota, poi si dispongono i pezzi
      if (heavy && !this.wait) { this.wait = setTimeout(function () { self.kit('banco'); self.wait = 0; self.setState({ rev: self.state.rev + 1 }); }, 60); }
      if (ph === 'scegli') {
        q = this.kit(heavy ? 'vuota' : st.pick || 'led'); this.shown = q.D; if (this.__kit !== q) { this.fresh(); this.__kit = q; }
        if (!this.C) this.C = Pcb.circuit(q.D, Bench);
        def = PS.power(q.D, { L: q.L, img: q.img, C: this.C, led: led, bands: this.bandOf(q.D), name: (KITS[st.pick] || {}).label || 'LearnOnVolt', color: 'verde' });
      } else {
        D = S.D; L = this.L; this.shown = D; this.__kit = null;
        if (ph === 'pezzi' || ph === 'piste') {
          var some = st.show == null ? D : Object.assign({}, D, { tracks: D.tracks.slice(0, st.show) }), Ls = st.show == null ? L : Pcb.links(some); this.Ls = Ls;
          def = PS.plan(some, { mode: ph, L: Ls, sel: st.sel, net: st.pin ? (L.pads.filter(function (z) { return z.p.id + '.' + z.i === st.pin; })[0] || {}).n : null, pin: st.pin, track: st.track, led: led, bands: this.bandOf(D), img: ph === 'piste' ? PS.planeArt(some, Ls, 620) : null });
          this.base = {}; D.parts.forEach(function (p) { self.base[p.id] = [p.x, p.y]; });
        } else {
          var sg = S.made + S.name.length; if (!this.img || this.imgKey !== S.made) { this.img = PS.planeArt(D, L); this.imgKey = S.made; this.win = PS.windows(D, this.img); }
          if (ph === 'fabbrica') { def = PS.fab(D, { L: L, img: this.img, win: this.win, color: S.color, finish: S.finish, name: S.name, led: led, bands: this.bandOf(D) }); this.crew = PS.crew(D, L); }
          else { if (!this.C) this.C = Pcb.circuit(D, Bench); def = PS.power(D, { L: L, img: this.img, win: this.win, C: this.C, color: S.color, finish: S.finish, name: S.name, led: led, bands: this.bandOf(D), sel: st.sel }); }
        }
      }
      if (this.__ph !== ph && this.ok) LOV3D.fit(null);
      this.ok = LOV3D.show(stage, def, null, opts); this.__key = key;
      if (!this.ok) { no3d(host); return; }
      if (ph === 'fabbrica') this.tints();                  // il nome nasce bianco e prende qui il colore dell'inchiostro
      if (this.__ph !== ph) { LOV3D.goTo(90, def.pol, 1); this.lastPose = null; }
      this.__ph = ph;
    }
    if (ph === 'pezzi' || ph === 'piste') LOV3D.sticks('rats', PS.rats(S.D, this.Ls || this.L));
    if (ph === 'fabbrica') { LOV3D.fit(st.open ? 'strati' : this.fitOf()); this.stage(); if (!this.lastPose && !st.open) this.look(); if (this.anim || (this.fan || 0) !== (st.open ? 1 : 0)) this.run(); }
    if (ph === 'scegli' || ph === 'prova') { this.paint(); if (this.__ran !== key) { this.__ran = key; this.run(); } }
    LOV3D.sync();
  }
}
LOV.logic['pcb-libera'] = Component;
})();
