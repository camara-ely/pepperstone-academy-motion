#!/usr/bin/env python3
"""M2V9 · Cash vs forward contracts · telas em Python (uma por estado da fala).
Sistema único: AZUL = cash CFD · LILÁS = forward CFD · moeda DOURADA = custo. Importa taste.py e full.py (não editar lá).
Uso: python3 screens.py [ids]. Saída: <id>.png + <id>.layout.json + telas.json + FOLHA.jpg."""
import os, sys, math, json
OUT = os.path.dirname(os.path.abspath(__file__))
KIT = OUT                                              # finds the kit at any depth
while not os.path.exists(os.path.join(KIT, "panels", "taste.py")): KIT = os.path.dirname(KIT)
sys.path.insert(0, os.path.join(KIT, "panels"))
sys.dont_write_bytecode = True
import taste as T
import full as F
from taste import BLUE, BLUE_N, DEEP, GREEN, RED, INK, MUTED, WHITE, S, xy, font, objeto
from PIL import Image, ImageDraw, ImageFont
T.OUT = OUT
SUB = (84, 96, 126); GLINE = (150, 165, 205); VIO = (124, 92, 232); VIO_D = (84, 56, 182); GOLD_D = (170, 108, 18)
SELL = (224, 53, 59); BUY = (22, 160, 90)
TELAS = []


class P9(T.P):
    @objeto
    def cifrao(self, x, y, r, apagada=False):
        """Moeda dourada em pé, com espessura, aro e cifrão (o custo)."""
        lay = self.layer(); d = ImageDraw.Draw(lay); k = r * 0.16
        d.ellipse(xy(x - r + k, y - r, x + r + k, y + r), fill=GOLD_D + (255,))
        d.ellipse(xy(x - r, y - r, x + r, y + r), fill=(246, 192, 72, 255))
        d.ellipse(xy(x - r * .78, y - r * .78, x + r * .78, y + r * .78), fill=(250, 206, 104, 255), outline=(255, 232, 160, 255), width=int(max(2, r * .06) * S))
        d.text(xy(x, y), "$", font=font(r * 1.1, 800), fill=GOLD_D + (255,), anchor="mm")
        if apagada:
            lay.putalpha(lay.getchannel("A").point(lambda v: int(v * .32)))
        self.put(lay)

    @objeto
    def lua9(self, x, y, r):
        lay = self.layer(); ImageDraw.Draw(lay).ellipse(xy(x - r, y - r, x + r, y + r), fill=(38, 72, 168, 255))
        m = Image.new("L", lay.size, 0); ImageDraw.Draw(m).ellipse(xy(x - r * .42, y - r * 1.2, x + r * 1.5, y + r * .72), fill=255)
        lay = Image.composite(self.layer(), lay, m); self.put(lay)

    @objeto
    def etiqueta(self, x0, y0, x1, y1, col, dark):
        """Etiqueta de preço (tag) com furo e volume."""
        self.shadow((x0 + 60, y0, x1, y1), 34, 26, 18, 80)
        lay = self.layer(); d = ImageDraw.Draw(lay); my = (y0 + y1) / 2; c = (y1 - y0) * .5
        base = Image.new("RGBA", lay.size, (0, 0, 0, 0)); m = Image.new("L", lay.size, 0); md = ImageDraw.Draw(m)
        md.polygon([v for q in ((x0, my), (x0 + c * .9, y0), (x1, y0), (x1, y1), (x0 + c * .9, y1)) for v in xy(*q)], fill=255)
        bl = c * .16 * S; from_ = T.ImageFilter.GaussianBlur(bl)
        bx = (int((x0 - c) * S), int((y0 - c) * S), int((x1 + c) * S), int((y1 + c) * S)); mm = m.crop(bx).filter(from_).point(lambda v: max(0, min(255, int((v - 127) * 40 + 127)))); m.paste(mm, bx[:2])
        h = c * .15; md.ellipse(xy(x0 + c * .72 - h, my - h, x0 + c * .72 + h, my + h), fill=0)
        g = Image.new("RGBA", (1, lay.size[1]))
        for i in range(lay.size[1]):
            t = min(1, max(0, (i / S - y0) / (y1 - y0))); g.putpixel((0, i), tuple(int(col[k] * (1 - t) + dark[k] * t) for k in range(3)) + (255,))
        base = g.resize(lay.size); base.putalpha(m); self.put(base)


def tela(id_, t_vo, t_novo, frase, titulo, navy=False):
    def deco(fn):
        TELAS.append(dict(id=id_, t_vo=t_vo, t_novo=t_novo, frase=frase, titulo=titulo, navy=navy, fn=fn)); return fn
    return deco


