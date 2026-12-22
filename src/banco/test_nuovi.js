/* I pezzi aggiunti con la versione 0.9: cella solare, termistore, filo caldo, elettrocalamita, relè, voltmetro, amperometro.
   Ogni prova monta un circuito sulla griglia, lo fa vivere per un po' e controlla tensioni e correnti contro il conto a mano. */
const Bn = require('./bench.js');
let id = 1, bad = 0;
const it = (t, o = {}) => Object.assign({ id: 'n' + (id++), t, dir: 1 }, o);
function make(items) { const B = Bn.create(); for (const [k, t, o] of items) B.items[k] = it(t, o); Bn.prepare(B); return B; }
function run(B, secs, dt = 1 / 240) { const n = Math.round(secs / dt); for (let k = 0; k < n; k++) Bn.step(B, dt); return B; }
const st = (B, t, sub = '') => { const x = Object.values(B.items).find((q) => q.t === t); return B.st[x.id + sub]; };
function ok(c, m) { console.log((c ? 'ok   ' : 'NO   ') + m); if (!c) bad++; }
const near = (x, y, tol) => Math.abs(x - y) <= tol;
// un anello: sorgente a sinistra, carico a destra, due fili sopra e sotto
const ring = (src, load, top = ['W'], bottom = ['W']) => [['v,1,1', src[0], src[1]], ['h,1,1', top[0], top[1]], ['v,2,1', load[0], load[1]], ['h,1,2', bottom[0], bottom[1]]];
const mA = (x) => (x * 1000).toFixed(2) + ' mA';

// --- cella solare
let B = run(make(ring(['SOL', { sun: 0 }], ['LED', { col: 'rosso', dir: -1 }], ['R', { v: 470 }])), 0.5), i = Math.abs(st(B, 'LED').i);
ok(near(i, (5 - 1.8) / (470 + 20 + 15), 2e-4), 'cella al sole, LED rosso e 470 Ω: ' + mA(i));
B = run(make(ring(['SOL', { sun: 1 }], ['LED', { col: 'rosso', dir: -1 }], ['R', { v: 470 }])), 0.5); i = Math.abs(st(B, 'LED').i);
ok(near(i, (4.4 - 1.8) / (470 + 400 + 15), 2e-4), 'cella con le nuvole: ' + mA(i));
B = run(make(ring(['SOL', { sun: 2 }], ['LED', { col: 'rosso', dir: -1 }], ['R', { v: 470 }])), 0.5); i = Math.abs(st(B, 'LED').i);
ok(i < 1e-6, 'cella al buio: ' + mA(i));
B = run(make(ring(['SOL', { sun: 0 }], ['MOT'])), 0.5); i = Math.abs(st(B, 'MOT').i);
ok(near(i, 5 / 80, 5e-4) && near(Math.abs(st(B, 'MOT').v), 3.75, 0.02), 'cella al sole e motorino: ' + mA(i) + ', ' + Math.abs(st(B, 'MOT').v).toFixed(2) + ' V');
B = run(make(ring(['SOL', { sun: 1 }], ['MOT'])), 0.5);
ok(Math.abs(st(B, 'MOT').v) < 0.8, 'con le nuvole il motorino non parte: ' + Math.abs(st(B, 'MOT').v).toFixed(2) + ' V');
B = run(make(ring(['SOL', { sun: 0 }], ['W'])), 0.5);
ok(!B.warn.short && near(Math.abs(st(B, 'SOL').i), 0.25, 0.005), 'cella in corto: 250 mA e nessun allarme');
B = run(make(ring(['SOL', { sun: 0, dir: -1 }], ['LED', { col: 'rosso', dir: -1 }], ['R', { v: 470 }])), 0.5);
ok(Math.abs(st(B, 'LED').i) < 1e-6, 'cella girata: il LED resta spento');

