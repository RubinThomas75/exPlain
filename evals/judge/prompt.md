# exPlain video judge prompt

The block below is the prompt used to review the owner's sample videos on 2026-12-05. Run it with a video-capable model and the video attached. Replace `{QUESTION}` and `{DOMAIN_NOTE}`.

`{DOMAIN_NOTE}` for math is: Are equations transformed in place (term morphing) or swapped? For product, it overrides the black-background 3Blue1Brown visual target with the light-canvas product-flow style (neutral light ground, white cards, sans-serif hierarchy, one product-blue accent, persistent spatial anchors, and silent-first clarity). Leave `{DOMAIN_NOTE}` blank for other domains.

The six grades in the prompt are the ones in [the rubric](../rubric.md). The rubric adds a seventh score, correctness, which this prompt does not ask for. Fill that seventh score when you are scoring a storyboard this repo can check.

---

Watch the attached video in full, in motion, from the first frame to the last. Do not score from a contact sheet or from stills. Context: it should be an auto-generated narrated explainer video, about 1280x720, answering "{QUESTION}". It was made by exPlain, a pipeline where an LLM writes HTML/JS animated scenes driven by a timeline and narrated beat by beat by a TTS voice. The target style is 3Blue1Brown: a locked camera, crisp vectors, Computer Modern, and the manim palette on black.

After the description, give a frank motion-design critique with timestamps:

1. How elements enter, move and exit: easing (linear vs eased), whether things pop in or are choreographed, staggering, and anticipation or overshoot.
2. Camera: is the frame locked except for a deliberate smooth keyframed move? Any shake, drift, or handheld motion during a hold is a failure. Say so with timestamps.
3. Transitions between beats or scenes: hard cuts vs morphs or continuity. {DOMAIN_NOTE}
4. Idle moments: does anything stay alive, or is the frame static while narration talks?
5. Sync of visuals to narration.
6. Composition, typography, the exact colors used (describe the palette and background), and visual hierarchy.
7. Anything that looks templated or repetitive across beats.
8. The top 5 concrete changes that would make it more elegant, like 3Blue1Brown or Kurzgesagt-quality motion.

Grade each of these from 1 to 10: smoothness, elegance, creativity, clarity, narration sync, and visual design.

Also grade these from 1 to 10: camera stability, line crispness, and resemblance to 3Blue1Brown.
Camera stability is 1 when the frame jitters or wanders during a hold, and 10 when it is locked or makes one smooth keyframed move.
Line crispness is 1 when strokes wobble or look hand-drawn, and 10 when vectors are clean.
Resemblance to 3Blue1Brown covers the black field, Computer Modern, manim colors used for meaning, Write and Create timing, and one idea at a time.

Also verify the topic matches the question.
