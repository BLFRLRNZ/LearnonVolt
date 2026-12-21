const S = require('./core.js'), En = require('./engine.js');
const base = { ...S.DEFAULTS, zMin: -0.6 };
let idc = 1;
const el = (t, v, extra = {}) => ({ id: 'e' + (idc++), t, v, dir: 1, col: 'rosso', kind: 'silicio', on: true, rs: 0, ...extra });
function runE(p, cir, opts = {}) {
  const m = S.build({ ...base, ...p });
  const E = En.create(m, cir, opts);
  En.drop(E, m.z0);
  const t0 = Date.now(); let steps = 0;
  while (E.t < (opts.tmax || 20)) {
    steps += En.advance(E, 0.002);
    if (!opts.bounce && E.z >= E.zEnd - 1e-9 && E.v === 0) break;
    if (opts.stopCaught && E.st.restT > 0.5) break;
  }
  const ms = Date.now() - t0;
  const bal = En.balance(E);
  const inT = bal.inputs.grav + bal.inputs.mano + bal.inputs.accumuli, outT = Object.values(bal.outs).reduce((a, b) => a + b, 0);
  return { E, m, ms, steps, bal, err: (inT - outT) / Math.max(1e-12, inT) };
}
const f = (x, d = 3) => x === null || x === undefined ? '—' : Number(x).toPrecision(d);
function cmp(name, p, coreLoad, cir) {
  const m = S.build({ ...base, ...p, ...coreLoad }); const r = S.simulate(m);
  const e = runE(p, cir);
  const d = e.E.st.drop || {};
  const bo = e.bal.outs;
  console.log(`\n== ${name}`);
  console.log(`  core:   tTubo ${f(r.sum.tTube)} s  vOut ${f(r.sum.vOut)}  utile ${f(r.sum.Euse * 1e3)} mJ  calore ${f(r.sum.Eheat * 1e3)}  picco fem ${f(r.sum.peakE)} V  picco I ${f(r.sum.peakI * 1e3)} mA  Vc ${f(r.sum.Vc)}`);
  console.log(`  motore: tTubo ${f(d.tTube)} s  vOut ${f(d.vOut)}  filo ${f(bo.filo * 1e3)} calore ${f(bo.calore * 1e3)} luce ${f(bo.luce * 1e3)} accumulata ${f(bo.accumulata * 1e3)} mJ  picco fem ${f(e.E.st.peakE)} V  picco I ${f(e.E.st.peakI * 1e3)} mA  Vout ${f(e.E.outs[0] && e.E.outs[0].V)}  [${e.ms} ms, ${e.steps} passi, bilancio ${(e.err * 100).toFixed(2)}%]`);
  return e;
}
cmp('8 indip, R 300 Ω', { conn: 'indip' }, { load: 'res', rLoad: 300 }, { conn: 'indip', rect: 'none', series: [], shunt: [el('R', 300)] });
cmp('8 sezioni, ponte + C 470 µF (uscita comune)', { conn: 'indip' }, { load: 'ponte', cap: 470 }, { conn: 'parallelo', rect: 'ponte', series: [], shunt: [el('C', 470)] });
cmp('8 indip, 2 LED antiparalleli', { conn: 'indip' }, { load: 'led' }, { conn: 'indip', rect: 'none', series: [], shunt: [el('LED', 0, { col: 'rosso', dir: 1 }), el('LED', 0, { col: 'verde', dir: -1 })] });
cmp('serie in corto (interruttore)', { conn: 'serie' }, { load: 'short' }, { conn: 'serie', rect: 'none', series: [], shunt: [el('SW', 0, { on: true })] });
cmp('aperto + voltmetro', { conn: 'indip' }, { load: 'open' }, { conn: 'indip', rect: 'none', series: [], shunt: [el('V', 0)] });
// batteria senza diodo: cattura?
for (const [nm, cir] of [
  ['batteria 3,7 V diretta (indip)', { conn: 'indip', rect: 'none', series: [], shunt: [el('BAT', 3.7)] }],
  ['batteria 3,7 V con diodo in serie', { conn: 'indip', rect: 'none', series: [el('D', 0)], shunt: [el('BAT', 3.7)] }],
  ['batteria 3,7 V con ponte (uscita comune)', { conn: 'parallelo', rect: 'ponte', series: [], shunt: [el('BAT', 3.7)] }],
]) {
  const e = runE({}, cir, { stopCaught: true, tmax: 8 });
  const b = e.bal;
  console.log(`\n== ${nm}: t ${f(e.E.t)} s  z ${f(e.E.z * 100)} cm  v ${f(e.E.v)}  fermo ${f(e.E.st.restT)} s  drop ${e.E.st.drop ? f(e.E.st.drop.tTube) + ' s' : 'non uscito'}  accumuli→ ${f(b.inputs.accumuli * 1e3)} mJ  accumulata ${f(b.outs.accumulata * 1e3)}  filo ${f(b.outs.filo * 1e3)} mJ [bilancio ${(e.err * 100).toFixed(2)}%, ${e.ms} ms]`);
}
// componenti vari: nessun errore e bilancio
const mix = { conn: 'indip', rect: 'none', series: [el('L', 10), el('R', 47), el('C', 100), el('A', 0)], shunt: [el('LAMP', 47), el('LED', 0, { col: 'blu', rs: 100 }), el('V', 0)] };
let e = runE({}, mix); console.log(`\n== misto serie L,R,C,A + lampada, LED blu: luce ${f(e.bal.outs.luce * 1e3)} mJ calore ${f(e.bal.outs.calore * 1e3)} accumulata ${f(e.bal.outs.accumulata * 1e3)} bilancio ${(e.err * 100).toFixed(2)}% [${e.ms} ms]`);
const mix2 = { conn: 'parallelo', rect: 'none', series: [el('D', 0, { kind: 'schottky' })], shunt: [el('C', 470), el('R', 1000), el('A', 0)] };
e = runE({}, mix2); console.log(`== parallelo + diodo + C + R + amperometro (corto!): calore ${f(e.bal.outs.calore * 1e3)} filo ${f(e.bal.outs.filo * 1e3)} picco I ${f(e.E.st.peakI * 1e3)} mA bilancio ${(e.err * 100).toFixed(2)}%`);
const mix3 = { conn: 'serie', rect: 'none', series: [el('V', 0)], shunt: [el('LED', 0, { rs: 10 })] };
e = runE({}, mix3); console.log(`== voltmetro in serie: picco I ${f(e.E.st.peakI * 1e6)} µA, picco Vout ${f(e.E.st.peakV)} V`);
// prestazioni: 12 sezioni indipendenti, 1 s di tempo fisico con rimbalzi
e = runE({ sections: 12 }, { conn: 'indip', rect: 'ponte', series: [el('R', 10)], shunt: [el('C', 470), el('LED', 0, { rs: 100 })] }, { bounce: true, tmax: 1.5 });
console.log(`\n== 12 sezioni con rimbalzo, 1,5 s fisici: ${e.ms} ms di calcolo, ${e.steps} passi; bilancio ${(e.err * 100).toFixed(2)}%`);
