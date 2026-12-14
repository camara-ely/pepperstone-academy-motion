#!/usr/bin/env python3
"""Gera e confere a linha do tempo de cada painel, FORA do After.
uso: python3 linha_do_tempo.py montagem.json            (gera tudo e imprime a conferência)
     python3 linha_do_tempo.py montagem.json P03        (só um painel)
Saída: <saida>/timeline/<painel>.timeline.json  (lido pelo montar.jsx). Formato do montagem.json: COMO_MONTAR.md.
Gatilho de tela = segundos, "palavra" (1ª vez que ela é dita depois da tela anterior) ou "palavra#2" (2ª vez).
"trocas": "limpas" no montagem.json: o que sai some em 5 quadros ANTES de o novo entrar; peça pequena que muda de lugar some e nasce lá, sem atravessar a tela."""
import json, os, re, hashlib, math, sys

def norm(w): return re.sub(r"[^a-z0-9$%+.\-]", "", w.lower().replace("’", "'").replace("'", "")).strip(".-")

class Video:
    def __init__(s, cfgp):
        s.cfg = json.load(open(cfgp, encoding="utf-8")); s.dir = os.path.dirname(os.path.abspath(cfgp))
        ex = lambda p: os.path.join(s.dir, os.path.expanduser(p)) if not os.path.isabs(os.path.expanduser(p)) else os.path.expanduser(p)
        s.telas = ex(s.cfg["telas"]); s.out = os.path.join(ex(s.cfg["saida"]), "timeline"); os.makedirs(s.out, exist_ok=True)
        s.pal = [(float(t), norm(w)) for t, w in json.load(open(ex(s.cfg["palavras"]), encoding="utf-8"))]
        s.erros = []; s.avisos = []

    def tempo(s, g, depois, ate, onde):
        if isinstance(g, (int, float)): return float(g)
        w, _, n = g.partition("#"); n = int(n or 1); w = norm(w)
        ach = [t for t, x in s.pal if x == w and t > depois - 0.05 and t <= ate]
        if len(ach) < n:
            s.erros.append("%s: a palavra '%s' não é dita entre %.1f e %.1f s (ditas ali: %s)" % (onde, g, depois, ate, " ".join(x for t, x in s.pal if depois - .05 < t <= ate)[:160])); return depois + 1.0
        return ach[n - 1]

# ---------- casamento de camadas entre telas do mesmo painel
def chave(D):
    t, g = D["tipo"], D.get("grupo", "")
    if t == "texto": return (g, t, D["texto"], D["cor"], round(D["tamanho"]))
    if t == "imagem": return (g, t, D.get("objeto"))
    if t == "caminho": return (g, t, bool(D.get("fechado")), len(D.get("pontos") or []), bool(D.get("bezier")), (D.get("traco") or {}).get("cor"), (D.get("preenchimento") or {}).get("cor"))
    if t in ("cartao", "retangulo"):
        p = D.get("preenchimento") or {}; return (g, t, p.get("cor") or p.get("de"), (D.get("traco") or {}).get("cor"))
    if t == "elipse": return (g, t, (D.get("preenchimento") or {}).get("cor"), (D.get("traco") or {}).get("cor"), bool(D.get("desfoque")))
    return (g, t)

def geo(D):
    t = D["tipo"]
    if t == "texto":
        b = D["caixa"]; return [round(v, 1) for v in ((b[0] if D["ancora"][0] == "l" else (b[0] + b[2]) / 2), (b[1] + b[3]) / 2)]
    if t == "caminho": return [round(v, 1) for p in (D.get("bezier") or D["pontos"]) for v in p]
    return [round(D[k], 1) for k in ("x", "y", "w", "h")]

def salta(a, b):
    """peça pequena que só muda de lugar (mesmo tamanho, mais de 60 px)"""
    if a["tipo"] not in ("texto", "cartao", "retangulo", "elipse", "imagem"): return False
    A, B = geo(a), geo(b); tam = lambda D: (D["caixa"][2] - D["caixa"][0], D["caixa"][3] - D["caixa"][1]) if D["tipo"] == "texto" else (D["w"], D["h"])
    (w, h), (w2, h2) = tam(a), tam(b); return abs(w - w2) < 3 and abs(h - h2) < 3 and h < 140 and w < 420 and math.dist(A[:2], B[:2]) > 60

