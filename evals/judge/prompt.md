# exPlain video judge prompt

The block below is the prompt used to review the owner's sample videos on 2026-12-05. Run it with a video-capable model and the video attached. Replace `{QUESTION}` and `{DOMAIN_NOTE}`.

`{DOMAIN_NOTE}` for math is: Are equations transformed in place (term morphing) or swapped? Leave `{DOMAIN_NOTE}` blank for other domains.

The six grades in the prompt are the ones in [the rubric](../rubric.md). The rubric adds a seventh score, correctness, which this prompt does not ask for. Fill that seventh score when you are scoring a storyboard this repo can check.

---

Describe what is happening in the attached video, in detail. Context: it should be an auto-generated narrated explainer video, about 1280x720, answering "{QUESTION}". It was made by exPlain, a pipeline where an LLM writes HTML/JS animated scenes driven by a timeline and narrated beat by beat by a TTS voice. Its author wants smooth, elegant, creative motion (not rigid), and a clean, minimal-but-colorful design.

After the description, give a frank motion-design critique with timestamps:

1. How elements enter, move and exit: easing (linear vs eased), whether things pop in or are choreographed, staggering, and anticipation or overshoot.
2. Camera: is there any zoom or pan, and is it smooth?
3. Transitions between beats or scenes: hard cuts vs morphs or continuity. {DOMAIN_NOTE}
4. Idle moments: does anything stay alive, or is the frame static while narration talks?
5. Sync of visuals to narration.
6. Composition, typography, the exact colors used (describe the palette and background), and visual hierarchy.
7. Anything that looks templated or repetitive across beats.
8. The top 5 concrete changes that would make it more elegant, like 3Blue1Brown or Kurzgesagt-quality motion.

Grade each of these from 1 to 10: smoothness, elegance, creativity, clarity, narration sync, and visual design.

Also verify the topic matches the question.
