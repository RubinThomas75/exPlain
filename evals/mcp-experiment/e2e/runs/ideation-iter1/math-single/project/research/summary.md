# summary

Sources: Standard real analysis: definition of infinite series as the limit of partial sums S_n = sum_{k=1}^n a_k; Geometric series closed form: sum_{k=1}^n (1/2)^k = 1 - (1/2)^n; Oresme (c. 1350): divergence of the harmonic series sum_{k=1}^infty 1/k

CORE MECHANISM
The infinite sum 1/2 + 1/4 + 1/8 + 1/16 + ... is a geometric series with first term 1/2 and constant ratio 1/2. Because you cannot complete infinitely many additions one by one, mathematics defines an infinite sum as the limit of its partial sums S_n (the running total after n terms). After n terms, S_n = 1 - 1/2^n = (2^n - 1)/2^n, leaving a remainder R_n = 1 - S_n = 1/2^n. The central invariant is that each new term equals exactly half of the current remainder: 1/2^(n+1) = (1/2) * R_n. Therefore every step cuts the remaining gap to 1 in half and can never overshoot 1. Why the sum is strictly 1 and nothing smaller: pick any number c < 1. The gap 1 - c is a fixed positive quantity, and repeated halving eventually makes 1/2^n smaller than 1 - c, pushing S_n above c. Since no partial sum ever exceeds 1, yet the partial sums surpass every number below 1, 1 is the unique least upper bound (the limit) of the partial sums. Equivalently, once convergence is known, doubling the sum gives 2S = 1 + S, so S = 1; in base 2 the series is 0.1111..._2 = 1.

KEY VERIFIED NUMBERS
- Step 1: 1/2 = 0.5 (remainder 1/2)
- Step 2: 1/2 + 1/4 = 3/4 = 0.75 (remainder 1/4)
- Step 3: 7/8 = 0.875 (remainder 1/8)
- Step 4: 15/16 = 0.9375 (remainder 1/16)
- Pattern: after n terms, total = (2^n - 1)/2^n, and the leftover to 1 always equals the exact fraction just added (1/2^n).
- Step 10: 1023/1024 (~0.99902), remainder 1/1024 (< 0.001).
- Step 20: 1,048,575/1,048,576, remainder 1/1,048,576 (less than one in a million).

WHERE SIMPLE ANALOGIES BREAK
1. 'Never reaching 1' vs. equaling 1: Every finite partial sum S_n is strictly less than 1, which leads people to think the infinite sum is 'almost 1' with a tiny leftover. In reality, the infinite sum is defined as the limit of the partial sums, not any finite partial sum; there is no smallest positive leftover, so the infinite sum is exactly 1.
2. Shrinking terms do not guarantee a finite sum: Assuming any infinite list of shrinking positive fractions converges is false. The harmonic series 1/2 + 1/3 + 1/4 + 1/5 + ... has terms approaching 0, yet its partial sums grow without bound. Convergence requires terms to shrink fast enough—here, halving the remaining gap at every step.
3. Physical or sequential-action limits: Framing the sum as physically dividing material or performing one addition per second breaks down because matter is discrete and endless equal-time steps never terminate. The sum is a mathematical limit of a sequence of totals, not the outcome of a physical process.
4. Formal algebra without convergence: Writing 2S = 1 + S => S = 1 is quick and illuminating, but treating an infinite sum like an ordinary number is only valid once convergence is established; the same manipulation on 1 + 2 + 4 + 8 + ... falsely yields -1.
