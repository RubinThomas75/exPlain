# summary

Sources: Elementary geometric series identity: S_n = sum_{k=1}^n (1/2)^k = 1 - (1/2)^n and limit_{n->infinity} S_n = 1; Archimedean property of real numbers (for any epsilon > 0, there exists integer n with 1/2^n < epsilon); Harmonic series divergence counterexample: sum_{k=1}^infinity 1/k diverges despite terms -> 0

Core question: Why does the infinite geometric series 1/2 + 1/4 + 1/8 + 1/16 + ... equal 1?

Verified numbers (partial sums S_n and remainders R_n = 1 - S_n):
- n=1: term 1/2, S_1 = 1/2 (0.5), remainder 1/2
- n=2: term 1/4, S_2 = 3/4 (0.75), remainder 1/4
- n=3: term 1/8, S_3 = 7/8 (0.875), remainder 1/8
- n=4: term 1/16, S_4 = 15/16 (0.9375), remainder 1/16
- n=5: term 1/32, S_5 = 31/32 (0.96875), remainder 1/32
- n=10: term 1/1024, S_10 = 1023/1024 (~0.999023), remainder 1/1024 < 0.001
- n=20: term 1/1,048,576, S_20 = 1,048,575/1,048,576, remainder < 10^-6
- General form: S_n = (2^n - 1)/2^n = 1 - 1/2^n, with remainder R_n = 1/2^n.

Core mechanism:
At every step n, the remaining gap to 1 equals the term just added (1/2^n). The next term (1/2^(n+1)) is exactly half of that remaining gap. This single invariant establishes both halves of why the limit is 1:
1. Never exceeds 1: because each addition claims only half of what remains, the other half is always left over. Every finite partial sum satisfies S_n < 1.
2. Cannot stop short of 1: any proposed ceiling c < 1 leaves a positive margin e = 1 - c. Repeated halving shrinks R_n = 1/2^n below any positive e (choosing n with 2^n > 1/e gives S_n > c; e.g., c = 0.999 is surpassed at n = 10). Therefore 1 is the unique least upper bound (limit) of the partial sums.

What 'adds up to 1' means:
You cannot literally complete infinitely many additions one by one. In mathematics, an infinite sum is defined as the limit of its finite partial sums: the unique target they approach arbitrarily closely. Every finite partial sum is strictly less than 1, yet the infinite sum is exactly 1 (not 'almost 1'). In base 2, this is 0.1111..._2 = 1, the binary counterpart of 0.999..._10 = 1.

Secondary algebraic check: setting S = 1/2 + 1/4 + 1/8 + ... gives 2S = 1 + S, so S = 1. However, this step is only legitimate after convergence is established; applying the same manipulation blindly to divergent series such as 1 + 2 + 4 + 8 + ... produces the nonsensical result S = -1.

Where simple analogies and intuitions break:
- Physical division: real objects, lengths, or liquids cannot be halved indefinitely (atomic/measurement limits), whereas mathematical fractions can.
- Step-by-step time: assigning a fixed duration to each term makes the process seem impossible to finish; shrinking step durations to match assumes convergence of the same series.
- 'Shrinking terms always converge': terms going to 0 is necessary but not sufficient. The harmonic series 1 + 1/2 + 1/3 + 1/4 + ... also has terms approaching 0, yet its partial sums grow without bound. Convergence here depends on the constant halving ratio (each term cutting the remaining gap in half).
- 'Approaches' vs. 'equals': saying the sum is 'practically 1' blurs finite partial sums (strictly below 1) with the infinite sum (defined as the exact limit, 1).
