# 3Blue1Brown style spec (short)

From a full-video breakdown of a 3Blue1Brown short. Secondary to the flat 2D films, and still the rule for crispness and a locked camera.

## Observed

- Background: pure flat `#000000`.
- Palette: white `#FFFFFF` axes and labels, grey `#888888` reference geometry. Subjects use saturated manim colors: blue `#58C4DD`, red `#FC6255`, yellow `#FFFF00`. A label matches its geometry.
- Strokes: flawless vectors. Axes about 2–3px at the short's frame, wireframes thinner. Math and axes are never hand-drawn.
- Type: Computer Modern for math and text.
- Appearance: FadeIn, Create, and Grow, with manim's `smooth` rate. No linear pops.
- Camera: static until a move is doing a job. Zero shake, drift, or handheld motion.
- Holds of 1–2 seconds. Emphasis by isolation. Generous black space. Fade out what is finished.

## Rules

1. Flat `#000000` background.
2. Computer Modern for everything.
3. Crisp vector geometry.
4. Labels anchored to their geometry and colored to match.
5. White and grey for axes and reference shapes.
6. One or two saturated colors for the focus.
7. `smooth` on every appearance and move.
8. Hold still after introducing something.
9. Camera moves only as an explicit eased keyframe. Otherwise the camera is locked.
10. Fade out old labels and geometry before the next idea.

## Anti-patterns

- Camera noise, wiggle, or handheld drift.
- Roughen, jitter, or wobble on geometry.
- Stale clutter.
- Linear easing.
- Rainbow palettes.
