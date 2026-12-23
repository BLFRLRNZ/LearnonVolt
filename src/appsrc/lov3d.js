/* LearnOnVolt: le scene in 3D vero.
   Una scena arriva come elenco di solidi (rec3d.py); qui diventa un modello Three.js che si gira col dito.
   Un solo canvas per tutta l'app: passa da una schermata all'altra. */
(function () {
'use strict';
var T = window.THREE;
var L3 = window.LOV3D = { ok: false, defs: {} };
if (!T) return;
if (T.ColorManagement) T.ColorManagement.legacyMode = false;      // i colori si mescolano in luce lineare e tornano sRGB sullo schermo: ombre e riflessi sfumano come dal vero
T.Object3D.DefaultUp.set(0, 0, 1);                      // le scene hanno la z verso l'alto
var SREF = 2.5, DEG = Math.PI / 180;
var VIEW = new T.Vector3(1, 1, 0.9).normalize();        // il lato da cui le scene sono state disegnate
var YAX = new T.Vector3(0, 1, 0), ZAX = new T.Vector3(0, 0, 1);
var HALO = '#FF7A1A', BEAD = '#FFF0B0';
var SUN = new T.Vector3(0.7, 0.2, 0.95).normalize();     // da dove arriva la luce principale: di lato, così le ombre cadono dove si vedono
function rgbOf(color) { var h = new T.Color(color).getHexString(); return parseInt(h.slice(0, 2), 16) + ',' + parseInt(h.slice(2, 4), 16) + ',' + parseInt(h.slice(4, 6), 16); }
function hue(tex) { tex.encoding = T.sRGBEncoding; return tex; }      // un disegno fatto di colori (non di numeri): va letto come sRGB

// ------------------------------------------------------------------ piccoli attrezzi
function V(p) { return new T.Vector3(p[0], p[1], p[2]); }
function Bucket() { this.pos = []; this.nor = []; }
function pushGeom(b, g, m4) {
  if (m4) g.applyMatrix4(m4);
  var ng = g.index ? g.toNonIndexed() : g;
  var p = ng.attributes.position.array, n = ng.attributes.normal.array, i;
  for (i = 0; i < p.length; i++) { b.pos.push(p[i]); b.nor.push(n[i]); }
  g.dispose(); if (ng !== g) ng.dispose();
}
var M4 = new T.Matrix4(), Q = new T.Quaternion(), D3 = new T.Vector3();
function stick(b, a, c, r, seg) {                       // un tratto di tubo da a a c
  var len = a.distanceTo(c);
  if (len < 1e-3) return;
  D3.subVectors(c, a).normalize();
  Q.setFromUnitVectors(YAX, D3);
  M4.makeRotationFromQuaternion(Q);
  M4.setPosition((a.x + c.x) / 2, (a.y + c.y) / 2, (a.z + c.z) / 2);
  pushGeom(b, new T.CylinderGeometry(r, r, len, seg, 1, true), M4);
}
function roundBox(sx, sy, sz, r) {                       // una scatola con gli spigoli smussati: la luce ci si appoggia sopra, come sugli oggetti veri
  r = Math.max(0.01, Math.min(r, sx / 2 - 0.01, sy / 2 - 0.01, sz / 2 - 0.01));
  var g = new T.BoxGeometry(sx, sy, sz, 3, 3, 3), P = g.attributes.position, N = g.attributes.normal, H = [sx / 2, sy / 2, sz / 2], i, k, q = [0, 0, 0], c = [0, 0, 0], d = [0, 0, 0], l;
  for (i = 0; i < P.count; i++) {
    q[0] = P.getX(i); q[1] = P.getY(i); q[2] = P.getZ(i);
    for (k = 0; k < 3; k++) { if (Math.abs(q[k]) < H[k] - 1e-6) q[k] = (q[k] < 0 ? -1 : 1) * (H[k] - r); c[k] = Math.max(-(H[k] - r), Math.min(H[k] - r, q[k])); d[k] = q[k] - c[k]; }
    l = Math.hypot(d[0], d[1], d[2]) || 1;
    P.setXYZ(i, c[0] + d[0] / l * r, c[1] + d[1] / l * r, c[2] + d[2] / l * r); N.setXYZ(i, d[0] / l, d[1] / l, d[2] / l);
  }
  return g;
}
function outward(g) {                                    // gira i triangoli che guardano dentro: le loro normali dicono qual è il fuori
  var ng = g.index ? g.toNonIndexed() : g, p = ng.attributes.position.array, n = ng.attributes.normal.array, i, k, t, ax, ay, az, bx, by, bz;
  for (i = 0; i < p.length; i += 9) {
    ax = p[i + 3] - p[i]; ay = p[i + 4] - p[i + 1]; az = p[i + 5] - p[i + 2]; bx = p[i + 6] - p[i]; by = p[i + 7] - p[i + 1]; bz = p[i + 8] - p[i + 2];
    if ((ay * bz - az * by) * (n[i] + n[i + 3] + n[i + 6]) + (az * bx - ax * bz) * (n[i + 1] + n[i + 4] + n[i + 7]) + (ax * by - ay * bx) * (n[i + 2] + n[i + 5] + n[i + 8]) < 0)
      for (k = 0; k < 3; k++) { t = p[i + 3 + k]; p[i + 3 + k] = p[i + 6 + k]; p[i + 6 + k] = t; t = n[i + 3 + k]; n[i + 3 + k] = n[i + 6 + k]; n[i + 6 + k] = t; }
  }
  if (ng !== g) g.dispose();
  return ng;
}
function spin(g, axis, to) {                             // porta l'asse y di un solido sull'asse chiesto, o lungo un vettore qualsiasi
  if (to) { D3.set(to[0], to[1], to[2]).normalize(); Q.setFromUnitVectors(YAX, D3); g.applyQuaternion(Q); }
  else if (axis === 'x') g.rotateZ(-Math.PI / 2); else if (axis !== 'y') g.rotateX(Math.PI / 2);
  return g;
}
function knob(b, p, r, seg) { M4.makeTranslation(p.x, p.y, p.z); pushGeom(b, new T.SphereGeometry(r, seg, Math.max(4, seg >> 1)), M4); }
function tube(b, pts, r, seg) {
  seg = seg || 8;
  for (var i = 0; i < pts.length; i++) { knob(b, pts[i], r, seg); if (i) stick(b, pts[i - 1], pts[i], r, seg); }
}
// Le forme di una scheda: piste con le estremità tonde, piazzole forate, pareti dei fori. Tutte in piano, da z a z + h.
function tri(b, a, c, d, n) { b.pos.push(a[0], a[1], a[2], c[0], c[1], c[2], d[0], d[1], d[2]); for (var i = 0; i < 3; i++) b.nor.push(n[0], n[1], n[2]); }
function quad(b, a, c, d, e, n) { tri(b, a, c, d, n); tri(b, a, d, e, n); }
function capsule(b, x0, y0, x1, y1, hw, z, h, both) {
  var an = Math.atan2(y1 - y0, x1 - x0), o = [], i, a, n = 7, t = z + h, j, p, q, m;
  for (i = 0; i <= n; i++) { a = an + Math.PI / 2 + i / n * Math.PI; o.push([x0 + hw * Math.cos(a), y0 + hw * Math.sin(a), a]); }
  for (i = 0; i <= n; i++) { a = an - Math.PI / 2 + i / n * Math.PI; o.push([x1 + hw * Math.cos(a), y1 + hw * Math.sin(a), a]); }
  for (i = 1; i < o.length - 1; i++) { tri(b, [o[0][0], o[0][1], t], [o[i][0], o[i][1], t], [o[i + 1][0], o[i + 1][1], t], [0, 0, 1]); if (both) tri(b, [o[0][0], o[0][1], z], [o[i + 1][0], o[i + 1][1], z], [o[i][0], o[i][1], z], [0, 0, -1]); }
  for (i = 0; i < o.length; i++) { j = (i + 1) % o.length; p = o[i]; q = o[j]; m = i === n || i === o.length - 1 ? p[2] : (p[2] + q[2]) / 2; quad(b, [p[0], p[1], z], [q[0], q[1], z], [q[0], q[1], t], [p[0], p[1], t], [Math.cos(m), Math.sin(m), 0]); }
}
function annulus(b, x, y, r, ri, z, h, n, both) {
  var i, a, c, t = z + h, k = 6.283185307 / n;
  for (i = 0; i < n; i++) {
    a = [Math.cos(i * k), Math.sin(i * k)]; c = [Math.cos((i + 1) * k), Math.sin((i + 1) * k)];
    quad(b, [x + ri * a[0], y + ri * a[1], t], [x + r * a[0], y + r * a[1], t], [x + r * c[0], y + r * c[1], t], [x + ri * c[0], y + ri * c[1], t], [0, 0, 1]);
    if (both) quad(b, [x + ri * a[0], y + ri * a[1], z], [x + ri * c[0], y + ri * c[1], z], [x + r * c[0], y + r * c[1], z], [x + r * a[0], y + r * a[1], z], [0, 0, -1]);
    quad(b, [x + r * a[0], y + r * a[1], z], [x + r * c[0], y + r * c[1], z], [x + r * c[0], y + r * c[1], t], [x + r * a[0], y + r * a[1], t], [(a[0] + c[0]) / 2, (a[1] + c[1]) / 2, 0]);
    if (ri > 0) quad(b, [x + ri * c[0], y + ri * c[1], z], [x + ri * a[0], y + ri * a[1], z], [x + ri * a[0], y + ri * a[1], t], [x + ri * c[0], y + ri * c[1], t], [-(a[0] + c[0]) / 2, -(a[1] + c[1]) / 2, 0]);
  }
}
function barrel(b, x, y, r, z0, z1, n) {                  // la parete di un foro, vista da dentro
  var i, a, c, k = 6.283185307 / n;
  for (i = 0; i < n; i++) { a = [Math.cos(i * k), Math.sin(i * k)]; c = [Math.cos((i + 1) * k), Math.sin((i + 1) * k)]; quad(b, [x + r * c[0], y + r * c[1], z0], [x + r * a[0], y + r * a[1], z0], [x + r * a[0], y + r * a[1], z1], [x + r * c[0], y + r * c[1], z1], [-(a[0] + c[0]) / 2, -(a[1] + c[1]) / 2, 0]); }
}
function pathOf(pts) {                                   // lunghezze cumulate di una spezzata
  var acc = [0], i;
  for (i = 1; i < pts.length; i++) acc.push(acc[i - 1] + pts[i - 1].distanceTo(pts[i]));
  return { pts: pts, acc: acc, len: acc[acc.length - 1] };
}
function pointAt(path, s, out) {
  var acc = path.acc, i = 1;
  while (i < acc.length - 1 && acc[i] < s) i++;
  var a = path.pts[i - 1], c = path.pts[i], t = (s - acc[i - 1]) / Math.max(1e-6, acc[i] - acc[i - 1]);
  return out.set(a.x + (c.x - a.x) * t, a.y + (c.y - a.y) * t, a.z + (c.z - a.z) * t);
}
var texCache = {};
function radialTex(color, inner) {
  var k = color + '|' + inner;
  if (texCache[k]) return texCache[k];
  var c = document.createElement('canvas'); c.width = c.height = 128;
  var g = c.getContext('2d'), gr = g.createRadialGradient(64, 64, 0, 64, 64, 64), rgb = rgbOf(color);
  gr.addColorStop(0, 'rgba(' + rgb + ',' + inner + ')'); gr.addColorStop(0.35, 'rgba(' + rgb + ',' + (inner * 0.45) + ')'); gr.addColorStop(1, 'rgba(' + rgb + ',0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  var tx = hue(new T.CanvasTexture(c)); tx.userData.shared = true;
  return (texCache[k] = tx);
}
function gridTex(kind, ink) {
  var c = document.createElement('canvas'); c.width = c.height = 256;
  var g = c.getContext('2d'), u = 256;
  function line(x0, y0, x1, y1, w, a) { g.globalAlpha = a; g.lineWidth = w; g.beginPath(); g.moveTo(x0 * u, y0 * u); g.lineTo(x1 * u, y1 * u); g.stroke(); }
  g.strokeStyle = g.fillStyle = ink;
  if (kind === 'mat') {                                  // tessera da 40: righe ogni 8, marcate ogni 40
    [0.1, 0.3, 0.7, 0.9].forEach(function (t) { line(t, 0, t, 1, 1.6, 0.2); line(0, t, 1, t, 1.6, 0.2); });
    line(0.5, 0, 0.5, 1, 2.6, 0.42); line(0, 0.5, 1, 0.5, 2.6, 0.42);
  } else if (kind === 'blue') {                          // tessera da 20
    line(0.75, 0, 0.75, 1, 2.2, 0.2); line(0, 0.75, 1, 0.75, 2.2, 0.2);
    line(0.25, 0, 0.25, 1, 3.2, 0.36); line(0, 0.25, 1, 0.25, 3.2, 0.36);
  } else {                                               // tessera da 10: un puntino
    g.globalAlpha = 0.5; g.beginPath(); g.arc(128, 128, 13, 0, 7); g.fill();
  }
  var t = hue(new T.CanvasTexture(c));
  t.wrapS = t.wrapT = T.RepeatWrapping;
  return t;
}
function fadeTex(color) {                                // trasparente al centro, pieno ai bordi: il piano sfuma nello sfondo
  var c = document.createElement('canvas'); c.width = c.height = 256;
  var g = c.getContext('2d'), gr = g.createRadialGradient(128, 128, 0, 128, 128, 128), rgb = rgbOf(color);
  gr.addColorStop(0, 'rgba(' + rgb + ',0)'); gr.addColorStop(0.3, 'rgba(' + rgb + ',0)'); gr.addColorStop(0.62, 'rgba(' + rgb + ',0.82)'); gr.addColorStop(0.8, 'rgba(' + rgb + ',1)'); gr.addColorStop(1, 'rgba(' + rgb + ',1)');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  return hue(new T.CanvasTexture(c));
}
function textMesh(op, lift, view) {
  var px = 64, font = (op.weight || 600) + ' ' + px + "px 'Barlow Semi Condensed', Arial, sans-serif";
  var c = document.createElement('canvas'), g = c.getContext('2d');
  g.font = font;
  var size = op.size, w = Math.ceil(g.measureText(op.fix || op.txt).width) + 8;
  if (op.fit && w * size / px > op.fit) { if (op.fix) w = Math.ceil(op.fit * px / size); else size = op.fit * px / w; }      // op.fit: la larghezza che c'è; una scritta più lunga si rimpicciolisce
  var asc = Math.ceil(px * 0.86), desc = Math.ceil(px * 0.26);      // op.fix: la scritta più larga che ci dovrà stare, se cambierà (LOV3D.write)
  c.width = w; c.height = asc + desc;
  g = c.getContext('2d');
  function ink(txt) {
    g.clearRect(0, 0, w, asc + desc); g.font = font; var tw = g.measureText(txt).width; if (op.fix && op.fit && tw > w - 8) g.font = font.replace(px + 'px', Math.floor(px * (w - 8) / tw) + 'px'); g.fillStyle = op.col; g.textBaseline = 'alphabetic';
    if (op.fix) { g.textAlign = op.anchor === 'middle' ? 'center' : op.anchor === 'end' ? 'right' : 'left'; g.fillText(txt, op.anchor === 'middle' ? w / 2 : op.anchor === 'end' ? w - 4 : 4, asc); }
    else g.fillText(txt, 4, asc);
  }
  ink(op.txt);
  var tex = hue(new T.CanvasTexture(c)); tex.anisotropy = 4;
  var k = size / px, W = w * k, o = V(op.o), u = V(op.u).normalize(), v = V(op.v).normalize();
  var x0 = op.anchor === 'middle' ? -W / 2 : op.anchor === 'end' ? -W : 0;
  var n = new T.Vector3().crossVectors(u, v); if (n.dot(view || VIEW) < 0) n.negate();
  o.addScaledVector(n, lift);
  function pt(x, y) { return [o.x + u.x * x + v.x * y, o.y + u.y * x + v.y * y, o.z + u.z * x + v.z * y]; }
  var a = pt(x0, desc * k), b = pt(x0 + W, desc * k), d = pt(x0 + W, -asc * k), e = pt(x0, -asc * k);
  var geo = new T.BufferGeometry();
  geo.setAttribute('position', new T.Float32BufferAttribute([].concat(a, b, d, a, d, e), 3));
  geo.setAttribute('uv', new T.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1], 2));
  var mesh = new T.Mesh(geo, new T.MeshBasicMaterial({ map: tex, transparent: true, opacity: op.op == null ? 1 : op.op, depthWrite: false, side: T.DoubleSide }));
  if (op.fix) { mesh.userData.said = op.txt; mesh.userData.write = function (txt) { ink(txt); tex.needsUpdate = true; }; }
  return mesh;
}

// ------------------------------------------------------------------ luce, materia, ombre
// Le finiture (op.m): quanto è ruvida la superficie e quanto specchia la stanza. Chi non dice niente è plastica o vernice.
var FIN = { p: [0.58, 0.8], g: [0.15, 1.25], d: [0.94, 0.5], s: [0.4, 1], x: [0.06, 1] };      // p plastica, g lucido (resina, smalto), d opaco (cartone, ceramica, gomma), s satinato, x vetro: trasparente, coi riflessi interi
var MET = { '': [0.3, 2.3], c: [0.12, 2.1], b: [0.5, 2.5] };                   // metallo: di tutti i giorni, c lucidato a specchio, b spazzolato
var SHADE = true, LITE = false, ENV = null, RIG = null, KEY = null, SHM = null, SHINE = null, CAST = true;      // CAST: le ombre vanno ricalcolate
function matter(kind, color, opacity, fin) {
  var tr = opacity < 1, f = kind === 'M' ? MET[fin || ''] || MET[''] : FIN[fin || 'p'] || FIN.p;
  if (LITE) return kind === 'M' ? new T.MeshPhongMaterial({ color: color, specular: '#5E5446', shininess: 30, transparent: tr, opacity: opacity, depthWrite: !tr }) : new T.MeshLambertMaterial({ color: color, transparent: tr, opacity: opacity, depthWrite: !tr });      // la resa leggera: luce semplice, niente riflessi
  return new T.MeshStandardMaterial({ color: color, metalness: kind === 'M' ? (ENV ? 1 : 0.4) : 0, roughness: f[0], envMapIntensity: f[1], transparent: tr, opacity: opacity, depthWrite: !tr });
}
function studio() {                                      // la stanza che si specchia negli oggetti: una volta chiara sopra e scura sotto, con qualche pannello luminoso
  try {
    var sc = new T.Scene(), geo = new T.SphereGeometry(60, 32, 20), pos, col = [], i, z, k;
    geo.rotateX(Math.PI / 2); pos = geo.attributes.position;
    for (i = 0; i < pos.count; i++) { z = pos.getZ(i) / 60; k = z > 0 ? 0.3 + 0.36 * Math.pow(z, 0.8) : 0.3 - 0.2 * Math.pow(-z, 0.5); col.push(k * 0.97, k, k * 1.05); }
    geo.setAttribute('color', new T.Float32BufferAttribute(col, 3));
    sc.add(new T.Mesh(geo, new T.MeshBasicMaterial({ vertexColors: true, side: T.BackSide })));
    var panel = function (d, w, h, power) { var m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color().setScalar(power), side: T.DoubleSide })); m.position.set(d[0], d[1], d[2]).normalize().multiplyScalar(42); m.lookAt(0, 0, 0); sc.add(m); };
    panel([SUN.x, SUN.y, SUN.z], 17, 17, 7);             // la luce principale
    panel([-0.8, 0.5, 0.3], 12, 44, 3);                  // una striscia alta dal lato opposto: il filo di luce sui bordi
    panel([0.15, -0.9, 0.3], 44, 10, 2.2);               // una fascia bassa dal fondo
    panel([-0.1, 0.8, 0.62], 26, 10, 1.8);               // e una davanti, sopra chi guarda
    var pm = new T.PMREMGenerator(renderer), rt = pm.fromScene(sc, 0.03, 1, 200);
    pm.dispose(); sc.traverse(function (o) { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); });
    return rt.texture;
  } catch (e) { return null; }
}
function rig() {                                         // le luci di tutte le scene: una sola serie, che passa da un modello all'altro insieme alla mappa delle ombre
  RIG = new T.Group();
  KEY = new T.DirectionalLight(0xffffff, 0.6); KEY.castShadow = SHADE;
  KEY.shadow.mapSize.set(2048, 2048); KEY.shadow.bias = -0.0005; KEY.shadow.radius = 2.6;
  RIG.add(KEY); RIG.add(KEY.target);
  var back = new T.DirectionalLight(0xdfe8ff, 0.14); back.position.set(-0.6, 0.55, 0.4); RIG.add(back);      // un controluce freddo: stacca dal fondo il lato in ombra
  SHINE = new T.MeshStandardMaterial({ color: 0x000000, roughness: 0.07, metalness: 0, envMapIntensity: 3.2, transparent: true, blending: T.AdditiveBlending, depthWrite: false }); SHINE.userData.shared = true;      // il luccichio del vetro: solo riflessi, sommati a quello che c'è dietro
  SHM = new T.ShadowMaterial({ opacity: 0.25, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }); SHM.userData.shared = true;
}
function shade(lo, hi) {                                 // la luce principale inquadra quello che si sta guardando: lì le ombre sono nitide
  if (!KEY) return;
  var cx = (lo[0] + hi[0]) / 2, cy = (lo[1] + hi[1]) / 2, cz = (lo[2] + hi[2]) / 2, R = Math.max(12, Math.hypot(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]) * 0.62), cam = KEY.shadow.camera;
  KEY.target.position.set(cx, cy, cz); KEY.position.set(cx, cy, cz).addScaledVector(SUN, R * 2.4); KEY.target.updateMatrixWorld();
  cam.left = cam.bottom = -R; cam.right = cam.top = R; cam.near = R * 0.3; cam.far = R * 4.6; cam.updateProjectionMatrix();
  KEY.shadow.normalBias = Math.max(0.05, 3 * R / KEY.shadow.mapSize.x); CAST = true;
}

