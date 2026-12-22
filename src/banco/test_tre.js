// Prove dei pezzi a tre piedini: deviatore e transistor NPN.
const Bn = require('./bench.js'); let bad = 0, n = 1;
const ok = (c, m) => { console.log((c ? 'ok   ' : 'NO   ') + m); if (!c) bad++; };
function run(items, secs = 0.4) { const B = Bn.create(); for (const [k, it] of items) B.items[k] = Object.assign({ id: 'q' + (n++) }, it); Bn.prepare(B); for (let i = 0; i < secs * 240; i++) Bn.step(B, 1 / 240); return B; }
const st = (B, k, sub = '') => B.st[B.items[k].id + sub];
// deviatore: comune al centro (2,1); pila tra (1,1) e (1,2); lampadina da L1 (1,1)… percorso: pila + su (2,2)? Costruzione:
// pila v,0,0 tra (0,0)- e (0,1)+ ; filo h,0,1 da (0,1) a (1,1) = L1 ; deviatore h,1,1 (L1=(1,1), COM=(2,1), L2=(3,1)) ; lampadina v,2,0 da COM (2,1) a (2,0) ; fili h,0,0 e h,1,0 chiudono su (0,0)
const dv = (pos) => run([['v,0,0', { t: 'BAT', v: 9, dir: 1 }], ['h,0,1', { t: 'W' }], ['h,1,1', { t: 'DV', pos }], ['h,2,1', { t: 'X2', of: 'h,1,1' }], ['v,2,0', { t: 'LAMP', v: 9 }], ['h,0,0', { t: 'W' }], ['h,1,0', { t: 'W' }]]);
let B = dv(1); ok(Math.abs(st(B, 'v,2,0').i) > 0.05, 'deviatore su 1: la lampadina è accesa (' + (Math.abs(st(B, 'v,2,0').i) * 1000).toFixed(0) + ' mA)');
B = dv(2); ok(Math.abs(st(B, 'v,2,0').i) < 1e-5, 'deviatore su 2: la lampadina è spenta');
// transistor: collettore (1,1), base (2,1), emettitore (3,1). Pila 9 V: + in alto. Carico (LED + 470) dal + al collettore; base dal + con 10 kΩ e un interruttore; emettitore al −.
const q = (on, rb = 10000, dir = 1) => run([['v,0,1', { t: 'BAT', v: 9, dir: -1 }],            // (0,1)+ , (0,2)-
  ['h,0,1', { t: 'R', v: 470 }],                                                                // dal + (0,1) al collettore (1,1)
  ['h,1,1', { t: 'Q', dir }], ['h,2,1', { t: 'X2', of: 'h,1,1' }],
  ['v,3,1', { t: 'W' }], ['h,2,2', { t: 'W' }], ['h,1,2', { t: 'W' }], ['h,0,2', { t: 'W' }],   // emettitore (3,1) giù a (3,2) e indietro al − (0,2)
  ['v,0,0', { t: 'W' }], ['h,0,0', { t: 'SW', on }], ['h,1,0', { t: 'R', v: rb }], ['v,2,0', { t: 'W' }]]);   // dal + su a (0,0), interruttore, resistenza di base, giù alla base (2,1)
B = q(false); ok(Math.abs(st(B, 'h,1,1', ':c').i) < 1e-5, 'transistor: senza corrente in base non conduce');
B = q(true); let ib = st(B, 'h,1,1').i, ic = st(B, 'h,1,1', ':c').i, vce = st(B, 'h,1,1', ':c').v;
ok(ib > 0.0007 && ib < 0.0009 && ic > 0.017 && ic < 0.0195 && vce < 0.25, `transistor acceso e saturo: base ${(ib * 1000).toFixed(2)} mA, collettore ${(ic * 1000).toFixed(1)} mA, Vce ${vce.toFixed(2)} V`);
B = q(true, 1000000); ib = st(B, 'h,1,1').i; ic = st(B, 'h,1,1', ':c').i; vce = st(B, 'h,1,1', ':c').v;
ok(Math.abs(ic / ib - Bn.BETA) < 3 && vce > 4, `zona attiva (base da 1 MΩ): Ic/Ib = ${(ic / ib).toFixed(1)}, Vce ${vce.toFixed(2)} V`);
B = q(true, 10000, -1); ok(Math.abs(st(B, 'h,1,1', ':c').i) < 2e-4, 'transistor girato: collettore ed emettitore scambiati, niente corrente utile (' + (st(B, 'h,1,1', ':c').i * 1000).toFixed(3) + ' mA)');
console.log('problemi', bad); process.exit(bad ? 1 : 0);
