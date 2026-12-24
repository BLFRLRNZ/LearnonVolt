/* LearnOnVolt: il motore dell'app.
   Ogni schermata è un modello HTML con dei buchi {{ … }}, blocchi <sc-if> e <sc-for>, e una classe che ne calcola i valori.
   A ogni cambio di stato il modello viene steso di nuovo e il DOM vivo viene allineato al risultato, senza ricrearlo. */
(function () {
'use strict';

// ---------------------------------------------------------------- i progressi
var STORE = 'learnonvolt-v1';
var AVAIL = { circuiti: 12, elettricista: 10, pcb: 10 };      // lezioni pronte in ogni laboratorio
var DETOUR = { elettricista: { 6: '#/elettricista/deviatore' } };      // lezioni che hanno una schermata tutta loro
var mem = { labs: {}, tab: 0 };                             // copia in memoria: l'app funziona anche se salvare non è permesso
try { var d = JSON.parse(localStorage.getItem(STORE)); if (d && typeof d === 'object' && d.labs && typeof d.labs === 'object') { mem.labs = d.labs; mem.tab = d.tab | 0; } } catch (e) {}
function save() { try { localStorage.setItem(STORE, JSON.stringify(mem)); } catch (e) {} }
function rec(id) { var r = mem.labs[id]; if (!r || typeof r !== 'object') r = mem.labs[id] = { at: 0, far: 0 }; return r; }
function clamp(n, a, b) { n = +n; if (!(n === n)) n = a; return Math.max(a, Math.min(b, n | 0)); }

var LOV = window.LOV = {
  avail: function (id) { return AVAIL[id]; },
  at: function (id) { return clamp(rec(id).at, 0, AVAIL[id]); },            // la lezione da cui riprendere
  far: function (id) { return clamp(rec(id).far, 0, AVAIL[id] + 1); },      // la più avanti mai aperta (pronte + 1: tutte finite)
  done: function (id) { return Math.max(0, LOV.far(id) - 1); },             // lezioni completate
  reach: function (id, n) { var r = rec(id); r.at = clamp(n, 0, AVAIL[id]); r.far = Math.max(LOV.far(id), r.at); save(); },
  finish: function (id, n) { var r = rec(id); r.far = Math.max(LOV.far(id), clamp(n + 1, 0, AVAIL[id] + 1)); save(); },
  reset: function () { mem.labs = {}; save(); },
  tab: function (i) { if (i === undefined) return clamp(mem.tab, 0, 2); mem.tab = i; save(); },
  go: function (hash) { location.hash = hash; },
  // il colore attorno all'app (bordi, barra di stato): quello del mondo che si sta guardando
  tint: function (c) { if (LOV._tint === c) return; LOV._tint = c; document.documentElement.style.background = document.body.style.background = c;
    var m = document.querySelector('meta[name="theme-color"]'); if (m) m.setAttribute('content', c); },
  TALL: 750,                                                 // da questa altezza in su il banco libero mostra i pezzi su tre file
  logic: {}, parts: {}, screens: {}
};

// ---------------------------------------------------------------- dal modello all'albero
var TAG = /<(\/?)(sc-for|sc-if|lov-part)\b([^>]*)>/g;
function attr(head, name) { var m = new RegExp('(?:^|\\s)' + name + '="([^"]*)"').exec(head); return m ? m[1] : null; }
function hole(x) { var m = /\{\{([^}]*)\}\}/.exec(x || ''); return m ? m[1].trim() : null; }
function segments(s) {
  var out = [], last = 0, m, re = /\s(on[A-Z]\w*)="\{\{([^}]*)\}\}"|\s(disabled)="\{\{([^}]*)\}\}"|\{\{([^}]*)\}\}/g;
  while ((m = re.exec(s))) {
    if (m.index > last) out.push(s.slice(last, m.index));
    if (m[1]) out.push({ k: 1, ev: m[1].slice(2).toLowerCase(), p: m[2].trim().split('.') });
    else if (m[3]) out.push({ k: 2, n: m[3], p: m[4].trim().split('.') });
    else out.push({ k: 0, p: m[5].trim().split('.') });
    last = re.lastIndex;
  }
  if (last < s.length) out.push(s.slice(last));
  return out;
}
function compile(src) {
  var root = { kids: [] }, stack = [root], last = 0, m;
  function text(t) { if (t) stack[stack.length - 1].kids.push({ t: 0, segs: segments(t) }); }
  TAG.lastIndex = 0;
  while ((m = TAG.exec(src))) {
    text(src.slice(last, m.index)); last = TAG.lastIndex;
    if (m[1]) { stack.pop(); continue; }
    var node = m[2] === 'sc-for' ? { t: 1, list: hole(attr(m[3], 'list')).split('.'), as: attr(m[3], 'as'), kids: [] }
      : m[2] === 'sc-if' ? { t: 2, val: hole(attr(m[3], 'value')).split('.'), kids: [] }
      : { t: 3, name: attr(m[3], 'name'), w: hole(attr(m[3], 'with')), kids: [] };
    if (node.t === 3 && node.w) node.w = node.w.split('.');
    stack[stack.length - 1].kids.push(node); stack.push(node);
  }
  text(src.slice(last));
  return root;
}

