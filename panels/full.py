#!/usr/bin/env python3
"""M2V2 · storyboard completo em telas Python (uma tela por estado da fala), no sistema aprovado das V2.
Cada tela sai em PNG 1920x1080 + <tela>.layout.json em panels/_out/."""
import math, os, json
import taste as T
from taste import P, BLUE, BLUE_N, DEEP, GREEN, RED, ORANGE, INK, MUTED, WHITE
from PIL import Image

OUTF = os.path.join(T.HERE, "_out")
os.makedirs(OUTF, exist_ok=True)
T.OUT = OUTF
SUB = (84, 96, 126)
AMB = (236, 168, 54)
GLINE = (150, 165, 205)
TELAS = []


def tela(id_, t, frase, titulo, navy=False):
    def deco(fn):
        TELAS.append(dict(id=id_, t=t, frase=frase, titulo=titulo, navy=navy, fn=fn))
        return fn
    return deco


def novo(id_, navy, bg, titulo):
    p = P(id_, navy, bg)
    p.grp = "título"; p.title(*titulo)
    return p


# ---------------- peças do sistema
def cartao(p, box, icon, nome, sub=None, acento=None):
    """Cartão horizontal (padrão Free capital): ícone à esquerda, nome forte, segunda linha leve."""
    x0, y0, x1, y1 = box
    p.card(box, 22, navy=False, shadow=(26, 6, 70 if p.navy else 45))
    s = min(68, (y1 - y0) - 36); cy = (y0 + y1) / 2
    if icon:
        p.icone(x0 + 26 + s / 2, cy, s, icon, acento); tx = x0 + 26 + s + 20
    else:
        tx = x0 + 28
    if sub:
        p.text(tx, cy - 19, nome, 30, INK, 800, "lm"); p.text(tx, cy + 20, sub, 28, SUB, 600, "lm")
    else:
        p.text(tx, cy, nome, 30, INK, 800, "lm")


def cartao_v(p, box, icon, nome, cruz=False, acento=None, apagado=False):
    """Cartão vertical (padrão Delivery/Storage): ícone em cima, nome embaixo."""
    x0, y0, x1, y1 = box; cx = (x0 + x1) / 2
    p.card(box, 22, navy=False, shadow=(26, 6, 70 if p.navy else 45))
    s = min(x1 - x0 - 64, y1 - y0 - 110)
    iy = y0 + 28 + s / 2
    p.icone(cx, iy, s, icon, acento)
    if cruz:
        g0 = p.grp; p.grp = g0 + " · risco"; p.line([(cx - s * 0.34, iy + s * 0.34), (cx + s * 0.34, iy - s * 0.34)], RED, 5); p.grp = g0
    p.text(cx, y1 - 38, nome, 30, MUTED if apagado else INK, 800)


def numero(p, box, rot, val, col):
    x0, y0, x1, y1 = box; cx = (x0 + x1) / 2
    p.card(box, 22, navy=False, shadow=(26, 6, 70 if p.navy else 45))
    p.text(cx, y0 + 40, rot, 28, SUB, 600); p.text(cx, y1 - 52, val, 56, col, 800)


def linha(p, pts, col, w=5, a=255):
    p.line(pts, col, w, a)


def tracejado(p, pts, col, w=3):
    for i in range(len(pts) - 1):
        p.dash(pts[i], pts[i + 1], col, w, 12)


def check(p, x, y, r=28):
    p.dot(x, y, r, GREEN, (255, 255, 255)); p.line([(x - r * 0.42, y + r * 0.02), (x - r * 0.1, y + r * 0.34), (x + r * 0.46, y - r * 0.3)], (255, 255, 255), r * 0.2)


def xis(p, x, y, r=28):
    p.dot(x, y, r, RED, (255, 255, 255)); d = r * 0.34
    p.line([(x - d, y - d), (x + d, y + d)], (255, 255, 255), r * 0.2); p.line([(x + d, y - d), (x - d, y + d)], (255, 255, 255), r * 0.2)


def regua(p, x, y0, y1, col):
    p.line([(x, y0), (x, y1)], col, 3); p.line([(x - 9, y0), (x + 9, y0)], col, 3); p.line([(x - 9, y1), (x + 9, y1)], col, 3)


def globo(p, cx, cy, r, pontos=True):
    p.grp = "globo"; p.globe(cx, cy, r)
    cores = [GREEN, ORANGE, RED, (146, 96, 230), (12, 170, 190)]
    rel = [(-0.32, -0.36), (0.32, -0.56), (-0.04, 0.04), (0.48, 0.16), (-0.4, 0.36)]
    pts = []
    if pontos:
        p.grp = "mercados"
        for (dx, dy), c in zip(rel, cores):
            x, y = cx + dx * r, cy + dy * r; p.dot(x, y, max(8, r * 0.052), c, WHITE); pts.append((x, y, c))
    return pts


