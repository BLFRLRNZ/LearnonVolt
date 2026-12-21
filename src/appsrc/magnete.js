/* LearnOnVolt: il magnete che cade dentro la bobina (unità SI).
   La sfera è un dipolo: il flusso che concatena con un avvolgimento corto si scrive in forma chiusa sull'asse.
   La tensione indotta è e = -dλ/dt; la corrente che ne nasce spinge il magnete all'indietro (legge di Lenz)
   con una forza F = dλ/dx · i, così l'energia elettrica è esattamente quella tolta alla caduta. */
var Magnete = (function () {
  'use strict';
  var MU0 = 4e-7 * Math.PI, G = 9.81;
  var M = 0.00679;               // sfera al neodimio da 12 mm [kg]
  var MOM = 1.044;               // il suo momento magnetico, grado N52 [A·m²]
  var A = 0.009, LEN = 0.024;    // raggio medio e lunghezza dell'avvolgimento [m]
  var TOP = 0.12, BOT = -0.052;  // da dove parte e dove si ferma, misurati dal centro della bobina [m]
  function g1(u) { var q = A * A + u * u; return A * A / (q * Math.sqrt(q)); }
  // derivata del flusso concatenato rispetto all'altezza x del magnete [Wb/m], per n spire
  function dlam(x, n) { return n * MU0 * MOM / (2 * LEN) * (g1(x + LEN / 2) - g1(x - LEN / 2)); }
  function start() { return { x: TOP, v: 0, t: 0, end: null, still: 0 }; }       // v: velocità verso l'alto [m/s]
  function emf(s, n) { return -dlam(s.x, n) * s.v; }                             // tensione indotta in questo istante [V]
  // un passo di caduta: i è la corrente nella bobina, nel verso in cui la spinge una tensione indotta positiva
  // drag: un attrito in più [N·s/m], usato solo per portare subito alla quiete un magnete che resta a ballare sospeso
  function push(s, n, i, dt, drag) {
    s.v += (-G + (dlam(s.x, n) * i - (drag || 0) * s.v) / M) * dt; s.x += s.v * dt; s.t += dt;
    if (s.x <= BOT) { s.x = BOT; s.v = 0; s.end = 'fondo'; return; }
    if (s.x > TOP) { s.x = TOP; if (s.v > 0) s.v = 0; }                          // il tappo del tubo
    s.still = Math.abs(s.v) < 0.03 ? s.still + dt : 0;
    if ((s.still > 0.08 && s.t > 0.1) || s.t > 1.2) s.end = 'sospeso';           // una corrente continua nella bobina può reggerlo
  }
  // quanto rallentare il filmato: lontano dalla bobina un settimo del vero, mentre la attraversa un trentaduesimo
  function pace(x) { var d = Math.abs(x) / 0.04, k = d >= 1 ? 0 : 1 - d * d * (3 - 2 * d); return 1 / (7 + 25 * k); }
  var FREE = Math.sqrt(2 * (TOP - BOT) / G);                                     // durata di una caduta libera [s]
  return { G: G, M: M, TOP: TOP, BOT: BOT, LEN: LEN, FREE: FREE, dlam: dlam, start: start, emf: emf, push: push, pace: pace };
})();
if (typeof module !== 'undefined') module.exports = Magnete;
