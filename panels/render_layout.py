#!/usr/bin/env python3
"""Renderiza um painel a partir do <painel>.layout.json (refaz cada chamada gravada; imagens coladas do PNG recortado)."""
import json, os, sys
from PIL import Image
import taste as T

def tup(v):
    return tuple(tup(x) for x in v) if isinstance(v, list) else v

def render(path):
    doc = json.load(open(path)); bg = Image.open(os.path.join(T.HERE, "bg.png")).convert("RGB")
    p = T.P(doc["painel"], doc["fundo_kit"]["navy"], bg, gravar=False)
    base = p.im.copy()
    for L in doc["camadas"]:
        if L["tipo"] == "imagem":
            im = Image.open(os.path.join(T.OUT, L["arquivo"])).convert("RGBA").convert("RGBa").resize((L["w"] * T.S, L["h"] * T.S), Image.LANCZOS).convert("RGBA")
            lay = p.layer(); lay.alpha_composite(im, (L["x"] * T.S, L["y"] * T.S)) if L["x"] >= 0 and L["y"] >= 0 else lay.paste(im, (L["x"] * T.S, L["y"] * T.S), im); p.put(lay); continue
        ch = L["chamada"]; getattr(p, ch["fn"])(*tup(ch["args"]), **{k: tup(v) for k, v in ch["kw"].items()})
    # o vidro do kit recorta o conteúdo, como no After
    from PIL import ImageDraw
    m = Image.new("L", p.im.size, 0); ImageDraw.Draw(m).rounded_rectangle(T.xy(T.PX0, T.PY0, T.PX1, T.PY1), 26 * T.S, fill=255)
    base.paste(p.im, (0, 0), m); p.im = base
    p.save("_do_json"); return os.path.join(T.OUT, doc["painel"] + "_do_json.png")

if __name__ == "__main__":
    for a in sys.argv[1:]:
        print(render(a))