def moeda(p, x, y, rx=62, h=20, col=BLUE, side=DEEP):
    p.coin(x, y, rx, h, col, side)


def gangorra(p, tilt=0.0, margem=False, livre=False, alerta=False):
    fx, by, bx0, bx1 = 960, 640, 560, 1360
    a = math.radians(tilt)
    rot = lambda x, y: (fx + (x - fx) * math.cos(a) - (y - by) * math.sin(a), by + (x - fx) * math.sin(a) + (y - by) * math.cos(a))
    p.grp = "apoio"; p.shadow((fx - 220, by + 120, fx + 220, by + 146), 20, 18, 0, 70)
    if alerta:
        p.icone(fx, by + 64, 0.01, "alerta") if False else None
        p.poly([(fx, by + 6), (fx - 64, by + 122), (fx + 64, by + 122)], fill=(253, 236, 236), outline=RED, w=6)
        p.line([(fx, by + 46), (fx, by + 84)], RED, 9); p.dot(fx, by + 102, 6, RED)
    else:
        p.poly([(fx, by), (fx - 66, by + 124), (fx + 66, by + 124)], fill=(70, 126, 250))
        p.poly([(fx, by), (fx + 66, by + 124), (fx + 12, by + 124)], fill=(40, 88, 214))
    p.grp = "viga"; e0, e1 = rot(bx0, by), rot(bx1, by)
    p.line([e0, e1], (24, 73, 194), 16); p.line([rot(bx0, by - 4), rot(bx1, by - 4)], (110, 160, 255), 3)
    p.dot(fx, by, 9, WHITE)
    p.grp = "pilha"
    sx, sy = rot(bx1 - 80, by - 40)
    for i in range(6):
        moeda(p, sx, sy - i * 30)
    if margem:
        p.grp = "moeda margin"; mx, my = rot(bx0 + 80, by - 40); moeda(p, mx, my)
        p.grp = "margin"; p.chip(bx0 + 80, by + 64, "Margin", BLUE, 28)
    p.grp = "full position value"; p.card((bx1 - 245, by + 40, bx1 + 85, by + 108), 18, shadow=(26, 6, 45)); p.text(bx1 - 80, by + 74, "Full position value", 30, INK, 700)
    if livre:
        p.grp = "free capital"; cartao(p, (290, 370, 656, 478), "carteira", "Free capital", "to use elsewhere")
        p.grp = "capital saindo"; p.dash((bx1 - 140, 425), (665, 425), BLUE, 3)
        moeda(p, 900, 418, 30, 10, (150, 188, 255), (110, 150, 235)); moeda(p, 1040, 418, 30, 10, (180, 206, 255), (135, 170, 240))
    p.set_hero((290, 370, 1445, 770))


# ================= P01 · How far it moves (navy, primeiro painel)
def p01(p, fim):
    p.grp = "gráfico"; box = (680, 300, 1560, 760); p.card(box, 26, navy=True, shadow=(26, 8, 110))
    p.text(720, 340, "Price", 28, (170, 190, 230), 600, "lm")
    p.dash((740, 650), (1500, 650), (120, 150, 210), 2)
    pts = T.series(740, 1450 if fim else 1110, 650, 420 if fim else 540, 30 if fim else 16, 50, 5)
    p.poly(pts + [(pts[-1][0], 650), (740, 650)], fill=(60, 120, 255), a=46)
    linha(p, pts, BLUE_N, 5); p.dot(740, 650, 10, WHITE, BLUE)
    p.chip(790, 700, "Open", BLUE, 28)
    p.grp = "open"; numero(p, (360, 380, 620, 520), "Open", "100.00", INK)
    if fim:
        p.grp = "gráfico"; p.dot(1450, 420, 10, WHITE, GREEN); p.chip(1360, 372, "Close", GREEN, 28)
        p.dash((1450, 420), (1470, 420), (120, 150, 210), 2); p.chip(1490, 466, "105.00", BLUE, 24)
        regua(p, 1478, 420, 650, GREEN)
        p.grp = "close"; numero(p, (360, 550, 620, 690), "Close", "105.00", GREEN)
    p.set_hero((360, 300, 1560, 760))


@tela("S01a", 17.8, "and how far it moves while your trade is open", ("How ", "far", " it moves"), True)
def s01a(bg): p = novo("S01a", True, bg, ("How ", "far", " it moves")); p01(p, False); return p


