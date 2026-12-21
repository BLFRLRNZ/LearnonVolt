const S = require('./core.js');
const base = { ...S.DEFAULTS };
const fmt = (x, d = 3) => (x === null || x === undefined) ? '—' : Number(x).toPrecision(d);
function run(name, over) {
  const p = { ...base, ...over };
  const t0 = Date.now();
  const m = S.build(p);
  const t1 = Date.now();
  const r = S.simulate(m);
  const t2 = Date.now();
  const s = r.sum;
  const c = m.coil;
  console.log(`\n== ${name}  [build ${t1 - t0} ms, sim ${t2 - t1} ms, steps ${s.steps}, rec ${r.rec.t.length}]`);
  console.log(`  magnete ${(m.mass * 1000).toFixed(1)} g, m=${fmt(m.mom)} A·m²`);
  if (c) console.log(`  bobina: K=${c.K}, spire/sez=${c.Nsec}, R/sez=${fmt(c.Rsec)} Ω, L/sez=${fmt(c.Lsec * 1e3)} mH, filo tot=${fmt(c.wireTot)} m, Cu ${fmt(c.massCu * 1000)} g, aIn=${fmt(c.aIn * 1000)} aOut=${fmt(c.aOut * 1000)} mm`);
  console.log(`  t tubo ${fmt(s.tTube)} s (libera ${fmt(s.tTubeFF)}), v uscita ${fmt(s.vOut)} (libera ${fmt(s.vOutFF)}), t fine ${fmt(s.tEnd)} (libera ${fmt(s.tLandFF)})`);
  console.log(`  picco fem ${fmt(s.peakE)} V, picco fem sezione ${fmt(s.peakEs)} V, picco I ${fmt(s.peakI * 1000)} mA, picco P ${fmt(s.peakP * 1000)} mW`);
  console.log(`  Epot ${fmt(s.Epot * 1000)} mJ = Ekin ${fmt(s.Ekin * 1000)} + calore ${fmt(s.Eheat * 1000)} + utile ${fmt(s.Euse * 1000)}  (err ${(s.err * 100).toFixed(2)} %) eff ${(s.eff * 100).toFixed(1)} %`);
  if (r.load === 'ponte') console.log(`  Vc ${fmt(s.Vc)} V, Ecap ${fmt(s.Ecap * 1000)} mJ`);
  if (r.load === 'led') console.log(`  LED rosso acceso ${fmt(s.ledA * 1000)} ms (picco ${fmt(s.peakIA * 1000)} mA), verde ${fmt(s.ledB * 1000)} ms (picco ${fmt(s.peakIB * 1000)} mA)`);
  return { m, r };
}

run('default (8 sez indip, LED)', {});
const a = run('bobina unica aperta K=8 serie', { conn: 'serie', load: 'open' });
// controlla che a metà la f.e.m. totale sia ~0
{
  const R = a.r.rec; let mid = 0, ends = 0;
  for (let i = 0; i < R.t.length; i++) {
    const z = R.z[i];
    const ae = Math.abs(R.e[0][i]);
    if (z > 0.08 && z < 0.22) mid = Math.max(mid, ae); else ends = Math.max(ends, ae);
  }
  console.log(`  -> |fem| max a metà ${fmt(mid)} V vs agli estremi ${fmt(ends)} V`);
}
run('bobina unica in corto K=8 serie', { conn: 'serie', load: 'short' });
run('bobina unica in corto K=1', { sections: 1, load: 'short' });
run('8 sezioni indip in corto', { load: 'short' });
run('8 sezioni serie verso alterno in corto', { conn: 'alterna', load: 'short' });
run('8 sezioni, ponte + 470uF', { load: 'ponte' });
run('8 sezioni, R adattata', { load: 'res', rLoad: 0 });
run('sfera di traverso 90°, 8 indip corto', { tilt: 90, load: 'short' });
run('tubo di rame 1.5 mm', { system: 'tubo' });
run('cilindro 10x20 N52 in tubo 11mm, 8 indip LED', { shape: 'cilindro', magD: 10, magL: 20, tubeID: 11 });
run('cilindro 10x20 tubo rame', { shape: 'cilindro', magD: 10, magL: 20, tubeID: 11, system: 'tubo' });

// confronto con la formula analitica del tubo sottile (dipolo puntiforme): k = 45/1024 µ0² m² σ t / a⁴
{
  const p = { ...base, system: 'tubo', magD: 4, tubeID: 20, pipeWall: 0.3, drop: 0, tubeL: 60 };
  const m = S.build(p); const r = S.simulate(m);
  const a = m.rIn + 0.00015, t = 0.0003, sigma = 1 / 1.72e-8;
  const k = 45 / 1024 * S.MU0 ** 2 * m.mom ** 2 * sigma * t / a ** 4;
  const vt = m.mass * S.G / k;
  // velocità a metà tubo
  const R = r.rec; let vmid = 0; for (let i = 0; i < R.t.length; i++) if (R.z[i] > 0.3) { vmid = R.v[i]; break; }
  console.log(`\n== verifica tubo sottile: v limite analitica ${fmt(vt * 100)} cm/s, simulata a metà ${fmt(vmid * 100)} cm/s`);
}
