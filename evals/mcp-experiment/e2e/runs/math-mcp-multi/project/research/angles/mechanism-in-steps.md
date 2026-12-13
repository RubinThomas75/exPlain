# mechanism-in-steps

Sources: Wikipedia, "1/2 + 1/4 + 1/8 + 1/16 + ⋯", https://en.wikipedia.org/wiki/1/2_%2B_1/4_%2B_1/8_%2B_1/16_%2B_%E2%8B%AF — the sum is the limit of the partial sums s_n = 1 - 1/2^n, and s_n approaches 1 because 1/2^n approaches 0; note 1 gives the doubling argument; the dichotomy is repeatedly taking half of the remaining distance.; Australian Mathematical Sciences Institute, "Limiting sums," http://www.amsi.org.au/ESA_Senior_Years/SeniorTopic3/3a/3a_2content_2.html — a unit length halved repeatedly yields 1/2 + 1/4 + ... + 1/2^n = 1 - 1/2^n, which approaches 1; the limiting sum (1/2)/(1 - 1/2) equals 1.; Eric W. Weisstein, "Geometric Series," MathWorld, https://mathworld.wolfram.com/GeometricSeries.html — consecutive terms have a constant ratio, and the infinite sum converges when that ratio has absolute value less than 1.

Question. Why does one half, plus one quarter, plus one eighth, and so on forever, add up to one?

Who this is for. A reader who can add and compare fractions, and who has not studied series. Nothing here depends on a formula for infinite sums. The move used over and over is the fraction fact that half of 1/2^n is 1/2^(n+1): doubling the denominator multiplies the fraction by one half.

What "adds up to one" will mean. There is no last term, and there is no moment when an endless addition is finished. For this list, "the sum is 1" means that the running totals approach 1, and that the infinite sum is defined to be that limit. Wikipedia's article on this series states the definition and the value together: the sum is the limit of the first-n totals s_n = 1/2 + 1/4 + ... + 1/2^n, each finite total equals 1 - 1/2^n, and because 1/2^n approaches 0, those totals approach 1.

Step 1. Build the pieces by always cutting the unused part in half.

Start with a length of 1. Cut it into two equal pieces and set one piece aside. The piece set aside is 1/2. The unused part is the other 1/2.

Cut the unused part into two equal pieces and set one aside. That piece is 1/4. The unused part is now 1/4.

Cut the unused part again. The piece set aside is 1/8, and the unused part is 1/8.

Cut once more. The piece set aside is 1/16, and the unused part is 1/16.

Continue in the same way. The pieces set aside are

1/2, 1/4, 1/8, 1/16, ...

and each new piece is half of what was still unused before that cut. This is the unit-length construction in the AMSI notes on limiting sums: take a unit length, divide it into two equal pieces, and repeat the process on the second piece. Those notes record the pieces 1/2, 1/4, 1/8, 1/16, ..., and say that the pieces account for the whole unit in the limit.

The same halving is the picture in Zeno's dichotomy, as Wikipedia recounts it: to cross a length, cross half of it, then half of what remains, and so on. The question answered below is only what those lengths add up to.

Step 2. Add the first four pieces. Write the running total and what is left of 1.

After one piece the total is 1/2. What is left is 1 - 1/2 = 1/2. Half of what remains is 1/4, and that is the next piece.

After two pieces, add 1/4 to 1/2. Common denominator 4: 2/4 + 1/4 = 3/4. What is left is 1 - 3/4 = 1/4. Half of what remains is 1/8, and that is the next piece.

After three pieces, add 1/8 to 3/4. Common denominator 8: 6/8 + 1/8 = 7/8. What is left is 1 - 7/8 = 1/8. Half of what remains is 1/16, and that is the next piece.

After four pieces, add 1/16 to 7/8. Common denominator 16: 14/16 + 1/16 = 15/16. What is left is 1 - 15/16 = 1/16. Half of what remains is 1/32, the next piece.

The first four running totals, and the leftover beside each one, are:

1. total 1/2, leftover 1/2
2. total 3/4, leftover 1/4
3. total 7/8, leftover 1/8
4. total 15/16, leftover 1/16

