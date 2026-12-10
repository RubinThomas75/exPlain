# misconceptions

Sources: https://math.stackexchange.com/questions/649970/does-frac12-frac14-frac18-dots-equal-1; https://faculty.washington.edu/smcohen/320/zenomath.htm; https://mathcs.org/analysis/reals/numser/answers/zeno.html; https://undergroundmathematics.org/sequences/achilles-and-the-tortoise; https://npflueger.people.amherst.edu/math1b/Lecture16.pdf; https://en.wikipedia.org/wiki/Geometric_series; https://mste.illinois.edu/murphy/Papers/LimitConceptsPaper.html; https://doi.org/10.82444/warw.33479017

Likely mistakes about one half plus one quarter plus one eighth, and so on, and the correction for someone who knows fractions and has not studied series.

The takeaway to protect: each new term is half of what remains, so the leftover shrinks to nothing and the partial sums approach one.

What the running totals actually do

Start with a length of 1. Each step takes half of whatever is still left.

- Take 1/2. Leftover: 1/2. Total: 1/2.
- Take half of that leftover, 1/4. Leftover: 1/4. Total: 3/4.
- Take 1/8. Leftover: 1/8. Total: 7/8.
- After n steps the total is 1 - 1/2^n, which is the same fraction as (2^n - 1)/2^n. The leftover is 1/2^n, the same size as the piece just taken. The next piece is half of that leftover.

Checked values: one term leaves 1/2; two terms leave 1/4; three leave 1/8; four leave 1/16; ten leave 1/1024, and the total is 1023/1024.

Every finite total is less than 1, because a positive leftover remains. The leftover is an ordinary fraction, and repeated halving drives it under any positive fraction you name. After ten steps it is already under 1/1000. Nathan Pflueger (Amherst College, Math 1b, Lecture 16, 14 October 2011) records the same closed form: after n steps the distance covered is (2^n - 1)/2^n, that is 1 - 1/2^n, and the limit of those totals is 1. Martín-Blas Pérez Pinilla, answering "Does 1/2 + 1/4 + 1/8 + ... equal 1?" on Mathematics Stack Exchange, states the same fact: each finite total is less than 1, and the limit is 1. S. Marc Cohen (University of Washington) lists the totals 1/2, 3/4, 7/8, 15/16, and so on, and defines the infinite sum as the limit of those totals, so the sum is 1. The geometric-series article on Wikipedia records the same sum, and the formula check with first term 1/2 and common ratio 1/2: (1/2) / (1 - 1/2) = 1.

Why the sum cannot be a fixed amount less than 1: suppose the proposed total leaves out a positive shortfall, such as 999/1000. The ten-step total 1023/1024 is already larger than 999/1000, because the leftover 1/1024 is smaller than 1/1000. Every named shortfall is overtaken by some finite total. So no number strictly below 1 is the sum.

Why the sum cannot pass 1: each piece is cut from the leftover of the original length. The total after n steps is 1 minus a positive leftover, so it stays below 1. Further pieces do not add length from outside that original 1.

Mistake 1. The sum is less than one forever.

The fair part of this feeling: no finite total equals 1. Something is always left after finitely many cuts. The Mathematics Stack Exchange asker describes cutting a unit length, keeping one half, and repeating on the remainder: even after infinitely many cuts, something seems to remain on the other side, so the sum never "tastes" the value 1. The same feeling is the usual objection to 0.999... = 1. Pflueger states it as: how can the sum be 1 if the terms never actually reach it? His partial sums for 0.9 + 0.09 + 0.009 + ... are 1 - 1/10^n, always less than 1, and their limit is 1. He answers that the sum is not any particular partial sum. It is the value the partial sums become arbitrarily close to, whether or not any one of them lands on it.

David Tall and R. L. E. Schwarzenberger ("Conflicts in the learning of real numbers and limits", 1978) asked incoming university mathematics students whether 0.999... equals one or is just less than one. A majority said it was less than one. Typical reasons: the difference is infinitely small; it comes so close that it can be considered the same; it is the nearest you can get without saying it is one. "Considered the same" and "infinitely close, hence just less" are both misses. The difference after n nines is the ordinary fraction 1/10^n, and the finished value is exactly 1, not a rounding and not a positive speck. Lisa Denise Murphy ("Students' Conceptions of Limit"), summarizing Tall and Vinner, reports that the same students can give contradictory answers to the same fact in different clothes. The series 0.9 + 0.09 + 0.009 + ..., the list of totals 0.9, 0.99, 0.999, ..., and the decimal 0.999... are one object, but students may call one of them 1 and another less than 1. Fourteen of 36 students correctly gave the limit of 1 + 9/10 + 9/100 + 9/1000 + ... as 2, which requires 0.999... = 1, and still said 0.999... is less than 1.

The correction, in fraction language only: "less than 1 at every finite step" is true of the running totals. It does not leave the finished sum short of 1. The leftover after n steps is 1/2^n. Name any positive crumb. Some later leftover is smaller than that crumb, and the running total has already passed every candidate that still leaves that crumb out. The infinite sum means the number those running totals close in on. That number is exactly 1.

