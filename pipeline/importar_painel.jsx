// importar_painel.jsx · ES3 puro · lê <painel>.timeline.json (linha_do_tempo.py) e monta a pré-comp "IMPZ · <painel>":
// uma camada por objeto ao longo das telas do painel, com as chaves de entrada (R1), transformação A→B (R3/R10) e saída (R2).
// Uso: IMPZ_ARGS = {json:"/…/P02.timeline.json", base:"/…/plano_M2V2_full/"}; $.evalFile(este arquivo). Resultado em IMPZ_RESULT.
var IMPZ_RESULT = { ok: false, camadas: 0, erro: null, comp: null };
(function () {
  function hex(h) { if (!h) return null; h = h.replace("#", ""); return [parseInt(h.substr(0, 2), 16) / 255, parseInt(h.substr(2, 2), 16) / 255, parseInt(h.substr(4, 2), 16) / 255]; }
  function lum(h) { var c = hex(h); return 0.3 * c[0] + 0.6 * c[1] + 0.1 * c[2]; }
  function ler(p) { var f = new File(p); f.encoding = "UTF-8"; if (!f.open("r")) throw "não abriu " + p; var t = f.read(); f.close(); return eval("(" + t + ")"); }
  function pasta(nome) { for (var i = 1; i <= app.project.numItems; i++) { var it = app.project.item(i); if (it instanceof FolderItem && it.name == nome) return it; } return app.project.items.addFolder(nome); }
  function compPorNome(n) { for (var i = 1; i <= app.project.numItems; i++) { var it = app.project.item(i); if (it instanceof CompItem && it.name == n) return it; } return null; }
  function tr(L, m) { return L.property("ADBE Transform Group").property(m); }
  function vg(g) { return g.property("ADBE Vectors Group"); }
  function addFill(g, c) { var f = vg(g).addProperty("ADBE Vector Graphic - Fill"); f.property("ADBE Vector Fill Color").setValue(c); return f; }
  function addStroke(g, t, cap) {
    var s = vg(g).addProperty("ADBE Vector Graphic - Stroke");
    s.property("ADBE Vector Stroke Color").setValue(hex(t.cor)); s.property("ADBE Vector Stroke Width").setValue(t.largura);
    s.property("ADBE Vector Stroke Opacity").setValue((t.opacidade === undefined ? 1 : t.opacidade) * 100);
    s.property("ADBE Vector Stroke Line Cap").setValue(cap); s.property("ADBE Vector Stroke Line Join").setValue(2);
    if (t.tracejado) { var D = s.property("ADBE Vector Stroke Dashes"); D.addProperty("ADBE Vector Stroke Dash 1").setValue(t.tracejado[0]); D.addProperty("ADBE Vector Stroke Gap 1").setValue(t.tracejado[1]); }
  }
  function sombra(L, s) { if (!s) return; var e = L.property("ADBE Effect Parade").addProperty("ADBE Drop Shadow"); e.name = "sombra (json)";
    e.property("ADBE Drop Shadow-0001").setValue(hex(s.cor || "#081230")); e.property("ADBE Drop Shadow-0002").setValue(255 * s.opacidade);
    e.property("ADBE Drop Shadow-0003").setValue(180); e.property("ADBE Drop Shadow-0004").setValue(s.dy); e.property("ADBE Drop Shadow-0005").setValue(s.desfoque * 2); }
  function desfoque(L, v) { var e = L.property("ADBE Effect Parade").addProperty("ADBE Gaussian Blur 2"); e.property("ADBE Gaussian Blur 2-0001").setValue(v * 2); e.property("ADBE Gaussian Blur 2-0003").setValue(0); }
  function rampa(L, p) { var e = L.property("ADBE Effect Parade").addProperty("ADBE Ramp"); e.name = "gradiente (json)";
    var r = 'var r=thisLayer.content("forma").content("Rectangle Path 1");';
    e.property("ADBE Ramp-0001").expression = r + 'var p=r.position, s=r.size; [p[0], p[1]-s[1]/2]';
    e.property("ADBE Ramp-0003").expression = r + 'var p=r.position, s=r.size; [p[0], p[1]+s[1]/2]';
    e.property("ADBE Ramp-0002").setValue(hex(p.de)); e.property("ADBE Ramp-0004").setValue(hex(p.para)); e.property("ADBE Ramp-0005").setValue(1); }
  var PESO = { 300: "Manrope-Light", 400: "Manrope-Regular", 500: "Manrope-Medium", 600: "Manrope-SemiBold", 700: "Manrope-Bold", 800: "Manrope-ExtraBold" };
  // curvas: N nasce no pico (0,1 / 100), A = A→B assimétrico (saída 50 / chegada 90), O saída (100 / 0,1), H hold
  var CUR = { N: [0.1, 100], A: [50, 90], O: [100, 0.1] };
  function chaves(p, arr) {
    for (var i = 0; i < arr.length; i++) p.setValueAtTime(arr[i][0], arr[i][1]);
    for (var i = 0; i < arr.length; i++) {
      var idx = p.nearestKeyIndex(arr[i][0]); var cur = arr[i][2], prev = i > 0 ? arr[i - 1][2] : null;
      var dims = 1; if (p.propertyValueType == PropertyValueType.TwoD) dims = 2; if (p.propertyValueType == PropertyValueType.ThreeD) dims = 3;
      if (cur == "L") { p.setInterpolationTypeAtKey(idx, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR); continue; }  // rZ4: amostras lineares
      var oi = 33, ii = 33, hold = false; if (cur == "H") hold = true; else if (cur && CUR[cur]) oi = CUR[cur][0]; if (prev && prev != "H" && CUR[prev]) ii = CUR[prev][1];
      var ei = [], eo = []; for (var d = 0; d < dims; d++) { ei.push(new KeyframeEase(0, Math.max(0.1, ii))); eo.push(new KeyframeEase(0, Math.max(0.1, oi))); }
      try { p.setTemporalEaseAtKey(idx, ei, eo); } catch (e) {}
      p.setInterpolationTypeAtKey(idx, KeyframeInterpolationType.BEZIER, hold ? KeyframeInterpolationType.HOLD : KeyframeInterpolationType.BEZIER);
      try { if (p.isSpatial) { p.setSpatialAutoBezierAtKey(idx, false); p.setSpatialContinuousAtKey(idx, false); } } catch (e) {}
    }
  }
  function forma(L) { return L.property("ADBE Root Vectors Group").property("forma"); }
  function shapeDe(D, g) { var s = new Shape();
    if (g && D.tipo == "caminho" && D.bezier) { var b = [[g[0], g[1]], [g[2], g[3]], [g[4], g[5]], [g[6], g[7]]]; s.vertices = [b[0], b[3]]; s.outTangents = [[b[1][0] - b[0][0], b[1][1] - b[0][1]], [0, 0]]; s.inTangents = [[0, 0], [b[2][0] - b[3][0], b[2][1] - b[3][1]]]; }
    else if (D.bezier) { var b = D.bezier; s.vertices = [b[0], b[3]]; s.outTangents = [[b[1][0] - b[0][0], b[1][1] - b[0][1]], [0, 0]]; s.inTangents = [[0, 0], [b[2][0] - b[3][0], b[2][1] - b[3][1]]]; }
    else if (g) { var v = []; for (var k = 0; k < g.length; k += 2) v.push([g[k], g[k + 1]]); s.vertices = v; }
    else { var v = []; for (var k = 0; k < D.pontos.length; k++) v.push([D.pontos[k][0], D.pontos[k][1]]); s.vertices = v; }
    s.closed = !!D.fechado; return s; }
  function construir(c, D, base, fold, painel) {
    var L = null, cx, cy;
    if (D.tipo == "cartao" || D.tipo == "retangulo" || D.tipo == "sombra") {
      L = c.layers.addShape(); var g = L.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group"); g.name = "forma";
      var r = vg(g).addProperty("ADBE Vector Shape - Rect"); r.property("ADBE Vector Rect Size").setValue([D.w, D.h]); r.property("ADBE Vector Rect Roundness").setValue(D.raio || 0);
      cx = D.x + D.w / 2; cy = D.y + D.h / 2 + (D.tipo == "sombra" ? D.dy : 0); r.property("ADBE Vector Rect Position").setValue([cx, cy]);
      if (D.tipo == "sombra") { addFill(g, [0.03, 0.07, 0.19]); desfoque(L, D.desfoque); }
      else { if (D.preenchimento) { if (D.preenchimento.tipo == "cor") addFill(g, hex(D.preenchimento.cor)); else if (D.traco && lum(D.traco.cor) < 0.7) { var m0 = hex(D.preenchimento.de), m1 = hex(D.preenchimento.para); addFill(g, [(m0[0] + m1[0]) / 2, (m0[1] + m1[1]) / 2, (m0[2] + m1[2]) / 2]); } // a rampa cobriria o contorno colorido
        else { addFill(g, [1, 1, 1]); rampa(L, D.preenchimento); } }
        if (D.traco) addStroke(g, D.traco, 2); sombra(L, D.sombra); }
    } else if (D.tipo == "elipse") {
      L = c.layers.addShape(); var g = L.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group"); g.name = "forma";
      var e = vg(g).addProperty("ADBE Vector Shape - Ellipse"); e.property("ADBE Vector Ellipse Size").setValue([D.w, D.h]);
      cx = D.x + D.w / 2; cy = D.y + D.h / 2; e.property("ADBE Vector Ellipse Position").setValue([cx, cy]);
      if (D.preenchimento) addFill(g, hex(D.preenchimento.cor)); if (D.traco) addStroke(g, D.traco, 2); if (D.desfoque) desfoque(L, D.desfoque);
    } else if (D.tipo == "caminho") {
      L = c.layers.addShape(); var g = L.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group"); g.name = "forma";
      var p = vg(g).addProperty("ADBE Vector Shape - Group"); var s = shapeDe(D, null); p.property("ADBE Vector Shape").setValue(s);
      var x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (var k = 0; k < s.vertices.length; k++) { x0 = Math.min(x0, s.vertices[k][0]); y0 = Math.min(y0, s.vertices[k][1]); x1 = Math.max(x1, s.vertices[k][0]); y1 = Math.max(y1, s.vertices[k][1]); }
      if (D.preenchimento) addFill(g, hex(D.preenchimento.cor)); if (D.traco) addStroke(g, D.traco, D.bezier ? 2 : 1);
      cx = (x0 + x1) / 2; cy = (y0 + y1) / 2;
    } else if (D.tipo == "texto") {
      L = c.layers.addText(D.texto); var st = L.property("Source Text"); var td = st.value;
      try { td.resetCharStyle(); } catch (er1) {} try { td.resetParagraphStyle(); } catch (er2) {} td.tracking = 0; /* new text inherits the Character panel of whoever runs it: reset everything */ td.font = PESO[D.peso] || "Manrope-SemiBold"; td.fontSize = D.tamanho; td.fillColor = hex(D.cor); td.applyFill = true; td.applyStroke = false;
      td.justification = (D.ancora.charAt(0) == "l") ? ParagraphJustification.LEFT_JUSTIFY : ParagraphJustification.CENTER_JUSTIFY; st.setValue(td); if (st.value.font != td.font) throw "font " + td.font + " is not installed: install the files in fonts/ and restart After Effects";
      var rr = L.sourceRectAtTime(0, false); var cb = D.caixa; cy = (cb[1] + cb[3]) / 2;
      if (D.ancora.charAt(0) == "l") { tr(L, "ADBE Anchor Point").setValue([rr.left, rr.top + rr.height / 2]); cx = cb[0]; }
      else { tr(L, "ADBE Anchor Point").setValue([rr.left + rr.width / 2, rr.top + rr.height / 2]); cx = (cb[0] + cb[2]) / 2; }
      tr(L, "ADBE Position").setValue([cx, cy]); L.name = "t"; return { L: L, cx: cx, cy: cy };
    } else if (D.tipo == "imagem") {
      var ft = app.project.importFile(new ImportOptions(new File(base + D.arquivo))); ft.parentFolder = fold; ft.name = painel + " · " + D.arquivo.split("/").join(" · ");
      L = c.layers.add(ft); cx = D.x + D.w / 2; cy = D.y + D.h / 2; tr(L, "ADBE Position").setValue([cx, cy]);
      tr(L, "ADBE Scale").setValue([100 * D.w / ft.width, 100 * D.h / ft.height]); return { L: L, cx: cx, cy: cy, img: ft };
    }
    tr(L, "ADBE Anchor Point").setValue([cx, cy]); tr(L, "ADBE Position").setValue([cx, cy]);
    return { L: L, cx: cx, cy: cy };
  }
  try {
    var A = IMPZ_ARGS; var T = ler(A.json); var nome = "IMPZ · " + T.painel; var velho = compPorNome(nome); if (velho) velho.remove();
    var c = app.project.items.addComp(nome, 1920, 1080, 1, A.dur || 260, 24); c.parentFolder = pasta("IMPZ · painéis rZ"); c.motionBlur = true;
    var fold = pasta("IMPZ · assets");
    for (var i = 0; i < T.trilhas.length; i++) {
      var tk = T.trilhas[i], D = tk.D; var b = construir(c, D, A.base, fold, T.painel); var L = b.L; if (!L) continue;
      L.name = "T" + tk.n + " " + (D.nome || D.grupo || D.tipo) + (D.tipo == "texto" ? " · " + D.texto : ""); L.comment = D.grupo || "";
      L.motionBlur = true;
      var op0 = (D.opacidade === undefined ? 1 : D.opacidade) * 100; tr(L, "ADBE Opacity").setValue(op0);
      var sc0 = tr(L, "ADBE Scale").value;
      for (var k = 0; k < tk.chaves.length; k++) {
        var ch = tk.chaves[k], tipo = ch[0], ks = ch[1], arr = [];
        if (tipo == "op") { for (var j = 0; j < ks.length; j++) arr.push([ks[j][0], ks[j][1] === null ? op0 : ks[j][1], ks[j][2]]); chaves(tr(L, "ADBE Opacity"), arr); }
        else if (tipo == "sc") {  // imagem que mudou de tamanho (geo): pulso e saída partem do tamanho NOVO, não do original
          var gk = null; if (D.tipo == "imagem") for (var q = 0; q < tk.chaves.length; q++) if (tk.chaves[q][0] == "geo") gk = tk.chaves[q][1];
          for (var j = 0; j < ks.length; j++) { var bx = sc0; if (gk) { var gw = D.w, gh = D.h; for (var m = 0; m < gk.length; m++) if (gk[m][0] <= ks[j][0] + 0.001) { gw = gk[m][1][2]; gh = gk[m][1][3]; } bx = [100 * gw / b.img.width, 100 * gh / b.img.height]; }
            arr.push([ks[j][0], [bx[0] * ks[j][1] / 100, bx[1] * ks[j][1] / 100], ks[j][2]]); }
          chaves(tr(L, "ADBE Scale"), arr); }
        else if (tipo == "dxy") { var p0 = tr(L, "ADBE Position").value; for (var j = 0; j < ks.length; j++) arr.push([ks[j][0], [p0[0] + ks[j][1][0], p0[1] + ks[j][1][1]], ks[j][2]]); chaves(tr(L, "ADBE Position"), arr); }
        else if (tipo == "rot") {  // rZ4: ponteiro gira pela base (1º ponto do path), só rotação
          var pv = D.pontos[0]; tr(L, "ADBE Anchor Point").setValue([pv[0], pv[1]]); tr(L, "ADBE Position").setValue([pv[0], pv[1]]);
          chaves(tr(L, "ADBE Rotate Z"), ks); }
        else if (tipo == "mascx") {  // rZ4: máscara retangular cuja borda direita acompanha a ponta da linha
          var mk = L.property("ADBE Mask Parade").addProperty("ADBE Mask Atom"); mk.name = "revela"; var x0 = tk.mascx0 || 0;
          for (var j = 0; j < ks.length; j++) { var sh = new Shape(); var xr = ks[j][1]; sh.vertices = [[x0, 0], [xr, 0], [xr, 1080], [x0, 1080]]; sh.closed = true; arr.push([ks[j][0], sh, ks[j][2]]); }
          chaves(mk.property("ADBE Mask Shape"), arr); }
        else if (tipo == "trim") { var tm = L.property("ADBE Root Vectors Group").addProperty("ADBE Vector Filter - Trim"); chaves(tm.property("ADBE Vector Trim End"), ks); }
        else if (tipo == "geo") {
          if (D.tipo == "texto") { for (var j = 0; j < ks.length; j++) arr.push([ks[j][0], [ks[j][1][0], ks[j][1][1]], ks[j][2]]); chaves(tr(L, "ADBE Position"), arr); }
          else if (D.tipo == "caminho") { var pp = vg(forma(L)).property("ADBE Vector Shape - Group").property("ADBE Vector Shape"); for (var j = 0; j < ks.length; j++) arr.push([ks[j][0], shapeDe(D, ks[j][1]), ks[j][2]]); chaves(pp, arr); }
          else if (D.tipo == "imagem") { var a1 = [], a2 = []; for (var j = 0; j < ks.length; j++) { var gg = ks[j][1]; a1.push([ks[j][0], [gg[0] + gg[2] / 2, gg[1] + gg[3] / 2], ks[j][2]]); a2.push([ks[j][0], [100 * gg[2] / b.img.width, 100 * gg[3] / b.img.height], ks[j][2]]); } chaves(tr(L, "ADBE Position"), a1); chaves(tr(L, "ADBE Scale"), a2); }
          else { var V = vg(forma(L)); var sp = V.property(D.tipo == "elipse" ? "ADBE Vector Shape - Ellipse" : "ADBE Vector Shape - Rect");
            var ps = sp.property(D.tipo == "elipse" ? "ADBE Vector Ellipse Position" : "ADBE Vector Rect Position"), sz = sp.property(D.tipo == "elipse" ? "ADBE Vector Ellipse Size" : "ADBE Vector Rect Size");
            var a1 = [], a2 = []; for (var j = 0; j < ks.length; j++) { var gg = ks[j][1]; a1.push([ks[j][0], [gg[0] + gg[2] / 2, gg[1] + gg[3] / 2 + (D.tipo == "sombra" ? D.dy : 0)], ks[j][2]]); a2.push([ks[j][0], [gg[2], gg[3]], ks[j][2]]); }
            chaves(ps, a1); chaves(sz, a2); }
          // forma que anda: o ponto de ancoragem vai junto (anchor = position = centro), senão pulso e saída escalam em volta do lugar antigo
          if (D.tipo != "texto" && D.tipo != "imagem") { try {
            var outro = false; for (var q = 0; q < tk.chaves.length; q++) if (tk.chaves[q][0] == "dxy" || tk.chaves[q][0] == "rot") outro = true;
            if (!outro) { var ac = []; for (var j = 0; j < ks.length; j++) { var gg = ks[j][1], cc;
                if (D.tipo == "caminho") { var x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (var m = 0; m < gg.length; m += 2) { x0 = Math.min(x0, gg[m]); y0 = Math.min(y0, gg[m + 1]); x1 = Math.max(x1, gg[m]); y1 = Math.max(y1, gg[m + 1]); } cc = [(x0 + x1) / 2, (y0 + y1) / 2]; }
                else cc = [gg[0] + gg[2] / 2, gg[1] + gg[3] / 2 + (D.tipo == "sombra" ? D.dy : 0)];
                ac.push([ks[j][0], cc, ks[j][2]]); }
              chaves(tr(L, "ADBE Anchor Point"), ac); chaves(tr(L, "ADBE Position"), ac); }
          } catch (ea) { var am = "erro"; try { am = ea.toString(); } catch (x) {} IMPZ_RESULT.aviso = "ancora em " + L.name + ": " + am; } }
        }
      }
      L.inPoint = Math.max(0, tk.entra - 0.05); L.outPoint = Math.min(c.duration, tk.fim + 0.02);
      IMPZ_RESULT.camadas++;
    }
    IMPZ_RESULT.ok = true; IMPZ_RESULT.comp = c.id;
  } catch (e) { var m = "erro"; try { m = e.toString(); } catch (x) {} IMPZ_RESULT.erro = m + (e && e.line ? " linha " + e.line : ""); }
})();
