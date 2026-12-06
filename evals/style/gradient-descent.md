# Style addendum: gradient descent (primary 2D reference)

3Blue1Brown, "Gradient descent, how neural networks learn". Clips at 0:30, 4:00, 9:00, and 15:00.

## Palette and encoding

- Background `#000000`. Framework is white to `#AAAAAA`, often by opacity.
- Blue `#58C4DD` is positive. Red `#FC6255` is negative or a high cost. Green `#83C167` is a low or good value. Yellow `#FFFF00` is the active highlight.
- Hue encodes sign. Brightness and opacity encode magnitude. White plus two or three active colors.

## Strokes

- Outlined circles around 2px. A fill's opacity is the magnitude. The radius does not wobble.
- Connections are about 1px. Opacity shows strength.

## Type and timing

- Computer Modern everywhere. Equations build with the narration. A term's color matches the picture.
- Write is 1–2 seconds. ShowCreation is 1–1.5 seconds. A replacement transform is about 1.5 seconds, ease-in-out. LaggedStart cascades. An indicate flash is 0.5–1 second.

## Camera and layout

- Mostly locked. A frame move is a zero-shake ease-in-out that reveals or isolates, then it stops.
- Hard cuts or short crossfades are allowed when a structural object carries over.
- Holds of 1–2 seconds. One focal motion at a time. The picture sits left or center, the equation on the right. Large braces and boxes group data.

## Moves

1. Grid unroll: 2D matrix to a 1D column, 1.5 seconds.
2. Isolate: dim the rest, optionally one smooth zoom, write the equation, about 2 seconds.
3. Layer cascade: lagged fills, about 0.5 seconds between layers.
4. Target highlight: a box, then indicate, about 1 second.
5. Braced list: the brace, then rows 0.15 seconds apart.
6. Value color: tween to red or green by a threshold, 0.5 seconds.
7. Panel slide: the diagram shifts left, a panel fades in from the right, 1.5 seconds.
8. Character pop: optional fade in from below.
9. Weight matrix: signed colors, fade in, then hold.
10. Training flicker: seeded recolor of connections, not a moving stroke.
