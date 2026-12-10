# Halfway to one

- id: halfway-walk
- title: Halfway to one
- angle: position on a line. Understanding comes from covering half the distance that is still left.

## key_ideas

1. The whole is the segment from 0 to 1, not an area.
2. The first step goes to 1/2. Each next step covers half of the gap that remains, so the step just taken and the gap still open have the same length.
3. The positions are the partial sums: 1/2, 3/4, 7/8, 15/16, 31/32.
4. The gap after n steps is 1/2^n. Naming a tiny gap, such as one thousandth, only asks for a large enough n (ten steps leave 1/1024).
5. The sum is the limit of the position, which is the right endpoint. The walker never stands on 1 after a finite step.

## order

Open on an empty segment. Walk the first halfway, then the next, and keep the newest step the same color as the remaining gap so their equality is the picture. Stack a short table of positions only after three or four steps have been seen. State 1 - 1/2^n as a description of the gap, then let n run out along the line until the gap is thinner than a named fraction. Recap by replaying the walk quickly up against 1.

## leave_out

The square tiling, so the video has one representation and does not split attention. The doubling algebra, so the reason is the shrinking gap rather than a symbolic cancellation. Zeno's metaphysics: Wikipedia links this walk to the dichotomy, and a finite total of lengths does not answer the puzzle about actual infinite division. The narration would flag that limit in one sentence and then stay with the sum of the lengths.

## central_visual

A single horizontal segment from 0 to 1. A blue point jumps halfway to the right end, and the yellow gap that remains is exactly as long as the jump just drawn. The next jump takes half of that yellow gap, and the yellow shrinks in place. The viewer understands the sum by seeing the point trapped under 1 while the yellow gap becomes shorter than any fraction they name.