def reg(id_, t_vo, t_novo, frase, titulo, fn, *a, navy=False):
    def f(bg):
        p = P9(id_, navy, bg); p.grp = "título"; p.title(*titulo); fn(p, *a); return p
    TELAS.append(dict(id=id_, t_vo=t_vo, t_novo=t_novo, frase=frase, titulo=titulo, navy=navy, fn=f))


def calendario(p, box, col, escuro, anel=None, alfa_de=None, n=35):
    """Página de calendário: faixa colorida, argolas e quadradinhos (sem número). anel = índice do dia marcado."""
    x0, y0, x1, y1 = box; w = x1 - x0; hd = (y1 - y0) * .2
    p.card(box, 28, navy=False, shadow=(28, 10, 60))
    p.grad((x0, y0, x1, y0 + hd + 40), col, escuro, 28); p.grad((x0, y0 + hd, x1, y0 + hd + 42), (255, 255, 255), (253, 254, 255), 0)
    for fx in (.24, .76):
        p.grad((x0 + w * fx - 9, y0 - 22, x0 + w * fx + 9, y0 + 30), (235, 240, 252), (190, 202, 230), 9)
    gx0, gy0 = x0 + w * .085, y0 + hd + (y1 - y0) * .06; cw = w * .83 / 7; ch = (y1 - gy0 - (y1 - y0) * .06) / 5; s = min(cw, ch) * .52
    out = None
    for i in range(n):
        cx = gx0 + cw * (i % 7 + .5); cy = gy0 + ch * (i // 7 + .5)
        if anel == i:
            out = (cx, cy, s)
        c = col if anel == i else ((206, 217, 243) if (anel is None or i < anel) else (231, 236, 248))
        p.grad((cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2), c, c, s * .28)
    if out:
        cx, cy, s = out; r = s * .95; p.elipse((cx - r, cy - r, cx + r, cy + r), None, RED, 5)
    return out


def larg(p, s, forte):                                  # largura real do texto no kit (40 Bold ou 30 SemiBold)
    return p.d().textlength(s, font=font(40 if forte else 30, 700 if forte else 600)) / S


def anel_i(p, x, y, r, aceso):
    p.dot(x, y, r, BLUE if aceso else (214, 224, 246)); p.text(x, y, "i", r * 1.2, (255, 255, 255) if aceso else SUB, 700)


def seta(p, x, y, col, s=16, ang=0):
    a = math.radians(ang); R = lambda dx, dy: (x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a))
    p.line([R(-s, -s * .8), R(0, 0), R(-s, s * .8)], col, 5)


# ============ A / F · do mesmo mercado saem duas pistas (navy)
def peca_mercado(p, cx, cy, L, sombra):
    """'Same market': quadrado de cantos arredondados concêntrico ao do ícone (raio de fora = raio de dentro + margem)."""
    s = round(L * .745); m = (L - s) / 2; p.grp = "mercado"
    p.card((cx - L / 2, cy - L / 2, cx + L / 2, cy + L / 2), round(.22 * s + m, 1), navy=False, shadow=sombra); p.icone(cx, cy, s, "grafico")


def mercado(p, y=580):
    peca_mercado(p, 420, y, 220, (28, 8, 120))
    p.text(420, y + 152, "Same market", 30, WHITE, 600)


def pa(p, custo):
    mercado(p)
    for y, nome, col in ((440, "Cash CFD", BLUE_N), (720, "Forward CFD", (176, 152, 255))):
        g = nome.lower(); c = nome[0] == "C"
        p.grp = g; p.curva((530, 580), (690, 580), (680, y), (850, y), col, 5)
        p.grp = g + " · cartão"; p.card((850, y - 100, 1600, y + 100), 28, navy=False, shadow=(26, 8, 110))
        p.grp = g + " · etiqueta"; tw = larg(p, "Forward CFD", True); W_ = 160 + 40 + tw + (60 + 99 if custo else 0); ax = 1225 - W_ / 2
        p.etiqueta(ax, y - 44, ax + 160, y + 44, BLUE if c else VIO, DEEP if c else VIO_D)
        p.grp = g + " · nome"; p.text(ax + 200, y, nome, 52, INK, 700, "lm")
        if custo:
            p.grp = g + " · custo"; p.cifrao(ax + W_ - 53, y, 46)
    p.set_hero((310, 340, 1600, 820))


