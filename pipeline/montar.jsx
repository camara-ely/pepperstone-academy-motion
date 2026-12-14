#include "lib.jsx"
#include "titulo_padrao.jsx"
// Monta o vídeo inteiro na comp MONTAGEM do .aep aberto (cópia do TEMPLATE.aep), a partir do video.json.
// Pode rodar de novo: apaga o que ele mesmo criou (camadas "▸", comps "IMPZ ·", "VIDRO ▸", "CENA ▸", "BR ▸") e refaz. Ajuste feito à mão nessas peças se perde: mude o JSON.
(function () { var o = []; try {
  var A = RV.args(), here = File($.fileName).parent.fsName; if (!app.project.file || app.project.file.name.indexOf(A.projeto) != 0) throw "projeto aberto (" + (app.project.file ? app.project.file.name : "nenhum") + ") não começa com " + A.projeto;
  var M = RV.item("MONTAGEM", "comp"); if (!M) throw "sem comp MONTAGEM: o projeto não veio do TEMPLATE.aep";
  var PX = "▸ ", i, j, k;
  // ---- limpa a rodada anterior
  for (j = M.numLayers; j >= 1; j--) if (M.layer(j).name.indexOf(PX) == 0) { M.layer(j).locked = false; M.layer(j).remove(); }
  var vp = RV.item("VIDRO PULSEIRA", "comp"), vm = RV.item("VIDRO MODELO", "comp"); for (j = vp.numLayers; j >= 1; j--) if (vp.layer(j).name.indexOf("IMPZ") == 0) vp.layer(j).remove();
  RV.lay(vp, "rL CENA").replaceSource(RV.item("CENA MOLDE", "comp"), false);
  for (var pass = 0; pass < 2; pass++) for (i = app.project.numItems; i >= 1; i--) { var it = app.project.item(i); if (it && it instanceof CompItem && (/^(VIDRO|CENA|BR) ▸/.test(it.name) || it.name.indexOf("IMPZ ·") == 0)) it.remove(); }
  M.duration = Math.round(A.duracao * 24) / 24; M.workAreaStart = 0; M.workAreaDuration = M.duration;
  var ids = {}; function copia(nome, novo) { var L = RV.lay(M, nome).duplicate(); L.name = PX + novo; L.enabled = true; L.locked = false; return L; }
  // ---- voz
  var vo = RV.lay(M, "VO · narrador"), fv = RV.importa(A.vo); vo.startTime = 0; vo.replaceSource(fv, false); vo.inPoint = 0; vo.outPoint = Math.min(M.duration, fv.duration); o.push("VO " + fv.name + " " + fv.duration.toFixed(2) + " s");
  // ---- pulseira (grupo do molde: take 16,32 · vidro 19,62 · saída 22,47)
  var P0 = A.paineis[0], PU = A.pulseira, nomesP = ["PULSEIRA · SFX holograma", "PULSEIRA · SFX toque", "PULSEIRA · vidro", "PULSEIRA · ajuste push-in", "PULSEIRA · quadro limpo (saída)", "PULSEIRA · fundo parado", "PULSEIRA · take"];
  var TK = RV.lay(M, "PULSEIRA · take"), AJ = RV.lay(M, "PULSEIRA · ajuste push-in"), VP = RV.lay(M, "PULSEIRA · vidro");
  var d1 = PU.entra - TK.inPoint; for (k = 0; k < nomesP.length; k++) RV.lay(M, nomesP[k]).startTime += d1;
  var mk = VP.property("ADBE Marker"), tSai = mk.keyTime(1), dT = P0.sai - tSai;
  if (Math.abs(dT) > 0.0005) { var QL = RV.lay(M, "PULSEIRA · quadro limpo"), FP = RV.lay(M, "PULSEIRA · fundo parado"), eFP = FP.outPoint, eVP = VP.outPoint, eAJ = AJ.outPoint;
    RV.moveDepois(FP, tSai - 0.3, dT); RV.moveDepois(VP, tSai - 0.3, dT); QL.startTime += dT; FP.outPoint = eFP + dT; VP.outPoint = eVP + dT; AJ.outPoint = eAJ + dT; RV.marca(VP, "out", P0.sai); }
  var qL = RV.lay(M, "PULSEIRA · quadro limpo"), qO = RV.t(qL, "Opacity"); while (qO.numKeys) qO.removeKey(1); qO.setValueAtTime(P0.sai, 0); qO.setValueAtTime(P0.sai + 0.25, 100); RV.lay(M, "PULSEIRA · fundo parado").outPoint = P0.sai + 0.3; // o fundo só troca quando o vidro sai (antes: 0,53 s cedo)
  o.push("pulseira take " + TK.inPoint.toFixed(2) + " vidro " + VP.inPoint.toFixed(2) + " saída " + P0.sai);
  if (Math.abs(VP.inPoint - P0.entra) > 0.03) throw "o 1º painel entra em " + P0.entra + " mas o vidro da pulseira entra em " + VP.inPoint.toFixed(3);
  // ---- b-rolls
  var tl = {}; for (k = 0; k < A.paineis.length; k++) tl[A.paineis[k].nome] = RV.ler(A.saida + "/timeline/" + A.paineis[k].nome + ".timeline.json");
  var BR = A.brolls.slice(0); BR.sort(function (a, b) { return a.entra - b.entra; }); var topo = AJ, baixo = TK;
  for (k = 0; k < BR.length; k++) { var b = BR[k], f = RV.importa(b.arquivo), img = f.mainSource.isStill, pn = null; for (i = 1; i < A.paineis.length; i++) if (A.paineis[i].broll_fundo == b.nome) pn = A.paineis[i];
    var sai = b.sai, de = b.de || 0, W = 1928, H = 1084; if (!img && f.duration - de < sai - b.entra - 0.03) o.push("AVISO " + b.nome + ": o take só tem " + (f.duration - de).toFixed(2) + " s e o plano pede " + (sai - b.entra).toFixed(2));
    var pc = app.project.items.addComp("BR ▸ " + b.nome, W, H, 1, Math.max(1, sai - b.entra + 0.5), 24); pc.parentFolder = RV.pasta("MONTAGEM · b-rolls"); var x = pc.layers.add(f), s = 100 * Math.max(W / f.width, H / f.height) + 0.02; RV.t(x, "Scale").setValue([s, s]); RV.t(x, "Position").setValue([W / 2, H / 2]); if (b.push) { var ps = RV.t(x, "Scale"), f1 = 1 + b.push / 100; ps.setValueAtTime(0, [s, s]); ps.setValueAtTime(sai - b.entra, [s * f1, s * f1]); ps.setInterpolationTypeAtKey(1, KeyframeInterpolationType.LINEAR); ps.setInterpolationTypeAtKey(2, KeyframeInterpolationType.LINEAR); } else if (img && sai - b.entra > 4) o.push("AVISO " + b.nome + ": imagem parada por mais de 4 s sem push"); x.startTime = -de; if (img) x.outPoint = pc.duration; try { if (x.hasAudio) x.audioEnabled = false; } catch (e1) {}
    var L; if (b.transicao == "vidro") { L = copia("MODELO · b-roll entrada", "b-roll " + b.nome); L.replaceSource(pc, false); L.startTime += b.entra - L.inPoint; L.startTime = b.entra; } else { L = M.layers.add(pc); L.name = PX + "b-roll " + b.nome; L.startTime = b.entra; RV.t(L, "Scale").setValue([100, 100]); }
    L.inPoint = b.entra; L.outPoint = sai; if (b.entra < PU.entra) { L.moveAfter(baixo); } else { L.moveBefore(topo); topo = L; }
    if (pn) { var F = copia("MODELO · b-roll fundo", "fundo " + b.nome + " (atrás do " + pn.nome + ")"); F.replaceSource(pc, false); var iG = F.inPoint, eS = iG + (93.58 - 72.318); // molde: entra 72,318 · começa a sair 93,58
      F.startTime += pn.entra - iG; RV.moveDepois(F, pn.entra + 5, (pn.sai + 0.15) - (eS + pn.entra - iG)); F.inPoint = pn.entra; F.outPoint = pn.sai + 0.75; var tr = F.property("ADBE Time Remapping"); tr.setValueAtKey(1, Math.max(0, sai - b.entra - 1 / 24)); F.moveBefore(topo); topo = F; b.usado = 1; } }
  for (k = 1; k < A.paineis.length; k++) { var ok = false; for (i = 0; i < BR.length; i++) if (BR[i].nome == A.paineis[k].broll_fundo) ok = true; if (!ok) o.push("AVISO " + A.paineis[k].nome + ": broll_fundo '" + A.paineis[k].broll_fundo + "' não está em brolls (fundo preto!)"); }
  // ---- cartão final
  var EC = RV.lay(M, "END · cartão"), EA = RV.lay(M, "END · aviso"); EC.startTime = A.cartao_final; EC.inPoint = A.cartao_final; EC.outPoint = Math.min(M.duration, A.cartao_final + EC.source.duration);
  if (A.aviso_pasta) { var sq = RV.importa(A.aviso_pasta + "/aviso_0100.png", true); EA.replaceSource(sq, false); } EA.startTime = A.cartao_final + 100 / 24; EA.inPoint = EA.startTime; EA.outPoint = EC.outPoint;
  var ecO = RV.t(EC, "Opacity"); while (ecO.numKeys) ecO.removeKey(1); ecO.setValue(100);
  if (A.upnext_pasta) { var un = RV.importa(A.upnext_pasta + "/upnext_0000.png", true); un.mainSource.alphaMode = AlphaMode.STRAIGHT; var UL = M.layers.add(un); UL.name = PX + "END up next"; UL.startTime = EC.startTime; UL.inPoint = EC.inPoint; UL.outPoint = EC.startTime + 121 / 24; UL.moveBefore(EA.index < EC.index ? EA : EC); // 0–99 cobre o cartão; 100–120 a cortina preta entra
    ecO.setValueAtTime(EC.inPoint - 0.1, 0); ecO.setValueAtTime(EC.startTime + 100 / 24 - 0.005, 100); for (k = 1; k <= 2; k++) ecO.setInterpolationTypeAtKey(k, KeyframeInterpolationType.HOLD); o.push("up next em " + A.cartao_final); }
  // ---- painéis
  var modTit = RV.lay(RV.item("MODELO · títulos", "comp"), "TÍTULO kit");
  for (k = 0; k < A.paineis.length; k++) { var p = A.paineis[k], D = tl[p.nome]; if (Math.abs(D.entra - p.entra) > 0.001 || Math.abs(D.sai - p.sai) > 0.001) throw p.nome + ": a linha do tempo é de outros tempos; rode linha_do_tempo.py";
    IMPZ_ARGS = { json: A.saida + "/timeline/" + p.nome + ".timeline.json", base: A.telas + "/", dur: M.duration + 2 }; IMPZ_RESULT = {}; $.evalFile(File(here + "/importar_painel.jsx")); if (!IMPZ_RESULT.ok) throw p.nome + " importador: " + IMPZ_RESULT.erro;
    var c = app.project.itemByID(IMPZ_RESULT.comp);
    for (i = 0; i < D.titulos.length; i++) { var q = D.titulos[i], ja = {}; for (j = 1; j <= c.numLayers; j++) ja[c.layer(j).id] = 1; modTit.copyToComp(c); var t = null; for (j = 1; j <= c.numLayers; j++) if (!ja[c.layer(j).id]) t = c.layer(j); t.moveToBeginning(); t.name = "TÍTULO " + (i + 1) + " · " + q.texto; t.enabled = true;
      var sx = t.property("ADBE Text Properties").property("ADBE Text Document"), d = sx.value; d.text = q.texto; d.font = "Manrope-Light"; d.fontSize = 53.5; d.fillColor = q.navy ? [244 / 255, 247 / 255, 1] : [22 / 255, 30 / 255, 56 / 255]; sx.setValue(d); d = sx.value; d.characterRange(0, q.texto.length).font = "Manrope-Light"; if (q.destaque) d.characterRange(q.destaque.inicio, q.destaque.fim).font = "Manrope-Medium"; sx.setValue(d);
      var an = t.property("ADBE Text Properties").property("ADBE Text Animators").property("rZ palavra-chave"); if (q.destaque) { var se = an.property("ADBE Text Selectors").property(1); se.property("ADBE Text Index Start").setValue(q.destaque.inicio); se.property("ADBE Text Index End").setValue(q.destaque.fim); an.property("ADBE Text Animator Properties").property("ADBE Text Fill Color").setValue(RV.hex(q.navy ? "6EA0FF" : "2F6BFF")); } else an.remove();
      t.startTime = 0; t.inPoint = q.entra; t.outPoint = Math.min(c.duration, q.sai); var r = t.sourceRectAtTime(q.entra + 1, false); RV.t(t, "Anchor Point").setValue([r.left + r.width / 2, r.top + r.height / 2]); RV.t(t, "Position").setValue([960, 200]); RV.t(t, "Scale").setValue([100, 100]); }
    var ce = RV.item("CENA MOLDE", "comp").duplicate(); ce.name = "CENA ▸ " + p.nome; var op = RV.t(RV.lay(ce, "CLARO"), "Opacity"); op.setValueAtTime(0, D.estados[0].navy ? 0 : 100); for (i = 1; i < D.estados.length; i++) if (D.estados[i].navy != D.estados[i - 1].navy) { var te = D.estados[i].t; op.setValueAtTime(te - 0.05, D.estados[i - 1].navy ? 0 : 100); op.setValueAtTime(te + 0.2, D.estados[i].navy ? 0 : 100); }
    var v; if (k == 0) v = vp; else { v = vm.duplicate(); v.name = "VIDRO ▸ " + p.nome; v.duration = Math.max(10, p.sai - p.entra + 3); }
    var cl = RV.lay(v, "rL CENA"), recMat = cl.trackMatteLayer; cl.replaceSource(ce, false); var Z = (k == 0) ? VP.inPoint : p.entra; cl.startTime = -Z; cl.inPoint = 0; cl.outPoint = v.duration; var im = v.layers.add(c); im.name = "IMPZ " + p.nome; im.moveBefore(cl); im.startTime = -Z; im.inPoint = 0; im.outPoint = v.duration; im.motionBlur = true; v.motionBlur = true; if (recMat && !cl.hasTrackMatte) cl.setTrackMatte(recMat, TrackMatteType.ALPHA);
    if (k > 0) { var G = copia("MODELO · vidro", "vidro " + p.nome); G.replaceSource(v, false); G.startTime = p.entra; G.inPoint = p.entra; G.outPoint = p.sai + 0.75; RV.marca(G, "out", p.sai); var go = RV.t(G, "Opacity"); go.expression = 'var L=footage("kitm2lib.jsx").sourceData,K=footage("rjlib.jsx").sourceData;var o=K.gO(L,thisLayer,time),u=(time-' + p.sai + ')/0.68;u<=0?o:100*(1-ease(u,0,1,0,1))'; /* saída esmaece até zero (o molde caía de 55 a 0 num quadro) */ G.moveBefore(RV.lay(M, "END · aviso")); var si = copia("MODELO · SFX entra", "SFX entra " + p.nome); si.audioEnabled = true; si.startTime = p.entra - 0.1; }
    var so = copia("MODELO · SFX sai", "SFX sai " + p.nome); so.audioEnabled = true; so.startTime = p.sai; o.push(p.nome + ": " + IMPZ_RESULT.camadas + " camadas, " + D.titulos.length + " títulos" + (IMPZ_RESULT.aviso ? " | AVISO " + String(IMPZ_RESULT.aviso) : "")); }
  // ---- título da abertura
  if (A.titulo) { var c0 = 1e9; for (k = 0; k < A.brolls.length; k++) if (A.brolls[k].entra < 0.01) c0 = A.brolls[k].sai; // título padrão da série
    o.push(RV.tituloPadrao(M, { modulo: A.titulo.modulo, linhas: A.titulo.linhas, entra: 0.3, sai: Math.min(c0 < 1e9 ? c0 - 0.15 : 5.3, 5.3), gradiente: here + "/" + (A.titulo.gradient == "strong" ? "titulo_gradiente_forte.png" : "titulo_gradiente.png"), fundo: null })); }
  if (A.upnext_pasta) for (j = 1; j <= M.numLayers; j++) { var Lz = M.layer(j); if (Lz.name.indexOf(PX + "b-roll") == 0 && Math.abs(Lz.outPoint - A.cartao_final) < 0.06) Lz.outPoint = A.cartao_final + 0.3; } // a cena fica por baixo do fade do cartão
  // ---- conferência: modelos mudos e erros de expressão
  var er = 0; for (j = 1; j <= M.numLayers; j++) { var Lm = M.layer(j); if (Lm.name.indexOf("MODELO") == 0) { Lm.enabled = false; try { if (Lm.hasAudio) Lm.audioEnabled = false; } catch (e2) {} } if (Lm.hasAudio && Lm.audioEnabled && !/SFX|VO|END|▸|PULSEIRA/.test(Lm.name)) o.push("AVISO áudio ligado: " + Lm.name); (function w(g) { for (var n = 1; n <= g.numProperties; n++) { var y = g.property(n); if (y.propertyType == PropertyType.PROPERTY) { try { if (y.expressionEnabled && y.expression) { y.valueAtTime(Lm.inPoint + 0.5, false); if (y.expressionError) { er++; o.push("EXPRESSÃO " + Lm.name + ": " + y.expressionError); } } } catch (e3) {} } else if (y.numProperties) w(y); } })(Lm); }
  app.project.save(); o.push("montado e salvo: " + app.project.file.name + " | camadas " + M.numLayers + " | erros de expressão " + er);
} catch (e) { o.push("ERRO " + RV.err(e)); } RV.log(o.join("\n")); })();