def caixa(D):
    if D["tipo"] == "texto": return D["caixa"]
    if D["tipo"] == "caminho": p = D.get("bezier") or D["pontos"]; return [min(q[0] for q in p) - 2, min(q[1] for q in p) - 2, max(q[0] for q in p) + 2, max(q[1] for q in p) + 2]
    return [D["x"], D["y"], D["x"] + D["w"], D["y"] + D["h"]]

def toca(p, q): return p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]

def md5(p): return hashlib.md5(open(p, "rb").read()).hexdigest()

def monta(V, P):
    nome, t_in, T_out = P["nome"], float(P["entra"]), float(P["sai"]); t_fim = T_out + 0.8   # T_out = começo da saída do vidro; o conteúdo fica até ela acabar
    est, ant = [], t_in
    for k, tl in enumerate(P["telas"]):
        sid, g = (tl + [None])[:2] if isinstance(tl, list) else (tl, None)
        f = os.path.join(V.telas, sid + ".layout.json")
        if not os.path.exists(f): V.erros.append("%s: não existe %s" % (nome, f)); continue
        doc = json.load(open(f, encoding="utf-8")); tit = [c for c in doc["camadas"] if c.get("kit")]
        if len(tit) != 1: V.erros.append("%s/%s: %d títulos kit (precisa ser 1)" % (nome, sid, len(tit))); continue
        t = t_in + 0.45 if g is None else V.tempo(g, ant, T_out, nome + "/" + sid)
        if est and t < est[-1]["t"] + 0.8: V.avisos.append("%s/%s: empurrada de %.2f para %.2f (0,8 s depois da anterior)" % (nome, sid, t, est[-1]["t"] + 0.8)); t = est[-1]["t"] + 0.8
        for c in doc["camadas"]:
            if c["tipo"] == "imagem" and not os.path.exists(os.path.join(V.telas, c["arquivo"])): V.erros.append("%s/%s: falta a imagem %s" % (nome, sid, c["arquivo"]))
            if c["tipo"] == "caminho" and not (c.get("pontos") or c.get("bezier")): V.erros.append("%s/%s: caminho sem pontos (%s)" % (nome, sid, c.get("nome")))
            if c["tipo"] not in ("cartao", "retangulo", "sombra", "elipse", "caminho", "texto", "imagem"): V.erros.append("%s/%s: tipo '%s' não é importado" % (nome, sid, c["tipo"]))
        est.append(dict(id=sid, t=round(t, 3), navy=bool(doc["fundo_kit"]["navy"]), tit=tit[0], cam=[c for c in doc["camadas"] if not c.get("kit")])); ant = t
    if not est: return None
    comp = lambda a, b: a["tipo"] != "imagem" or md5(os.path.join(V.telas, a["arquivo"])) == md5(os.path.join(V.telas, b["arquivo"])) or (abs(a["w"] - b["w"]) < 2 and abs(a["h"] - b["h"]) < 2 and a.get("objeto") not in ("icone",))
    limpas = V.cfg.get("trocas") == "limpas"; desliza = set(P.get("desliza", []))
    tr, ativas = [], []
    for si, E in enumerate(est):
        usadas, novas, resto = set(), [], []
        for exato in (True, False):                       # 1º quem ficou igual no mesmo lugar; depois quem se transforma
            fila = E["cam"] if exato else resto
            for D in fila:
                par = None
                for x in ativas:
                    if id(x) in usadas or x["k"] != chave(D) or not comp(x["e"][si - 1], D): continue
                    if exato and geo(x["e"][si - 1]) != geo(D): continue
                    if limpas and not exato and D.get("grupo", "") not in desliza and salta(x["e"][si - 1], D): continue
                    par = x; break
                if par: usadas.add(id(par)); par["e"][si] = D
                elif exato: resto.append(D)
                else:
                    x = dict(k=chave(D), e={si: D}, s0=si, sai=None); tr.append(x); novas.append(x)
        for x in ativas:
            if id(x) not in usadas: x["sai"] = si
        ativas = [x for x in ativas if id(x) in usadas] + novas
    GT = V.cfg.get("gatilhos", {})
    for si, E in enumerate(est):
        novas = sorted([x for x in tr if x["s0"] == si], key=lambda x: x["e"][si]["z"]); grupos = []
        for x in novas:
            g = x["e"][si].get("grupo", "")
            if g not in grupos: grupos.append(g)
        fim = est[si + 1]["t"] if si + 1 < len(est) else T_out
        pg = min(0.15, max(0.04, 0.45 * (fim - E["t"]) / max(1, len(grupos))))        # a tela fica pronta antes da metade dela
        for x in novas:
            g = x["e"][si].get("grupo", ""); irm = [y for y in novas if y["e"][si].get("grupo", "") == g]; n = len(irm)
            gt = GT.get(E["id"], {}).get(g); base = E["t"] + pg * grupos.index(g) if gt is None else max(E["t"], V.tempo(gt, E["t"], T_out, E["id"] + "/" + g))
            x["te"] = round(base + min(0.06, 0.7 / max(1, n)) * irm.index(x), 3)
    for x in tr:
        D, te = x["e"][x["s0"]], x["te"]; t = D["tipo"]; ch = []; g = D.get("grupo", "")
        peq = max(D.get("w", 999), D.get("h", 999)) < 140 or "chip" in g or "fundo" in D.get("nome", "")
        if t == "texto": ch += [["op", [[te, 0, "N"], [te + .12, None]]], ["dxy", [[te, [0, 18], "N"], [te + .5, [0, 0]]]]]                      # texto sobe, sem bounce
        elif t == "caminho" and not D.get("fechado"):
            p = D.get("bezier") or D["pontos"]; c = sum(math.dist(a, b) for a, b in zip(p, p[1:])); d = .25 if c < 60 else .35 if c < 150 else .6 if c < 600 else .9
            ch += [["op", [[te - .01, 0, "H"], [te, None]]], ["trim", [[te, 0, "N"], [te + d, 100]]]]                                           # linha se desenha
        elif t == "sombra" or (t == "elipse" and D.get("desfoque")): ch += [["op", [[te + .1, 0, "N"], [te + .55, None]]]]
        elif t in ("caminho",): ch += [["op", [[te, 0, "N"], [te + .12, None]]], ["sc", [[te, 92, "N"], [te + .4, 100]]]]
        elif peq: ch += [["op", [[te, 0, "N"], [te + .08, None]]], ["sc", [[te, 82, "N"], [te + .27, 100.9, "A"], [te + .55, 100]]]]            # bounce leve do ETF
        else: ch += [["op", [[te, 0, "N"], [te + .12, None]]], ["sc", [[te, 92, "N"], [te + .4, 101, "A"], [te + .62, 100]]]]                    # cartão
        s = sorted(x["e"])
        for a, b in zip(s, s[1:]):
            A, B = x["e"][a], x["e"][b]
            if geo(A) != geo(B):
                T = est[b]["t"]
                if g == "ponteiro" and t == "caminho":
                    an = lambda Q: math.degrees(math.atan2(Q["pontos"][-1][1] - Q["pontos"][0][1], Q["pontos"][-1][0] - Q["pontos"][0][0])); ch.append(["rot", [[T, round(an(A) - an(D), 3), "A"], [T + .6, round(an(B) - an(D), 3)]]])
                else: ch.append(["geo", [[T, geo(A), "A"], [T + .6, geo(B)]]])
        for pu in P.get("pulsos", []):                                                                                                          # pulso: afunda e volta, nunca passa de 100
            if pu["grupo"] == g and t in ("cartao", "retangulo", "elipse", "imagem") and not D.get("desfoque"):
                tp = V.tempo(pu["t"], t_in, T_out, nome + "/pulso"); 
                if te + .7 < tp and (x["sai"] is None or tp + .6 < est[x["sai"]]["t"]): ch.append(["sc", [[tp, 100, "A"], [tp + .2, 92 if peq else 97, "A"], [tp + .55, 100]]])
        if x["sai"] is not None and limpas:
            T = est[x["sai"]]["t"]; u = x["e"][max(x["e"])]; chegam = [y for y in tr if y["s0"] == x["sai"]]; sub = [y["te"] for y in chegam if y["e"][y["s0"]].get("grupo", "") == g]
            funde = [y for y in chegam if (lambda N: N["tipo"] == u["tipo"] and len(geo(N)) == len(geo(u)) and max(abs(p - q) for p, q in zip(geo(N), geo(u))) <= (8 if t == "texto" else 2) and (t != "texto" or N["texto"] == u["texto"]) and t != "imagem")(y["e"][y["s0"]])]
            if funde: y = funde[0]; x["funde"] = y["fundida"] = T; ch += [["op", [[T + .05, None, "O"], [T + .3, 0]]]]; x["fim"] = T + .33        # mesma peça, só muda a cor: cruza no lugar
            else:
                cob = [y["te"] for y in chegam if toca(caixa(y["e"][y["s0"]]), caixa(u))]; T = max(T, min(cob) if cob else (min(sub) if sub else T)); a = max(T - .22, te + .3); b = max(T - .02, a + .12); ch += [["op", [[a, None, "L"], [b, 0]]]]; x["fim"] = b + .03
                if t != "texto" and not (t == "imagem" and any(k == "geo" for k, _ in ch)): ch.append(["sc", [[a, 100, "O"], [b, 97]]])
        elif x["sai"] is not None:
            T = est[x["sai"]]["t"] - .05; ch += [["op", [[T, None, "O"], [T + .3, 0]]]]
            if t != "texto" and not (t == "imagem" and any(k == "geo" for k, _ in ch)): ch.append(["sc", [[T, 100, "O"], [T + .3, 96]]])
            x["fim"] = T + .35
        else: x["fim"] = t_fim
        j = {}
        for k, ks in ch: j.setdefault(k, []).extend(ks)
        x["ch"] = []
        for k, ks in j.items():
            m = []
            for q in sorted(ks, key=lambda q: q[0]):
                if m and abs(m[-1][0] - q[0]) < 1e-3: m[-1] = q
                else: m.append(q)
            x["ch"].append([k, m])
        if x["te"] + .3 > x["fim"]: V.avisos.append("%s: '%s' (%s) entra em %.2f e já sai em %.2f" % (nome, D.get("nome"), est[x["s0"]]["id"], x["te"], x["fim"]))
    for x in tr:                                                          # quem funde entra cruzando, sem pulo, subida nem traço
        if "fundida" in x:
            T = x["fundida"]; x["te"] = round(T - .05, 3); x["ch"] = [[k, [q for q in ks if q[0] > T + .65]] for k, ks in x["ch"]]; resto = [q for k, ks in x["ch"] if k == "op" for q in ks]
            x["ch"] = [[k, ks] for k, ks in x["ch"] if k != "op" and len(ks) > 1] + [["op", [[T - .05, 0, "N"], [T + .2, None]] + resto]]
    tits = []
    for si, E in enumerate(est):
        if tits and tits[-1]["texto"] == E["tit"]["texto"]: continue
        tits.append(dict(texto=E["tit"]["texto"], destaque=E["tit"].get("destaque"), navy=E["navy"], entra=round(t_in + .3 if si == 0 else E["t"] - .15, 3)))
    for a, b in zip(tits, tits[1:]):
        if a["navy"] != b["navy"]: a["sai"] = round(b["entra"] + .12, 3)
        else: b["entra"] = round(b["entra"] + .13, 3); a["sai"] = round(b["entra"] - .01, 3)   # o titulo antigo sai inteiro antes de o novo entrar
    tits[-1]["sai"] = round(t_fim + 1, 3)
    # empilhamento: respeita o z de TODAS as telas (o z de uma camada que fica muda de tela em tela)
    dep = {id(x): set() for x in tr}
    for si in range(len(est)):
        fila = sorted([x for x in tr if si in x["e"]], key=lambda x: x["e"][si]["z"])
        for a, b in zip(fila, fila[1:]): dep[id(b)].add(id(a))
    ordem, feito = [], set()
    while len(ordem) < len(tr):
        livres = [x for x in tr if id(x) not in feito and dep[id(x)] <= feito]
        if not livres: V.avisos.append("%s: a ordem das camadas se contradiz entre telas; confira nos pares" % nome); livres = [x for x in tr if id(x) not in feito]
        x = min(livres, key=lambda x: (x["e"][x["s0"]]["z"], x["s0"])); ordem.append(x); feito.add(id(x))
    tr = ordem
    doc = dict(painel=nome, entra=t_in, sai=T_out, estados=[dict(id=E["id"], t=E["t"], navy=E["navy"]) for E in est], titulos=tits,
               trilhas=[dict(n=i, D=x["e"][x["s0"]], entra=x["te"], fim=round(x["fim"], 3), chaves=x["ch"], estados={str(k): v for k, v in x["e"].items()}, **({"funde": 1} if "funde" in x else {})) for i, x in enumerate(tr)])
    json.dump(doc, open(os.path.join(V.out, nome + ".timeline.json"), "w"), ensure_ascii=False)
    # ---------- conferência
    ev = sorted([(a[0], b[0]) for x in tr for k, ks in x["ch"] for a, b in zip(ks, ks[1:]) if a[1] != b[1]] + [(q["entra"], q["entra"] + .6) for q in tits])
    print("\n%s  vidro %.2f–%.2f s  |  %d telas, %d camadas, %d títulos" % (nome, t_in, T_out, len(est), len(tr), len(tits)))
    for i, E in enumerate(est):
        f = est[i + 1]["t"] if i + 1 < len(est) else T_out; nv = [x for x in tr if x["s0"] == i]; pr = max([x["te"] + .6 for x in nv] + [E["t"]])
        dita = " ".join(w for t, w in V.pal if E["t"] - .05 <= t < f)[:70]
        print("  %-7s %7.2f–%7.2f %s pronta em %.2f | novas %d transf. %d | “%s”" % (E["id"], E["t"], f, "navy " if E["navy"] else "claro", pr, len(nv), sum(1 for x in tr if i in x["e"] and i > x["s0"] and geo(x["e"][i]) != geo(x["e"][max(k for k in x["e"] if k < i)])), dita))
        if pr > f - .3: V.avisos.append("%s/%s: só fica pronta em %.2f e a próxima entra em %.2f" % (nome, E["id"], pr, f))
    c = t_in + .9
    for a, b in ev + [(T_out, T_out)]:
        if a - c > 2.5: V.avisos.append("%s: parado %.1f s, de %.2f a %.2f%s" % (nome, a - c, c, a, "  <<< passa de 4 s: dê um pulso ou um estado" if a - c > 4 else ""))
        c = max(c, b)
    return doc

