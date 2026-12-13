# visual-analogies

Sources: https://caseyaedwards.github.io/math_training/diagrams/geometric-series-square/index.html; https://math.stackexchange.com/questions/2446374/prove-sum-n-1-infty2-n-1-geometrically; https://en.wikipedia.org/wiki/Geometric_series; https://www.matpic.com/essays/the-sum-that-fits-in-one-square/; https://elitemathprogram.com/ancient-greeks-infinite-series-archimedes/; https://fr0ddy.github.io/math/visual-proofs/sum-of-inverse-powers-of-2.html

These pictures all show the same remainder. They are not different theorems.

1. Unit bar, or the unit interval. Shade [0, 1/2], then [1/2, 3/4], then [3/4, 7/8], and so on. The unshaded tip has length exactly 1/2^n. A marker for the partial sum sits at 1 − 1/2^n and moves toward a tick at 1. Each new shaded piece is half of the white that was left, and after the shade the white equals the piece just added. This is the picture that matches the takeaway with the least extra machinery.

2. Unit square cut into vertical strips of widths 1/2, 1/4, 1/8, …. The strips and the remaining strip tile the square, so the shaded area is 1 − 1/2^n and cannot exceed 1. Casey Edwards’s “Halving a Square” steps through s_1 = 1/2, s_2 = 3/4, s_4 = 15/16, and s_n = 1 − 1/2^n. A Math Stack Exchange answer reads the same strips as areas inside a square of area 1. The Elite Math Program figure states the same unfilled width. Matpic stresses the extra point the strips do not settle by themselves: a bound of 1 is not yet a limit of 1. The shrinking corner, named as 2^{−n}, is what settles it.

3. Alternating cuts on a square. Halve vertically, then halve the remainder horizontally, and repeat. The unshaded region is a corner of area 1/2^n. Same arithmetic as the bar. It is a busier frame.

4. Wikipedia’s geometric-squares figure is a different series: 1/4 + 1/16 + 1/64 + … = 1/3, purple squares inside a large square. It must not be drawn as if those areas summed to 1.

5. A walk to a door. Each stage covers half the distance still ahead. Distance walked is the partial sum; distance still ahead is the leftover. This is Zeno’s dichotomy as motion. It is a good way to ask the question. It is a bad proof of duration: equal times per stage are not these lengths. Flag that limit of the analogy on screen or in the narration if the walk is used.

6. The real function f(x) = 1 − (1/2)^x = 1 − 2^{−x}, for x ≥ 0. At each positive integer n, f(n) equals the n-th partial sum. A horizontal line y = 1 is the target, and the vertical gap is the leftover (1/2)^n. The curve between integers is an interpolation, not another partial sum. If this graph is drawn, it has to be sampled from that function. A polyline through the partial sums drawn by hand would be a different picture and would hide the function.

7. Nicole Oresme’s diagram stacks copies of 1/2 + 1/4 + 1/8 + … = 1 into a two-dimensional series that sums to 2. That is a historical use of this row, and it is more series machinery than this audience needs.

Pictures to leave out: an arbitrary ratio, a pie chart of the first three fractions with no remainder, a decimal expansion of 0.999…, and the harmonic series as a second diagram. A pie of the first three terms suggests they already fill a circle, which they do not.