@tela("S01b", 19.6, "…while your trade is open (close)", ("How ", "far", " it moves"), True)
def s01b(bg): p = novo("S01b", True, bg, ("How ", "far", " it moves")); p01(p, True); return p


# ================= P02 · gangorra (aprovada)
@tela("S02a", 22.5, "Firstly, CFDs give you access to leverage. Instead of paying a trade's full value upfront,", ("CFDs give you access to ", "leverage"))
def s02a(bg): p = novo("S02a", False, bg, ("CFDs give you access to ", "leverage")); gangorra(p, 2.5); return p


@tela("S02b", 28.0, "you'll trade on margin, putting down a fraction of the position's total size", ("CFDs trade on ", "margin"))
def s02b(bg): p = novo("S02b", False, bg, ("CFDs trade on ", "margin")); gangorra(p, 0, True); return p


@tela("S02c", 33.95, "That can free up your capital to use elsewhere.", ("Free up your ", "capital"))
def s02c(bg): p = novo("S02c", False, bg, ("Free up your ", "capital")); gangorra(p, 0, True, True); return p


@tela("S02d", 35.95, "But this comes with some very specific risks.", ("Be aware of the ", "risks"))
def s02d(bg): p = novo("S02d", False, bg, ("Be aware of the ", "risks")); gangorra(p, 0, True, True, True); return p


# ================= P03 · long e short (claro)
def p03(p, estado):
    p.grp = "personagem"; p.card((330, 330, 640, 850), 26, navy=False, shadow=(26, 6, 45))
    p.icone(485, 500, 150, "lampada", AMB if estado >= 1 else None); p.icone(485, 700, 150, "pessoa")
    p.grp = "gráfico"; p.card((690, 330, 1590, 850), 26, navy=False, shadow=(26, 6, 45))
    p.dash((730, 760), (1550, 760), (205, 217, 244), 2)
    if estado == 0:
        a = T.series(750, 1140, 730, 440, 16, 40, 9); b = T.series(1140, 1530, 440, 730, 16, 40, 21)
        p.grp = "sobe"; linha(p, a, GREEN, 5); p.dot(750, 730, 9, WHITE, GREEN); p.chip(870, 450, "Rising", GREEN, 28)
        p.grp = "desce"; linha(p, b, RED, 5); p.dot(1530, 730, 9, WHITE, RED); p.chip(1410, 450, "Falling", RED, 28)
        p.dot(1140, 440, 10, WHITE, BLUE)
    up = T.series(740, 1120, 760, 430, 16, 40, 9)
    if estado >= 1:
        linha(p, up, GREEN, 5); p.dot(740, 760, 9, WHITE, GREEN); p.chip(800, 805, "Buy", GREEN, 26)
    if estado >= 2:
        dn = T.series(1120, 1380, 430, 720, 12, 36, 21); linha(p, dn, RED, 5); p.dot(1120, 430, 10, WHITE, RED); p.chip(1120, 384, "Sell", RED, 26)
    if estado >= 3:
        p.grp = "ganho"; p.dash((1120, 430), (1405, 430), GLINE, 2); regua(p, 1405, 430, 720, GREEN); p.chip(1490, 575, "+ Gain", GREEN, 26)
    if estado >= 4:
        p.grp = "segundo trade"; b = T.series(1380, 1440, 720, 650, 4, 10, 4); linha(p, b, (170, 190, 235), 4)
        d2 = T.series(1440, 1555, 650, 800, 6, 20, 7); linha(p, d2, RED, 5); p.dot(1440, 650, 8, WHITE, RED)
        p.dash((1440, 650), (1572, 650), GLINE, 2); regua(p, 1572, 650, 800, GREEN)
    p.set_hero((690, 330, 1590, 850))


T03 = [("Trade rising and ", "falling", " markets"), ("Buy to open: ", "going long"), ("Sell to open: ", "going short"), ("Downward movements can be something you ", "actually trade")]


@tela("S03a", 44.9, "CFDs let you trade falling markets as well as rising ones.", T03[0])
def s03a(bg): p = novo("S03a", False, bg, T03[0]); p03(p, 0); return p


@tela("S03b", 49.9, "If you think a price is going to rise, you can buy to open, called going long.", T03[1])
def s03b(bg): p = novo("S03b", False, bg, T03[1]); p03(p, 1); return p


@tela("S03c", 54.9, "If you think it's going to fall, you can sell instead or go short.", T03[2])
def s03c(bg): p = novo("S03c", False, bg, T03[2]); p03(p, 2); return p


@tela("S03d", 58.8, "This means that those downward moves aren't just something you have to wait out.", T03[3])
def s03d(bg): p = novo("S03d", False, bg, T03[3]); p03(p, 3); return p


