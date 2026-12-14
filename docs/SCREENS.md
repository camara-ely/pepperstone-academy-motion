# Screens

A screen is one state of one panel. If the sentence changes what should be on screen, that is a new screen. M2V9 has 45 screens for 107 s of panels, about one every 2.4 s.

Each screen outputs `<id>.png`, which people approve, and `<id>.layout.json`, the same drawing as data, which After Effects imports. They come from the same calls, so they always match.

## Start
Copy `example/M2V9/panels/screens.py` into your video's `panels/` folder, keep the header and the `main()`, and replace the screens. Then:
```
python3 my_video/panels/screens.py          # all screens + FOLHA.jpg (the contact sheet)
python3 my_video/panels/screens.py B2a B2b  # only these
```
Set `T.OUT` to the folder where the PNGs go, as the example does.

## Coordinates
1920 × 1080, real pixels. The glass is 160–1760 × 79–1001; its centre is x = 960. In the video the whole panel is about 3 % larger than in the screen; that is expected. The title takes the top, so the hero lives around y = 540. Text anchors: `"mm"` centre, `"lm"` left-middle.

## The kit (`panels/taste.py`, class `P`)
| Call | Draws |
|---|---|
| `p.title("How ", "far", " it moves")` | panel title; the second part is the blue key phrase |
| `p.text(x, y, "…", size, colour, weight, anchor)` | text (sizes snap to the type scale: 50 and above becomes 40) |
| `p.number(x, y, "$980", 60)` | hero number; keeps its size |
| `p.card(box, r, navy, outline)` | card with shadow; `box = (x0, y0, x1, y1)` |
| `p.chip(x, y, "Spread", colour, size, filled)` | pill label |
| `p.grad(box, top, bottom, r)` | solid block, such as the Sell and Buy buttons |
| `p.line(points, colour, w)`, `p.dash(p0, p1, colour)`, `p.curva(p0, c1, c2, p1, colour)` | line, dashed line, curve |
| `p.poly(points, fill, outline)`, `p.elipse(box, fill)`, `p.dot(x, y, r, colour)`, `p.arco(...)` | shapes |
| `p.candles(x0, y0, seq)` | candlesticks |
| `p.icone(x, y, size, kind)` | icons: see `reference/icons.png` for the kinds |
| `p.coin`, `p.globe`, `p.wallet`, `p.gold`, `p.barrel`, `p.certificate`, `p.box3d` | objects with volume |
| `p.set_hero(box)` | marks the hero, to check its size |

Ready-made pieces: `panels/full.py` (cards with icon, checks, seesaw, coins) and `panels/extras.py` (Sell/Buy buttons, clocks, stop charts, contract box). New object? Write a method with the `@objeto` decorator, as `P9.cifrao` does in the example. It becomes a transparent image layer.

## Groups decide the animation
Before drawing a piece, set its group: `p.grp = "cash cfd"`. The group name tells the engine what belongs together.
- **Same group, type and colour on the next screen** = the same object. It moves, resizes or stays. Two exceptions: an image object (coin, icon) that changes size counts as new, and with `swaps: "clean"` a small piece that moves more than 60 px pops out and back in, unless its group is in `slide`.
- **New group** = it enters. **Missing group** = it exits.
- **Keep the drawing order the same on every screen.** A piece that will fly over a card is drawn after the card on all of them.
- Groups enter in drawing order. A group can be tied to a word in `video.json` (`triggers`).
- A group called `ponteiro` (needle) only rotates.

So keep names stable between screens: `"price line"` on B1a must still be `"price line"` on B1b.

## Before asking for approval
- Open the contact sheet. Do three neighbours look the same? Change one.
- Open each PNG at 480p wide. Is everything readable?
- Compare the text with the script, word by word.
- Run through "Composition" in `STYLE.md`.