// ------------------------------------------------------------------ dal JSON al modello
function Model(def) {
  var self = this;
  this.def = def;
  this.scene = new T.Scene();
  this.holes = {}; this.dyn = {}; this.texts = {}; this.classes = {}; this.flows = []; this.pops = []; this.blinks = []; this.tagged = []; this.anchors = {};
  this.vals = {}; this.focusTag = null; this.world = null; this.boxes = {}; this.boxesDet = {};
  this.drives = []; this.snap = true;                    // gruppi che salgono o si allungano seguendo un valore: il primo colpo è secco, poi con dolcezza
  this.asleep = [];                                      // gruppi che si costruiscono solo quando servono: i pezzi da isolare, le lezioni più avanti
  this.shelves = [];                                     // gruppi che si vedono solo da sopra (il piano di una macchina: da sotto coprirebbe tutto)
  this.clips = {}; this.paints = {}; this.many = {};     // piani che tagliano un gruppo (LOV3D.clip), colori che cambiano (LOV3D.tint), pezzi in serie (LOV3D.sticks, LOV3D.count)
  this.scene.environment = ENV;                          // la stanza di luci: da lì vengono la luce d'ambiente e i riflessi
  if (!ENV) this.scene.add(new T.HemisphereLight(0xffffff, 0x8f98a6, 0.6));      // dove la stanza non si può costruire: un cielo chiaro e un pavimento più scuro
  (def.lamps || []).forEach(function (q) { var d = new T.DirectionalLight(q[0], q[1]); d.position.set(q[2], q[3], q[4]); self.scene.add(d); });      // luci in più: il riflesso sul metallo, la faccia di sotto
  var seq = 0;
  function lift() { seq++; return 0.03 + 0.012 * (seq % 48); }

  function buildGroup(ops, parent, holeOwner) {
    var buckets = {}, order = [], cuts = parent.userData.cuts || null, coat = parent.userData.coat || null, VW = parent.userData.spin ? VIEW.clone().applyAxisAngle(ZAX, -parent.userData.spin) : VIEW;      // da che parte si guarda, detto nel sistema del gruppo
    function dress(m) { if (cuts) { m.clippingPlanes = cuts; m.clipShadows = true; } if (coat) (self.paints[coat] = self.paints[coat] || []).push(m); return m; }
    function bucket(kind, color, opacity, op) {
      var fin = (kind === 'L' || kind === 'M') && op && op.m || '', key = kind + '|' + color + '|' + (opacity == null ? 1 : opacity) + '|' + (op && op.tag || '') + '|' + (op && op.det | 0) + '|' + fin;
      if (!buckets[key]) { buckets[key] = { kind: kind, color: color, opacity: opacity == null ? 1 : opacity, tag: op && op.tag || null, det: op && op.det | 0, fin: fin, b: new Bucket(), lines: [] }; order.push(key); }
      return buckets[key];
    }
    function K(op) { return op.unlit ? 'F' : op.metal ? 'M' : 'L'; }      // di che cosa è fatto: luce propria, metallo, tutto il resto
    ops.forEach(function (op) {
      if (op.t === 'part') { if (!window.Parts) return; op = window.Parts.build(op); }      // un pezzo della libreria (parts3d.js): diventa un gruppo coi suoi solidi
      if (op.t === 'g') { var g = new T.Group(); parent.add(g); register(g, op.hole, op.cls); if (op.dyn) self.dyn[op.dyn] = g; if (op.pos) g.position.set(op.pos[0], op.pos[1], op.pos[2]);
        if (op.rz) g.rotation.z = op.rz; if (op.rot) g.rotation.set(op.rot[0], op.rot[1], op.rot[2], 'ZYX'); if (op.sc) g.scale.setScalar(op.sc);      // un gruppo può essere girato (rz attorno alla verticale, rot su tutti gli assi) e ingrandito
        g.userData.spin = (parent.userData.spin || 0) + (op.rz || (op.rot ? op.rot[2] : 0));
        g.userData.cuts = cuts; g.userData.coat = op.paint || coat;
        if (op.above != null) self.shelves.push({ g: g, z: op.above });
        if (op.clip) { var pn = new T.Plane(new T.Vector3(op.keep || 1, 0, 0), 1e6); (self.clips[op.clip] = self.clips[op.clip] || []).push(pn); g.userData.cuts = (cuts || []).concat([pn]); }      // op.keep: 1 resta quello che sta dalla parte delle x più grandi, -1 l'altro
        if (op.lift || op.grow) self.drives.push({ g: g, lift: op.lift || null, grow: op.grow || null, z: 0, k: 1, tau: op.ease || 0 });
        if (op.lazy) { g.userData.todo = op.kids; if (op.lazy === 'det') self.asleep.push(g); return; }   // più tardi: quando il suo valore lo accende, o quando si isola un pezzo
        buildGroup(op.kids, g, g); return; }
      if (op.hole) { var hg = new T.Group(); parent.add(hg); register(hg, op.hole, null); var one = {}; for (var k in op) if (k !== 'hole') one[k] = op[k]; one.unlit = 1; buildGroup([one], hg, hg); return; }
      var i, B, pts, r;
      switch (op.t) {
        case 'floor': self.world = op; break;
        case 'box':
          M4.makeTranslation(op.p[0] + op.s[0] / 2, op.p[1] + op.s[1] / 2, op.p[2] + op.s[2] / 2);
          pushGeom(bucket(K(op), op.c, op.op, op).b, op.rd ? roundBox(op.s[0], op.s[1], op.s[2], op.rd) : new T.BoxGeometry(op.s[0], op.s[1], op.s[2]), M4); break;      // op.rd: il raggio degli spigoli smussati
        case 'slab':                                     // una lastra coi suoi fori: pts il contorno, holes [x, y, raggio]; op.cut: un vuoto con un altro contorno
          var sh = new T.Shape(op.pts.map(function (q) { return new T.Vector2(q[0], q[1]); }));
          (op.holes || []).forEach(function (q) { var hp = new T.Path(), hn = 14, hi; for (hi = 0; hi < hn; hi++) hp[hi ? 'lineTo' : 'moveTo'](q[0] + q[2] * Math.cos(-hi / hn * 6.283185), q[1] + q[2] * Math.sin(-hi / hn * 6.283185)); hp.closePath(); sh.holes.push(hp); });
          if (op.cut) { var cp = new T.Path(op.cut.map(function (q) { return new T.Vector2(q[0], q[1]); })); cp.closePath(); sh.holes.push(cp); }
          M4.makeTranslation(0, 0, op.z);
          pushGeom(bucket(K(op), op.c, op.op, op).b, new T.ExtrudeGeometry(sh, { depth: op.h, bevelEnabled: false, steps: 1 }), M4); break;
        case 'track': B = bucket(K(op), op.c, op.op, op).b; for (i = 1; i < op.pts.length; i++) capsule(B, op.pts[i - 1][0], op.pts[i - 1][1], op.pts[i][0], op.pts[i][1], op.w / 2, op.z, op.h, op.both); break;
        case 'pad': annulus(bucket(K(op), op.c, op.op, op).b, op.at[0], op.at[1], op.r, op.ri || 0, op.z, op.h, op.n || 22, op.both); break;
        case 'barrel': barrel(bucket('M', op.c, op.op, op).b, op.at[0], op.at[1], op.r, op.z, op.z + op.h, 14); break;
        case 'tex':                                      // un'immagine stesa in piano: q sono i quattro angoli, in senso orario da quello in alto a sinistra; col la tinge
          var tq = op.q, tg = new T.BufferGeometry(), tt = op.img.__tex || (op.img.__tex = hue(new T.CanvasTexture(op.img))); tt.anisotropy = 4;      // se il disegno serve ancora dopo che il modello è stato buttato, la scheda grafica lo ricarica da sola
          tg.setAttribute('position', new T.Float32BufferAttribute([].concat(tq[3], tq[2], tq[1], tq[3], tq[1], tq[0]), 3));
          tg.setAttribute('uv', new T.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1], 2)); tg.computeVertexNormals();
          var tmt = matter(op.metal ? 'M' : 'L', op.col || '#FFFFFF', 1, op.m || (op.metal ? 'b' : 'd')); tmt.map = tt; tmt.transparent = true; tmt.side = T.DoubleSide; tmt.depthWrite = false;
          var tms = new T.Mesh(tg, dress(tmt)); tms.receiveShadow = SHADE; tms.renderOrder = op.over || 1; tms.userData.tag = op.tag || null; tms.userData.base = 1; tms.userData.alpha = true; parent.add(tms); self.tagged.push(tms); break;
        case 'sticks':                                   // tanti bastoncini uguali che si spostano di continuo (i collegamenti da fare, la pista che segue il dito)
          var sg = op.flat ? new T.BoxGeometry(1, 1, 1) : new T.CylinderGeometry(1, 1, 1, 7, 1, true); if (!op.flat) sg.rotateZ(Math.PI / 2);
          var sm = new T.InstancedMesh(sg, dress(new T.MeshBasicMaterial({ color: op.col, transparent: op.op != null, opacity: op.op == null ? 1 : op.op, depthTest: !op.over })), op.max || 64);
          sm.count = 0; sm.frustumCulled = false; if (op.over) sm.renderOrder = 4; sm.userData.tag = op.tag || null; sm.userData.r = op.r; sm.userData.flat = op.flat || 0; parent.add(sm); self.tagged.push(sm); self.many[op.id] = sm; break;
        case 'dots':                                     // tanti dischetti o tappi in fila: LOV3D.count dice quanti se ne vedono (spariscono dal primo); list: [x, y, raggio]
          var dg = new T.CylinderGeometry(1, 1, 1, op.n || 16); dg.rotateX(Math.PI / 2);
          var dm = new T.InstancedMesh(dg, dress(op.unlit ? new T.MeshBasicMaterial({ color: op.c, transparent: op.op != null, opacity: op.op == null ? 1 : op.op }) : matter(op.metal ? 'M' : 'L', op.c, 1, op.m)), Math.max(1, op.list.length)); if (!op.unlit) dm.castShadow = dm.receiveShadow = SHADE;;
          op.list.forEach(function (q, di) { M4.makeScale(q[2], q[2], op.h); M4.setPosition(q[0], q[1], op.z + op.h / 2); dm.setMatrixAt(op.list.length - 1 - di, M4); });
          dm.count = op.list.length; dm.frustumCulled = false; dm.userData.tag = op.tag || null; dm.userData.all = op.list.length; parent.add(dm); self.tagged.push(dm); if (op.id) self.many[op.id] = dm; break;
        case 'cyl':
          var g2 = new T.CylinderGeometry(op.r2 == null ? op.r : op.r2, op.r, op.len, op.seg || 22);      // op.r2: il raggio in cima, per un tronco di cono
          if (op.axis === 'z') g2.rotateX(Math.PI / 2); else if (op.axis === 'x') g2.rotateZ(-Math.PI / 2);
          var e = op.axis === 'x' ? [op.len / 2, 0, 0] : op.axis === 'y' ? [0, op.len / 2, 0] : [0, 0, op.len / 2];
          M4.makeTranslation(op.c[0] + e[0], op.c[1] + e[1], op.c[2] + e[2]);
          pushGeom(bucket(K(op), op.col, op.op, op).b, g2, M4); break;
        case 'lathe':                                    // un profilo fatto girare attorno a un asse: prof = [[raggio, quota], …] dal basso in alto; un terzo numero segna uno spigolo vivo; op.phi = [da dove, per quanto] se non è un giro intero
          var lb = bucket(K(op), op.col, op.op, op).b, run = [], li;
          for (li = 0; li < op.prof.length; li++) {
            run.push(new T.Vector2(Math.max(0, op.prof[li][0]), op.prof[li][1]));
            if ((op.prof[li][2] || li === op.prof.length - 1) && run.length > 1) { M4.makeTranslation(op.c[0], op.c[1], op.c[2]); pushGeom(lb, outward(spin(op.phi ? new T.LatheGeometry(run, Math.max(3, Math.round((op.seg || 24) * op.phi[1] / 6.2832)), op.phi[0] + Math.PI / 2, op.phi[1]) : new T.LatheGeometry(run, op.seg || 24), op.axis || 'z', op.to)), M4); run = [run[run.length - 1]]; }
          }
          break;
        case 'coil':                                     // un filo avvolto a elica da a verso b: r il raggio dell'avvolgimento, w lo spessore del filo, n le spire
          var ca = V(op.a), cb = V(op.b), cd = new T.Vector3().subVectors(cb, ca), cl = cd.length(), cu = new T.Vector3(), cv = new T.Vector3(), cp = [], ci, ct, cn = Math.max(2, Math.round(op.n * (op.seg || 12)));
          cd.normalize(); cu.set(Math.abs(cd.z) > 0.9 ? 1 : 0, 0, Math.abs(cd.z) > 0.9 ? 0 : 1).cross(cd).normalize(); cv.crossVectors(cd, cu);
          for (ci = 0; ci <= cn; ci++) { ct = ci / cn; cp.push(ca.clone().addScaledVector(cd, cl * ct).addScaledVector(cu, op.r * Math.cos(ct * op.n * 6.283185)).addScaledVector(cv, op.r * Math.sin(ct * op.n * 6.283185))); }
          tube(bucket(K(op), op.col, op.op, op).b, cp, op.w / 2, 6); break;
        case 'rod':                                      // un cilindro pieno tra due punti qualsiasi, coi fondi chiusi: il corpo di un diodo messo di traverso
          var ra = V(op.a), rb = V(op.b), rl = ra.distanceTo(rb);
          if (rl > 1e-3) { D3.subVectors(rb, ra).normalize(); Q.setFromUnitVectors(YAX, D3); M4.makeRotationFromQuaternion(Q); M4.setPosition((ra.x + rb.x) / 2, (ra.y + rb.y) / 2, (ra.z + rb.z) / 2);
            pushGeom(bucket(K(op), op.col, op.op, op).b, new T.CylinderGeometry(op.r2 == null ? op.r : op.r2, op.r, rl, 20, 1, false), M4); }
          break;
        case 'sph':
          M4.makeTranslation(op.c[0], op.c[1], op.c[2]);
          var sg0 = new T.SphereGeometry(op.r * (op.unlit ? 1.02 : 1), 24, 16); if (op.sq) sg0.scale(op.sq[0], op.sq[1], op.sq[2]);      // op.sq: schiacciata lungo gli assi (una goccia, una lente)
          pushGeom(bucket(K(op), op.col, op.op, op).b, sg0, M4); break;
        case 'cable':
          pts = op.pts.map(V); r = Math.max(0.55, op.w / 2);
          if (op.col2) {                                 // giallo-verde: tratti alternati
            var pth = pathOf(pts), step = 2.4, s = 0, n = 0, a = new T.Vector3(), c = new T.Vector3();
            while (s < pth.len) { var s2 = Math.min(pth.len, s + step); pointAt(pth, s, a); pointAt(pth, s2, c); stick(bucket('L', n % 2 ? op.col2 : op.col, 1, op).b, a.clone(), c.clone(), r, 8); s = s2; n++; }
            pts.forEach(function (p) { knob(bucket('L', op.col, 1, op).b, p, r, 8); });
          } else tube(bucket(K(op), op.col, op.op == null ? 1 : op.op, op).b, pts, op.thin ? op.w / 2 : r, 8);      // op.thin: un filo più sottile del minimo dei cavi (un reoforo, un filamento)
          break;
        case 'halo':
          pts = op.pts.map(V); r = Math.max(0.55, op.w / 2);
          tube(bucket('H', op.col, 0.4, op).b, pts, r * 1.55, 10);
          tube(bucket('H', op.col, 0.13, op).b, pts, r * 2.7, 10);
          break;
        case 'flow': self.flows.push({ path: pathOf(op.pts.map(V)), parent: parent, tag: op.tag || null, gap: op.gap || 1 }); break;
        case 'line':
          pts = op.pts.map(V);
          if (op.w >= 0.5 && !op.dash) {
            if (op.w >= 4) tube(bucket('L', op.col, 0.3, op).b, pts, op.w / 2, 14);       // un tubo: si vede dentro
            else tube(bucket(K(op), op.col, op.op, op).b, pts, op.w / 2, 8);
          } else {
            B = bucket('N', op.col, op.op, op);
            if (op.dash) {
              var pd = pathOf(pts), on = op.dash[0], off = op.dash[1] == null ? op.dash[0] : op.dash[1], t0 = 0, p0 = new T.Vector3(), p1 = new T.Vector3();
              while (t0 < pd.len) { pointAt(pd, t0, p0); pointAt(pd, Math.min(pd.len, t0 + on), p1); B.lines.push(p0.x, p0.y, p0.z, p1.x, p1.y, p1.z); t0 += on + off; }
            } else for (i = 1; i < pts.length; i++) B.lines.push(pts[i - 1].x, pts[i - 1].y, pts[i - 1].z, pts[i].x, pts[i].y, pts[i].z);
          }
          break;
        case 'poly': case 'disc': case 'ring': case 'shadow':
          if (op.t === 'shadow' && SHADE) break;         // le ombre disegnate a mano lasciano il posto a quelle vere
          if (op.t === 'disc' || op.t === 'ring') { pts = []; for (i = 0; i < 28; i++) pts.push(new T.Vector3(op.c[0] + op.r * Math.cos(i / 28 * 6.2832), op.c[1] + op.r * Math.sin(i / 28 * 6.2832), op.c[2])); }
          else pts = op.pts.map(V);
          var nrm = new T.Vector3(), ab = new T.Vector3(), ac = new T.Vector3();
          for (i = 2; i < pts.length && nrm.lengthSq() < 1e-6; i++) nrm.crossVectors(ab.subVectors(pts[1], pts[0]), ac.subVectors(pts[i], pts[0]));
          nrm.normalize(); if (nrm.dot(VW) < 0) nrm.negate();
          var up = op.up != null ? op.up : lift();
          if (op.t === 'shadow') { up = 0.02; var cen = new T.Vector3(); pts.forEach(function (p) { cen.add(p); }); cen.multiplyScalar(1 / pts.length); pts = pts.map(function (p) { return p.clone().sub(cen).multiplyScalar(1.07).add(cen); }); }
          pts.forEach(function (p) { p.addScaledVector(nrm, up); });
          var fill = op.t === 'shadow' ? op.col : op.t === 'ring' ? null : op.fill;
          if (fill) {
            var ux = new T.Vector3().subVectors(pts[1], pts[0]).normalize(), vx = new T.Vector3().crossVectors(nrm, ux);
            var flat = pts.map(function (p) { var d = new T.Vector3().subVectors(p, pts[0]); return new T.Vector2(d.dot(ux), d.dot(vx)); });
            var tris = T.ShapeUtils.triangulateShape(flat, []);
            B = bucket(op.t === 'shadow' ? 'F' : 'P', fill, op.t === 'shadow' ? Math.min(0.5, op.op * 1.7) : (op.fo != null ? op.fo : op.op), op).b;
            tris.forEach(function (tr) { tr.forEach(function (ix) { B.pos.push(pts[ix].x, pts[ix].y, pts[ix].z); B.nor.push(nrm.x, nrm.y, nrm.z); }); });
          }
          var stroke = op.t === 'ring' ? op.col : op.stroke;
          if (stroke) {
            B = bucket('N', stroke, op.op, op);
            var loop = pts.concat([pts[0]]);
            if (op.dash) { var pl = pathOf(loop), q0 = new T.Vector3(), q1 = new T.Vector3(), tt = 0; while (tt < pl.len) { pointAt(pl, tt, q0); pointAt(pl, Math.min(pl.len, tt + op.dash[0]), q1); B.lines.push(q0.x, q0.y, q0.z + 0.02, q1.x, q1.y, q1.z + 0.02); tt += op.dash[0] + (op.dash[1] || op.dash[0]); } }
            else for (i = 1; i < loop.length; i++) B.lines.push(loop[i - 1].x, loop[i - 1].y, loop[i - 1].z, loop[i].x, loop[i].y, loop[i].z);
          }
          break;
        case 'grid':
          B = bucket('P', op.fill, op.op, op).b;
          var gz = op.o[2] + (op.up != null ? op.up : lift()), hx = op.s[0] / 2, hy = op.s[1] / 2, ix, iy, cx, cy;
          for (ix = 0; ix < op.n[0]; ix++) for (iy = 0; iy < op.n[1]; iy++) {
            cx = op.o[0] + ix * op.d[0]; cy = op.o[1] + iy * op.d[1];
            B.pos.push(cx - hx, cy - hy, gz, cx + hx, cy - hy, gz, cx + hx, cy + hy, gz, cx - hx, cy - hy, gz, cx + hx, cy + hy, gz, cx - hx, cy + hy, gz);
            for (i = 0; i < 6; i++) B.nor.push(0, 0, 1);
          }
          break;
        case 'text': var tm = textMesh(op, op.up != null ? op.up : lift(), VW); dress(tm.material); tm.renderOrder = op.order || 0; tm.userData.tag = op.tag || null; tm.userData.det = op.det | 0; parent.add(tm); self.tagged.push(tm); if (op.id) self.texts[op.id] = tm; break;
        case 'glow':
          var sp = new T.Sprite(new T.SpriteMaterial({ map: radialTex(op.col, 0.6), transparent: true, depthWrite: false, depthTest: !op.over }));      // op.over: l'alone passa davanti a tutto, come nell'occhio; se no il ripiano lo taglia di netto
          sp.position.set(op.c[0], op.c[1], op.c[2]); sp.scale.set(op.r * 2.3, op.r * 2.3, 1); sp.userData.tag = op.tag || null; sp.userData.det = op.det | 0; parent.add(sp); self.tagged.push(sp); break;
        case 'pool':
          var pm = new T.Mesh(new T.PlaneGeometry(op.r * 2, op.r * 2), new T.MeshBasicMaterial({ map: radialTex(op.col, 0.75), transparent: true, depthWrite: false }));
          pm.position.set(op.c[0], op.c[1], op.c[2] + 0.08); pm.userData.tag = op.tag || null; parent.add(pm); self.tagged.push(pm); break;
      }
    });
    order.forEach(function (key) {
      var q = buckets[key], mesh, mat, geo;
      if (q.b.pos.length) {
        geo = new T.BufferGeometry();
        geo.setAttribute('position', new T.Float32BufferAttribute(q.b.pos, 3));
        geo.setAttribute('normal', new T.Float32BufferAttribute(q.b.nor, 3));
        var tr = q.opacity < 1;
        if (q.kind === 'M' || q.kind === 'L') mat = matter(q.kind, q.color, q.opacity, q.fin);
        else if (q.kind === 'H') mat = new T.MeshBasicMaterial({ color: q.color, transparent: true, opacity: q.opacity, depthWrite: false });
        else mat = new T.MeshBasicMaterial({ color: q.color, transparent: tr, opacity: q.opacity, depthWrite: !tr, side: T.DoubleSide });
        mesh = new T.Mesh(geo, dress(mat));
        if (SHADE && (q.kind === 'M' || q.kind === 'L')) { mesh.castShadow = q.opacity >= 0.6; mesh.receiveShadow = !tr; }      // un vetro colorato fa ombra, uno chiaro no
        if (SHADE && q.kind === 'P' && !tr) { var veil = new T.Mesh(geo, cuts ? dress(SHM.clone()) : SHM); veil.receiveShadow = true; veil.renderOrder = 1; veil.raycast = function () {}; mesh.add(veil); }      // un piano senza luce propria non sa farsi ombra: gliela stende sopra un velo
        if (q.kind === 'H') mesh.renderOrder = 3; else if (tr) mesh.renderOrder = 2;
        if (q.fin === 'x' && q.kind === 'L' && SHINE && !LITE && !cuts) { var gl = new T.Mesh(geo, SHINE); gl.renderOrder = 2; gl.raycast = function () {}; mesh.add(gl); }
        mesh.userData.tag = q.tag; mesh.userData.det = q.det; mesh.userData.base = q.opacity;
        parent.add(mesh); self.tagged.push(mesh);
        if (q.tag && q.kind !== 'H') {
          geo.computeBoundingBox();
          var gb = geo.boundingBox; if (parent !== self.root) { parent.updateWorldMatrix(true, false); gb = gb.clone().applyMatrix4(parent.matrixWorld); }      // un gruppo spostato, girato o ingrandito porta con sé la sua scatola
          mesh.userData.bb = gb.clone();
          if (q.det !== 1) (self.boxes[q.tag] || (self.boxes[q.tag] = new T.Box3())).union(gb);
          if (q.det) (self.boxesDet[q.tag] || (self.boxesDet[q.tag] = new T.Box3())).union(gb);
        }
      }
      if (q.lines.length) {
        geo = new T.BufferGeometry(); geo.setAttribute('position', new T.Float32BufferAttribute(q.lines, 3));
        mesh = new T.LineSegments(geo, dress(new T.LineBasicMaterial({ color: q.color, transparent: q.opacity < 1, opacity: q.opacity })));
        mesh.userData.tag = q.tag; mesh.userData.det = q.det; mesh.userData.base = q.opacity;
        parent.add(mesh); self.tagged.push(mesh);
      }
    });
  }
  function register(g, hole, cls) {
    if (hole) { (self.holes[hole] = self.holes[hole] || []).push(g); g.visible = false; }
    if (cls) (self.classes[cls] = self.classes[cls] || []).push(g);
  }
  this.root = new T.Group(); this.scene.add(this.root);
  buildGroup(def.ops, this.root, null);

  // il piano di lavoro: la sua griglia e la sfumatura verso lo sfondo
  if (this.world) {
    var tile = { mat: 40, blue: 20, cad: 10 }[this.world.kind], size = 1800;
    var gt = gridTex(this.world.kind, def.ink); gt.repeat.set(size / tile, size / tile);
    var fl = new T.Mesh(new T.PlaneGeometry(size, size), new T.MeshBasicMaterial({ map: gt, transparent: true, depthWrite: false }));
    fl.position.set(def.center[0], def.center[1], this.world.z); fl.renderOrder = -2; this.scene.add(fl);
    var fd = new T.Mesh(new T.PlaneGeometry(size, size), new T.MeshBasicMaterial({ map: fadeTex(def.edge), transparent: true, depthWrite: false }));
    fd.position.set(def.center[0], def.center[1], this.world.z + 0.01); fd.renderOrder = -1; this.scene.add(fd);
    this.floor = fl;
    if (SHADE) { var ct = new T.Mesh(new T.PlaneGeometry(size, size), SHM); ct.position.set(def.center[0], def.center[1], this.world.z + 0.02); ct.receiveShadow = true; ct.renderOrder = -1.5; ct.raycast = function () {}; this.scene.add(ct); }
  }
  // i trattini della corrente: perline che scorrono lungo il filo
  var beadGeo = new T.SphereGeometry(1.12, 10, 8), beadMat = new T.MeshBasicMaterial({ color: BEAD });
  this.beadGeo = null;
  this.build = buildGroup;
  this.bead = function (f) {
    f.n = Math.max(2, Math.floor(f.path.len / (5.2 * (f.gap || 1))));
    f.mesh = new T.InstancedMesh(beadGeo, beadMat, f.n);
    f.mesh.frustumCulled = false; f.mesh.userData.tag = f.tag; f.parent.add(f.mesh); self.tagged.push(f.mesh);
  };
  this.flows.forEach(this.bead);
  for (var id in (def.anchors || {})) this.anchors[id] = V(def.anchors[id]);
  this.look(0);
}
Model.prototype.look = function (from) {                  // chi si vede: tutta la scena, oppure il solo pezzo isolato (col suo modello ricco, se ne ha uno)
  var tag = this.focusTag, hasDet = tag && this.boxesDet[tag], i, o, t, dt;
  for (i = from || 0; i < this.tagged.length; i++) {
    o = this.tagged[i]; t = o.userData.tag; dt = o.userData.det | 0;
    o.visible = tag ? (t === tag && (hasDet ? dt > 0 : dt !== 1)) : dt !== 1;
  }
};
Model.prototype.wake = function (g) {                     // costruisce adesso un gruppo lasciato per dopo
  var kids = g.userData.todo, t0 = this.tagged.length, f0 = this.flows.length, i;
  if (!kids) return;
  g.userData.todo = null;
  this.build(kids, g, g); CAST = true;
  for (i = f0; i < this.flows.length; i++) this.bead(this.flows[i]);
  this.look(t0);
};
Model.prototype.set = function (vals) {
  var name, i, v, list, now = performance.now(), woke = true;
  while (woke) {                                         // prima di tutto: quello che sta per accendersi e non è ancora stato costruito
    woke = false;
    for (name in this.holes) if ((+vals[name] || 0) > 0.001) { list = this.holes[name]; for (i = 0; i < list.length; i++) if (list[i].userData.todo) { this.wake(list[i]); woke = true; } }
  }
  for (name in this.holes) {
    v = +vals[name] || 0; list = this.holes[name];
    for (i = 0; i < list.length; i++) { if (list[i].visible !== (v > 0.001)) { list[i].visible = v > 0.001; CAST = true; } fadeTo(list[i], v); }
  }
  for (name in this.classes) {
    v = vals[name] || ''; list = this.classes[name];
    if (v === 'pop' && this.vals[name] !== 'pop') for (i = 0; i < list.length; i++) this.pops.push({ g: list[i], t0: now });
    if (v !== this.vals[name]) { CAST = true; for (i = 0; i < list.length; i++) { list[i].userData.blink = v === 'blink'; if (v !== 'blink') list[i].userData.off = false; } }
    this.vals[name] = v;
  }
  for (i = 0; i < this.drives.length; i++) {
    var d = this.drives[i]; d.z = d.lift ? +vals[d.lift] || 0 : 0; d.k = d.grow ? +vals[d.grow] || 1 : 1;
    if (this.snap) { d.g.position.z = d.z; d.g.scale.z = d.k; }
  }
  this.snap = false;
};
function fadeTo(g, v) {                                  // un'opacità a metà vale solo per i pezzi che stanno da soli nel loro gruppo
  // da opaco a trasparente (e ritorno) il materiale cambia programma: va detto, o il pezzo resterebbe pieno anche a opacità bassa
  if (v <= 0.001) return;
  g.children.forEach(function (m) { if (m.material && m.userData.base != null && !m.isInstancedMesh) { var o = m.userData.base * Math.min(1, v); if (m.material.opacity !== o) { m.material.opacity = o; if (!m.userData.alpha && m.material.transparent !== (o < 1)) { m.material.transparent = o < 1; m.material.needsUpdate = true; } } } else if (m.isSprite) m.material.opacity = Math.min(1, v); });
}
Model.prototype.tick = function (now, dt) {
  var i, f, k, moving = false, p = new T.Vector3();
  for (i = this.pops.length - 1; i >= 0; i--) {
    var a = this.pops[i], t = (now - a.t0) / 650;
    if (t >= 1) { a.g.position.z = 0; this.pops.splice(i, 1); }
    else { var e = 1 - Math.pow(1 - t, 3); a.g.position.z = 30 * (1 - e) * (1 + 0.25 * Math.sin(t * 9) * (1 - t)); }
    moving = true; this.shifted = true; CAST = true;
  }
  for (var name in this.classes) { var list = this.classes[name]; for (i = 0; i < list.length; i++) if (list[i].userData.blink) { list[i].userData.off = (now % 1000) > 500; moving = true; CAST = true; } }
  var ease = 1 - Math.exp(-dt / 130);                     // i gruppi guidati vanno tutti con lo stesso passo (chi sta sopra resta appoggiato a chi cresce sotto), salvo chi ne chiede uno suo
  for (i = 0; i < this.drives.length; i++) {
    var d = this.drives[i], gz = d.g.position.z, gk = d.g.scale.z, es = d.tau ? 1 - Math.exp(-dt / d.tau) : ease;
    if (Math.abs(d.z - gz) < 0.01 && Math.abs(d.k - gk) < 0.002) { if (gz !== d.z || gk !== d.k) { d.g.position.z = d.z; d.g.scale.z = d.k; moving = true; this.shifted = true; CAST = true; } continue; }
    d.g.position.z = gz + (d.z - gz) * es; d.g.scale.z = gk + (d.k - gk) * es; moving = true; this.shifted = true; CAST = true;
  }
  for (i = 0; i < this.flows.length; i++) {
    f = this.flows[i];
    if (!shown(f.mesh)) continue;
    var off = (now * 0.0105) % (f.path.len / f.n);
    for (k = 0; k < f.n; k++) { pointAt(f.path, (k * f.path.len / f.n + off) % f.path.len, p); M4.makeTranslation(p.x, p.y, p.z); f.mesh.setMatrixAt(k, M4); }
    f.mesh.instanceMatrix.needsUpdate = true; moving = true;
  }
  return moving;
};
Model.prototype.focus = function (tag) {
  tag = tag || null;
  if (tag === this.focusTag) return false;
  while (tag && this.asleep.length) this.wake(this.asleep.pop());      // i modelli ricchi dei pezzi nascono la prima volta che se ne isola uno
  this.focusTag = tag; CAST = true;
  this.look(0);
  return true;
};
var BX = new T.Box3();
Model.prototype.boxOf = function (tag) {
  var b = this.boxesDet[tag], i, o, p, ok, live = null;
  if (!b) {                                              // senza modello ricco: la scatola di ciò che si vede adesso, cioè dei pezzi i cui gruppi sono accesi
    for (i = 0; i < this.tagged.length; i++) {
      o = this.tagged[i];
      if (o.userData.tag !== tag || !o.userData.bb || (o.userData.det | 0) === 1) continue;
      for (ok = true, p = o.parent; p && ok; p = p.parent) if (!p.visible) ok = false;
      if (ok) { o.updateWorldMatrix(true, false); (live || (live = new T.Box3())).union(BX.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld)); }
    }
    b = live || this.boxes[tag];
  }
  return b ? { lo: [b.min.x, b.min.y, b.min.z], hi: [b.max.x, b.max.y, b.max.z] } : null;
};
Model.prototype.walls = function (cam) {                 // un muro tra te e la stanza si fa quasi trasparente
  var ws = this.def.walls, i, j, o, hide;
  for (i = 0; i < this.shelves.length; i++) if (this.shelves[i].g.visible !== (cam.z > this.shelves[i].z)) { this.shelves[i].g.visible = cam.z > this.shelves[i].z; CAST = true; }
  if (!ws || this.focusTag) return;
  for (i = 0; i < ws.length; i++) {
    hide = cam.getComponent(ws[i].axis) < ws[i].at;
    for (j = 0; j < this.tagged.length; j++) { o = this.tagged[j]; if (o.userData.tag === ws[i].tag && o.material && o.userData.ghost !== hide) { o.userData.ghost = hide; CAST = true; o.castShadow = SHADE && !hide && !!o.receiveShadow; o.material.transparent = hide; o.material.opacity = hide ? 0.1 : 1; o.material.depthWrite = !hide; o.material.needsUpdate = true; if (o.children.length) o.children[0].visible = !hide; } }
  }
};
function shown(o) { while (o) { if (!o.visible || o.userData.off) return false; o = o.parent; } return true; }