def pf(p, e):
    if e < 0:   # o nó chega no centro; na F1b desliza para a esquerda e encolhe
        peca_mercado(p, 960, 550, 400, (34, 10, 120))
        p.text(960, 820, "Same market", 52, WHITE, 700); p.set_hero((760, 350, 1160, 850)); return
    mercado(p)
    for y, nome, col in ((450, "Cash CFD", BLUE_N), (710, "Forward CFD", (176, 152, 255))):
        p.grp = nome.lower(); p.curva((530, 580), (640, 580), (620, y), (740, y), col, 5)
        p.line([(738, y), (1570, y)], col, 5); seta(p, 1574, y, col, 18)
        p.grp = nome.lower() + " · chip"; p.chip(850, y - 96, nome, BLUE if nome[0] == "C" else VIO, 28)
        if nome[0] == "C" and e >= 1:
            for i, x in enumerate((790, 1010, 1230, 1450)):
                p.grp = "custo cash %d" % (i + 1); p.cifrao(x, y, 34)
            p.grp = "legenda cash"; p.text(740, y + 78, "Costs over time (funding)", 30, WHITE, 600, "lm")
        if nome[0] == "F" and e >= 2:
            p.grp = "custo forward"; p.cifrao(790, y, 50); p.grp = "legenda forward"; p.text(740, y + 92, "Costs upfront (spread)", 30, WHITE, 600, "lm")
    p.set_hero((310, 350, 1590, 820))


reg("A1", 17.38, 18.92, "What's different is how they're priced,", ("How they're ", "priced"), pa, False, navy=True)
reg("A2", 19.46, 21.04, "and how costs show up over time.", ("How ", "costs", " show up over time"), pa, True, navy=True)

# ============ B · a linha do cash e as noites (claro). Um path só: y(u), u em dias; a janela abre de G1 para G2.
import random
def _linha():
    g = random.Random(21); out = []; n = 92; lento = 0
    for i in range(n + 1):
        u = 5.75 * i / n; lento = lento * .86 + g.uniform(-15, 15)
        out.append((u, 625 - 92 * math.sqrt(u) + (0 if i == 0 else lento + g.uniform(-11, 11))))
    return out
_r = _linha()
def yu(u):
    for a, b in zip(_r, _r[1:]):
        if a[0] <= u <= b[0]:
            return a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0])
    return _r[-1][1]


def pb(p, u, lar, fech=0, agora=False, aberto=False, sem_fim=False, moedas=0, dia=False):
    X = lambda v: 410 + v * lar; box = (360, 290, 1560, 740)
    p.grp = "gráfico"; p.card(box, 28, navy=False, shadow=(28, 8, 50))
    p.line([(400, 690), (1520, 690)], (214, 222, 242), 3)
    for i in range(fech):
        x = X(i + 1); p.grp = "fechamento %d" % (i + 1); p.dash((x, 690), (x, 352), (90, 112, 176), 3, 12); p.lua9(x, 326, 16)
        if fech == 1:
            p.text(x + 34, 326, "Market close", 28, SUB, 600, "lm")
    pts = [(X(a), b) for a, b in _r if a < u] + [(X(u), yu(u))]
    p.grp = "linha"; p.poly(pts + [(pts[-1][0], 690), (410, 690)], fill=(90, 140, 255), a=26); p.line(pts, BLUE, 5)
    p.dot(410, pts[0][1], 10, (255, 255, 255), BLUE); tx, ty = pts[-1]; p.dot(tx, ty, 11, BLUE, (255, 255, 255))
    if sem_fim:
        p.grp = "sem fim"; p.dash((tx + 24, ty), (1488, ty), BLUE, 4, 14); seta(p, 1506, ty, BLUE, 16)
    if agora:
        p.grp = "agora"; p.chip(tx, ty - 66, "Right now", BLUE, 28)
    if aberto:
        p.grp = "aberto"; p.chip(470, pts[0][1] + 54, "Open", BLUE, 26)
    for i in range(moedas):
        x = X(i + 1); p.grp = "custo %d" % (i + 1); p.dash((x, 748), (x, 812), (214, 160, 50), 3, 8); p.cifrao(x, 856, 36)
    if moedas:
        p.grp = "funding"; p.text(400, 856, "Funding", 30, SUB, 600, "lm") if lar > 300 or True else None
    if dia:
        p.grp = "um dia ao outro"; x = X(1); pass
        p.text(x - 138, 856, "One day", 28, SUB, 600); p.text(x + 138, 856, "The next", 28, SUB, 600)
    p.set_hero((360, 290, 1560, 740))


