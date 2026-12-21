/* Modello fisico (unità SI): magnete che cade in un tubo con avvolgimenti di rame
   oppure dentro un tubo di rame pieno. Flusso concatenato calcolato per reciprocità
   dal campo della bobina sull'asse; correnti quasi statiche (induttanza trascurata). */
const SimCore = (() => {
  'use strict';
  const MU0 = 4e-7 * Math.PI;
  const RHO_CU = 1.72e-8;      // resistività del rame a 20 °C [Ω·m]
  const DENS_CU = 8960;        // densità del rame [kg/m³]
  const DENS_MAG = 7500;       // densità NdFeB [kg/m³]
  const G = 9.81;
  const GRADES = { N35: 1.19, N42: 1.30, N52: 1.45 };   // induzione residua Br [T]
  const LED = { vonA: 1.8, vonB: 2.0, ron: 15 };          // LED rosso (A) e verde (B), lineari a tratti
  const VD = 0.3;              // caduta di un diodo Schottky del ponte [V]
  const ENAMEL = 1.08;         // passo del filo smaltato / diametro del rame
  const WALL = 0.001;          // parete del tubo di plastica [m]
  const PAD = 0.05;            // distanza tra fondo del tubo e tappetino [m]
  const MARGIN = 0.02;         // tubo libero sopra e sotto l'avvolgimento [m]
  const GAP = 0.002;           // spazio tra sezioni [m]

  const DEFAULTS = {
    shape: 'sfera', magD: 12, magL: 20, grade: 'N52', tilt: 0, drop: 10,
    system: 'bobine', tubeL: 30, tubeID: 13, sections: 8, conn: 'indip',
    wire: 0.15, layers: 12, pipeWall: 1.5, load: 'led', rLoad: 100, cap: 470
  };

  // nuclei analitici per uno strato di raggio a (a2 = a²)
  const g = (u, a2) => u / Math.sqrt(u * u + a2);
  const g1 = (u, a2) => { const q = u * u + a2; return a2 / (q * Math.sqrt(q)); };
  const g2 = (u, a2) => { const q = u * u + a2; return -3 * a2 * u / (q * q * Math.sqrt(q)); };
  const g3 = (u, a2) => { const q = u * u + a2; return -3 * a2 * (a2 - 4 * u * u) / (q * q * q * Math.sqrt(q)); };

  function build(p) {
    const sphere = p.shape === 'sfera';
    const pipe = p.system === 'tubo';
    const Br = GRADES[p.grade] || 1.3;
    const R = p.magD / 2000;
    const L = sphere ? 2 * R : p.magL / 1000;
    const vol = sphere ? (4 / 3) * Math.PI * R ** 3 : Math.PI * R * R * L;
    const mass = DENS_MAG * vol;
    const mom = (Br / MU0) * vol;
    const tiltDeg = sphere && !pipe ? p.tilt : 0;
    const c0 = Math.cos(tiltDeg * Math.PI / 180), cosT = Math.abs(c0) < 1e-9 ? 0 : c0;
    const tubeL = p.tubeL / 100;
    const rIn = Math.max(p.tubeID / 2000, R + 0.00025);
    const hMag = sphere ? R : L / 2;
    const z0 = -p.drop / 100 - hMag;
    const zEnd = tubeL + PAD - hMag;
    const dz = 0.00025, zLo = Math.min(z0, p.zMin !== undefined ? p.zMin : z0) - 0.002;
    const nz = Math.ceil((zEnd + 0.002 - zLo) / dz) + 1;
    const m = { p, sphere, pipe, Br, R, L, vol, mass, mom, cosT, tiltDeg, tubeL, rIn, hMag, z0, zEnd,
      grid: { zLo, dz, nz }, PAD, MARGIN, WALL };
    if (pipe) buildPipe(m); else buildCoils(m);
    return m;
  }

  function buildCoils(m) {
    const p = m.p;
    const dw = p.wire / 1000, pitch = dw * ENAMEL;
    const aIn = m.rIn + WALL, layers = Math.max(1, Math.round(p.layers));
    const aOut = aIn + layers * pitch;
    const W = m.tubeL - 2 * MARGIN;
    const K = Math.max(1, Math.round(p.sections));
    const gap = K > 1 ? GAP : 0;
    const ls = (W - (K - 1) * gap) / K;
    const tpl = Math.max(1, Math.floor(ls / pitch));
    const n = tpl / ls;
    const radii = [];
    for (let j = 0; j < layers; j++) radii.push(aIn + (j + 0.5) * pitch);
    const sumA = radii.reduce((s, a) => s + a, 0);
    const wireSec = tpl * 2 * Math.PI * sumA;
    const Acu = Math.PI * dw * dw / 4;
    const Rsec = RHO_CU * wireSec / Acu;
    const Nsec = tpl * layers;
    const rMean = (aIn + aOut) / 2, depth = aOut - aIn;
    const wheeler = (N, len) => 31.6e-6 * N * N * rMean * rMean / (6 * rMean + 9 * len + 10 * depth);
    const Lsec = wheeler(Nsec, ls);
    const secs = [];
    for (let s = 0; s < K; s++) { const z1 = MARGIN + s * (ls + gap); secs.push({ z1, z2: z1 + ls }); }

    const { zLo, dz, nz } = m.grid;
    const h = m.L / 2, c8 = m.R * m.R / 8;
    const pref = (m.sphere ? m.mom : m.mom / m.L) * MU0 * n / 2 * m.cosT;
    const a2s = radii.map(a => a * a);
    const secTabs = secs.map(({ z1, z2 }) => {
      const tab = new Float64Array(nz);
      for (let i = 0; i < nz; i++) {
        const z = zLo + i * dz;
        let s = 0;
        for (const a2 of a2s) {
          if (m.sphere) s += g1(z - z1, a2) - g1(z - z2, a2);
          else s += (g(z + h - z1, a2) - g(z - h - z1, a2)) - (g(z + h - z2, a2) - g(z - h - z2, a2))
            - c8 * ((g2(z + h - z1, a2) - g2(z + h - z2, a2)) - (g2(z - h - z1, a2) - g2(z - h - z2, a2)));
        }
        tab[i] = s * pref;
      }
      return tab;
    });

    const conn = p.conn;
    const signs = secs.map((_, i) => (conn === 'alterna' && i % 2 ? -1 : 1));
    let circuits;
    if (conn === 'indip' || K === 1) {
      circuits = secs.map((_, i) => ({ secs: [i], R: Rsec, L: Lsec }));
    } else {
      circuits = [{ secs: secs.map((_, i) => i), R: Rsec * K, L: conn === 'alterna' ? Lsec * K : wheeler(Nsec * K, W) }];
    }
    for (const c of circuits) {
      c.lp = new Float64Array(nz);
      for (const i of c.secs) { const t = secTabs[i], sg = signs[i]; for (let j = 0; j < nz; j++) c.lp[j] += sg * t[j]; }
    }
    const secCircuit = new Int32Array(K);
    circuits.forEach((c, ci) => c.secs.forEach(i => { secCircuit[i] = ci; }));
    m.coil = { aIn, aOut, pitch, layers, tpl, Nsec, Rsec, Lsec, wireSec, wireTot: wireSec * K,
      massCu: DENS_CU * Acu * wireSec * K, ls, gap, K, secs, secTabs, signs, circuits, secCircuit, conn, W, Lser: wheeler(Nsec * K, W) };
  }

  // derivata del flusso concatenato con un anello del tubo (u = z magnete − z anello)
  function ringLp(m, u, a) {
    const a2 = a * a;
    if (m.sphere) return m.mom * MU0 / 2 * g2(u, a2);
    const h = m.L / 2;
    return (m.mom / m.L) * MU0 / 2 * ((g1(u + h, a2) - g1(u - h, a2)) - m.R * m.R / 8 * (g3(u + h, a2) - g3(u - h, a2)));
  }

  function buildPipe(m) {
    const t = m.p.pipeWall / 1000, shells = 3;
    const nr = Math.max(1, Math.round(m.tubeL / 0.001));
    const dzr = m.tubeL / nr;
    const radii = [], Rk = [];
    for (let j = 0; j < shells; j++) {
      const a = m.rIn + (j + 0.5) * t / shells;
      radii.push(a);
      Rk.push(RHO_CU * 2 * Math.PI * a / ((t / shells) * dzr));
    }
    const dzg = 0.0005, zLo = m.grid.zLo;
    const nzg = Math.ceil((m.zEnd + 0.002 - zLo) / dzg) + 1;
    const C = new Float64Array(nzg);
    const win = 10 * (m.rIn + t) + m.hMag;
    for (let i = 0; i < nzg; i++) {
      const z = zLo + i * dzg;
      const kLo = Math.max(0, Math.floor((z - win) / dzr)), kHi = Math.min(nr - 1, Math.ceil((z + win) / dzr));
      let s = 0;
      for (let k = kLo; k <= kHi; k++) {
        const u = z - (k + 0.5) * dzr;
        for (let j = 0; j < shells; j++) { const lp = ringLp(m, u, radii[j]); s += lp * lp / Rk[j]; }
      }
      C[i] = s;
    }
    m.pipeData = { t, shells, dzr, nr, radii, Rk, C, dzg, zLo, nzg,
      massCu: DENS_CU * Math.PI * ((m.rIn + t) ** 2 - m.rIn ** 2) * m.tubeL };
  }

  // correnti negli anelli vicini al magnete (per il disegno)
  function ringCurrents(m, z, v, out) {
    const pd = m.pipeData;
    const span = out.length;
    const k0 = Math.round(z / pd.dzr) - (span >> 1);
    const jm = 1, a = pd.radii[jm];
    for (let i = 0; i < span; i++) {
      const k = k0 + i;
      if (k < 0 || k >= pd.nr) { out[i] = { zk: (k + 0.5) * pd.dzr, I: 0, valid: false }; continue; }
      const zk = (k + 0.5) * pd.dzr;
      let I = 0;
      for (let j = 0; j < pd.shells; j++) I += -ringLp(m, z - zk, pd.radii[j]) * v / pd.Rk[j];
      out[i] = { zk, I, valid: true, a };
    }
    return out;
  }

  function simulate(m) {
    const p = m.p, mass = m.mass;
    const coil = m.coil, pd = m.pipeData;
    const circuits = coil ? coil.circuits : [];
    const nc = circuits.length, ns = coil ? coil.K : 0;
    const load = pd ? 'none' : p.load;
    const RL = p.rLoad, Cap = p.cap * 1e-6;
    const { zLo, dz, nz } = m.grid;
    const lp = new Float64Array(nc), e = new Float64Array(nc), I = new Float64Array(nc);
    const Rc = circuits.map(c => c.R);
    const aRef = coil ? coil.aIn : m.rIn;
    let t = 0, z = m.z0, v = 0, Vc = 0, Dprev = 0;
    let Eheat = 0, Euse = 0;
    const R = { t: [], z: [], v: [], Vc: [], Puse: [], Pheat: [], Ekin: [], Eheat: [], Euse: [], Epot: [],
      e: circuits.map(() => []), I: circuits.map(() => []), es: Array.from({ length: ns }, () => []) };
    const st = { peakE: 0, peakI: 0, peakP: 0, peakVc: 0, peakEs: 0, tIn: null, tOut: null, vOut: null,
      ledA: 0, ledB: 0, peakIA: 0, peakIB: 0 };
    let recMin = 1e-4, nextRec = 0;
    const CAP = 20000;
    let Puse = 0, Pheat = 0;

    const record = () => {
      R.t.push(t); R.z.push(z); R.v.push(v); R.Vc.push(Vc); R.Puse.push(Puse); R.Pheat.push(Pheat);
      R.Ekin.push(0.5 * mass * v * v); R.Eheat.push(Eheat); R.Euse.push(Euse); R.Epot.push(mass * G * (z - m.z0));
      for (let c = 0; c < nc; c++) { R.e[c].push(e[c]); R.I[c].push(I[c]); }
      if (ns) {
        let fi = (z - zLo) / dz; fi = fi < 0 ? 0 : fi > nz - 2 ? nz - 2 : fi;
        const i0 = fi | 0, fr = fi - i0;
        for (let s = 0; s < ns; s++) { const tb = coil.secTabs[s]; R.es[s].push(-(tb[i0] + (tb[i0 + 1] - tb[i0]) * fr) * v * coil.signs[s]); }
      }
    };
    const decimate = () => {
      const keep = (a) => a.filter((_, i) => i % 2 === 0);
      for (const k of ['t', 'z', 'v', 'Vc', 'Puse', 'Pheat', 'Ekin', 'Eheat', 'Euse', 'Epot']) R[k] = keep(R[k]);
      R.e = R.e.map(keep); R.I = R.I.map(keep); R.es = R.es.map(keep);
      recMin *= 2;
    };

    let steps = 0;
    while (z < m.zEnd && t < 90) {
      let dt = 0.01 * aRef / Math.max(Math.abs(v), 0.05);
      if (dt > 5e-4) dt = 5e-4;
      if (Dprev > 0) dt = Math.min(dt, 0.25 * mass / Dprev);
      if (dt < 2e-6) dt = 2e-6;

      let fi = (z - zLo) / dz; fi = fi < 0 ? 0 : fi > nz - 2 ? nz - 2 : fi;
      const i0 = fi | 0, fr = fi - i0;
      let F = 0, D = 0, VcNew = Vc, dEuse = 0;
      Puse = 0; Pheat = 0;
      for (let c = 0; c < nc; c++) { const tb = circuits[c].lp; lp[c] = tb[i0] + (tb[i0 + 1] - tb[i0]) * fr; e[c] = -lp[c] * v; }

      if (load === 'open') {
        for (let c = 0; c < nc; c++) I[c] = 0;
      } else if (load === 'short' || load === 'res') {
        const Rx = load === 'res' ? RL : 0;
        for (let c = 0; c < nc; c++) {
          const Rt = Rc[c] + Rx, ic = e[c] / Rt;
          I[c] = ic; D += lp[c] * lp[c] / Rt;
          Pheat += ic * ic * Rc[c]; Puse += ic * ic * Rx;
        }
      } else if (load === 'led') {
        for (let c = 0; c < nc; c++) {
          const Rt = Rc[c] + LED.ron;
          let ic = 0, vl = 0;
          if (e[c] > LED.vonA) { ic = (e[c] - LED.vonA) / Rt; vl = LED.vonA + ic * LED.ron; }
          else if (e[c] < -LED.vonB) { ic = (e[c] + LED.vonB) / Rt; vl = -LED.vonB + ic * LED.ron; }
          if (ic !== 0) D += lp[c] * lp[c] / Rt;
          I[c] = ic; Pheat += ic * ic * Rc[c]; Puse += ic * vl;
          if (ic > 0) { st.ledA += dt; if (ic > st.peakIA) st.peakIA = ic; }
          if (ic < 0) { st.ledB += dt; if (-ic > st.peakIB) st.peakIB = -ic; }
        }
      } else if (load === 'ponte') {
        const act = [];
        for (let c = 0; c < nc; c++) if (Math.abs(e[c]) - 2 * VD > Vc) act.push(c);
        let list = act, Vn = Vc;
        for (let it = 0; it <= nc; it++) {
          let A = 0, B = 0;
          for (const c of list) { A += (Math.abs(e[c]) - 2 * VD) / Rc[c]; B += 1 / Rc[c]; }
          Vn = (Vc + dt / Cap * A) / (1 + dt / Cap * B);
          const nl = list.filter(c => Math.abs(e[c]) - 2 * VD > Vn);
          if (nl.length === list.length) break;
          list = nl;
        }
        let Itot = 0;
        for (let c = 0; c < nc; c++) {
          const ex = Math.abs(e[c]) - 2 * VD - Vn;
          const ic = ex > 0 ? Math.sign(e[c]) * ex / Rc[c] : 0;
          I[c] = ic;
          if (ic !== 0) { D += lp[c] * lp[c] / Rc[c]; Itot += Math.abs(ic); }
          Pheat += ic * ic * Rc[c] + Math.abs(ic) * 2 * VD;
        }
        VcNew = Vn;
        dEuse = 0.5 * Cap * (Vn * Vn - Vc * Vc);
        Puse = Vn * Itot;
      }
      for (let c = 0; c < nc; c++) F += I[c] * lp[c];
      if (pd) {
        let fj = (z - pd.zLo) / pd.dzg; fj = fj < 0 ? 0 : fj > pd.nzg - 2 ? pd.nzg - 2 : fj;
        const j0 = fj | 0, Cp = pd.C[j0] + (pd.C[j0 + 1] - pd.C[j0]) * (fj - j0);
        F -= Cp * v; D += Cp; Pheat += Cp * v * v;
      }

      // statistiche sul passo
      for (let c = 0; c < nc; c++) {
        const ae = Math.abs(e[c]), ai = Math.abs(I[c]);
        if (ae > st.peakE) st.peakE = ae;
        if (ai > st.peakI) st.peakI = ai;
      }
      if (Puse > st.peakP) st.peakP = Puse;

      if (t >= nextRec) { record(); nextRec = t + recMin; if (R.t.length >= CAP) decimate(); }

      const acc = G + F / mass;
      const vNew = v + dt * acc / (1 + D * dt / mass);
      const zNew = z + dt * vNew;
      Eheat += Pheat * dt;
      Euse += load === 'ponte' ? dEuse : Puse * dt;
      if (st.tIn === null && z < 0 && zNew >= 0) st.tIn = t + dt * (0 - z) / (zNew - z);
      if (st.tOut === null && z < m.tubeL && zNew >= m.tubeL) {
        const f = (m.tubeL - z) / (zNew - z);
        st.tOut = t + dt * f; st.vOut = v + (vNew - v) * f;
      }
      t += dt; z = zNew; v = vNew; Vc = VcNew; Dprev = D;
      if (Vc > st.peakVc) st.peakVc = Vc;
      steps++;
    }
    const zFinal = z;
    if (z > m.zEnd) z = m.zEnd;
    for (let c = 0; c < nc; c++) { e[c] = 0; I[c] = 0; }
    Puse = 0; Pheat = 0;
    record();

    const vEnd = v;
    const Epot = mass * G * (m.zEnd - m.z0);
    const Ekin = 0.5 * mass * vEnd * vEnd;
    const ffIn = Math.sqrt(2 * (0 - m.z0) / G), ffOut = Math.sqrt(2 * (m.tubeL - m.z0) / G);
    const sum = {
      steps, tEnd: t, vEnd, Epot, Ekin, Eheat, Euse, Vc,
      Ecap: load === 'ponte' ? 0.5 * Cap * Vc * Vc : 0,
      err: (Epot - Ekin - Eheat - Euse) / Epot,
      eff: Euse / Epot,
      tTube: st.tIn !== null && st.tOut !== null ? st.tOut - st.tIn : null,
      tTubeFF: ffOut - ffIn,
      vOut: st.vOut, vOutFF: Math.sqrt(2 * G * (m.tubeL - m.z0)),
      tLandFF: Math.sqrt(2 * (m.zEnd - m.z0) / G),
      timedOut: zFinal < m.zEnd - 1e-9,
      ...st
    };
    for (const k of ['t', 'z', 'v', 'Vc', 'Puse', 'Pheat', 'Ekin', 'Eheat', 'Euse', 'Epot']) R[k] = Float64Array.from(R[k]);
    R.e = R.e.map(a => Float64Array.from(a)); R.I = R.I.map(a => Float64Array.from(a)); R.es = R.es.map(a => Float64Array.from(a));
    // f.e.m. per sezione: picco
    for (const a of R.es) for (const x of a) if (Math.abs(x) > sum.peakEs) sum.peakEs = Math.abs(x);
    return { rec: R, sum, load, nc, ns };
  }

  return { MU0, G, GRADES, LED, VD, DEFAULTS, PAD, MARGIN, WALL, build, simulate, ringCurrents, ringLp };
})();
if (typeof module !== 'undefined') module.exports = SimCore;
