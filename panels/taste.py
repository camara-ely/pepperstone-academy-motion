#!/usr/bin/env python3
"""Esboços de recomposição da M2V2 (design taste). PIL, 1920x1080 reais, supersample 2x.
Cada painel registra a caixa do herói e as caixas de texto para a checagem automática."""
import math, os, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 2
W, H = 1920, 1080
PX0, PY0, PX1, PY1 = 160, 79, 1760, 1001           # vidro 1600 x 922
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "_out"); os.makedirs(OUT, exist_ok=True)   # your screens file overrides this: T.OUT = <folder>
FONT = os.path.join(HERE, "..", "fonts", "Manrope-VariableFont_wght.ttf")

INK = (22, 30, 56); MUTED = (111, 125, 158); WHITE = (244, 247, 255)
BLUE = (47, 107, 255); BLUE_N = (110, 160, 255); DEEP = (22, 63, 168)
GREEN = (32, 178, 112); RED = (226, 70, 84); ORANGE = (226, 150, 22)


def font(size, wght=600):
    f = ImageFont.truetype(FONT, int(size * S))
    f.set_variation_by_axes([wght])
    return f


def xy(*v):
    return [int(round(x * S)) for x in v]


def _ser(v):
    if isinstance(v, (list, tuple)):
        return [_ser(x) for x in v]
    if isinstance(v, float):
        return round(v, 3)
    return v


def _tup(v):
    if isinstance(v, list):
        return tuple(_tup(x) for x in v)
    return v


def _hex(c):
    return "#%02X%02X%02X" % tuple(int(x) for x in c[:3]) if c else None


