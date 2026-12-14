# Style

## Structure of a video
1. **Opening, 10–16 s** (about 6 s in a video under a minute)**:** the hiker, 2–3 shots that continue one another, with the opening title on the first.
2. **The tablet trigger:** the voice-over asks a question, the hiker touches the wristband and the panel opens as the answer. In our timeline the first panel appears exactly 3.30 s after the wristband shot starts.
3. **Panels:** most of the video, usually 2–4 long sessions.
4. **Cutaways** back to the trail between sessions, never in the middle of a point.
5. **Closing shot, then the "Up next" card.**

No music: voice, ambience, the panel sounds and the end card's own sound. No maps, paper or notebooks.

Newer agreement for the next modules: the hiking opening runs up to the tablet trigger, at most two middle cutaways of up to 5 s each, and a short closing. Module 2 was made before that, so the example has longer trail scenes.

## The panel
- Always glass over the landscape, with the trail visible around it. Never full screen.
- Glass: x 160–1760, y 79–1001 (1600 × 922), corner radius 26, thin white border. Fine square grid every 80 px, almost invisible, plus a soft blue glow in the top-left corner.
- **Light:** `#F6F9FF` to `#E4EDFC`. **Navy:** `#081D46` to `#020E26`. The first panel is navy, because the hologram is navy.
- Light ↔ navy at most once per session, when the narration turns, and the hero stays on screen through it.
- `panels/taste.py` draws all of this. Don't recreate it.

## Colour
| Use | Value |
|---|---|
| Text on light / on navy | `#161E38` / `#F4F7FF` |
| Accent on light / on navy | `#2F6BFF` / `#6EA0FF` |
| Secondary text | `#54607E` |
| Profit, buy / loss, sell | `#16A05A` / `#E0353B` |
| Second product, when comparing two | `#7C5CE8` |
| Cost (coins) | `#F6C048` |

About 90 % of a panel is neutral. Give each colour one meaning and keep it for the whole video. In M2V9, blue is the cash CFD, purple is the forward CFD and gold is cost.

## Type
- Panels: **Manrope**. Title: Light 53.5 px, centred at the top (centre line y = 183 in the screens), key words in Medium and blue. The highlight is colour only: no box, pill or underline. Never green or red.
- Inside panels, stick to three sizes: 40 Bold for numbers, up to 30 SemiBold for labels, 28 SemiBold in chips. A hero number may go to 60 px (`p.number`). Labels stay horizontal.
- Disclaimer, about 22 px at the bottom: "Simplified example that does not include fees." Required on every screen with a worked example in money. Not needed when there are no amounts, as in M2V9.
- **Opening title**, on the landscape, no box, no line, no graphic:
  - "Module 2": Manrope Medium 46 px, white at 88 %, x 118, top y 84.
  - Title: Manrope Bold 104 px, white, x 116, two lines with tops at y 140 and 258.
  - A soft navy gradient in the top-left keeps it readable.
- **Up next card:** Poppins Bold. Made by `endcard/make_card.py`.

## Composition
1. **The hero is the noun of the sentence, as a concrete object.** A coin for cost, a calendar for expiry, the order ticket for spread. Not an abstract circle.
2. **The hero is the focus without taking over:** 25–40 % of the panel, with air around it. Blur the frame: you should still spot it within a second.
3. Three to seven elements, arranged in zones. One to three loose elements in an empty panel fails; so does a wall of boxes.
4. Every empty area above 20 % has a job: breathing room for the title, or the place where something will land.
5. **One hero stays while its content changes** about every 3 s. Cutting to a new card for each sentence is the most common mistake.
6. Three panels in a row never share the same composition. Change the side, the scale, the number of zones or the theme.
7. Cards and icons have body: soft shadow, light volume. Thin outline icons are only for support.
8. Icon and text inside a card are centred together, as one group.
9. Siblings have the same size, weight and colour. Keep 24 px between labels and from the edges.
10. Charts tell the story: Buy, Profit and Loss sit on the point they describe. A generic chart as decoration fails.
11. Premium, not childish: no fat rounded bars, toy objects or flat saturated colour.
12. Cover the text. Does the image still tell the sentence? If not, find a better image.
13. Swap the brand. Would the panel fit any video? Then redo it.

## Wording
- Text on screen comes from the script, literally. Supers are targeted, or full sentences where needed.
- All numbers come from the script or a simple example in it.
- Never suggest that the broker profits from the client's margin, and never promise results.

## Where the trail scenes meet the panels
These affect the edit; generating the footage is outside this kit.
- The hiker is the same everywhere: same clothes, one pole, "P" logo on the chest only, wristband on the left wrist only.
- Nothing appears in the scenery from one image to the next: no new path, fence or sign.
- Visible footage is never frozen. Stills used as placeholders get a slow push (`"push": 5`).
