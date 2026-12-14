#!/usr/bin/env python3
"""Acervo · Novas: telas em Python das animações que precisam de elemento que o KIT_M2 não tem.
Mesmo sistema das telas da M2V2 (taste.py + peças do full.py): painel do kit, título no topo com só a palavra-chave em azul,
herói entre 25 e 40 % do painel. Textos e números só do roteiro. Saída: telas/<id>.png + <id>.layout.json."""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import taste as T
import full as F
from taste import P, BLUE, BLUE_N, DEEP, GREEN, RED, INK, MUTED, WHITE
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_out"); os.makedirs(OUT, exist_ok=True)
T.OUT = OUT
SUB = (84, 96, 126); GLINE = (150, 165, 205)
TELAS = []


def tela(id_, origem):
    def deco(fn):
        TELAS.append(dict(id=id_, origem=origem, fn=fn)); return fn
    return deco


def novo(id_, navy, bg, titulo):
    p = P(id_, navy, bg); p.grp = "título"; p.title(*titulo); return p


def botao(p, box, nome, preco, col):
    x0, y0, x1, y1 = box; cx = (x0 + x1) / 2
    p.grp = nome.lower(); p.grad(box, col, tuple(int(v * 0.86) for v in col), 26)
    p.text(cx, y0 + 62, nome, 38, WHITE, 700); p.text(cx, y1 - 82, preco, 84, WHITE, 800)


def relogio(p, cx, cy, r, nome, janela=None, cheio=False):
    p.grp = nome.lower()
    p.elipse((cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14), fill=(255, 255, 255))
    if cheio:
        p.arco((cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2), 0, 360, BLUE, 16)
    if janela:
        p.fatia((cx - r + 18, cy - r + 18, cx + r - 18, cy + r - 18), janela[0], janela[1], (205, 222, 255))
    for k in range(12):
        a = math.radians(k * 30 - 90); r0 = r - 34 if k % 3 == 0 else r - 24
        p.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + (r - 12) * math.cos(a), cy + (r - 12) * math.sin(a))], INK if k % 3 == 0 else GLINE, 5 if k % 3 == 0 else 3)
    p.grp = nome.lower() + " · ponteiros"
    p.line([(cx, cy), (cx + 0.5 * r * math.cos(math.radians(-30)), cy + 0.5 * r * math.sin(math.radians(-30)))], INK, 9)
    p.line([(cx, cy), (cx + 0.78 * r * math.cos(math.radians(-90)), cy + 0.78 * r * math.sin(math.radians(-90)))], INK, 6)
    p.dot(cx, cy, 12, INK)


# 2 · Spread (M2V5 0:25–0:46)
@tela("N02_spread", "M2V5 0:25–0:46: Sell (99) vermelho e Buy (100) verde; 'Bid price – sell at 99' e 'Ask price – buy at 100'; a caixa clara com 1 rotulada 'Spread'; acima, 'Underlying market' 99.50/99.75")
def n02(bg):
    p = novo("N02_spread", False, bg, ("", "Spread"))
    botao(p, (520, 430, 840, 660), "Sell", "99", (224, 53, 59))
    botao(p, (1080, 430, 1400, 660), "Buy", "100", (22, 160, 90))
    p.grp = "spread"; p.card((880, 470, 1040, 620), 22, navy=False, shadow=(20, 6, 45)); p.text(960, 545, "1", 72, INK, 800)
    p.chip(960, 676, "Spread", BLUE, 28)
    p.grp = "bid"; p.chip(680, 726, "Bid price – sell at 99", (224, 53, 59), 26, filled=False)
    p.grp = "ask"; p.chip(1240, 726, "Ask price – buy at 100", (22, 160, 90), 26, filled=False)
    p.grp = "underlying market"; p.line([(760, 392), (760, 372), (1160, 372), (1160, 392)], GLINE, 3)
    p.text(960, 336, "Underlying market  99.50 / 99.75", 30, SUB, 700)
    p.set_hero((520, 320, 1400, 760)); return p


# 4 · Overnight funding (M2V6 0:14–1:07, M2V7 0:22)
@tela("N04_overnight", "M2V6 0:14 título 'Overnight funding'; M2V7 0:22 'usually a charge but sometimes a credit … past the daily rollover time'; M2V6 1:07 '–$' sai do computador")
def n04(bg):
    p = novo("N04_overnight", True, bg, ("", "Overnight funding"))
    relogio(p, 760, 560, 200, "relógio")
    p.grp = "rollover"; p.chip(760, 318, "Rollover", BLUE, 28)
    p.grp = "lua"; p.icone(1190, 470, 210, "lua")
    p.grp = "charge"; p.chip(1100, 700, "–$ charge", (224, 53, 59), 28)
    p.grp = "credit"; p.chip(1290, 700, "+$ credit", (22, 160, 90), 28)
    p.set_hero((540, 290, 1380, 790)); return p


