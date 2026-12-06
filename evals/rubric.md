# exPlain video rubric

Use this with the [judge prompt](judge/prompt.md). The written critique answers that prompt's eight questions, with timestamps. Then score the video from 1 to 10.

The first six scores are the judge prompt's grades, in the same words. Correctness is a seventh score for this repo: the judge prompt does not ask for it, and a storyboard check cannot see whether the picture lies.

A 5 is a competent slide. An 8 moves with the sentence and still leaves room on the screen. Do not award a 9 or a 10 for a correct diagram that sits still.

## Smoothness

How elements enter, move, and exit. Eased motion, stagger, anticipation, and overshoot score high. Linear fades, pops, and a dead hold while the voice continues score low.

## Elegance

Is the motion economical? One well-aimed move beats a crowd of effects. Hard cuts between every beat, and opacity-only fades, score low.

## Creativity

Does the explanation find a visual idea, or repeat one layout? A zoom from cell to helix, bars that become a curve, or a spike that travels the axon scores high. The same frame with a new caption scores low.

## Clarity

Can a viewer who missed a sentence still say what changed, and why? Labels are short. One idea occupies the frame.

## Narration sync

The visible change should be underway just before the word it illustrates, and it should land as that word arrives. A change that waits for the word, or that finishes long after it, scores lower.

## Visual design

Palette, type, and space. A restrained colorful scheme with a real margin scores high. Muddy fills, a tracked all-caps title glued to the top-left of every beat, and a footnote on every beat score low. Black or white is not required, and it is not worth points by itself. Math should look like math type.

## Camera stability

Watch the video in motion. A locked frame, or one smooth keyframed move that does not reverse, scores high. Handheld drift, noise, or a hold that jitters scores low. Stills cannot show this.

## Line crispness

Strokes and shapes are precise vectors. Wobble, roughen, or a hand-drawn curve scores low.

## Resemblance to 3Blue1Brown

Black field, Computer Modern, manim colors used for meaning, Write and Create timing, and one idea at a time. A rainbow palette or a shaky camera scores low even if the diagram is correct.

## Correctness

Claims in the narration and on screen match the storyboard's sources and checks. A schematic may simplify scale and timing if it says so. A wrong mechanism, a fake measurement, or a formula the algebra does not support scores low even when the motion is good.

## How to grade a render

1. Export with Kokoro when it loads, so the beat clock matches the speech.
2. Run [evals/judge/run_judge.py](judge/run_judge.py) when a video-model key is available. With no key, that script writes a contact sheet and frames and prints the prompt.
3. Read the contact sheet against the storyboard beats. Write the eight-part critique, then the seven scores. Keep the writeup in `evals/results/`.
