# fact-check

Sources: https://en.wikipedia.org/wiki/1/2_%2B_1/4_%2B_1/8_%2B_1/16_%2B_%E2%8B%AF; https://en.wikipedia.org/wiki/Geometric_series; https://mathcs.org/analysis/reals/numser/answers/geomharm.html; https://math.stackexchange.com/questions/2777959/prove-that-1-2-1-4-1-8-1; https://www.cuemath.com/ncert-solutions/prove-the-following-by-using-the-principle-of-mathematical-induction-for-all-n-belongs-to-n-12-14-18-12-n-1-12-n/

Checked claim. One half, plus one quarter, plus one eighth, and so on, adds up to one. The finite totals and the endless sum are different facts. Every finite total is a fraction strictly below one. The endless sum equals one because those totals approach one.

Finite partial sums. Let S_n be the sum of the first n terms, so the last term is 1/2^n. Exact fraction arithmetic gives:

S_1 = 1/2, which is short of 1 by 1/2.
S_2 = 1/2 + 1/4 = 3/4, short by 1/4.
S_3 = 3/4 + 1/8 = 7/8, short by 1/8.
S_4 = 7/8 + 1/16 = 15/16, short by 1/16.
S_5 = 31/32, short by 1/32.
S_6 = 63/64, short by 1/64.
S_7 = 127/128, short by 1/128.
S_8 = 255/256, short by 1/256.
S_9 = 511/512, short by 1/512.
S_10 = 1023/1024, short by 1/1024.

For each of these, S_n = (2^n - 1)/2^n = 1 - 1/2^n, and the shortfall is exactly 1/2^n. Each total is larger than the one before it, because the new term is a positive fraction, and each total is still below 1. No finite stage equals 1.

Why the shortfall equals the latest piece. Start from a length of 1 and keep one half of whatever is left.

1 = 1/2 + 1/2
1 = 1/2 + 1/4 + 1/4
1 = 1/2 + 1/4 + 1/8 + 1/8

After n cuts, the kept pieces plus one leftover copy of the last piece rebuild 1:

1/2 + 1/4 + ... + 1/2^n + 1/2^n = 1

Hence S_n = 1 - 1/2^n. This is the ruler argument in the accepted answer on Math Stack Exchange question 2777959. The same closed form is stated on the Wikipedia page for this series, and it is the identity proved for every positive integer n in the Cuemath writeup of the school induction exercise.

The cutting picture is the takeaway, stated with fractions. Before the nth cut, the remainder is 1/2^(n-1). The new term is half of that remainder, so it equals 1/2^n. The other half of that remainder is the new leftover, also 1/2^n. The piece just added and the piece still missing are the same size. The next term will be half of that missing piece. The missing pieces are 1/2, 1/4, 1/8, and so on: the same list as the terms.

The endless sum. The missing piece 1/2^n can be made smaller than any fixed positive fraction by ordinary comparison. Given a target 1/M, choose n so that 2^n is greater than M. Then 1/2^n is smaller than 1/M, and S_n is within that distance of 1, still below 1. After 10 terms the gap is 1/1024, under one thousandth. After 20 terms the same identity gives the gap 1/1048576, under one millionth. The partial sums approach 1, and the leftover shrinks toward nothing. They never land on 1 at a finite stage, and they never pass 1.

Wikipedia records the sum of this infinite series as 1, and records that this means the limit of these partial sums s_n = 1 - 1/2^n. The geometric-series article states the same example, common ratio 1/2, sum 1. The same series page quotes the Zhuangzi line that a stick halved every day is not used up in a myriad ages. That line matches the finite fact: the leftover stays positive at every finite stage. The infinite sum is the approach of the partial sums to 1, rather than a last term that equals the leftover.

Formulas safe for someone who can handle fractions and has not studied series.

1. The ten totals above, by writing a common denominator and adding.

2. The finite identity S_n = 1 - 1/2^n, read off the cutting picture. The equivalent single fraction is (2^n - 1)/2^n.

