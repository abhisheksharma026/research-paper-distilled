# The explainer video

A narrated, captioned explainer video, drawn with Manim in the style of a 3Blue1Brown video. Intake decides whether to make one and what it is built from (`references/intake.md`, "What to make"). The source rules in `references/core.md` apply to every sentence of narration and every caption.

## 1. Tools: check, never install unasked

The video needs `ffmpeg`, Manim Community in its own Python virtual environment, and optionally LaTeX. Check all three before the storyboard: `command -v ffmpeg`, `<venv>/bin/manim --version`, `command -v latex`. If one is missing, name it and ask before installing. Never pipe a downloaded installer into a shell: give the user the command to run.

Without LaTeX, the scene draws every formula with `Text` and Unicode (μ σ ε ∂ × −). Say so at delivery.

## 2. The source

- **From the distilled guide:** read the sections the video covers, and reuse their running example and worked numbers. They are already checked.
- **From the paper:** run `scripts/extract_pages.py` and read only the pages the storyboard covers. Compute every number with code. Each claim is as strong as its page, with its conditions.

Either way, check each narration sentence against its source before making the audio.

## 3. The storyboard: one question, answered

A clip is a whole story, not a list of facts:

1. **Hook:** one question the clip answers, spoken over the title card. Draw the question as well: a small picture of the mechanism, with a "?" on the part the clip explains. A title alone leaves the screen empty.
2. **Body:** the setup, the problem, the idea, a worked example with real numbers, and the payoff.
3. **Close:** answer the hook in one or two sentences, on the hook's own picture with the answer now drawn in, then fade to black.

Never end on a caveat. A limit goes before the close. For example, a clip on a thermostat opens with "How does a heater know when to stop?" and closes by answering it, not with "One limit: the sensor can lag."

**Show, then name.** Start concrete: a specific example and real numbers come before the general formula. Give each key idea a picture that moves, not only a formula. For example, show a change of variable by moving a cloud of sample points, and a slope by nudging one input and watching the output move. When the source has a figure that contrasts two cases, show it once, at the turning point.

**Length.** A summary of a whole paper takes about two minutes: about 300 words of narration at 170 words per minute. One idea takes 60 to 100 seconds. One idea per sentence, at most 25 words.

**The lines file.** Write the storyboard as `LINES.json`, one entry per sentence: `{"beat": N, "say": ..., "cap": ...}`. `say` spells symbols as words ("sigma", "minus 0.5") so the voice reads them; `cap` shows the symbols ("σ", "−0.5"). Add a one-line visual plan for each beat.

*Gate: the user approves the storyboard before any audio or build.*

## 4. Narration

Run `python3 -I scripts/make_narration.py LINES.json VIDEO_DIR`. It writes one WAV per sentence and `manifest.json` with each sentence's length. The scene's timing comes from that manifest.

The macOS system voice is the default. Name one voice with `--voice` and keep it for every version of the clip, so the versions compare. A premium system voice, downloaded in System Settings and named with `--voice`, sounds better at no cost. A cloud speech service sends the whole script to its provider, so ask first.

## 5. The build: the strongest model plans, a light model builds

- **The strongest model** writes the storyboard and the build brief, and checks the frames.
- **A light model** writes the scene and runs the render-and-fix loop. A failed render prints the exact error, so the loop corrects itself. The model is `models.video_builder` in the config; when it is missing, use the lightest model the agent tool lists, and say so.

**Start from the two assets.** Fill in `assets/video_brief.md`. Copy `assets/video_scene.py` into the video folder, with a `manim.cfg` that holds `[CLI]` and `disable_caching = True`. The base scene does the timing:
- it adds each sentence's sound and caption;
- it runs each step until the next one starts, keeping every sentence on the manifest's clock in whole frames;
- it refuses a still gap longer than 1 second at a sentence's start or end;
- it refuses an animation built before it plays.

The brief adds only what is specific to the clip: whether LaTeX exists, the colours, and the beat-by-beat plan with a cue phrase for each step.

**The picture moves while the voice speaks.** Each element moves or is highlighted when the voice names it. A step's cue phrase sets its start, at (characters before the phrase ÷ characters in the sentence) × the sentence's length. A long sentence needs several steps, because one step stretched over several seconds changes too slowly to see. A clip that animates in its first second and then holds a still picture reads as frozen.

**Manim pitfalls.** Two `.animate` calls on one object, built before either plays, share one target, so a slider that should go up and back does not move at all. An animation built on an object that an earlier step replaced puts the old object back on screen. The base scene prevents both by taking each step's animations as a function. One pitfall stays with the builder: when a group was assembled part by part, fade out each part, because fading the group leaves its parts on screen.

**Turn off Manim's cache.** Put a `manim.cfg` in the video folder with `[CLI]` and `disable_caching = True`. Manim adds no sound while it is skipping a cached animation, so a second render silently drops narration.

**Follow-up rounds go to the same builder agent** (SendMessage), never a new one. A new agent costs about 60,000 tokens before it starts. A fix of a few lines costs less to make directly than through another builder round. Each new version of a clip goes in its own folder (`v2/`, `v3/`), so the user can compare versions.

## 6. Checks

1. **Audio:** `python3 -I scripts/check_audio.py manifest.json media/videos/<file>/<quality>/<Scene>.wav`. Every sentence must be present, whole, in order and not overlapping the previous one. Check Manim's uncompressed mix: the compressed audio in the video matches less well.
2. **Motion:** `python3 -I scripts/check_motion.py VIDEO --max 2.0 --skip-end SECONDS`. No still picture may last longer than 2 seconds. `--skip-end` is the final black plus 0.2 seconds; the fade before it is motion. The builder runs this check and the audio check itself, on the draft and on the final.
3. **Frames:** take one frame near the end of each beat and tile them into one sheet, for example `ffmpeg -pattern_type glob -i 'frames/beat*.png' -vf scale=800:-1,tile=2x4 sheet.png`. The strongest model views the sheet. Look for overlapping text, numbers that cover operators, labels that cross a curve, and anything outside the frame or on a caption. Read each label as a claim: an axis label says which quantity depends on which, and a value shown during a slider must be the value the formula gives. Send the fixes to the builder, render again, then check the changed beats and the audio again.
4. **Claims:** check every caption against the source, by the rules in `references/core.md`.

## 7. Delivery

Put the video at `<output folder>/<Paper-Title>/video/<topic>.mp4`, with `LINES.json`, `manifest.json`, the scene file and the brief beside it. Report the length, the audio check, which frames were checked, which model built the scene, and the tokens used. Say whether the formulas are LaTeX or plain text.

## Sources for the storyboard rules

- 3Blue1Brown, the Summer of Math Exposition guidance and FAQ: concrete before abstract, substance before polish (https://www.3blue1brown.com/faq/, https://3blue1brown.com/blog/some1). A hook can be "a single picture that asks a question" (AMS Notices profile, https://www.ams.org/notices/202210/rnoti-p1789.pdf).
- R. E. Mayer, research-based principles for multimedia instruction: temporal contiguity (picture and narration at the same time), signaling (highlight what is named), coherence (cut decoration), segmenting (short pieces), voice (a human voice teaches better than a machine one) and redundancy (narration plus identical on-screen text can reduce learning, so offer captions as a track the viewer can turn off when the player allows it). https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf
