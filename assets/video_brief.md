# Build brief: <topic> (<about N seconds>)

Fill every `<...>` before sending. `references/video.md` says how each part is chosen.

Folder: `<absolute path of the video folder>`. It holds `manifest.json` and `narration/` (from `scripts/make_narration.py`), `manim.cfg` (caching off; keep it) and `video_scene.py` (the base scene; do not edit it).

You may write only `<scene>.py`, files under `media/` and `frames/`, and `<topic>.mp4`. Install nothing.

## Hard constraints

- Manim Community `<version>`, run as `<venv>/bin/manim`. LaTeX is `<installed | not installed>`. Without LaTeX, never use `MathTex`, `Tex`, `DecimalNumber`, `Integer`, `Variable`, `Matrix`, `BraceLabel`, `include_numbers=True`, `add_coordinates()` or `get_axis_labels()`: each one calls LaTeX. Every label is then `Text` with Unicode. For a number that changes, use `always_redraw(lambda: Text(f"{tracker.get_value():.2f}", ...))`.
- Subclass `NarratedScene` from `video_scene.py`. Read its docstring first. Call `self.sentence(n, *steps)` once for each manifest entry, in order, and end with `self.finish()`. Each step is `(cue, seconds, make)`, and `make` is a function, such as `lambda: [FadeIn(x)]`.
- The base scene draws each caption at y = −3.35. Keep everything else between y = −2.7 and 3.6, inside x = ±6.8. Nothing may overlap a caption or leave the frame.
- Colours, the same in every beat: `<symbol: colour, one per line>`.
- When a group was assembled part by part, for example with one `ReplacementTransform` per part, fade out each part: fading the group leaves its parts on screen.

## The picture moves while the voice speaks

- Each element moves or is highlighted when the voice names it: give that phrase as the step's cue.
- A long sentence needs several steps. One step stretched over several seconds changes too slowly to see.
- Fill time with signals tied to the words, such as `Indicate`, `Circumscribe` or a slow move of the thing named. Never add motion for its own sake.

## The beats

<For each beat: its sentence numbers, what appears, and on which phrase. Give exact positions, sizes and values, and the frames worth checking.>

## Loop

1. Draft: `cd <folder> && <venv>/bin/manim -ql --media_dir media <scene>.py <Scene>`. Fix every error.
2. Run both checks on the draft, and fix until both pass:
   - `python3 -I <skill>/scripts/check_audio.py manifest.json media/videos/<scene>/480p15/<Scene>.wav`
   - `python3 -I <skill>/scripts/check_motion.py media/videos/<scene>/480p15/<Scene>.mp4 --max 2.0 --skip-end <final black + 0.2>`
3. Final: render with `-qh`, run both checks on the `1080p60` files, and copy the video to `<topic>.mp4`.
4. Frames: one near the end of each beat into `frames/beatN.png`, plus `<frames in the middle of moving beats>`. Take times from the cumulative `seconds + 0.4`.

Budget: about 30 tool calls. Write the scene in one Write, then fix with small edits. Do not view the frames.

Reply in at most 80 words: whether both checks pass on the final, the length, and anything in the plan you could not do.
