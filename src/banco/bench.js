/* Banco di prova: circuito su griglia risolto con l'analisi nodale.
   Ogni lato della griglia ospita un filo o un componente a due terminali (a = primo nodo, b = secondo);
   deviatore e transistor ne occupano due in fila, il relè tre.
   Condensatori e induttori con Eulero implicito, diodi e LED lineari a tratti. */
const Bench = (() => {
  'use strict';
  const NX = 23, NY = 17;           // i fori del banco più grande
  const TYPES = {
    W: { name: 'Filo' },
    R: { name: 'Resistenza', unit: 'Ω', def: 220, min: 1, max: 1e5, log: true },
    BAT: { name: 'Batteria', unit: 'V', def: 4.5, min: 1.5, max: 12, step: 0.5, polar: true },
    AC: { name: 'Generatore alternato', unit: 'V', def: 6, min: 1, max: 12, step: 0.5, polar: true },
    GEN: { name: 'Bobina con magnete', unit: 'spire', def: 1500, polar: true },
    LAMP: { name: 'Lampadina', unit: 'V', def: 6, min: 1.5, max: 12, step: 0.5 },
    LED: { name: 'LED', polar: true },
    D: { name: 'Diodo', polar: true },
    C: { name: 'Condensatore', unit: 'µF', def: 1000, min: 1, max: 1e4, log: true },
    L: { name: 'Induttore', unit: 'mH', def: 100, min: 1, max: 1000, log: true },
    SW: { name: 'Interruttore' },
    PB: { name: 'Pulsante' },
    POT: { name: 'Potenziometro', unit: 'Ω', def: 500 },
    LDR: { name: 'Fotoresistenza' },
    MOT: { name: 'Motorino' },
    BUZ: { name: 'Cicalino', polar: true },
    FUSE: { name: 'Fusibile' },
    DV: { name: 'Deviatore' },          // tre piedini in fila: occupa questo lato e il successivo (segnaposto X2)
    Q: { name: 'Transistor', polar: true },
    X2: { name: '' },
    A: { name: 'Amperometro', polar: true },
    V: { name: 'Voltmetro', polar: true },
    SOL: { name: 'Cella solare', polar: true },
    NTC: { name: 'Termistore' },
    HEAT: { name: 'Filo caldo' },
    EM: { name: 'Elettrocalamita' },
    RL: { name: 'Relè' }                // quattro piedini in fila: la bobina sui primi due, il contatto sugli ultimi due; occupa tre lati (due segnaposto X2)
  };
  const LEDV = { rosso: 1.8, verde: 2.1, blu: 2.9 };
  const P_LAMP = 0.5;               // potenza nominale delle lampadine [W]
  const G_W = 1000, G_ON = 100, G_OFF = 1e-9, G_VM = 1e-7, GMIN = 1e-9;
  const vonOf = (it) => (it.t === 'LED' ? LEDV[it.col] || 1.8 : 0.65);
  const ronOf = (it) => (it.t === 'LED' ? 15 : 0.3);
  const rint = (it) => (it.t === 'AC' ? 1 : 0.1 + 0.1 * it.v);
  const R_MOT = 60, R_BUZ = 450, R_LDR = [300, 20000], I_FUSE = 0.5, I_LED = 0.03;   // motorino, cicalino, fotoresistenza (luce, buio), portata del fusibile, corrente massima del LED
  const R_HEAT = 22, R_EM = 30, I_EM = 0.08, R_NTC = [10000, 800];   // filo caldo, elettrocalamita (e la corrente che le serve per sollevare), termistore (freddo, caldo)
  const SUN = [[5, 20], [4.4, 400], [0, 2500]];   // cella solare: tensione a vuoto e resistenza interna, al sole, con le nuvole, al buio
  const R_RL = 150, I_PULL = 0.02, I_DROP = 0.01, T_RL = 0.05;   // relè: resistenza della bobina, corrente che lo fa scattare e che lo fa rilasciare, tempo che l'ancora ci mette a muoversi
  const BETA = 100, R_BE = 50, V_BE = 0.65, G_SAT = 0.5;   // transistor NPN: guadagno, resistenza e soglia della base, conduttanza massima tra collettore ed emettitore
  const rgen = (it) => 0.055 * (it.v || 1500);   // filo da 0,15 mm su un raggio medio di 9 mm: 0,055 Ω per spira
  // Un lato della griglia dei fori: h e v uniscono due fori vicini (i fili), H e V due fori a distanza doppia (i pezzi, che sono lunghi due passi),
  // d e u le due diagonali di un quadretto (ancora fili).
  const ends = (k) => {
    const [o, x, y] = k.split(','); const X = +x, Y = +y;
    switch (o) { case 'h': return [[X, Y], [X + 1, Y]]; case 'v': return [[X, Y], [X, Y + 1]]; case 'H': return [[X, Y], [X + 2, Y]]; case 'V': return [[X, Y], [X, Y + 2]]; case 'd': return [[X, Y], [X + 1, Y + 1]]; default: return [[X, Y + 1], [X + 1, Y]]; }
  };
  const keyOK = (k) => { const m = /^([hvHVdu]),(\d+),(\d+)$/.exec(k); if (!m) return false; const [, b] = ends(k), a = ends(k)[0]; return Math.max(a[0], b[0]) < NX && Math.max(a[1], b[1]) < NY; };

  function create() { return { items: {}, t: 0, st: {}, net: null, warn: {}, win: { start: 0, T: 1, cur: {}, last: {} } }; }

  function prepare(B) {
    const nodes = new Map();
    let n = 0;
    const idx = (x, y) => { const k = x + ',' + y; if (!nodes.has(k)) nodes.set(k, n++); return nodes.get(k); };
    const els = [];
    for (const [k, it] of Object.entries(B.items)) {
      if (it.t === 'X2') continue;                        // la seconda metà di un pezzo a tre piedini
      const [[x1, y1], [x2, y2]] = ends(k);
      if (it.t === 'DV' || it.t === 'Q') {                // tre nodi in fila: n0, n1 (quello di mezzo), n2
        const n0 = idx(x1, y1), n1 = idx(x2, y2), n2 = idx(2 * x2 - x1, 2 * y2 - y1);
        if (it.t === 'DV') { els.push({ k, it, a: n0, b: n1, s: null, kind: 'DVA' }); els.push({ k, it, a: n1, b: n2, s: null, kind: 'DVB', sub: ':b' }); }
        else { const c = it.dir > 0 ? n0 : n2, em = it.dir > 0 ? n2 : n0; els.push({ k, it, a: n1, b: em, s: null, kind: 'QBE' }); els.push({ k, it, a: c, b: em, s: null, kind: 'QCE', sub: ':c' }); }
        continue;
      }
      if (it.t === 'RL') {                                // quattro nodi in fila: la bobina tra i primi due, il contatto tra gli ultimi due, niente in mezzo
        const dx = x2 - x1, dy = y2 - y1;
        els.push({ k, it, a: idx(x1, y1), b: idx(x2, y2), s: null, kind: 'RLC' });
        els.push({ k, it, a: idx(x2 + dx, y2 + dy), b: idx(x2 + 2 * dx, y2 + 2 * dy), s: null, kind: 'RLK', sub: ':k' });
        continue;
      }
      els.push({ k, it, a: idx(x1, y1), b: idx(x2, y2), s: null });
    }
    link(B, n, els);
    B.net.nodes = nodes;
    return B.net;
  }
  // la rete pronta per il calcolo: n nodi e gli elementi tra loro. La usa anche chi il circuito non lo ha su una griglia (la scheda: Pcb.circuit)
  function link(B, n, els) {
    // periodo della finestra per le statistiche: quello del generatore più lento
    let T = 0.5;
    for (const e of els) if (e.it.t === 'AC') T = Math.max(T, 1 / Math.max(0.05, e.it.f || 1));
    B.win.T = T;
    B.net = { n, els, nodes: null, V: new Float64Array(n) };
    for (const e of els) {
      const sid = e.it.id + (e.sub || '');
      if (!B.st[sid]) B.st[sid] = { v: 0, i: 0, p: 0, on: false, vc: 0, il: 0, burnT: 0, burnt: false, g: 0 };
      e.s = B.st[sid];
      if (e.kind === 'RLK') e.co = B.st[e.it.id];         // il contatto guarda lo stato della sua bobina
    }
    return B.net;
  }

  // il contatto del relè: chiuso quando l'ancora è attratta, oppure (contatto «a riposo chiuso») quando è rilasciata
  const closed = (e) => !!(e.co && e.co.on) !== !!e.it.nc;
  function stamp(e, G, I, N, dt, t) {
    const it = e.it, a = e.a, b = e.b, s = e.s;
    const addG = (g) => { G[a * N + a] += g; G[b * N + b] += g; G[a * N + b] -= g; G[b * N + a] -= g; };
    const addI = (j) => { I[a] -= j; I[b] += j; };       // corrente costante da a verso b dentro l'elemento
    switch (e.kind || it.t) {
      case 'DVA': addG(it.pos === 2 ? G_OFF : G_ON); break;
      case 'DVB': addG(it.pos === 2 ? G_ON : G_OFF); break;
      case 'QBE': if (!s.on) { addG(G_OFF); break; } { const g = 1 / R_BE; addG(g); addI(-g * V_BE); } break;
      case 'QCE': addG(Math.max(G_OFF, s.g || 0)); break;
      case 'RLC': addG(1 / R_RL); break;
      case 'RLK': addG(closed(e) ? G_ON : G_OFF); break;
      case 'NTC': addG(1 / R_NTC[it.hot ? 1 : 0]); break;
      case 'HEAT': addG(1 / R_HEAT); break;
      case 'EM': addG(1 / R_EM); break;
      case 'SOL': { const q = SUN[it.sun | 0] || SUN[0], g = 1 / q[1]; addG(g); addI(g * q[0] * it.dir); break; }
      case 'W': addG(G_W); break;
      case 'R': addG(1 / it.v); break;
      case 'LAMP': addG(s.burnt ? G_OFF : P_LAMP / ((it.v || 9) * (it.v || 9))); break;
      case 'SW': case 'PB': addG(it.on ? G_ON : G_OFF); break;
      case 'POT': addG(1 / Math.max(1, it.v)); break;
      case 'LDR': addG(1 / R_LDR[it.dark ? 1 : 0]); break;
      case 'MOT': addG(1 / R_MOT); break;
      case 'BUZ': addG(1 / R_BUZ); break;
      case 'FUSE': addG(s.burnt ? G_OFF : G_ON); break;
      case 'A': addG(G_ON); break;
      case 'V': addG(G_VM); break;
      case 'BAT': { const g = 1 / rint(it); addG(g); addI(g * it.v * it.dir); break; }
      case 'AC': { const g = 1 / rint(it); addG(g); addI(g * it.v * Math.sin(2 * Math.PI * (it.f || 1) * t) * it.dir); break; }
      case 'GEN': { const g = 1 / rgen(it); addG(g); addI(g * (s.e || 0) * it.dir); break; }   // s.e: la tensione indotta in questo istante, la mette chi muove il magnete
      case 'C': { const g = it.v * 1e-6 / dt; addG(g); addI(-g * s.vc); break; }
      case 'L': { const Ld = it.v * 1e-3 / dt, g = 1 / (1 + Ld); addG(g); addI(g * Ld * s.il); break; }
      case 'LED': case 'D': {
        if (s.burnt || !s.on) { addG(G_OFF); break; }
        const g = 1 / ronOf(it); addG(g); addI(-g * vonOf(it) * it.dir); break;
      }
    }
  }
  // corrente da a verso b, dato v = Va - Vb
  function current(e, v, t, dt) {
    const it = e.it, s = e.s;
    switch (e.kind || it.t) {
      case 'DVA': return (it.pos === 2 ? G_OFF : G_ON) * v;
      case 'DVB': return (it.pos === 2 ? G_ON : G_OFF) * v;
      case 'QBE': return s.on ? (v - V_BE) / R_BE : G_OFF * v;
      case 'QCE': return Math.max(G_OFF, s.g || 0) * v;
      case 'RLC': return v / R_RL;
      case 'RLK': return (closed(e) ? G_ON : G_OFF) * v;
      case 'NTC': return v / R_NTC[it.hot ? 1 : 0];
      case 'HEAT': return v / R_HEAT;
      case 'EM': return v / R_EM;
      case 'SOL': { const q = SUN[it.sun | 0] || SUN[0]; return (v + q[0] * it.dir) / q[1]; }
      case 'W': return G_W * v;
      case 'R': return v / it.v;
      case 'LAMP': return s.burnt ? G_OFF * v : v * P_LAMP / ((it.v || 9) * (it.v || 9));
      case 'SW': case 'PB': return (it.on ? G_ON : G_OFF) * v;
      case 'POT': return v / Math.max(1, it.v);
      case 'LDR': return v / R_LDR[it.dark ? 1 : 0];
      case 'MOT': return v / R_MOT;
      case 'BUZ': return v / R_BUZ;
      case 'FUSE': return (s.burnt ? G_OFF : G_ON) * v;
      case 'A': return G_ON * v;
      case 'V': return G_VM * v;
      case 'BAT': return (v + it.v * it.dir) / rint(it);
      case 'AC': return (v + it.v * Math.sin(2 * Math.PI * (it.f || 1) * t) * it.dir) / rint(it);
      case 'GEN': return (v + (s.e || 0) * it.dir) / rgen(it);
      case 'C': return it.v * 1e-6 / dt * (v - s.vc);
      case 'L': { const Ld = it.v * 1e-3 / dt; return (v + Ld * s.il) / (1 + Ld); }
      case 'LED': case 'D': return s.burnt || !s.on ? G_OFF * v : (v - vonOf(it) * it.dir) / ronOf(it);
    }
    return 0;
  }
  function gauss(G, I, N) {
    const A = G, x = Float64Array.from(I);
    for (let c = 0; c < N; c++) {
      let p = c, best = Math.abs(A[c * N + c]);
      for (let r = c + 1; r < N; r++) { const v = Math.abs(A[r * N + c]); if (v > best) { best = v; p = r; } }
      if (best < 1e-30) continue;
      if (p !== c) { for (let k = 0; k < N; k++) { const tmp = A[c * N + k]; A[c * N + k] = A[p * N + k]; A[p * N + k] = tmp; } const tx = x[c]; x[c] = x[p]; x[p] = tx; }
      const d = A[c * N + c];
      for (let r = c + 1; r < N; r++) {
        const f = A[r * N + c] / d;
        if (f === 0) continue;
        for (let k = c; k < N; k++) A[r * N + k] -= f * A[c * N + k];
        x[r] -= f * x[c];
      }
    }
    for (let r = N - 1; r >= 0; r--) {
      let s = x[r];
      for (let k = r + 1; k < N; k++) s -= A[r * N + k] * x[k];
      x[r] = Math.abs(A[r * N + r]) < 1e-30 ? 0 : s / A[r * N + r];
    }
    return x;
  }

  function step(B, dt) {
    const net = B.net || prepare(B);
    const N = net.n;
    B.t += dt;
    if (!N) return;
    let V = net.V;
    for (let iter = 0; iter < 40; iter++) {
      const G = new Float64Array(N * N), I = new Float64Array(N);
      for (let i = 0; i < N; i++) G[i * N + i] = GMIN;
      for (const e of net.els) stamp(e, G, I, N, dt, B.t);
      V = gauss(G, I, N);
      let changed = false;
      for (const e of net.els) {
        const t = e.kind || e.it.t;
        if ((t !== 'LED' && t !== 'D' && t !== 'QBE') || e.s.burnt) continue;
        const v = V[e.a] - V[e.b], von = t === 'QBE' ? V_BE : vonOf(e.it);
        const on = t === 'QBE' ? v > von : e.it.dir > 0 ? v > von : v < -von;
        if (on !== e.s.on) { e.s.on = on; changed = true; }
      }
      if (!changed) break;
    }
    net.V = V;
    const w = B.warn = { short: false, burnt: false };
    const win = B.win;
    if (B.t - win.start > win.T) { win.last = win.cur; win.cur = {}; win.start = B.t; }
    const track = (id) => { const c = win.cur[id] || (win.cur[id] = [Infinity, -Infinity]); return (x) => { if (x < c[0]) c[0] = x; if (x > c[1]) c[1] = x; }; };      // gli estremi della corrente nella finestra: con l'alternata, un'onda intera
    for (const e of net.els) {
      const s = e.s, v = V[e.a] - V[e.b], i = current(e, v, B.t, dt);
      s.v = v; s.i = i; s.p = v * i;
      const it = e.it;
      if (e.kind) {                                       // le due metà di un pezzo a tre piedini
        if (e.kind === 'RLC') {                           // l'ancora si muove solo se la corrente resta sopra (o sotto) la soglia per un attimo: così un relè che si interrompe da solo vibra, non impazzisce
          const ai = Math.abs(i); track(it.id)(i);
          if (!s.on) { s.tm = ai >= I_PULL ? (s.tm || 0) + dt : 0; if (s.tm >= T_RL) { s.on = true; s.tm = 0; } }
          else { s.tm = ai < I_DROP ? (s.tm || 0) + dt : 0; if (s.tm >= T_RL) { s.on = false; s.tm = 0; } }
        }
        if (e.kind === 'QCE') { const ib = Math.max(0, (B.st[it.id] || {}).i || 0), want = v > 0 ? Math.min(G_SAT, BETA * ib / Math.max(v, 0.2)) : 0; s.g += (want - s.g) * 0.5; }   // la corrente di base decide quanto si apre la strada tra collettore ed emettitore
        continue;
      }
      if (it.t === 'C') s.vc = v;
      if (it.t === 'L') s.il = i;
      if (it.t === 'LED' && !s.burnt) { if (Math.abs(i) > I_LED) s.burnT += dt; else s.burnT = Math.max(0, s.burnT - dt); if (s.burnT > 1.2) { s.burnt = true; s.on = false; } }   // regge un sovraccarico per poco più di un secondo: il tempo di vederlo
      if (it.t === 'FUSE' && !s.burnt) { if (Math.abs(i) > I_FUSE) s.burnT += dt; else s.burnT = Math.max(0, s.burnT - dt); if (s.burnT > 0.06) s.burnt = true; }
      if (it.t === 'LAMP' && !s.burnt) { if (s.p > 2 * P_LAMP) s.burnT += dt; else s.burnT = Math.max(0, s.burnT - dt); if (s.burnT > 1) s.burnt = true; }
      if ((it.t === 'BAT' || it.t === 'AC') && Math.abs(i) > 2) w.short = true;
      if (s.burnt) w.burnt = true;
      track(it.id)(i);
    }
  }

  return { NX, NY, TYPES, LEDV, P_LAMP, BETA, R_MOT, R_BUZ, R_LDR, R_NTC, R_HEAT, R_EM, I_EM, SUN, R_RL, I_PULL, I_DROP, I_FUSE, I_LED, G_VM, vonOf, rint, rgen, ends, keyOK, create, prepare, link, step };
})();
if (typeof module !== 'undefined') module.exports = Bench;
