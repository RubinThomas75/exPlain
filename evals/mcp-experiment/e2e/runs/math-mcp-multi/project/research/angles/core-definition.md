# core-definition

Sources: Wikipedia, 1/2 + 1/4 + 1/8 + 1/16 + ⋯, https://en.wikipedia.org/wiki/1/2_%2B_1/4_%2B_1/8_%2B_1/16_%2B_%E2%8B%AF; Wikipedia, Geometric series, https://en.wikipedia.org/wiki/Geometric_series; Gregory Hartman, Sean Fitzpatrick, Alex Jordan, and Carly Vollet, APEX Calculus, section 9.2 Infinite Series, https://opentext.uleth.ca/apex-calculus/sec_series.html; Matpic, The sum that fits in one square, https://www.matpic.com/essays/the-sum-that-fits-in-one-square/; Steve Trettel, Geometric Series, https://stevejtrettel.site/notes/2010s/geometric-series/; Casey Edwards, Geometric Series: Halving a Square, https://caseyaedwards.github.io/math_training/diagrams/geometric-series-square/index.html; University of Pennsylvania MATH 1070, Unit 9.4 Infinite series, Definition 9.9 and Example 9.11, https://www2.math.upenn.edu/~ancoop/1070/root-1-2-13-5.html

The series is one half, plus one quarter, plus one eighth, plus one sixteenth, and so on. Each term is half the term before it. The nth term is 1/2^n, so the list is

1/2 + 1/4 + 1/8 + 1/16 + … + 1/2^n + …

The claim that this adds up to 1 has two parts, and both are needed. One is a fact about every finite running total. The other is the definition of what an unending sum means. Neither part uses any machinery beyond fractions and the idea of getting arbitrarily close to a number.

What the unending sum means

An infinite sum is not an instruction to add infinitely many fractions in one step. It is a name for the number the finite running totals approach, when they do approach a single number.

Add the first term. Then add the first two. Then the first three. The sum of the first n terms is the nth partial sum, written S_n here. If those partial sums get arbitrarily close to a number L, and stay at least that close from then on, the infinite sum is defined to be L. If the running totals do not settle on one number, the infinite sum is left undefined. Under that definition,

1/2 + 1/4 + 1/8 + 1/16 + … = 1

because the partial sums approach 1. This is the ordinary definition of an infinite series, and this series is the example textbooks use to introduce it. Wikipedia's page on this series states it directly: the sum is defined to mean the limit of the partial sums s_n = 1/2 + 1/4 + … + 1/2^n, and that limit is 1. APEX Calculus (Hartman, Fitzpatrick, Jordan, Vollet, section 9.2, Definition 9.2.1) defines convergence the same way and then says this series converges to 1. The University of Pennsylvania MATH 1070 notes (Definition 9.9) make the definitional point in so many words: the infinite-sum symbol is not already defined, and it is defined to be the limit of the partial sums.

Matpic's essay "The sum that fits in one square" puts the same decision in plain language: nothing infinite is being added up. A limit of finite additions is being taken, and that limit is given the name of a sum. Every addition below is finite. The infinite statement is only a statement about where those finite totals go.

The finite fact: each new term is half of what remains

Start from a whole of 1. That whole is the target, not a term of the series. Before any term is taken, the leftover is 1.

Take half of what remains. The first term is 1/2. The running total is 1/2. The leftover is the other half, also 1/2.

Take half of what remains. The next term is half of 1/2, which is 1/4. The running total is 1/2 + 1/4 = 3/4. The leftover is the other half of the old leftover, which is 1/4.

Take half of what remains again. The next term is 1/8. The running total is 7/8. The leftover is 1/8.

Once more: the next term is 1/16, the running total is 15/16, and the leftover is 1/16.

This is exact at every finite stage, and it is special to cutting the remainder in half. The piece just taken and the piece left behind are the same size, because each is half of the previous remainder. So after n terms:

- the newest term is 1/2^n
- the leftover is also 1/2^n
- the running total is the whole minus that leftover, S_n = 1 − 1/2^n

With a common denominator, the same identity is S_n = (2^n − 1)/2^n. APEX Calculus states both forms and lists the first totals: 1/2, 3/4, 7/8, 15/16. Casey Edwards's square diagram records the same cuts: after one cut, shaded 1/2 and white 1/2; after two, shaded 3/4; after four, shaded 15/16 = 1 − 1/16; after n cuts, the white gap is 1/2^n and the shaded area is 1 − 1/2^n.

The pattern continues by a one-step fraction check. Suppose that after n terms the total is 1 − 1/2^n and the leftover is 1/2^n. Half of that leftover is the next term, 1/2^{n+1}. Adding it gives

(1 − 1/2^n) + 1/2^{n+1} = 1 − 2/2^{n+1} + 1/2^{n+1} = 1 − 1/2^{n+1}.

