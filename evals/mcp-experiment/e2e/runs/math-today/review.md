# Review of video-cut1.mp4

Duration 104.867 seconds, inside 90–150. Narration stays. Kokoro `af_heart` spoke the eight beats. Frames were sampled about every 15 seconds (around 7s, 22s, 37s, 52s, 67s, 82s, and 97s) and checked against the beat clock.

The square, the 0-to-1 line, and the two curves tell the same story: partial sums `1/2`, `3/4`, `7/8`, `15/16`, `31/32`, and at ten pieces `1023/1024`, with leftover `1/1024 < 1/1000`. The closed forms on the graph match those values. No finite picture lands on 1.

## What the frames show

Around 7s the outline of one square is drawn and held. The right half of the frame is empty, which is acceptable on that beat: nothing else has been introduced.

Around 22s the quarter cut is the picture that should be there. The left half is blue and labeled `1/2`. The new piece is green and labeled `1/4`. The empty rectangle under it is the same shape, outlined in yellow, labeled `1/4`, with a "left over" leader. The blue dot on the line sits at three quarters and the yellow gap runs to 1. The phrase "Half of what remains" is a short serif line, not a tracked caption glued to the corner.

Around 37s the fifth piece is in place and the line is at `31/32`, but the quarter, the eighth, and the sixteenth have disappeared. They were painted the same blue as the first half, with no seam, so the square reads as one blue block plus a speck of green and black. A viewer who looks only at the square cannot see that those pieces are still there. The same merged field is still there around 52s and 62s, beside an equation that is otherwise right: `1 - 1/2^n`, braced, with the column `1/2`, `3/4`, `7/8`, `15/16`.

Around 37s the words "partial sum" sit on top of the denominator of `31/32`.

Around 67s the square has parked in the top right, the axes are up, and the blue curve `1 - 2^{-x}` has drawn toward the white line at 1. The yellow leftover curve has not started, which matches its later sentence. Around 82s both curves are on screen, the dot is out at `n = 10`, and `1/1024 < 1/1000` is readable. The word "leftover" sits on the yellow stroke instead of in the open gap between the curves.

Around 97s the square is back and the sum `1/2 + 1/4 + 1/8 + … → 1` is written across its top edge. The arrow and the denominators touch the border.

The camera does not drift. Strokes are vectors. The graph is sampled from the closed forms, not drawn by hand. Motion eases: the cuts grow, the square parks and returns, the curves draw on. Holds after a cut are real, and the right side of the early beats is sparse, but the merged fill is the failure that hides the idea.

## Fixes

1. Around 37s, each painted rectangle in the square gets a black seam so the quarter, eighth, and sixteenth stay visible after they join the blue sum, and each piece large enough to read keeps its fraction.
2. Around 37s, delete the "partial sum" words that cover `31/32`, and move that fraction and the three green fractions to the right so they clear the "left over" leader.
3. Around 82s, move the yellow word "leftover" off the curve into the gap between the two curves, near `n = 2.6`.
4. Around 97s, raise the closing equation so its denominators sit above the square instead of on the top edge.

## Scores

| | |
| --- | --- |
| Smoothness | 7 |
| Elegance | 6 |
| Creativity | 7 |
| Clarity | 5 |
| Narration sync | 7 |
| Visual design | 6 |
| Camera stability | 9 |
| Line crispness | 8 |
| Resemblance to 3Blue1Brown | 7 |
| Correctness | 8 |

Clarity is the low score because the successive pieces vanish. The numbers on the line and in the equations stay the ones SymPy checked. The revision is the four picture fixes above. The spoken text is unchanged.
