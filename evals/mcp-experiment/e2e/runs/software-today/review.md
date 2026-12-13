# Review of video-cut1.mp4

Question: how binary search finds a name in a sorted list. Duration 93.7 seconds, Kokoro `af_heart`. Frames were read at 0.4s, 7s, 20s, 28s, 34s, 51s, 62s, 71s, 79s, 82s, and 88s, plus the six frames from `fps=1/15`. The export’s stability check passed, so the locked camera did not jitter.

The roster is Ash through Ruiz, Patel in blue, the probe in yellow, a discarded side in red, and a match in green, on black. The procedure on screen matches the research: Ellis, then Gupta, then Patel; Cho discards the later side and leaves three names; the shuffled row puts Patel first and the first cut takes Patel with it.

## Critique

1. **Enter, move, exit.** Cards are meant to draw on from the left in the first second and a half. At 0.4s the rounded rectangles are not one continuous stroke: corners gap and later cards show detached edges, because the dash was applied to a rect whose length did not match the outline. By 7s the row is a clean set of cards and Patel has turned blue. Discards ease out rather than pop. The swap around 71s arcs the two moving names over and under the row. Holds after each move are still, which is the right kind of stillness, and several of them run long once the one-second move is over (the found pair sits from about 48s to 54s).

2. **Camera.** Locked. No drift, shake, or reversal in the sampled frames, and the render did not report hold jitter.

3. **Transitions.** The row is one continuous picture. Brackets ease from eight names to four, then to two. The return to the full roster at the start of the closing beat is a move, not a cut. Nothing morphs an equation; this is not a math scene.

4. **Idle.** After a discard lands, the frame holds while the sentence finishes. That hold is quiet on purpose. The long holds are the found state near 51s and the closing pair after 85s. Nothing decorative keeps moving.

5. **Sync.** The yellow probe is up while the middle is being named (20s, Ellis). The four-name bracket is the picture while the first half is gone (34s). The green card is the picture while the loop has stopped (51s). The closing caption is early: at 82s, about one second into the last beat, “Throw away the half that cannot contain it” is already on screen while all eight names are still inside the bracket. The half does not leave until about three seconds later. The words and the picture disagree for that gap.

6. **Composition, type, color.** Black field, Computer Modern, manim blue for the target, yellow for the probe, red for a side that is leaving, green for the match. Titles are short serif phrases and they change. The failure is where the live names sit. At 34s Frost through Ruiz are in the right third, and the left half of the frame is empty. At 51s Patel and Ruiz are still pinned to the right edge, under a small “found” label. At 62s Ash, Cho, and Diaz are pinned to the left, with “Three names remain” centered in the void. At 79s “Patel left” floats in the empty left with a leader that ends on nothing, while Frost, Gupta, Ash, and Ruiz sit on the right. The comparison line itself is readable and uses the same colors as the cards.

7. **Templated.** The same eight seats recur, which is the point of one roster. The titles change, and picture-only beats have no header. The right-edge (or left-edge) parking repeats across the discard beats, so those seconds feel like one layout shifted into a corner.

8. **Concrete changes.**
   - At 0.4s, draw each card outline as one path whose dash length is the path length, so the stroke is a single Create instead of a broken rect.
   - At 34s, 51s, 62s, and 79s, ease the live bracket to the center of the frame as the discarded names leave. The seats stay in order; the group stops living in the outer third.
   - At 79s, put “Patel left” immediately to the left of the remaining bracket, so the leader meets the group instead of empty space.
   - At 82s, hold the caption “Throw away the half that cannot contain it” until the half has left and the pair is the picture, about three seconds into the last beat.

## Scores

| | |
| --- | --- |
| Smoothness | 6 |
| Elegance | 6 |
| Creativity | 7 |
| Clarity | 6 |
| Narration sync | 6 |
| Visual design | 6 |
| Camera stability | 10 |
| Line crispness | 6 |
| Resemblance to 3Blue1Brown | 7 |
| Correctness | 8 |

Correctness stays high because the middles, the two directions, the uneven cut of three names, and the unsorted failure match the loop in the research. The opening stroke and the cornered groups are what keep the motion and design scores down.