@tela("S03e", 62.7, "With CFDs, they can be something you actively trade. (a queda seguinte vira outro trade)", T03[3])
def s03e(bg): p = novo("S03e", False, bg, T03[3]); p03(p, 4); return p


# ================= P04 · hedge (linhas da rV4, no sistema)
def p04(p, estado):
    up = T.series(430, 900, 790, 500, 14, 40, 5)
    p.grp = "ações"; linha(p, up, BLUE, 5); p.dot(430, 790, 8, WHITE, BLUE)
    p.icone(500, 560, 84, "certificado"); p.text(555, 560, "Your shares", 30, INK, 800, "lm")
    if estado == 0:
        p.grp = "queda esperada"; tracejado(p, T.series(900, 1180, 500, 700, 6, 0, 1) + T.series(1180, 1420, 700, 560, 5, 0, 1)[1:], (226, 120, 130), 3)
    if estado >= 1:
        p.grp = "short CFD"; p.dash((900, 500), (1460, 500), GLINE, 2); p.dot(900, 500, 10, WHITE, RED); p.chip(900, 560, "Short CFD", RED, 26)
    if estado >= 2:
        dn = T.series(900, 1320, 500, 690, 12, 26, 8); mi = [(x, 1000 - y) for x, y in dn]
        p.grp = "ações"; linha(p, dn, RED, 5); p.grp = "reflexo CFD"; linha(p, mi, GREEN, 5)
        if estado == 2:
            p.grp = "réguas"; regua(p, 1352, 500, 690, RED); regua(p, 1352, 310, 500, GREEN)
            p.chip(1440, 595, "Shares −", RED, 26); p.chip(1430, 405, "CFD +", GREEN, 26)
    if estado >= 3:
        p.grp = "ações"; linha(p, T.series(1320, 1520, 690, 520, 6, 20, 2), BLUE, 5); p.dot(1520, 520, 9, WHITE, BLUE)
        p.grp = "reflexo CFD"; p.dot(1320, 310, 9, WHITE, GREEN); p.chip(1440, 310, "CFD closed", GREEN, 26)
    p.set_hero((430, 300, 1520, 800))


T04 = [("You expect a ", "short-term dip"), ("Open a ", "short CFD"), ("Losses may be ", "offset", " by gains"), ("", "Close", " the CFD trade")]


@tela("S04a", 71.4, "Say you own shares in a company for the long term, but you expect a short-term dip in the price.", T04[0])
def s04a(bg): p = novo("S04a", False, bg, T04[0]); p04(p, 0); return p


@tela("S04b", 77.5, "Instead of selling the shares, you might open a short CFD trade on the same market.", T04[1])
def s04b(bg): p = novo("S04b", False, bg, T04[1]); p04(p, 1); return p


@tela("S04c", 81.9, "If the price falls, losses on the shares may be offset by gains on the CFD.", T04[2])
def s04c(bg): p = novo("S04c", False, bg, T04[2]); p04(p, 2); return p


@tela("S04d", 86.9, "Once the dip passes, you can close the CFD trade and you still have your shares.", T04[3])
def s04d(bg): p = novo("S04d", False, bg, T04[3]); p04(p, 3); return p


# ================= P05 · sem posse → preço → globo → sem entrega
@tela("S05a", 101.8, "You're not buying shares, storing gold, or taking delivery of oil.", ("No ", "ownership", " involved"))
def s05a(bg):
    p = novo("S05a", False, bg, ("No ", "ownership", " involved"))
    for i, (n, ic) in enumerate((("Shares", "certificado"), ("Gold", "ouro"), ("Oil", "barril"))):
        x = 455 + i * 350; p.grp = n.lower(); cartao_v(p, (x, 360, x + 310, 760), ic, n, cruz=True)
    p.set_hero((455, 360, 1465, 760)); return p


@tela("S05b", 105.8, "You're just trading the price.", ("You're just trading ", "the price"))
def s05b(bg):
    p = novo("S05b", False, bg, ("You're just trading ", "the price"))
    p.grp = "preço"; pts = T.series(440, 1480, 700, 470, 30, 110, 11)
    p.poly(pts + [(1480, 820), (440, 820)], fill=(120, 160, 255), a=34); linha(p, pts, BLUE, 5)
    p.line([(440, 820), (1480, 820)], (205, 217, 244), 2)
    for i, c in zip((7, 15, 23), (GREEN, ORANGE, (146, 96, 230))):
        p.dot(pts[i][0], pts[i][1], 12, c, WHITE)
    p.chip(pts[-1][0], pts[-1][1] - 52, "Price", BLUE, 28)
    p.set_hero((440, 380, 1480, 820)); return p


