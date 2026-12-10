# fact-check

Sources: https://en.wikipedia.org/wiki/Geometric_series; SymPy summation, checked in this session: sp.summation((1/2)**k, (k, 1, n)) equals 1 - (1/2)**n

Claims the storyboard may use, and the check behind each one.

Term. The k-th term, with k starting at 1, is (1/2)^k. The first six terms are 1/2, 1/4, 1/8, 1/16, 1/32, and 1/64.

Partial sums. SymPy simplifies the sum of (1/2)**k from k = 1 to n to 1/2, 3/4, 7/8, 15/16, 31/32, 63/64, and 127/128 for n = 1 through 7, and each of those equals 1 − (1/2)^n. The storyboard checks should use kind "series", index "k", term "(1/2)**k", and at least two of these partial sums written as exact fractions.

Leftover. After n terms the unshaded length or area is (1/2)^n, which equals both the last term and 1 − s_n. Checked: 1 − 1/2 = 1/2, 1 − 3/4 = 1/4, 1 − 7/8 = 1/8, 1 − 15/16 = 1/16, 1 − 31/32 = 1/32.

Next term. The term after n pieces is half the current leftover: (1/2)·(1/2)^n = (1/2)^{n+1}. That is the rule “each new term is half of what remains.” It is true at every finite step, including the first, where what remains is the whole 1.

Infinite sum. (1/2)/(1 − 1/2) = 1, and lim_{n→∞} (1 − 2^{−n}) = 1 because 2^{−n} → 0. Do not say a partial sum equals 1.

Bound versus limit. s_n < 1 for every finite n, and s_n increases. Those two facts do not name the limit. The named remainder does. Narration may say the totals stay below 1 and get closer; it should give the remainder as the reason they approach 1 rather than some smaller number.

Halving is special. For a general geometric series the remainder after n terms is a r^n / (1 − r). Only when the piece taken is half of what remains does the new leftover equal the piece just taken. Do not draw a one-third dissection and call the corner “the last piece.”

Wrong series nearby. 1/4 + 1/16 + 1/64 + … = (1/4)/(1 − 1/4) = 1/3. Archimedes’ parabolic dissection uses ratio 1/4 and sums to 4/3 times the first triangle, which is 1 + 1/4 + 1/16 + … = 4/3. Neither is this video.

Continuous graph. f(x) = 1 − 2^{−x} satisfies f(n) = s_n at positive integers. Values between integers are not partial sums. A readout should land on integers when it claims to be a partial sum.

Zeno. The successive distances 1/2, 1/4, 1/8, … have total 1. That does not say each stage takes the same time.

Arithmetic samples the narration can speak: one half; three quarters; seven eighths; fifteen sixteenths; thirty-one thirty-seconds. After ten cuts, 1023/1024 of the whole is filled and 1/1024 is left.
