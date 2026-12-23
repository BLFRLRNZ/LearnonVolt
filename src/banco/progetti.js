/* Circuiti che si possono montare sul banco libero: ognuno è disposto sulla griglia come va disposto davvero e provato col motore.
   node banco/progetti.js          controlla che facciano quello che promettono
   node banco/progetti.js json N   stampa il circuito N, pronto da caricare nel banco */
const Bn = require('./bench.js'); let bad = 0;
const W = { t: 'W' }, BAT = (dir = 1, v = 9) => ({ t: 'BAT', v, dir });
const X = (of) => ({ t: 'X2', of });
const P = {};
// 1. la luce delle scale: due deviatori, da ognuno dei due si accende e si spegne
P.scale = { size: 1, items: { 'h,1,1': { t: 'DV', pos: 1 }, 'h,2,1': X('h,1,1'), 'h,1,3': { t: 'DV', pos: 1 }, 'h,2,3': X('h,1,3'), 'v,1,1': W, 'v,1,2': W, 'v,3,1': W, 'v,3,2': W, 'v,2,0': W, 'v,2,3': W,
  'h,2,0': W, 'h,3,0': W, 'v,4,0': BAT(), 'v,4,1': W, 'v,4,2': { t: 'LAMP', v: 9 }, 'v,4,3': W, 'h,3,4': W, 'h,2,4': W } };
