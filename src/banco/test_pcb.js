/* Prove del modello della scheda: node banco/test_pcb.js
   Ogni circuito pronto (e quelli del banco) si dispone, si traccia senza errori di distanza e, provato attraverso il rame disegnato, fa quello che deve. */
const Pcb = require(require('path').join(__dirname, '..', 'appsrc', 'pcb_model.js')), Bn = require('./bench.js'), { execSync } = require('child_process');
let bad = 0; const ok = (c, m) => { console.log((c ? 'ok   ' : 'NO   ') + m); if (!c) bad++; };
const make = (D, seed) => { Pcb.place(D, { seed: seed || 7 }); Pcb.auto(D); return D; };
const whole = (D) => { const L = Pcb.links(D), e = Pcb.errors(D); return { miss: L.missing.length, err: e.length, first: e[0] && e[0][0], clash: Pcb.clash(D), out: D.parts.filter((p) => !Pcb.inside(D, p)).length }; };
const run = (C, s, f) => { for (let i = 0; i < s * 240; i++) { Bn.step(C.B, 1 / 240); if (f) f(i / 240); } return C; };
const id = (D, ref) => D.parts.find((p) => p.ref === ref).id, mA = (C, D, ref, sub = '') => Math.abs((C.B.st[id(D, ref) + sub] || {}).i || 0) * 1000, V = (C, D, ref) => (C.B.st[id(D, ref)] || {}).v || 0;
const set = (D, ref, o) => Object.assign(D.parts.find((p) => p.ref === ref).it, o);

for (const n in Pcb.LIB) { const D = Pcb.fromKit(n); Pcb.auto(D); const w = whole(D); ok(!w.miss && !w.err && !w.clash && !w.out, `${n}: ${D.parts.length} pezzi su ${(D.W * Pcb.MM).toFixed(0)} × ${(D.H * Pcb.MM).toFixed(0)} mm, ${D.tracks.length} piste, niente che manca o che si tocca ${JSON.stringify(w)}`); }
for (const n of ['scale', 'buio', 'caldo', 'filo', 'marcia', 'lampeggia', 'tempo', 'ponte', 'solare', 'inverti', 'turno']) { const D = make(Pcb.fromBench(JSON.parse(execSync(`node ${__dirname}/progetti.js json ${n}`)).items)), w = whole(D); ok(!w.miss && !w.err && !w.clash && !w.out, `dal banco, ${n}: ${D.parts.length} pezzi, ${D.tracks.length} piste ${JSON.stringify(w)}`); }

