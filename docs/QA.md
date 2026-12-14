# Check before showing

`build.py draft` writes an automatic report (`renders/qa/…/relatorio.md`): black frames, edges, silence, loudness, still passages. Passing it is not enough; it once missed a whole missing background. Look at the images.

A "dark edge" alarm over a dark sky or a shadow can be false: measure the frame before deciding. "Noise in the pauses" is almost always real: some layer has its audio on.

## Look at every frame of these
- All the `pairs`: is the video equal to the approved screen?
- Every glass in and out (`sheet` with a 2–3 s range).
- Every moment where one screen becomes another.

## What people caught after we thought it was done
1. A line drawn twice, one over the other.
2. A piece born underneath another, or cut by a line.
3. The background behind the glass moving or jumping mid-panel.
4. A needle that shrinks as it turns; a bar that detaches from its axis.
5. Something arriving before its cause: the chip before the line, the title before the voice.
6. On-screen text that differs from the script by one word.
7. Sibling texts with different weight, size or colour.
8. An icon left behind when its circle moves.
9. A piece that vanishes in one frame.
10. A rounded end that turns square in one frame.
11. An old title still visible under the new one.

## Pass or fail, per panel
- One clear focus. The hero takes 25–40 % of the panel.
- Different composition from the two panels before it.
- Text matches the script; numbers come from the script.
- Readable at 480p.
- Aligned, 24 px of air, groups centred.
- Every movement has a cause and an exit; nothing above about 101 % scale.
- Nothing still for more than 4 s.
- The picture tells the sentence with the text covered.

Three or more failures: go back to the screen, not to After Effects.

## Sound
−16 LUFS, true peak at most −1.5 dB. No music. Transcribe the render and compare it with the script.

## When you report
Separate what you measured, what you saw in stills and what you did not check. Someone still has to watch it with sound.
