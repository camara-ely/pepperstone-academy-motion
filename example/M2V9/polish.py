#!/usr/bin/env python3
"""M2V9 timeline polish. Runs after `build.py check` and before `build.py build`. It edits build/timeline/*.json:
1. P01: the cash price line becomes ONE path (Trim Paths) with its tip, its area (mask) and the window that opens at B5a.
2. P02: same for the cash and forward lines in C7.
3. Exits finish before the next state enters; lines leave by Trim Paths, bars shrink, same-place colour changes cross-fade.
Use it as a model: every video with a chart that grows across screens needs something like this."""
import json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); TL = os.path.join(H, "build", "timeline")
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(H, "panels")); import screens as M
FPS = 24
def bez(x, x1, x2):                                   # curva A do kit (saída 50, chegada 90): y 0→1
    if x <= 0: return 0.
    if x >= 1: return 1.
    lo, hi = 0, 1
    for _ in range(40):
        s = (lo + hi) / 2
        if 3 * (1 - s) ** 2 * s * x1 + 3 * (1 - s) * s * s * x2 + s ** 3 < x: lo = s
        else: hi = s
    return 3 * (1 - s) * s * s + s ** 3
def val(seg, t, curva):                               # seg = [(t0,t1,v0,v1)]
    v = seg[0][2]
    for a, b, p, q in seg:
        if t >= a: v = p + (q - p) * curva(min(1, (t - a) / (b - a)))
    return v
out3 = lambda x: 1 - (1 - x) ** 3
def quadros(segs):
    ts = set()
    for a, b, *_ in segs:
        k = math.floor(a * FPS)
        while k <= math.ceil(b * FPS): ts.add(round(k / FPS, 4)); k += 1
    return sorted(ts)
def comp(pts): return [0] + [sum(math.dist(a, b) for a, b in zip(pts[:i + 1], pts[1:i + 1])) for i in range(1, len(pts))]
def frac(pts, x):                                     # fração do comprimento até a abscissa x, e o y ali
    L = comp(pts)
    for i in range(1, len(pts)):
        if x <= pts[i][0] + 1e-6:
            w = max(0, min(1, (x - pts[i - 1][0]) / (pts[i][0] - pts[i - 1][0]))); return 100 * (L[i - 1] + w * (L[i] - L[i - 1])) / L[-1], pts[i - 1][1] + w * (pts[i][1] - pts[i - 1][1])
    return 100., pts[-1][1]
R = lambda v: round(v, 3)
flat = lambda pts: [R(c) for p in pts for c in p]
def lin(l): return [[t, v, "L"] for t, v in l]
def limpa(D):
    p = D.get("preenchimento") or {}
    if p.get("tipo") == "gradiente" and p["de"] == p["para"]: D["preenchimento"] = {"tipo": "cor", "cor": p["de"]}
def carrega(n): return json.load(open(os.path.join(TL, n + ".timeline.json")))
def setas(d):                                         # a ponta da seta chega junto com o fim do traço
    for t in d["trilhas"]:
        D = t["D"]
        if not (D["tipo"] == "caminho" and not D.get("fechado") and len(D.get("pontos") or []) == 3 and not D.get("bezier") and max(math.dist(a, b) for a, b in zip(D["pontos"], D["pontos"][1:])) < 40): continue
        fins = [ks[1][0] for u in d["trilhas"] if u is not t and u["D"].get("grupo") == D.get("grupo") and u["D"]["tipo"] == "caminho" and abs(u["entra"] - t["entra"]) < .8 for k, ks in u["chaves"] if k == "trim"]
        if not fins: continue
        dt = R(max(fins) - .1 - t["entra"])
        if dt <= 0: continue
        for k, ks in t["chaves"]:
            for q in ks:
                if k in ("op", "trim", "sc") and q[0] < t["entra"] + .7: q[0] = R(q[0] + dt)
        t["entra"] = R(t["entra"] + dt)