# 6 · Stop-loss e stop garantido (M2V7 1:16–1:25, M2V10 0:76)
def mini_grafico(p, box, nome, garantido):
    x0, y0, x1, y1 = box; p.grp = nome.lower()
    p.card(box, 24, navy=False, shadow=(26, 6, 45)); p.text(x0 + 36, y0 + 44, nome, 34, INK, 800, "lm")
    ys = y0 + 0.66 * (y1 - y0)
    pts = [(x0 + 50, y0 + 150), (x0 + 120, y0 + 128), (x0 + 190, y0 + 170), (x0 + 260, y0 + 156), (x0 + 330, y0 + 210)]
    fim = (x0 + 400, ys) if garantido else (x0 + 410, ys + 70)
    F.linha(p, pts + [fim], BLUE, 5)
    p.grp = nome.lower() + " · linha"; p.dash((x0 + 40, ys), (x1 - 40, ys), (224, 53, 59), 4, 16)
    p.text(x1 - 40, ys - 26, "G-stop" if garantido else "Stop-loss", 28, (200, 45, 55), 700, "rm")
    p.grp = nome.lower() + " · fechou"; p.dot(fim[0], fim[1], 12, (224, 53, 59), (255, 255, 255))
    p.chip(fim[0], fim[1] + 64, "Trade closed", (224, 53, 59) if not garantido else (22, 160, 90), 26)


@tela("N06_stops", "M2V7 1:16–1:25: título 'Guaranteed stop premiums', linha 'G-stop', o preço bate e para, 'trade closed'; M2V10: linha 'Stop-loss', o preço passa e fecha pior ('stops aren't guaranteed')")
def n06(bg):
    p = novo("N06_stops", False, bg, ("", "Guaranteed stop", " premiums"))
    mini_grafico(p, (330, 340, 920, 790), "Stop-loss", False)
    mini_grafico(p, (1000, 340, 1590, 790), "Guaranteed stop", True)
    p.set_hero((330, 340, 1590, 790)); return p


# 7 · Tamanho de contrato (M2V8 0:56–1:25)
def caixa_contrato(p, linhas):
    p.grp = "exemplo"; box = (600, 300, 1320, 820)
    p.card(box, 28, navy=False, shadow=(26, 6, 45)); p.text(960, 362, "Example share CFD trade", 38, INK, 800)
    y = 446
    for rot, val, col in linhas:
        p.grp = "linha " + rot.lower()
        p.text(668, y, rot, 34, SUB, 600, "lm"); p.text(1252, y, val, 38, col or INK, 800, "rm"); y += 74


@tela("N07a_contrato", "M2V8 0:56–1:13: caixa 'Example share CFD trade' com Contract size: 1, Share price: $50, Leverage: 5:1, Margin: $10")
def n07a(bg):
    p = novo("N07a_contrato", False, bg, ("", "Contract size", ": 1"))
    caixa_contrato(p, [("Contract size", "1", None), ("Share price", "$50", None), ("Leverage", "5:1", None), ("Margin", "$10", None)])
    p.set_hero((600, 300, 1320, 820)); return p


@tela("N07b_contrato", "M2V8 1:17–1:25: 'Share price: $50' vira '$51' e entra 'P&L: +$1' em verde")
def n07b(bg):
    p = novo("N07b_contrato", False, bg, ("", "Contract size", ": 1"))
    caixa_contrato(p, [("Contract size", "1", None), ("Share price", "$51", None), ("Leverage", "5:1", None), ("Margin", "$10", None), ("P&L", "+$1", (22, 160, 90))])
    p.set_hero((600, 300, 1320, 820)); return p


# 9 · Horário de mercado (M2V4 1:56–2:09)
@tela("N09_horarios", "M2V4 1:56–2:04: 'Trading hours'; relógio 'Forex' com '24 hours, Mon–Fri'; relógio 'Shares' com só uma janela aberta sombreada")
def n09(bg):
    p = novo("N09_horarios", True, bg, ("", "Trading hours"))
    relogio(p, 700, 540, 190, "Forex", cheio=True)
    relogio(p, 1220, 540, 190, "Shares", janela=(-60, 60))
    p.grp = "forex · rótulo"; p.text(700, 790, "Forex", 40, WHITE, 800); p.chip(700, 850, "24 hours, Mon–Fri", BLUE, 26)
    p.grp = "shares · rótulo"; p.text(1220, 790, "Shares", 40, WHITE, 800)
    p.set_hero((496, 336, 1424, 880)); return p


def main():
    bg = Image.open(os.path.join(T.HERE, "bg.png")).convert("RGB")
    meta = []
    for d in TELAS:
        p = d["fn"](bg); p.save()
        hx0, hy0, hx1, hy1 = p.hero
        meta.append(dict(id=d["id"], origem=d["origem"], heroi=round(100 * (hx1 - hx0) * (hy1 - hy0) / (1600 * 922)), camadas=len(p.rec)))
        print(d["id"], meta[-1]["heroi"], "% do painel,", len(p.rec), "camadas")
    json.dump(meta, open(os.path.join(OUT, "telas.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