// ---------------------------------------------------------------- dall'albero all'HTML
var ESC = { '&': '&amp;', '<': '&lt;', '"': '&quot;' };
function esc(x) { return String(x).replace(/[&<"]/g, function (c) { return ESC[c]; }); }
function get(scope, p) {
  if (p.length === 1) { if (p[0] === 'true') return true; if (p[0] === 'false') return false; }
  var v = scope;
  for (var i = 0; i < p.length; i++) { if (v == null) return undefined; v = v[p[i]]; }
  return v;
}
function render(node, scope, out, hs) {
  var kids = node.kids;
  for (var i = 0; i < kids.length; i++) {
    var n = kids[i];
    if (n.t === 0) {
      var sg = n.segs;
      for (var j = 0; j < sg.length; j++) {
        var q = sg[j];
        if (typeof q === 'string') { out.push(q); continue; }
        var v = get(scope, q.p);
        if (q.k === 0) { if (v != null && v !== false && typeof v !== 'function') out.push(esc(v)); }
        else if (q.k === 1) { if (typeof v === 'function') { hs.push(v); out.push(' data-on-' + q.ev + '="' + (hs.length - 1) + '"'); } }
        else if (v) out.push(' ' + q.n + '=""');
      }
    } else if (n.t === 2) { if (get(scope, n.val)) render(n, scope, out, hs); }
    else if (n.t === 1) {
      var list = get(scope, n.list) || [];
      for (var a = 0; a < list.length; a++) { var sub = Object.create(scope); sub[n.as] = list[a]; render(n, sub, out, hs); }
    } else { var part = LOV.parts[n.name]; if (part) render(part, n.w ? (get(scope, n.w) || {}) : scope, out, hs); }
  }
}

// ---------------------------------------------------------------- allinea il DOM vivo al nuovo HTML
function morph(live, next) {
  var a = live.firstChild, b = next.firstChild, bn, an;
  while (b) {
    bn = b.nextSibling;
    if (!a) live.appendChild(b);
    else if (a.nodeType !== b.nodeType || a.nodeName !== b.nodeName || (a.nodeType === 1 && a.getAttribute('data-keep') !== b.getAttribute('data-keep'))) {      // un contenitore tenuto da altri non si scambia con uno qualunque: si cambia tutto
      live.replaceChild(b, a); a = b.nextSibling; }
    else {
      if (a.nodeType === 1) {
        var bat = b.attributes, aat = a.attributes, i, nm;
        for (i = aat.length - 1; i >= 0; i--) { nm = aat[i].name; if (!b.hasAttribute(nm)) a.removeAttribute(nm); }
        for (i = 0; i < bat.length; i++) { nm = bat[i].name; if (a.getAttribute(nm) !== bat[i].value) a.setAttribute(nm, bat[i].value); }
        if (!a.hasAttribute('data-keep')) morph(a, b);      // data-keep: quello che c'è dentro è di qualcun altro (il canvas 3D)
      } else if (a.nodeValue !== b.nodeValue) a.nodeValue = b.nodeValue;
      a = a.nextSibling;
    }
    b = bn;
  }
  while (a) { an = a.nextSibling; live.removeChild(a); a = an; }
}

// ---------------------------------------------------------------- la classe base delle schermate
function DCLogic(props) { this.props = props || {}; this.state = {}; }
DCLogic.prototype.setState = function (p) {
  var s = {}, k;
  for (k in this.state) s[k] = this.state[k];
  if (typeof p === 'function') p = p(this.state);
  for (k in p) s[k] = p[k];
  this.state = s;
  if (this.__draw) this.__draw();
};
window.DCLogic = DCLogic;

// ---------------------------------------------------------------- schermate, percorsi, misure
var ROUTES = { '': 'home', 'circuiti': 'lab-circuiti', 'elettricista': 'lab-elettricista', 'pcb': 'lab-pcb',
  'elettricista/deviatore': 'deviatore', 'atlante': 'atlante', 'percorso': 'percorso', 'banco': 'banco', 'banco/breadboard': 'breadboard', 'banco/pcb': 'pcb-libera' };
var app, area, cur = null, handlers = [], H = 844;

// Tre impaginazioni. Telefono: la colonna da 390 punti di sempre. Tablet in piedi: la stessa, più larga e più grande.
// Schermo largo (tablet sdraiato, computer): la scena prende tutto lo schermo e gli strumenti stanno in una colonna a destra.
var PANEL = 384, GAP = 16;
function layout() {
  if (!area) return;
  var w = area.clientWidth, h = area.clientHeight;
  if (!w || !h) return;
  var k, dw, mode;
  if (w >= 560 && w >= h * 1.08) {
    mode = 'wide'; k = Math.min(1.5, Math.max(1, h / 780), w / 860);
    if (h / k < 450) k = Math.max(0.6, h / 450);
    dw = w / k;
  } else if (w >= 600) {
    mode = 'tall'; k = Math.max(1, Math.min(w / Math.max(540, Math.min(680, w / 1.4)), h / 700)); dw = w / k;
  } else { mode = 'phone'; k = Math.min(w / 390, h / 680); dw = 390; }
  H = h / k;
  app.style.width = dw.toFixed(2) + 'px';
  app.style.height = H.toFixed(2) + 'px';
  app.style.transform = 'translateX(' + ((w - dw * k) / 2).toFixed(2) + 'px) scale(' + k.toFixed(5) + ')';
  if (app.getAttribute('data-mode') !== mode) { app.setAttribute('data-mode', mode); document.body.setAttribute('data-mode', mode); }
  LOV.mode = mode;
  // il pannello dei pezzi del banco. Schermo largo: griglia intera, con filo e gomma a lato se la finestra è bassa. Telefono e tablet in piedi: due file, tre se resta posto alla scena
  var rows = mode === 'wide' ? (H < 700 ? 'lato' : 'griglia') : H >= LOV.TALL ? '3' : '2';
  if (app.getAttribute('data-rows') !== rows) app.setAttribute('data-rows', rows);
  app.style.setProperty('--dw', dw.toFixed(1) + 'px');
  if (window.LOV3D) { LOV3D.pad = mode === 'wide' ? { right: PANEL + 2 * GAP } : null; if (LOV3D.repad) LOV3D.repad(); }
}

function show(name, params) {
  var def = LOV.screens[name];
  if (!def) { location.replace('#/'); return; }
  var host = document.createElement('div');
  host.className = 'screen';
  host.setAttribute('tabindex', '-1');
  var comp = new LOV.logic[name](params);
  var tpl = document.createElement('template');
  var me = { def: def, fit: def.fit, host: host };
  function draw() {
    if (cur !== me) return;
    var out = [], hs = [];
    render(def.ast, comp.renderVals(), out, hs);
    tpl.innerHTML = out.join('');
    morph(host, tpl.content);
    handlers = hs;
    if (comp.afterDraw) comp.afterDraw(host);
  }
  comp.__draw = draw;
  if (window.LOV3D && LOV3D.unmount) LOV3D.unmount();
  cur = me;
  LOV.tint(def.edge);
  app.textContent = '';
  app.appendChild(host);
  document.title = def.title ? def.title + ' · LearnOnVolt' : 'LearnOnVolt';
  layout();
  draw();
  host.className = 'screen ' + (host.querySelector('.stage3d') ? 'staged' : 'listed');      // con la scena 3D oppure un elenco
  try { host.focus({ preventScroll: true }); } catch (e) {}
}

function route() {
  var h = location.hash.replace(/^#\/?/, ''), q = h.indexOf('?'), path = (q < 0 ? h : h.slice(0, q)).replace(/\/+$/, ''), params = {};
  if (q >= 0) h.slice(q + 1).split('&').forEach(function (kv) { var e = kv.indexOf('='); if (e > 0) { try { params[decodeURIComponent(kv.slice(0, e))] = decodeURIComponent(kv.slice(e + 1)); } catch (x) {} } });
  var dt = DETOUR[path];
  if (dt && params.pezzo == null) {                       // la lezione chiesta (o quella da cui riprendere) sta in un'altra schermata: si va là
    var n = params.lezione != null ? (params.lezione | 0) : LOV.at(path);
    if (dt[n] && (params.lezione == null || n <= LOV.far(path))) { location.replace(dt[n]); return; }
  }
  show(ROUTES.hasOwnProperty(path) ? ROUTES[path] : null, params);
}

function boot() {
  app = document.getElementById('app'); area = document.getElementById('area');
  var all = document.querySelectorAll('script[type="text/x-lov"]');
  for (var i = 0; i < all.length; i++) {
    var el = all[i], nm = el.getAttribute('data-name'), ast = compile(el.textContent);
    if (el.getAttribute('data-kind') === 'part') LOV.parts[nm] = ast;
    else LOV.screens[nm] = { ast: ast, title: el.getAttribute('data-title') || '', edge: el.getAttribute('data-edge') || '#0E0F12',
      fit: el.getAttribute('data-fit') ? el.getAttribute('data-fit').split(',').map(Number) : null };
  }
  app.addEventListener('click', function (e) {
    var t = e.target && e.target.closest ? e.target.closest('[data-on-click]') : null;
    if (!t || !app.contains(t)) return;
    var f = handlers[+t.getAttribute('data-on-click')];
    if (typeof f === 'function') f(e);
  });
  window.addEventListener('hashchange', route);
  window.addEventListener('resize', layout);
  if (window.visualViewport) window.visualViewport.addEventListener('resize', layout);
  var started = false;
  function start() { if (started) return; started = true; route(); if (document.fonts && document.fonts.ready) document.fonts.ready.then(layout); }
  if (document.fonts && document.fonts.load) {
    Promise.all(["600 20px 'Barlow Semi Condensed'", "700 20px 'Barlow Semi Condensed'", "500 20px 'Barlow Semi Condensed'"].map(function (f) { return document.fonts.load(f); })).then(start, start);
    setTimeout(start, 1500);
  } else start();
}
LOV.boot = boot;
LOV.sceneVals = function (name, lesson) { return new LOV.logic[name]({ lezione: lesson, anteprima: true }).renderVals(); };
})();