// quello che fanno, col rame disegnato
let D = make(Pcb.fromText(Pcb.LIB.led)), C = run(Pcb.circuit(D, Bn), 0.3), a = mA(C, D, 'D1'); set(D, 'SW1', { on: false }); run(C, 0.2); ok(a > 12 && a < 18 && mA(C, D, 'D1') < 0.01, `led: ${a.toFixed(1)} mA, spento con l'interruttore aperto`);
D = make(Pcb.fromText(Pcb.LIB.buio)); C = run(Pcb.circuit(D, Bn), 0.4); a = mA(C, D, 'LA1'); set(D, 'LDR1', { dark: false }); run(C, 0.4); ok(a > 45 && mA(C, D, 'LA1') < 1, `buio: al buio ${a.toFixed(0)} mA, alla luce ${mA(C, D, 'LA1').toFixed(1)}`);
D = make(Pcb.fromText(Pcb.LIB.tempo)); C = run(Pcb.circuit(D, Bn), 0.3); a = mA(C, D, 'D1'); set(D, 'SW1', { on: true }); run(C, 0.4); set(D, 'SW1', { on: false }); let off = null; const full = mA(C, D, 'D1'); run(C, 90, (t) => { if (off === null && mA(C, D, 'D1') < 1) off = t; }); ok(a < 0.01 && full > 10 && off > 5 && off < 60, `tempo: premuto ${full.toFixed(0)} mA, si spegne da solo dopo ${off && off.toFixed(0)} s`);
D = make(Pcb.fromText(Pcb.LIB.turno)); C = run(Pcb.circuit(D, Bn), 2); let sw = 0, w1 = null, both = 0; run(C, 10, () => { const x = mA(C, D, 'D1') > 3, y = mA(C, D, 'D2') > 3, q = x && !y ? 1 : y && !x ? 2 : 0; if (x && y) both++; if (q && q !== w1) { sw++; w1 = q; } }); ok(sw >= 10 && sw <= 24, `turno, con una pila sola: ${sw} scambi in 10 secondi (insieme per ${(both / 240).toFixed(2)} s)`);
D = make(Pcb.fromText(Pcb.LIB.caldo)); C = run(Pcb.circuit(D, Bn), 0.4); a = V(C, D, 'BZ1'); set(D, 'NTC1', { hot: false }); run(C, 0.4); ok(a > 5 && V(C, D, 'BZ1') < 1, `caldo: ${a.toFixed(1)} V sul cicalino, da freddo ${V(C, D, 'BZ1').toFixed(2)}`);
D = make(Pcb.fromText(Pcb.LIB.rele)); C = run(Pcb.circuit(D, Bn), 1); let up = 0, was = null; run(C, 6, () => { const s = mA(C, D, 'LA1') > 30; if (was === false && s) up++; was = s; }); ok(up >= 4 && up <= 18 && !C.B.warn.short, `relè: ${up} lampi in 6 secondi`);
D = make(Pcb.fromText(Pcb.LIB.ponte)); C = run(Pcb.circuit(D, Bn), 3); let lo = 99, hi = 0; run(C, 3, () => { const p = mA(C, D, 'D5'); lo = Math.min(lo, p); hi = Math.max(hi, p); }); ok(lo > 4 && hi < 14, `ponte: il LED riceve sempre corrente, tra ${lo.toFixed(1)} e ${hi.toFixed(1)} mA`);
D = make(Pcb.fromText(Pcb.LIB.solare)); C = run(Pcb.circuit(D, Bn), 12); a = mA(C, D, 'D2'); set(D, 'J1', { sun: 2 }); off = null; run(C, 40, (t) => { if (off === null && mA(C, D, 'D2') < 0.6) off = t; }); ok(a > 1.5 && off > 2, `solare: al sole ${a.toFixed(1)} mA, al buio resta acceso ${off && off.toFixed(1)} s`);

// una pista che manca interrompe davvero il circuito; le correnti nei tratti di pista tornano
D = make(Pcb.fromText(Pcb.LIB.led)); const cut = D.tracks.slice(); for (let i = 0; i < cut.length; i++) { D.tracks = cut.filter((t, j) => j !== i); C = run(Pcb.circuit(D, Bn), 0.2); if (mA(C, D, 'D1') > 0.01 || Pcb.links(D).missing.length !== 1) { ok(false, 'tolta la pista ' + i + ' il LED resta acceso?'); } } D.tracks = cut; ok(true, 'tolta una pista qualsiasi, il LED si spegne e il controllo se ne accorge');
C = run(Pcb.circuit(D, Bn), 0.3); let f = C.flows.map((q) => Math.abs(Pcb.flow(C.B, q) * 1000)); ok(f.length >= 3 && f.every((x) => Math.abs(x - mA(C, D, 'D1')) < 0.05), `led: in ogni tratto di pista passano gli stessi ${mA(C, D, 'D1').toFixed(1)} mA (${f.length} tratti)`);
D = make(Pcb.fromText(Pcb.LIB.tempo)); set(D, 'SW1', { on: true }); C = run(Pcb.circuit(D, Bn), 0.5); { // in ogni piazzola: la corrente che arriva dalle piste è quella che entra nel piedino
  const at = {}; for (const q of C.flows) { const i = Pcb.flow(C.B, q), a0 = q.pts[0].slice(0, 2).join(), b0 = q.pts[q.pts.length - 1].slice(0, 2).join(); at[a0] = (at[a0] || 0) - i; at[b0] = (at[b0] || 0) + i; }
  let worst = 0; const pin = {}; for (const e of C.B.net.els) { const p = D.parts.find((z) => z.id === e.k), q = Pcb.pads(p), pr = e.kind === 'QBE' ? [1, 2] : e.kind === 'QCE' ? [0, 2] : [0, 1]; for (const [k, s] of [[pr[0], 1], [pr[1], -1]]) { const key = q[k].x + ',' + q[k].y; pin[key] = (pin[key] || 0) + s * e.s.i; if (q[k].n === D.gnd) pin[key] = NaN; } }
  for (const k in pin) if (!isNaN(pin[k])) worst = Math.max(worst, Math.abs((at[k] || 0) - pin[k])); ok(worst < 2e-5, `tempo: le correnti delle piste tornano in ogni piazzola (scarto ${(worst * 1000).toFixed(4)} mA)`); }

