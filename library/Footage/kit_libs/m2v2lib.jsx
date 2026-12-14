{
"F": 24,
"IN": function(u) { return this.cb(0.0001, 0, 0, 1, u); },
"AB": function(u) { return this.cb(0.333, 0, 0.15, 1, u); },
"OUT": function(u) { return this.cb(1, 0, 0.9999, 1, u); },
"WD": function(t, a, i) { var u = (t - a - (i - 1)*0.1)/0.35; var e = u <= 0 ? 0 : (u >= 1 ? 1 : this.IN(u)); var v = 100*(1 - e); return [v, v, v]; },

"cb": function(x1, y1, x2, y2, x) {
  if (x <= 0) return 0; if (x >= 1) return 1;
  var t = x;
  for (var i = 0; i < 12; i++) {
    var mt = 1 - t;
    var cx = 3*mt*mt*t*x1 + 3*mt*t*t*x2 + t*t*t - x;
    var dx = 3*mt*mt*x1 + 6*mt*t*(x2 - x1) + 3*t*t*(1 - x2);
    if (Math.abs(cx) < 1e-6 || Math.abs(dx) < 1e-6) break;
    t = t - cx/dx; if (t < 0) t = 0; if (t > 1) t = 1;
  }
  var m = 1 - t;
  return 3*m*m*t*y1 + 3*m*t*t*y2 + t*t*t;
},
"eo": function(u) { return this.IN(u); },
"eio": function(u) { return this.AB(u); },
"fr": function(n) { return n/this.F; },
"typeOn": function(t, a, nF) {
  var u = (t - a)/this.fr(nF ? nF : 9);
  if (u <= 0) return 0; if (u >= 1) return 100;
  return 100*this.cb(0.25, 0.6, 0.4, 1, u);
},
"fadeOut": function(t, a, nF) {
  var u = (t - a)/this.fr(nF ? nF : 5);
  if (u <= 0) return 100; if (u >= 1) return 0;
  return 100*(1 - u);
},
"countTo": function(t, a, v0, v1, nF, dec, pre, suf) {
  var u = (t - a)/this.fr(nF ? nF : 15);
  var e = u <= 0 ? 0 : (u >= 1 ? 1 : u);
  var v = v0 + (v1 - v0)*e;
  var s = Math.abs(v).toFixed(dec ? dec : 0);
  var z = parseFloat(s) === 0;
  var sg = z ? "" : (v < 0 ? "−" : ((pre === "+" && v1 > 0) ? "+" : ""));
  return sg + (pre && pre !== "+" ? pre : "") + s + (suf ? suf : "");
},
"tick": function(t, base, amp, stepF, seed) {
  var k = Math.floor(t/this.fr(stepF ? stepF : 4));
  var x = Math.sin((k + (seed ? seed : 1))*12.9898)*43758.5453;
  return base + amp*(2*(x - Math.floor(x)) - 1);
},
"flyIn": function(t, a, dx, dy, rot, nF) {
  var u = (t - a)/this.fr(nF ? nF : 7);
  if (u <= 0) return [dx, dy, rot, 0];
  if (u >= 1) return [0, 0, 0, 100];
  var e = this.eo(u);
  return [dx*(1 - e), dy*(1 - e), rot*(1 - e), 100*Math.min(1, u*2.2)];
},
"push": function(t, a, dist, nF) {
  var u = (t - a)/this.fr(nF ? nF : 6);
  if (u <= 0) return 0; if (u >= 1) return dist;
  return dist*this.eio(u);
},
"pushBlur": function(t, a, peak, nF) {
  var u = (t - a)/this.fr(nF ? nF : 6);
  if (u <= 0 || u >= 1) return 0;
  return peak*Math.sin(Math.PI*u);
},
"theme": function(t, S) {
  var v = S.length ? S[0][1] : 0;
  for (var i = 1; i < S.length; i++) {
    var u = (t - S[i][0])/this.fr(6);
    if (u <= 0) break;
    v = S[i-1][1] + (S[i][1] - S[i-1][1])*(u >= 1 ? 1 : this.eio(u));
  }
  return v;
},
"mix": function(c0, c1, k) { return [c0[0]+(c1[0]-c0[0])*k, c0[1]+(c1[1]-c0[1])*k, c0[2]+(c1[2]-c0[2])*k, 1]; },
"frost": function(t, a, holdF) {
  var f = this.fr(6), h = this.fr(holdF ? holdF : 12);
  var u = t - a;
  if (u <= 0) return [100, 0, 0];
  if (u < f) { var k = this.eio(u/f); return [100*(1 - k), 25*k, 22*k]; }
  if (u < f + h) return [0, 25, 22];
  if (u < 2*f + h) { var k2 = this.eio((u - f - h)/f); return [0, 25*(1 - k2), 22*(1 - k2)]; }
  return [0, 0, 0];
},
"draw": function(t, a, nF) {
  var u = (t - a)/this.fr(nF ? nF : 12);
  if (u <= 0) return 0; if (u >= 1) return 100;
  return 100*this.cb(0.0001, 0, 0.22, 1, u);
},
"arc3": function(t, a, A, B, y, d) {
  var u = (t - a)/d; if (u < 0) u = 0; if (u > 1) u = 1;
  var e = this.AB(u), m = 1 - e;
  return [m*m*m*A[0] + 3*m*m*e*A[0] + 3*m*e*e*B[0] + e*e*e*B[0],
          m*m*m*A[1] + 3*m*m*e*y + 3*m*e*e*y + e*e*e*B[1]];
},
"tilt": function(t, T, A) {
  var r = 0;
  for (var i = 0; i < T.length; i++) { var u = (t - T[i])/0.6; if (u > 0 && u < 1) r += A*Math.sin(Math.PI*this.AB(u)); }
  return r;
},
"outO": function(v, d) { if (v <= 0) return 1; if (v >= d) return 0; return 1 - this.OUT(v/d); },
"W": function(t, a, b, nIn, dOut) {
  var u = (t - a)/this.fr(nIn ? nIn : 6);
  var k = u <= 0 ? 0 : (u >= 1 ? 1 : this.cb(0.333, 1, 0.667, 1, u));
  return 100*k*this.outO(t - b, dOut ? dOut : 0.3);
},
"FI": function(t, a, dx, dy, rot, nF) {
  var u = (t - a)/this.fr(nF ? nF : 8);
  if (u <= 0) return [dx, dy, rot];
  if (u >= 1) return [0, 0, 0];
  var e = this.cb(0.2, 0.7, 0.3, 1, u);
  return [dx*(1 - e), dy*(1 - e), rot*(1 - e)];
},
"col": function(t, TH, cL, cN) { return this.mix(cL, cN, this.theme(t, TH)); },
"dim": function(t, a, lo, nF) { var u = (t - a)/this.fr(nF ? nF : 10); if (u <= 0) return 1; if (u >= 1) return lo; return 1 - (1 - lo)*this.eio(u); },
"go": function(t, a, d, v0, v1) { var u = (t - a)/d; var e = u <= 0 ? 0 : (u >= 1 ? 1 : this.AB(u)); return v0 + (v1 - v0)*e; },
"sq": function(t, v0, S) {
  var v = v0;
  for (var i = 0; i < S.length; i++) {
    var s = S[i]; if (t <= s[0]) break;
    var u = (t - s[0])/s[1];
    var e = (u >= 1) ? 1 : this.AB(u);
    v = v + (s[2] - v)*e;
  }
  return v;
},
"FB": function(t, a, dx, dy, rot, nF) {
  var u = (t - a)/this.fr(nF ? nF : 10);
  if (u <= 0) return [dx, dy, rot];
  if (u >= 1) return [0, 0, 0];
  var c1 = 1.2, c3 = c1 + 1, p = 1 + c3*Math.pow(u - 1, 3) + c1*Math.pow(u - 1, 2);
  return [dx*(1 - p), dy*(1 - p), rot*(1 - p)];
},
"XO": function(t, b) { if (t <= b) return 0; var u = Math.min(1, (t - b)/0.35); return -260*u*u; },
"XS": function(t, b) { if (t <= b) return 1; var u = Math.min(1, (t - b)/0.35); return 1 - 0.06*this.OUT(u); }
}