At each of these stages the leftover is a positive fraction, so the total is still short of 1. The leftover equals the piece just set aside. The next piece is half of that leftover, and adding it leaves the other half unused.

Step 3. The same leftover rule holds for every finite stage, not only the first four.

Let T be the total of the first n pieces, ending with 1/2^n:

T = 1/2 + 1/4 + 1/8 + ... + 1/2^n

Double every fraction. Doubling 1/2 gives 1, doubling 1/4 gives 1/2, doubling 1/8 gives 1/4, and doubling the last piece gives 1/2^(n-1). So

2T = 1 + 1/2 + 1/4 + ... + 1/2^(n-1)

The tail after the leading 1 is T with its last piece removed:

1/2 + 1/4 + ... + 1/2^(n-1) = T - 1/2^n

Therefore

2T = 1 + T - 1/2^n

Subtract T from both sides:

T = 1 - 1/2^n

After n pieces the running total is 1 minus 1/2^n, and the leftover is exactly 1/2^n. Wikipedia's proof note reaches this identity by the same doubling. AMSI states it directly: after n steps the distance from 1 is 1/2^n, that is, 1/2 + 1/4 + ... + 1/2^n = 1 - 1/2^n. The four totals already added are the first four cases: 1 - 1/2 = 1/2, 1 - 1/4 = 3/4, 1 - 1/8 = 7/8, and 1 - 1/16 = 15/16.

Step 4. Each new term is half of what remains, so the leftover itself is halved.

The leftover after n pieces is 1/2^n. The next term is 1/2^(n+1). Half of 1/2^n is 1/2^(n+1), so the next term is half of what remains.

Add it. The new leftover is the old leftover minus the term just added:

1/2^n - 1/2^(n+1) = 2/2^(n+1) - 1/2^(n+1) = 1/2^(n+1)

The new running total is the old total plus that term:

(1 - 1/2^n) + 1/2^(n+1) = 1 - 1/2^(n+1)

which is the same identity one step later. The rule does not stop at four pieces. Whatever length is still unused, the next piece takes half of it and leaves the other half unused.

Step 5. The leftover shrinks to nothing, so the running totals approach 1.

The leftovers are

1/2, 1/4, 1/8, 1/16, 1/32, ...

Each one is positive, so no running total in the list is equal to 1. Stopping after finitely many pieces always leaves a gap. Each leftover is also half of the leftover before it, so the gap shrinks. Pick any positive fraction, however small. Enough halvings make 1/2^n smaller than that fraction. After 10 pieces the leftover is 1/1024. After 20 pieces it is 1/1048576.

Wikipedia draws the conclusion: as n grows, 1/2^n approaches 0, so the running total 1 - 1/2^n approaches 1. AMSI writes the same limit as 1/2 + 1/4 + 1/8 + ... = 1. The running totals begin 1/2, 3/4, 7/8, 15/16, and then 31/32, 63/64, and so on. They stay below 1, they never pass 1, and they get as close to 1 as you ask. That is what it means for them to approach 1. The infinite sum is defined to be this limit, so the sum is 1.

Step 6. The geometric-series formula checks the same value. It is not needed to see why.

Each term is the previous term multiplied by 1/2, so the list is a geometric series with first term 1/2 and common ratio 1/2. AMSI derives the limiting sum a/(1-r) when the absolute value of the common ratio is less than 1, and applies it here: (1/2)/(1 - 1/2) = 1. MathWorld describes this setting in general: a geometric series is one whose consecutive terms have a constant ratio, and the infinite sum converges when that ratio has absolute value less than 1. The value 1 agrees with Step 5. The reason the totals approach 1 is the remainder argument above, which uses only cutting a unit and adding fractions.

Takeaway. Each new term is half of what remains. Beside the running totals 1/2, 3/4, 7/8, and 15/16, the leftovers are 1/2, 1/4, 1/8, and 1/16. That leftover is halved at every later step, so it shrinks to nothing. The running totals are always 1 minus the leftover, they approach 1, and the endless sum is that limit.
