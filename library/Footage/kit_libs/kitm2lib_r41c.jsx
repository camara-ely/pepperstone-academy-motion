{
"cb": function(x1, y1, x2, y2, x) {
  if (x <= 0) return 0; if (x >= 1) return 1;
  var t = x;
  for (var i = 0; i < 12; i++) {
    var mt = 1 - t;
    var cx = 3*mt*mt*t*x1 + 3*mt*t*t*x2 + t*t*t - x;
    var dx = 3*mt*mt*x1 + 6*mt*t*(x2 - x1) + 3*t*t*(1 - x2);
    if (Math.abs(cx) < 1e-6) break;
    if (Math.abs(dx) < 1e-6) break;
    t = t - cx/dx; if (t < 0) t = 0; if (t > 1) t = 1;
  }
  var m = 1 - t;
  return 3*m*m*t*y1 + 3*m*t*t*y2 + t*t*t;
},
"popS": function(u) {
  if (u <= 0) return 0.82; if (u >= 0.55) return 1;
  if (u < 0.247) return 0.82 + 0.189*this.cb(0.25, 0.5, 0.57, 0.8925, u/0.247);
  return 1.009 - 0.009*this.cb(0.33, -2.12, 0.67, 1, (u - 0.247)/0.303);
},
"popO": function(u) { if (u <= 0) return 0; if (u >= 0.247) return 1; return this.cb(0.333, 1, 0.667, 1, u/0.247); },
"popY": function(u) {
  if (u <= 0) return 22; if (u >= 0.7) return 0;
  if (u < 0.315) return 22 - 25.7*this.cb(0.10, 0.16, 0.46, 0.73, u/0.315);
  return -3.7 + 3.7*this.cb(0.33, 0.27, 0.72, 1, (u - 0.315)/0.385);
},
"stampS": function(u) {
  if (u <= 0) return 1.4; if (u >= 0.42) return 1;
  if (u < 0.16) return 1.4 - 0.46*this.cb(0.42, 0, 1, 1, u/0.16);
  return 0.94 + 0.06*this.cb(0.333, 1, 0.667, 1, (u - 0.16)/0.26);
},
"outO": function(v, d) { if (v <= 0) return 1; if (v >= d) return 0; return 1 - this.cb(0.333, 0, 0.667, 0, v/d); },
"outS": function(v, d) { if (v <= 0) return 1; if (v >= d) return 0.94; return 1 - 0.06*this.cb(0.333, 0, 0.667, 0, v/d); },
"vis": function(t, W, kind) {
  var w = null;
  for (var i = 0; i < W.length; i++) { if (t >= W[i][0]) w = W[i]; }
  if (w === null) return [kind == "stamp" ? 1.4 : 0.82, 0];
  var u = t - w[0];
  if (t < w[1]) {
    if (kind == "stamp") return [this.stampS(u), this.popO(u*1.6)];
    if (kind == "fade") return [1, this.popO(u)];
    return [this.popS(u), this.popO(u)];
  }
  var v = t - w[1];
  if (kind == "fade") return [1, this.outO(v, 0.3)];
  return [this.outS(v, 0.35), this.outO(v, 0.35)];
},
"slide": function(t, a, dx, d) {
  var u = (t - a)/d; if (u <= 0) return dx; if (u >= 1) return 0;
  var c1 = 1.6, c3 = c1 + 1;
  var p = 1 + c3*Math.pow(u - 1, 3) + c1*Math.pow(u - 1, 2);
  return dx*(1 - p);
},
"seq": function(t, v0, S) {
  var v = v0;
  for (var i = 0; i < S.length; i++) {
    var s = S[i]; if (t <= s[0]) break;
    var u = (t - s[0])/s[2];
    var e = (u >= 1) ? 1 : this.cb(0.333, 0, 0.667, 1, u);
    v = v + (s[1] - v)*e;
  }
  return v;
},
"arc": function(t, a, A, B, h, d) {
  var u = (t - a)/d; if (u < 0) u = 0; if (u > 1) u = 1;
  var e = this.cb(0.333, 0, 0.667, 1, u);
  var C = [(A[0] + B[0])/2, 2*h - (A[1] + B[1])/2];
  var m = 1 - e;
  return [m*m*A[0] + 2*m*e*C[0] + e*e*B[0], m*m*A[1] + 2*m*e*C[1] + e*e*B[1]];
},
"arc3": function(t, a, A, B, y, d) {
  var u = (t - a)/d; if (u < 0) u = 0; if (u > 1) u = 1;
  var e = this.cb(0.333, 0, 0.667, 1, u), m = 1 - e;
  var P1 = [A[0], y], P2 = [B[0], y];
  var x = m*m*m*A[0] + 3*m*m*e*P1[0] + 3*m*e*e*P2[0] + e*e*e*B[0];
  var yy = m*m*m*A[1] + 3*m*m*e*P1[1] + 3*m*e*e*P2[1] + e*e*e*B[1];
  return [x, yy];
},
"exitY": function(v, d) { if (v <= 0) return 0; if (v >= d) return -26; return -26*this.cb(0.55, 0, 0.675, 0.19, v/d); },
"exitS": function(v, d) { if (v <= 0) return 1; if (v >= d) return 0.94; return 1 - 0.06*this.cb(0.55, 0, 0.675, 0.19, v/d); },
"exitO": function(v, d) { if (v <= 0) return 1; if (v >= d) return 0; return 1 - this.cb(0.55, 0, 0.675, 0.19, v/d); },
"tilt": function(t, T, A) {
  var r = 0;
  for (var i = 0; i < T.length; i++) { var u = (t - T[i])/0.6; if (u > 0 && u < 1) r += A*Math.sin(Math.PI*this.cb(0.333, 0, 0.667, 1, u)); }
  return r;
}
}