// --- termistore
B = run(make(ring(['BAT', { v: 9 }], ['NTC', { hot: false }])), 0.3); i = Math.abs(st(B, 'NTC').i);
ok(near(i, 9 / 10001, 2e-5), 'termistore freddo su 9 V: ' + mA(i));
B = run(make(ring(['BAT', { v: 9 }], ['NTC', { hot: true }])), 0.3); i = Math.abs(st(B, 'NTC').i);
ok(near(i, 9 / 801, 1e-4), 'termistore caldo su 9 V: ' + mA(i));

// --- filo caldo
for (const [v, r] of [[9, 1.0], [4.5, 0.55], [1.5, 0.25]]) {
  B = run(make(ring(['BAT', { v }], ['HEAT'], ['FUSE'])), 0.5); const s = st(B, 'HEAT');
  ok(near(Math.abs(s.i), v / (22 + r + 0.01), 2e-3) && !st(B, 'FUSE').burnt && !B.warn.short, `filo caldo su ${v} V: ${mA(Math.abs(s.i))}, ${Math.abs(s.p).toFixed(2)} W, il fusibile regge`);
}

// --- elettrocalamita
for (const [v, r, lift] of [[9, 1.0, true], [4.5, 0.55, true], [1.5, 0.25, false]]) {
  B = run(make(ring(['BAT', { v }], ['EM'])), 0.3); i = Math.abs(st(B, 'EM').i);
  ok(near(i, v / (30 + r), 2e-3) && (i >= Bn.I_EM) === lift, `elettrocalamita su ${v} V: ${mA(i)}, ${lift ? 'solleva' : 'non ce la fa'}`);
}

// --- relè: la bobina comanda una lampadina su un secondo anello
// la bobina sta su h,1,1 (nodi 1,1 e 2,1), il contatto su h,3,1 (nodi 3,1 e 4,1)
const relayLoop = (vb, nc, on = true) => [['v,1,1', 'BAT', { v: vb }], ['h,1,2', 'SW', { on }], ['v,2,1', 'W'], ['h,1,1', 'RL', { nc }],
  ['v,3,1', 'BAT', { v: 9 }], ['h,3,2', 'LAMP', { v: 9 }], ['v,4,1', 'W']];
B = make(relayLoop(9, false)); run(B, 0.03);
ok(!st(B, 'RL').on && Math.abs(st(B, 'LAMP').i) < 1e-6, 'relè: nei primi 30 ms l’ancora non si è ancora mossa');
run(B, 0.1); i = Math.abs(st(B, 'RL').i);
ok(st(B, 'RL').on && near(i, 9 / 151.01, 5e-4) && Math.abs(st(B, 'LAMP').i) > 0.05, 'relè su 9 V: scatta con ' + mA(i) + ' e accende la lampadina (' + mA(Math.abs(st(B, 'LAMP').i)) + ')');
ok(Math.abs(st(B, 'RL', ':k').i) > 0.05 && near(Math.abs(st(B, 'RL', ':k').i), Math.abs(st(B, 'LAMP').i), 1e-6), 'la corrente del contatto è quella della lampadina');
Object.values(B.items).find((q) => q.t === 'SW').on = false; run(B, 0.03);
ok(st(B, 'RL').on, 'tolta la corrente, per 30 ms resta attratto');
run(B, 0.1); ok(!st(B, 'RL').on && Math.abs(st(B, 'LAMP').i) < 1e-6, 'poi rilascia e la lampadina si spegne');
B = run(make(relayLoop(4.5, false)), 0.3); ok(st(B, 'RL').on, 'relè su 4,5 V: scatta (' + mA(Math.abs(st(B, 'RL').i)) + ')');
B = run(make(relayLoop(1.5, false)), 0.3); ok(!st(B, 'RL').on, 'relè su 1,5 V: non scatta (' + mA(Math.abs(st(B, 'RL').i)) + ')');
B = run(make(relayLoop(9, true, false)), 0.3); ok(!st(B, 'RL').on && Math.abs(st(B, 'LAMP').i) > 0.05, 'contatto a riposo chiuso: senza corrente in bobina la lampadina è accesa');
Object.values(B.items).find((q) => q.t === 'SW').on = true; run(B, 0.3);
ok(st(B, 'RL').on && Math.abs(st(B, 'LAMP').i) < 1e-6, 'contatto a riposo chiuso: quando scatta la spegne');
// la bobina alimentata attraverso il proprio contatto a riposo chiuso: vibra come un vecchio campanello
B = make([['v,0,0', 'BAT', { v: 9 }], ['h,0,1', 'W'], ['h,1,1', 'RL', { nc: true }], ['v,2,1', 'W'], ['h,2,2', 'W'], ['v,3,1', 'W'], ['v,4,0', 'W'], ['h,3,0', 'W'], ['h,2,0', 'W'], ['h,1,0', 'W'], ['h,0,0', 'W']]);
let flips = 0, was = false, t;
for (t = 0; t < 240; t++) { Bn.step(B, 1 / 240); const on = st(B, 'RL').on; if (on !== was) { flips++; was = on; } }
ok(flips >= 16 && flips <= 24 && !B.warn.short, 'relè che si interrompe da solo: ' + flips + ' scatti in un secondo');
// lo stesso a passi piccoli, come durante la caduta del magnete: stesso ritmo
B = make([['v,0,0', 'BAT', { v: 9 }], ['h,0,1', 'W'], ['h,1,1', 'RL', { nc: true }], ['v,2,1', 'W'], ['h,2,2', 'W'], ['v,3,1', 'W'], ['v,4,0', 'W'], ['h,3,0', 'W'], ['h,2,0', 'W'], ['h,1,0', 'W'], ['h,0,0', 'W']]);
let flips2 = 0; was = false;
for (t = 0; t < 8000; t++) { Bn.step(B, 1 / 8000); const on = st(B, 'RL').on; if (on !== was) { flips2++; was = on; } }
ok(Math.abs(flips2 - flips) <= 4, 'a passi da 1/8000 di secondo: ' + flips2 + ' scatti');