def saidas(d):                                        # vício da M2V3: o resto da tela antiga sai em 5 quadros ANTES de a nova entrar
    n = 0
    for t in d["trilhas"]:
        o = [ks for k, ks in t["chaves"] if k == "op"]
        if not o or o[0][-1][1] != 0 or len(o[0]) < 2 or t.get("funde"): continue
        T = o[0][-2][0] + .05; n += 1
        for k, ks in t["chaves"]:
            if k in ("op", "sc") and abs(ks[-2][0] + .05 - T) < 1e-3 and len(ks) >= 2: ks[-2][0], ks[-1][0] = R(T - .21), R(T)
            if k in ("op", "sc", "dxy", "trim"): assert all(a[0] <= b[0] for a, b in zip(ks, ks[1:])), (t["D"].get("nome"), k, ks)
        t["fim"] = R(T)
    antes = [(t["D"].get("nome"), t["entra"], e["t"]) for e in d["estados"][1:] for t in d["trilhas"] if e["t"] - .22 < t["entra"] < e["t"] - .001]
    print("  saídas adiantadas:", n, "| peças novas que entram antes da tela:", antes)
def saida_propria(d):                                 # MANUAL 10e: traço apaga pelo Trim; barra encolhe no eixo; nada some seco
    c = [0, 0]
    for t in d["trilhas"]:
        D = t["D"]; ch = dict((k, ks) for k, ks in t["chaves"])
        if "op" not in ch or ch["op"][-1][1] != 0 or D.get("grupo", "").startswith(("calendário", "rollover")): continue
        T = ch["op"][-1][0]; a = R(T - .21)
        if D["tipo"] == "caminho":                    # traço curto, com ponta de seta ou com cursor só esmaece junto: recolher deixaria ponta solta
            pt = D.get("bezier") or D.get("pontos"); g = D.get("grupo", "")
            if sum(math.dist(p, q) for p, q in zip(pt, pt[1:])) < 120 or g in ("tempo", "cash price", "forward price") or "spread" in g or any(u["D"].get("grupo") == g and u["D"]["tipo"] == "caminho" and len(u["D"].get("pontos") or []) == 3 for u in d["trilhas"]): continue
        if D["tipo"] == "caminho" and not D.get("fechado") and "trim" in ch:
            ks = ch["trim"]
            if ks[-1][0] <= a + .01: ks[-1][0] = min(ks[-1][0], R(a - .02)); v = ks[-1][1]; ks[-1:] = [ks[-1][:2] + ["H"], [a, v, "A"], [T, 0]]; c[0] += 1
        elif D["tipo"] == "retangulo" and "geo" not in ch and max(D["w"], D["h"]) > 5 * min(D["w"], D["h"]) and min(D["w"], D["h"]) < 25 and max(D["w"], D["h"]) > 100 and a > t["entra"] + .65:
            x, y, w, h = (D[k] for k in "xywh"); fim_ = [x, y, 1, h] if w > h else [x, y + h - 1, w, 1]
            t["chaves"].append(["geo", [[a, [x, y, w, h], "A"], [T, fim_]]]); c[1] += 1
    print("  traços que se apagam pelo Trim:", c[0], "| barras que encolhem:", c[1])
def geo(t): D = t["D"]; return [(D["caixa"][0] if D["ancora"][0] == "l" else (D["caixa"][0] + D["caixa"][2]) / 2), (D["caixa"][1] + D["caixa"][3]) / 2] if D["tipo"] == "texto" else [D[k] for k in "xywh"]
def ult(t): g = [ks for k, ks in t["chaves"] if k == "geo"]; return g[-1][-1][1] if g else geo(t)
def sai_em(t): o = [ks for k, ks in t["chaves"] if k == "op"][0]; return o[-2][0] + .05 if o[-1][1] == 0 and len(o) > 2 else None
def funde(d):                                         # vício das irmãs: peça que apaga e se redesenha. Aqui ela muda de cor, de tamanho ou de lugar
    nc = 0
    for e in d["estados"][1:]:
        T = e["t"]; saem = [t for t in d["trilhas"] if sai_em(t) is not None and abs(sai_em(t) - T) < .02]; ent = [t for t in d["trilhas"] if T - .01 <= t["entra"] < T + .8]
        for a in saem:
            for b in ent:
                if b.get("_f") or a["D"]["tipo"] != b["D"]["tipo"] or a["D"]["tipo"] not in ("retangulo", "elipse"): continue
                if max(abs(x - y) for x, y in zip(ult(a), geo(b))) > 2: continue
                c0 = b["entra"]; b["_f"] = a["funde"] = 1                                     # mesma caixa, outra cor: cruza no lugar, sem pulo
                b["chaves"] = [["op", [[c0, 0, "N"], [c0 + .25, None]] + [q for k, ks in b["chaves"] if k == "op" for q in ks[2:]]]] + [c for c in b["chaves"] if c[0] == "geo"]
                op_ = [ks for k, ks in a["chaves"] if k == "op"][0]; op_[-2][0], op_[-1][0] = R(c0 + .25), R(c0 + .35); a["chaves"] = [c if c[0] != "sc" else ["sc", c[1][:-2]] for c in a["chaves"]]; a["chaves"] = [c for c in a["chaves"] if c[1]]; a["fim"] = R(c0 + .36); nc += 1; break
    print("  trocas de cor no lugar:", nc)
