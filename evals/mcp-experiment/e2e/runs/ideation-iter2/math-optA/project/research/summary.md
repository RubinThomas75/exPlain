# summary

Sources: Standard real analysis: geometric series sum_{n=1}^{infty} r^n = r/(1-r) for |r| < 1; Verified partial-sum identity S_n = 1 - 2^{-n} and harmonic series divergence counterexample

## Core Mechanism
The infinite sum S = 1/2 + 1/4 + 1/8 + 1/16 + ... is understood through its partial sums S_n (the sum of the first n terms) and the remaining gap to 1, R_n = 1 - S_n.

- Halving invariant: starting from a gap of 1, each new term adds exactly half of what remains (a_n = R_{n-1}/2), leaving the other half still unaccounted for (R_n = R_{n-1}/2 = 1/2^n).
- Closed form: after n terms, S_n = (2^n - 1) / 2^n = 1 - 1/2^n. Notice that at every step, the leftover gap equals the term just added.
- Why the infinite sum equals 1: the value of an infinite sum is defined as the limit of its partial sums, not the outcome of completing infinitely many additions. For any positive shortfall epsilon > 0, choosing n > log_2(1/epsilon) forces R_n = 1/2^n < epsilon. Because S_n < 1 for every finite n yet surpasses every number below 1, 1 is the unique limit (and least upper bound): the sum can neither exceed 1 nor fall short of 1 by any nonzero amount.
- Secondary cross-check: once convergence is established, doubling gives 2S = 1 + (1/2 + 1/4 + 1/8 + ...) = 1 + S, so S = 1. Equivalently, in base 2 this sum is 0.111..._2 = 1 (the binary counterpart of 0.999..._10 = 1).

## Key Verified Numbers
- n = 1: term 1/2, partial sum 1/2 (0.5), leftover 1/2
- n = 2: term 1/4, partial sum 3/4 (0.75), leftover 1/4
- n = 3: term 1/8, partial sum 7/8 (0.875), leftover 1/8
- n = 4: term 1/16, partial sum 15/16 (0.9375), leftover 1/16
- n = 10: term 1/1024, partial sum 1023/1024 (~0.9990), leftover 1/1024 (< 0.001)
- n = 20: term 1/1,048,576, leftover < 0.000001 (less than one-millionth)

## Where Simple Analogies Stop Being True
1. Reaching vs. approaching (no final step): Every finite partial sum is strictly less than 1 (S_n = 1 - 1/2^n < 1). Saying the infinite sum equals 1 does not mean a last term eventually lands on 1; it means the infinite sum is defined as the limit that the partial sums trap uniquely from below.
2. Shrinking terms do not guarantee a finite sum: Terms going to 0 is necessary but not sufficient. In the harmonic series 1/2 + 1/3 + 1/4 + 1/5 + ..., each term also shrinks toward 0, yet the partial sums grow past every bound (diverge to infinity). Convergence here depends on the constant geometric ratio r = 1/2 < 1 cutting the remaining gap in half every step.
3. Physical processes cannot perform infinitely many halvings: Real-world subdivision or step-by-step analogies eventually run into physical limits (finite resolution, atomic scales, minimum duration). Assuming each step takes equal elapsed time also conflates infinitely many terms with infinite time (the trap behind Zeno's dichotomy).
4. Algebraic shortcuts require convergence first: Treating S like an ordinary number in 2S = 1 + S is only valid because S converges. Applying the same trick to the divergent sum T = 1 + 2 + 4 + 8 + ... produces 2T = T - 1, giving the nonsensical ordinary sum T = -1.