@tela("S05c", 107.8, "You can trade a wide range of global markets from a single account,", ("Global markets from a ", "single account"))
def s05c(bg):
    p = novo("S05c", False, bg, ("Global markets from a ", "single account"))
    pts = globo(p, 700, 600, 210)
    p.grp = "conta"; cartao(p, (1150, 545, 1520, 655), "carteira", "One account", "global markets")
    p.grp = "fios"
    for x, y, c in pts:
        p.curva((x, y), (x + 260, y), (1020, 600), (1146, 600), c, 2.5)
    p.set_hero((490, 390, 1520, 810)); return p


@tela("S05d", 116.9, "…without the practical complications of owning the underlying asset, like taking delivery or storage.", ("No practical ", "complications", " of ownership"))
def s05d(bg):
    p = T.p05b_v2(bg); p.name = "S05d"; return p


# ================= P06 · riscos
@tela("S06", 123.0, "There are several moving parts to keep track of: margin, leverage, position size and how the market itself behaves.", ("Several ", "moving parts"))
def s06(bg):
    p = novo("S06", False, bg, ("Several ", "moving parts"))
    for i, (n, ic) in enumerate((("Margin", "moeda_azul"), ("Leverage", "alavanca"), ("Position size", "barras"), ("Market behaviour", "grafico"))):
        x = 345 + i * 310; p.grp = n.lower(); cartao_v(p, (x, 400, x + 290, 730), ic, n)
    p.set_hero((345, 400, 1565, 730)); return p


@tela("S07a", 129.8, "While leverage means you'll only put up a fraction of your position's full value when you open,", ("You'll only put up ", "a fraction"))
def s07a(bg):
    p = novo("S07a", False, bg, ("You'll only put up ", "a fraction"))
    cx, cy, r = 960, 600, 240
    p.grp = "pizza"; p.shadow((cx - r, cy - r, cx + r, cy + r), r, 26, 18, 60)
    p.elipse((cx - r, cy - r, cx + r, cy + r), fill=(206, 220, 252)); p.elipse((cx - r + 5, cy - r + 5, cx + r - 5, cy + r - 5), outline=(130, 165, 245), w=3)
    a0, a1, off = -90, -30, 22; bis = math.radians((a0 + a1) / 2); dx, dy = off * math.cos(bis), off * math.sin(bis)
    p.grp = "fatia margin"; p.fatia((cx - r + dx, cy - r + dy, cx + r + dx, cy + r + dy), a0, a1, BLUE)
    p.chip(cx + dx + (r + 95) * math.cos(bis), cy + dy + (r + 60) * math.sin(bis), "Margin", BLUE, 28)
    p.set_hero((cx - r, cy - r - 60, cx + r + 160, cy + r + 70)); return p


@tela("S07b", 134.8, "your profit or loss is calculated on the full size of the position, not just the margin", ("Calculated on the ", "full size"))
def s07b(bg):
    p = T.p07_v2(bg); p.name = "S07b"; return p


@tela("S08", 141.4, "Your gains can be comparatively large if the market moves in your favour. But if it moves against you…", ("Comparatively ", "large"))
def s08(bg):
    p = T.p08_v2(bg); p.name = "S08"; return p


# ================= trecho do b-roll 146,5–152,4 s 
T08B = ("If it moves ", "against you")
T08C = ("Relative to your ", "initial outlay")


@tela("S08b", 146.7, "But if it moves against you,", T08B)
def s08b(bg):
    p = novo("S08b", False, bg, T08B)
    base, mx, rx = 470, 720, 1200
    p.grp = "against you"; p.line([(560, base), (1360, base)], GLINE, 2)
    p.grad((mx - 13, base, mx + 13, base + 90), (96, 148, 255), BLUE, 4)
    p.grad((rx - 13, base, rx + 13, base + 380), (240, 100, 112), RED, 4)
    p.dash((mx + 24, base + 90), (rx - 24, base + 380), GLINE, 2, 12)
    p.text(mx, base - 40, "Market move", 30, MUTED, 600); p.text(rx, base - 40, "Your result", 30, RED, 700)
    p.set_hero((560, 400, 1360, 860)); return p