def cola_texto(d, est_, txt, gr):                      # o mesmo texto muda de tamanho: anda e escala, não some
    T = [e["t"] for e in d["estados"] if e["id"] == est_][0]
    A = [t for t in d["trilhas"] if t["D"]["tipo"] == "texto" and t["D"]["texto"] == txt and t["D"].get("grupo", "").startswith(gr) and sai_em(t) is not None and abs(sai_em(t) - T) < .02]
    B = [t for t in d["trilhas"] if t["D"]["tipo"] == "texto" and t["D"]["texto"] == txt and t["D"].get("grupo", "").startswith(gr) and T - .01 <= t["entra"] < T + .8]
    assert len(A) == 1 and len(B) == 1, (est_, txt, gr, len(A), len(B)); a, b = A[0], B[0]; ca = dict((k, ks) for k, ks in a["chaves"]); cb = dict((k, ks) for k, ks in b["chaves"])
    k0 = a.get("_k", 1.0); k1 = k0 * (b["D"]["tamanho"] / a.get("_tam", a["D"]["tamanho"])); bx = b["D"]["caixa"]; alvo = [bx[0] if a["D"]["ancora"][0] == "l" else (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2]
    dx = [alvo[0] - geo(b)[0], alvo[1] - geo(b)[1]]; g = ca.get("geo", []) + [[T, ult(a), "A"], [R(T + .6), alvo]] + [[q[0], [q[1][0] + dx[0], q[1][1] + dx[1]]] + q[2:] for q in cb.get("geo", [])]
    ks = a.get("_sc", []) + [[T, 100 * k0, "A"], [R(T + .6), 100 * k1]]; a["chaves"] = [c for c in a["chaves"] if c[0] not in ("geo", "sc", "dxy", "op")] + [["op", ca["op"][:2] + cb["op"][2:]], ["geo", g], ["sc", ks]]; a["_k"], a["_sc"], a["_tam"] = k1, ks, b["D"]["tamanho"]; a["fim"] = b["fim"]
    # entrada: sobe 18 px como os outros textos
    y = g[0][1]; t0 = a["entra"]; a["chaves"] = [c if c[0] != "geo" else ["geo", [[t0, [y[0], y[1] + 18], "N"], [R(t0 + .5), y]] + g] for c in a["chaves"]]; a["_ini"] = 1; d["trilhas"].remove(b)
def grupo_unico(d):                                   # calendários: só opacidade, no mesmo tempo, sem encolher peça por peça
    for t in d["trilhas"]:
        if t["D"].get("grupo", "").startswith(("calendário", "rollover")):
            t["chaves"] = [c for c in t["chaves"] if not (c[0] == "sc" and c[1][-1][1] == 96 and len(c[1]) == 2)]
            t["chaves"] = [[k, ks[:-2] if k == "sc" and ks[-1][1] == 96 else ks] for k, ks in t["chaves"]]
def junto(d):                                         # "Same market": ícone com as mesmas chaves do quadrado
    for t in d["trilhas"]:
        if t["D"].get("grupo") == "mercado" and t["D"]["tipo"] == "imagem" and not t.get("funde"):
            q = [c for c in d["trilhas"] if c["D"].get("grupo") == "mercado" and c["D"]["tipo"] == "cartao" and abs(c["entra"] - t["entra"]) < .3]
            if q: t["entra"] = q[0]["entra"]; t["chaves"] = json.loads(json.dumps(q[0]["chaves"])); t["fim"] = q[0]["fim"]
def sem_escala_velha(d):                              # camada que já andou (geo): sai só por opacidade, senão escala em volta do lugar antigo
    n = 0
    for t in d["trilhas"]:
        g = [ks for k, ks in t["chaves"] if k == "geo"]
        if not g or t["D"]["tipo"] == "texto": continue
        t0 = g[0][0][0]
        for c in t["chaves"]:
            if c[0] == "sc" and any(q[0] > t0 for q in c[1]): c[1] = [q for q in c[1] if q[0] <= t0]; n += 1
        t["chaves"] = [c for c in t["chaves"] if c[1]]
    print("  escalas presas ao lugar antigo, removidas:", n)
def grava(n, d):
    funde(d); saidas(d); grupo_unico(d); junto(d); sem_escala_velha(d); saida_propria(d); setas(d)
    for i, t in enumerate(d["trilhas"]):
        t["n"] = i; limpa(t["D"]); [t.pop(k, None) for k in ("_f", "_k", "_sc", "_tam", "_ini")]
    json.dump(d, open(os.path.join(TL, n + ".timeline.json"), "w"), ensure_ascii=False)
def est(d, i): return [e["t"] for e in d["estados"] if e["id"] == i][0]
def troca(d, cond, novas):
    idx = [i for i, t in enumerate(d["trilhas"]) if cond(t)]; assert idx, "não achei as camadas a trocar"
    d["trilhas"] = [t for i, t in enumerate(d["trilhas"]) if i not in idx]
    d["trilhas"][idx[0]:idx[0]] = novas; print("  trocadas", len(idx), "camadas por", len(novas))
def nova(D, entra, fim, ch, **k): return dict(n=0, D=D, entra=entra, fim=fim, chaves=ch, estados={}, **k)
def op(t0, sai=None): 
    k = [[t0 - .02, 0, "N"], [t0 + .1, None]]
    return ["op", k + ([[sai, None, "O"], [sai + .3, 0]] if sai else [])]
cam = lambda g, pts, fech, **k: dict(tipo="caminho", nome=g, grupo=g.split(" · ")[0], pontos=[list(p) for p in pts], fechado=fech, **k)

# ---------------- P01 · linha do cash
d = carrega("P01"); e = lambda i: est(d, i); fim = d["sai"] + .8
U = [(e("B1a") + .35, e("B1a") + 2.3, 0, .5), (e("B1b"), e("B1b") + .85, .5, .8), (e("B2a"), e("B2a") + .6, .8, .88), (e("B2b"), e("B2b") + .6, .88, .95), (33.7, 34.6, .95, 1.2),
     (e("B4a"), e("B4a") + .8, 1.2, 1.4), (e("B4b"), e("B4b") + 1.0, 1.4, 1.55), (e("B5a") + .55, e("B5a") + 1.5, 1.55, 3.3), (e("B5b") + .03, e("B5b") + 2.0, 3.3, 5.6)]
Z = [(e("B5a"), e("B5a") + .6, M.G1, M.G2)]; A = lambda x: bez(x, .5, .1)
pts_u = [(0, M._r[0][1])] + [p for p in M._r[1:] if p[0] < 5.6] + [(5.6, M.yu(5.6))]
geom = lambda lar: [(410 + u * lar, y) for u, y in pts_u]
tz, tt = quadros(Z), quadros(U + Z); trim, tip, mas = [], [], []
for t in tt:
    u = val(U, t, out3); lar = val(Z, t, A); g = geom(lar); x = 410 + u * lar; f, y = frac(g, x); trim.append((t, R(f))); tip.append((t, [R(x - 11), R(y - 11), 22, 22])); mas.append((t, R(x)))
area = lambda lar: geom(lar) + [(geom(lar)[-1][0], 690), (410, 690)]; t0 = U[0][0]
geoL = lin([(t, flat(geom(val(Z, t, A)))) for t in tz]); geoA = lin([(t, flat(area(val(Z, t, A)))) for t in tz])
troca(d, lambda t: t["D"].get("grupo") == "linha" and not (t["D"]["tipo"] == "elipse" and t["D"]["x"] < 405), [
    nova(cam("linha · área", area(M.G1), True, preenchimento={"tipo": "cor", "cor": "#5A8CFF"}, opacidade=26 / 255), t0, fim, [op(t0), ["geo", geoA], ["mascx", lin(mas)]], mascx0=0),
    nova(cam("linha · traço", geom(M.G1), False, traco={"cor": "#2F6BFF", "largura": 5, "opacidade": 1.0}), t0, fim, [op(t0), ["trim", lin(trim)], ["geo", geoL]]),
    nova(dict(tipo="elipse", nome="linha · ponta", grupo="linha", x=tip[0][1][0], y=tip[0][1][1], w=22, h=22, preenchimento={"tipo": "cor", "cor": "#2F6BFF"}, traco={"cor": "#FFFFFF", "largura": 4, "opacidade": 1.0}), t0, fim, [op(t0), ["geo", lin(tip)]])])
for i in ("B1b", "B2b", "B4b"): print("  ponta em", i, "final:", [v for t, v in tip if t <= e(i) + 1.05][-1][:2])
for n_, u in (("custo 1", 1), ("custo 2", 2), ("custo 3", 3), ("custo 4", 4), ("custo 5", 5)):
    cruza = next(t for t in [x / 100 for x in range(2300, 4500)] if val(U, t, out3) >= u); ent = min(t["entra"] for t in d["trilhas"] if t["D"].get("grupo") == n_); print("  %s: a linha cruza em %.2f, a moeda entra em %.2f %s" % (n_, cruza, ent, "" if ent >= cruza - .02 else "<<< ANTES"))
grava("P01", d)

# ---------------- P02 · C7
d = carrega("P02"); e = lambda i: est(d, i); sai = e("D1a") - .05; c, f = M._c, M._f
X = [(e("C7a") + .25, e("C7a") + 2.2, c[0][0], c[11][0]), (e("C7b"), e("C7b") + .8, c[11][0], c[17][0]), (e("C7c"), e("C7c") + 1.15, c[17][0], c[-1][0])]; ts = quadros(X); t0 = X[0][0]; nv = []
ac = c + f[::-1]; nv.append(nova(cam("diferença", ac, True, preenchimento={"tipo": "cor", "cor": "#8C82F5"}, opacidade=34 / 255), t0, sai + .35, [op(t0, sai), ["mascx", lin([(t, R(val(X, t, out3))) for t in ts])]], mascx0=0))
for g, P, cor in (("cash price", c, "#2F6BFF"), ("forward price", f, "#7C5CE8")):
    q = [(t, *frac(P, val(X, t, out3)), val(X, t, out3)) for t in ts]
    nv.append(nova(cam(g, P, False, traco={"cor": cor, "largura": 5, "opacidade": 1.0}), t0, sai + .35, [op(t0, sai), ["trim", lin([(t, R(a)) for t, a, _, _ in q])]]))
    nv.append(nova(dict(tipo="elipse", nome=g + " · ponta", grupo=g, x=q[0][3] - 11, y=R(q[0][2] - 11), w=22, h=22, preenchimento={"tipo": "cor", "cor": cor}, traco={"cor": "#FFFFFF", "largura": 4, "opacidade": 1.0}), t0, sai + .35, [op(t0, sai), ["geo", lin([(t, [R(x - 11), R(y - 11), 22, 22]) for t, _, y, x in q])]]))
troca(d, lambda t: t["D"].get("grupo") in ("diferença",) or (t["D"].get("grupo") in ("cash price", "forward price") and t["D"]["tipo"] != "texto"), nv)
for t in d["trilhas"]:                                # irmãos com o mesmo peso (o do Cash vem do 40 Bold reduzido)
    if t["D"]["tipo"] == "texto" and t["D"].get("grupo", "").startswith("forward cfd") and t["D"]["texto"] in ("Sell", "Buy", "Forward CFD") and e("D3a") - .1 < t["entra"] < e("D5b"): t["D"]["peso"] = 700
# os rótulos da boleta viajam com ela
for tx, gr in (("Sell", "cash cfd"), ("Buy", "cash cfd"), ("Cash CFD", "cash cfd")): cola_texto(d, "D3a", tx, gr)
for tx, gr in (("Cash CFD", "cash cfd"), ("Forward CFD", "forward cfd")): cola_texto(d, "D5a", tx, gr)
# E2b: o "i" do Forward anda com a plataforma e só então acende
T = e("E2b"); gi = [t for t in d["trilhas"] if t["D"].get("grupo") == "forward cfd · i"]
for tp in ("elipse", "texto"):
    q = sorted([t for t in gi if t["D"]["tipo"] == tp], key=lambda t: t["entra"])[-2:]; a, b = q; gb = geo(b); o = [ks for k, ks in a["chaves"] if k == "op"][0]
    a["chaves"] = [c for c in a["chaves"] if c[0] not in ("geo", "sc", "dxy", "op")] + [["op", o[:2] + [[R(T + .62), None, "A"], [R(T + .87), 0]]], ["geo", [[T, ult(a), "A"], [R(T + .6), gb]]]]; a["fim"] = R(T + .9); a["funde"] = 1
    so = [x for k, ks in b["chaves"] if k == "op" for x in ks[2:]]; b["entra"] = R(T + .6); b["chaves"] = [["op", [[R(T + .6), 0, "N"], [R(T + .85), None]] + so]]
# 8) título do P02 entra mais cedo
d["titulos"][0]["entra"] = R(d["entra"] + .06)
# 5) o título do E1 acompanha a fala: primeiro a lista, depois "They vary..." na palavra "vary"
k = [i for i, q in enumerate(d["titulos"]) if q["texto"].startswith("They vary")][0]; q = d["titulos"][k]
lista = "Expiry dates, pricing, and availability"
d["titulos"][k:k + 1] = [dict(texto=lista, destaque=dict(q["destaque"], inicio=lista.index("availability"), fim=len(lista)), navy=q["navy"], entra=q["entra"], sai=109.86), dict(q, entra=109.87)]
# 4) a moeda sobe, passa por cima da etiqueta e desce no lugar: não cruza "Forward price"
T = e("C5b"); m = [t for t in d["trilhas"] if t["D"].get("grupo") == "custo" and t["D"]["tipo"] == "imagem" and any(k == "geo" and abs(ks[0][0] - T) < .05 for k, ks in t["chaves"])]
assert len(m) == 1, len(m); g = [ks for k, ks in m[0]["chaves"] if k == "geo"][0]; A_, B_ = g[0][1], g[-1][1]
c0 = (A_[0] + A_[2] / 2, A_[1] + A_[3] / 2); c3 = (B_[0] + B_[2] / 2, B_[1] + B_[3] / 2); c1 = (c0[0] + 120, 250); c2 = (c3[0] + 20, 250)
def pos(s_):
    x, y = [(1 - s_) ** 3 * c0[i] + 3 * (1 - s_) ** 2 * s_ * c1[i] + 3 * (1 - s_) * s_ * s_ * c2[i] + s_ ** 3 * c3[i] for i in (0, 1)]
    w, h = A_[2] + (B_[2] - A_[2]) * s_, A_[3] + (B_[3] - A_[3]) * s_
    return [R(x - w / 2), R(y - h / 2), R(w), R(h)]
g[:] = [[R(T + .75 * i / 18), pos(bez(i / 18, .45, .35)), "L"] for i in range(19)]
# 6) "Daily funding applies" viaja com o cartão; só o " applies" esmaece ao chegar
T = e("D3a")
def acha(tp, ini):
    q = [t for t in d["trilhas"] if t["D"].get("grupo") == "funding" and t["D"]["tipo"] == tp and ini(t)]; assert len(q) == 1, (tp, len(q)); return q[0]
for tp in ("imagem", "texto"):
    a = acha(tp, lambda t: t["entra"] < T - .1); b = acha(tp, lambda t: T - .1 <= t["entra"] < T + 1.2)
    ga = geo(a); gb = geo(b); op_a = [ks for k, ks in a["chaves"] if k == "op"][0]; op_b = [ks for k, ks in b["chaves"] if k == "op"][0]
    a["chaves"] = [c for c in a["chaves"] if c[0] not in ("geo", "sc", "dxy", "op")]
    if tp == "imagem":
        T4 = e("D4a"); sai_ = [[R(T4 - .21), None, "O"], [R(T4), 0]]          # a moeda apaga junto com o texto "Daily funding" (como a de "No daily funding")
        a["chaves"] += [["op", op_a[:2] + sai_], ["geo", [[T, ga, "A"], [R(T + .6), gb]]]]; a["fim"] = R(T4); d["trilhas"].remove(b)
    else:
        a["chaves"] += [["op", op_a[:2] + [[R(T + .78), None, "A"], [R(T + .98), 0]]], ["geo", [[T, ga, "A"], [R(T + .6), gb]]]]; a["fim"] = R(T + 1.0)
        b["entra"] = R(T + .6); b["chaves"] = [["op", [[R(T + .6), 0, "N"], [R(T + .78), None]] + op_b[2:]]]
    a["funde"] = 1
# F1a -> F1b: "Same market" é UMA peça (quadrado de fora + de dentro + gráfico): mesma posição e escala sempre.
# Anda e encolhe pela camada (Position + Scale), nunca pelo tamanho do retângulo: assim o ponto de ancoragem vai junto
# e o pulso não "puxa" o quadrado de fora para o lugar antigo.
T = e("F1b"); antes = lambda ks: [q for q in ks if q[0] < T - .1]
def uma(tp):
    q = sorted([t for t in d["trilhas"] if t["D"].get("grupo") == "mercado" and t["D"]["tipo"] == tp and t["entra"] >= e("F1a") - .1], key=lambda t: t["entra"]); return q
cartao, icone, rot = uma("cartao"), uma("imagem"), uma("texto"); A_, = cartao[:1]; I_ = icone[0]
assert len(rot) == 2, len(rot)
for extra in cartao[1:] + icone[1:]: d["trilhas"].remove(extra)
a_, b_ = rot; centro = lambda D: (D["x"] + D["w"] / 2, D["y"] + D["h"] / 2)
novo = (420, 580); velho = centro(A_["D"]); desl = [R(novo[0] - velho[0]), R(novo[1] - velho[1])]; k = R(100 * 220 / A_["D"]["w"])
ent = {kk: antes(ks) for kk, ks in A_["chaves"] if kk in ("op", "sc")}                    # a mesma entrada para os dois
for t in (A_, I_):
    t["entra"] = A_["entra"]; t["fim"] = d["sai"] + .8; t["funde"] = 1
    t["chaves"] = [["op", [list(q) for q in ent["op"]]], ["sc", [list(q) for q in ent["sc"]] + [[T, 100, "A"], [R(T + .6), k, "A"], [121.9, k, "A"], [122.1, R(k * .96), "A"], [122.45, k]]], ["dxy", [[T, [0, 0], "A"], [R(T + .6), desl]]]]
cb = lambda D: ((D["caixa"][0] + D["caixa"][2]) / 2, (D["caixa"][1] + D["caixa"][3]) / 2)
kt = R(100 * b_["D"]["tamanho"] / a_["D"]["tamanho"]); dt_ = [R(cb(b_["D"])[i] - cb(a_["D"])[i]) for i in (0, 1)]
op_a = [ks for kk, ks in a_["chaves"] if kk == "op"][0]; dxy = [ks for kk, ks in a_["chaves"] if kk == "dxy"]
a_["chaves"] = [["op", op_a[:2]], ["dxy", (dxy[0][:2] if dxy else []) + [[T, [0, 0], "A"], [R(T + .6), dt_]]], ["sc", [[T, 100, "A"], [R(T + .6), kt, "A"], [121.9, kt, "A"], [122.1, R(kt * .96), "A"], [122.45, kt]]]]
a_["fim"] = d["sai"] + .8; a_["funde"] = 1; d["trilhas"].remove(b_)
for t in d["trilhas"]:                                # a pista reta só começa quando a curva chega nela
    D = t["D"]
    if D["tipo"] == "caminho" and len(D.get("pontos") or []) == 2 and D["pontos"][0][0] == 738 and D["pontos"][1][0] == 1570:
        for _, ks in t["chaves"]:
            for k in ks: k[0] = R(k[0] + .4)
        t["entra"] = R(t["entra"] + .4)
grava("P02", d); print("ok")
