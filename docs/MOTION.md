# Motion

The feel in one line: things arrive fast, settle softly, move only for a reason, and leave. Not wobbly, not bouncy.

24 fps. Timings below are in seconds. The same numbers are in `motion/tokens.json`, and as functions in `motion/motion.js`.

## Curves
| Name | Use | cubic-bezier | After Effects influence (out / in) |
|---|---|---|---|
| **N**, enter | something new appears | `0.001, 0, 0, 1` | 0.1 / 100 |
| **A**, move | something already on screen moves or changes | `0.5, 0, 0.1, 1` | 50 / 90 |
| **O**, exit | something leaves | `1, 0, 0.999, 1` | 100 / 0.1 |
| L | sampled lines, counters, slow pushes | linear | linear |

Never plain Easy Ease (33/33).

## Recipes
| Element | In | Out |
|---|---|---|
| **Glass panel** | scale 88 → 86.5 (0.12) → 101 (0.33) → 100 (0.30); opacity 0 → 100 in 0.20; blur 30 → 0 in 0.35 | scale 100 → 98 (0.20) → 112 (0.55); blur 0 → 30; opacity to **zero** over 0.68 |
| **Card** | scale 92 → 101 (0.40, N) → 100 (0.22, A); opacity in 0.12 | scale → 96–97 and opacity → 0 |
| **Chip, icon, small piece** | scale 82 → 100.9 (0.27, N) → 100 (0.28, A); opacity in 0.08 | same as card |
| **Text** | rises 18 px in 0.50 (N); opacity in 0.12; **no bounce** | opacity |
| **Panel title** | word by word: 0.10 apart, 0.35 each, no bounce | rises 24 px and fades in 0.30 |
| **Line** | Trim Paths 0 → 100: 0.25 (short) to 0.90 (long) | Trim Paths, never a dry cut |
| **Bar** | grows along its axis | shrinks along its axis |
| **Pulse**, for a still screen | 100 → 97 → 100 in 0.55 (cards); 92 for small pieces | never goes above 100 |
| **Move or resize** | 0.60, curve A | |
| **Opening title** | starts at 0.30; words 0.10 apart, rising 42 px, blur 8 → 0, 0.45 each, quartic out | gone 0.15 before the first cut |

## Rules
1. **The camera stays still inside a panel.** No drift, no zoom, no moving background behind the glass.
2. **Cause and effect.** The coin lands and then the beam tilts. The line crosses the mark and then the chip appears. If a movement has no cause, remove it.
3. **On the word.** Each detail lands when its word is spoken.
4. **Stagger siblings** by 0.06 to 0.15 s. Never everything at once.
5. **Old out, then new in.** The piece that leaves is gone before the piece that takes its place appears. For titles, the old one leaves completely first; the gap is one frame.
6. **Same object, new state: transform it.** Move, resize or recolour the piece in place. Don't fade it out and draw it again.
7. **A growing line is one path.** It stops at the first screen's point and continues on the next. Never draw a second line over it. The area under it follows the tip.
8. **A needle only rotates,** around its base, with fixed length.
9. **Icon and container travel together.** If a piece moves, its anchor goes with it. Otherwise it later scales around the old place.
10. **Corner radius changes gradually.** A round end never becomes square in one frame.
11. **Everything exits.** Cards and chips by scale and fade, lines by Trim Paths, bars by shrinking.
12. **Steps light up one at a time,** in the direction of what they mean.
13. **No more than about 4 s without movement.** Add a state or a pulse on the word. Leave a beat to read the main number.
14. **Dates, calendars and grids leave as one group,** not piece by piece.
15. **Gaussian Blur always with Repeat Edge Pixels off.** No hard or dark edges.
16. **Panel opens from the wristband** the first time: the glass grows out of the logo on the wrist.
17. **Layer order:** a label born at the end of a line sits above the line.

## The library
`library/LIBRARY.aep` has 46 finished animations. Find the closest one in `library/INDEX.md`, watch its preview and copy the **movement**: curves, order, gaps. Text, colour and position come from your approved screen.
Copying a comp to another project? Bring the expression libraries with the same names (`library/Footage/kit_libs/*.jsx`), or the expressions break.