@tela("S08c", 149.8, "it's possible to lose a large amount of money relative to your initial outlay.", T08C)
def s08c(bg):
    p = novo("S08c", False, bg, T08C)
    base, mx, rx, r, h = 760, 700, 1220, 105, 36
    y = base - h - 36
    p.grp = "base"; p.line([(520, base), (1420, base)], GLINE, 2)
    p.grp = "outlay"; p.coin(mx, y, r, h)
    p.grp = "perda"
    for i in range(6):
        p.coin(rx, y - i * 56, r, h, (232, 86, 100), (168, 40, 54))
    top = y - 5 * 56 - 36
    p.grp = "comparação"; p.dash((mx + 125, y), (rx - 125, y), GLINE, 2, 12); regua(p, rx + 150, top, y, RED)
    p.grp = "initial outlay"; p.chip(mx, base + 56, "Initial outlay", BLUE, 28)
    p.grp = "possible loss"; p.chip(rx, base + 56, "Possible loss", RED, 28)
    p.set_hero((mx - r, top, rx + 160, base + 85)); return p


# ================= P09 · movimento pequeno, impacto grande (navy, uma vez na sessão)
def p09a(p):
    p.grp = "preço"; p.card((290, 400, 720, 720), 26, navy=False, shadow=(26, 6, 70))
    p.text(326, 446, "Price chart", 28, SUB, 600, "lm")
    pts = T.series(326, 684, 568, 598, 18, 22, 6); linha(p, pts, BLUE, 5); p.dot(684, 598, 10, WHITE, RED)
    p.chip(505, 670, "Small move", BLUE, 28)
    p.grp = "ligação"; p.dash((732, 560), (800, 560), (150, 180, 240), 3)
    p.grp = "conta"; p.card((812, 340, 1650, 800), 28, navy=True, shadow=(26, 8, 110))
    p.text(868, 420, "Your account balance", 40, (225, 233, 255), 700, "lm")
    p.grad((868, 530, 1594, 590), (60, 205, 135), (34, 168, 108), 10)
    p.grad((1130, 530, 1594, 590), (236, 92, 104), (196, 52, 66), 10)
    p.line([(1130, 508), (1130, 612)], (255, 255, 255), 3)
    p.chip(1362, 690, "Big impact", RED, 36)
    p.set_hero((812, 340, 1650, 800))


def p09b(p):
    for x, ok, nome in ((490, True, "Understands the risks"), (990, False, "Not suitable")):
        p.grp = nome.lower()
        p.card((x, 340, x + 440, 800), 30, navy=False, shadow=(26, 8, 90))
        p.icone(x + 220, 520, 190, "pessoa")
        (check if ok else xis)(p, x + 318, 436, 34)
        p.text(x + 220, 706, nome, 34, INK, 800)
    p.set_hero((490, 340, 1430, 800))


@tela("S09a", 152.4, "So a move that looks small on a price chart can have a big impact on your account balance.", ("A small move can have ", "a big impact"), True)
def s09a(bg): p = novo("S09a", True, bg, ("A small move can have ", "a big impact")); p09a(p); return p


@tela("S09b", 157.6, "This is a key reason that CFDs aren't suitable for everyone.", ("Not suitable for ", "everyone"), True)
def s09b(bg): p = novo("S09b", True, bg, ("Not suitable for ", "everyone")); p09b(p); return p


# ================= P10 · o que move o preço
def p10(p, estado):
    p.grp = "velas"; p.card((330, 300, 1150, 860), 26, navy=False, shadow=(26, 6, 45))
    p.dash((370, 780), (1110, 780), (205, 217, 244), 2)
    CD = [(760, 745), (748, 762), (760, 742), (744, 756), (752, 700), (700, 662), (662, 430), (432, 448), (448, 520), (520, 566), (566, 556), (556, 560)]
    n = [6, 8, 12][estado]
    for i, (o, c) in enumerate(CD[:n]):
        x = 400 + i * 60; col = GREEN if c < o else RED
        p.line([(x, min(o, c) - 20), (x, max(o, c) + 20)], col, 3); p.card((x - 16, min(o, c), x + 16, max(max(o, c), min(o, c) + 8)), 4, navy=False, shadow=False, outline=col, ow=1) if False else p.poly([(x - 16, min(o, c)), (x + 16, min(o, c)), (x + 16, max(o, c) + (8 if abs(o - c) < 8 else 0)), (x - 16, max(o, c) + (8 if abs(o - c) < 8 else 0))], fill=col)
    C = [("Expectations", "alvo"), ("Surprise", "raio"), ("Sentiment", "sentimento")]
    for i, (n_, ic) in enumerate(C):
        if i > estado:
            continue
        y = 300 + i * 140; p.grp = n_.lower(); cartao(p, (1190, y, 1590, y + 116), ic, n_)
    if estado == 2:
        p.grp = "headlines"; p.contorno((1190, 720, 1590, 836), 22, (170, 185, 215), 2); p.icone(1250, 778, 60, "jornal"); p.text(1300, 778, "Headlines and data", 28, MUTED, 700, "lm")
    p.set_hero((330, 300, 1150, 860))