G1, G2 = 660, 196
tB = ("A cash CFD tracks the ", "current market price")
reg("B1a", 21.4, 23.33, "A cash CFD tracks the current market price", tB, pb, .5, G1)
reg("B1b", 24.9, 26.54, "where the market is trading right now.", tB, pb, .8, G1, 0, True)
reg("B2a", 26.98, 28.50, "There's no expiry date", ("There's no ", "expiry date"), pb, .88, G1, 0, False, False, True)
reg("B2b", 28.56, 30.08, "the position stays open until you close it.", ("It stays open until you ", "close it"), pb, .95, G1, 0, False, True, True)
reg("B3", 31.04, 32.54, "If you hold a cash CFD overnight,", ("Hold a cash CFD ", "overnight"), pb, 1.2, G1, 1, False, True)
reg("B4a", 33.2, 34.79, "a funding adjustment applies.", ("A ", "funding adjustment", " applies"), pb, 1.4, G1, 1, False, True, False, 1)
reg("B4b", 35.06, 36.54, "That's the cost of keeping the position open from one day to the next.", ("The ", "cost", " of keeping the position open"), pb, 1.55, G1, 1, False, True, False, 1, True)
reg("B5a", 38.96, 40.46, "Hold the position longer,", ("Hold the position ", "longer"), pb, 3.3, G2, 3, False, True, False, 3)
reg("B5b", 40.4, 41.96, "and those daily funding costs can start to add up.", ("Daily funding costs can ", "add up"), pb, 5.6, G2, 5, False, True, False, 5)


# ============ C · o forward: contrato -> calendário -> preço (claro)
def pc1(p, e):
    for y, on, col, dk, ic, nome, eq in ((430, True, BLUE, DEEP, "grafico", "Cash CFDs", "Current market price"), (660, e >= 1, VIO, VIO_D, "certificado", "Forward CFDs", "Futures contract price")):
        p.grp = nome.lower(); p.icone(470, y, 130, ic); p.text(572, y, nome, 52, INK, 700, "lm")
        if on:
            p.grp = nome.lower() + " · igual"; p.line([(900, y - 9), (946, y - 9)], GLINE, 5); p.line([(900, y + 9), (946, y + 9)], GLINE, 5)
            p.grp = nome.lower() + " · preço"; p.card((1000, y - 62, 1520, y + 62), 24, navy=False, shadow=(26, 8, 45)); p.grad((1000, y - 34, 1008, y + 34), col, dk, 4)
            p.text(1264, y, eq, 30, INK, 600)
        else:
            p.grp = nome.lower() + " · vaga"; p.contorno((1000, y - 62, 1520, y + 62), 24, (196, 206, 232), 3)
            p.text(1260, y, "?", 52, GLINE, 700)
    p.grp = "divisão"; p.line([(400, 545), (1520, 545)], (216, 224, 243), 2)
    p.set_hero((400, 360, 1520, 735))


DOC = (580, 300, 1340, 830)
def pc2(p, e):
    x0, y0, x1, y1 = DOC
    p.grp = "calendário"; p.card(DOC, 28, navy=False, shadow=(28, 10, 60))
    p.grad((x0, y0, x1, y0 + 146), VIO, VIO_D, 28); p.grad((x0, y0 + 106, x1, y0 + 148), (255, 255, 255), (253, 254, 255), 0)
    p.grp = "contrato"; p.text(x0 + 44, y0 + 54, "Futures contract", 52, (255, 255, 255), 700, "lm")
    p.grp = "market price"; p.icone(x0 + 100, y0 + 218, 96, "grafico"); p.text(x0 + 180, y0 + 218, "Market price", 30, INK, 600, "lm"); p.text(x1 - 48, y0 + 218, "agreed", 30, VIO, 600, "rm")
    p.line([(x0 + 48, y0 + 318), (x1 - 48, y0 + 318)], (222, 229, 245), 2)
    p.grp = "set date"
    if e:
        mini_cal(p, x0 + 100, y0 + 418, 96); p.text(x0 + 180, y0 + 418, "Set date", 30, INK, 600, "lm"); p.text(x1 - 48, y0 + 418, "in the future", 30, VIO, 600, "rm")
    else:
        for y, w in ((y0 + 396, 420), (y0 + 440, 300)):
            p.grad((x0 + 48, y - 9, x0 + 48 + w, y + 9), (226, 232, 246), (226, 232, 246), 9)
    p.set_hero(DOC)


