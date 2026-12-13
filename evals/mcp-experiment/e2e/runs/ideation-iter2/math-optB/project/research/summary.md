# summary

Sources: Geometric series convergence: sum_{k=1}^infty r^k = r/(1-r) for |r| < 1; Partial sum identity S_n = 1 - 1/2^n (induction on geometric progressions); Harmonic series divergence (Oresme grouping proof)

CORE MECHANISM
The infinite sum 1/2 + 1/4 + 1/8 + 1/16 + ... is a geometric series with first term 1/2 and constant ratio 1/2. Instead of adding infinitely many terms at once, track two coupled quantities after n terms:
- Partial sum: S_n = 1/2 + 1/4 + ... + 1/2^n = (2^n - 1)/2^n = 1 - 1/2^n.
- Remaining gap to 1: R_n = 1 - S_n = 1/2^n.

The core mechanism is what happens from step n to step n+1: the remaining gap is 1/2^n, and the next term added is 1/2^(n+1), which is exactly half of R_n. Adding half of what remains leaves the other half behind, so R_(n+1) = 1/2^(n+1). Because each step cuts the remaining gap in half:
1. S_n never reaches or exceeds 1 (R_n = 1/2^n > 0 for every finite n).
2. S_n cannot stop short of 1 at any smaller value 1 - d (for any d > 0), because repeated halving eventually makes 1/2^n < d, pushing S_n strictly above 1 - d.
Thus 1 is the unique number the partial sums approach arbitrarily closely—the least upper bound and limit of the sequence S_n. That limit is what 'adds up to 1' means for an infinite sum.

KEY VERIFIED NUMBERS
- n = 1: sum = 1/2 (0.5), leftover = 1/2
- n = 2: sum = 3/4 (0.75), leftover = 1/4
- n = 3: sum = 7/8 (0.875), leftover = 1/8
- n = 4: sum = 15/16 (0.9375), leftover = 1/16
- n = 10: sum = 1023/1024 (about 0.99902), leftover = 1/1024 (< 0.001, under one thousandth)
- n = 20: sum = 1,048,575/1,048,576, leftover = 1/1,048,576 (< 0.000001, under one millionth)
- General threshold: to make the leftover smaller than any positive margin epsilon, pick n with 2^n > 1/epsilon.
- Base-2 parallel: 1/2 + 1/4 + 1/8 + ... is 0.111... in binary, the base-2 counterpart of 0.999... = 1 in base 10.

WHERE SIMPLE ANALOGIES STOP BEING TRUE
1. Reaching 1 at a final step vs. approaching a limit: No finite step ever lands on 1; there is always a positive leftover of 1/2^n. An infinite sum is not ordinary addition finished at a last term—it is defined as the limit of the partial sums S_n as n grows without bound.
2. Shrinking terms do not guarantee a finite sum: It is tempting to conclude that any sum whose terms shrink to 0 must settle to a finite number. False—the harmonic series 1 + 1/2 + 1/3 + 1/4 + ... has terms approaching 0, yet its partial sums grow past every bound (e.g., 1/3 + 1/4 > 1/2 and 1/5 + 1/6 + 1/7 + 1/8 > 1/2). Convergence here depends on the terms shrinking by a constant factor less than 1 (here 1/2) at every step.
3. The doubling shortcut assumes convergence first: Writing S = 1/2 + 1/4 + 1/8 + ..., then 2S = 1 + S, yields S = 1 cleanly, but applying the exact same algebra to a divergent sum T = 1 + 2 + 4 + 8 + ... produces 2T = T - 1, hence T = -1. The algebraic trick confirms the value only after convergence is established from the shrinking remainder.
4. Physical divisibility and finite-time analogies break down: Real-world processes eventually hit physical limits (smallest particles, measurement precision, or constant time per action), whereas mathematically there is no smallest positive fraction and no clock—only an infinite sequence of exact rational partial sums whose unique limit is 1.