// 2. la luce che si accende da sola quando fa buio
const sense = (up, down, load) => ({ 'v,0,0': W, 'v,0,1': BAT(-1), 'v,0,2': W, 'h,0,0': W, 'h,1,0': W, 'h,2,0': W, 'v,1,0': W, 'v,1,1': up, 'h,1,2': W, 'h,2,2': W, 'v,2,2': down, 'h,0,3': W, 'h,1,3': W, 'h,2,3': W, 'v,3,0': load, 'v,3,1': { t: 'Q', dir: 1 }, 'v,3,2': X('v,3,1') });
P.buio = { size: 0, items: sense({ t: 'R', v: 10000 }, { t: 'LDR', dark: true }, { t: 'LAMP', v: 9 }) };
// 3. l'allarme che suona quando fa caldo
P.caldo = { size: 0, items: sense({ t: 'NTC', hot: true }, { t: 'R', v: 470 }, { t: 'BUZ', dir: 1 }) };
// 4. l'allarme a filo: suona quando il filo si interrompe
P.filo = { size: 0, items: sense({ t: 'R', v: 10000 }, { t: 'SW', on: true }, { t: 'BUZ', dir: 1 }) };
// 5. marcia e arresto: il relè si tiene acceso da solo
P.marcia = { size: 0, items: { 'h,1,2': { t: 'RL', nc: false }, 'h,2,2': X('h,1,2'), 'h,3,2': X('h,1,2'), 'v,2,2': W, 'h,2,3': W, 'v,3,2': W, 'v,2,1': { t: 'PB', on: false }, 'h,2,1': W, 'h,3,1': W, 'v,4,1': W, 'v,1,1': W, 'v,1,0': BAT(-1), 'h,1,0': { t: 'SW', on: true }, 'v,2,0': W, 'v,1,2': { t: 'LAMP', v: 9 }, 'h,1,3': W } };
// 6. il lampeggiatore: relè a riposo chiuso e condensatore
P.lampeggia = { size: 0, items: { 'h,1,2': { t: 'RL', nc: true }, 'h,2,2': X('h,1,2'), 'h,3,2': X('h,1,2'), 'v,2,2': W, 'h,2,3': W, 'v,3,2': W, 'v,1,2': { t: 'C', v: 4700 }, 'h,1,3': W, 'h,1,1': { t: 'LAMP', v: 9 }, 'v,1,1': W, 'v,2,1': W, 'v,4,1': W, 'v,4,0': W, 'h,3,0': W, 'h,2,0': W, 'h,1,0': BAT(), 'v,1,0': W } };
// 7. la luce a tempo: premi, e si spegne da sola
P.tempo = { size: 0, items: { 'v,0,0': W, 'v,0,1': BAT(-1), 'v,0,2': W, 'h,0,0': W, 'h,1,0': W, 'h,2,0': { t: 'R', v: 470 }, 'v,1,0': { t: 'PB', on: false }, 'v,1,1': W, 'v,1,2': { t: 'C', v: 1000 }, 'h,1,2': { t: 'R', v: 10000 }, 'h,2,2': W, 'v,3,0': { t: 'LED', col: 'verde', dir: 1 }, 'v,3,1': { t: 'Q', dir: 1 }, 'v,3,2': X('v,3,1'), 'h,0,3': W, 'h,1,3': W, 'h,2,3': W } };
// 8. dall'alternata alla continua: ponte di quattro diodi e condensatore
P.ponte = { size: 0, items: { 'h,1,1': { t: 'AC', v: 9, f: 1, dir: 1 }, 'h,2,1': W, 'v,1,0': { t: 'D', dir: -1 }, 'v,3,0': { t: 'D', dir: -1 }, 'v,1,1': { t: 'D', dir: -1 }, 'v,3,1': { t: 'D', dir: -1 }, 'h,1,0': W, 'h,2,0': W, 'h,1,2': W, 'h,2,2': W, 'h,3,0': W, 'v,4,0': { t: 'R', v: 470 }, 'v,4,1': { t: 'LED', col: 'blu', dir: 1 }, 'h,3,2': W, 'h,0,0': W, 'v,0,0': { t: 'C', v: 4700 }, 'v,0,1': W, 'h,0,2': W } };
// 9. la lampada solare: di giorno carica il condensatore, al buio continua per un po'
P.solare = { size: 0, items: { 'v,1,1': { t: 'SOL', sun: 0, dir: -1 }, 'h,1,1': { t: 'D', dir: 1 }, 'v,2,1': { t: 'C', v: 4700 }, 'h,1,2': W, 'h,2,2': W, 'h,2,1': { t: 'R', v: 1000 }, 'v,3,1': { t: 'LED', col: 'rosso', dir: 1 } } };
// 10. il motorino avanti e indietro: due deviatori ne scambiano i poli
P.inverti = { size: 0, items: { 'v,1,0': { t: 'DV', pos: 1 }, 'v,1,1': X('v,1,0'), 'v,3,0': { t: 'DV', pos: 2 }, 'v,3,1': X('v,3,0'), 'h,1,1': { t: 'MOT' }, 'h,2,1': W, 'h,1,0': W, 'h,2,0': W, 'h,1,2': W, 'h,2,2': W, 'h,0,0': W, 'v,0,0': BAT(-1), 'v,0,1': W, 'h,0,2': W } };
// 11. due LED che lampeggiano a turno: ogni transistor, accendendosi, spegne l'altro attraverso un condensatore. Con una pila sola i fili dovrebbero incrociarsi: con due no
P.turno = { size: 2, items: { 'h,1,1': { t: 'Q', dir: 1 }, 'h,2,1': X('h,1,1'), 'h,5,5': { t: 'Q', dir: -1 }, 'h,6,5': X('h,5,5'), 'v,3,1': W, 'v,3,2': W, 'h,3,3': W, 'h,4,3': W, 'v,5,3': W, 'v,5,4': W,
  'h,2,3': BAT(-1), 'v,2,2': W, 'v,2,1': { t: 'R', v: 10000 }, 'h,1,3': { t: 'R', v: 470 }, 'v,1,2': { t: 'LED', col: 'rosso', dir: -1 }, 'v,1,1': W,
  'h,5,3': BAT(1), 'v,6,3': W, 'v,6,4': { t: 'R', v: 10000 }, 'h,6,3': { t: 'R', v: 470 }, 'v,7,3': { t: 'LED', col: 'verde', dir: 1 }, 'v,7,4': W,
  'v,2,0': W, 'h,2,0': W, 'h,3,0': W, 'h,4,0': { t: 'C', v: 100 }, 'h,5,0': W, 'h,6,0': W, 'h,7,0': W, 'v,8,0': W, 'v,8,1': W, 'v,8,2': W, 'v,8,3': W, 'v,8,4': W, 'h,7,5': W,
  'v,6,5': W, 'h,5,6': W, 'h,4,6': W, 'h,3,6': { t: 'C', v: 100 }, 'h,2,6': W, 'h,1,6': W, 'h,0,6': W, 'v,0,1': W, 'v,0,2': W, 'v,0,3': W, 'v,0,4': W, 'v,0,5': W, 'h,0,1': W } };
