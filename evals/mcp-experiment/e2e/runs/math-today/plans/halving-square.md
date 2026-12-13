# Halving the empty square

- id: halving-square
- title: Halving the empty square
- angle: area. Understanding comes from watching the empty region get cut in half.

## key_ideas

1. A unit square is the whole, area 1.
2. Each stroke paints half of whatever is still empty, so the new piece and the new empty rectangle are congruent.
3. The painted area is the partial sum: 1/2, then 3/4, then 7/8, then 15/16, then 31/32.
4. After n strokes the empty area is exactly 1/2^n, and the painted area is 1 minus that.
5. A graph of those two closed forms shows the painted amount climbing toward the line at 1 while the leftover falls toward 0.
6. One thousandth is a positive fraction the leftover can slip under (1/1024 after ten pieces). No finite sum equals 1. The infinite sum is that limit.

## order

Start with the blank square, before any formula. Paint the first half, then half of what remains, and let the viewer see the match between the newest piece and the leftover. Only then name the pattern 1 - 1/2^n. The graph is the same two numbers drawn a second way. The recap returns to the square, now almost full, with the arrow toward 1.

## leave_out

The general geometric sum for a ratio other than 1/2, because "leftover equals the piece just painted" is special to halving and the audience does not need the ratio test. Zeno's paradox as philosophy: the square explains the sum of the areas, not whether a continuum can be divided into infinitely many actual parts. Other divergent series, beyond one spoken caution that pieces getting small is not, by itself, the reason.

## central_visual

A square on a black field. A blue region grows by eating half of a yellow empty rectangle. Each cut leaves two matching rectangles, one newly painted and one still empty. A marker on a 0-to-1 line sits at the painted amount, and the yellow gap from that marker to 1 is the same leftover. Later the square parks in a corner and two curves, sampled from 1 - 2^(-x) and 2^(-x), make the approach to 1 and the collapse of the leftover visible at once. The change that carries the idea is the empty rectangle shrinking to a sliver while the marker closes on 1.
