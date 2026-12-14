#!/usr/bin/env python3
"""Aviso novo no 1º parágrafo do cartão final (o texto está queimado no mp4 do cliente).
uso: python3 aviso.py PASTA_SAIDA "linha 1" "linha 2"     (no máximo 2 linhas; a conta de largura sai na tela)
Cola as letras do próprio cartão (peso idêntico) e gera 75 PNG (quadros 100–174), que acompanham a cortina preta quadro a quadro."""
import sys, os, pickle, subprocess, numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); CARD = os.path.join(H, "template", "Footage", "endcard_pepperstone_1080p.mp4")
out, linhas = sys.argv[1], sys.argv[2:]; os.makedirs(out, exist_ok=True); W, SP = pickle.load(open(H + "/letras.pkl", "rb")); SP = int(SP)
def faixas(b):
    c = list(b.max(0) > .10) + [False]; r, s = [], None
    for i, v in enumerate(c):
        if v and s is None: s = i
        if not v and s is not None: r.append((s, i)); s = None
    return r
def apara(b): r = faixas(b); return b[:, r[0][0]:r[-1][1]]
GL, VAO = {}, {}                                    # letra -> imagem; par -> espaço, tirados das palavras em que cada letra sai separada
for w, b in W.items():
    r = faixas(b); w2 = "".join(c for c in w)
    if len(r) == len(w2):
        for c, (a, z) in zip(w2, r): GL.setdefault(c, b[:, a:z])
        for (c1, (a1, z1)), (c2, (a2, z2)) in zip(zip(w2, r), list(zip(w2, r))[1:]): VAO.setdefault(c1 + c2, a2 - z1)
def palavra(w):
    if w in W: return apara(W[w])
    for q in (w + ".", w + ","):                     # a mesma palavra com pontuação
        if q in W: r = faixas(W[q]); return W[q][:, r[0][0]:r[-2][1]]
    if "CFDs/Margin" in W and w in ("CFDs", "Margin"): b = W["CFDs/Margin"]; r = faixas(b); return b[:, r[0][0]:r[3][1]] if w == "CFDs" else b[:, r[5][0]:r[-1][1]]
    f = [c for c in w if c not in GL]
    if f: sys.exit("a palavra '%s' usa letra que o cartão não tem: %s" % (w, f))
    o = GL[w[0]]
    for a, c in zip(w, w[1:]): o = np.concatenate([o, np.zeros((47, max(0, VAO.get(a + c, 1 if "y" in a + c else 3)))), GL[c]], 1)
    print("montada letra a letra (olhe no PNG):", w); return o
if len(linhas) > 2: sys.exit("só cabem 2 linhas")
al = np.zeros((1080, 2320))
for k, l in enumerate(linhas):
    x, pv = 343, ""
    for w in l.split():
        x += (2 if w[0] in "BDEFILMNPRbhiklmnpru" else 0) + (3 if pv[-1:] in (".", ",") and pv else 0); pv = w; g = palavra(w)
        if x + g.shape[1] > 2320: sys.exit("linha %d comprida demais" % (k + 1))
        s = al[278 + 47 * k:325 + 47 * k, x:x + g.shape[1]]; np.maximum(s, g, out=s); x += g.shape[1] + SP
    print("linha %d termina em x=%d (limite 1780)" % (k + 1, x - SP - 200))
    if x - SP - 200 > 1780: sys.exit("passa da margem: quebre a linha antes")
A = np.frombuffer(subprocess.run([os.environ.get("FFMPEG", "ffmpeg"), "-v", "error", "-i", CARD, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout, np.uint8).reshape(-1, 1080, 1920, 3)
SH = dict(zip(range(100, 120), [-155, -153, -151, -140, -118, -98, -73, -58, -45, -35, -28, -21, -17, -12, -9, -6, -4, -3, -2, -1])); rows = list(range(264, 277)) + list(range(374, 391))
for n in range(100, 175):
    d = SH.get(n, 0); m = al[262:393, 200 - d:2120 - d][..., None]; bg = np.median(A[n].astype(float)[rows], axis=0)[None]; o = np.zeros((1080, 1920, 4), np.uint8); o[262:393, :, :3] = np.clip(bg + (255 - bg) * m, 0, 255); o[262:393, :, 3] = 255; Image.fromarray(o, "RGBA").save("%s/aviso_%04d.png" % (out, n))
fr = Image.fromarray(A[174]).convert("RGBA"); fr.alpha_composite(Image.fromarray(o, "RGBA")); fr.convert("RGB").save(out + "_PREVIA.png"); print("prévia:", out + "_PREVIA.png")
