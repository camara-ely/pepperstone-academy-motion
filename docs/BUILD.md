# Build

## Folder of a video
```
my_video/
  video.json      what happens and when
  vo.wav          final voice-over
  words.json      [[seconds, "word"], …]
  panels/         screens.py + PNG + layout.json
  stills/         trail images or clips (JPG, PNG, MP4)
  polish.py       optional: adjusts the timelines before After Effects
  polish.jsx      optional: adjusts the project after every build
```
`build/`, `project/` and `renders/` are created for you.

## Voice-over
```
python3 pipeline/vo.py analisar vo.wav        # prints words with times, silences and loudness; writes nothing
python3 pipeline/vo.py montar vo.json         # writes the final WAV and <name>_palavras.json
```
Point `words` in `video.json` to that `_palavras.json`. `vo.json` lists the pieces in order:
```json
{"base": "vo.wav", "saida": "vo_final.wav",
 "pecas": [["pausa", 1.4], ["base", 0, 11.5], ["take", "new_line.wav", 0.03, 7.73], ["pausa", 0.35], ["base", 19.2, null]]}
```
- `base`: from second, to second of the main VO (`null` = end). `take`: file, start and end of the speech in it. `pausa`: silence in seconds. A finished VO is just `[["base", 0, null]]`.
- The voice always starts at second 0 of the video; for a later start, begin with a `pausa`.
- Trail ambience is not a separate track. Mix it into the WAV if you want it. The automatic check does not complain about a fully silent passage.

Cut only inside silences. It needs `whisper-cli` and the model `ggml-large-v3-turbo-q5_0.bin` in `pipeline/models/` (or set `WHISPER_MODEL`).

## video.json
Paths are relative to the file. Times are seconds of the VO.

| Field | Meaning |
|---|---|
| `video`, `version` | name of the project and of the files: `M2V9_r1` |
| `vo`, `words`, `screens`, `build_dir`, `project_dir` | paths |
| `duration`, `end_card` | total length, and when the end card starts. The card lasts 7.29 s |
| `title` | `module` and `lines` (two). Position, font and timing are fixed. `"gradient": "strong"` for a bright sky |
| `up_next` | title of the next video. Two strings allow two lines |
| `tablet_trigger.in` | start of the wristband shot. **The first panel's `in` must be 3.30 s later** |
| `brolls[]` | `name`, `file`, `in`, `out`, `transition`: `cut`, or `glass` after a panel. `push`: % of slow zoom, for stills. `start_at`: first second of a clip |
| `panels[]` | `name`, `in`, `out` (when the glass **starts** to leave; it takes 0.75 s), `screens`, `broll_behind` (required from the second panel on) |
| `panels[].screens` | `"A1"` for the first, then `["A2", 21.04]`, `["A2", "funding"]` (first time the word is said after the previous screen) or `["A2", "funding#2"]` |
| `panels[].slide` | list of groups that travel when they move. Needed with `swaps: "clean"`, which otherwise makes small pieces (under 420 × 140 px) that move more than 60 px vanish and reappear |
| `panels[].pulses` | `{"group": "cash cfd", "t": 112.9}` for a still moment |
| `triggers` | `{"B4a": {"funding": 35.5}}`: that group enters on that second or word. Use the exact group name from the `.layout.json`. A chip has its own: group `higher` with the chip "Higher" becomes `higher · chip Higher` |
| `swaps: "clean"` | what leaves is gone before the new piece arrives. Use it in new videos. Leave it out when `polish.py` already handles the exits, as in the M2V9 example |
| `legal_lines` | replaces the first paragraph of the end card's legal text (at most two lines) |
| `previous` | earlier render, to compare in the automatic check |

A trail shot before a panel ends exactly when the panel enters. One after a panel starts 0.25 s after the panel's `out`.

## Steps
```
B() { python3 pipeline/build.py "$@"; }; V=my_video/video.json
B check  $V      # until ERROS (0)
python3 my_video/polish.py   # only if you have one
B cards  $V      # end card
B new    $V      # copies the template
B open   $V
B build  $V
B polish $V      # runs polish.jsx, if there is one
B render $V
B pairs  $V      # approved screen above, video below
B sheet  $V 44 50   # frames of a passage: look at every glass transition
B draft  $V      # 480p, −16 LUFS, automatic report
B close  $V
```
`all` runs the sequence through `draft`. A draft you never sent can be deleted and rendered again; once sent, raise `version`. After changing `video.json`, repeat from `check`. `build` starts over each time, so it is safe to repeat.

`check` prints, for each screen, when it enters, when it is ready and what is being said. Read that column in full: a screen on the wrong sentence costs nothing to fix here.
- *"parado … passa de 4 s"*: nothing moves for over 4 s. Add a state or a pulse.
- *"só fica pronta em …"*: the screen finishes late. Enter earlier or merge two screens.

## What the engine does not do
These need `polish.py`, `polish.jsx` or a library comp:
- a chart line that keeps growing across screens as one path (see `example/M2V9/polish.py`);
- coins flying or falling, seesaws, 3D swaps;
- a set of pieces leaving as one group (see `example/M2V9/polish.jsx`).

## Writing a polish.py
It edits `build/timeline/<panel>.timeline.json`. Each track (`trilhas`) has `D` (the drawn object), `entra`, `fim` and `chaves`, a list of `[channel, keys]`. Each key is `[time, value, curve]`.
- Channels: `op` opacity, `sc` scale, `geo` position and size, `dxy` offset, `trim` Trim Paths, `rot` rotation, `mascx` mask edge.
- The curve belongs to the stretch **after** that key: `N`, `A`, `O`, `H` (hold) or `L`. `L` makes both sides of its key linear, so give it to every key of a sampled movement.
- An opacity of `null` means the object's own opacity.

Two things it often has to fix:
- A card slides and a piece inside it exists on only one of the two screens: that piece stays behind. Give it the card's `geo` movement.
- A card outlives its contents: give the card and everything in it the same exit time.

## After Effects traps
1. One script at a time. If a run dies, delete `pipeline/_run/_lock`.
2. `EMPTY STATUS` means After Effects is busy or a dialog is open. Look at the app before retrying.
3. Render at full resolution. At half, text in PNG layers gets thin and jagged.
4. Turning a layer's eye off does not mute it. Use `audioEnabled = false`.
5. In ExtendScript, `"text" + error` throws and hides the real error. Use `RV.err(e)` and `String(v)`.
6. Adding an effect, shape or mask invalidates references to that group. Fetch it again.
7. Moving the only key of a Time Remap turns it off.
8. `Reduce Project` deletes the `*lib.jsx` items, because they are only used inside expressions.
9. Files in Google Drive or Dropbox may not be downloaded yet, and the render comes out silent or black. Work from a local folder.
10. The render uses the output template "H.264 - Match Render Settings - 40 Mbps". If yours is missing, change the name in `pipeline/render.jsx`.

Settings: `AE_APP` (After Effects path), `FFMPEG` and `WHISPER_MODEL` are environment variables.
