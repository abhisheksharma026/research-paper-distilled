"""A base scene for a narrated explainer clip: one sentence at a time, each with its sound, its caption and
animations that fill its whole slot.

Copy this file into the folder that holds manifest.json (from scripts/make_narration.py), then subclass NarratedScene
and call self.sentence(n, *steps) once per manifest entry, in order, from construct(). Each step is a tuple
(cue, seconds, make):
- cue: None, or a phrase from the sentence's "say" text. The step starts when the voice reaches that phrase,
  estimated as (characters before the phrase / characters in the sentence) x the sentence's length.
- seconds: the step's run time, or None on the last step for the rest of the sentence.
- make: a function that returns the step's animations. It is called when the step plays, never earlier. Two
  `.animate` calls on one object, built before either plays, share one target, so the object does not move. An
  animation built on an object that an earlier step replaced puts the old object back on screen.
Each step runs until the next one starts, and the caption fades in until the first step starts, so the picture keeps
moving while the voice speaks. A step stretched over several seconds changes too slowly to see: give a long sentence
more steps. The helper raises an error when the steps overrun the sentence, or leave a still gap longer than
MAX_CLOSING_WAIT at its start or end, which a viewer reads as a frozen video. Sentence ends sit on the manifest's clock in whole frames, so nothing drifts.
"""
import json
import os

from manim import BLACK, DOWN, WHITE, FadeIn, FadeOut, Rectangle, Scene, Text, VGroup, config

GAP = 0.4                  # the silence after each sentence, as make_narration.py plans it
MAX_CLOSING_WAIT = 1.0
CAPTION_Y, CAPTION_SIZE, CAPTION_WIDTH, CAPTION_FADE = -3.35, 26, 12.5, 0.2
FOLDER = os.path.dirname(os.path.abspath(__file__))


class NarratedScene(Scene):
    def setup(self):
        with open(os.path.join(FOLDER, "manifest.json"), encoding="utf-8") as fh:
            self.manifest = json.load(fh)
        self.cap = None
        self.next_sentence = 1

    def cue_time(self, n, phrase):
        say = self.manifest[n - 1]["say"]
        at = say.lower().find(phrase.lower())
        if at < 0:
            raise ValueError(f"sentence {n}: the phrase {phrase!r} is not in its spoken text")
        return at / len(say) * self.manifest[n - 1]["seconds"]

    def sentence(self, n, *steps):
        if n != self.next_sentence:
            raise ValueError(f"sentence {n} played out of order; sentence {self.next_sentence} is next")
        self.next_sentence += 1
        entry = self.manifest[n - 1]
        total = entry["seconds"] + GAP
        plan, cursor = [], CAPTION_FADE
        for cue, seconds, make in steps:
            if not callable(make):
                raise TypeError(f"sentence {n}: pass a function that returns the animations, not the animations")
            start = cursor if cue is None else max(cursor, self.cue_time(n, cue))
            length = total - start if seconds is None else seconds
            plan.append([start, length, make])
            cursor = start + length
        lead = plan[0][0]  # the caption fades in until the first step starts
        if lead - CAPTION_FADE > MAX_CLOSING_WAIT + 1e-6:
            raise ValueError(f"sentence {n}: nothing moves for {lead - CAPTION_FADE:.2f} s before its first step; "
                             f"add a step before that cue")
        for current, following in zip(plan, plan[1:]):
            current[1] = max(current[1], following[0] - current[0])  # run until the next step starts
        closing = total - (plan[-1][0] + plan[-1][1])
        if closing < -1e-6:
            raise ValueError(f"sentence {n}: the steps need {total - closing:.2f} s; the slot is {total:.2f} s")
        if closing > MAX_CLOSING_WAIT + 1e-6:
            raise ValueError(f"sentence {n}: a closing wait of {closing:.2f} s would look frozen; "
                             f"spread the steps across the sentence")
        plan[-1][1] += closing
        fps = config.frame_rate
        begin = sum(e["seconds"] + GAP for e in self.manifest[: n - 1])
        frames = [max(1, round(length * fps)) for length in [lead] + [p[1] for p in plan]]
        frames[-1] = round((begin + total) * fps) - round(begin * fps) - sum(frames[:-1])
        if frames[-1] < 1:
            raise ValueError(f"sentence {n}: the last step has no time left")
        self.add_sound(os.path.join(FOLDER, entry["audio"]))
        self.caption(entry["cap"], frames[0] / fps)
        for (_, _, make), count in zip(plan, frames[1:]):
            self.play(*make(), run_time=count / fps)

    def caption(self, text, seconds=CAPTION_FADE):
        """Swaps in the sentence's caption, over the given time."""
        lines = VGroup(*[Text(part, font_size=CAPTION_SIZE, color=WHITE) for part in split_lines(text)])
        lines.arrange(DOWN, buff=0.15)
        box = Rectangle(width=lines.width + 0.4, height=lines.height + 0.2, stroke_width=0,
                        fill_color=BLACK, fill_opacity=0.6)
        new = VGroup(box, lines).move_to([0, CAPTION_Y, 0])
        fades = [FadeIn(new)] if self.cap is None else [FadeOut(self.cap), FadeIn(new)]
        self.play(*fades, run_time=seconds)
        self.cap = new

    def finish(self, fade=1.5, black=1.0):
        """Fades everything out after the last sentence, then holds black."""
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=fade)
        self.wait(black)


def split_lines(text):
    """One line, or two lines of about equal length when one would be wider than the caption area."""
    if Text(text, font_size=CAPTION_SIZE).width <= CAPTION_WIDTH:
        return [text]
    words = text.split(" ")
    cut = min(range(1, len(words)), key=lambda k: abs(len(" ".join(words[:k])) - len(" ".join(words[k:]))))
    return [" ".join(words[:cut]), " ".join(words[cut:])]
