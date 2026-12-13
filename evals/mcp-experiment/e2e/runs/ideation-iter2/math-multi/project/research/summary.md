# summary

Sources: Apostol, T. M., Calculus, Vol. 1 (2nd ed., Wiley, 1967), Ch. 10: Infinite Series (geometric series and partial sums); Spivak, M., Calculus (4th ed., Publish or Perish, 2008), Ch. 23: Infinite Series (convergence of geometric series and divergence of the harmonic series); Courant, R. & Robbins, H., What Is Mathematics? (2nd ed., Oxford University Press, 1996), Ch. II & Ch. VI (geometric progressions, limits, and Zeno's paradox)

CORE MECHANISM
The infinite sum 1/2 + 1/4 + 1/8 + 1/16 + ... is defined by the limit of its finite partial sums S_n = 1/2 + 1/4 + ... + 1/2^n, not by completing infinitely many additions. After n terms, S_n = 1 - 1/2^n, so the remaining gap to 1 is R_n = 1 - S_n = 1/2^n. The next term is 1/2^(n+1) = R_n/2: each addition covers exactly half of what remains and leaves the other half behind. Every S_n stays strictly less than 1, yet the gap shrinks below any positive margin epsilon once n > log_2(1/epsilon). Because 1 is the least upper bound of the partial sums and the leftover approaches 0, the sum equals 1. The finite identity 2*S_n - S_n = 1 - 1/2^n proves the formula directly. Equivalently, this is a geometric series with first term a = 1/2 and ratio r = 1/2, giving a/(1 - r) = 1, and in base 2 it is 0.1111..._2 = 1 (the binary counterpart of 0.9999..._10 = 1).

KEY VERIFIED NUMBERS
- Partial sums follow S_n = (2^n - 1)/2^n, always one unit of the current denominator short of 1: S_1 = 1/2 (gap 50%), S_2 = 3/4 (gap 25%), S_3 = 7/8 (gap 12.5%), S_4 = 15/16 (gap 6.25%).
- Exponential decay of the gap: at n = 10, S_10 = 1023/1024 (~0.99902, gap 1/1024 < 0.001); at n = 20, S_20 = 1,048,575/1,048,576 (gap < 10^-6, under one in a million); at n = 30, the gap is 1/1,073,741,824 (< 10^-9, under one in a billion).

WHERE SIMPLE ANALOGIES STOP BEING TRUE
1. 'Reaching 1 on a last step': Finite addition lands on a final answer, so learners expect some last term to hit 1. No finite S_n ever reaches 1; 'equals 1' means 1 is the unique limit the partial sums approach.
2. 'Shrinking terms always give a finite sum': Terms tending to 0 is necessary but not sufficient. The harmonic series 1/2 + 1/3 + 1/4 + ... also has terms shrinking to 0, yet its partial sums grow without bound. Convergence here depends on halving the leftover at every step.
3. 'Unchecked 2S - S = 1 algebra': Treating an infinite sum as a single number S assumes convergence first; the same formal manipulation on 1 + 2 + 4 + 8 + ... falsely yields S = -1. Computing 2*S_n - S_n = 1 - 1/2^n on finite sums first avoids this trap.
4. 'Physical halving forever': Real-world halving metaphors (cutting matter or subdividing intervals in space or time) hit physical limits and risk conflating mathematical convergence with Zeno's dichotomy paradox; the identity is purely about numbers and limits.