def mini_cal(p, x, y, s):
    p.icone(x, y, s, "vazio"); k = s / 100
    p.grad((x - 28 * k, y - 26 * k, x + 28 * k, y + 28 * k), (255, 255, 255), (255, 255, 255), 8 * k); p.contorno((x - 28 * k, y - 26 * k, x + 28 * k, y + 28 * k), 8 * k, BLUE, 3.2 * k)
    p.grad((x - 28 * k, y - 26 * k, x + 28 * k, y - 10 * k), BLUE, BLUE, 6 * k)
    for i in range(6):
        c = RED if i == 4 else (150, 180, 245); cx = x + (-16 + 16 * (i % 3)) * k; cy = y + (1 + 15 * (i // 3)) * k; p.grad((cx - 5 * k, cy - 5 * k, cx + 5 * k, cy + 5 * k), c, c, 2 * k)


def pc3(p, e):
    p.grp = "calendário"; o = calendario(p, DOC, VIO, VIO_D, 25 if e else None)
    if e:
        cx, cy, s = o; p.grp = "expiry"; p.line([(cx + s, cy), (1420, cy)], RED, 3); p.chip(1500, cy, "Expiry date", RED, 28)
    p.set_hero(DOC)


def pc4(p, e):
    p.grp = "calendário"; calendario(p, (350, 350, 950, 790), VIO, VIO_D, 25)
    p.grp = "lua"; p.lua9(1290, 490, 118)
    if e:
        p.grp = "sem funding"; p.cifrao(1400, 560, 58, True); p.line([(1346, 614), (1454, 506)], RED, 9)
        p.grp = "legenda"; p.text(1290, 716, "No overnight funding", 52, INK, 700)
    p.set_hero((350, 350, 1480, 790) if False else (350, 350, 950 + 530, 750))


def pc5(p, e):
    p.grp = "preço forward"; x0 = 800 if not e else 600; x1 = x0 + 780; y0, y1 = 420, 720
    p.etiqueta(x0, y0, x1, y1, VIO, VIO_D); p.text(x0 + (313 if not e else 200), 570, "Forward price", 52, (255, 255, 255), 700, "lm")
    if not e:
        p.grp = "custo"; p.cifrao(440, 540, 86); p.text(440, 690, "Cost of holding", 30, SUB, 600); p.dash((556, 570), (770, 570), (214, 160, 50), 4, 14); seta(p, 782, 570, (214, 160, 50), 16)
        p.set_hero((340, 420, 1580, 720))
    else:
        p.grp = "custo"; p.cifrao(x0 + 611, 570, 86); p.set_hero((x0, y0 - 60, x1, y1 + 90))


def pc6(p, e):
    p.grp = "calendário"; a = calendario(p, (380, 380, 860, 740), VIO, VIO_D, 25)
    p.grp = "calendário seguinte"; calendario(p, (1060, 380, 1540, 740), (164, 140, 244), VIO, None)
    p.grp = "rollover"; p.curva((a[0] + 34, a[1]), (930, a[1]), (960, 560), (1032, 560), RED if False else VIO, 5); seta(p, 1040, 560, VIO, 18)
    if e:
        p.grp = "charge"; p.chip(800, 838, "Rollover charge", RED, 28); p.grp = "credit"; p.chip(1120, 838, "Rollover credit", GREEN, 28); p.grp = "ou"; p.text(962, 838, "or", 28, SUB, 600)
    p.set_hero((380, 360, 1540, 740))


_c = T.series(420, 1500, 640, 520, 34, 34, 29)
def _fw(x, y):
    u = (x - 420) / 1080; return y - 118 * math.cos(math.pi * min(1, max(0, (u - .18) / .68))) if u > 0 else y - 118
_f = [(x, _fw(x, y) + 9 * math.sin(i * 1.3)) for i, (x, y) in enumerate(_c)]
def pc7(p, e):
    n = {0: 12, 1: 18, 2: 34}[e]; A, B = _c[:n], _f[:n]
    p.grp = "eixo"; p.line([(400, 790), (1520, 790)], (206, 215, 238), 3)
    p.grp = "diferença"; p.poly(A + B[::-1], fill=(140, 130, 245), a=34)
    p.grp = "cash price"; p.line(A, BLUE, 5); p.dot(*A[-1], 11, BLUE, (255, 255, 255)); p.text(420, 716, "Cash price", 30, BLUE, 600, "lm")
    p.grp = "forward price"; p.line(B, VIO, 5); p.dot(*B[-1], 11, VIO, (255, 255, 255)); p.text(420, 440, "Forward price", 30, VIO, 600, "lm")
    if e >= 1:
        p.grp = "higher"; p.chip(800, 372, "Higher", VIO, 28)
    if e >= 2:
        p.grp = "lower"; p.chip(1290, 738, "Lower", VIO, 28)
    p.set_hero((400, 340, 1520, 790))


reg("C1a", 47.38, 49.25, "The key difference is that forward CFDs", ("The ", "key difference"), pc1, 0)
reg("C1b", 49.6, 51.50, "don't track the current cash price.", ("Forward CFDs don't track the ", "cash price"), pc1, 1)
reg("C2a", 52.76, 54.21, "They're based on an underlying futures contract, a market price agreed", ("Based on a ", "futures contract"), pc2, 0)
reg("C2b", 56.3, 58.08, "for a set date in the future.", ("A price agreed for a ", "set date"), pc2, 1)
reg("C3a", 58.06, 59.83, "Because of that, forward CFDs always have", ("A fixed ", "expiry date"), pc3, 0)
reg("C3b", 61.3, 62.83, "a fixed expiry date.", ("A fixed ", "expiry date"), pc3, 1)
reg("C4a", 62.92, 64.33, "With forward CFDs,", ("No overnight ", "funding charge"), pc4, 0)
reg("C4b", 64.64, 65.96, "there's no overnight funding charge.", ("No overnight ", "funding charge"), pc4, 1)
reg("C5a", 66.56, 68.00, "Instead, the cost of holding the position", ("The ", "cost", " of holding the position"), pc5, 0)
reg("C5b", 69.1, 70.42, "is reflected in the price itself.", ("Reflected in the ", "price itself"), pc5, 1)
reg("C6a", None, 72.33, "And if you hold the position past the expiry,", ("If you hold past the ", "expiry"), pc6, 0)
reg("C6b", None, 75.25, "a rollover charge or credit applies.", ("A ", "rollover charge or credit", " applies"), pc6, 1)
tC7 = ("The forward price will usually ", "differ")
reg("C7a", 71.2, 77.92, "That means the forward price will usually differ from the cash price –", tC7, pc7, 0)
reg("C7b", 74.85, 81.71, "sometimes higher,", tC7, pc7, 1)
reg("C7c", 75.97, 82.79, "sometimes lower.", tC7, pc7, 2)


# ============ D · a boleta: o vão entre Sell e Buy é o spread (claro)
def boleta(p, cx, y0, w, h, gap, nome, col=None, spread=True, bh=None, apag=False):
    x0, x1 = cx - w / 2, cx + w / 2; topo = 96 if nome else 0; g = p.grp = (nome or "Cash CFD").lower()
    p.card((x0, y0, x1, y0 + h), 28, navy=False, shadow=(28, 10, 55))
    if nome:
        hx = cx - (28 + larg(p, nome, w > 620)) / 2; p.grad((hx, y0 + 36, hx + 8, y0 + 76), col, col, 4); p.text(hx + 28, y0 + 56, nome, 52 if w > 620 else 30, INK, 700, "lm")
    by0 = y0 + topo + (40 if not nome else 16); by1 = y0 + h - (110 if spread else 40); bw = {900: 360, 560: 166, 420: 126}.get(w, (w - 88 - gap) / 2)
    for nm, a, c in (("Sell", cx - gap / 2 - bw, SELL), ("Buy", cx + gap / 2, BUY)):
        p.grp = g + " · " + nm.lower(); p.grad((a, by0, a + bw, by1), c, tuple(int(v * .86) for v in c), 20); p.text(a + bw / 2, (by0 + by1) / 2, nm, 52 if w > 620 else 30, (255, 255, 255), 700)
    if spread:
        p.grp = g + " · spread"; yy = by1 + 24; L, R_ = cx - gap / 2, cx + gap / 2
        p.line([(L, yy - 10), (L, yy + 10)], BLUE, 4); p.line([(R_, yy - 10), (R_, yy + 10)], BLUE, 4); p.line([(L, yy), (R_, yy)], BLUE, 4)
        p.text(cx, yy + 42, "Spread", 28, BLUE, 600)


def pd1(p, e):
    boleta(p, 960, 370, 900, 380, 90, None, spread=bool(e)); p.set_hero((510, 370, 1410, 750))


def pd2(p, e):
    boleta(p, 960, 310, 900, 440, 34, "Cash CFD", BLUE)
    if e:
        p.grp = "funding"; p.cifrao(800, 850, 36); p.text(856, 850, "Daily funding applies", 30, INK, 600, "lm")
    p.set_hero((510, 310, 1410, 750))


def pd3(p, e):
    boleta(p, 620, 330, 560, 380, 24, "Cash CFD", BLUE); boleta(p, 1300, 330, 560, 380, 150, "Forward CFD", VIO)
    p.grp = "funding"; p.cifrao(522, 808, 34); p.text(576, 808, "Daily funding", 30, INK, 600, "lm")
    if e:
        p.grp = "sem funding"; p.cifrao(1182, 808, 34, True); p.line([(1148, 842), (1216, 774)], RED, 7); p.text(1236, 808, "No daily funding", 30, INK, 600, "lm")
    p.set_hero((340, 330, 1580, 710))


def pd4(p, e):
    boleta(p, 700, 310, 420, 250, 20, "Cash CFD", BLUE, False); boleta(p, 1220, 310, 420, 250, 90, "Forward CFD", VIO, False)
    y = 730; p.grp = "tempo"; p.line([(460, y), (1460, y)], (206, 216, 240), 12)
    hx = 640 if not e else 1280
    p.line([(460, y), (hx, y)], BLUE, 12)
    for x in range(460, 1461, 100):
        p.line([(x, y + 26), (x, y + 40)], GLINE, 3)
    p.grp = "cursor"; p.shadow((hx - 34, y - 34, hx + 34, y + 34), 34, 14, 8, 70); p.dot(hx, y, 34, (255, 255, 255), BLUE); p.dot(hx, y, 11, BLUE)
    p.grp = "legenda"; p.text(960, y + 92, "How long you plan to hold the position", 30, SUB, 600)
    p.set_hero((460, 310, 1460, 850))


def pd5(p, e):
    for cx, nome, col, dk in ((690, "Cash CFD", BLUE, DEEP), (1230, "Forward CFD", VIO, VIO_D)):
        p.grp = nome.lower(); p.card((cx - 230, 330, cx + 230, 780), 28, navy=False, shadow=(28, 10, 55))
        p.grp = nome.lower() + " · marca"; p.grad((cx - 34, 372, cx + 34, 380), col, dk, 4); p.grp = nome.lower(); p.text(cx, 430, nome, 52, INK, 700)
        if not e:
            p.grp = nome.lower() + " · preço"; p.etiqueta(cx - 150, 530, cx + 150, 680, col, dk)
        elif nome[0] == "C":
            for i in range(3):
                p.grp = "custo %d" % (i + 1); p.cifrao(cx - 112 + i * 112, 570, 42)
            p.grp = "legenda cash"; p.text(cx, 712, "Daily funding", 30, SUB, 600)
        else:
            p.grp = "forward · preço"; p.etiqueta(cx - 130, 510, cx + 130, 640, col, dk); p.cifrao(cx + 64, 575, 40); p.grp = "legenda forward"; p.text(cx, 712, "In the price", 30, SUB, 600)
    p.set_hero((460, 330, 1460, 780))


tD = ("The ", "spread", " will be different")
reg("D1a", 77.46, 84.21, "And because these contracts are priced differently,", ("Priced ", "differently"), pd1, 0)
reg("D1b", 80.2, 87.00, "the spread will be different to a cash CFD.", tD, pd1, 1)
reg("D2a", None, 89.75, "Cash CFDs often have tighter spreads,", ("Cash CFDs often have ", "tighter spreads"), pd2, 0)
reg("D2b", None, 92.54, "but daily funding applies.", ("But ", "daily funding", " applies"), pd2, 1)
reg("D3a", None, 94.29, "Forward CFDs often have wider spreads,", ("Forward CFDs often have ", "wider spreads"), pd3, 0)
reg("D3b", None, 96.96, "but no daily funding.", ("But no ", "daily funding"), pd3, 1)
tD4 = ("Which one fits can depend on ", "how long")
reg("D4a", None, 98.58, "Which one fits can depend on", ("Which one ", "fits?"), pd4, 0)
reg("D4b", None, 100.50, "how long you plan to hold the position.", ("It can depend on ", "how long", " you hold"), pd4, 1)
reg("D5a", 95.66, 103.00, "Neither contract is “better”.", ("Neither contract is ", "“better”"), pd5, 0)
reg("D5b", 97.56, 105.00, "They just handle costs in different ways.", ("They handle costs in ", "different ways"), pd5, 1)


# ============ E · o que muda e onde conferir (claro)
E_IT = ("Expiry dates", "Pricing", "Availability")
def glifo(p, i, x, y, s):
    if i == 0: mini_cal(p, x, y, s)
    elif i == 1: p.icone(x, y, s, "vazio"); p.cifrao(x, y, s * .3)
    else:
        p.icone(x, y, s, "certificado"); F.check(p, x + s * .4, y + s * .4, s * .15)


def pe1(p, n):
    for i in range(3):                                  # as três vagas já estão na tela; cada ícone pousa na sua palavra
        p.grp = "vaga %d" % (i + 1); p.icone(560 + 400 * i, 560, 220, "vazio")
    for i, nm in enumerate(E_IT):
        x = 560 + 400 * i; p.grp = nm.lower()
        if i < n:
            glifo(p, i, x, 560, 220); p.text(x, 740, nm, 52, INK, 700)
    p.set_hero((450, 440, 1470, 820))


def pe2(p, e):
    x0, y0, x1, y1 = (500, 300, 1420, 820) if not e else (320, 300, 940, 820)
    p.grp = "plataforma"; p.card((x0, y0, x1, y1), 28, navy=False, shadow=(28, 10, 60))
    for i in range(3):
        p.dot(x0 + 40 + 26 * i, y0 + 38, 7, (206, 216, 240))
    p.grad((x0 + 40, y0 + 84, x1 - 40, y0 + 148), (240, 244, 253), (236, 241, 252), 16); p.text(x0 + 68, y0 + 116, "Symbol…", 28, MUTED, 600, "lm")
    for i, (nm, col) in enumerate((("Cash CFD", BLUE), ("Forward CFD", VIO))):
        y = y0 + 248 + i * 150; p.grp = nm.lower(); p.icone(x0 + 92, y, 92, "grafico"); p.text(x0 + 164, y, nm, 30, INK, 600, "lm")
        p.grp = nm.lower() + " · i"; anel_i(p, x1 - 84, y, 28, bool(e) and i == 1)
        if i == 0:
            p.line([(x0 + 40, y + 75), (x1 - 40, y + 75)], (224, 231, 246), 2)
    if e:
        p.grp = "detalhes"; dx0, dx1 = 1010, 1600; p.card((dx0, y0, dx1, y1), 28, navy=False, outline=BLUE, ow=3, shadow=(28, 10, 60))
        p.line([(x1 - 52, y0 + 398), (dx0, y0 + 398)], BLUE, 3)
        p.text(dx0 + 44, y0 + 62, "Contract details", 52, INK, 700, "lm")
        for i, nm in enumerate(E_IT):
            y = y0 + 176 + i * 124; p.grp = "detalhe " + nm.lower(); glifo(p, i, dx0 + 84, y, 84); p.text(dx0 + 154, y, nm, 30, INK, 600, "lm"); F.check(p, dx1 - 60, y, 20)
    p.set_hero((x0, y0, x1, y1) if not e else (320, 360, 1600, 780))


tE = ("They vary by ", "market and provider")
reg("E1a", 100.24, 107.54, "Expiry dates,", tE, pe1, 1)
reg("E1b", 101.2, 108.67, "pricing,", tE, pe1, 2)
reg("E1c", 101.9, 109.29, "and availability vary by market and provider.", tE, pe1, 3)
reg("E2a", 104.3, 111.75, "So it's always worth checking the contract details", ("Check the ", "contract details"), pe2, 0)
reg("E2b", 106.6, 114.04, "in your platform before you trade.", ("Check the ", "contract details"), pe2, 1)
reg("F1a", 109.8, 117.21, "Here's the key takeaway.", ("The key ", "takeaway"), pf, -1, navy=True)
reg("F1b", 111.46, 118.92, "Cash and forward CFDs give you two ways to access the same market.", ("Two ways to access the ", "same market"), pf, 0, navy=True)
reg("F2", 115.54, 122.96, "Cash contracts apply funding costs over time.", ("Cash: funding costs ", "over time"), pf, 1, navy=True)
reg("F3", 118.56, 125.96, "Forward contracts build those costs into the price upfront.", ("Forward: costs in the price ", "upfront"), pf, 2, navy=True)


def folha(so=None):
    cw, ch, tx, nc = 600, 338, 112, 5; nl = -(-len(TELAS) // nc)
    im = Image.new("RGB", (nc * (cw + 16) + 16, nl * (ch + tx) + 16), (246, 248, 252)); d = ImageDraw.Draw(im)
    f1, f2 = ImageFont.truetype(T.FONT, 22), ImageFont.truetype(T.FONT, 19); f1.set_variation_by_axes([800]); f2.set_variation_by_axes([500])
    mm = lambda t: "%d:%04.1f" % (t // 60, t % 60)
    for k, t in enumerate(TELAS):
        x, y = 16 + (k % nc) * (cw + 16), 16 + (k // nc) * (ch + tx)
        im.paste(Image.open(os.path.join(OUT, t["id"] + ".png")).resize((cw, ch), Image.LANCZOS), (x, y))
        d.text((x, y + ch + 6), "%s · %s%s" % (t["id"], mm(t["t_novo"]), ""), font=f1, fill=INK)
        l, yy = "", y + ch + 36
        for w in t["frase"].split():
            if d.textlength(l + " " + w, font=f2) > cw - 6: d.text((x, yy), l, font=f2, fill=SUB); yy += 24; l = w
            else: l = (l + " " + w).strip()
        d.text((x, yy), l, font=f2, fill=SUB)
    im.save(os.path.join(OUT, "FOLHA.jpg"), quality=88)


def main(so=None):
    bg = Image.open(os.path.join(T.HERE, "bg.png")).convert("RGB"); meta = []
    for d in TELAS:
        if so and d["id"] not in so: continue
        p = d["fn"](bg); p.save(); a, b, c, e = p.hero
        meta.append(dict(id=d["id"], t_vo_atual=d["t_vo"], t_novo_estimado=d["t_novo"], frase=d["frase"], titulo="".join(d["titulo"]), navy=d["navy"], heroi=round(100 * (c - a) * (e - b) / (1600 * 922)), camadas=len(p.rec)))
        print(d["id"], meta[-1]["heroi"], "%", len(p.rec), flush=True)
    if not so: json.dump(meta, open(os.path.join(OUT, "telas.json"), "w"), ensure_ascii=False, indent=1)
    folha()


if __name__ == "__main__":
    main(sys.argv[1:] or None)
