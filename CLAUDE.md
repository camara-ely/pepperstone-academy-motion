# Pepperstone Academy motion kit: instructions for Claude

You make motion graphics for Pepperstone Academy explainers. The client approved this style. Your job is to make new videos that look like they came from the same hand as `reference/M2V9_approved_480p.mp4`, not to invent a new look.

## Before any work, read
1. `docs/STYLE.md`: what a panel looks like and what is forbidden.
2. `docs/MOTION.md`: curves, timings, what may and may not move.
3. `docs/SCREENS.md` when drawing screens; `docs/BUILD.md` when using After Effects; `docs/QA.md` before showing anything.
4. Look at the images, not only the text: `reference/M2V9_screens.jpg`, then the previews in `library/previews/` that match what you are about to animate.

## Workflow: do not skip or reorder
1. **Plan.** Per scene: the sentence, the hero object, what causes what, how it leaves. Show it to the user and wait.
2. **Screens.** Python, one per idea (`<id>.png` + `<id>.layout.json`). Show one contact sheet. **Wait for an explicit approval.**
3. **Timing.** `video.json`, then `python3 pipeline/build.py check`. Fix until `ERROS (0)`. Read the spoken words beside every screen.
4. **After Effects.** `cards`, `new`, `open`, `build`, `polish`, `render`.
5. **Check.** `pairs`, `sheet` on every glass transition, `draft`. Look at every image yourself.
6. **Show the user** what changed and what you did not verify.

## Rules that are easy to break
- **Design is never born in After Effects.** A missing or wrong element goes back to the Python screen, gets approved, and is imported again. After Effects only animates.
- **Change the source, not the result.** Edit `video.json` or the screens and run `build` again. `build` deletes and recreates everything it made, so hand edits are lost. A per-video fix goes in `polish.py` (timeline) or `polish.jsx` (After Effects), next to `video.json`.
- **On-screen text is literal.** It comes from the script, word for word, with the script's numbers. Supers are targeted, or full sentences where the sentence is needed. Never invent a number or a claim.
- **Every element has an exit.** Nothing pops off.
- **Text and titles never bounce.** Boxes, chips and glass bounce about 1 %.
- **Never overwrite a version that was sent.** Raise `version`.
- **One After Effects script at a time.** Before saving or closing, check that the open project is the one you are working on.
- **Report honestly.** Say what you measured, what you only saw in a still frame, and what you did not check.

## Commands
`python3 pipeline/build.py <step> path/to/video.json` (run without arguments for the list). First run on a new machine: rebuild `example/M2V9` and compare it with the reference before starting real work.

## Language
Field names in `video.json` are English. The internals (layout files, timelines, ExtendScript, log messages) are Portuguese: see `docs/GLOSSARY.md`. `ERRO` = error, `AVISO` = warning, `pronta` = finished animating in.