// circuiti a caso, anche affollati: sempre tracciati per intero e senza errori
let s = 12345; const rnd = () => ((s = (s * 1103515245 + 12345) % 2147483648) / 2147483648), pick = (l) => l[Math.floor(rnd() * l.length)]; let worst = 0, tmax = 0, fails = 0, under = 0, vias = 0, big = 0;
for (let k = 0; k < 40; k++) {
  const n = 3 + Math.floor(rnd() * (k % 8 === 7 ? 26 : 12)), nets = Math.max(3, Math.round(n * (0.55 + rnd() * 0.5))), L = [{ it: { t: 'BAT', v: 9, dir: 1 }, pins: [0, 1] }];
  for (let i = 1; i < n; i++) { const t = pick(['R', 'R', 'R', 'LED', 'LED', 'C', 'D', 'Q', 'Q', 'SW', 'PB', 'LAMP', 'BUZ', 'POT', 'LDR', 'DV', 'RL', 'MOT', 'FUSE', 'NTC']), m = t === 'RL' ? 4 : t === 'Q' || t === 'DV' ? 3 : 2, pins = []; while (pins.length < m) { const q = Math.floor(rnd() * nets); if (!pins.includes(q) || rnd() < 0.05) pins.push(q); } L.push({ it: { t, v: t === 'R' ? 470 : t === 'C' ? 100 : 9, dir: 1, col: 'rosso' }, pins }); }
  D = Pcb.build(L, nets, {}, { gnd: 0 }); const t0 = Date.now(); make(D, 3 + k); const dt = Date.now() - t0, w = whole(D); tmax = Math.max(tmax, dt); big = Math.max(big, n);
  for (const t of D.tracks) { vias += Pcb.vias(t).length; for (let i = 1; i < t.pts.length; i++) if (t.pts[i][2] && t.pts[i - 1][2]) under++; }
  if (w.miss || w.err || w.clash || w.out) { fails++; console.log('     caso', k, 'pezzi', n, 'collegamenti', nets, JSON.stringify(w)); }
}
ok(fails === 0, `40 circuiti a caso (fino a ${big} pezzi): ${fails} con problemi; tratti sotto ${under}, fori di passaggio ${vias}; il più lento ${tmax} ms`);
// spostare un pezzo porta via solo le piste che lo riguardano o che gli finiscono addosso
D = make(Pcb.fromText(Pcb.LIB.turno)); { const p = D.parts.find((q) => q.ref === 'R1'), was = Pcb.pads(p), n0 = D.tracks.length; D.W += 12; p.x = D.W - 10; p.y = 4; p.r = 0; Pcb.moved(D, was, p); const e = Pcb.errors(D).length, L = Pcb.links(D); ok(e === 0 && D.tracks.length < n0 && D.tracks.length > 2 && L.missing.length > 0, `spostata R1: da ${n0} piste a ${D.tracks.length}, ${L.missing.length} da rifare, nessun errore`); Pcb.auto(D); ok(!Pcb.links(D).missing.length && !Pcb.errors(D).length, 'ritracciata per intero'); }
ok(Math.abs(Pcb.amps(0.4) - 1.2) < 0.1 && Math.abs(Pcb.amps(1.2) - 2.7) < 0.15, `una pista da 0,4 mm regge ${Pcb.amps(0.4).toFixed(2)} A, una da 1,2 mm ${Pcb.amps(1.2).toFixed(2)} A (IPC-2221, 10 gradi)`);
console.log(bad ? 'PROBLEMI ' + bad : 'tutto bene'); process.exit(bad ? 1 : 0);