def objeto(fn):
    """Objeto com volume: desenhado numa tela própria, recortado e gravado como imagem."""
    def w(self, *a, **k):
        if self.depth > 0 or not self.gravar:
            r = fn(self, *a, **k)
            cz = getattr(self, "_cruz", None)
            if cz and self.depth == 0:
                self._cruz = None; self.cross(*cz)
            return r
        base = self.im; self.im = Image.new("RGBA", base.size, (0, 0, 0, 0)); self.depth += 1
        try:
            r = fn(self, *a, **k)
        finally:
            self.depth -= 1
        obj = self.im; self.im = base
        bb = obj.getbbox()
        if bb:
            x0, y0 = bb[0] // S * S, bb[1] // S * S
            x1, y1 = -(-bb[2] // S) * S, -(-bb[3] // S) * S
            crop = obj.crop((x0, y0, x1, y1)).convert("RGBa").resize(((x1 - x0) // S, (y1 - y0) // S), Image.LANCZOS).convert("RGBA")
            self.n_img += 1
            nome = "%s_%02d.png" % (fn.__name__, self.n_img)
            pasta = os.path.join(OUT, self.name + "_assets"); os.makedirs(pasta, exist_ok=True)
            crop.save(os.path.join(pasta, nome))
            self._r(dict(tipo="imagem", objeto=fn.__name__, arquivo=self.name + "_assets/" + nome,
                         x=x0 // S, y=y0 // S, w=(x1 - x0) // S, h=(y1 - y0) // S))
        self.im.alpha_composite(obj)
        cz = getattr(self, "_cruz", None)
        if cz:
            self._cruz = None; g0 = self.grp; self.grp = g0 + " · risco"; self.cross(*cz); self.grp = g0
        return r
    w.__name__ = fn.__name__
    return w


def kit_nivel(size, wght):
    if size >= 50:
        return 40, 700
    return min(size, 30), min(wght, 600)


class P:
    def __init__(self, name, navy, bg, gravar=True):
        self.navy = navy; self.name = name
        self.rec = []; self.depth = 0; self._pend = None; self.grp = "geral"; self.n_img = 0; self.gravar = gravar
        self.im = bg.resize((W * S, H * S)).filter(ImageFilter.GaussianBlur(14 * S)).convert("RGBA")
        self.texts = []; self.sizes = set(); self.hero = None
        self.depth += 1; self.panel(); self.depth -= 1

    # ---------- gravação
    def _r(self, d, chamada=None):
        if self.depth > 0 or not self.gravar:
            return
        d = dict(d); d["id"] = "L%03d" % (len(self.rec) + 1); d["grupo"] = self.grp; d["z"] = len(self.rec) + 1
        d.setdefault("nome", d["grupo"] + " · " + d.get("tipo", ""))
        if chamada:
            d["chamada"] = {"fn": chamada[0], "args": _ser(list(chamada[1])), "kw": _ser(chamada[2])}
        self.rec.append(_ser_dict(d))

    def _in(self):
        self.depth += 1

    def _out(self):
        self.depth -= 1

    # ---------- base
    def layer(self):
        return Image.new("RGBA", self.im.size, (0, 0, 0, 0))

    def put(self, lay):
        self.im.alpha_composite(lay)

    def shadow(self, box, r, blur=24, off=14, a=70):
        self._r(dict(tipo="sombra", x=box[0], y=box[1], w=box[2] - box[0], h=box[3] - box[1], raio=r, desfoque=blur, dy=off, opacidade=a / 255), ("shadow", (box, r, blur, off, a), {}))
        lay = self.layer(); d = ImageDraw.Draw(lay)
        x0, y0, x1, y1 = box
        d.rounded_rectangle(xy(x0, y0 + off, x1, y1 + off), r * S, fill=(8, 18, 48, a))
        self.put(lay.filter(ImageFilter.GaussianBlur(blur * S)))

    def grad(self, box, top, bot, r, a=255):
        self._r(dict(tipo="retangulo", x=box[0], y=box[1], w=box[2] - box[0], h=box[3] - box[1], raio=r,
                     preenchimento={"tipo": "gradiente", "de": _hex(top), "para": _hex(bot)}, opacidade=a / 255), ("grad", (box, top, bot, r, a), {}))
        x0, y0, x1, y1 = xy(*box)
        g = Image.new("RGBA", (1, y1 - y0))
        for i in range(y1 - y0):
            t = i / max(1, y1 - y0 - 1)
            g.putpixel((0, i), tuple(int(top[k] * (1 - t) + bot[k] * t) for k in range(3)) + (a,))
        g = g.resize((x1 - x0, y1 - y0))
        m = Image.new("L", g.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, g.size[0] - 1, g.size[1] - 1], r * S, fill=255)
        lay = self.layer(); lay.paste(g, (x0, y0), m); self.put(lay)

    def panel(self):
        box = (PX0, PY0, PX1, PY1)
        self.shadow(box, 26, 40, 20, 90)
        if self.navy:
            self.grad(box, (8, 29, 70), (2, 14, 38), 26)
        else:
            self.grad(box, (246, 249, 255), (228, 237, 252), 26)
        lay = self.layer(); d = ImageDraw.Draw(lay)
        col = (255, 255, 255, 10) if self.navy else (120, 145, 200, 22)
        for x in range(PX0 + 40, PX1, 80):
            d.line(xy(x, PY0, x, PY1), fill=col, width=S)
        for y in range(PY0 + 40, PY1, 80):
            d.line(xy(PX0, y, PX1, y), fill=col, width=S)
        m = Image.new("L", self.im.size, 0); ImageDraw.Draw(m).rounded_rectangle(xy(*box), 26 * S, fill=255)
        clipped = self.layer(); clipped.paste(lay, (0, 0), m); self.put(clipped)
        # brilho suave no canto
        g = self.layer(); gd = ImageDraw.Draw(g)
        gd.ellipse(xy(PX0 - 200, PY0 - 260, PX0 + 560, PY0 + 280), fill=(80, 140, 255, 46 if not self.navy else 34))
        g = g.filter(ImageFilter.GaussianBlur(90 * S)); c = self.layer(); c.paste(g, (0, 0), m); self.put(c)
        # moldura fina 2 px
        lay = self.layer(); ImageDraw.Draw(lay).rounded_rectangle(xy(PX0 - 8, PY0 - 8, PX1 + 8, PY1 + 8), 30 * S, outline=(255, 255, 255, 120), width=int(1.5 * S))
        self.put(lay)

    # ---------- primitivas
    def d(self):
        return ImageDraw.Draw(self.im)

    def card(self, box, r=24, navy=None, outline=None, ow=3, a=255, shadow=True):
        navy = self.navy if navy is None else navy
        tr = outline or ((90, 130, 220) if navy else (205, 217, 244)); tw = ow if outline else 1.5
        self._r(dict(tipo="cartao", nome=self.grp + " · cartão", x=box[0], y=box[1], w=box[2] - box[0], h=box[3] - box[1], raio=r,
                     preenchimento={"tipo": "gradiente", "de": _hex((24, 52, 108) if navy else (255, 255, 255)), "para": _hex((16, 38, 86) if navy else (246, 249, 255))},
                     opacidade=a / 255, traco={"cor": _hex(tr), "largura": tw, "opacidade": 1.0 if outline else (150 / 255 if navy else 1.0)},
                     sombra=({"desfoque": self._sh(shadow)[0], "dy": self._sh(shadow)[1], "opacidade": self._sh(shadow)[2] / 255, "cor": "#081230"} if shadow else None)),
                ("card", (box,), dict(r=r, navy=navy, outline=outline, ow=ow, a=a, shadow=shadow)))
        self._in()
        try:
            self._card(box, r, navy, outline, ow, a, shadow)
        finally:
            self._out()

    def _sh(self, shadow):
        if isinstance(shadow, (tuple, list)):
            return tuple(shadow)
        return (22, 16, 110 if self.navy else 55)

    def _card(self, box, r, navy, outline, ow, a, shadow):
        if shadow:
            b, dy, al = self._sh(shadow)
            self.shadow(box, r, b, dy, al)
        if navy:
            self.grad(box, (24, 52, 108), (16, 38, 86), r, a)
        else:
            self.grad(box, (255, 255, 255), (246, 249, 255), r, a)
        lay = self.layer()
        ImageDraw.Draw(lay).rounded_rectangle(xy(*box), r * S, outline=outline or ((90, 130, 220, 150) if navy else (205, 217, 244, 255)), width=int((ow if outline else 1.5) * S))
        self.put(lay)

    def text(self, x, y, s, size, col=None, wght=600, anchor="mm", track=True):
        col = col or (WHITE if self.navy else INK)
        size = 46 if size == 44 else size
        size, wght = kit_nivel(size, wght)
        f = font(size, wght)
        d = self.d()
        d.text(xy(x, y), s, font=f, fill=col, anchor=anchor)
        bb = d.textbbox(xy(x, y), s, font=f, anchor=anchor)
        bb = [v / S for v in bb]
        self._r(dict(tipo="texto", nome=self.grp + " · " + s, texto=s, x=x, y=y, ancora=anchor, fonte="Manrope", peso=wght, tamanho=size, cor=_hex(col), caixa=bb),
                ("text", (x, y, s, size, col, wght, anchor, False), {}))
        if track:
            self.texts.append((s, size, bb)); self.sizes.add(size)
        return bb

    def number(self, x, y, s, size=60, col=None, wght=700, anchor="mm"):
        """hero number: keeps the size you ask for (text() snaps anything from 50 up to 40)"""
        global kit_nivel
        k = kit_nivel; kit_nivel = lambda a, b: (a, b)
        try: return self.text(x, y, s, size, col, wght, anchor)
        finally: kit_nivel = k

    def title(self, plain, key, after="", y=183, align="c", mode="color", x=None):
        self._in()
        try:
            self._title(plain, key, after, y, align, mode, x)
        finally:
            self._out()
        if self._pend:
            self._r(*self._pend)
        self._pend = None

    def _title(self, plain, key, after="", y=183, align="c", mode="color", x=None):
        size = 53.5
        f = font(size, 300); fk = font(size, 500)
        d = self.d()
        parts = [(plain, False), (key, True), (after, False)]
        widths = [d.textlength(p, font=fk if k else f) / S for p, k in parts]
        total = sum(widths)
        if total > 1440:
            size = 53.5 * 1440 / total; f = font(size, 300); fk = font(size, 500)
            widths = [d.textlength(p, font=fk if k else f) / S for p, k in parts]; total = sum(widths)
        x0 = x if x is not None else ((PX0 + PX1) / 2 - total / 2 if align == "c" else PX0 + 80)
        cx = x0
        key_col = BLUE_N if self.navy else BLUE
        for (p, k), w in zip(parts, widths):
            if not p:
                continue
            if k and mode == "chip":
                lay = self.layer(); ImageDraw.Draw(lay).rounded_rectangle(xy(cx - 12, y - 44, cx + w + 12, y + 46), 16 * S, fill=key_col + (46,)); self.put(lay); d = self.d()
            d.text(xy(cx, y), p, font=fk if k else f, fill=key_col if k else (WHITE if self.navy else INK), anchor="lm")
            if k and mode == "underline":
                d.line(xy(cx, y + 44, cx + w, y + 44), fill=key_col, width=7 * S)
            cx += w
        self.texts.append((plain + key + after, size, [x0, y - 36, x0 + total, y + 40])); self.sizes.add(size)
        self._pend = (dict(tipo="texto", nome="título", kit=True, texto=plain + key + after, x=x0, y=y, ancora="lm", fonte="Manrope", peso=300, tamanho=size,
                     cor=_hex(WHITE if self.navy else INK), destaque={"inicio": len(plain), "fim": len(plain) + len(key), "cor": _hex(key_col), "peso": 500, "modo": mode},
                     caixa=[x0, y - 36, x0 + total, y + 40]), ("title", (plain, key, after), dict(y=y, align=align, mode=mode, x=x)))
        return

    def chip(self, x, y, s, col, size=34, filled=True, w=None):
        size = min(size, 28)
        f = font(size, 600)
        tw = self.d().textlength(s, font=f) / S
        w = w or tw + 56
        h = size * 1.9
        box = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
        g0 = self.grp; self.grp = g0 + " · chip " + s
        self._r(dict(tipo="cartao", nome=self.grp + " · fundo", x=box[0], y=box[1], w=w, h=h, raio=h / 2,
                     preenchimento={"tipo": "cor", "cor": _hex(col if filled else ((14, 34, 80) if self.navy else (255, 255, 255)))},
                     traco=(None if filled else {"cor": _hex(col), "largura": 3, "opacidade": 1.0}), sombra={"desfoque": 12, "dy": 8, "opacidade": 70 / 255, "cor": "#081230"}),
                ("chip_fundo", (x, y, s, col, size, filled, w), {}))
        self._r(dict(tipo="texto", nome=self.grp + " · texto", texto=s, x=x, y=y, ancora="mm", fonte="Manrope", peso=600, tamanho=size, cor=_hex(WHITE if filled else col),
                     caixa=list(box)), ("text", (x, y, s, size, WHITE if filled else col, 600, "mm", False), {}))
        self.grp = g0
        self._in()
        try:
            return self._chip(box, h, s, col, size, filled, x, y)
        finally:
            self._out()

    def chip_fundo(self, x, y, s, col, size=34, filled=True, w=None):
        size = min(size, 28)
        f = font(size, 600)
        tw = self.d().textlength(s, font=f) / S
        w = w or tw + 56
        h = size * 1.9
        box = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
        self._in()
        try:
            self._chip(box, h, s, col, size, filled, x, y, sem_texto=True)
        finally:
            self._out()

    def _chip(self, box, h, s, col, size, filled, x, y, sem_texto=False):
        self.shadow(box, h / 2, 12, 8, 70)
        lay = self.layer(); ld = ImageDraw.Draw(lay)
        if filled:
            ld.rounded_rectangle(xy(*box), h / 2 * S, fill=col + (255,))
        else:
            ld.rounded_rectangle(xy(*box), h / 2 * S, fill=((14, 34, 80, 255) if self.navy else (255, 255, 255, 255)), outline=col, width=3 * S)
        self.put(lay)
        if not sem_texto:
            self.text(x, y, s, size, WHITE if filled else col, 600)
        return box

    def line(self, pts, col, w=6, a=255):
        self._r(dict(tipo="caminho", pontos=list(pts), fechado=False, traco={"cor": _hex(col), "largura": w, "opacidade": a / 255}), ("line", (pts, col, w, a), {}))
        lay = self.layer(); ImageDraw.Draw(lay).line([c for p in pts for c in xy(*p)], fill=col + (a,), width=int(w * S), joint="curve"); self.put(lay)

    def dash(self, p0, p1, col, w=3, seg=14, a=220):
        self._r(dict(tipo="caminho", pontos=[p0, p1], fechado=False, traco={"cor": _hex(col), "largura": w, "opacidade": a / 255, "tracejado": [seg, seg]}), ("dash", (p0, p1, col, w, seg, a), {}))
        n = max(1, int(math.dist(p0, p1) // seg))
        lay = self.layer(); d = ImageDraw.Draw(lay)
        for i in range(0, n, 2):
            a0 = (p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n)
            a1 = (p0[0] + (p1[0] - p0[0]) * (i + 1) / n, p0[1] + (p1[1] - p0[1]) * (i + 1) / n)
            d.line(xy(*a0, *a1), fill=col + (a,), width=int(w * S))
        self.put(lay)

    def dot(self, x, y, r, col, ring=None):
        self._r(dict(tipo="elipse", x=x - r, y=y - r, w=2 * r, h=2 * r, preenchimento={"tipo": "cor", "cor": _hex(col)}, traco=({"cor": _hex(ring), "largura": 4, "opacidade": 1.0} if ring else None)), ("dot", (x, y, r, col, ring), {}))
        d = self.d()
        d.ellipse(xy(x - r, y - r, x + r, y + r), fill=col)
        if ring:
            d.ellipse(xy(x - r, y - r, x + r, y + r), outline=ring, width=4 * S)

    def glow(self, x, y, r, col, a=130):
        self._r(dict(tipo="elipse", nome=self.grp + " · brilho", x=x - r, y=y - r, w=2 * r, h=2 * r, preenchimento={"tipo": "cor", "cor": _hex(col)}, opacidade=a / 255, desfoque=r * 0.5), ("glow", (x, y, r, col, a), {}))
        lay = self.layer(); ImageDraw.Draw(lay).ellipse(xy(x - r, y - r, x + r, y + r), fill=col + (a,)); self.put(lay.filter(ImageFilter.GaussianBlur(r * 0.5 * S)))

    def poly(self, pts, fill=None, outline=None, w=3, a=255):
        self._r(dict(tipo="caminho", pontos=list(pts), fechado=True, preenchimento=({"tipo": "cor", "cor": _hex(fill)} if fill else None), opacidade=a / 255,
                     traco=({"cor": _hex(outline), "largura": w, "opacidade": 1.0} if outline else None)), ("poly", (pts, fill, outline, w, a), {}))
        lay = self.layer(); d = ImageDraw.Draw(lay)
        p = [c for q in pts for c in xy(*q)]
        if fill:
            d.polygon(p, fill=fill + (a,))
        if outline:
            d.line(p + p[:2], fill=outline + (255,), width=int(w * S), joint="curve")
        self.put(lay)

    def contorno(self, box, r, col, w, a=255):
        self._r(dict(tipo="cartao", nome=self.grp + " · contorno", x=box[0], y=box[1], w=box[2] - box[0], h=box[3] - box[1], raio=r, preenchimento=None,
                     traco={"cor": _hex(col), "largura": w, "opacidade": a / 255}), ("contorno", (box, r, col, w, a), {}))
        lay = self.layer(); ImageDraw.Draw(lay).rounded_rectangle(xy(*box), r * S, outline=col + (a,), width=int(w * S)); self.put(lay)

    def elipse(self, box, fill=None, outline=None, w=3):
        self._r(dict(tipo="elipse", x=box[0], y=box[1], w=box[2] - box[0], h=box[3] - box[1], preenchimento=({"tipo": "cor", "cor": _hex(fill)} if fill else None),
                     traco=({"cor": _hex(outline), "largura": w, "opacidade": 1.0} if outline else None)), ("elipse", (box, fill, outline, w), {}))
        d = self.d()
        if fill:
            d.ellipse(xy(*box), fill=fill)
        if outline:
            d.ellipse(xy(*box), outline=outline, width=int(w * S))

    def fatia(self, box, a0, a1, fill):
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2; rx, ry = (box[2] - box[0]) / 2, (box[3] - box[1]) / 2
        pts = [(cx, cy)] + [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / 24)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / 24))) for i in range(25)]
        self._r(dict(tipo="caminho", nome=self.grp + " · fatia", pontos=pts, fechado=True, preenchimento={"tipo": "cor", "cor": _hex(fill)}, centro=[cx, cy], angulos=[a0, a1]),
                ("fatia", (box, a0, a1, fill), {}))
        self.d().pieslice(xy(*box), a0, a1, fill=fill)

    def arco(self, box, a0, a1, col, w):
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2; r = (box[2] - box[0]) / 2 - w / 2
        pts = [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / 32)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / 32))) for i in range(33)]
        self._r(dict(tipo="caminho", nome=self.grp + " · arco", pontos=pts, fechado=False, traco={"cor": _hex(col), "largura": w, "opacidade": 1.0, "ponta": "reta"}), ("arco", (box, a0, a1, col, w), {}))
        lay = self.layer(); ImageDraw.Draw(lay).arc(xy(*box), a0, a1, fill=col + (255,), width=int(w * S)); self.put(lay)

    # ---------- objetos com corpo
    @objeto
    def coin(self, x, y, rx, h=34, col=BLUE, side=DEEP, glow=False):
        ry = rx * 0.34
        if glow:
            self.glow(x, y, rx * 1.1, col, 110)
        lay = self.layer(); d = ImageDraw.Draw(lay)
        d.ellipse(xy(x - rx, y + h - ry, x + rx, y + h + ry), fill=side + (255,))
        d.rectangle(xy(x - rx, y, x + rx, y + h), fill=side + (255,))
        d.ellipse(xy(x - rx, y - ry, x + rx, y + ry), fill=col + (255,))
        d.ellipse(xy(x - rx * 0.7, y - ry * 0.65, x + rx * 0.7, y + ry * 0.65), outline=(255, 255, 255, 140), width=3 * S)
        self.put(lay)

    @objeto
    def bar3d(self, x0, y0, x1, y1, col, side):
        self.shadow((x0, y0, x1, y1), 14, 14, 10, 80)
        self.grad((x0, y0, x1, y1), col, side, 14)
        lay = self.layer(); ImageDraw.Draw(lay).rounded_rectangle(xy(x0 + 10, y0 + 10, x0 + 26, y1 - 12), 8 * S, fill=(255, 255, 255, 50)); self.put(lay)

    @objeto
    def person(self, x, y, s, col, w=8):
        d = self.d()
        d.ellipse(xy(x - 0.34 * s, y - s, x + 0.34 * s, y - 0.32 * s), outline=col, width=int(w * S))
        d.arc(xy(x - 0.72 * s, y - 0.2 * s, x + 0.72 * s, y + 1.05 * s), 180, 360, fill=col, width=int(w * S))

    @objeto
    def bulb(self, x, y, s, col):
        d = self.d()
        self.glow(x, y, s * 0.9, (120, 170, 255), 150)
        d = self.d()
        d.ellipse(xy(x - s * 0.5, y - s * 0.55, x + s * 0.5, y + s * 0.45), fill=(255, 224, 130), outline=col, width=5 * S)
        for k in (0.62, 0.82):
            d.line(xy(x - s * 0.22, y + s * k, x + s * 0.22, y + s * k), fill=col, width=7 * S)

    @objeto
    def certificate(self, x, y, w, crossed=False):
        h = w * 0.76
        box = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
        self.card(box, 18, navy=False)
        d = self.d()
        d.rounded_rectangle(xy(box[0] + 14, box[1] + 14, box[2] - 14, box[3] - 14), 10 * S, outline=BLUE, width=4 * S)
        for k, ww in enumerate((0.5, 0.62, 0.4)):
            d.line(xy(box[0] + w * 0.14, box[1] + h * (0.28 + 0.14 * k), box[0] + w * (0.14 + ww), box[1] + h * (0.28 + 0.14 * k)), fill=(150, 170, 215), width=int(w * 0.04 * S))
        d.ellipse(xy(box[2] - w * 0.3, box[3] - h * 0.38, box[2] - w * 0.1, box[3] - h * 0.38 + w * 0.2), fill=BLUE)
        if crossed:
            self._cruz = (x, y, w * 0.62)

    @objeto
    def gold(self, x, y, w, crossed=False):
        def ingot(cx, cy, ww):
            hh = ww * 0.34
            self.poly([(cx - ww / 2, cy + hh), (cx - ww * 0.34, cy), (cx + ww * 0.34, cy), (cx + ww / 2, cy + hh)], fill=(232, 175, 46))
            self.poly([(cx - ww * 0.34, cy), (cx - ww * 0.25, cy - hh * 0.34), (cx + ww * 0.25, cy - hh * 0.34), (cx + ww * 0.34, cy)], fill=(255, 214, 110))
        ingot(x - w * 0.27, y + w * 0.08, w * 0.55); ingot(x + w * 0.27, y + w * 0.08, w * 0.55); ingot(x, y - w * 0.16, w * 0.55)
        if crossed:
            self._cruz = (x, y, w * 0.62)

    @objeto
    def barrel(self, x, y, w, crossed=False):
        h = w * 1.18
        self.shadow((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 40, 14, 12, 80)
        self.grad((x - w / 2, y - h / 2, x + w / 2, y + h / 2), (80, 122, 232), (30, 60, 150), 34)
        d = self.d()
        for k in (-0.26, 0.26):
            d.line(xy(x - w / 2, y + h * k, x + w / 2, y + h * k), fill=(190, 208, 255), width=8 * S)
        d.polygon([c for p in [(x, y - h * 0.13), (x - w * 0.15, y + h * 0.07), (x + w * 0.15, y + h * 0.07)] for c in xy(*p)], fill=WHITE)
        d.ellipse(xy(x - w * 0.15, y - h * 0.02, x + w * 0.15, y + h * 0.14), fill=WHITE)
        if crossed:
            self._cruz = (x, y, w * 0.8)

    def cross(self, x, y, r):
        self.line([(x - r, y + r * 0.8), (x + r, y - r * 0.8)], RED, 16)

    @objeto
    def wallet(self, x, y, w, col=BLUE):
        h = w * 0.68
        self.shadow((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 26, 16, 12, 90)
        self.poly([(x - w * 0.42, y - h / 2 + 6), (x + w * 0.2, y - h / 2 - h * 0.2), (x + w * 0.34, y - h / 2 + 6)], fill=(96, 148, 255))
        self.grad((x - w / 2, y - h / 2, x + w / 2, y + h / 2), (72, 130, 255), (28, 72, 190), 26)
        d = self.d()
        d.rounded_rectangle(xy(x + w * 0.16, y - h * 0.14, x + w * 0.5, y + h * 0.2), 18 * S, fill=(205, 220, 255))
        d.ellipse(xy(x + w * 0.24, y - h * 0.04, x + w * 0.34, y - h * 0.04 + w * 0.1), fill=DEEP)

    @objeto
    def box3d(self, x, y, w, crossed=False):
        a = w / 2
        self.poly([(x, y - a), (x + a, y - a * 0.5), (x, y), (x - a, y - a * 0.5)], fill=(150, 185, 255))
        self.poly([(x - a, y - a * 0.5), (x, y), (x, y + a), (x - a, y + a * 0.5)], fill=(58, 108, 232))
        self.poly([(x + a, y - a * 0.5), (x, y), (x, y + a), (x + a, y + a * 0.5)], fill=(34, 76, 190))
        if crossed:
            self._cruz = (x, y, w * 0.5)

    @objeto
    def warehouse(self, x, y, w, crossed=False):
        a = w / 2
        self.poly([(x - a, y - a * 0.25), (x, y - a * 0.85), (x + a, y - a * 0.25)], fill=(58, 108, 232))
        self.grad((x - a * 0.86, y - a * 0.25, x + a * 0.86, y + a * 0.7), (150, 185, 255), (80, 128, 240), 8)
        d = self.d()
        for k in range(4):
            d.line(xy(x - a * 0.42, y + a * (0.12 + 0.15 * k), x + a * 0.42, y + a * (0.12 + 0.15 * k)), fill=WHITE, width=7 * S)
        if crossed:
            self._cruz = (x, y, w * 0.5)

    @objeto
    def triangle_alert(self, x, y, s, filled=True):
        self.shadow((x - s / 2, y - s / 2, x + s / 2, y + s / 2), 12, 14, 10, 80)
        self.poly([(x, y - s * 0.56), (x - s * 0.62, y + s * 0.46), (x + s * 0.62, y + s * 0.46)], fill=(255, 238, 238), outline=RED, w=8)
        d = self.d()
        d.line(xy(x, y - s * 0.2, x, y + s * 0.12), fill=RED, width=int(s * 0.1 * S))
        d.ellipse(xy(x - s * 0.06, y + s * 0.22, x + s * 0.06, y + s * 0.34), fill=RED)

    # ---------- sistema de ícones (estilo ETF): ladrilho claro arredondado + glifo azul com volume suave
    @objeto
    def icone(self, x, y, s, kind, acento=None):
        u = s / 100.0
        T0 = (238, 243, 255); B = (47, 107, 255); BL = (126, 166, 255); BP = (198, 216, 255); D = (24, 66, 176); W_ = (255, 255, 255)
        self.grad((x - 50 * u, y - 50 * u, x + 50 * u, y + 50 * u), (242, 246, 255), (230, 238, 255), 22 * u)
        lay = self.layer(); d = ImageDraw.Draw(lay)
        d.rounded_rectangle(xy(x - 50 * u, y - 50 * u, x + 50 * u, y + 50 * u), 22 * u * S, outline=(214, 226, 250, 255), width=int(1.5 * S))
        P_ = lambda pts: [c for p in pts for c in xy(*[(x + a * u) if i == 0 else (y + a * u) for i, a in enumerate(p)])]
        R_ = lambda a, b, c, e: xy(x + a * u, y + b * u, x + c * u, y + e * u)
        if kind == "carteira":
            d.polygon(P_([(-28, -20), (14, -34), (22, -20)]), fill=BL + (255,))
            d.rounded_rectangle(R_(-32, -20, 32, 28), int(9 * u * S), fill=B + (255,))
            d.rounded_rectangle(R_(-32, -20, 32, -8), int(6 * u * S), fill=(76, 132, 255, 255))
            d.rounded_rectangle(R_(10, -2, 38, 16), int(6 * u * S), fill=BP + (255,))
            d.ellipse(R_(18, 3, 26, 11), fill=D + (255,))
        elif kind == "caixa":
            d.polygon(P_([(0, -32), (32, -16), (0, 0), (-32, -16)]), fill=BP + (255,))
            d.polygon(P_([(-32, -16), (0, 0), (0, 34), (-32, 18)]), fill=B + (255,))
            d.polygon(P_([(32, -16), (0, 0), (0, 34), (32, 18)]), fill=D + (255,))
            d.line(P_([(-16, -24), (16, -8)]), fill=W_ + (200,), width=int(4 * u * S))
        elif kind == "armazem":
            d.polygon(P_([(-36, -6), (0, -32), (36, -6)]), fill=D + (255,))
            d.rectangle(R_(-30, -6, 30, 32), fill=BP + (255,))
            d.rectangle(R_(-16, 4, 16, 32), fill=B + (255,))
            for k in range(3):
                d.line(P_([(-12, 11 + 8 * k), (12, 11 + 8 * k)]), fill=W_ + (230,), width=int(3 * u * S))
        elif kind == "moeda":
            GD, GM, GL, GR = (176, 112, 20), (226, 152, 34), (250, 198, 84), (255, 232, 160)
            for k, yy in enumerate((14, 2)):
                d.ellipse(R_(-30, yy + 8 - 11, 30, yy + 8 + 11), fill=GD + (255,))
                d.rectangle(R_(-30, yy - 2, 30, yy + 8), fill=GD + (255,))
                d.ellipse(R_(-30, yy - 13, 30, yy + 9), fill=(GM if k else GL) + (255,))
                d.ellipse(R_(-19, yy - 8, 19, yy + 4), outline=GR + (255,), width=int(2.5 * u * S))
        elif kind == "lua":
            d.ellipse(R_(-28, -28, 28, 28), fill=B + (255,))
            m = Image.new("L", lay.size, 0); ImageDraw.Draw(m).ellipse(R_(-12, -40, 36, 10), fill=255)
            cut = Image.new("RGBA", lay.size, (0, 0, 0, 0)); lay = Image.composite(cut, lay, m); d = ImageDraw.Draw(lay)
            sc = acento or BL
            for sx, sy, sr in ((20, -20, 6), (30, 4, 4)):
                d.polygon(P_([(sx, sy - sr * 1.8), (sx + sr * 0.5, sy - sr * 0.5), (sx + sr * 1.8, sy), (sx + sr * 0.5, sy + sr * 0.5), (sx, sy + sr * 1.8), (sx - sr * 0.5, sy + sr * 0.5), (sx - sr * 1.8, sy), (sx - sr * 0.5, sy - sr * 0.5)]), fill=sc + (255,))
        elif kind == "certificado":
            d.rounded_rectangle(R_(-30, -26, 30, 28), int(6 * u * S), fill=W_ + (255,), outline=B + (255,), width=int(3.5 * u * S))
            for k2, ww in enumerate((34, 40, 24)):
                d.line(P_([(-20, -14 + 10 * k2), (-20 + ww, -14 + 10 * k2)]), fill=BL + (255,), width=int(4 * u * S))
            d.ellipse(R_(8, 8, 26, 26), fill=B + (255,)); d.polygon(P_([(11, 24), (8, 36), (17, 31), (26, 36), (23, 24)]), fill=D + (255,))
        elif kind == "ouro":
            def ing(cx, cy, w):
                h = w * 0.34
                d.polygon(P_([(cx - w / 2, cy + h), (cx - w * 0.34, cy), (cx + w * 0.34, cy), (cx + w / 2, cy + h)]), fill=(226, 152, 34, 255))
                d.polygon(P_([(cx - w * 0.34, cy), (cx - w * 0.25, cy - h * 0.34), (cx + w * 0.25, cy - h * 0.34), (cx + w * 0.34, cy)]), fill=(250, 198, 84, 255))
            ing(-16, 8, 34); ing(16, 8, 34); ing(0, -6, 34)
        elif kind == "barril":
            d.rounded_rectangle(R_(-24, -32, 24, 32), int(10 * u * S), fill=B + (255,))
            for yy in (-16, 16):
                d.line(P_([(-24, yy), (24, yy)]), fill=BP + (255,), width=int(4 * u * S))
            d.polygon(P_([(0, -8), (-7, 4), (7, 4)]), fill=W_ + (255,)); d.ellipse(R_(-7, -1, 7, 11), fill=W_ + (255,))
        elif kind == "moeda_azul":
            for k2, yy in enumerate((14, 2)):
                d.ellipse(R_(-30, yy + 8 - 11, 30, yy + 8 + 11), fill=D + (255,))
                d.rectangle(R_(-30, yy - 2, 30, yy + 8), fill=D + (255,))
                d.ellipse(R_(-30, yy - 13, 30, yy + 9), fill=(B if k2 else BL) + (255,))
                d.ellipse(R_(-19, yy - 8, 19, yy + 4), outline=BP + (255,), width=int(2.5 * u * S))
        elif kind == "alavanca":
            d.polygon(P_([(0, 6), (-12, 28), (12, 28)]), fill=B + (255,))
            d.line(P_([(-34, 14), (34, -6)]), fill=D + (255,), width=int(6 * u * S))
            d.ellipse(R_(-34, 0, -18, 10), fill=BL + (255,)); d.rounded_rectangle(R_(18, -30, 36, -10), int(4 * u * S), fill=B + (255,))
        elif kind == "barras":
            for k2, (xx, hh) in enumerate(((-24, 18), (-4, 34), (16, 50))):
                d.rounded_rectangle(R_(xx, 28 - hh, xx + 14, 28), int(4 * u * S), fill=(BL if k2 < 2 else B) + (255,))
            d.line(P_([(-32, 30), (34, 30)]), fill=D + (255,), width=int(3 * u * S))
        elif kind == "grafico":
            d.line(P_([(-30, 22), (-14, 6), (-2, 14), (14, -8), (30, -20)]), fill=B + (255,), width=int(5 * u * S), joint="curve")
            d.line(P_([(-32, 30), (34, 30)]), fill=D + (255,), width=int(3 * u * S))
            d.ellipse(R_(25, -25, 35, -15), fill=D + (255,))
        elif kind == "pessoa":
            d.ellipse(R_(-14, -32, 14, -4), fill=B + (255,))
            d.pieslice(R_(-28, 0, 28, 56), 180, 360, fill=B + (255,))
        elif kind == "lampada":
            d.ellipse(R_(-20, -32, 20, 8), fill=((255, 214, 110) if acento else BL) + (255,))
            d.rounded_rectangle(R_(-10, 6, 10, 18), int(3 * u * S), fill=D + (255,)); d.line(P_([(-8, 24), (8, 24)]), fill=D + (255,), width=int(4 * u * S))
            if acento:
                for ang in (-150, -90, -30):
                    import math as _m
                    a1 = _m.radians(ang); d.line(P_([(26 * _m.cos(a1), -12 + 26 * _m.sin(a1)), (34 * _m.cos(a1), -12 + 34 * _m.sin(a1))]), fill=(236, 168, 54, 255), width=int(3.5 * u * S))
        elif kind == "alvo":
            for rr_, col_ in ((32, BP), (22, BL), (12, B)):
                d.ellipse(R_(-rr_, -rr_, rr_, rr_), fill=col_ + (255,))
            d.ellipse(R_(-4, -4, 4, 4), fill=W_ + (255,))
        elif kind == "raio":
            d.polygon(P_([(6, -34), (-18, 4), (-2, 4), (-8, 34), (18, -6), (2, -6)]), fill=B + (255,))
        elif kind == "sentimento":
            d.rounded_rectangle(R_(-32, -26, 32, 18), int(10 * u * S), fill=B + (255,)); d.polygon(P_([(-14, 16), (-22, 32), (0, 18)]), fill=B + (255,))
            d.line(P_([(-16, 2), (-6, -10), (4, -2), (16, -14)]), fill=W_ + (255,), width=int(4 * u * S), joint="curve")
        elif kind == "jornal":
            d.rounded_rectangle(R_(-30, -26, 30, 28), int(5 * u * S), fill=W_ + (255,), outline=B + (255,), width=int(3.5 * u * S))
            d.rectangle(R_(-22, -18, 2, 2), fill=BL + (255,))
            for yy in (-16, -6, 4):
                d.line(P_([(8, yy), (22, yy)]), fill=B + (255,), width=int(3 * u * S))
            for yy in (12, 20):
                d.line(P_([(-22, yy), (22, yy)]), fill=B + (255,), width=int(3 * u * S))
        elif kind == "alerta":
            d.polygon(P_([(0, -30), (-32, 26), (32, 26)]), fill=(255, 236, 236, 255), outline=(226, 70, 84, 255))
            d.line(P_([(0, -30), (-32, 26), (32, 26), (0, -30)]), fill=(226, 70, 84, 255), width=int(4 * u * S), joint="curve")
            d.line(P_([(0, -10), (0, 8)]), fill=(226, 70, 84, 255), width=int(5 * u * S)); d.ellipse(R_(-3.5, 13, 3.5, 20), fill=(226, 70, 84, 255))
        elif kind == "fechado":
            d.ellipse(R_(-30, -30, 30, 30), fill=(226, 70, 84, 255))
            d.line(P_([(-12, -12), (12, 12)]), fill=W_ + (255,), width=int(6 * u * S)); d.line(P_([(12, -12), (-12, 12)]), fill=W_ + (255,), width=int(6 * u * S))
        elif kind == "spread":
            def tag(x0, y0, w, col, letra):
                d.polygon(P_([(x0, y0), (x0 + 10, y0 - 11), (x0 + w, y0 - 11), (x0 + w, y0 + 11), (x0 + 10, y0 + 11)]), fill=col + (255,))
                d.ellipse(R_(x0 + 7, y0 - 3, x0 + 13, y0 + 3), fill=T0 + (255,))
                f = font(15 * u, 800); d.text(xy(x + (x0 + w * 0.6) * u, y + y0 * u), letra, font=f, fill=W_, anchor="mm")
            tag(-30, -16, 44, D, "S")
            tag(-18, 18, 44, B, "B")
            ac = acento or BL
            d.line(P_([(24, -16), (34, -16)]), fill=ac + (255,), width=int(3 * u * S))
            d.line(P_([(24, 18), (34, 18)]), fill=ac + (255,), width=int(3 * u * S))
            d.line(P_([(31, -16), (31, 18)]), fill=ac + (255,), width=int(3 * u * S))
        self.put(lay)

    @objeto
    def icone_spread(self, x, y, s):
        """Duas linhas de preço (compra e venda) com a faixa do spread entre elas."""
        w = s; h = s * 0.62
        self.grad((x - w / 2, y - h / 2, x + w / 2, y + h / 2), (40, 70, 130), (26, 50, 104), 12)
        lay = self.layer(); d = ImageDraw.Draw(lay)
        ya, yb = y - h * 0.16, y + h * 0.16
        d.rectangle(xy(x - w * 0.38, ya, x + w * 0.38, yb), fill=(74, 142, 255, 70))
        pts_a = [(x - w * 0.38 + i * w * 0.076, ya + (6 if i % 2 else 0) * s / 90) for i in range(11)]
        pts_b = [(px, py + (yb - ya)) for px, py in pts_a]
        d.line([c for p in pts_a for c in xy(*p)], fill=(60, 205, 135, 255), width=int(4 * S), joint="curve")
        d.line([c for p in pts_b for c in xy(*p)], fill=(240, 100, 112, 255), width=int(4 * S), joint="curve")
        self.put(lay)

    @objeto
    def icone_moeda(self, x, y, s):
        """Moedinha dourada em pé, com aro e brilho."""
        rx = s * 0.36; ry = rx * 0.34; t = s * 0.12
        lay = self.layer(); d = ImageDraw.Draw(lay)
        for k in range(2):
            yy = y + s * 0.10 - k * t * 1.15
            d.ellipse(xy(x - rx, yy + t - ry, x + rx, yy + t + ry), fill=(170, 108, 18, 255))
            d.rectangle(xy(x - rx, yy, x + rx, yy + t), fill=(198, 132, 24, 255))
            d.ellipse(xy(x - rx, yy - ry, x + rx, yy + ry), fill=(246, 192, 72, 255))
            d.ellipse(xy(x - rx * 0.66, yy - ry * 0.62, x + rx * 0.66, yy + ry * 0.62), outline=(255, 232, 160, 255), width=int(2.5 * S))
        self.put(lay)

    @objeto
    def icone_lua(self, x, y, s):
        """Lua crescente com duas estrelas pequenas."""
        self.grad((x - s / 2, y - s * 0.31, x + s / 2, y + s * 0.31), (40, 70, 130), (26, 50, 104), 12)
        r = s * 0.22
        lay = self.layer(); d = ImageDraw.Draw(lay)
        d.ellipse(xy(x - r, y - r, x + r, y + r), fill=(255, 226, 150, 255))
        m = self.layer(); ImageDraw.Draw(m).ellipse(xy(x - r * 0.45, y - r * 1.15, x + r * 1.45, y + r * 0.75), fill=(0, 0, 0, 255))
        lay = Image.composite(Image.new("RGBA", lay.size, (0, 0, 0, 0)), lay, m.split()[3])
        dd = ImageDraw.Draw(lay)
        for sx, sy, sr in ((x + r * 0.9, y - r * 0.7, s * 0.05), (x + r * 1.25, y + r * 0.1, s * 0.035)):
            dd.polygon([c for p in [(sx, sy - sr * 2), (sx + sr * 0.6, sy - sr * 0.6), (sx + sr * 2, sy), (sx + sr * 0.6, sy + sr * 0.6), (sx, sy + sr * 2), (sx - sr * 0.6, sy + sr * 0.6), (sx - sr * 2, sy), (sx - sr * 0.6, sy - sr * 0.6)] for c in xy(*p)], fill=(255, 236, 180, 255))
        self.put(lay)

    def curva(self, p0, c1, c2, p1, col, w=2, a=255):
        pts = []
        for i in range(41):
            t = i / 40
            pts.append(((1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * c1[0] + 3 * (1 - t) * t * t * c2[0] + t ** 3 * p1[0],
                        (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * c1[1] + 3 * (1 - t) * t * t * c2[1] + t ** 3 * p1[1]))
        self._r(dict(tipo="caminho", nome=self.grp + " · curva", pontos=pts, bezier=[p0, c1, c2, p1], fechado=False,
                     traco={"cor": _hex(col), "largura": w, "opacidade": a / 255}), ("curva", (p0, c1, c2, p1, col, w, a), {}))
        self._in()
        try:
            lay = self.layer(); ImageDraw.Draw(lay).line([c for p in pts for c in xy(*p)], fill=col + (a,), width=int(w * S), joint="curve"); self.put(lay)
        finally:
            self._out()

    @objeto
    def globe(self, x, y, r):
        self.shadow((x - r, y - r, x + r, y + r), r, 30, 24, 90)
        self.glow(x, y, r * 1.12, (90, 150, 255), 70)
        lay = self.layer(); d = ImageDraw.Draw(lay)
        for i in range(40):
            t = i / 39
            rr = r * (1 - t * 0.85)
            c = (int(40 + 150 * t), int(96 + 130 * t), 236 + int(19 * t))
            d.ellipse(xy(x - rr - r * 0.18 * t, y - rr - r * 0.2 * t, x + rr - r * 0.18 * t, y + rr - r * 0.2 * t), fill=c + (255,))
        m = Image.new("L", lay.size, 0); ImageDraw.Draw(m).ellipse(xy(x - r, y - r, x + r, y + r), fill=255)
        cl = self.layer(); cl.paste(lay, (0, 0), m); self.put(cl)
        lay = self.layer(); d = ImageDraw.Draw(lay)
        for k in (0.34, 0.72, 1.0):
            d.ellipse(xy(x - r * k, y - r, x + r * k, y + r), outline=(255, 255, 255, 150), width=3 * S)
        d.line(xy(x - r, y, x + r, y), fill=(255, 255, 255, 150), width=3 * S)
        for k in (-0.5, 0.5):
            half = r * math.sqrt(1 - k * k)
            d.line(xy(x - half, y + r * k, x + half, y + r * k), fill=(255, 255, 255, 150), width=3 * S)
        self.put(lay)

    @objeto
    def candles(self, x0, y0, seq, step=34, w=22):
        d = self.d()
        for i, (o, c) in enumerate(seq):
            x = x0 + i * step
            col = GREEN if c < o else RED
            top, bot = min(o, c), max(o, c)
            d.line(xy(x, y0 + top - 16, x, y0 + bot + 16), fill=col, width=3 * S)
            d.rounded_rectangle(xy(x - w / 2, y0 + top, x + w / 2, y0 + max(bot, top + 5)), 3 * S, fill=col)

    # ---------- saída
    def set_hero(self, box):
        self.hero = box

    def save(self, sufixo=""):
        out = self.im.convert("RGB").resize((W, H), Image.LANCZOS)
        out.save(os.path.join(OUT, self.name + sufixo + ".png"))
        if self.gravar:
            doc = {"formato": "m2-layout/1", "painel": self.name, "largura": W, "altura": H, "unidade": "px no quadro final 1920x1080",
                   "fundo_kit": {"navy": self.navy, "vidro": [PX0, PY0, PX1, PY1], "obs": "vidro, quadrícula, moldura e transições vêm do kit do After; não importar"},
                   "camadas": self.rec}
            json.dump(doc, open(os.path.join(OUT, self.name + ".layout.json"), "w"), ensure_ascii=False, indent=1)


def _ser_dict(d):
    return {k: (_ser_dict(v) if isinstance(v, dict) else _ser(v)) for k, v in d.items()}


def walk(n, y0, drift, amp, seed):
    out, y, s = [], y0, seed
    for _ in range(n):
        s = (s * 9301 + 49297) % 233280
        c = y - drift + (s / 233280 - 0.5) * amp
        out.append((y, c)); y = c
    return out


def series(x0, x1, y0, y1, n, jit, seed):
    pts, s = [], seed
    for i in range(n):
        s = (s * 9301 + 49297) % 233280
        t = i / (n - 1)
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + ((s / 233280 - 0.5) * jit if 0 < i < n - 1 else 0)))
    return pts


# ============================================================ painéis
def p01(bg):
    p = P("P01_how_far", True, bg)
    p.title("How ", "far", " it moves", align="l", mode="color")
    box = (224, 258, 1250, 937); p.card(box, 28)
    p.text(270, 305, "Price", 34, MUTED if not p.navy else (170, 190, 230), 600, "lm")
    pts = series(300, 1190, 760, 410, 34, 60, 5)
    p.poly(pts + [(1190, 840), (300, 840)], fill=(60, 120, 255), a=50)
    p.dash((300, 760), (1190, 760), (150, 180, 240), 3)
    p.line(pts, BLUE_N, 9)
    p.dot(300, 760, 17, WHITE, BLUE); p.chip(390, 825, "Open", BLUE, 34)
    p.dot(1190, 410, 19, WHITE, GREEN); p.chip(1120, 345, "Close", GREEN, 34)
    # cartões numéricos (números já presentes na rV4)
    for y, lab, val, col in ((258, "Open", "100", WHITE), (610, "Close", "104.14", GREEN)):
        p.card((1330, y, 1696, y + 327), 28, navy=False)
        p.text(1513, y + 92, lab, 34, MUTED, 600)
        p.text(1513, y + 202, val, 96 if val != "104.14" else 96, INK if val == "100" else GREEN, 800)
    p.line([(1275, 410), (1330, 410)], BLUE_N, 4); p.set_hero(box); return p


def seesaw(p, bx0, bx1, by, fx, tilt=0.0, stack=6, coin=88, alert=False, margin=True):
    def beam_y(x):
        return by + (x - fx) * math.tan(math.radians(tilt))
    p.grp = "apoio"
    p.shadow((fx - 300, by + 170, fx + 300, by + 210), 30, 22, 0, 90)
    if alert:
        p.triangle_alert(fx, by + 98, 150)
    else:
        p.poly([(fx, by), (fx - 105, by + 190), (fx + 105, by + 190)], fill=(70, 126, 250))
        p.poly([(fx, by), (fx + 105, by + 190), (fx + 20, by + 190)], fill=(40, 88, 214))
    g0 = p.grp; p.grp = "viga"
    p.line([(bx0, beam_y(bx0)), (bx1, beam_y(bx1))], (24, 73, 194), 38)
    p.line([(bx0, beam_y(bx0) - 9), (bx1, beam_y(bx1) - 9)], (110, 160, 255), 8)
    for x in (bx0, bx1):
        p.dot(x, beam_y(x), 19, (24, 73, 194))
    p.dot(fx, by, 14, WHITE); p.grp = g0
    sx = bx1 - coin - 20
    p.grp = "pilha"
    for i in range(stack):
        p.coin(sx, beam_y(sx) - 62 - i * 54, coin, 36)
    if margin:
        p.grp = "moeda margin"
        mx = bx0 + coin + 20
        p.coin(mx, beam_y(mx) - 62, coin, 36, glow=True)
    return sx, beam_y


def p02a(bg):
    p = P("P02A_alavanca_grande", False, bg)
    p.title("CFDs trade on ", "margin", mode="underline")
    sx, _ = seesaw(p, 330, 1590, 660, 1010, tilt=0.0, stack=6, coin=118, alert=False)
    p.grp = "margin"; p.chip(470, 790, "Margin", BLUE, 44)
    p.grp = "full position value"; p.card((1250, 842, 1690, 937), 24); p.text(1470, 890, "Full position value", 34, INK, 700)
    p.grp = "free capital"; p.card((224, 268, 560, 462), 24); p.wallet(300, 365, 98); p.text(447, 345, "Free", 44, BLUE, 800); p.text(447, 402, "capital", 34, MUTED, 600)
    p.grp = "capital saindo"; p.dash((1330, 360), (575, 360), BLUE, 4); p.coin(760, 340, 44, 16, (150, 188, 255), (110, 150, 235)); p.coin(930, 340, 44, 16, (180, 206, 255), (135, 170, 240))
    p.set_hero((330, 300, 1590, 880)); return p


def p02b(bg):
    p = P("P02B_tres_zonas", False, bg)
    p.title("CFDs trade on ", "margin", align="l", mode="chip")
    # zona 1: sua carteira
    p.card((224, 258, 546, 937), 30); p.text(385, 315, "Your capital", 34, INK, 700)
    p.wallet(385, 470, 190)
    for i in range(4):
        p.coin(385, 800 - i * 52, 96, 34, (150, 188, 255), (100, 140, 232))
    p.text(385, 898, "free to use", 34, MUTED, 600)
    # zona 2: a gangorra
    seesaw(p, 600, 1340, 680, 985, stack=5, coin=96)
    p.chip(710, 800, "Margin", BLUE, 34)
    p.dash((545, 640), (660, 640), BLUE, 4)
    # zona 3: posição
    p.card((1380, 258, 1696, 937), 30); p.text(1538, 315, "Position", 34, INK, 700)
    for i in range(6):
        p.coin(1538, 765 - i * 66, 110, 50)
    p.text(1538, 898, "full value", 34, MUTED, 600)
    p.set_hero((600, 280, 1696, 940)); return p


def p03(bg):
    p = P("P03_long_short", True, bg)
    p.title("Sell to open: ", "going short", align="l", mode="color", x=600)
    p.card((224, 258, 548, 937), 30)
    p.bulb(386, 420, 100, WHITE)
    p.person(386, 690, 120, (190, 210, 255), 11)
    p.text(386, 884, "Your idea", 44, WHITE, 700)
    box = (590, 258, 1696, 937); p.card(box, 30)
    up = series(660, 1110, 810, 420, 16, 80, 9); down = series(1110, 1560, 420, 780, 16, 80, 21)
    p.line(up, GREEN, 15, 130); p.poly(down + [(1560, 880), (1110, 880)], fill=RED, a=70); p.line(down, (255, 110, 120), 17)
    p.dot(660, 810, 14, WHITE, GREEN); p.chip(760, 862, "Buy", GREEN, 34, filled=False)
    p.dot(1110, 420, 20, WHITE, RED); p.chip(1110, 342, "Sell", RED, 44)
    p.dash((1110, 420), (1620, 420), (170, 190, 235), 3); p.line([(1610, 424), (1610, 778)], GREEN, 7)
    p.card((1150, 700, 1400, 856), 22, navy=False, outline=GREEN)
    p.text(1275, 751, "Your short", 34, MUTED, 600); p.text(1275, 814, "Gain", 62, GREEN, 800)
    p.set_hero(box); return p


def p04a(bg):
    p = P("P04A_espelho_duas_colunas", True, bg)
    p.title("Losses may be ", "offset", " by gains", mode="underline")
    cols = [(224, "Your shares", RED, "Shares −", True), (984, "Short CFD", GREEN, "CFD +", False)]
    for x, name, col, tag, shares in cols:
        p.card((x, 270, x + 712, 937), 30)
        if shares:
            p.certificate(x + 130, 378, 172)
        else:
            p.card((x + 44, 312, x + 216, 444), 18, navy=False); p.text(x + 130, 378, "CFD", 62, BLUE, 800)
        p.text(x + 260, 378, name, 44, WHITE, 800, "lm")
        a = series(x + 60, x + 360, 640, 580, 9, 40, 3)
        b = series(x + 360, x + 640, 580, 780 if shares else 480, 9, 40, 8)
        p.line(a, BLUE_N, 13); p.line(b, col, 17)
        p.dash((x + 360, 580), (x + 668, 580), (170, 190, 235), 3)
        p.dot(x + 640, 780 if shares else 480, 18, WHITE, col)
        p.line([(x + 668, 580), (x + 668, 780 if shares else 480)], col, 7)
        p.chip(x + 356, 874, tag, col, 44)
    p.dot(960, 604, 48, (14, 34, 80), BLUE_N); p.text(960, 600, "=", 62, WHITE, 800)
    p.set_hero((224, 270, 1696, 937)); return p


def p04b(bg):
    p = P("P04B_grafico_e_etapas", True, bg)
    p.title("Losses may be ", "offset", " by gains", align="l", mode="color")
    box = (224, 258, 1280, 937); p.card(box, 30)
    p.certificate(330, 350, 150); p.text(432, 350, "Your shares", 44, WHITE, 800, "lm")
    a = series(300, 760, 800, 590, 18, 60, 5); b = series(760, 1180, 590, 800, 14, 50, 11); m = series(760, 1180, 590, 400, 14, 40, 14)
    p.line(a, BLUE_N, 15); p.line(b, (255, 110, 120), 15); p.line(m, GREEN, 15)
    p.dash((760, 590), (1230, 590), (170, 190, 235), 3)
    p.chip(660, 520, "Short CFD", RED, 34); p.dot(760, 590, 16, WHITE, BLUE)
    p.dot(1180, 800, 16, WHITE, RED); p.dot(1180, 400, 16, WHITE, GREEN)
    steps = [("1", "Open the short", True), ("2", "Losses offset", True), ("3", "Close the CFD", False)]
    for i, (n, t, on) in enumerate(steps):
        y = 258 + i * 232
        if on:
            p.card((1330, y, 1696, y + 214), 24, navy=False)
            p.dot(1394, y + 62, 30, BLUE); p.text(1394, y + 61, n, 34, WHITE, 800)
            p.text(1513, y + 152, t, 34, INK, 800)
        else:
            p.contorno((1330, y, 1696, y + 214), 24, (150, 180, 240), 3, 180)
            p.text(1513, y + 82, "?", 62, BLUE_N, 800); p.text(1513, y + 162, t, 34, (150, 170, 215), 600)
    p.set_hero(box); return p


def p05a(bg):
    p = P("P05a_sem_posse", True, bg)
    p.title("No ", "ownership", " involved", mode="chip")
    items = [("Shares", p.certificate, 300, True), ("Gold", p.gold, 300, True), ("Oil", p.barrel, 220, False)]
    for i, (n, fn, w, crossed) in enumerate(items):
        x = 224 + i * 504
        lay_on = i < 2
        p.card((x, 280, x + 464, 880), 30)
        fn(x + 232, 515, w, crossed=lay_on)
        p.text(x + 232, 800, n, 62, WHITE, 800)
        if lay_on:
            p.chip(x + 232, 880, "not owned", RED, 34)
    p.set_hero((224, 280, 1696, 916)); return p


def p05ga(bg):
    p = P("P05A_globo_e_conta", False, bg)
    p.title("Global markets from a ", "single account", mode="underline")
    p.globe(600, 600, 330)
    dots = [((455, 470), GREEN), ((690, 430), ORANGE), ((590, 590), RED), ((770, 660), (146, 96, 230)), ((445, 725), (12, 170, 190))]
    card = (1130, 330, 1696, 880); p.card(card, 34)
    p.wallet(1413, 520, 260); p.text(1413, 740, "One account", 62, INK, 800)
    for (x, y), c in dots:
        pts = [(x, y)]
        for i in range(1, 25):
            t = i / 24
            cx, cy = (x + 1130) / 2, y + 180
            pts.append(((1 - t) ** 2 * x + 2 * (1 - t) * t * cx + t * t * 1150, (1 - t) ** 2 * y + 2 * (1 - t) * t * cy + t * t * 600))
        p.line(pts, c, 5, 200); p.dot(x, y, 26, c, WHITE)
    p.set_hero((270, 270, 1696, 930)); return p


def p05gb(bg):
    p = P("P05B_globo_central_sem_entrega", False, bg)
    p.title("No practical ", "complications", " of ownership", mode="color")
    cx, cy, r = 960, 840, 505
    antes = p.im.copy()
    p.grp = "globo"; p.globe(cx, cy, r)
    m = Image.new("L", p.im.size, 0); ImageDraw.Draw(m).rounded_rectangle(xy(PX0, PY0, PX1, PY1), 26 * S, fill=255)
    antes.paste(p.im, (0, 0), m); p.im = antes
    dots = [((760, 560), GREEN), ((1090, 470), ORANGE), ((940, 720), RED), ((1230, 760), (146, 96, 230)), ((700, 850), (12, 170, 190))]
    p.grp = "mercados"
    for (x, y), c in dots:
        p.dot(x, y, 28, c, WHITE)
    for x, name, fn in ((224, "Delivery", p.box3d), (1456, "Storage", p.warehouse)):
        p.grp = name.lower()
        p.card((x, 270, x + 240, 610), 28)
        fn(x + 120, 410, 150, crossed=True)
        p.text(x + 120, 555, name, 44, INK, 800)
    p.grp = "ligações"; p.dash((760, 560), (470, 440), RED, 4); p.dash((1090, 470), (1452, 420), RED, 4)
    p.grp = "one account"; p.chip(960, 330, "One account", BLUE, 34)
    p.set_hero((cx - r, cy - r, cx + r, PY1)); return p


def p05gc(bg):
    p = P("P05C_globo_conta_no_topo", False, bg)
    p.title("Global markets from a ", "single account", mode="chip")
    cx, cy, r = 960, 890, 532
    antes = p.im.copy()
    p.globe(cx, cy, r)
    m = Image.new("L", p.im.size, 0); ImageDraw.Draw(m).rounded_rectangle(xy(PX0, PY0, PX1, PY1), 26 * S, fill=255)
    antes.paste(p.im, (0, 0), m); p.im = antes
    card = (660, 262, 1260, 400)
    dots = [((690, 590), GREEN), ((1030, 520), ORANGE), ((900, 700), RED), ((1260, 740), (146, 96, 230)), ((650, 800), (12, 170, 190))]
    for (x, y), c in dots:
        pts = []
        for i in range(25):
            t = i / 24
            ccx, ccy = (x + 960) / 2, 440
            pts.append(((1 - t) ** 2 * x + 2 * (1 - t) * t * ccx + t * t * 960, (1 - t) ** 2 * y + 2 * (1 - t) * t * ccy + t * t * 400))
        p.line(pts, c, 5, 210); p.dot(x, y, 28, c, WHITE)
    p.card(card, 34); p.wallet(760, 335, 120); p.text(1060, 331, "One account", 62, INK, 800)
    p.set_hero((cx - r, cy - r, cx + r, PY1)); return p


def p06(bg):
    p = P("P06_moving_parts", False, bg)
    p.title("Several ", "moving parts", align="l", mode="chip")
    cards = ["Margin", "Leverage", "Position size", "Market behaviour"]
    for i, n in enumerate(cards):
        x = 224 + i * 376
        on = i < 3
        if on:
            p.card((x, 290, x + 340, 890), 30, outline=BLUE if i == 2 else None, ow=5)
        else:
            p.contorno((x, 290, x + 340, 890), 30, (140, 170, 235), 4, 200)
            p.text(x + 170, 530, "?", 96, BLUE, 800)
        if i == 0:
            for k in range(3):
                p.coin(x + 170, 600 - k * 62, 108, 44)
        elif i == 1 and on:
            p.poly([(x + 170, 520), (x + 120, 612), (x + 220, 612)], fill=(70, 126, 250))
            p.line([(x + 40, 560), (x + 300, 470)], DEEP, 24); p.coin(x + 70, 515, 42, 22); p.coin(x + 272, 424, 62, 40)
        elif i == 2:
            for k, (ww, hh) in enumerate(((70, 120), (70, 190), (90, 270))):
                bx = x + 44 + k * 92
                p.bar3d(bx, 640 - hh, bx + 74, 640, (96, 148, 255), (30, 74, 196))
        p.text(x + 170, 800, n, 34, INK if on else MUTED, 800)
    p.set_hero((224, 290, 1696, 890)); return p


def p07(bg):
    p = P("P07_fracao_como_area", False, bg)
    p.title("Calculated on the", "", y=190, x=1070)
    p.title("", "full size", y=268, x=1070, mode="underline")
    cx, cy, r = 632, 585, 398
    p.grp = "pizza"
    p.shadow((cx - r, cy - r, cx + r, cy + r), r, 30, 22, 80)
    p.elipse((cx - r, cy - r, cx + r, cy + r), fill=(200, 216, 252))
    p.elipse((cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8), outline=(130, 165, 245), w=6)
    p.grp = "fatia margin"
    p.fatia((cx - r + 8, cy - r - 28, cx + r + 8, cy + r - 28), -90, -30, BLUE)
    p.text(cx + 150, cy - 265, "Margin", 44, WHITE, 800)
    p.grp = "rótulo posição"; p.text(cx, cy + 160, "Full position", 62, DEEP, 800); p.text(cx, cy + 238, "value", 62, DEEP, 800)
    p.grp = "cartão fraction"; p.card((1070, 350, 1696, 616), 28); p.text(1112, 424, "You put up", 34, MUTED, 600, "lm"); p.text(1112, 532, "a fraction", 62, BLUE, 800, "lm")
    p.grp = "cartão full size"; p.card((1070, 668, 1696, 934), 28, outline=DEEP, ow=5); p.text(1112, 742, "P&L is calculated on", 34, MUTED, 600, "lm"); p.text(1112, 850, "the full size", 62, INK, 800, "lm")
    p.grp = "ligações"; p.dash((cx + 220, cy - 330), (1070, 480), BLUE, 4); p.dash((cx + r - 12, cy + 60), (1070, 800), BLUE, 4)
    p.set_hero((cx - r, cy - r - 28, cx + r + 8, cy + r)); return p


def p08(bg):
    p = P("P08_ampliado_nos_dois_sentidos", False, bg)
    p.title("Comparatively ", "large", mode="chip")
    base = 610
    for x, name, col, up in ((224, "In your favour", GREEN, True), (984, "Against you", RED, False)):
        p.grp = name.lower()
        p.card((x, 270, x + 712, 937), 30)
        p.text(x + 356, 332, name, 46, col, 800)
        p.line([(x + 80, base), (x + 632, base)], (150, 165, 205), 5)
        if up:
            p.bar3d(x + 150, base - 70, x + 290, base - 4, (96, 148, 255), (30, 74, 196))
            p.bar3d(x + 420, base - 220, x + 560, base - 4, (60, 200, 132), (24, 140, 90))
            p.text(x + 220, base + 66, "Market move", 34, INK, 700); p.text(x + 490, base + 66, "Your result", 34, col, 800)
        else:
            p.bar3d(x + 150, base + 4, x + 290, base + 70, (96, 148, 255), (30, 74, 196))
            p.bar3d(x + 420, base + 4, x + 560, base + 270, (240, 100, 112), (178, 46, 60))
            p.text(x + 220, base - 56, "Market move", 34, INK, 700); p.text(x + 490, base - 56, "Your result", 34, col, 800)
    p.set_hero((224, 270, 1696, 937)); return p


def p09(bg):
    p = P("P09_pequeno_vs_grande", True, bg)
    p.title("A small move can have ", "a big impact", mode="underline")
    p.card((224, 360, 580, 730), 28)
    p.text(402, 410, "Price chart", 34, (170, 190, 235), 600)
    pts = series(250, 550, 545, 585, 18, 26, 6)
    p.line(pts, BLUE_N, 8); p.dot(550, 585, 14, WHITE, RED)
    p.chip(402, 680, "Small move", BLUE, 34)
    p.dash((590, 545), (680, 545), BLUE_N, 6); p.poly([(715, 545), (676, 522), (676, 568)], fill=BLUE_N)
    # conta como um tanque grande
    box = (730, 250, 1696, 937); p.card(box, 36)
    p.text(1213, 308, "Your account balance", 44, WHITE, 800)
    p.grad((840, 362, 1590, 882), (10, 24, 60), (8, 18, 48), 30)
    p.grad((840, 362, 1590, 640), (150, 44, 62), (110, 30, 48), 30, 190)
    p.grad((840, 640, 1590, 882), (60, 205, 135), (22, 140, 92), 30)
    for k in range(8):
        p.line([(840, 392 + k * 62), (880, 392 + k * 62)], (180, 200, 240), 4)
    p.chip(1215, 500, "Big impact", RED, 62)
    p.set_hero(box); return p


def p10(bg):
    p = P("P10_causas_como_cartoes", False, bg)
    p.title("Prices can react in ", "surprising", " ways", align="l", mode="color")
    box = (224, 400, 1462, 937); p.card(box, 30)
    pts = [(270, 835), (420, 825), (520, 840), (600, 800), (700, 770), (720, 560), (860, 540), (960, 650), (1060, 760), (1160, 770), (1300, 750)]
    p.line(pts, BLUE, 10)
    causes = [("Expectations", 380, 700, 770), ("Surprise", 800, 560, 540), ("Sentiment", 1180, 740, 760)]
    for i, (n, x, tx, ty) in enumerate(causes):
        cx = 224 + 240 + i * 388
        p.card((cx - 170, 258, cx + 170, 388), 22, outline=BLUE if i == 1 else None, ow=5)
        p.text(cx, 323, n, 44, INK, 800)
    p.dash((464, 390), (560, 810), BLUE, 4); p.dash((852, 390), (790, 540), BLUE, 4); p.dash((1240, 390), (1160, 765), BLUE, 4)
    for x, y in ((560, 810), (790, 540), (1160, 765)):
        p.dot(x, y, 15, WHITE, BLUE)
    p.card((1496, 560, 1696, 937), 26, a=190)
    p.contorno((1524, 612, 1668, 740), 14, MUTED, 6)
    for k in range(4):
        p.line([(1544, 646 + 24 * k), (1648, 646 + 24 * k)], MUTED, 8)
    p.text(1596, 800, "Headlines", 34, MUTED, 700); p.text(1596, 846, "and data", 34, MUTED, 700); p.text(1596, 902, "no move", 34, RED, 800)
    p.set_hero(box); return p


def p11(bg):
    p = P("P11_gap_e_slippage", True, bg)
    p.title("Your trade may be filled at the ", "next available price", mode="underline")
    box = (224, 258, 1204, 937); p.card(box, 30)
    hi = walk(9, 470, 0, 150, 4); lo = walk(8, 770, 0, 150, 12)
    p.candles(290, 0, hi, 50, 34); p.candles(740, 0, lo, 52, 34)
    p.dash((260, 440), (1150, 440), WHITE, 4); p.chip(320, 380, "100", BLUE, 34)
    p.dash((260, 780), (1150, 780), (170, 190, 235), 3)
    p.line([(1100, 442), (1100, 778)], (255, 110, 120), 8); p.chip(1015, 615, "Slippage", RED, 34)
    for y, lab, val, col in ((258, "Requested", "100", INK), (610, "Filled", "95", RED)):
        p.card((1250, y, 1696, y + 327), 30, navy=False, outline=BLUE if lab == "Requested" else RED, ow=5)
        p.text(1473, y + 88, lab, 44, MUTED, 700); p.text(1473, y + 210, val, 150, col, 800)
    p.set_hero(box); return p


def p12(bg):
    p = P("P12_conta_e_custos", True, bg)
    p.title("", "Costs", " to factor in", mode="chip")
    p.grp = "conta"; box = (1100, 268, 1696, 937); p.card(box, 36)
    p.text(1398, 328, "Your account", 44, WHITE, 800)
    p.grp = "tanque"
    p.grad((1256, 390, 1540, 880), (10, 24, 60), (8, 18, 48), 44)
    p.grad((1256, 500, 1540, 880), (60, 205, 135), (22, 140, 92), 44)
    p.grad((1256, 500, 1540, 556), (246, 180, 60), (222, 140, 20), 18)
    for i, (n, filled) in enumerate((("Spread", True), ("Commission", True), ("Overnight funding", False))):
        p.grp = n.lower()
        y = 268 + i * 232
        if filled:
            p.card((224, y, 1000, y + 205), 28, navy=False)
            if i == 0:
                p.line([(274, y + 80), (384, y + 80)], GREEN, 10); p.line([(274, y + 125), (384, y + 125)], RED, 10)
            else:
                p.coin(329, y + 98, 55, 26, (246, 188, 70), (200, 130, 20))
            p.text(434, y + 102, n, 62, INK, 800, "lm")
        else:
            p.contorno((224, y, 1000, y + 205), 28, (150, 180, 240), 3, 180)
            p.text(304, y + 102, "?", 96, BLUE_N, 800); p.text(434, y + 102, n, 44, (150, 170, 215), 600, "lm")
    p.grp = "ligações"; p.dash((1256, 528), (1000, 370), ORANGE, 5); p.dash((1256, 540), (1000, 602), ORANGE, 5)
    p.set_hero((224, 268, 1696, 937)); return p


def p13(bg):
    p = P("P13_medidor_e_estados", False, bg)
    p.title("Positions may be ", "closed automatically", mode="underline")
    cx, cy, r = 960, 880, 540
    for a0, a1, c in ((180, 250, (22, 160, 90)), (252, 300, (217, 140, 13)), (302, 360, (224, 53, 59))):
        p.arco((cx - r, cy - r, cx + r, cy + r), a0, a1, c, 92)
    p.line([(cx, cy), (cx + 400 * math.cos(math.radians(330)), cy + 400 * math.sin(math.radians(330)))], INK, 22)
    p.dot(cx, cy, 46, INK)
    p.text(cx, 690, "Account balance", 44, INK, 800)
    p.text(540, 905, "Safe", 44, (22, 160, 90), 800); p.text(cx, 505, "Margin call", 44, (217, 140, 13), 800); p.text(1370, 905, "Stop out", 44, (224, 53, 59), 800)
    p.card((224, 270, 544, 560), 28); p.triangle_alert(384, 372, 120); p.text(384, 468, "Margin call:", 34, INK, 700); p.text(384, 518, "action required", 34, MUTED, 600)
    p.card((1376, 270, 1696, 560), 28, outline=RED, ow=6)
    p.dot(1536, 362, 44, RED); p.line([(1516, 342), (1556, 382)], WHITE, 10); p.line([(1556, 342), (1516, 382)], WHITE, 10)
    p.text(1536, 462, "Positions", 44, INK, 800); p.text(1536, 518, "closed", 44, RED, 800)
    p.set_hero((cx - r, cy - r, cx + r, PY1)); return p


PANELS = [p01, p02a, p02b, p03, p04a, p04b, p05a, p05ga, p05gc, p05gb, p06, p07, p08, p09, p10, p11, p12, p13]


def main():
    bg = Image.open(os.path.join(HERE, "bg.png")).convert("RGB")
    rows = []
    for fn in PANELS:
        p = fn(bg); p.save()
        hx0, hy0, hx1, hy1 = p.hero
        pct = 100 * (hx1 - hx0) * (hy1 - hy0) / ((PX1 - PX0) * (PY1 - PY0))
        near = [s for s, sz, b in p.texts if b[0] < PX0 + 64 or b[2] > PX1 - 64 or b[1] < PY0 + 64 or b[3] > PY1 - 40]
        # sobreposição entre textos
        ov = []
        for i in range(len(p.texts)):
            for j in range(i + 1, len(p.texts)):
                a, b = p.texts[i][2], p.texts[j][2]
                if min(a[2], b[2]) - max(a[0], b[0]) > 2 and min(a[3], b[3]) - max(a[1], b[1]) > 2:
                    ov.append((p.texts[i][0], p.texts[j][0]))
        rows.append(dict(nome=p.name, heroi=round(pct), tamanhos=sorted(p.sizes), perto_da_borda=near, textos_sobrepostos=ov))
    json.dump(rows, open(os.path.join(HERE, "medidas.json"), "w"), ensure_ascii=False, indent=1)
    for r in rows:
        print(r["nome"], "heroi", r["heroi"], "% | tamanhos", r["tamanhos"], "| borda", r["perto_da_borda"], "| sobre", r["textos_sobrepostos"])


if __name__ == "__main__":
    main()


# ============================================================ v2: menor, título no topo, só azul, premium
def p02_v2(bg):
    p = P("V2_P02_gangorra", False, bg)
    p.grp = "título"; p.title("CFDs trade on ", "margin")
    fx, by, bx0, bx1 = 960, 640, 560, 1360
    p.grp = "apoio"; p.shadow((fx - 220, by + 120, fx + 220, by + 146), 20, 18, 0, 70)
    p.poly([(fx, by), (fx - 66, by + 124), (fx + 66, by + 124)], fill=(70, 126, 250))
    p.poly([(fx, by), (fx + 66, by + 124), (fx + 12, by + 124)], fill=(40, 88, 214))
    p.grp = "viga"; p.line([(bx0, by), (bx1, by)], (24, 73, 194), 16); p.line([(bx0, by - 4), (bx1, by - 4)], (110, 160, 255), 3)
    p.dot(fx, by, 9, WHITE)
    p.grp = "pilha"
    for i in range(6):
        p.coin(bx1 - 80, by - 40 - i * 30, 62, 20)
    p.grp = "moeda margin"; p.coin(bx0 + 80, by - 40, 62, 20)
    p.grp = "margin"; p.chip(bx0 + 80, by + 64, "Margin", BLUE, 30)
    p.grp = "full position value"; p.card((bx1 - 245, by + 40, bx1 + 85, by + 108), 18, shadow=(26, 6, 45)); p.text(bx1 - 80, by + 74, "Full position value", 30, INK, 700)
    p.grp = "free capital"; p.card((290, 370, 656, 478), 22, shadow=(26, 6, 45)); p.icone(348, 424, 64, "carteira"); p.text(400, 406, "Free capital", 30, INK, 800, "lm"); p.text(400, 444, "to use elsewhere", 28, (84, 96, 126), 600, "lm")
    p.grp = "capital saindo"; p.dash((bx1 - 140, 425), (665, 425), BLUE, 3); p.coin(900, 418, 30, 10, (150, 188, 255), (110, 150, 235)); p.coin(1040, 418, 30, 10, (180, 206, 255), (135, 170, 240))
    p.set_hero((300, 380, 1410, 770)); return p


def p05b_v2(bg):
    p = P("V2_P05B_sem_entrega", False, bg)
    p.grp = "título"; p.title("No practical ", "complications", " of ownership")
    cx, cy, r = 960, 610, 250
    p.grp = "globo"; p.globe(cx, cy, r)
    dots = [((880, 520), GREEN), ((1040, 470), ORANGE), ((950, 620), RED), ((1080, 650), (146, 96, 230)), ((860, 700), (12, 170, 190))]
    p.grp = "mercados"
    for (x, y), c in dots:
        p.dot(x, y, 13, c, WHITE)
    for x, name, fn in ((470, "Delivery", p.box3d), (1270, "Storage", p.warehouse)):
        p.grp = name.lower()
        p.card((x, 470, x + 180, 700), 22, shadow=(26, 6, 45))
        p.icone(x + 90, 560, 96, "caixa" if name == "Delivery" else "armazem")
        p.grp = name.lower() + " · risco"; p.line([(x + 58, 592), (x + 122, 528)], RED, 5)
        p.grp = name.lower(); p.text(x + 90, 660, name, 30, INK, 800)
    p.grp = "ligações"; p.dash((880, 520), (652, 560), RED, 2); p.dash((1080, 650), (1268, 600), RED, 2)
    p.grp = "one account"; p.chip(960, 320, "One account", BLUE, 28)
    p.set_hero((470, 320, 1450, 860)); return p


def p07_v2(bg):
    p = P("V2_P07_fracao", False, bg)
    p.grp = "título"; p.title("Calculated on the ", "full size")
    cx, cy, r = 960, 600, 240
    p.grp = "pizza"; p.shadow((cx - r, cy - r, cx + r, cy + r), r, 26, 18, 60)
    p.elipse((cx - r, cy - r, cx + r, cy + r), fill=(206, 220, 252))
    p.elipse((cx - r + 5, cy - r + 5, cx + r - 5, cy + r - 5), outline=(130, 165, 245), w=3)
    a0, a1, off = -90, -30, 22
    bis = math.radians((a0 + a1) / 2); dx, dy = off * math.cos(bis), off * math.sin(bis)
    p.grp = "fatia margin"; p.fatia((cx - r + dx, cy - r + dy, cx + r + dx, cy + r + dy), a0, a1, BLUE)
    p.chip(cx + dx + (r + 95) * math.cos(bis), cy + dy + (r + 60) * math.sin(bis), "Margin", BLUE, 28)
    p.grp = "rótulo posição"; p.text(cx, cy + r + 52, "Full position value", 32, DEEP, 700)
    p.set_hero((cx - r, cy - r - 60, cx + r + 160, cy + r + 70)); return p


def p08_v2(bg):
    p = P("V2_P08_ampliado", False, bg)
    p.grp = "título"; p.title("Comparatively ", "large")
    base = 600
    p.grp = "divisória"; p.line([(960, 360), (960, 840)], (205, 217, 244), 2)
    for x0, name, col, up in ((560, "In your favour", GREEN, True), (1060, "Against you", RED, False)):
        p.grp = name.lower()
        p.text(x0 + 150, 372, name, 32, col, 700)
        p.line([(x0, base), (x0 + 300, base)], (150, 165, 205), 2)
        s = -1 if up else 1
        mx, rx = x0 + 40, x0 + 260
        p.grad((mx - 9, min(base, base + s * 46), mx + 9, max(base, base + s * 46)), (96, 148, 255), (47, 107, 255), 3)
        tall = 200
        top, bot = (base - tall, base) if up else (base, base + tall)
        c2 = (60, 200, 132) if up else (240, 100, 112)
        p.grad((rx - 9, top, rx + 9, bot), c2, col, 3)
        p.dash((mx + 16, base + s * 46), (rx - 16, base + s * tall), (150, 165, 205), 2, 10)
        ly = base + 40 if up else base - 34
        p.text(mx, ly, "Market move", 30, MUTED, 600); p.text(rx, ly, "Your result", 30, col, 700)
    p.set_hero((560, 360, 1360, 840)); return p


def p12_v2(bg):
    p = P("V2_P12_custos", True, bg)
    p.grp = "título"; p.title("", "Costs", " to factor in")
    x0, x1, y = 480, 1440, 480
    p.grp = "conta"; p.text(x0, y - 50, "Your account", 32, (190, 205, 235), 600, "lm")
    p.line([(x0, y), (x1, y)], (40, 64, 110), 16)
    p.line([(x0, y), (x1 - 180, y)], (60, 205, 135), 16)
    CS = [("Spread", (110, 165, 255), "spread", "usually"), ("Commission", (236, 168, 54), "moeda", "sometimes"), ("Overnight funding", (170, 140, 255), "lua", "often")]
    segs = [(x1 - 180, x1 - 122), (x1 - 116, x1 - 64), (x1 - 58, x1)]
    CW, GAP, CY0, CY1 = 400, 30, 622, 738
    cx0 = 960 - (3 * CW + 2 * GAP) / 2
    for i, (n, col, ico, sub) in enumerate(CS):
        p.grp = n.lower()
        a, b = segs[i]
        p.line([(a, y), (b, y)], col, 16)
        kx = cx0 + i * (CW + GAP); mid = kx + CW / 2; m = (a + b) / 2
        p.curva((m, y + 10), (m, y + 90), (mid, CY0 - 90), (mid, CY0 - 2), col, 2.5)
        p.card((kx, CY0, kx + CW, CY1), 22, navy=False, shadow=(26, 6, 70))
        p.dot(mid, CY0, 6, col, (255, 255, 255))
        p.icone(kx + 26 + 34, (CY0 + CY1) / 2, 68, ico, col)
        p.text(kx + 112, 662, n, 28, INK, 800, "lm")
        p.text(kx + 112, 700, sub, 26, (84, 96, 126), 600, "lm")
    p.set_hero((cx0, 470, cx0 + 3 * CW + 2 * GAP, CY1)); return p


PANELS_V2 = [p02_v2, p05b_v2, p07_v2, p08_v2, p12_v2]
