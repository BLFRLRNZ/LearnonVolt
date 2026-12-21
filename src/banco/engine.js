/* Motore in tempo reale: magnete (caduta libera o trascinato) accoppiato a un circuito
   fatto da: bobine → eventuale ponte → componenti in serie → nodo d'uscita → componenti in parallelo.
   Modelli lineari a tratti, Eulero implicito, nodo d'uscita risolto con insieme attivo. */
const Engine = (() => {
  'use strict';
  const G = 9.81;
  const LEDV = { rosso: 1.8, verde: 2.1, blu: 2.9 };
  const DV = { silicio: 0.65, schottky: 0.3 };
  const RON_LED = 15, RON_D = 0.3, R_SW = 0.01, R_AM = 0.01, R_VM = 1e7, R_LIND = 1;
  const VD_BR = 0.3, RON_BR = 0.2, RINT_BAT = 0.5, LEAK = 1e-9, REST = 0.65;
  const vonOf = (el) => (el.t === 'LED' ? LEDV[el.col] || 1.8 : DV[el.kind] || 0.65);
  const rtOf = (el) => (el.t === 'LED' ? RON_LED + (el.rs || 0) : RON_D);

  // tipi di componente: dove possono stare e valori
  const TYPES = {
    R: { name: 'Resistenza', ser: true, sh: true, unit: 'Ω', min: 0.1, max: 1e5, def: 100, log: true },
    LED: { name: 'LED', ser: true, sh: true, def: 0 },
    D: { name: 'Diodo', ser: true, sh: true, def: 0 },
    C: { name: 'Condensatore', ser: true, sh: true, unit: 'µF', min: 1, max: 1e4, def: 470, log: true },
    L: { name: 'Induttore', ser: true, sh: false, unit: 'mH', min: 0.1, max: 1000, def: 10, log: true },
    SW: { name: 'Interruttore', ser: true, sh: true, def: 0 },
    LAMP: { name: 'Lampadina', ser: true, sh: true, unit: 'Ω', min: 2, max: 500, def: 47, log: true },
    BAT: { name: 'Batteria', ser: false, sh: true, unit: 'V', min: 1.2, max: 12, def: 3.7, log: false, step: 0.1 },
    A: { name: 'Amperometro', ser: true, sh: true, def: 0 },
    V: { name: 'Voltmetro', ser: true, sh: true, def: 0 }
  };

  function create(m, cir, opts = {}) {
    const coil = m.coil, pd = m.pipeData;
    const E = { m, cir, t: 0, z: m.z0, v: 0, mode: 'free', dragV: 0, F: 0, D: 0, bounce: !!opts.bounce,
      zMin: m.grid.zLo + 0.003, zEnd: m.zEnd, aRef: coil ? coil.aIn : m.rIn, K: coil ? coil.K : 0,
      bridge: cir.rect === 'ponte', br: [], outs: [], selSec: -1 };
    if (coil) {
      const K = coil.K, conn = cir.conn;
      if (K === 1 || conn === 'serie' || conn === 'alterna') {
        E.br = [{ secs: coil.secs.map((_, i) => i), sg: coil.secs.map((_, i) => (conn === 'alterna' && i % 2 ? -1 : 1)),
          R: coil.Rsec * K, L: K === 1 ? coil.Lsec : conn === 'alterna' ? coil.Lsec * K : coil.Lser }];
        E.outs = [{ br: [0] }];
      } else {
        E.br = coil.secs.map((_, i) => ({ secs: [i], sg: [1], R: coil.Rsec, L: coil.Lsec }));
        E.outs = conn === 'parallelo' ? [{ br: E.br.map((_, i) => i) }] : E.br.map((_, i) => ({ br: [i] }));
      }
    }
    E.multiOut = E.outs.length > 1;
    for (const b of E.br) Object.assign(b, { e: 0, lp: 0, Icoil: 0, Iout: 0, kind: 'lin', A: 0, Rt: 1, s: 1, vc: new Float64Array(cir.series.length) });
    for (const o of E.outs) Object.assign(o, { V: 0, vc: new Float64Array(cir.shunt.length), shI: new Float64Array(cir.shunt.length) });
    // registrazione per l'oscilloscopio (anello)
    const N = 24000;
    E.rec = { N, head: 0, n: 0, dt: 2.5e-4, next: 0, t: new Float64Array(N), v: new Float32Array(N), e: new Float32Array(N),
      V: new Float32Array(N), I: new Float32Array(N), F: new Float32Array(N), sec: new Int8Array(N) };
    resetEnergy(E);
    resetStats(E);
    return E;
  }

  // energia: contatori dall'ultimo azzeramento
  function storedEnergy(E) {
    let s = 0;
    const cir = E.cir;
    for (const b of E.br) cir.series.forEach((el, i) => { if (el.t === 'C') s += 0.5 * el.v * 1e-6 * b.vc[i] ** 2; if (el.t === 'L') s += 0.5 * el.v * 1e-3 * b.Iout ** 2; });
    for (const o of E.outs) cir.shunt.forEach((el, j) => { if (el.t === 'C') s += 0.5 * el.v * 1e-6 * o.vc[j] ** 2; });
    for (const b of E.br) s += 0.5 * b.L * b.Icoil ** 2;
    return s + E.en.bat;
  }
  function resetEnergy(E) {
    E.en = { grav: 0, mano: 0, filo: 0, calore: 0, luce: 0, bat: 0, urto: 0, el: {} };
    E.en.store0 = storedEnergy(E);
    E.en.kin0 = 0.5 * E.m.mass * E.v * E.v;
  }
  function resetStats(E) {
    E.st = { peakE: 0, peakV: 0, peakI: 0, led: {}, vcMax: {}, tIn: null, tOut: null, tRel: E.t, zRel: E.z, dragged: false, dragPeakV: 0, drop: null, restT: 0, restZ: null };
  }
  function discharge(E) {
    for (const b of E.br) { b.vc.fill(0); b.Icoil = 0; b.Iout = 0; }
    for (const o of E.outs) { o.vc.fill(0); o.V = 0; o.shI.fill(0); }
    resetEnergy(E);
  }
  // inizio di un lancio: dal punto di rilascio (z0) oppure da dove si trova, tenendo la velocità
  function drop(E, z0, keepV) {
    E.mode = 'free';
    if (z0 !== undefined && z0 !== null) E.z = z0;
    if (!keepV) E.v = 0;
    resetEnergy(E); resetStats(E);
    E.st.dropT0 = E.t; E.st.dropZ0 = E.z; E.st.dropV0 = E.v; E.st.isDrop = true; E.st.maxZ = E.z;
  }

  function assemble(E, b, dt) {
    const ser = E.cir.series;
    let R = b.R + b.L / dt;
    const eeff = b.e + (b.L / dt) * b.Icoil;
    let A, plus = false, minus = false, von = 0, blocked = false;
    b.s = 1;
    if (E.bridge) { b.s = eeff >= 0 ? 1 : -1; A = Math.abs(eeff) - 2 * VD_BR; R += 2 * RON_BR; plus = true; } else A = eeff;
    for (let i = 0; i < ser.length; i++) {
      const el = ser[i];
      switch (el.t) {
        case 'R': case 'LAMP': R += el.v; break;
        case 'A': R += R_AM; break;
        case 'V': R += R_VM; break;
        case 'SW': if (el.on) R += R_SW; else blocked = true; break;
        case 'C': { const C = el.v * 1e-6; R += dt / C; A -= b.vc[i]; break; }
        case 'L': { const L = el.v * 1e-3; R += L / dt + R_LIND; A += (L / dt) * b.Iout; break; }
        case 'D': case 'LED': R += el.t === 'LED' ? RON_LED : RON_D; von += vonOf(el); if (el.dir > 0) plus = true; else minus = true; break;
      }
    }
    b.Rt = R;
    if (blocked || (plus && minus)) { b.kind = 'x'; b.A = 0; return; }
    if (plus) { b.kind = '+'; b.A = A - von; } else if (minus) { b.kind = '-'; b.A = A + von; } else { b.kind = 'lin'; b.A = A; }
  }
  const ib = (b, V) => (b.kind === 'x' ? 0 : b.kind === 'lin' ? (b.A - V) / b.Rt : b.kind === '+' ? Math.max(0, (b.A - V) / b.Rt) : Math.min(0, (b.A - V) / b.Rt));
  function ish(el, V, dt, vc) {
    switch (el.t) {
      case 'R': case 'LAMP': return V / el.v;
      case 'C': return el.v * 1e-6 * (V - vc) / dt;
      case 'BAT': return (V - (el.dir || 1) * el.v) / RINT_BAT;
      case 'SW': return el.on ? V / R_SW : 0;
      case 'A': return V / R_AM;
      case 'V': return V / R_VM;
      case 'LED': case 'D': { const von = vonOf(el), rt = rtOf(el); return el.dir > 0 ? Math.max(0, (V - von) / rt) : Math.min(0, (V + von) / rt); }
      default: return 0;
    }
  }
  function solveNode(E, o, dt) {
    const sh = E.cir.shunt, brs = o.br.map((i) => E.br[i]);
    let V = o.V, prev = -1;
    for (let it = 0; it < 14; it++) {
      let num = 0, den = LEAK, key = 0, bit = 1;
      for (const b of brs) {
        if (b.kind === 'x') continue;
        const on = b.kind === 'lin' || (b.kind === '+' ? b.A - V > 0 : b.A - V < 0);
        if (on) { num += b.A / b.Rt; den += 1 / b.Rt; key += bit; }
        bit *= 2;
      }
      for (let j = 0; j < sh.length; j++) {
        const el = sh[j];
        switch (el.t) {
          case 'R': case 'LAMP': den += 1 / el.v; break;
          case 'C': { const g = el.v * 1e-6 / dt; den += g; num += g * o.vc[j]; break; }
          case 'BAT': den += 1 / RINT_BAT; num += (el.dir || 1) * el.v / RINT_BAT; break;
          case 'SW': if (el.on) den += 1 / R_SW; break;
          case 'A': den += 1 / R_AM; break;
          case 'V': den += 1 / R_VM; break;
          case 'LED': case 'D': { const von = vonOf(el), rt = rtOf(el); const on = el.dir > 0 ? V > von : V < -von; if (on) { den += 1 / rt; num += el.dir * von / rt; key += bit; } bit *= 2; break; }
        }
      }
      if (key === prev) return V;
      prev = key;
      V = num / den;
    }
    // rara oscillazione tra regioni: bisezione sulla funzione monotona
    const f = (x) => { let s = 0; for (const b of brs) s += ib(b, x); for (let j = 0; j < sh.length; j++) s -= ish(sh[j], x, dt, o.vc[j]) + LEAK * x; return s; };
    let hi = 1; for (const b of brs) hi += Math.abs(b.A); for (let j = 0; j < sh.length; j++) hi += Math.abs(sh[j].t === 'BAT' ? sh[j].v : 0) + Math.abs(o.vc[j]);
    let lo = -hi;
    for (let k = 0; k < 64; k++) { const mid = 0.5 * (lo + hi); if (f(mid) > 0) lo = mid; else hi = mid; }
    return 0.5 * (lo + hi);
  }

  function stepOnce(E, dt) {
    const m = E.m, cir = E.cir, coil = m.coil, pd = m.pipeData;
    const { zLo, dz, nz } = m.grid;
    let fi = (E.z - zLo) / dz; fi = fi < 0 ? 0 : fi > nz - 2 ? nz - 2 : fi;
    const i0 = fi | 0, fr = fi - i0;
    const v = E.v;
    let F = 0, D = 0;
    if (coil) {
      for (const b of E.br) {
        let lp = 0;
        for (let k = 0; k < b.secs.length; k++) { const tb = coil.secTabs[b.secs[k]]; lp += b.sg[k] * (tb[i0] + (tb[i0 + 1] - tb[i0]) * fr); }
        b.lp = lp; b.e = -lp * v;
        assemble(E, b, dt);
      }
      const en = E.en, ser = cir.series, sh = cir.shunt;
      for (const o of E.outs) {
        const V = solveNode(E, o, dt);
        o.V = V;
        for (const bi of o.br) {
          const b = E.br[bi];
          const I = ib(b, V);
          b.Iout = I; b.Icoil = E.bridge ? b.s * I : I;
          if (b.kind !== 'x' && (b.kind === 'lin' || I !== 0)) D += b.lp * b.lp / b.Rt;
          F += b.Icoil * b.lp;
          en.filo += b.Icoil * b.Icoil * b.R * dt;
          if (E.bridge) en.calore += Math.abs(I) * (2 * VD_BR + 2 * RON_BR * Math.abs(I)) * dt;
          const aI = Math.abs(I);
          for (let i = 0; i < ser.length; i++) {
            const el = ser[i];
            switch (el.t) {
              case 'R': en.calore += I * I * el.v * dt; addE(en, el, I * I * el.v * dt); break;
              case 'LAMP': en.luce += I * I * el.v * dt; addE(en, el, I * I * el.v * dt); break;
              case 'V': en.calore += I * I * R_VM * dt; break;
              case 'L': en.calore += I * I * R_LIND * dt; break;
              case 'C': b.vc[i] += I * dt / (el.v * 1e-6); break;
              case 'D': en.calore += aI * (vonOf(el) + RON_D * aI) * dt; break;
              case 'LED': { const w = aI * (vonOf(el) + RON_LED * aI) * dt; en.luce += w; addE(en, el, w); noteLed(E, el, aI); break; }
            }
          }
        }
        for (let j = 0; j < sh.length; j++) {
          const el = sh[j];
          const I = ish(el, V, dt, o.vc[j]);
          o.shI[j] = I;
          switch (el.t) {
            case 'R': en.calore += I * V * dt; addE(en, el, I * V * dt); break;
            case 'A': case 'V': case 'SW': en.calore += I * V * dt; break;
            case 'LAMP': en.luce += I * V * dt; addE(en, el, I * V * dt); break;
            case 'C': o.vc[j] = V; if (Math.abs(V) > (E.st.vcMax[el.id] || 0)) E.st.vcMax[el.id] = Math.abs(V); break;
            case 'BAT': { const w = (el.dir || 1) * el.v * I * dt; en.bat += w; addE(en, el, w); en.calore += I * I * RINT_BAT * dt; break; }
            case 'LED': { const aI = Math.abs(I), rt = rtOf(el), w = aI * (vonOf(el) + RON_LED * aI) * dt; en.luce += w; addE(en, el, w); en.calore += aI * aI * (rt - RON_LED) * dt; noteLed(E, el, aI); break; }
            case 'D': { const aI = Math.abs(I); en.calore += aI * (vonOf(el) + RON_D * aI) * dt; break; }
          }
        }
        if (Math.abs(V) > E.st.peakV) E.st.peakV = Math.abs(V);
      }
      for (const b of E.br) {
        if (Math.abs(b.e) > E.st.peakE) E.st.peakE = Math.abs(b.e);
        if (Math.abs(b.Icoil) > E.st.peakI) E.st.peakI = Math.abs(b.Icoil);
      }
      for (const el of ser) if (el.t === 'C') for (const b of E.br) if (Math.abs(b.vc[ser.indexOf(el)]) > (E.st.vcMax[el.id] || 0)) E.st.vcMax[el.id] = Math.abs(b.vc[ser.indexOf(el)]);
    }
    if (pd) {
      let fj = (E.z - pd.zLo) / pd.dzg; fj = fj < 0 ? 0 : fj > pd.nzg - 2 ? pd.nzg - 2 : fj;
      const j0 = fj | 0, Cp = pd.C[j0] + (pd.C[j0 + 1] - pd.C[j0]) * (fj - j0);
      F -= Cp * v; D += Cp; E.en.calore += Cp * v * v * dt;
    }
    E.F = F; E.D = D;
    const mass = m.mass, z0 = E.z;
    if (E.mode === 'hold') {
      E.v = 0;
    } else if (E.mode === 'drag') {
      let zn = E.z + E.dragV * dt;
      zn = Math.min(E.zEnd, Math.max(E.zMin, zn));
      E.en.mano += -(mass * G + F) * (zn - z0);
      E.z = zn; E.v = E.dragV;
    } else {
      const a = G + F / mass;
      let vn = v + dt * a / (1 + D * dt / mass);
      let zn = E.z + vn * dt;
      if (zn >= E.zEnd) { zn = E.zEnd; if (vn > 0) { const v2 = E.bounce && vn > 0.25 ? -REST * vn : 0; E.en.urto += 0.5 * mass * (vn * vn - v2 * v2); vn = v2; } }
      if (zn <= E.zMin) { zn = E.zMin; if (vn < 0) { E.en.urto += 0.5 * mass * vn * vn; vn = 0; } }
      E.z = zn; E.v = vn;
    }
    E.en.grav += mass * G * (E.z - z0);
    // attraversamento del tubo durante un lancio
    const st = E.st, L = m.tubeL;
    if (st.isDrop && E.mode === 'free') {
      if (st.tIn === null && z0 < 0 && E.z >= 0) st.tIn = E.t + dt * (0 - z0) / (E.z - z0 || 1);
      if (st.tIn !== null && st.tOut === null && z0 < L && E.z >= L) {
        st.tOut = E.t + dt * (L - z0) / (E.z - z0 || 1);
        const v0 = st.dropV0 || 0, tf = (zz) => (-v0 + Math.sqrt(Math.max(0, v0 * v0 + 2 * G * (zz - st.dropZ0)))) / G;
        st.drop = { tTube: st.tOut - st.tIn, tFree: tf(L) - tf(Math.max(0, st.dropZ0)), vOut: E.v, vFree: Math.sqrt(v0 * v0 + 2 * G * (L - st.dropZ0)) };
      }
    }
    if (st.isDrop && st.landT === undefined && E.z >= E.zEnd - 1e-9) st.landT = E.t;
    if (st.isDrop && E.z > (st.maxZ || -1)) st.maxZ = E.z;
    // fermo dentro l'avvolgimento (catturato)
    if (Math.abs(E.v) < 0.01 && E.mode === 'free' && E.z > 0.005 && E.z < L - 0.005) st.restT += dt; else st.restT = 0;
    E.t += dt;
    record(E);
  }
  function addE(en, el, w) { en.el[el.id] = (en.el[el.id] || 0) + w; }
  function noteLed(E, el, aI) { if (aI > (E.st.led[el.id] || 0)) E.st.led[el.id] = aI; }

  function selBranch(E) {
    if (E.br.length <= 1) return 0;
    if (E.selSec >= 0 && E.selSec < E.br.length) return E.selSec;
    const c = E.m.coil;
    let best = 0, bd = 1e9;
    c.secs.forEach((s, i) => { const d = Math.abs((s.z1 + s.z2) / 2 - E.z); if (d < bd) { bd = d; best = i; } });
    return best;
  }
  function record(E) {
    const r = E.rec;
    if (E.t < r.next) return;
    r.next = E.t + r.dt;
    const h = r.head;
    const bi = selBranch(E);
    const b = E.br[bi], o = b ? E.outs[E.multiOut ? bi : 0] : null;
    r.t[h] = E.t; r.v[h] = E.v; r.e[h] = b ? b.e : 0; r.V[h] = o ? o.V : 0; r.I[h] = b ? b.Icoil : 0; r.F[h] = E.F; r.sec[h] = bi;
    r.head = (h + 1) % r.N; if (r.n < r.N) r.n++;
  }

  function advance(E, dtPhys) {
    let left = dtPhys, n = 0;
    while (left > 1e-12 && n < 6000) {
      const vr = Math.abs(E.mode === 'drag' ? E.dragV : E.v);
      let dt = 0.03 * E.aRef / Math.max(vr, 0.03);
      if (dt > 5e-4) dt = 5e-4;
      if (dt < 1e-5) dt = 1e-5;
      if (dt > left) dt = left;
      stepOnce(E, dt);
      left -= dt; n++;
    }
    return n;
  }

  // bilancio energetico dall'ultimo azzeramento
  function balance(E) {
    const en = E.en;
    const kin = E.mode === 'drag' ? 0 : 0.5 * E.m.mass * E.v * E.v;
    const store = storedEnergy(E) - en.store0;
    const inputs = { grav: en.grav, mano: en.mano + en.kin0, accumuli: store < 0 ? -store : 0 };
    const outs = { moto: kin + en.urto, filo: en.filo, calore: en.calore, luce: en.luce, accumulata: store > 0 ? store : 0 };
    return { inputs, outs };
  }

  return { TYPES, LEDV, DV, RON_LED, create, advance, drop, discharge, resetEnergy, resetStats, balance, selBranch, vonOf, rtOf, storedEnergy, G };
})();
if (typeof module !== 'undefined') module.exports = Engine;