Everyday wording keeps the mistake alive. Tall and Schwarzenberger note that colloquial "close" means near but not coincident, and that the arrow in "n goes to infinity" suggests the limit is never reached until a mythical last moment. One of their students wrote that a sequence gets close to its limit as n gets large, but does not actually reach the limit until infinity. Murphy, summarizing Monaghan, adds that the everyday word "approaches" makes students treat a bound as a limit even when a fixed gap remains: they will say that 1 + 1/x approaches 0, because it gets closer to 0, even though it never gets within 1 of 0. That contrast matters here. Getting closer is not enough if a fixed gap survives. In the halving sum the gap does not survive: it is cut in half at every step, so it shrinks to nothing. The running totals approach 1. The sum is that destination, and the destination is 1. Do not repair the mistake by pretending some finite total lands on 1. None does. The honest line is: every finite total is short of 1, the shortage halves every time, and the infinite sum is 1 because that shortage shrinks to nothing.

Mistake 2. Infinitely many terms must exceed one, or must add up to an infinite total.

Wikipedia's history of the geometric series states the old assumption: an infinitely long list of positive numbers must sum to infinity. Zeno's walk is that assumption applied to a short distance. To go from here to there, first cover half the distance, then half of what remains, then half of that, and so on: infinitely many positive lengths. If infinitely many positive lengths had to make an infinite length, the walk would be infinitely long. MathCS.org, in its note on Achilles and the tortoise, states the false principle directly: if you add infinitely many numbers, then no matter what those numbers are, you must get infinity. Underground Mathematics names the same unstated assumption in Zeno's race: an infinite sum of distances, or of the times needed to cross them, cannot be finite. Cohen records the related ancient claim that anything divided into infinitely many parts must be infinitely large. He also cautions that Zeno may have been forcing that contradiction onto people who believed in a plurality of parts, rather than simply misadding. The arithmetic claim is false either way. These fractions add to the original finite length, not to an infinite one.

The correction is the same cutting picture. The pieces are not new length piled on from outside. Each new term is half of what is still unused inside the original 1. The totals increase, from 1/2 to 3/4 to 7/8 and so on, and they never cross 1. Infinitely many positive pieces can fit inside a finite length when each piece takes only half of what remains.

A boundary, so this correction is not overlearned. "Infinitely many" is not automatically an infinite total, and "the pieces get smaller" is not automatically a finite total either. Pflueger's harmonic series 1 + 1/2 + 1/3 + 1/4 + ... has terms that shrink toward nothing, and the total is still infinite. His elementary grouping: one block of size at least 1/2, then another (1/3 + 1/4 is at least 1/2), then another (1/5 through 1/8 is at least 1/2), and so on. Infinitely many such blocks pass every finite bound. Wikipedia's convergence note matches the boundary from the other side: if the common ratio is 1 or larger, as in 1 + 1 + 1 + ..., the running totals do not settle to a finite value. What makes one half plus one quarter plus one eighth, and so on, equal 1 is not "there are infinitely many fractions" and not merely "they get smaller." It is that each new term is exactly half of what remains. The leftover is driven to nothing, and nothing is ever added outside the original 1.

Related mistakes worth keeping distinct from those two

- "The pieces shrink to nothing, so the total shrinks to nothing." Cohen separates the two limits. The pieces 1/2, 1/4, 1/8, ... have no last term, and their limit is 0. The running totals move the other way: they grow toward 1. A shrinking piece, and a shrinking leftover, are not a shrinking total.

- "Something always remains, so a positive length is never covered." After n steps a whole interval of length 1/2^n is still uncovered, and that length does go to 0. Pflueger notes that any chosen point strictly between the start and the target is eventually passed, and that the single endpoint has length 0. The amount that matters is the leftover length 1/2^n, not an everlasting positive gap. His aside that the arrow in some sense never includes the final point should not be told as "a bit of length is left forever." The uncovered length's limit is 0, so the distance covered is 1.

- "A slower sum that is always behind, and also always under 1, cannot share the same finished value." The Mathematics Stack Exchange asker compared the halving sum with 2/3 + 2/9 + 2/27 + ... . The n-term total of that second sum is 1 - 1/3^n (first term 2/3, each term one third of the previous). For every finite n, 1 - 1/2^n is less than 1 - 1/3^n, and both are less than 1, yet both limits are 1. Being behind at every finite stage does not force a smaller finished sum.

- "It equals 1 only as a practical rounding, or only because it is infinitely close." Stopping at ten steps gives the approximation 1023/1024. The infinite sum is not that approximation. Tall and Schwarzenberger separate "infinitely close, so treat it as equal" from the limit: once every positive error has been passed, the value is 1 itself. Pflueger notes the further escape hatch of a positive infinitesimal remainder, and sets it aside: in ordinary fractions there is no such remainder.

Facts an explanation should not blur

- The running totals are 1/2, 3/4, 7/8, 15/16, and so on. None of them is 1. The total after n terms is 1 - 1/2^n.
- The leftover after n terms is 1/2^n. It equals the term just added, and the following term is half of it.
- The sum is exactly 1. It is not less than 1, not more than 1, and not an approximation to 1.
- The terms go to 0. That does not make the sum 0, and terms going to 0 does not by itself make a sum finite.
- The belief that a running total which stays below 1 can never have sum 1 is the same belief as 0.999... being less than 1. The fraction picture is enough for this audience. A decimal detour is optional, not required.