if __name__ == "__main__":
    V = Video(sys.argv[1]); so = sys.argv[2:]; ps = [p for p in V.cfg["paineis"] if not so or p["nome"] in so]
    todos = V.cfg["paineis"]
    for a, b in zip(todos, todos[1:]):
        if a["sai"] + .75 > b["entra"]: V.erros.append("%s só termina de sair em %.2f e %s entra em %.2f" % (a["nome"], a["sai"] + .75, b["nome"], b["entra"]))
    for p in ps: monta(V, p)
    pu = V.cfg.get("pulseira")
    if pu and abs(todos[0]["entra"] - (pu["entra"] + 3.3)) > .02: V.erros.append("o 1º painel tem de entrar 3,30 s depois da pulseira: %.2f (está %.2f)" % (pu["entra"] + 3.3, todos[0]["entra"]))
    br = sorted(V.cfg.get("brolls", []), key=lambda b: b["entra"])
    for b in br:
        p = b["arquivo"]; p = os.path.expanduser(p); p = p if os.path.isabs(p) else os.path.join(V.dir, p)
        if not os.path.exists(p): V.erros.append("b-roll %s: não existe %s" % (b["nome"], p))
    print("\nAVISOS (%d)" % len(V.avisos)); [print("  ·", a) for a in V.avisos]
    print("ERROS (%d)" % len(V.erros)); [print("  ✗", e) for e in V.erros]; sys.exit(1 if V.erros else 0)