// --- voltmetro e amperometro
const div = [['v,1,1', 'BAT', { v: 9 }], ['h,1,1', 'R', { v: 1000 }], ['v,2,1', 'R', { v: 470 }], ['h,1,2', 'W'], ['h,2,1', 'W'], ['h,2,2', 'W'], ['v,3,1', 'V']];
B = run(make(div), 0.3); let vm = st(B, 'V');
ok(near(Math.abs(vm.v), 9 * 470 / 1471, 0.01) && Math.abs(vm.i) < 1e-6, 'voltmetro a cavallo dei 470 Ω di un partitore: ' + Math.abs(vm.v).toFixed(3) + ' V, lo attraversano ' + (Math.abs(vm.i) * 1e6).toFixed(2) + ' µA');
B = run(make(ring(['BAT', { v: 9 }], ['LAMP', { v: 9 }], ['V'])), 0.3); vm = st(B, 'V');
ok(Math.abs(vm.v) > 8.9 && Math.abs(st(B, 'LAMP').i) < 1e-5, 'voltmetro in fila: segna ' + Math.abs(vm.v).toFixed(2) + ' V e la lampadina resta spenta');
B = run(make(ring(['BAT', { v: 9 }], ['R', { v: 470 }], ['A'])), 0.3); let am = st(B, 'A');
ok(near(Math.abs(am.i), 9 / 471.01, 5e-5) && Math.abs(am.v) < 1e-3, 'amperometro in fila con 470 Ω: ' + mA(Math.abs(am.i)));
B = run(make(ring(['BAT', { v: 9 }], ['A'])), 0.1);
ok(B.warn.short && Math.abs(st(B, 'A').i) > 2, 'amperometro a cavallo della pila: cortocircuito (' + Math.abs(st(B, 'A').i).toFixed(1) + ' A)');
B = run(make(ring(['BAT', { v: 9, dir: -1 }], ['R', { v: 470 }], ['A'])), 0.3);
ok(Math.sign(st(B, 'A').i) === -Math.sign(am.i), 'pila girata: l’amperometro cambia segno');

console.log(bad ? 'PROBLEMI ' + bad : 'tutto bene');
process.exit(bad ? 1 : 0);
