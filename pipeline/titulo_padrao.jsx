// Título padrão da abertura, igual em toda a série (1920x1080). Só define RV.tituloPadrao; quem usa é o montar.jsx.
// o = {modulo, linhas:[a,b], entra, sai, gradiente:caminho}
RV.tituloPadrao = function (M, o) {
  var PX = "▸ título", j, ex;
  for (j = M.numLayers; j >= 1; j--) if (M.layer(j).name.indexOf(PX) == 0) { M.layer(j).locked = false; M.layer(j).remove(); }
  function opac(L, v, sobe) { var p = RV.t(L, "Opacity"); p.setValueAtTime(o.entra, 0); p.setValueAtTime(o.entra + sobe, v); p.setValueAtTime(o.sai - 0.4, v); p.setValueAtTime(o.sai, 0); for (var k = 1; k <= p.numKeys; k++) p.setTemporalEaseAtKey(k, [new KeyframeEase(0, 60)], [new KeyframeEase(0, 60)]); }
  function texto(nome, txt, fonte, corpo, entrelinha, x, base) {
    var L = M.layers.addText(txt); L.name = nome; var st = L.property("ADBE Text Properties").property("ADBE Text Document"), d = st.value;
    try { d.resetCharStyle(); } catch (e1) {} try { d.resetParagraphStyle(); } catch (e2) {}
    d.text = txt; d.font = fonte; d.fontSize = corpo; d.applyFill = true; d.fillColor = [1, 1, 1]; d.applyStroke = false; d.tracking = 0; d.justification = ParagraphJustification.LEFT_JUSTIFY; d.autoLeading = false; d.leading = entrelinha; st.setValue(d);
    if (st.value.font != fonte) throw "fonte " + fonte + " não está instalada (veio " + st.value.font + ")";
    RV.t(L, "Anchor Point").setValue([0, 0]); RV.t(L, "Position").setValue([x, base]); RV.t(L, "Scale").setValue([100, 100]); L.startTime = 0; L.inPoint = o.entra; L.outPoint = o.sai; L.motionBlur = false; return L; }
  // a linha de base = topo do modelo + ascendente da Manrope (46 px: 50; 104 px: 111)
  var G = M.layers.add(RV.importa(o.gradiente)); G.name = PX + " · gradiente"; RV.t(G, "Position").setValue([M.width / 2, M.height / 2]); G.startTime = 0; G.inPoint = o.entra; G.outPoint = o.sai; opac(G, 100, 0.5);
  var m = texto(PX + " · módulo", o.modulo, "Manrope-Medium", 46, 56, 118, 84 + 50); opac(m, 88, 0.4);
  var t = texto(PX + " abertura", o.linhas.join("\r"), "Manrope-Bold", 104, 118, 116, 140 + 111); opac(t, 100, 0.05);
  // palavra por palavra: sobe 42 px, desfocada, e assenta (jeito da série: 0,1 s entre palavras)
  function anim() { return t.property("ADBE Text Properties").property("ADBE Text Animators").property(1); } // busca de novo: addProperty invalida a referência
  t.property("ADBE Text Properties").property("ADBE Text Animators").addProperty("ADBE Text Animator"); anim().name = "palavras sobem";
  anim().property("ADBE Text Animator Properties").addProperty("ADBE Text Position 3D").setValue([0, 42, 0]);
  anim().property("ADBE Text Animator Properties").addProperty("ADBE Text Opacity").setValue(0);
  anim().property("ADBE Text Animator Properties").addProperty("ADBE Text Blur").setValue([8, 8]);
  anim().property("ADBE Text Selectors").addProperty("ADBE Text Expressible Selector");
  var s = anim().property("ADBE Text Selectors").property(1); s.property("ADBE Text Range Type2").setValue(3); ex = s.property("ADBE Text Expressible Amount");
  ex.expression = "var u=(time-thisLayer.inPoint-0.15-(textIndex-1)*0.1)/0.45;var e=u<=0?0:(u>=1?1:1-Math.pow(1-u,4));var v=100*(1-e);[v,v,v]";
  ex.valueAtTime(o.entra + 1, false); if (ex.expressionError) throw "título: " + ex.expressionError;
  if (o.fundo) { var B = null; for (j = 1; j <= M.numLayers; j++) if (/^▸ b-roll /.test(M.layer(j).name) && M.layer(j).inPoint < 0.01) B = M.layer(j); if (!B) throw "título: não achei o b-roll da abertura para reenquadrar"; // a foto desce e abre espaço para o título
    var bs = RV.t(B, "Scale"), bp = RV.t(B, "Position"); if (bs.numKeys || bp.numKeys) throw "título: o b-roll da abertura tem movimento; reenquadre à mão"; bs.setValue([o.fundo.escala, o.fundo.escala]); bp.setValue([M.width / 2 + o.fundo.dx, M.height / 2 + o.fundo.dy]); }
  G.moveToBeginning(); m.moveToBeginning(); t.moveToBeginning();
  var r = t.sourceRectAtTime(o.sai - 0.5, false); return "título padrão: " + o.linhas.join(" / ") + " | " + o.entra.toFixed(2) + "–" + o.sai.toFixed(2) + " s | x " + (116 + r.left).toFixed(0) + "–" + (116 + r.left + r.width).toFixed(0) + ", y " + (251 + r.top).toFixed(0) + "–" + (251 + r.top + r.height).toFixed(0);
};
