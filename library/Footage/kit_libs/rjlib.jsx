{
"mk": function(l, n, d) { var r = []; for (var i = 1; i <= l.marker.numKeys; i++) { if (l.marker.key(i).comment == n) r.push(l.marker.key(i).time); } return r.length ? r : d; },
"tin": function(l) { return this.mk(l, "in", [l.inPoint])[0]; },
"tout": function(l) { return this.mk(l, "out", [l.outPoint - 0.4])[0]; },
"vo": function(l, t) { return t - this.tout(l); },
"slideP": function(L, l, t, val) { return [val[0], val[1] + L.slide(t, this.tin(l), 70, 0.5) + L.exitY(this.vo(l, t), 0.4)]; },
"slideS": function(L, l, t, val) { var k = L.exitS(this.vo(l, t), 0.4); return [val[0]*k, val[1]*k]; },
"popP": function(L, l, t, val) { return [val[0], val[1] + L.popY(t - this.tin(l)) + L.exitY(this.vo(l, t), 0.4)]; },
"popS": function(L, l, t, val) { var k = L.popS(t - this.tin(l))*L.exitS(this.vo(l, t), 0.4); return [val[0]*k, val[1]*k]; },
"stampS": function(L, l, t, val) { var k = L.stampS(t - this.tin(l))*L.exitS(this.vo(l, t), 0.4); return [val[0]*k, val[1]*k]; },
"opa": function(L, l, t) { return L.popO(t - this.tin(l))*L.exitO(this.vo(l, t), 0.4)*100; },
"stampO": function(L, l, t) { return L.popO((t - this.tin(l))*1.6)*L.exitO(this.vo(l, t), 0.4)*100; },
"dimO": function(L, l, t) { var o = this.opa(L, l, t), d = this.mk(l, "dim", [1e9])[0], u = Math.min(1, Math.max(0, (t - d)/0.3)); return o*(1 - 0.6*L.cb(0.333, 0, 0.667, 1, u)); },
"rot": function(L, l, t, val) { return val + L.tilt(t, this.mk(l, "tilt-", []), -3) + L.tilt(t, this.mk(l, "tilt+", []), 3); },
"send": function(l) { for (var i = 1; i <= l.marker.numKeys; i++) { var c = l.marker.key(i).comment; if (c.indexOf("send") == 0) return [l.marker.key(i).time, c.split(" ")]; } return null; },
"chipP": function(L, l, t, val) { var s = this.send(l); if (!s) return val; var B = [parseFloat(s[1][1]), parseFloat(s[1][2])]; return L.arc3(t, s[0], [val[0], val[1]], B, 150, 0.7); },
"remapC": function(l, t, D) { var a = this.tin(l), u = t - a, h = this.mk(l, "hold", [1e9])[0], g = this.mk(l, "go", [1e9])[0]; if (t > h) u = (h - a) + Math.max(0, t - g); return Math.max(0, Math.min(u, D)); },
"pw": function(t, P) { if (t <= P[0][0]) return P[0][1]; for (var i = 1; i < P.length; i++) { if (t <= P[i][0]) { var a = P[i-1], b = P[i]; return a[1] + (b[1] - a[1])*(t - a[0])/(b[0] - a[0]); } } return P[P.length-1][1]; },
"tE": function(L, l, t) { var u = (t - this.tin(l))/0.06; var e = u <= 0 ? 0 : (u >= 1 ? 1 : u); var v = t - this.mk(l, "out", [l.outPoint - 0.3])[0]; var x = v <= 0 ? 1 : (v >= 0.3 ? 0 : 1 - L.OUT(v/0.3)); return e*x; },
"tY": function(L, l, t) { var v = t - this.mk(l, "out", [l.outPoint - 0.3])[0]; return v <= 0 ? 0 : -24*L.OUT(Math.min(1, v/0.3)); },
"titO": function(L, l, t) { return this.tE(L, l, t)*100; },
"titB": function(L, l, t) { return 41.16*(1 - this.tE(L, l, t)); },
"gA": function(l, t) { return t - this.tin(l); },
"gZ": function(l, t) { return t - this.mk(l, "out", [l.outPoint - 0.75])[0]; },
"gO": function(L, l, t) { var a = this.gA(l, t), b = this.gZ(l, t), e = L.IN(Math.max(0, Math.min(1, a/0.2))); if (b > 0) e *= 1 - L.OUT(Math.min(1, b/0.53)); return e*100; },
"gSH": function(L, l, t) { var a = this.gA(l, t), b = this.gZ(l, t), E = function(x) { return L.cb(0.333, 0, 0.667, 1, Math.max(0, Math.min(1, x))); };
  var C = function(f, x) { return f.call(L, Math.max(0, Math.min(1, x))); };
  if (b > 0) return b < 0.2 ? 100 - 2*C(L.AB, b/0.2) : 98 + 14*C(L.OUT, (b - 0.2)/0.55);
  if (a < 0.12) return 88 - 1.5*C(L.AB, a/0.12); if (a < 0.45) return 86.5 + 14.5*C(L.IN, (a - 0.12)/0.33); return 101 - 1*C(L.AB, (a - 0.45)/0.3); },
"gB": function(L, l, t) { var a = this.gA(l, t), b = this.gZ(l, t), E = function(x) { return L.cb(0.333, 0, 0.667, 1, Math.max(0, Math.min(1, x))); }; if (b > 0) return 30*L.OUT(Math.max(0, Math.min(1, b/0.75))); return 30*(1 - L.IN(Math.max(0, Math.min(1, a/0.35)))); }
}