@tela("S10a", 166.3, "Prices can move on expectations,", ("Prices can react in ", "surprising", " ways"))
def s10a(bg): p = novo("S10a", False, bg, ("Prices can react in ", "surprising", " ways")); p10(p, 0); return p


@tela("S10b", 168.5, "surprises", ("Prices can react in ", "surprising", " ways"))
def s10b(bg): p = novo("S10b", False, bg, ("Prices can react in ", "surprising", " ways")); p10(p, 1); return p


@tela("S10c", 169.9, "or changes in sentiment, not just on headlines or data.", ("Prices can react in ", "surprising", " ways"))
def s10c(bg): p = novo("S10c", False, bg, ("Prices can react in ", "surprising", " ways")); p10(p, 2); return p


# ================= P11 · gap e slippage (claro)
def p11(p, estado):
    p.grp = "requested"; numero(p, (330, 330, 600, 480), "Requested", "100", INK)
    p.grp = "filled"; numero(p, (330, 510, 600, 660), "Filled", "95", RED)
    p.grp = "velas"; p.card((660, 300, 1590, 860), 26, navy=False, shadow=(26, 6, 45))
    y100, y95 = 470, 700
    hi = [(482, 462), (466, 478), (478, 460), (462, 472), (470, 458), (460, 474)]
    lo = [(706, 694), (692, 712), (712, 696), (698, 690), (690, 704)]
    for i, (o, c) in enumerate(hi + lo):
        x = 720 + i * 66 + (60 if i >= len(hi) else 0); col = GREEN if c < o else RED
        p.line([(x, min(o, c) - 16), (x, max(o, c) + 16)], col, 3); p.poly([(x - 14, min(o, c)), (x + 14, min(o, c)), (x + 14, max(o, c)), (x - 14, max(o, c))], fill=col)
    p.dash((700, y100), (1550, y100), GLINE, 2); p.dash((700, y95), (1550, y95), GLINE, 2)
    p.dot(1170, y95, 10, WHITE, RED)
    if estado >= 1:
        p.grp = "slippage"; p.grad((1090, y100, 1540, y95), (250, 214, 218), (244, 196, 202), 6, 150); regua(p, 1540, y100, y95, RED); p.chip(1450, 585, "Slippage", RED, 26)
    if estado >= 2:
        p.grp = "major news"; cartao(p, (700, 760, 1040, 846), "jornal", "Major news")
    p.set_hero((660, 300, 1590, 860))


T11 = [("Your trade may be filled at the ", "next available price"), ("That's called ", "slippage"), ("Around ", "major news")]


@tela("S11a", 179.7, "Your trade may be filled at the next available price rather than the exact level you requested.", T11[0])
def s11a(bg): p = novo("S11a", False, bg, T11[0]); p11(p, 0); return p


@tela("S11b", 185.5, "That's called slippage.", T11[1])
def s11b(bg): p = novo("S11b", False, bg, T11[1]); p11(p, 1); return p


@tela("S11c", 187.2, "Both can affect your results, especially around major news or periods of high volatility.", T11[2])
def s11c(bg): p = novo("S11c", False, bg, T11[2]); p11(p, 2); return p


# ================= P12 · custos (navy) e P13 · medidor (claro)
@tela("S12a", 194.6, "There are also costs to factor in: a spread, sometimes a commission, and often an overnight funding charge.", ("", "Costs", " to factor in"), True)
def s12a(bg):
    p = T.p12_v2(bg); p.name = "S12a"; return p


@tela("S12b", 203.7, "You'll need to make sure you understand them before trading.", ("", "Understand", " them before trading"), True)
def s12b(bg):
    p = novo("S12b", True, bg, ("", "Understand", " them before trading"))
    x0, x1, y = 480, 1440, 480
    p.grp = "conta"; p.text(x0, y - 50, "Your account", 32, (190, 205, 235), 600, "lm")
    p.line([(x0, y), (x1, y)], (40, 64, 110), 16); p.line([(x0, y), (x1 - 330, y)], (60, 205, 135), 16)
    C = [("Spread", (110, 165, 255), "spread", "usually"), ("Commission", AMB, "moeda", "sometimes"), ("Overnight funding", (170, 140, 255), "lua", "often")]
    segs = [(x1 - 330, x1 - 222), (x1 - 216, x1 - 112), (x1 - 106, x1)]
    cx0 = 960 - (3 * 400 + 60) / 2
    for i, (n, col, ic, sub) in enumerate(C):
        a, b = segs[i]; p.grp = n.lower(); p.line([(a, y), (b, y)], col, 16)
        kx = cx0 + i * 430; mid = kx + 200; m = (a + b) / 2
        p.curva((m, y + 10), (m, y + 90), (mid, 532), (mid, 620), col, 2.5)
        cartao(p, (kx, 622, kx + 400, 738), ic, n, sub, col); p.dot(mid, 622, 6, col, (255, 255, 255))
        p.grp = n.lower() + " · conferido"; p.contorno((kx - 2, 620, kx + 402, 740), 24, GREEN, 4); check(p, kx + 376, 738, 30)
    p.set_hero((330, 430, 1590, 768)); return p


