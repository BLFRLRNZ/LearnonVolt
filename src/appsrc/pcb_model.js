/* LearnOnVolt: la scheda come la vede un programma di progetto.
   Le misure sono in mezzi passi (1,27 mm), così i piedini cadono sulla griglia da 2,54. x va a destra, y verso chi guarda, viste da sopra.
   Due facce di rame: sopra le piste, sotto il piano di massa (e le poche piste che sopra non trovano posto).
   fromBench: pezzi e collegamenti da un circuito del banco; place: li dispone; route: la strada di una pista; auto: tutte;
   links: che cosa il rame unisce davvero e che cosa manca; circuit: la scheda in mano al motore del banco (Bench). */
const Pcb = (() => {
  'use strict';
  const MM = 1.27;                                        // millimetri per unità
  const CLR = 0.2, GAP = 0.3, EDGE = 0.5, THIN = 0.4, WIDE = 1.2, VIA = 0.6, VHOLE = 0.3;      // distanza minima tra due rami diversi, isola attorno a un foro nel piano di massa, rame lontano dal bordo, piste, via
  // pads: i piedini, dal primo; box: l'ingombro; rad e hole: raggio di piazzola e foro in millimetri; ref: la sigla
  const FP = {
    R: { pads: [[0, 0], [8, 0]], box: [-1, -1, 9, 1], ref: 'R' },
    D: { pads: [[0, 0], [6, 0]], box: [-1, -1, 7, 1], ref: 'D' },
    LED: { pads: [[0, 0], [2, 0]], box: [-1, -2, 3, 2], ref: 'D' },
    C: { pads: [[0, 0], [4, 0]], box: [-1, -3, 5, 3], ref: 'C' },
    Q: { pads: [[0, 0], [2, 0], [4, 0]], box: [-1, -2, 5, 2], ref: 'Q' },
    LDR: { pads: [[0, 0], [4, 0]], box: [-1, -2, 5, 2], ref: 'LDR' },
    NTC: { pads: [[0, 0], [4, 0]], box: [-1, -1, 5, 1], ref: 'NTC' },
    BUZ: { pads: [[0, 0], [6, 0]], box: [-1, -4, 7, 4], ref: 'BZ' },
    POT: { pads: [[0, 0], [4, 0]], box: [-1, -5, 5, 1], ref: 'RV' },
    DV: { pads: [[0, 0], [4, 0], [8, 0]], box: [-2, -2, 10, 2], ref: 'SW' },
    SW: { pads: [[0, 0], [6, 0]], box: [-1, -2, 7, 2], ref: 'SW' },
    PB: { pads: [[0, 0], [6, 0]], box: [-1, -3, 7, 3], ref: 'SW' },
    FUSE: { pads: [[0, 0], [4, 0]], box: [-1, -3, 5, 3], ref: 'F' },
    LAMP: { pads: [[0, 0], [4, 0]], box: [-1, -3, 5, 3], ref: 'LA' },
    RL: { pads: [[0, 0], [0, 6], [12, 0], [12, 6]], box: [-2, -1, 14, 7], ref: 'K', rad: 1.1, hole: 0.6 },
    J: { pads: [[0, 0], [4, 0]], box: [-2, -3, 6, 3], ref: 'J', rad: 1.2, hole: 0.65 }      // il morsetto a vite: la bocca per i fili è dalla parte di y negativa
  };
  const OFF = { BAT: 1, AC: 1, SOL: 1, GEN: 1, MOT: 1, HEAT: 1, EM: 1 };      // questi stanno fuori: sulla scheda c'è il loro morsetto
  const turn = (r, x, y) => (r === 1 ? [-y, x] : r === 2 ? [-x, -y] : r === 3 ? [y, -x] : [x, y]);      // quarti di giro in senso orario
  function pads(p) {
    const f = FP[p.t];
    return f.pads.map((q, i) => { const a = turn(p.r, q[0], q[1]); return { x: p.x + a[0], y: p.y + a[1], n: p.pins[i], i, p, rad: f.rad || 0.85, hole: f.hole || 0.45 }; });
  }
  function box(p, m = 0) {
    const b = FP[p.t].box, a = turn(p.r, b[0], b[1]), c = turn(p.r, b[2], b[3]);
    return [p.x + Math.min(a[0], c[0]) - m, p.y + Math.min(a[1], c[1]) - m, p.x + Math.max(a[0], c[0]) + m, p.y + Math.max(a[1], c[1]) + m];
  }
  const allPads = (D) => { const o = []; for (const p of D.parts) for (const q of pads(p)) o.push(q); return o; };
  const inside = (D, p) => { const b = box(p); return b[0] >= 1 && b[1] >= 1 && b[2] <= D.W - 1 && b[3] <= D.H - 1; };
  const hit = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
  function free(D, p, but) { if (!inside(D, p)) return false; const b = box(p); for (const q of D.parts) if (q !== p && q !== but && hit(b, box(q))) return false; return true; }      // il pezzo sta dentro la scheda e non pesta gli altri?

  // ---------------------------------------------------------------- dal circuito ai collegamenti
  const ends = (k) => { const [o, x, y] = k.split(','), X = +x, Y = +y; switch (o) { case 'h': return [[X, Y], [X + 1, Y]]; case 'v': return [[X, Y], [X, Y + 1]]; case 'H': return [[X, Y], [X + 2, Y]]; case 'V': return [[X, Y], [X, Y + 2]]; case 'd': return [[X, Y], [X + 1, Y + 1]]; default: return [[X, Y + 1], [X + 1, Y]]; } };      // i lati del banco: corti, lunghi, diagonali (vedi bench.js)
  function fromBench(items) {
    const par = {}, key = (p) => { const k = p[0] + ',' + p[1]; if (par[k] == null) par[k] = k; return k; };
    const find = (k) => { while (par[k] !== k) { par[k] = par[par[k]]; k = par[k]; } return k; };
    const list = [], left = {};
    for (const k in items) {
      const it = items[k], [a, b] = ends(k), dx = b[0] - a[0], dy = b[1] - a[1];
      if (it.t === 'W' || it.t === 'A') { if (it.t === 'A') left.A = 1; par[find(key(a))] = find(key(b)); continue; }      // l'amperometro resta sul banco: al suo posto passa la pista
      if (it.t === 'V') { left.V = 1; continue; }
      if (it.t === 'X2') continue;
      const n = it.t === 'RL' ? 4 : it.t === 'DV' || it.t === 'Q' ? 3 : 2, pts = [];
      for (let i = 0; i < n; i++) pts.push([a[0] + dx * i, a[1] + dy * i]);
      if (it.t === 'Q' && it.dir < 0) pts.reverse();      // sempre collettore, base, emettitore
      pts.forEach(key);
      list.push({ it, pts, at: [(pts[0][0] + pts[n - 1][0]) / 2, (pts[0][1] + pts[n - 1][1]) / 2], v: dy ? 1 : 0 });
    }
    const ids = {}; let nets = 0;
    const parts = list.map((q) => ({ it: q.it, at: q.at, v: q.v, pins: q.pts.map((p) => { const r = find(key(p)); if (ids[r] == null) ids[r] = nets++; return ids[r]; }) }));
    return build(parts, nets, left);
  }
  // parts: [{ it, pins }] con i collegamenti già numerati; o.gnd: qual è la massa, se si sa
  function build(list, nets, left, o = {}) {
    const count = {}, parts = list.map((q, i) => {
      const it = Object.assign({}, q.it); it.id = 'p' + (i + 1); delete it.of;
      const t = OFF[it.t] ? 'J' : it.t, ref = FP[t].ref; count[ref] = (count[ref] || 0) + 1;
      return { id: it.id, t, ref: ref + count[ref], x: 0, y: 0, r: 0, it, pins: q.pins.slice(), at: q.at || null, v: q.v || 0 };
    });
    const D = { W: 20, H: 16, parts, nets, gnd: o.gnd == null ? -1 : o.gnd, tracks: [], left: left || {} };
    if (D.gnd < 0) D.gnd = ground(D);
    return D;
  }
  // Circuiti pronti, scritti come elenchi di pezzi: sigla, valore, e il nome del collegamento di ogni piedino. Lo 0 è la massa.
  // Pila e cella: prima il −, poi il +. Transistor: collettore, base, emettitore. Relè: bobina, bobina, contatto, contatto.
  const LIB = {
    led: 'BAT:9 0 + | SW:on + a | R:470 a b | LED:rosso b 0',
    buio: 'BAT:9 0 + | R:10000 + b | LDR:buio b 0 | LAMP:9 + c | Q c b 0',
    tempo: 'BAT:9 0 + | PB + t | C:1000 t 0 | R:10000 t b | Q c b 0 | R:470 + l | LED:verde l c',
    turno: 'BAT:9 0 + | R:470 + a | LED:rosso a c | Q c b 0 | R:10000 + b | C:100 c f | R:470 + d | LED:verde d e | Q e f 0 | R:10000 + f | C:100 e b',
    caldo: 'BAT:9 0 + | NTC:caldo + b | R:470 b 0 | BUZ + c | Q c b 0',
    rele: 'BAT:9 0 + | RL:nc x 0 x + | C:4700 x 0 | LAMP:9 x 0',
    ponte: 'AC:9 m n | D m + | D n + | D 0 m | D 0 n | C:4700 + 0 | R:470 + l | LED:blu l 0',
    solare: 'SOL 0 s | D s k | C:4700 k 0 | R:1000 k l | LED:rosso l 0'
  };
  // la disposizione di ognuno, cercata con calma una volta per tutte: larghezza e altezza della scheda, poi x, y e verso di ogni pezzo
  const LAY = {
    led: '16 16 4,4,0 12,4,1 12,12,2 4,10,3',
    buio: '18 18 10,4,0 14,8,2 4,6,3 14,12,2 8,12,2',
    tempo: '20 22 12,4,0 14,10,2 4,6,3 4,8,1 10,16,2 16,8,1 14,16,2',
    turno: '24 24 4,4,0 12,2,0 20,4,1 14,8,3 6,10,0 20,8,1 4,10,1 6,18,0 18,18,0 8,12,0 12,18,3',
    caldo: '20 18 4,4,0 8,10,0 12,12,2 14,2,1 16,10,1',
    rele: '28 18 4,4,0 24,8,2 22,10,1 14,10,1',
    ponte: '22 20 4,4,0 4,8,0 12,2,1 4,16,3 20,2,2 16,8,0 14,8,1 12,14,2',
    solare: '18 16 4,4,0 8,8,0 14,6,3 14,10,2 4,10,2'
  };
  function fromKit(id) {
    const D = fromText(LIB[id]), q = LAY[id].split(' ');
    D.W = +q[0]; D.H = +q[1]; D.m = 1; D.parts.forEach((p, i) => { const a = q[i + 2].split(',').map(Number); p.x = a[0]; p.y = a[1]; p.r = a[2]; });
    return D;
  }
  function fromText(txt) {
    const ids = { 0: 0 }; let nets = 1;
    const list = txt.split('|').map((q) => {
      const w = q.trim().split(/\s+/), [t, v] = w[0].split(':'), it = { t };
      if (/^(R|C|BAT|AC|LAMP|POT|GEN)$/.test(t)) it.v = +v;
      if (/^(BAT|AC|SOL|GEN|LED|D|BUZ|Q)$/.test(t)) it.dir = 1;
      if (t === 'AC') it.f = 1; if (t === 'LED') it.col = v; if (t === 'SW') it.on = v === 'on'; if (t === 'PB') it.on = false; if (t === 'DV') it.pos = +v || 1;
      if (t === 'LDR') it.dark = v === 'buio'; if (t === 'NTC') it.hot = v === 'caldo'; if (t === 'RL') it.nc = v === 'nc'; if (t === 'SOL') it.sun = 0;
      return { it, pins: w.slice(1).map((n) => { if (ids[n] == null) ids[n] = nets++; return ids[n]; }) };
    });
    return build(list, nets, {}, { gnd: 0 });
  }
  // la massa: il polo − della sorgente (se sono più d'una, quello con più piedini); senza una sorgente continua, il nodo più affollato
  function ground(D) {
    const n = new Array(D.nets).fill(0); let best = -1, any = -1;
    for (const p of D.parts) for (const q of p.pins) n[q]++;
    for (const t of ['BAT', 'SOL']) {
      for (const p of D.parts) if (p.it.t === t) { const m = p.it.dir > 0 ? p.pins[0] : p.pins[1]; if (best < 0 || n[m] > n[best]) best = m; }
      if (best >= 0) return best;
    }
    for (let i = 0; i < n.length; i++) if (n[i] > 1 && (any < 0 || n[i] > n[any])) any = i;
    return any;
  }

  // ---------------------------------------------------------------- disporre i pezzi
  function rng(seed) { let s = seed >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }
  const oct = (dx, dy) => { dx = Math.abs(dx); dy = Math.abs(dy); return Math.max(dx, dy) + 0.4142 * Math.min(dx, dy); };
  // Tempra simulata: si parte dalla disposizione del banco e si scambia, gira e sposta finché i collegamenti sono corti, si incrociano poco e la scheda è piccola.
  function place(D, o = {}) {
    const P = D.parts, N = P.length, rnd = rng(o.seed || 7), moves = o.moves || Math.min(64000, 9000 + 2600 * N), roomy = o.roomy == null ? 1 : o.roomy;
    if (!N) { D.W = 20; D.H = 16; return D; }
    const off = [], bx = [];                              // piedini e ingombro di ogni pezzo nei quattro versi
    for (const p of P) {
      off.push([0, 1, 2, 3].map((r) => FP[p.t].pads.map((q) => turn(r, q[0], q[1]))));
      bx.push([0, 1, 2, 3].map((r) => { const b = FP[p.t].box, a = turn(r, b[0], b[1]), c = turn(r, b[2], b[3]); return [Math.min(a[0], c[0]), Math.min(a[1], c[1]), Math.max(a[0], c[0]), Math.max(a[1], c[1])]; }));
    }
    const X = new Int32Array(N), Y = new Int32Array(N), R = new Int32Array(N), pinsOf = [];
    for (let n = 0; n < D.nets; n++) { const l = []; if (n !== D.gnd) P.forEach((p, i) => p.pins.forEach((q, j) => { if (q === n) l.push([i, j]); })); if (l.length > 1) pinsOf.push(l); }
    const even = (v) => 2 * Math.round(v / 2);
    P.forEach((p, i) => { R[i] = p.t === 'J' ? 0 : p.v ? 1 : 0; const c = p.at || [i % 4, Math.floor(i / 4)]; X[i] = even(c[0] * 9 - (bx[i][R[i]][0] + bx[i][R[i]][2]) / 2); Y[i] = even(c[1] * 8 - (bx[i][R[i]][1] + bx[i][R[i]][3]) / 2); });
    const hi = P.map((p) => ({ J: 4, RL: 3, C: 2.6, LAMP: 2, BUZ: 2, Q: 1.4, LED: 1, POT: 0.8 }[p.t] || 0)), CR = 5;
    // A ogni mossa si rifanno solo i conti che la riguardano: gli accostamenti del pezzo mosso, i suoi collegamenti, gli incroci di questi con tutti gli altri.
    const nets = pinsOf.length, at = [0], netsOf = P.map(() => []);
    pinsOf.forEach((l, k) => { at.push(at[k] + l.length - 1); for (const q of l) if (!netsOf[q[0]].includes(k)) netsOf[q[0]].push(k); });
    const E = at[nets], sx = new Float64Array(E), sy = new Float64Array(E), tx = new Float64Array(E), ty = new Float64Array(E), of = new Int32Array(E), ln = new Float64Array(nets), was = new Float64Array(4 * E + 8), wl = new Float64Array(nets);
    for (let k = 0; k < nets; k++) for (let e = at[k]; e < at[k + 1]; e++) of[e] = k;
    const qx = new Float64Array(200), qy = new Float64Array(200), md = new Float64Array(200), mp = new Int32Array(200), did = new Uint8Array(200), hot = new Uint8Array(nets);
    const pair = (i, j) => {                              // uno sull'altro no; uno addosso all'altro meglio di no: tra i pezzi devono passare le piste
      const b = bx[i][R[i]], d = bx[j][R[j]], ox = Math.min(X[i] + b[2], X[j] + d[2]) - Math.max(X[i] + b[0], X[j] + d[0]), oy = Math.min(Y[i] + b[3], Y[j] + d[3]) - Math.max(Y[i] + b[1], Y[j] + d[1]);
      return ox > 0 && oy > 0 ? 30 + 14 * Math.min(ox, oy) + 2 * ox * oy : ox > -2 * roomy && oy > -2 * roomy ? 1.6 : 0;
    };
    const around = (i, j) => { let c = 0, k; for (k = 0; k < N; k++) { if (k !== i) c += pair(i, k); if (j >= 0 && k !== j && k !== i) c += pair(j, k); } return c; };
    const tree = (n) => {                                 // la rete più corta che unisce i piedini di un collegamento
      const l = pinsOf[n], m = l.length; let i, e = at[n], sum = 0, u = 0;
      for (i = 0; i < m; i++) { const q = l[i], a = off[q[0]][R[q[0]]][q[1]]; qx[i] = X[q[0]] + a[0]; qy[i] = Y[q[0]] + a[1]; md[i] = 1e9; did[i] = 0; mp[i] = 0; }
      did[0] = 1;
      for (let s = 1; s < m; s++) {
        let v = -1, bd = 1e9;
        for (i = 0; i < m; i++) if (!did[i]) { const w = oct(qx[i] - qx[u], qy[i] - qy[u]); if (w < md[i]) { md[i] = w; mp[i] = u; } if (md[i] < bd) { bd = md[i]; v = i; } }
        did[v] = 1; sum += bd; sx[e] = qx[mp[v]]; sy[e] = qy[mp[v]]; tx[e] = qx[v]; ty[e] = qy[v]; e++; u = v;
      }
      ln[n] = sum;
    };
    const cut = (i, j) => {                               // due collegamenti che si incrociano?
      const ax = sx[i], ay = sy[i], bx2 = tx[i] - ax, by2 = ty[i] - ay, cx = sx[j], cy = sy[j], dx = tx[j] - cx, dy = ty[j] - cy;
      return (bx2 * (cy - ay) - by2 * (cx - ax)) * (bx2 * (cy + dy - ay) - by2 * (cx + dx - ax)) < 0 && (dx * (ay - cy) - dy * (ax - cx)) * (dx * (ay + by2 - cy) - dy * (ax + bx2 - cx)) < 0;
    };
    const wires = (S) => { let c = 0; for (const n of S) { c += ln[n]; for (let e = at[n]; e < at[n + 1]; e++) for (let f = 0; f < E; f++) if (of[f] !== n && !(hot[of[f]] && of[f] < n) && cut(e, f)) c += CR; } return c; };
    const shape = () => {
      let c = 0, x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9, i;
      for (i = 0; i < N; i++) { const b = bx[i][R[i]]; x0 = Math.min(x0, X[i] + b[0]); y0 = Math.min(y0, Y[i] + b[1]); x1 = Math.max(x1, X[i] + b[2]); y1 = Math.max(y1, Y[i] + b[3]); }
      const w = x1 - x0, h = y1 - y0;
      c += 1.1 * (w + h) + 0.035 * w * h + 1.4 * Math.max(0, h - w) + 0.5 * Math.max(0, w - 1.7 * h);      // un rettangolo sdraiato, né quadrato né a striscia
      for (i = 0; i < N; i++) {
        const b = bx[i][R[i]], r = R[i];
        if (P[i].t === 'J') { const far = r === 0 ? Y[i] + b[1] - y0 : r === 1 ? x1 - X[i] - b[2] : r === 2 ? y1 - Y[i] - b[3] : X[i] + b[0] - x0; c += 2.5 * far + (r === 2 ? 9 : r ? 5 : 0); }      // la bocca del morsetto guarda fuori, meglio verso il fondo: quello che ci si attacca non copre la scheda
        if (P[i].t === 'NTC' && (r & 1)) c += 3;          // un termistore è un dischetto sottile: di taglio non si vedrebbe
        if (hi[i]) c += 0.11 * hi[i] * (Y[i] + (b[1] + b[3]) / 2 - y0);      // i pezzi alti dietro, così quelli bassi si vedono e si toccano
      }
      return c;
    };
    const none = []; let cur = 0, form;
    for (let i = 0; i < N; i++) for (let j = 0; j < i; j++) cur += pair(i, j);
    for (let n = 0; n < nets; n++) { tree(n); hot[n] = 1; none.push(n); }
    cur += wires(none) + (form = shape()); hot.fill(0);
    let best = cur, BX = X.slice(), BY = Y.slice(), BR = R.slice();
    const T0 = 26, T1 = 0.25;
    for (let m = 0; m < moves; m++) {
      const f = m / moves, T = f > 0.92 ? 0.02 : T0 * Math.pow(T1 / T0, f / 0.92), i = Math.floor(rnd() * N), z = rnd(), x = X[i], y = Y[i], r = R[i], reach = 1 + Math.round((1 - f) * 7);
      let j = -1, xj, yj, nx = x, ny = y, nr = r;
      if (z < 0.55) { nx += 2 * Math.round((rnd() * 2 - 1) * reach); ny += 2 * Math.round((rnd() * 2 - 1) * reach); if (nx === x && ny === y) continue; }
      else if (z < 0.8) {                                  // gira attorno al centro
        const b = bx[i][r], b2 = bx[i][nr = (r + 1 + Math.floor(rnd() * 3)) % 4];
        nx = even(x + (b[0] + b[2]) / 2 - (b2[0] + b2[2]) / 2); ny = even(y + (b[1] + b[3]) / 2 - (b2[1] + b2[3]) / 2);
      } else { if (N < 2) continue; j = Math.floor(rnd() * N); if (j === i) continue; }                       // scambia due pezzi
      const S = j < 0 ? netsOf[i] : netsOf[i].concat(netsOf[j].filter((n) => !netsOf[i].includes(n)));
      for (const n of S) hot[n] = 1;
      const c0 = around(i, j) + wires(S) + form;
      let k = 0; for (const n of S) { wl[n] = ln[n]; for (let e = at[n]; e < at[n + 1]; e++) { was[k++] = sx[e]; was[k++] = sy[e]; was[k++] = tx[e]; was[k++] = ty[e]; } }
      if (j >= 0) {
        xj = X[j]; yj = Y[j]; const a = bx[i][r], b = bx[j][R[j]], ci = [x + (a[0] + a[2]) / 2, y + (a[1] + a[3]) / 2], cj = [xj + (b[0] + b[2]) / 2, yj + (b[1] + b[3]) / 2];
        nx = even(cj[0] - (a[0] + a[2]) / 2); ny = even(cj[1] - (a[1] + a[3]) / 2); X[j] = even(ci[0] - (b[0] + b[2]) / 2); Y[j] = even(ci[1] - (b[1] + b[3]) / 2);
      }
      X[i] = nx; Y[i] = ny; R[i] = nr; for (const n of S) tree(n);
      const nf = shape(), c = cur + around(i, j) + wires(S) + nf - c0;
      for (const n of S) hot[n] = 0;
      if (c <= cur || rnd() < Math.exp((cur - c) / T)) { cur = c; form = nf; if (c < best - 1e-6) { best = c; BX.set(X); BY.set(Y); BR.set(R); } }
      else { X[i] = x; Y[i] = y; R[i] = r; if (j >= 0) { X[j] = xj; Y[j] = yj; } k = 0; for (const n of S) { ln[n] = wl[n]; for (let e = at[n]; e < at[n + 1]; e++) { sx[e] = was[k++]; sy[e] = was[k++]; tx[e] = was[k++]; ty[e] = was[k++]; } } }
    }
    P.forEach((p, i) => { p.x = BX[i]; p.y = BY[i]; p.r = BR[i]; });
    frame(D, o.margin);
    D.cost = best;
    return D;
  }
  // la scheda attorno ai pezzi, con un margine (e in basso una striscia in più per il nome); i piedini restano sulla griglia da un passo
  const NAME = 2;
  function frame(D, margin = 1) {
    if (!D.parts.length) return D;
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (const p of D.parts) { const b = box(p); x0 = Math.min(x0, b[0]); y0 = Math.min(y0, b[1]); x1 = Math.max(x1, b[2]); y1 = Math.max(y1, b[3]); }
    for (const t of D.tracks) for (const q of t.pts) { x0 = Math.min(x0, q[0]); y0 = Math.min(y0, q[1]); x1 = Math.max(x1, q[0]); y1 = Math.max(y1, q[1]); }
    const need = [Math.max(14, x1 - x0 + 2 * margin), Math.max(12, y1 - y0 + 2 * margin + NAME)];      // una scheda minuscola resta comunque maneggevole, coi pezzi in mezzo
    const dx = 2 * Math.ceil(((need[0] - x1 + x0) / 2 - x0 - 0.01) / 2), dy = 2 * Math.ceil(((need[1] - NAME - y1 + y0) / 2 - y0 - 0.01) / 2);
    for (const p of D.parts) { p.x += dx; p.y += dy; }
    for (const t of D.tracks) for (const q of t.pts) { q[0] += dx; q[1] += dy; }
    D.W = Math.max(14, 2 * Math.ceil((x1 + dx + margin) / 2)); D.H = Math.max(12, 2 * Math.ceil((y1 + dy + margin + NAME) / 2)); D.m = margin;
    return D;
  }
  const clash = (D) => { let n = 0; D.parts.forEach((p, i) => { for (let j = 0; j < i; j++) if (hit(box(p), box(D.parts[j]))) n++; }); return n; };

  // ---------------------------------------------------------------- il rame: chi è unito a chi
  function segDist(px, py, ax, ay, bx, by) { const dx = bx - ax, dy = by - ay, q = dx * dx + dy * dy, t = q ? Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / q)) : 0; return Math.hypot(px - ax - t * dx, py - ay - t * dy); }
  const vias = (t) => { const o = []; for (let i = 1; i < t.pts.length; i++) if (t.pts[i][2] !== t.pts[i - 1][2]) o.push([t.pts[i][0], t.pts[i][1]]); return o; };
  function steps(t, f) {                                  // un passo della griglia alla volta lungo la pista: f(x0, y0, x1, y1, faccia)
    for (let i = 1; i < t.pts.length; i++) {
      const a = t.pts[i - 1], b = t.pts[i]; if (a[2] !== b[2]) continue;
      const n = Math.max(Math.abs(b[0] - a[0]), Math.abs(b[1] - a[1])), dx = Math.sign(b[0] - a[0]), dy = Math.sign(b[1] - a[1]);
      for (let k = 0; k < n; k++) f(a[0] + k * dx, a[1] + k * dy, a[0] + (k + 1) * dx, a[1] + (k + 1) * dy, a[2]);
    }
  }
  // il piano di massa su una griglia fine (un quarto di unità): dove c'è rame, e in quante isole è diviso
  function plane(D, P) {
    const w = 4 * D.W + 1, h = 4 * D.H + 1, on = new Uint8Array(w * h).fill(1), lab = new Int32Array(w * h), q = MM / 4, e = Math.ceil(EDGE / q);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (x < e || y < e || x >= w - e || y >= h - e) on[y * w + x] = 0;
    const cut = (ax, ay, bx, by, r) => {
      const R = Math.ceil(r / q), x0 = Math.max(0, 4 * Math.min(ax, bx) - R), x1 = Math.min(w - 1, 4 * Math.max(ax, bx) + R), y0 = Math.max(0, 4 * Math.min(ay, by) - R), y1 = Math.min(h - 1, 4 * Math.max(ay, by) + R);
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) if (segDist(x, y, 4 * ax, 4 * ay, 4 * bx, 4 * by) * q < r) on[y * w + x] = 0;
    };
    for (const p of P) if (p.n !== D.gnd) cut(p.x, p.y, p.x, p.y, p.rad + GAP);
    for (const t of D.tracks) if (t.n !== D.gnd) { for (let i = 1; i < t.pts.length; i++) { const a = t.pts[i - 1], b = t.pts[i]; if (a[2] === 1 && b[2] === 1) cut(a[0], a[1], b[0], b[1], t.w / 2 + GAP); } for (const v of vias(t)) cut(v[0], v[1], v[0], v[1], VIA + GAP); }
    let n = 0; const stack = new Int32Array(w * h);        // il bordo è sempre senza rame, quindi i vicini di una casella piena stanno sempre dentro
    const flood = (x, y) => { let k = 1, c = y * w + x; n++; stack[0] = c; lab[c] = n; while (k) { c = stack[--k]; if (on[c - w] && !lab[c - w]) { lab[c - w] = n; stack[k++] = c - w; } if (on[c + w] && !lab[c + w]) { lab[c + w] = n; stack[k++] = c + w; } if (on[c - 1] && !lab[c - 1]) { lab[c - 1] = n; stack[k++] = c - 1; } if (on[c + 1] && !lab[c + 1]) { lab[c + 1] = n; stack[k++] = c + 1; } } return n; };
    const seen = {};
    for (const p of P) if (p.n === D.gnd) { const c = 4 * p.y * w + 4 * p.x; p.isl = lab[c] || (on[c] ? flood(4 * p.x, 4 * p.y) : -1); seen[p.isl] = (seen[p.isl] || 0) + 1; }
    let main = 0; for (const k in seen) if (+k > 0 && (!main || seen[k] > seen[main])) main = +k;
    return { w, h, lab, on, main };
  }
  function links(D) {
    const P = allPads(D), w = 2 * D.W + 1, sz = w * (2 * D.H + 1), par = new Int32Array(2 * sz + 1).fill(-1), at = (x, y, l) => l * sz + 2 * y * w + 2 * x;
    const find = (i) => { while (par[i] !== i) { par[i] = par[par[i]]; i = par[i]; } return i; };
    const add = (i) => { if (par[i] < 0) par[i] = i; return i; }, join = (a, b) => { par[find(add(a))] = find(add(b)); };
    for (const p of P) join(at(p.x, p.y, 0), at(p.x, p.y, 1));
    for (const t of D.tracks) {
      steps(t, (x0, y0, x1, y1, l) => { const a = at(x0, y0, l), b = at(x1, y1, l), m = (a + b) / 2; join(a, m); join(m, b); });
      for (const v of vias(t)) join(at(v[0], v[1], 0), at(v[0], v[1], 1));
    }
    let pl = null;
    // senza niente che tagli il rame di sotto il piano è intero di sicuro, e non serve disegnarlo per saperlo
    if (D.gnd >= 0 && !D.noPlane) { pl = D.tracks.some((t) => t.n !== D.gnd && t.pts.some((q) => q[2])) ? plane(D, P) : { main: 1 }; if (!pl.lab) for (const p of P) if (p.n === D.gnd) p.isl = 1; let g = -1; for (const p of P) if (p.n === D.gnd && p.isl === pl.main && pl.main) { if (g < 0) g = at(p.x, p.y, 1); else join(g, at(p.x, p.y, 1)); } }
    for (const p of P) p.c = find(at(p.x, p.y, 0));
    const missing = [], nets = {};
    for (const p of P) (nets[p.n] = nets[p.n] || []).push(p);
    for (const n in nets) {                               // quello che manca: i salti più corti tra i gruppi di piedini ancora separati
      const l = nets[n], grp = {}; for (const p of l) grp[p.c] = p.c;
      const root = (c) => { while (grp[c] !== c) c = grp[c]; return c; };
      let k = Object.keys(grp).length; if (k < 2) continue;
      const pr = []; for (let i = 0; i < l.length; i++) for (let j = 0; j < i; j++) if (l[i].c !== l[j].c) pr.push([oct(l[i].x - l[j].x, l[i].y - l[j].y), l[i], l[j]]);
      pr.sort((a, b) => a[0] - b[0]);
      for (const q of pr) { const a = root(q[1].c), b = root(q[2].c); if (a !== b) { grp[a] = b; missing.push({ n: +n, a: q[1], b: q[2], d: q[0] }); if (--k < 2) break; } }
    }
    return { pads: P, missing, plane: pl, comp: (x, y, l) => { const i = at(x, y, l); return par[i] < 0 ? -1 : find(i); } };
  }

  // ---------------------------------------------------------------- trovare la strada di una pista
  const DX = [1, 1, 0, -1, -1, -1, 0, 1], DY = [0, 1, 1, 1, 0, -1, -1, -1];
  // Dove una pista larga w del collegamento n non può passare. Ogni casella vale 0 (libera), 1 (no), 2 (c'è una pista fatta dal programma: si può
  // togliere e rifare). La maglia è fitta il doppio della griglia, così comprende il punto a metà di ogni passo, anche in diagonale.
  function mask(D, n, w, P, n2) {
    const gw = 2 * D.W + 1, gh = 2 * D.H + 1, q = MM / 2, m = [new Uint8Array(gw * gh), new Uint8Array(gw * gh)], who = [new Int16Array(gw * gh).fill(-1), new Int16Array(gw * gh).fill(-1)];
    const put = (l, ax, ay, bx, by, r, v, id) => {
      const R = Math.ceil(r / q), x0 = Math.max(0, 2 * Math.min(ax, bx) - R), x1 = Math.min(gw - 1, 2 * Math.max(ax, bx) + R), y0 = Math.max(0, 2 * Math.min(ay, by) - R), y1 = Math.min(gh - 1, 2 * Math.max(ay, by) + R), M = m[l], O = who[l];
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const i = y * gw + x; if (M[i] !== 1 && segDist(x, y, 2 * ax, 2 * ay, 2 * bx, 2 * by) * q < r - 1e-6) { M[i] = v; if (v === 2) O[i] = id; } }
    };
    for (let l = 0; l < 2; l++) for (let y = 0; y < gh; y++) for (let x = 0; x < gw; x++) if (x < 2 || y < 2 || x > gw - 3 || y > gh - 3) m[l][y * gw + x] = 1;
    D.tracks.forEach((t, id) => {
      if (t.n === n || t.n === n2) return;
      const v = t.by === 'u' ? 1 : 2, r = t.w / 2 + CLR + w / 2;
      for (let i = 1; i < t.pts.length; i++) { const a = t.pts[i - 1], b = t.pts[i]; if (a[2] === b[2]) put(a[2], a[0], a[1], b[0], b[1], r, v, id); }
      for (const c of vias(t)) for (let l = 0; l < 2; l++) put(l, c[0], c[1], c[0], c[1], VIA + CLR + w / 2, v, id);
    });
    for (const p of P) if (p.n !== n && p.n !== n2) for (let l = 0; l < 2; l++) put(l, p.x, p.y, p.x, p.y, p.rad + CLR + w / 2, 1, -1);
    return { gw, m, who };
  }
  function viaRoom(D, n, P) {                             // qui c'è posto per un foro di passaggio?
    const memo = new Int8Array((D.W + 1) * (D.H + 1)).fill(-1);
    return (x, y) => {
      const k = y * (D.W + 1) + x; if (memo[k] >= 0) return memo[k] === 1;
      let ok = x >= 2 && y >= 2 && x <= D.W - 2 && y <= D.H - 2;
      for (const p of P) if (ok && Math.hypot(p.x - x, p.y - y) * MM < p.rad + VIA + CLR) ok = false;
      for (const t of D.tracks) {
        if (!ok) break;
        for (const v of vias(t)) if (!(v[0] === x && v[1] === y) && Math.hypot(v[0] - x, v[1] - y) * MM < 2 * VIA + CLR) ok = false; else if (v[0] === x && v[1] === y && t.n !== n) ok = false;
        if (t.n !== n) for (let i = 1; i < t.pts.length; i++) { const a = t.pts[i - 1], b = t.pts[i]; if (a[2] === b[2] && segDist(x, y, a[0], a[1], b[0], b[1]) * MM < VIA + CLR + t.w / 2) ok = false; }
      }
      memo[k] = ok ? 1 : 0; return ok;
    };
  }
  // A* sulla griglia, su due facce, col verso nello stato: le curve costano, gli angoli acuti sono vietati.
  // src, dst: elenchi di [x, y, faccia]; o.under: quanto costa stare sotto (0: vietato); o.via: quanto costa un foro; o.rip: quanto costa passare
  // sopra una pista fatta dal programma (0: vietato); o.trail: la traccia lasciata dal dito; o.top: 0 per restare solo sotto; o.hist: i punti contesi
  let gS = null, cS = null, sS = 0;
  function route(D, n, w, src, dst, o = {}) {
    const W1 = D.W + 1, H1 = D.H + 1, NS = 2 * W1 * H1 * 9, P = o.pads || allPads(D), K = o.mask || mask(D, n, w, P, o.n2), gw = K.gw, room = viaRoom(D, n, P);
    const under = o.under == null ? 2.2 : o.under, via = o.via == null ? 7 : o.via, rip = o.rip || 0, top = o.top == null ? 1 : o.top;
    if (sS < NS) { gS = new Float32Array(NS); cS = new Int32Array(NS); sS = NS; }
    gS.fill(Infinity, 0, NS);
    const goal = new Uint8Array(2 * W1 * H1); let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (const d of dst) { goal[(d[2] * H1 + d[1]) * W1 + d[0]] = 1; x0 = Math.min(x0, d[0]); x1 = Math.max(x1, d[0]); y0 = Math.min(y0, d[1]); y1 = Math.max(y1, d[1]); }
    const hh = (x, y) => oct(x < x0 ? x0 - x : x > x1 ? x - x1 : 0, y < y0 ? y0 - y : y > y1 ? y - y1 : 0);
    const F = [], I = [];                                 // il mucchio: prima chi promette di più
    const push = (f, i) => { let k = F.length; F.push(f); I.push(i); while (k) { const p = (k - 1) >> 1; if (F[p] <= f) break; F[k] = F[p]; I[k] = I[p]; k = p; } F[k] = f; I[k] = i; };
    const pop = () => { const i = I[0], f = F.pop(), j = I.pop(), n2 = F.length; if (n2) { let k = 0; for (;;) { let c = 2 * k + 1; if (c >= n2) break; if (c + 1 < n2 && F[c + 1] < F[c]) c++; if (F[c] >= f) break; F[k] = F[c]; I[k] = I[c]; k = c; } F[k] = f; I[k] = j; } return i; };
    const cell = (x2, y2, l) => K.m[l][y2 * gw + x2];
    for (const s of src) { if ((s[2] ? under : top) === 0 || cell(2 * s[0], 2 * s[1], s[2]) === 1) continue; const i = ((s[2] * H1 + s[1]) * W1 + s[0]) * 9 + 8; gS[i] = 0; cS[i] = -1; push(hh(s[0], s[1]), i); }
    let end = -1;
    while (F.length) {
      const i = pop(), g = gS[i], c = (i / 9) | 0, d = i % 9, l = c >= W1 * H1 ? 1 : 0, r = c - l * W1 * H1, x = r % W1, y = (r / W1) | 0;
      if (g < 0) continue;
      if (goal[c]) { end = i; break; }
      gS[i] = -1 - g;                                     // chiuso
      for (let e = 0; e < 8; e++) {
        const t = d === 8 ? 0 : Math.min((e - d + 8) % 8, (d - e + 8) % 8); if (t > 2) continue;
        const nx = x + DX[e], ny = y + DY[e]; if (nx < 0 || ny < 0 || nx > D.W || ny > D.H) continue;
        const a = cell(x + nx, y + ny, l), b = cell(2 * nx, 2 * ny, l); if (a === 1 || b === 1 || (!rip && (a === 2 || b === 2))) continue;
        const nc = (l * H1 + ny) * W1 + nx, j = nc * 9 + e; if (gS[j] < 0) continue;
        let k = (e & 1 ? 1.4142 : 1) * (l ? under : top) + (t === 1 ? 0.35 : t === 2 ? 1.3 : 0);
        if (a === 2 || b === 2) k += rip;
        if (o.trail && !o.trail[ny * W1 + nx]) k += 1.6;
        if (o.hist) k += o.hist[nc];
        if (g + k < gS[j] - 1e-6) { gS[j] = g + k; cS[j] = i; push(g + k + hh(nx, ny), j); }
      }
      if (via && under && top && room(x, y)) {
        const j = (((1 - l) * H1 + y) * W1 + x) * 9 + 8, a = cell(2 * x, 2 * y, 1 - l);
        if (a !== 1 && (a !== 2 || rip) && gS[j] >= 0 && g + via < gS[j] - 1e-6) { gS[j] = g + via; cS[j] = i; push(g + via + hh(x, y), j); }
      }
    }
    if (end < 0) return null;
    const path = [], over = {};
    for (let i = end; i >= 0; i = cS[i]) { const c = (i / 9) | 0, l = c >= W1 * H1 ? 1 : 0, r = c - l * W1 * H1; path.push([r % W1, (r / W1) | 0, l]); }
    path.reverse();
    if (rip) for (let i = 0; i < path.length; i++) { const a = path[i], b = path[i - 1]; const z = K.who[a[2]][2 * a[1] * gw + 2 * a[0]]; if (z >= 0) over[z] = 1; if (b && b[2] === a[2]) { const u = K.who[a[2]][(a[1] + b[1]) * gw + a[0] + b[0]]; if (u >= 0) over[u] = 1; } }
    return { pts: corners(path), over: Object.keys(over).map(Number), cost: gS[end] < 0 ? -1 - gS[end] : gS[end] };
  }
  function corners(path) {                                // solo gli angoli
    const o = [path[0]];
    for (let i = 1; i < path.length - 1; i++) { const a = path[i - 1], b = path[i], c = path[i + 1]; if (b[0] - a[0] !== c[0] - b[0] || b[1] - a[1] !== c[1] - b[1] || a[2] !== b[2] || b[2] !== c[2]) o.push(b); }
    if (path.length > 1) o.push(path[path.length - 1]);
    return o;
  }
  // tutti i punti della griglia dove quel gruppo di rame ha un nodo: da lì si può partire, lì si può arrivare
  function nodes(D, L, c) {
    const o = [], seen = {}, add = (x, y, l) => { const k = x + ',' + y + ',' + l; if (!seen[k]) { seen[k] = 1; o.push([x, y, l]); } };
    for (const p of L.pads) if (p.c === c) { add(p.x, p.y, 0); add(p.x, p.y, 1); }
    for (const t of D.tracks) { const a = t.pts[0]; if (L.comp(a[0], a[1], a[2]) !== c) continue; add(a[0], a[1], a[2]); steps(t, (x0, y0, x1, y1, l) => add(x1, y1, l)); for (const v of vias(t)) { add(v[0], v[1], 0); add(v[0], v[1], 1); } }
    return o;
  }
  const len = (t) => { let s = 0; for (let i = 1; i < t.pts.length; i++) s += Math.hypot(t.pts[i][0] - t.pts[i - 1][0], t.pts[i][1] - t.pts[i - 1][1]) * MM; return s; };
  function score(D) { let s = 0; for (const t of D.tracks) { for (let i = 1; i < t.pts.length; i++) { const a = t.pts[i - 1], b = t.pts[i], d = Math.hypot(a[0] - b[0], a[1] - b[1]); s += a[2] !== b[2] ? 7 : a[2] ? 2.2 * d : d; } } return s; }
  // Traccia tutto quello che manca. Quando una pista non trova posto passa sopra a quelle già fatte dal programma, che si rifanno dopo; le piste
  // disegnate a mano non si toccano. Alla fine ogni pista fatta qui viene tolta e rifatta un paio di volte, per raddrizzarla.
  function auto(D, o = {}) {
    const w = o.w || THIN, hist = new Float32Array(2 * (D.W + 1) * (D.H + 1)), under = o.under == null ? 2.2 : o.under;
    let L = links(D), guard = 0, stuck = {}, best = null;
    const keep = () => { const m = L.missing.length; if (!best || m < best.m) best = { m, tracks: D.tracks.slice() }; };
    while (L.missing.length && guard++ < 60 + 14 * D.nets) {
      const q = L.missing.slice().sort((a, b) => (stuck[a.n] || 0) - (stuck[b.n] || 0) || a.d - b.d)[0];
      const src = nodes(D, L, q.a.c), dst = nodes(D, L, q.b.c), M = mask(D, q.n, w, L.pads);
      let r = route(D, q.n, w, src, dst, { pads: L.pads, mask: M, under, via: o.via, hist });
      if (!r) r = route(D, q.n, w, src, dst, { pads: L.pads, mask: M, under, via: o.via, rip: 9, hist });
      if (!r) { stuck[q.n] = (stuck[q.n] || 0) + 1; if (stuck[q.n] > 3) break; continue; }
      if (r.over.length) {
        for (const i of r.over) steps(D.tracks[i], (x0, y0, x1, y1, l) => { hist[(l * (D.H + 1) + y1) * (D.W + 1) + x1] += 1.2; });
        D.tracks = D.tracks.filter((t, i) => !r.over.includes(i));
      }
      D.tracks.push({ n: q.n, w, pts: r.pts, by: 'a' });
      tidy(D);
      L = links(D); keep();
    }
    if (best && L.missing.length > best.m) { D.tracks = best.tracks; L = links(D); }
    for (let k = 0; k < (o.passes == null ? 3 : o.passes); k++) {
      let gain = 0;
      for (const t of D.tracks.slice()) {
        if (t.by !== 'a' || !D.tracks.includes(t)) continue;
        const was = D.tracks, s0 = score(D), m0 = L.missing.length;
        D.tracks = was.filter((q) => q !== t); tidy(D);
        let L2 = links(D), ok = true;
        for (const q of L2.missing) {
          if (L2.missing.length <= m0 && q === L2.missing[0]) break;
          const r = route(D, q.n, t.w, nodes(D, L2, q.a.c), nodes(D, L2, q.b.c), { pads: L2.pads, under, via: o.via });
          if (!r) { ok = false; break; }
          D.tracks.push({ n: q.n, w: t.w, pts: r.pts, by: 'a' });
        }
        tidy(D); const L3 = links(D);
        if (ok && L3.missing.length <= m0 && score(D) < s0 - 0.05) { L = L3; gain++; } else D.tracks = was;
      }
      if (!gain) break;
    }
    return links(D);
  }
  // toglie le piste rimaste appese: un capo che non tocca né una piazzola né un'altra pista del suo collegamento
  function tidy(D) {
    const P = allPads(D);
    for (;;) {
      const hold = {}; let gone = false;
      for (const p of P) { hold[p.x + ',' + p.y + ',0'] = 9; hold[p.x + ',' + p.y + ',1'] = 9; }
      D.tracks.forEach((t) => { const mine = {}, add = (x, y, l) => { mine[x + ',' + y + ',' + l] = 1; }; add(...t.pts[0]); steps(t, (x0, y0, x1, y1, l) => { add(x0, y0, l); add(x1, y1, l); }); for (const v of vias(t)) { add(v[0], v[1], 0); add(v[0], v[1], 1); } for (const k in mine) hold[k] = (hold[k] || 0) + 1; });
      D.tracks = D.tracks.filter((t) => { const a = t.pts[0], b = t.pts[t.pts.length - 1], ok = hold[a.join()] > 1 && hold[b.join()] > 1 && t.pts.length > 1; if (!ok) gone = true; return ok; });
      if (!gone) return D;
    }
  }
  // un pezzo si è mosso: se ne vanno le piste dei suoi piedini (dov'erano) e quelle che ora passano troppo vicine a quelli nuovi
  function moved(D, was, p) {
    const at = {}; for (const q of was) at[q.x + ',' + q.y] = 1;
    D.tracks = D.tracks.filter((t) => { const a = t.pts[0], b = t.pts[t.pts.length - 1]; return !(at[a[0] + ',' + a[1]] || at[b[0] + ',' + b[1]]); });
    const now = pads(p);
    D.tracks = D.tracks.filter((t) => { for (const q of now) if (q.n !== t.n) { for (let i = 1; i < t.pts.length; i++) { const a = t.pts[i - 1], b = t.pts[i]; if (segDist(q.x, q.y, a[0], a[1], b[0], b[1]) * MM < q.rad + CLR + (a[2] === b[2] ? t.w / 2 : VIA) - 1e-6) return false; } } return true; });
    return tidy(D);
  }

  // ---------------------------------------------------------------- la scheda libera: i collegamenti nascono dalle piste
  // I primi D.fix collegamenti vengono dal circuito e non si toccano; gli altri si uniscono quando li unisce una pista e si separano quando la togli.
  const loose = (D, n) => n >= (D.fix || 0) && n !== D.gnd;
  function join(D, a, b) {                                // unisce due collegamenti: resta la massa, o quello del circuito, o il più vecchio
    if (a === b) return a;
    if (!loose(D, a) && !loose(D, b)) return -1;
    const keep = !loose(D, a) ? a : !loose(D, b) ? b : Math.min(a, b), go = keep === a ? b : a;
    for (const p of D.parts) p.pins = p.pins.map((n) => (n === go ? keep : n));
    for (const t of D.tracks) if (t.n === go) t.n = keep;
    return keep;
  }
  function renet(D) {                                     // dopo aver tolto una pista: ogni gruppo di rame che non viene dal circuito torna a essere un collegamento a sé
    const L = links(D), ids = {};
    for (const p of L.pads) if (loose(D, p.n)) { const k = p.n + ':' + p.c; if (ids[k] == null) ids[k] = D.nets++; p.p.pins[p.i] = ids[k]; }
    for (const t of D.tracks) if (loose(D, t.n)) { const a = t.pts[0], k = t.n + ':' + L.comp(a[0], a[1], a[2]); if (ids[k] != null) t.n = ids[k]; }
    return D;
  }
  function add(D, it, x, y, r) {                          // un pezzo nuovo, con ogni piedino ancora libero; il − di una pila è già a massa
    const t = OFF[it.t] ? 'J' : it.t, ref = FP[t].ref, used = {}; let k = 1, i = 1;
    for (const p of D.parts) { used[p.ref] = 1; i = Math.max(i, +p.id.slice(1) + 1); }
    while (used[ref + k]) k++;
    const p = { id: 'p' + i, t, ref: ref + k, x, y, r: r || 0, it: Object.assign({}, it, { id: 'p' + i }), pins: FP[t].pads.map(() => D.nets++), at: null, v: 0 };
    if (it.t === 'BAT' || it.t === 'SOL') p.pins[it.dir > 0 ? 0 : 1] = D.gnd;
    D.parts.push(p); return p;
  }
  function drop(D, p) { const was = pads(p); D.parts = D.parts.filter((q) => q !== p); const at = {}; for (const q of was) at[q.x + ',' + q.y] = 1; D.tracks = D.tracks.filter((t) => { const a = t.pts[0], b = t.pts[t.pts.length - 1]; return !(at[a[0] + ',' + a[1]] || at[b[0] + ',' + b[1]]); }); tidy(D); return renet(D); }

  // ---------------------------------------------------------------- per la fabbrica
  function holes(D) {                                     // i fori, nell'ordine in cui conviene farli
    const l = allPads(D).map((p) => [p.x, p.y, p.hole, p.rad, p.n, 0]);
    for (const t of D.tracks) for (const v of vias(t)) if (!l.some((q) => q[0] === v[0] && q[1] === v[1])) l.push([v[0], v[1], VHOLE, VIA, t.n, 1]);
    const o = []; let x = 0, y = 0;
    while (l.length) { let b = 0, bd = 1e9; l.forEach((q, i) => { const d = Math.hypot(q[0] - x, q[1] - y); if (d < bd) { bd = d; b = i; } }); const q = l.splice(b, 1)[0]; o.push(q); x = q[0]; y = q[1]; }
    return o;
  }
  // quanta corrente regge una pista prima di scaldarsi di 10 gradi: formula IPC-2221 per una pista esterna, rame da 35 millesimi
  const amps = (w, dt = 10, cu = 0.035) => 0.048 * Math.pow(dt, 0.44) * Math.pow(w * cu / 0.00064516, 0.725);
  // distanze sbagliate, per le prove: niente rame di collegamenti diversi più vicino di quanto è permesso
  function errors(D) {
    const P = allPads(D), e = [], T = [], eps = 1e-6;
    D.tracks.forEach((t, k) => { for (let i = 1; i < t.pts.length; i++) { const a = t.pts[i - 1], b = t.pts[i]; if (a[2] === b[2]) T.push({ a, b, l: a[2], r: t.w / 2, n: t.n, k }); else T.push({ a, b: a, l: 2, r: VIA, n: t.n, k }); } });
    const d4 = (s, t) => { const A = [s.a, s.b], B = [t.a, t.b]; const cr = (p, q, r) => (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); if (cr(A[0], A[1], B[0]) * cr(A[0], A[1], B[1]) < 0 && cr(B[0], B[1], A[0]) * cr(B[0], B[1], A[1]) < 0) return 0; return Math.min(segDist(B[0][0], B[0][1], A[0][0], A[0][1], A[1][0], A[1][1]), segDist(B[1][0], B[1][1], A[0][0], A[0][1], A[1][0], A[1][1]), segDist(A[0][0], A[0][1], B[0][0], B[0][1], B[1][0], B[1][1]), segDist(A[1][0], A[1][1], B[0][0], B[0][1], B[1][0], B[1][1])) * MM; };
    for (const s of T) { for (const p of P) if (p.n !== s.n && segDist(p.x, p.y, s.a[0], s.a[1], s.b[0], s.b[1]) * MM < p.rad + s.r + CLR - eps) e.push(['pista e piazzola', s, p]); }
    T.forEach((s, i) => { for (let j = 0; j < i; j++) { const t = T[j]; if (s.n !== t.n && (s.l === t.l || s.l === 2 || t.l === 2) && d4(s, t) < s.r + t.r + CLR - eps) e.push(['pista e pista', s, t]); } });
    P.forEach((p, i) => { for (let j = 0; j < i; j++) { const q = P[j]; if (p.p !== q.p && Math.hypot(p.x - q.x, p.y - q.y) * MM < p.rad + q.rad + CLR) e.push(['piazzole', p, q]); } });
    return e;
  }

  // ---------------------------------------------------------------- la scheda accesa
  // Ogni gruppo di rame unito è un nodo; in ogni gruppo la corrente si divide tra le piste come in una rete di resistenze.
  function circuit(D, Bn) {
    const L = links(D), ids = {}; let n = 0; const node = (p) => (ids[p.c] == null ? (ids[p.c] = n++) : ids[p.c]);
    const B = Bn.create(), els = [], of = {};
    for (const p of L.pads) (of[p.p.id] = of[p.p.id] || [])[p.i] = p;
    const inj = [];                                       // dai pezzi al rame: quale corrente entra da ogni piedino
    for (const p of D.parts) {
      const q = of[p.id], it = p.it, k = p.id; B.items[k] = it;
      const el = (a, b, kind, sub) => { els.push({ k, it, a: node(q[a]), b: node(q[b]), s: null, kind, sub }); inj.push([q[a], it.id + (sub || ''), -1], [q[b], it.id + (sub || ''), 1]); };
      if (it.t === 'Q') { el(1, 2, 'QBE'); el(0, 2, 'QCE', ':c'); }
      else if (it.t === 'DV') { el(0, 1, 'DVA'); el(1, 2, 'DVB', ':b'); }
      else if (it.t === 'RL') { el(0, 1, 'RLC'); el(2, 3, 'RLK', ':k'); }
      else el(0, 1);
    }
    Bn.link(B, n, els);
    // il ritorno nel piano di massa: da ogni piedino a massa verso quello della sorgente, per la strada più corta
    const g = D.gnd < 0 || !L.plane ? [] : L.pads.filter((p) => p.n === D.gnd && p.isl === L.plane.main), src = g.find((p) => p.p.it.t === 'BAT') || g.find((p) => OFF[p.p.it.t] && !/MOT|HEAT|EM/.test(p.p.it.t));
    const back = src ? g.filter((p) => p !== src).map((p) => ({ a: p, b: src, w: inj.filter((q) => q[0] === p).map((q) => [q[1], q[2]]) })) : [];
    return { B, links: L, flows: wires(D, L, inj), back };
  }
  // i tratti di pista tra un incrocio e l'altro, ognuno con i pesi che dicono quanta della corrente dei piedini lo attraversa
  function wires(D, L, inj) {
    const out = [], by = {};
    for (const t of D.tracks) { const a = t.pts[0], c = L.comp(a[0], a[1], a[2]); (by[c] = by[c] || []).push(t); }
    for (const c in by) {
      const adj = {}, nd = {}, key = (x, y, l) => x + ',' + y + ',' + l, P = L.pads.filter((p) => String(p.c) === c), isPad = {};
      const con = (a, b, r) => { if (a === b) return; (adj[a] = adj[a] || {})[b] = r; (adj[b] = adj[b] || {})[a] = r; };
      for (const p of P) { isPad[key(p.x, p.y, 0)] = isPad[key(p.x, p.y, 1)] = 1; con(key(p.x, p.y, 0), key(p.x, p.y, 1), 1e-5); }
      for (const t of by[c]) {
        steps(t, (x0, y0, x1, y1, l) => { const r = Math.hypot(x1 - x0, y1 - y0) * MM * 0.0172 / (t.w * 35) / 2 * 1000, m = key((x0 + x1) / 2, (y0 + y1) / 2, l); con(key(x0, y0, l), m, r); con(m, key(x1, y1, l), r); });
        for (const v of vias(t)) con(key(v[0], v[1], 0), key(v[0], v[1], 1), 1e-4);
      }
      if (D.gnd >= 0 && P.some((p) => p.n === D.gnd)) { const g = P.filter((p) => L.plane && p.isl === L.plane.main); for (const p of g) con('piano', key(p.x, p.y, 1), 1e-5); }
      const main = (k) => isPad[k] || k === 'piano' || Object.keys(adj[k]).length !== 2;
      const chains = [], used = {};
      for (const k in adj) if (main(k)) { nd[k] = nd[k] == null ? Object.keys(nd).length : nd[k]; for (const j in adj[k]) { if (used[k + '>' + j]) continue; let a = k, b = j, r = adj[k][j]; const pts = [k]; used[a + '>' + b] = 1; while (!main(b)) { pts.push(b); const nx = Object.keys(adj[b]).find((q) => q !== a); r += adj[b][nx]; a = b; b = nx; } pts.push(b); used[b + '>' + a] = 1; chains.push({ a: k, b, r, pts }); } }
      const N = Object.keys(nd).length, G = Array.from({ length: N }, () => new Float64Array(2 * N)); if (N < 2) continue;
      for (const h of chains) { const a = nd[h.a], b = nd[h.b], g = 1 / Math.max(1e-6, h.r); if (a === b) continue; G[a][a] += g; G[b][b] += g; G[a][b] -= g; G[b][a] -= g; }
      for (let i = 0; i < N; i++) { G[i][i] += i === 0 ? 1 : 0; G[i][N + i] = 1; }      // un nodo a terra, poi l'inversa
      for (let i = 0; i < N; i++) { let p = i; for (let r = i + 1; r < N; r++) if (Math.abs(G[r][i]) > Math.abs(G[p][i])) p = r; [G[i], G[p]] = [G[p], G[i]]; const d = G[i][i] || 1e-12; for (let j = i; j < 2 * N; j++) G[i][j] /= d; for (let r = 0; r < N; r++) if (r !== i) { const f = G[r][i]; if (f) for (let j = i; j < 2 * N; j++) G[r][j] -= f * G[i][j]; } }
      const src = inj.filter((q) => String(q[0].c) === c).map((q) => [nd[key(q[0].x, q[0].y, 0)], q[1], q[2]]);
      for (const h of chains) {
        if (h.a === 'piano' || h.b === 'piano') continue;
        const pts = h.pts.map((k) => k.split(',').map(Number)); if (pts.length === 2 && pts[0][0] === pts[1][0] && pts[0][1] === pts[1][1]) continue;      // un foro, non un tratto
        const a = nd[h.a], b = nd[h.b], g = 1 / Math.max(1e-6, h.r), sum = {};
        for (const [i, id, s] of src) { const k = (G[a][N + i] - G[b][N + i]) * g * s; if (Math.abs(k) > 1e-6) sum[id] = (sum[id] || 0) + k; }
        out.push({ pts: corners(pts), w: Object.keys(sum).map((id) => [id, sum[id]]), n: P.length ? P[0].n : -1 });
      }
    }
    return out;
  }
  const flow = (B, f) => { let i = 0; for (const [id, k] of f.w) i += k * ((B.st[id] || {}).i || 0); return i; };      // la corrente in un tratto, positiva se va dal primo punto all'ultimo

  return { MM, CLR, GAP, EDGE, THIN, WIDE, VIA, VHOLE, FP, OFF, turn, pads, box, allPads, inside, hit, free, fromBench, fromText, fromKit, LIB, LAY, build, ground, place, frame, clash, vias, steps, plane, links, mask, route, nodes, auto, tidy, moved, holes, amps, errors, circuit, flow, len, score, segDist, corners, loose, join, renet, add, drop, oct };
})();
if (typeof module !== 'undefined') module.exports = Pcb;