let id = 0; for (const n in P) for (const k in P[n].items) P[n].items[k] = Object.assign({ id: 'p' + (++id) }, P[n].items[k]);
if (process.argv[2] === 'json') { console.log(JSON.stringify({ items: P[process.argv[3]].items, n: 400, size: P[process.argv[3]].size })); process.exit(0); }

const ok = (c, m) => { console.log((c ? 'ok   ' : 'NO   ') + m); if (!c) bad++; };
const load = (n) => { const B = Bn.create(); B.items = JSON.parse(JSON.stringify(P[n].items)); Bn.prepare(B); return B; };
const run = (B, s, f) => { for (let i = 0; i < s * 240; i++) { Bn.step(B, 1 / 240); if (f) f(i / 240); } return B; };
const set = (B, k, o) => { Object.assign(B.items[k], o); Bn.prepare(B); };
const I = (B, k, sub = '') => Math.abs((B.st[B.items[k].id + sub] || {}).i || 0) * 1000, V = (B, k) => ((B.st[B.items[k].id] || {}).v || 0);
let B, r = [];
for (const [a, b] of [[1, 1], [1, 2], [2, 2], [2, 1]]) { B = load('scale'); set(B, 'h,1,1', { pos: a }); set(B, 'h,1,3', { pos: b }); run(B, 0.3); r.push(I(B, 'v,4,2') > 50 ? 'accesa' : 'spenta'); }
ok(r.join() === 'accesa,spenta,accesa,spenta', 'luce delle scale: ' + r.join(', '));
B = run(load('buio'), 0.4); const d = I(B, 'v,3,0'); set(B, 'v,2,2', { dark: false }); run(B, 0.4); ok(d > 45 && I(B, 'v,3,0') < 1, `luce col buio: al buio ${d.toFixed(0)} mA, alla luce ${I(B, 'v,3,0').toFixed(1)} mA`);
B = run(load('caldo'), 0.4); const h = V(B, 'v,3,0'); set(B, 'v,1,1', { hot: false }); run(B, 0.4); ok(h > 5 && V(B, 'v,3,0') < 1, `allarme caldo: da caldo ${h.toFixed(1)} V sul cicalino, da freddo ${V(B, 'v,3,0').toFixed(2)} V`);
B = run(load('filo'), 0.4); const f0 = V(B, 'v,3,0'); set(B, 'v,2,2', { on: false }); run(B, 0.4); ok(f0 < 0.5 && V(B, 'v,3,0') > 5, `allarme a filo: intero ${f0.toFixed(2)} V, interrotto ${V(B, 'v,3,0').toFixed(1)} V`);
B = run(load('marcia'), 0.4); const m0 = I(B, 'v,1,2'); set(B, 'v,2,1', { on: true }); run(B, 0.3); set(B, 'v,2,1', { on: false }); run(B, 1); const m1 = I(B, 'v,1,2'); set(B, 'h,1,0', { on: false }); run(B, 0.3); set(B, 'h,1,0', { on: true }); run(B, 0.5);
ok(m0 < 0.1 && m1 > 45 && I(B, 'v,1,2') < 0.1, `marcia e arresto: prima ${m0.toFixed(0)}, dopo aver lasciato il pulsante ${m1.toFixed(0)}, dopo l'arresto ${I(B, 'v,1,2').toFixed(0)} mA`);
B = load('lampeggia'); run(B, 1); let up = 0, was = null, lo = 99, hi = 0; run(B, 6, () => { const p = I(B, 'h,1,1'); lo = Math.min(lo, p); hi = Math.max(hi, p); const s = p > 30; if (was === false && s) up++; was = s; });
ok(up >= 4 && up <= 18 && hi > 50 && lo < 15 && !B.warn.short, `lampeggiatore: ${up} lampi in 6 secondi, da ${lo.toFixed(0)} a ${hi.toFixed(0)} mA`);
B = run(load('tempo'), 0.3); const t0 = I(B, 'v,3,0'); set(B, 'v,1,0', { on: true }); run(B, 0.4); set(B, 'v,1,0', { on: false }); let off = null, half = null; const full = I(B, 'v,3,0'); run(B, 60, (t) => { const x = I(B, 'v,3,0'); if (half === null && x < full / 2) half = t; if (off === null && x < 1.5) off = t; }); ok(t0 < 0.1 && full > 10 && half > 10 && off < 50, `luce a tempo: ${full.toFixed(0)} mA, scende a metà dopo ${half && half.toFixed(0)} secondi, spenta dopo ${off && off.toFixed(0)}`);
B = run(load('ponte'), 3); lo = 99; hi = 0; run(B, 3, () => { const p = I(B, 'v,4,1'); lo = Math.min(lo, p); hi = Math.max(hi, p); }); const c1 = [lo, hi]; delete B.items['v,0,0']; Bn.prepare(B); run(B, 1); lo = 99; hi = 0; run(B, 3, () => { const p = I(B, 'v,4,1'); lo = Math.min(lo, p); hi = Math.max(hi, p); });
ok(c1[0] > 4 && lo < 0.1 && hi > 5, `ponte di diodi: col condensatore ${c1.map((x) => x.toFixed(1)).join('–')} mA, senza ${lo.toFixed(1)}–${hi.toFixed(1)} mA`);
B = run(load('solare'), 12); const s0 = I(B, 'v,3,1'); set(B, 'v,1,1', { sun: 2 }); off = null; run(B, 40, (t) => { if (off === null && I(B, 'v,3,1') < 0.6) off = t; }); ok(s0 > 1.5 && off > 2, `lampada solare: al sole ${s0.toFixed(1)} mA, al buio resta accesa ${off && off.toFixed(1)} secondi`);
r = []; for (const [a, b] of [[1, 2], [2, 1], [1, 1], [2, 2]]) { B = load('inverti'); set(B, 'v,1,0', { pos: a }); set(B, 'v,3,0', { pos: b }); run(B, 0.3); const v = V(B, 'h,1,1'); r.push(v > 5 ? 'avanti' : v < -5 ? 'indietro' : 'fermo'); if (B.warn.short) r.push('CORTO'); }
ok(new Set(r.slice(0, 2)).size === 2 && !r.slice(0, 2).includes('fermo') && r[2] === 'fermo' && r[3] === 'fermo' && r.length === 4, 'motorino con due deviatori: ' + r.join(', '));
const turns = (B, sec) => { let a = null, n = 0; run(B, sec, () => { const x = I(B, 'v,1,2') > 3, y = I(B, 'v,7,3') > 3, q = x && !y ? 1 : y && !x ? 2 : 0; if (q && q !== a) { n++; a = q; } }); return n; };
B = load('turno'); run(B, 1); const n1 = turns(B, 10);
B = load('turno'); const led = B.items['v,1,2']; delete B.items['v,1,2']; Bn.prepare(B); run(B, 2); B.items['v,1,2'] = led; Bn.prepare(B); run(B, 2); const stuck = turns(B, 5);      // montando per ultimo un LED può restare bloccato, tutti e due accesi
const wire = B.items['v,2,2']; delete B.items['v,2,2']; Bn.prepare(B); run(B, 1.5); B.items['v,2,2'] = wire;      // il filo che porta alla resistenza da 10 kΩ
 Bn.prepare(B); run(B, 1); const n2 = turns(B, 10);
ok(n1 >= 14 && n1 <= 19 && stuck === 0 && n2 >= 14, `due LED a turno: ${n1} scambi in 10 secondi; bloccato (${stuck} scambi), tolto e rimesso il filo della resistenza da 10 kΩ riparte (${n2})`);
console.log(bad ? 'PROBLEMI ' + bad : 'tutto bene'); process.exit(bad ? 1 : 0);