The new leftover is the other half, also 1/2^{n+1}. The first step holds, because 1/2 = 1 − 1/2. So S_n = 1 − 1/2^n for every finite n.

The same closed form is the ordinary finite geometric sum. The sum of n terms a + ar + … + ar^{n−1}, with r not equal to 1, is a(1 − r^n)/(1 − r). Here the first term is a = 1/2 and the common ratio is r = 1/2, so the sum is (1/2)·(1 − (1/2)^n)/(1/2) = 1 − 1/2^n. Wikipedia's geometric-series article records the finite formula (their index counts the 0th term through the nth, so their power is n+1 when the number of terms is n+1; the n-term form above is the same formula).

Wikipedia's page on this series also gives a doubling argument that uses only algebra. Let s_n be the sum of the first n terms. Multiplying by 2 shifts every denominator down by one power of two:

2 s_n = 1 + 1/2 + 1/4 + … + 1/2^{n−1} = 1 + (s_n − 1/2^n).

Subtract s_n from both sides and the leftover identity falls out: s_n = 1 − 1/2^n.

Why the leftover shrinks to nothing, and why the total is 1

S_n = 1 − 1/2^n is always less than 1. The distance from S_n to 1 is exactly the leftover 1/2^n. That leftover stays positive at every finite stage, and each new stage cuts it in half:

1/2, 1/4, 1/8, 1/16, 1/32, 1/64, 1/128, 1/256, 1/512, 1/1024, …

After 10 terms the running total is 1023/1024, short of 1 by less than one thousandth. After 20 terms it is short by 1/1,048,576, under one millionth. Matpic notes that after seven cuts of a unit square the uncut corner is under one hundredth of the square: the leftover is 1/128.

"Shrinks to nothing" means this, and nothing vaguer. Name any positive fraction, however small. Repeated halving produces a leftover smaller than that fraction, and every later leftover is smaller still. The distance from the partial sum to 1 can therefore be made smaller than any positive amount you name, and once it is that small it stays at least that small. The partial sums approach 1. By the definition above, the infinite sum is 1.

Two bounds keep that sentence honest.

First, the pieces already taken sit inside a whole of 1 and do not overlap, so no partial sum can pass 1. Steve Trettel's unit-square coloring is this bound: each new term is half of the remaining white region, the colored region is the partial sum, and a region inside a square of area 1 cannot have area greater than 1. The running totals are trapped at or below 1. They are in fact strictly below 1 at every finite stage, because a positive leftover remains.

Second, staying below 1 is not enough to name the sum. A list of totals all less than 1 could be heading for 3/4 rather than for 1. What pins the target at 1 is the exact leftover. The gap is 1/2^n, not some unknown positive scrap, and that gap itself goes to 0. Matpic states the distinction explicitly: the picture of disjoint pieces inside a unit square shows that the partial sums cannot exceed 1, and the remainder 2^{−k} after k cuts is what shows they approach 1. Trettel makes the same two-step move, from "at most 1" to "the white region tends to nothing, so the colored region tends to 1."

What "the sum is 1" does not say

No finite partial sum equals 1. Each one stops short by exactly one more copy of the last term. After n terms you are short by 1/2^n, which is the same size as the term you just added. The sum equals 1 only in the sense that those partial sums approach 1.

Terms getting smaller is not the reason the total is finite. The series 1 + 1/2 + 1/3 + 1/4 + … has terms that shrink toward nothing, and its running totals still grow past every bound. What matters here is the stronger rule that each new term is a fixed half of what remains, so the leftover itself is halved every time and is forced down to nothing. Trettel and Matpic both use that contrasting series to mark the edge of the argument. The rule also needs the fraction taken from the remainder to be strictly less than the whole remainder and to stay in a fixed ratio. If the common ratio were 1 or larger, the leftovers would not shrink and the partial sums would not approach a finite number. Wikipedia's geometric-series article records the general cutoff: with first term a and common ratio r, the infinite sum is a/(1 − r) when the absolute value of r is less than 1, and the partial sums do not approach a single finite number when that absolute value is 1 or more.

A nearby series is easy to confuse with this one. Starting one term earlier,

1 + 1/2 + 1/4 + 1/8 + …

approaches 2, not 1. If that sum runs from (1/2)^0 through (1/2)^M, the partial sum is 2 − 1/2^M, which approaches 2 (Penn MATH 1070, Example 9.11). The general rule is the one just cited: a + ar + ar^2 + … approaches a/(1 − r) when the absolute value of r is less than 1. With a = 1/2 and r = 1/2 that value is 1. With a = 1 and r = 1/2 that value is 2. The series in the question is the first of those two.

Takeaway

Each new term is half of what remains, so the piece taken and the piece left behind are the same size. After n terms the running total is exactly 1 − 1/2^n. The leftover 1/2^n shrinks to nothing: it can be made smaller than any positive fraction, and it stays that small. The partial sums therefore approach 1. That approach is what it means for one half plus one quarter plus one eighth, and so on forever, to add up to one.