// ------------------------------------------------------------------ canvas, camera, gesti
var renderer = null, canvas = null, camera = null, rafId = 0, last = 0;
var cur = null;                                          // { host, model, opts, cam... }
function ensure() {
  if (renderer) return true;
  try {
    canvas = document.createElement('canvas');
    canvas.setAttribute('aria-hidden', 'true');
    canvas.style.cssText = 'position:absolute;left:0;top:0;width:100%;height:100%;display:block;touch-action:none;outline:none';
    renderer = new T.WebGLRenderer({ canvas: canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
    renderer.setClearColor(0x000000, 0);
    renderer.localClippingEnabled = true;                // i gruppi con op.clip mostrano solo quello che sta da una parte del loro piano
    renderer.outputEncoding = T.sRGBEncoding;
    // la resa leggera (ombre disegnate, luce semplice) dove quella piena sarebbe troppo lenta: schede grafiche vecchie, o un computer che disegna senza scheda grafica
    var gpu = ''; try { var gl = renderer.getContext(), ext = gl.getExtension('WEBGL_debug_renderer_info'); gpu = ext ? String(gl.getParameter(ext.UNMASKED_RENDERER_WEBGL)) : ''; } catch (e2) {}
    LITE = !window.__lovFull && (!!window.__lovLite || renderer.capabilities.isWebGL2 === false || /swiftshader|llvmpipe|softpipe|software/i.test(gpu));
    SHADE = !LITE;
    renderer.shadowMap.enabled = SHADE; renderer.shadowMap.type = T.PCFShadowMap; renderer.shadowMap.autoUpdate = false;
    ENV = LITE ? null : studio(); rig();
    camera = new T.PerspectiveCamera(30, 1, 8, 6000);
    wire();
    L3.ok = true;
  } catch (e) { renderer = null; L3.ok = false; }
  return L3.ok;
}
function modelOf(name) {
  var d = L3.defs[name];
  if (!d) return null;
  if (!d.model) d.model = new Model(d);
  return d.model;
}
function dirOf(az, pol, out) { return out.set(Math.sin(pol) * Math.cos(az), Math.sin(pol) * Math.sin(az), Math.cos(pol)); }
function fitDist(lo, hi, az, pol, w, h, top, bottom, side) {   // la distanza a cui il solido lo..hi sta nella parte libera dello schermo (side: i pixel coperti ai lati)
  var c = new T.Vector3((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2), d = dirOf(az, pol, new T.Vector3());
  var right = new T.Vector3().crossVectors(new T.Vector3(0, 0, 1), d).normalize(), up = new T.Vector3().crossVectors(d, right).normalize();
  var mx = 0, my = 0, i, p = new T.Vector3();
  for (i = 0; i < 8; i++) { p.set(i & 1 ? hi[0] : lo[0], i & 2 ? hi[1] : lo[1], i & 4 ? hi[2] : lo[2]).sub(c); mx = Math.max(mx, Math.abs(p.dot(right))); my = Math.max(my, Math.abs(p.dot(up))); }
  var band = Math.max(60, h - top - bottom), tan = Math.tan(camera.fov * DEG / 2);
  var need = Math.max(my / (band / h), mx / (Math.max(60, w - (side || 0)) / h));      // metà altezza del quadro che serve, in unità
  return { c: c, dist: need / tan / 0.84 };
}
function place() {
  if (!cur) return;
  var c = cur, d = dirOf(c.az, c.pol, new T.Vector3());
  camera.position.copy(c.tgt).addScaledVector(d, c.dist);
  camera.up.set(0, 0, 1); camera.lookAt(c.tgt);
  camera.aspect = c.w / c.h;
  camera.setViewOffset(c.w, c.h, (c.right - c.left) / 2, -(c.top - c.bottom) / 2, c.w, c.h);      // la scena sta al centro della parte libera
  camera.updateMatrixWorld();
}
var QUAL = 1, slow = 0, FIXED = false, NCAST = 0;                                  // la finezza del disegno scende se i fotogrammi arrivano lenti
function resize() {
  var c = cur, r = c.host.getBoundingClientRect(), pr = Math.min(2, window.devicePixelRatio || 1);
  pr = Math.min(pr, Math.sqrt(4e6 / Math.max(1, r.width * r.height))) * QUAL;      // su schermi grandi mai più di quattro milioni di pixel, meno se il dispositivo fatica
  var w = Math.max(1, c.host.clientWidth), h = Math.max(1, c.host.clientHeight);
  var bw = Math.max(1, Math.round(r.width * pr)), bh = Math.max(1, Math.round(r.height * pr));
  if (KEY && SHADE && QUAL < 0.75 && KEY.shadow.mapSize.x > 1024) { KEY.shadow.mapSize.set(1024, 1024); if (KEY.shadow.map) { KEY.shadow.map.dispose(); KEY.shadow.map = null; } }      // un dispositivo che fatica: ombre meno fini
  if (canvas.width !== bw || canvas.height !== bh) { renderer.setSize(bw, bh, false); c.dirty = true; }      // cambiare misura svuota il canvas: va ridisegnato, anche se niente si muove
  if (c.w !== w || c.h !== h) { c.w = w; c.h = h; refit(false); }
}
function home(def, fx, k) { return fx && fx[k] != null ? fx[k] : def[k] != null ? def[k] : k === 'az' ? 45 : 54.74; }   // l'angolo da cui si guarda: quello dell'inquadratura, o quello della scena
function refit(jump) {                                   // ricalcola la distanza giusta per quello che si guarda
  var c = cur, m = c.model, f;
  var fb = m.focusTag ? m.boxOf(m.focusTag) : null;
  if (fb) f = fitDist(fb.lo, fb.hi, c.gaz, c.gpol, c.w, c.h, c.top, c.bottom + 8, c.left + c.right);
  else { var fx = (c.fitName && m.def.fits && m.def.fits[c.fitName]) || m.def; f = fitDist(fx.lo, fx.hi, home(m.def, fx, 'az') * DEG, home(m.def, fx, 'pol') * DEG, c.w, c.h, c.top, c.bottom, c.left + c.right); }
  c.fit = f.dist; c.gtgt = f.c; c.gdist = f.dist * (c.zoom || 1);
  if (fb) shade(fb.lo, fb.hi); else { var sx = (c.fitName && m.def.fits && m.def.fits[c.fitName]) || m.def; shade(sx.lo, sx.hi); }
  if (jump) { c.tgt.copy(c.gtgt); c.dist = c.gdist; c.az = c.gaz; c.pol = c.gpol; }
}
function frame(now) {
  rafId = requestAnimationFrame(frame);
  if (!cur || document.hidden) return;
  var raw = now - last, dt = Math.min(60, raw) || 16; last = now;
  var c = cur, k = 1 - Math.exp(-dt / 110);
  resize();
  if (c.opts.spin && !c.down && now - c.touched > 2500) c.gaz += dt * 0.00007;
  var moving = Math.abs(c.gaz - c.az) + Math.abs(c.gpol - c.pol) > 1e-4 || Math.abs(c.gdist - c.dist) > 0.05 || c.gtgt.distanceToSquared(c.tgt) > 0.01;
  c.az += (c.gaz - c.az) * k; c.pol += (c.gpol - c.pol) * k; c.dist += (c.gdist - c.dist) * k; c.tgt.lerp(c.gtgt, k);
  var anim = c.model.tick(now, dt);
  if (c.model.shifted) { c.model.shifted = false; if (c.model.focusTag) refit(false); }      // un pezzo isolato che si muove (il magnete che cade) resta inquadrato
  if (!(moving || anim || c.dirty)) { slow = 0; return; }
  if (raw > 50 && raw < 400 && !FIXED) { if (++slow > 12) { if (QUAL > 0.5) QUAL = Math.max(0.5, QUAL * 0.8); else if (KEY && KEY.castShadow && slow > 40) { KEY.castShadow = false; CAST = true; } slow = QUAL > 0.5 ? 0 : slow; } } else if (raw < 34) slow = 0;      // un dispositivo che fatica: prima meno pixel, poi niente ombre
  c.dirty = false; c.fresh = false;
  place();
  c.model.walls(camera.position);
  if (RIG && RIG.parent !== c.model.scene) { c.model.scene.add(RIG); CAST = true; }
  if (SHADE && CAST) { renderer.shadowMap.needsUpdate = true; CAST = false; NCAST++; }
  renderer.render(c.model.scene, camera);
  pins();
}
var PV = new T.Vector3();
function pins() {
  var c = cur; if (!c || !c.pins) return;
  var els = c.pins.querySelectorAll('[data-at]'), i, el, a, ride = c.model.def.ride, rd;
  for (i = 0; i < els.length; i++) {
    el = els[i]; a = c.model.anchors[el.getAttribute('data-at')];
    if (!a) { el.style.display = 'none'; continue; }
    PV.copy(a); rd = ride && ride[el.getAttribute('data-at')]; if (rd && c.model.dyn[rd]) PV.z += c.model.dyn[rd].position.z;
    PV.project(camera);
    if (PV.z > 1 || Math.abs(PV.x) > 1.15 || Math.abs(PV.y) > 1.15) { el.style.display = 'none'; continue; }
    el.style.display = '';
    el.style.transform = 'translate3d(' + ((PV.x * 0.5 + 0.5) * c.w).toFixed(1) + 'px,' + ((-PV.y * 0.5 + 0.5) * c.h).toFixed(1) + 'px,0)';
  }
}
// gesti: un dito gira; due dita avvicinano e spostano; col mouse la rotella avvicina e il tasto destro (o maiuscolo) sposta
function panBy(dx, dy) {                                 // sposta il punto guardato lungo il piano d'appoggio
  var c = cur, d = dirOf(c.az, c.pol, new T.Vector3()), right = new T.Vector3().crossVectors(new T.Vector3(0, 0, 1), d).normalize();
  var fwd = new T.Vector3(-d.x, -d.y, 0); if (fwd.lengthSq() < 1e-6) fwd.set(0, 1, 0); fwd.normalize();
  var upp = 2 * c.dist * Math.tan(camera.fov * DEG / 2) / c.h, v = right.multiplyScalar(-dx * upp).addScaledVector(fwd, dy * upp / Math.max(0.35, Math.cos(c.pol)));
  var b = c.model.focusTag ? c.model.boxOf(c.model.focusTag) : (c.fitName && c.model.def.fits && c.model.def.fits[c.fitName]) || c.model.def;
  c.gtgt.add(v);
  if (b) { c.gtgt.x = Math.max(b.lo[0], Math.min(b.hi[0], c.gtgt.x)); c.gtgt.y = Math.max(b.lo[1], Math.min(b.hi[1], c.gtgt.y)); }
  c.tgt.x = c.gtgt.x; c.tgt.y = c.gtgt.y;
}
var ptr = {};
function onDown(e) {
  if (!cur) return;
  ptr[e.pointerId] = { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t: performance.now(), pan: e.pointerType === 'mouse' && (e.button === 2 || e.button === 1 || e.shiftKey) };
  cur.down = true; cur.touched = performance.now();
  try { canvas.setPointerCapture(e.pointerId); } catch (x) {}
  var ids = Object.keys(ptr), o = cur.opts, a, id;
  if (ids.length > 1) { for (id in ptr) letGo(ptr[id], null, true); return; }                          // un secondo dito: non si trascina più, si avvicina
  if (o.onGrab && !ptr[e.pointerId].pan) { a = aim(e); ptr[e.pointerId].grab = o.onGrab(a.tag, a.pt, a.ray, e.pointerType) || null; }
}
function letGo(p, pt, off) { var g = p && p.grab; if (!g) return false; p.grab = null; if (p.live && cur && cur.opts.onDrop) cur.opts.onDrop(g, pt, !!off); return !!p.live; }
function onMove(e) {
  var p = ptr[e.pointerId]; if (!p || !cur) return;
  var ids = Object.keys(ptr), c = cur, sc = c.host.getBoundingClientRect().width / c.w || 1;
  if (p.grab) {
    if (!p.live && Math.hypot(e.clientX - p.x0, e.clientY - p.y0) < 6) return;                          // finché non si muove davvero è un tocco
    p.live = true; c.touched = performance.now(); c.opts.onDrag(p.grab, aim(e, true).pt, e); return;
  }
  if (ids.length === 1 && p.pan) panBy((e.clientX - p.x) / sc, (e.clientY - p.y) / sc);
  else if (ids.length === 1) {
    c.gaz -= (e.clientX - p.x) / sc * 0.0085; c.gpol = Math.max(c.polMin, Math.min(c.polMax, c.gpol - (e.clientY - p.y) / sc * 0.0065));
  } else if (ids.length === 2) {
    var o = ptr[ids[0] == e.pointerId ? ids[1] : ids[0]];
    var d0 = Math.hypot(p.x - o.x, p.y - o.y), d1 = Math.hypot(e.clientX - o.x, e.clientY - o.y);
    if (d0 > 8) zoomBy(d0 / d1);
    panBy((e.clientX - p.x) / sc / 2, (e.clientY - p.y) / sc / 2);
  }
  p.x = e.clientX; p.y = e.clientY; c.touched = performance.now(); c.dirty = true;
}
function onUp(e) {
  var p = ptr[e.pointerId]; delete ptr[e.pointerId];
  if (!cur) return;
  cur.down = Object.keys(ptr).length > 0;
  if (p && p.grab && letGo(p, e.type === 'pointerup' ? aim(e, true).pt : null, e.type !== 'pointerup')) return;
  if (p && !p.pan && e.type === 'pointerup' && Math.hypot(e.clientX - p.x0, e.clientY - p.y0) < 7 && performance.now() - p.t < 450) tap(e);
}
function zoomBy(f) { var c = cur; c.zoom = Math.max(0.3, Math.min(1.7, (c.zoom || 1) * f)); c.gdist = c.fit * c.zoom; c.dirty = true; c.touched = performance.now(); }
function onWheel(e) { if (!cur) return; e.preventDefault(); zoomBy(Math.exp(e.deltaY * 0.0012)); }
var RC = new T.Raycaster(), NDC = new T.Vector2();
function aim(e, flat) {                                  // che cosa c'è sotto il dito: il pezzo, il punto sul piano d'appoggio, il raggio; flat: solo il punto
  var c = cur, r = canvas.getBoundingClientRect();
  NDC.set((e.clientX - r.left) / r.width * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
  RC.setFromCamera(NDC, camera);
  var hits = flat ? [] : RC.intersectObject(c.model.root, true), i, o, picked = null;
  for (i = 0; i < hits.length; i++) {
    o = hits[i].object;
    if (o.isSprite || o.isLine || o.isLineSegments || o.isInstancedMesh || !shown(o) || o.userData.ghost || (o.material && o.material.opacity < 0.5)) continue;
    if (!o.userData.tag) continue;
    if (o.userData.tag.charAt(0) !== '~') picked = o.userData.tag;
    break;                                               // un muro davanti ferma il tocco
  }
  var z = c.opts.planeZ || 0, d = RC.ray.direction, o3 = RC.ray.origin, t = Math.abs(d.z) > 1e-6 ? (z - o3.z) / d.z : -1;
  return { tag: picked, pt: t > 0 ? { x: o3.x + d.x * t, y: o3.y + d.y * t } : null, ray: { o: [o3.x, o3.y, o3.z], d: [d.x, d.y, d.z] } };
}
function tap(e) {
  var c = cur, a;
  if (!c.opts.onPick && !c.opts.onTap) return;
  a = aim(e);
  if (a.tag && c.opts.onPick) c.opts.onPick(a.tag);
  if (c.opts.onTap) c.opts.onTap(a.tag, a.pt, a.ray);
}

// ------------------------------------------------------------------ quello che usano le schermate
// host: l'elemento che ospita il canvas; pins: il contenitore dei punti toccabili; opts: { top, bottom, spin, onPick }
L3.mount = function (host, name, pinsEl, opts) {
  if (!ensure()) return false;
  var model = modelOf(name);
  if (!model) return false;
  opts = opts || {};
  var same = cur && cur.model === model && cur.host === host;
  var A0 = (model.def.az == null ? 45 : model.def.az) * DEG, P0 = (model.def.pol == null ? 54.74 : model.def.pol) * DEG;
  if (!same) {
    var keep = cur && cur.model === model ? cur : null;
    cur = { host: host, model: model, opts: opts, w: 0, h: 0, top: opts.top || 0, bottom: opts.bottom || 0, left: (L3.pad || {}).left || 0, right: (L3.pad || {}).right || 0, zoom: 1, down: false, touched: 0, dirty: true,
      az: keep ? keep.az : A0, pol: keep ? keep.pol : P0, gaz: keep ? keep.gaz : A0, gpol: keep ? keep.gpol : P0,
      dist: 400, gdist: 400, tgt: new T.Vector3(), gtgt: new T.Vector3(), polMin: (opts.polMin || 12) * DEG, polMax: (opts.polMax || 86) * DEG, fit: 400 };
    if (canvas.parentNode !== host) host.appendChild(canvas);
    model.snap = true; cur.fresh = true;
    cur.w = Math.max(1, host.clientWidth); cur.h = Math.max(1, host.clientHeight);
    refit(true);
  } else { cur.opts = opts; cur.top = opts.top || 0; cur.bottom = opts.bottom || 0; }
  cur.pins = pinsEl || null; cur.dirty = true;
  if (!rafId) { last = performance.now(); rafId = requestAnimationFrame(frame); }
  return true;
};
function scrap(model) {
  model.scene.traverse(function (o) {
    if (o.geometry && o.geometry !== model.beadGeo) o.geometry.dispose();
    if (o.isInstancedMesh) o.dispose();                  // le posizioni dei pezzi in serie stanno in una memoria a parte
    var m = o.material;
    if (m && !m.userData.shared) { if (m.map && !m.map.userData.shared) m.map.dispose(); m.dispose(); }
  });
}
L3.show = function (host, def, pinsEl, opts) {
  if (!ensure()) return false;
  var old = cur && cur.host === host && cur.model.def.live ? cur : null;
  def.live = true;
  var model = new Model(def);
  if (old) {
    var was = old.model.def, grew = was.hi[2] !== def.hi[2] || was.lo[2] !== def.lo[2] || was.hi[0] !== def.hi[0] || was.hi[1] !== def.hi[1];
    scrap(old.model); old.model = model; old.opts = opts || {}; if (!model.focusTag) { old.polMin = (old.opts.polMin || 12) * DEG; old.polMax = (old.opts.polMax || 86) * DEG; } old.pins = pinsEl || null; old.dirty = true;
    if (grew) { refit(false); old.gpol = Math.max(old.polMin, Math.min(old.polMax, (def.pol == null ? 54.74 : def.pol) * DEG)); }   // il banco è diventato più alto o più basso: la camera si riadatta piano
    return true;
  }
  if (L3.defs.__live && L3.defs.__live.model && !(cur && cur.model === L3.defs.__live.model)) scrap(L3.defs.__live.model);
  L3.defs.__live = def; def.model = model;
  return L3.mount(host, '__live', pinsEl, opts);
};
L3.set = function (vals) { if (cur) { cur.model.set(vals); cur.dirty = true; } };
L3.focus = function (tag) {
  if (!cur || !cur.model.focus(tag)) return;
  var c = cur;
  c.zoom = 1;
  if (tag) { c.polMin = 4 * DEG; c.polMax = 176 * DEG; } else { c.polMin = (c.opts.polMin || 12) * DEG; c.polMax = (c.opts.polMax || 86) * DEG; c.gpol = Math.max(c.polMin, Math.min(c.polMax, c.gpol)); }
  refit(false); c.dirty = true;
};
L3.fit = function (name) {                               // cambia l'inquadratura: una di quelle con nome della scena, o quella di sempre
  name = name || null;
  if (!cur || (cur.fitName || null) === name) return;
  var c = cur, d = c.model.def, fits = d.fits || {}, was = fits[c.fitName] || null, now = fits[name] || null;
  c.fitName = name; c.zoom = 1;
  if ((now && now.az != null) || (was && was.az != null)) {  // un'inquadratura col suo punto di vista gira la scena; lasciandola, si torna a quello di sempre
    var a = home(d, now, 'az') * DEG;
    c.gaz = a + Math.round((c.az - a) / (2 * Math.PI)) * 2 * Math.PI; c.gpol = Math.max(c.polMin, Math.min(c.polMax, home(d, now, 'pol') * DEG));
  }
  refit(!!c.fresh); c.dirty = true;
};
L3.move = function (name, x, y, z) { var g = cur && cur.model.dyn[name]; if (g && (g.position.x !== x || g.position.y !== y || g.position.z !== z)) { g.position.set(x, y, z); cur.dirty = true; CAST = true; } };   // sposta un gruppo che si muove da solo (il magnete che cade)
// su uno schermo largo gli strumenti stanno in una colonna a lato: L3.pad = { left, right } dice quanti pixel coprono
L3.repad = function () { if (cur) { var p = L3.pad || {}, l = p.left || 0, r = p.right || 0; if (cur.left !== l || cur.right !== r) { cur.left = l; cur.right = r; refit(true); cur.dirty = true; } } };
L3.write = function (name, txt) { var m = cur && cur.model.texts[name]; if (m && m.userData.write && m.userData.said !== txt) { m.userData.said = txt; m.userData.write(txt); cur.dirty = true; } };   // cambia una scritta senza ridisegnare il resto (il numero su uno strumento)
L3.turn = function (name, a) { var g = cur && cur.model.dyn[name]; if (g && g.rotation.z !== a) { g.rotation.z = a; cur.dirty = true; CAST = true; } };   // fa girare un gruppo attorno al suo perno
L3.clip = function (name, x) { var l = cur && cur.model.clips[name], i; if (l) { CAST = true; for (i = 0; i < l.length; i++) l[i].constant = x == null ? 1e6 : -l[i].normal.x * x; cur.dirty = true; } };   // il gruppo si vede solo da una parte di x; senza x, tutto
L3.tint = function (name, col) { var l = cur && cur.model.paints[name], i; if (l) { for (i = 0; i < l.length; i++) l[i].color.set(col); cur.dirty = true; } };   // cambia colore a un gruppo con op.paint
L3.count = function (name, n) { var m = cur && cur.model.many[name]; if (m && m.count !== n) { CAST = true; m.count = Math.max(0, Math.min(m.userData.all, n)); m.visible = m.count > 0; cur.dirty = true; } };
L3.sticks = function (name, segs, rad) {                      // segs: [x0, y0, z0, x1, y1, z1]
  var m = cur && cur.model.many[name], i, q, r, n, d = new T.Vector3(), X = new T.Vector3(1, 0, 0), k, mt = new T.Matrix4(), sc = new T.Vector3(), ps = new T.Vector3(), qt = new T.Quaternion();
  if (!m) return;
  r = rad || m.userData.r; n = Math.min(segs.length, m.instanceMatrix.count);
  for (i = 0; i < n; i++) {
    q = segs[i]; d.set(q[3] - q[0], q[4] - q[1], q[5] - q[2]); k = Math.max(1e-4, d.length()); qt.setFromUnitVectors(X, d.divideScalar(k));
    mt.compose(ps.set((q[0] + q[3]) / 2, (q[1] + q[4]) / 2, (q[2] + q[5]) / 2), qt, m.userData.flat ? sc.set(k, 2 * r, m.userData.flat) : sc.set(k, r, r)); m.setMatrixAt(i, mt);
  }
  m.count = n; m.instanceMatrix.needsUpdate = true; cur.dirty = true;
};
L3.goTo = function (az, pol, zoom) {                     // gira piano fino a un punto di vista
  if (!cur) return; var c = cur, a;
  if (az != null) { a = az * DEG; c.gaz = a + Math.round((c.az - a) / (2 * Math.PI)) * 2 * Math.PI; }
  if (pol != null) c.gpol = Math.max(c.polMin, Math.min(c.polMax, pol * DEG));
  if (zoom) { c.zoom = zoom; c.gdist = c.fit * zoom; }
  c.dirty = true;
};
L3.pose = function () { return cur ? { az: cur.gaz / DEG, pol: cur.gpol / DEG, zoom: cur.zoom || 1 } : null; };
L3.bands = function (top, bottom) { if (cur && (cur.top !== top || cur.bottom !== bottom)) { cur.top = top; cur.bottom = bottom; refit(false); cur.dirty = true; } };   // cambia le fasce coperte sopra e sotto
L3.sync = function () { if (cur) { place(); pins(); cur.dirty = true; } };
L3.reset = function () { if (cur) { var d = cur.model.def, fx = (d.fits || {})[cur.fitName], a0 = home(d, fx, 'az') * DEG; cur.gaz = a0 + Math.round((cur.az - a0) / (2 * Math.PI)) * 2 * Math.PI; cur.gpol = home(d, fx, 'pol') * DEG; cur.zoom = 1; refit(false); cur.dirty = true; } };
L3.unmount = function (host) {
  if (cur && (!host || cur.host === host)) { cur = null; if (canvas && canvas.parentNode) canvas.parentNode.removeChild(canvas); }
};
L3.project = function (x, y, z) {                        // dove cade sullo schermo un punto della scena (per le prove)
  if (!cur) return null;
  place(); PV.set(x, y, z).project(camera);
  var r = canvas.getBoundingClientRect();
  return { x: r.left + (PV.x * 0.5 + 0.5) * r.width, y: r.top + (-PV.y * 0.5 + 0.5) * r.height };
};
L3.quality = function (q) { QUAL = q; FIXED = true; if (cur) cur.dirty = true; };      // per le immagini e le prove: la finezza resta quella chiesta
L3.memory = function () { return renderer ? { geometries: renderer.info.memory.geometries, textures: renderer.info.memory.textures } : null; };      // per le prove: quanto occupa la scheda grafica
L3.debug = function () {
  if (!cur) return null;
  var said = {}, k; for (k in cur.model.texts) said[k] = cur.model.texts[k].userData.said;      // le scritte che cambiano (i numeri sugli strumenti), per le prove
  var at = {}; for (k in cur.model.dyn) at[k] = [cur.model.dyn[k].position.x, cur.model.dyn[k].position.y, cur.model.dyn[k].position.z];
  var lit = {}; for (k in cur.model.holes) lit[k] = cur.model.holes[k][0].visible ? 1 : 0;
  return { q: QUAL, shade: SHADE && !!(KEY && KEY.castShadow), env: !!ENV, lite: LITE, casts: NCAST, tx: cur.tgt.x, ty: cur.tgt.y, az: cur.az, pol: cur.pol, dist: cur.dist, w: cur.w, h: cur.h, fit: cur.fit, calls: renderer.info.render.calls, tris: renderer.info.render.triangles, said: said, at: at, lit: lit };
};
L3.view = function (az, pol, zoom) { if (cur) { if (az != null) cur.gaz = cur.az = az * DEG; if (pol != null) cur.gpol = cur.pol = pol * DEG; if (zoom) { cur.zoom = zoom; cur.gdist = cur.dist = cur.fit * zoom; } cur.dirty = true; } };
function wire() {
  canvas.addEventListener('pointerdown', onDown); canvas.addEventListener('pointermove', onMove);
  canvas.addEventListener('pointerup', onUp); canvas.addEventListener('pointercancel', onUp);
  canvas.addEventListener('wheel', onWheel, { passive: false });
  canvas.addEventListener('contextmenu', function (e) { e.preventDefault(); });
  canvas.addEventListener('dblclick', function () { L3.reset(); });
}
})();
