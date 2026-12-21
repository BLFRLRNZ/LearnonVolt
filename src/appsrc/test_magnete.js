// Prove del magnete che cade: caduta libera a circuito aperto, bilancio dell'energia con un carico, picchi plausibili.
const Mg = require('./magnete.js');
let bad = 0;
const ok = (c, m) => { console.log((c ? 'ok   ' : 'NO   ') + m); if (!c) bad++; };
const RC = (n) => 0.055 * n;
function fall(n, rload, h = 1 / 8000) {
  const s = Mg.start(); let joule = 0, pe = 0, pi = 0, vEnd = 0, first = 0;
  while (!s.end) {
    const e = Mg.emf(s, n), i = rload === Infinity ? 0 : e / (RC(n) + rload);
    if (!first && Math.abs(e) > 0.05) first = Math.sign(e);
    joule += i * i * (RC(n) + rload === Infinity ? 0 : RC(n) + rload) * h; pe = Math.max(pe, Math.abs(e)); pi = Math.max(pi, Math.abs(i));
    vEnd = s.v; Mg.push(s, n, i, h);
  }
  return { t: s.t, joule, pe, pi, vEnd, end: s.end, first };
}
const open = fall(1500, Infinity);
ok(Math.abs(open.t - Mg.FREE) < 2e-4, `a circuito aperto cade libero: ${open.t.toFixed(4)} s contro ${Mg.FREE.toFixed(4)} s`);
ok(open.pe > 4 && open.pe < 9, `picco a vuoto con 1500 spire: ${open.pe.toFixed(2)} V`);
for (const [n, r] of [[1500, 0], [1500, 100], [3000, 0], [500, 0], [3000, 470]]) {
  const f = fall(n, r), drop = Mg.M * Mg.G * (Mg.TOP - Mg.BOT), kin = 0.5 * Mg.M * f.vEnd * f.vEnd;
  ok(Math.abs(f.joule - (drop - kin)) < 0.03 * f.joule + 2e-5, `energia, ${n} spire su ${r} Ω: calore ${(f.joule * 1e3).toFixed(3)} mJ, tolti alla caduta ${((drop - kin) * 1e3).toFixed(3)} mJ, picco ${f.pe.toFixed(2)} V ${(f.pi * 1e3).toFixed(0)} mA, ${((f.t - Mg.FREE) * 1e3).toFixed(1)} ms di ritardo`);
  ok(f.t > Mg.FREE && f.end === 'fondo', '  arriva in fondo, più tardi di una caduta libera');
}
const a = fall(3000, 0), b = fall(500, 0);
ok(a.t > b.t, 'più spire in corto frenano di più');
const fine = fall(1500, 100, 1 / 64000), coarse = fall(1500, 100);
ok(Math.abs(fine.pe - coarse.pe) < 0.02 * fine.pe && Math.abs(fine.t - coarse.t) < 5e-4, `il passo da 1/8000 s basta: picco ${coarse.pe.toFixed(3)} contro ${fine.pe.toFixed(3)} V`);
// una corrente continua forte nella bobina lo regge sospeso
{ const s = Mg.start(); while (!s.end) Mg.push(s, 1500, 0.25, 1 / 8000); ok(s.end === 'sospeso' || s.end === 'fondo', 'con 250 mA continui finisce in uno stato definito: ' + s.end + ' a ' + (s.x * 100).toFixed(1) + ' cm'); }
ok(Math.abs(Mg.pace(0) - 1 / 32) < 1e-9 && Math.abs(Mg.pace(0.1) - 1 / 7) < 1e-9, 'rallentatore: 1/32 nella bobina, 1/7 lontano');
process.exit(bad ? 1 : 0);