@tela("S13a", 209.6, "…and maintain enough in your account to cover them and your margin.", ("Keep ", "enough", " to cover costs and margin"))
def s13a(bg):
    p = novo("S13a", False, bg, ("Keep ", "enough", " to cover costs and margin"))
    p.grp = "conta"; p.card((340, 340, 1580, 810), 30, navy=False, shadow=(26, 6, 45))
    p.text(410, 425, "Your account", 44, INK, 800, "lm")
    y0, y1 = 505, 625
    p.grad((410, y0, 1510, y1), (228, 236, 252), (216, 226, 248), 16)
    for (a, b, col, n) in ((410, 760, (47, 107, 255), "Margin"), (766, 960, AMB, "Costs"), (966, 1390, (60, 205, 135), "Free funds")):
        p.grp = n.lower(); p.grad((a, y0, b, y1), col, tuple(int(v * 0.86) for v in col), 12)
        p.dash(((a + b) / 2, y1 + 14), ((a + b) / 2, y1 + 58), GLINE, 2, 8)
        p.text((a + b) / 2, y1 + 100, n, 40, INK, 800)
    p.set_hero((340, 340, 1580, 810)); return p


def p13(p, ang, estado):
    cx, cy, r = 960, 800, 330
    p.grp = "medidor"
    for a0, a1, c in ((180, 248, (22, 160, 90)), (252, 300, (217, 140, 13)), (304, 360, (224, 53, 59))):
        p.arco((cx - r, cy - r, cx + r, cy + r), a0, a1, c, 34)
    p.text(cx - r - 10, cy + 34, "Safe", 30, (22, 140, 80), 700); p.text(cx, cy - r - 44, "Margin call", 30, (190, 120, 10), 700); p.text(cx + r + 10, cy + 34, "Stop out", 30, (200, 45, 55), 700)
    p.grp = "ponteiro"; a = math.radians(ang); p.line([(cx, cy), (cx + 250 * math.cos(a), cy + 250 * math.sin(a))], INK, 8); p.dot(cx, cy, 18, INK)
    p.text(cx, cy + 70, "Account balance", 30, INK, 700)
    if estado >= 1:
        p.grp = "margin call"; cartao(p, (250, 300, 600, 410), "alerta", "Margin call", "action required")
    if estado >= 2:
        p.grp = "positions closed"; cartao(p, (1290, 300, 1670, 410), "fechado", "Positions closed")
    p.set_hero((cx - r - 60, cy - r - 70, cx + r + 60, cy + 90))


@tela("S13b", 213.3, "If you don't, there's the risk of a margin call.", ("The risk of a ", "margin call"))
def s13b(bg): p = novo("S13b", False, bg, ("The risk of a ", "margin call")); p13(p, 228, 0); return p


@tela("S13c", 215.5, "If losses reduce the funds available in your account, your provider may require action to keep positions open.", ("Your provider may ", "require action"))
def s13c(bg): p = novo("S13c", False, bg, ("Your provider may ", "require action")); p13(p, 272, 1); return p


@tela("S13d", 219.6, "If that requirement isn't met, positions may be closed automatically to limit further losses.", ("Positions may be ", "closed automatically"))
def s13d(bg): p = novo("S13d", False, bg, ("Positions may be ", "closed automatically")); p13(p, 330, 2); return p


def main(so=None):
    bg = Image.open(os.path.join(T.HERE, "bg.png")).convert("RGB")
    meta = []
    for d in TELAS:
        if so and d["id"] not in so:
            continue
        p = d["fn"](bg); p.save()
        hx0, hy0, hx1, hy1 = p.hero
        meta.append(dict(id=d["id"], t=d["t"], frase=d["frase"], titulo="".join(d["titulo"]), navy=d["navy"],
                         heroi=round(100 * (hx1 - hx0) * (hy1 - hy0) / (1600 * 922)), camadas=len(p.rec)))
        print(d["id"], meta[-1]["heroi"], "%", len(p.rec), "camadas")
    if not so:
        json.dump(meta, open(os.path.join(OUTF, "telas.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    import sys
    main(sys.argv[1:] or None)
