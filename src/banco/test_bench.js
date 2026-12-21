const Bn = require('./bench.js');
let id = 1;
const it = (t, o = {}) => ({ id: 'b' + (id++), t, v: o.v ?? (Bn.TYPES[t].def || 0), dir: o.dir ?? 1, col: o.col || 'rosso', on: o.on ?? true, f: o.f ?? 1 });
function run(name, items, secs = 1, report) {
  const B = Bn.create();
  for (const [k, t, o] of items) B.items[k] = it(t, o);
  Bn.prepare(B);
  const t0 = Date.now();
  const n = Math.round(secs / 0.001);
  for (let k = 0; k < n; k++) Bn.step(B, 0.001);
  const by = (t) => Object.entries(B.items).filter(([, x]) => x.t === t).map(([k, x]) => ({ k, ...B.st[x.id], t: x.t }));
  console.log(`\n== ${name} (${Date.now() - t0} ms per ${secs} s, nodi ${B.net.n})`, B.warn.short ? 'CORTO' : '', B.warn.burnt ? 'BRUCIATO' : '');
  report(by, B);
}
const loop = (mid) => [['v,1,1', 'BAT', { v: 4.5, dir: -1 }], ['v,1,2', 'W'], ['h,1,1', 'W'], ['h,2,1', mid[0], mid[1]], ['h,3,1', 'W'], ['v,4,1', 'LAMP'], ['v,4,2', 'W'], ['h,1,3', 'W'], ['h,2,3', 'W'], ['h,3,3', 'W']];
run('batteria 4,5 V e lampadina 6 V', loop(['W']), 0.2, (by) => { const l = by('LAMP')[0]; console.log('  lampadina V', l.v.toFixed(3), 'I mA', (l.i * 1e3).toFixed(2), 'luminosità', (l.p / 0.5).toFixed(2)); });
const led = [['v,1,1', 'BAT', { v: 9, dir: -1 }], ['v,1,2', 'W'], ['h,1,1', 'W'], ['h,2,1', 'R', { v: 470 }], ['h,3,1', 'W'], ['v,4,1', 'LED', { dir: 1 }], ['v,4,2', 'W'], ['h,1,3', 'W'], ['h,2,3', 'W'], ['h,3,3', 'W']];
run('LED con resistenza 470 Ω su 9 V', led, 0.2, (by) => { const l = by('LED')[0]; console.log('  LED I mA', (l.i * 1e3).toFixed(2), 'V', l.v.toFixed(2), 'acceso', l.on); });
const ledNoR = led.map((x) => x[1] === 'R' ? [x[0], 'W'] : x);
run('LED senza resistenza su 9 V', ledNoR, 0.5, (by) => { const l = by('LED')[0]; console.log('  LED bruciato', l.burnt, 'I', (l.i * 1e3).toFixed(3), 'mA'); });
const ledRev = led.map((x) => x[1] === 'LED' ? [x[0], 'LED', { dir: -1 }] : x);
run('LED girato', ledRev, 0.2, (by) => { const l = by('LED')[0]; console.log('  LED I µA', (l.i * 1e6).toFixed(3), 'V', l.v.toFixed(2)); });
run('cortocircuito', [['v,1,1', 'BAT', { v: 9 }], ['h,1,1', 'W'], ['v,2,1', 'W'], ['h,1,2', 'W']], 0.05, (by) => { const b = by('BAT')[0]; console.log('  corrente batteria A', b.i.toFixed(2)); });
const par = [['v,1,1', 'BAT', { v: 4.5, dir: -1 }], ['h,1,1', 'W'], ['h,2,1', 'W'], ['h,3,1', 'W'], ['h,4,1', 'W'], ['h,1,2', 'W'], ['h,2,2', 'W'], ['h,3,2', 'W'], ['h,4,2', 'W'], ['v,3,1', 'LAMP'], ['v,5,1', 'LAMP']];
run('due lampadine in parallelo', par, 0.2, (by) => by('LAMP').forEach((l) => console.log('  ', l.k, 'V', l.v.toFixed(3), 'I mA', (l.i * 1e3).toFixed(2))));
const ser = [['v,1,1', 'BAT', { v: 9, dir: -1 }], ['v,1,2', 'W'], ['h,1,1', 'W'], ['h,2,1', 'LAMP'], ['h,3,1', 'LAMP'], ['v,4,1', 'W'], ['v,4,2', 'W'], ['h,1,3', 'W'], ['h,2,3', 'W'], ['h,3,3', 'W']];
run('due lampadine in serie su 9 V', ser, 0.2, (by) => by('LAMP').forEach((l) => console.log('  ', l.k, 'V', l.v.toFixed(3), 'I mA', (l.i * 1e3).toFixed(2))));
const rc = [['v,1,1', 'BAT', { v: 9, dir: -1 }], ['v,1,2', 'W'], ['h,1,1', 'SW', { on: true }], ['h,2,1', 'R', { v: 1000 }], ['h,3,1', 'W'], ['v,4,1', 'C', { v: 1000 }], ['v,4,2', 'W'], ['h,1,3', 'W'], ['h,2,3', 'W'], ['h,3,3', 'W'],
  ['h,4,1', 'W'], ['v,5,1', 'V'], ['h,4,2', 'W'], ['h,5,1', 'W'], ['v,6,1', 'LED', { dir: 1 }], ['v,6,2', 'R', { v: 220 }], ['h,4,3', 'W'], ['h,5,3', 'W']];
for (const T of [0.5, 1, 3]) run(`RC con LED in parallelo, dopo ${T} s`, rc, T, (by) => { const c = by('C')[0], l = by('LED')[0], vm = by('V')[0]; console.log('  Vc', c.v.toFixed(3), 'voltmetro', vm.v.toFixed(3), 'LED mA', (l.i * 1e3).toFixed(2)); });
const bridge = [['v,2,1', 'W'], ['v,2,2', 'W'], ['v,4,1', 'W'], ['v,4,2', 'W'], ['h,2,1', 'D', { dir: 1 }], ['h,3,1', 'D', { dir: -1 }], ['h,2,3', 'D', { dir: -1 }], ['h,3,3', 'D', { dir: 1 }], ['v,3,1', 'LAMP'], ['v,3,2', 'W'],
  ['v,1,2', 'AC', { v: 6, f: 1 }], ['h,1,2', 'W'], ['v,1,3', 'W'], ['h,1,4', 'W'], ['h,2,4', 'W'], ['h,3,4', 'W'], ['v,4,3', 'W']];
run('ponte di diodi con generatore 6 V 1 Hz', bridge, 2.2, (by, B) => { const l = by('LAMP')[0]; const ac = Object.values(B.items).find((x) => x.t === 'AC'); const lid = Object.values(B.items).find((x) => x.t === 'LAMP').id; console.log('  finestra: generatore', B.win.last[ac.id].map((x) => (x * 1e3).toFixed(1)), 'mA; lampadina', B.win.last[lid].map((x) => (x * 1e3).toFixed(2)), 'mA'); });
// prestazioni: griglia piena di fili e resistenze
const big = []; for (let y = 0; y < 6; y++) for (let x = 0; x < 6; x++) big.push([`h,${x},${y}`, (x + y) % 3 ? 'W' : 'R']); for (let y = 0; y < 5; y++) for (let x = 0; x < 7; x++) big.push([`v,${x},${y}`, (x * y) % 4 ? 'R' : 'W']); big[5] = ['h,5,0', 'BAT', { v: 9 }]; big[40] = [big[40][0], 'LED']; big[50] = [big[50][0], 'C'];
run('griglia piena (71 elementi)', big, 1, (by) => console.log('  ok'));
