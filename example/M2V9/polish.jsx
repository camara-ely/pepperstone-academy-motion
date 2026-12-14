#include "../../pipeline/lib.jsx"
// M2V9 polish inside After Effects. Runs after every `build`: each calendar leaves as ONE group instead of piece by piece.
(function () { var o = []; try {
  if (!app.project.file || app.project.file.name.indexOf("M2V9_") != 0) throw "projeto aberto não é o M2V9";
  // calendários saem como UM grupo: pré-compõe as camadas de cada saída e esmaece o pré-comp (sem faixa lilás sob o topo)
  var C = RV.item("IMPZ · P02", "comp"); if (!C) throw "sem a comp IMPZ · P02";
  var lotes = [["A", 68.0], ["B", 77.9]];
  for (var g = 0; g < lotes.length; g++) {
    var nome = "IMPZ · grupo calendário " + lotes[g][0], alvo = lotes[g][1]; if (RV.item(nome, "comp")) { o.push(nome + ": já existe"); continue; }
    var ids = [], nomes = [], T = 0, ini = 1e9;
    for (var j = 1; j <= C.numLayers; j++) { var L = C.layer(j), cm = String(L.comment); if (cm.indexOf("calend") != 0 && cm.indexOf("rollover") != 0) continue;
      var op = RV.t(L, "Opacity"); if (op.numKeys < 2 || op.keyValue(op.numKeys) > 0.5) continue; var fim = op.keyTime(op.numKeys); if (Math.abs(fim - alvo) > 0.5) continue;
      ids.push(j); nomes.push(L.name); T = Math.max(T, fim); ini = Math.min(ini, L.inPoint); }
    if (ids.length < 3) throw nome + ": só achei " + ids.length + " camadas";
    var abaixo = null; for (var j2 = ids[ids.length - 1] + 1; j2 <= C.numLayers; j2++) { abaixo = C.layer(j2).name; break; }
    var pc = C.layers.precompose(ids, nome, true); pc.motionBlur = true;
    var PL = null; for (var j3 = 1; j3 <= C.numLayers; j3++) if (C.layer(j3).source == pc) PL = C.layer(j3);
    if (!PL) throw nome + ": pré-comp não apareceu";
    for (var q = 1; q <= pc.numLayers; q++) { var Li = pc.layer(q), po = RV.t(Li, "Opacity"); for (var k = po.numKeys; k >= 1; k--) if (po.keyTime(k) > T - 0.35) po.removeKey(k); Li.outPoint = Math.min(pc.duration, T + 0.05); }
    PL.motionBlur = true; PL.inPoint = Math.max(0, ini); PL.outPoint = T + 0.05;
    var pp = RV.t(PL, "Opacity"); pp.setValueAtTime(T - 0.25, 100); pp.setValueAtTime(T, 0); for (var k2 = 1; k2 <= 2; k2++) pp.setInterpolationTypeAtKey(k2, KeyframeInterpolationType.LINEAR);
    var ref = null; if (abaixo) for (var j4 = 1; j4 <= C.numLayers; j4++) if (C.layer(j4).name == abaixo) ref = C.layer(j4);
    if (ref) PL.moveBefore(ref); else PL.moveToEnd();
    o.push(nome + ": " + ids.length + " camadas, some em " + T.toFixed(2) + " s"); }
  app.project.save(); o.push("salvo " + app.project.file.name);
} catch (e) { o.push("ERRO " + RV.err(e)); } RV.log(o.join("\n")); })();
