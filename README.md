# Pepperstone Academy motion kit

Everything we use to make the Module 2 motion graphics: the rules, the panel kit, the After Effects template, the animation library and one finished video you can rebuild from scratch.

You don't need to read all of it. Open this folder in Claude Code and ask for what you want. Claude reads `CLAUDE.md` by itself and follows the same steps we do.

## See it first

| What | Where |
|---|---|
| Finished video made with this kit | `reference/M2V9_approved_480p.mp4` |
| All its panels on one sheet | `reference/M2V9_screens.jpg` |
| 46 ready animations, one short clip each | `library/previews/` (list in `library/INDEX.md`) |
| Opening titles | `reference/opening_titles_M2.jpg` |

## How a video is made

1. **Script and voice-over.** The final VO, with the time of every word.
2. **Screens.** Claude draws one still image per idea in Python: 1920×1080 PNGs. Nothing is animated yet, so changes are cheap.
3. **Approval.** You look at the sheet with all the screens and correct it. This is the step that decides the quality.
4. **Timing.** Claude ties each screen to a word of the VO and checks it without opening After Effects.
5. **After Effects.** A script imports the approved screens as editable layers and animates them with our curves.
6. **Check.** Automatic report, then screen-by-screen comparison, then a person watches it.

## Set up (once)

1. Install **After Effects 2027**. The project files were saved in 2027 and older versions may not open them.
2. In After Effects: *Settings › Scripting & Expressions › Allow Scripts to Write Files and Access Network*.
3. Install the two fonts in `fonts/` (Manrope and Poppins).
4. In a terminal:
   ```
   brew install ffmpeg whisper-cpp node
   pip3 install -r requirements.txt
   ```
5. Clone or unzip this repository into a local folder. Not inside Google Drive, Dropbox or iCloud.

**Mac or Windows?** Tested on Mac only. The screens, timing and checks are plain Python. The After Effects step has a Windows path that nobody has run yet; ask your Claude to test it on the example first.

## Test it: rebuild our video 9

```
python3 pipeline/build.py all example/M2V9/video.json
```

It opens After Effects, builds the whole video and renders it. Compare `example/M2V9/renders/` with `reference/M2V9_approved_480p.mp4`. If they match, your machine is ready.

## Start a new video

Open this folder in Claude Code and paste:

> Read CLAUDE.md. I want to make the motion graphics for [video name]. The script is [file] and the voice-over is [file]. Follow the workflow: first show me the plan by scene, then the screens on one sheet. Don't open After Effects until I approve the screens.

Not using After Effects? `motion/` has the same curves and timings as a JSON file and as JavaScript, for Remotion or HTML.

## What's in each folder

| Folder | What it is |
|---|---|
| `docs/` | The rules: style, motion, screens, build, checks |
| `panels/` | The Python kit that draws the screens |
| `pipeline/` | Timing, After Effects scripts, the template project, automatic check |
| `library/` | After Effects project with 46 ready animations |
| `motion/` | Curves and timings for any tool |
| `endcard/` | "Up next" card |
| `example/M2V9/` | A complete video: VO, screens, stills, `video.json` |
| `reference/` | Approved results to compare against |

The code was written in Portuguese, so some function and layer names are too. `docs/GLOSSARY.md` translates them, and Claude handles them fine.

Made for Pepperstone Academy work. The brand assets, voice-over and footage belong to their owners and are not licensed for other uses.