3. Finite cancellation on a fixed list. For four terms, S = 1/2 + 1/4 + 1/8 + 1/16. Doubling gives 2S = 1 + 1/2 + 1/4 + 1/8. Subtracting S leaves 1 - 1/16, so S = 15/16. Direct addition gives 8/16 + 4/16 + 2/16 + 1/16 = 15/16. Wikipedia's footnote records the same cancellation for a general finite n: 2 S_n = 1 + (S_n - 1/2^n), hence S_n = 1 - 1/2^n. Wachsmuth's notes do it in the other order: S_n - (1/2) S_n = 1/2 - 1/2^(n+1), so S_n = 2 (1/2 - 1/2^(n+1)). That expression equals 1 - 1/2^n. For n = 7 both sides are 127/128, and half of S_7 is 127/256, which equals 1/2 - 1/2^8. Shown on a finite list, this is fraction arithmetic.

4. The comparison that makes the gap smaller than a chosen fraction once 2^n exceeds that fraction's denominator.

Formulas that depend on series machinery this audience does not have.

1. The infinite geometric sum S = a / (1 - r). With first term a = 1/2 and common ratio r = 1/2 it returns (1/2) / (1/2) = 1, the right number. Wikipedia derives that closed form from the finite sum a (1 - r^(n+1)) / (1 - r) by taking the limit and using |r| < 1 so that r^(n+1) goes to 0. On Math Stack Exchange question 2777959, the answer that plugs straight into a_1 / (1 - r) says the formula should not be taken for granted, and that convergence for |r| < 1 has a separate proof. For this audience that formula is a name for the answer. The reason they can check is the leftover.

2. The general finite formula a (1 - r^(n+1)) / (1 - r), in the form Wikipedia states for a sum that starts with the a term and runs through the power r^n. That index is shifted relative to a sum whose first term is already 1/2 and whose last term is 1/2^n. The special-case cancellation above is the version that stays inside fraction arithmetic.

3. The criterion that a geometric series converges when |r| < 1, and the machinery built on it: the definition of the sum of a series as the limit of partial sums, a prior theorem that r^n goes to 0 for every ratio of absolute value below 1, the ratio test, the root test, and radius of convergence. Wachsmuth's notes finish exactly that way: the limit of S_n is 1 because a power-sequence result sends 1/2^(n+1) to 0, and that limit is the definition of convergence. The audience can use the leftover fraction without that definition.

Nearby values the general formula invites, checked so they stay distinct from this sum.

The series that starts at 1, namely 1 + 1/2 + 1/4 + 1/8 + ..., has first term 1 and ratio 1/2, so a / (1 - r) = 2. The series in the question starts at 1/2, and its infinite sum is 1.
A finite sum whose last term is 1/2^(n+1), as in the third answer on Math Stack Exchange question 2777959, equals 1 - 1/2^(n+1). That is one step past S_n.
Wachsmuth's unsimplified piece 1/2 - 1/2^(n+1) equals (1/2) S_n. It becomes S_n only after doubling. For n = 7 that piece is 127/256, while S_7 is 127/128.

Valid, and not series machinery, and heavier than this audience needs. Mathematical induction proves S_n = 1 - 1/2^n for every positive integer n. The Cuemath writeup checks: from the case n = k, adding 1/2^(k+1) gives 1 - 1/2^k + 1/2^(k+1) = 1 - (1/2^k) (1 - 1/2) = 1 - 1/2^(k+1). Induction certifies the finite formula. The cutting picture already supplies that formula and shows why the missing piece equals the last term. Induction says nothing about the endless sum.

For the stated takeaway, the safe line is the finite identity together with the shrinking leftover. Each new term is half of what remains, so after n terms the sum is 1 - 1/2^n and the missing piece is 1/2^n. Those partial sums approach one. The infinite geometric formula S = a / (1 - r) reproduces the number 1 here and rests on the series limit this audience has not had.
