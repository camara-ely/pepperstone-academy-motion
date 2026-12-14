// Shared helpers (ES3). Every script starts with #include "lib.jsx".
var RV = {};
RV.W = $.global.__RV_RUN || (File($.fileName).parent.fsName + "/_run");   // set by ae_run.py
RV.log = function (s) { var f = new File(RV.W + "/_log.txt"); f.open("a"); f.encoding = "UTF-8"; f.lineFeed = "Unix"; f.writeln(s); f.close(); };
// NUNCA "texto" + e nem "texto" + array: no ExtendScript estoura e o erro original some. Use RV.err(e) e String(v).
RV.err = function (e) { if (e === null || e === undefined) return "erro desconhecido"; if (typeof e === "string") return e; var m = ""; try { m = e.toString(); } catch (x) { m = "erro"; } try { if (e.line) m += " linha " + e.line; } catch (y) {} return m; };
RV.ler = function (p) { var f = new File(p); f.encoding = "UTF-8"; if (!f.open("r")) throw "não abriu " + p; var t = f.read(); f.close(); return eval("(" + t + ")"); };
RV.args = function () { return RV.ler(RV.W + "/_args.json"); };
RV.item = function (n, tipo) { for (var i = 1; i <= app.project.numItems; i++) { var it = app.project.item(i); if (it.name == n && (!tipo || (tipo == "comp" && it instanceof CompItem) || (tipo == "pasta" && it instanceof FolderItem) || (tipo == "foot" && it instanceof FootageItem))) return it; } return null; };
RV.pasta = function (n) { return RV.item(n, "pasta") || app.project.items.addFolder(n); };
RV.lay = function (c, pfx, opc) { for (var j = 1; j <= c.numLayers; j++) if (c.layer(j).name.indexOf(pfx) == 0) return c.layer(j); if (opc) return null; throw "sem camada '" + pfx + "' em " + c.name; };
RV.t = function (L, n) { return L.property("ADBE Transform Group").property("ADBE " + n); };
RV.hex = function (h) { h = h.replace("#", ""); return [parseInt(h.substr(0, 2), 16) / 255, parseInt(h.substr(2, 2), 16) / 255, parseInt(h.substr(4, 2), 16) / 255]; };
RV.importa = function (p, seq) { var f = new File(p); if (!f.exists) throw "arquivo não existe: " + p; for (var i = 1; i <= app.project.numItems; i++) { var it = app.project.item(i); if (!seq && it instanceof FootageItem && it.file && it.file.fsName == f.fsName) return it; } var io = new ImportOptions(f); if (seq) { io.sequence = true; io.forceAlphabetical = true; } var r = app.project.importFile(io); r.parentFolder = RV.pasta("MONTAGEM · mídia"); if (seq) r.mainSource.conformFrameRate = 24; return r; };
// move a chave k em dt segundos, com valor, curva e tangentes
RV.moveKey = function (p, k, dt) { var t = p.keyTime(k), v = p.keyValue(k), ii = p.keyInInterpolationType(k), oi = p.keyOutInterpolationType(k), ie = null, oe = null; try { ie = p.keyInTemporalEase(k); oe = p.keyOutTemporalEase(k); } catch (x) {} p.removeKey(k); var n = p.addKey(t + dt); p.setValueAtKey(n, v); try { p.setInterpolationTypeAtKey(n, ii, oi); } catch (x) {} try { if (ie && (ii == KeyframeInterpolationType.BEZIER || oi == KeyframeInterpolationType.BEZIER)) p.setTemporalEaseAtKey(n, ie, oe); } catch (x) {} };
// todas as chaves (menos time remap) com tempo > T andam dt. Mover a ÚNICA chave de um time remap desliga o time remap.
RV.moveDepois = function (g, T, dt) { for (var i = 1; i <= g.numProperties; i++) { var p = g.property(i); if (p.matchName == "ADBE Time Remapping" || p.matchName == "ADBE Marker") continue; if (p.propertyType == PropertyType.PROPERTY) { try { if (dt > 0) { for (var k = p.numKeys; k >= 1; k--) if (p.keyTime(k) > T) RV.moveKey(p, k, dt); } else { var ts = []; for (var k = 1; k <= p.numKeys; k++) if (p.keyTime(k) > T) ts.push(p.keyTime(k)); for (var q = 0; q < ts.length; q++) for (var k = 1; k <= p.numKeys; k++) if (Math.abs(p.keyTime(k) - ts[q]) < 0.0005) { RV.moveKey(p, k, dt); break; } } } catch (x) {} } else if (p.numProperties) RV.moveDepois(p, T, dt); } };
RV.marca = function (L, nome, t) { var m = L.property("ADBE Marker"); while (m.numKeys) m.removeKey(1); m.setValueAtTime(t, new MarkerValue(nome)); };
// relink: every footage item that exists under <dir>/Footage points there (matches "folder/file", then a unique file name). Makes the projects work in any folder, on any computer.
RV.relink = function (dir, mapa) { var par = {}, uni = {}, n = 0, falta = [], N = function (f) { return decodeURI(f.name); };
  (function w(d) { var l = d.getFiles(); for (var i = 0; i < l.length; i++) { if (l[i] instanceof Folder) { w(l[i]); continue; } var b = N(l[i]); par[N(d) + "/" + b] = l[i]; uni[b] = uni[b] === undefined ? l[i] : null; } })(new Folder(dir + "/Footage"));
  for (var i = 1; i <= app.project.numItems; i++) { var it = app.project.item(i); if (!(it instanceof FootageItem) || !it.file) continue; var nm = N(it.file), pasta = N(it.file.parent); if (mapa && mapa[nm]) nm = mapa[nm];
    var f = par[pasta + "/" + nm] || uni[nm]; if (!f) { if (it.footageMissing || mapa) falta.push(pasta + "/" + nm); continue; } if (f.fsName == it.file.fsName && !it.footageMissing) continue;
    var seq = !it.mainSource.isStill && /_\d+\.png$/i.test(nm), fr = 0; if (seq) { try { fr = it.mainSource.conformFrameRate; } catch (e) {} it.replaceWithSequence(f, true); if (fr) it.mainSource.conformFrameRate = fr; } else it.replace(f); n++; }
  return "relinked " + n + (falta.length ? " | NOT FOUND: " + falta.join(", ") : ""); };
