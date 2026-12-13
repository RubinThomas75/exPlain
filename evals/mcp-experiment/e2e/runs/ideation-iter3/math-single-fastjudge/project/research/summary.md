# summary

# Research Summary: Why 1/2 + 1/4 + 1/8 + ... = 1

## Core Mathematical Structure
The sum 1/2 + 1/4 + 1/8 + 1/16 + ... starts from a total budget of 1 and adds terms formed by repeated halving. Pairing each running total (partial sum S_n) with its remaining shortfall (1 - S_n) exposes an exact step-by-step invariant:

- After 1 term: S_1 = 1/2, leftover = 1 - 1/2 = 1/2.
- After 2 terms: S_2 = 1/2 + 1/4 = 3/4, leftover = 1/4.
- After 3 terms: S_3 = 3/4 + 1/8 = 7/8, leftover = 1/8.
- After 4 terms: S_4 = 7/8 + 1/16 = 15/16, leftover = 1/16.
- After 10 terms: S_10 = 1023/1024, leftover = 1/1024.
- After 20 terms: S_20 = 1,048,575/1,048,576, leftover = 1/1,048,576.

In general, after n terms, S_n = (2^n - 1)/2^n = 1 - 1/2^n, leaving 1/2^n remaining. At every stage, the leftover equals the most recent term added. Because the next term is half of the previous term, each new addition equals exactly half of what remains, cutting the leftover in half without ever exceeding 1.

## Why the Sum Equals Exactly 1
Two complementary facts pin the infinite sum to 1:
1. **Strict ceiling at 1:** Taking only half of the remaining room guarantees every partial sum satisfies S_n < 1; the total can never overshoot 1.
2. **No smaller value survives:** Any candidate below 1 leaves a fixed positive gap, and repeated halving beats any positive gap in finitely many steps (1/1024 < 1/1000 at n = 10; 1/1,048,576 < 1/1,000,000 at n = 20). Since the leftover shrinks below every positive threshold, the partial sums approach 1 and no other number.

An elementary finite check confirms S_n = 1 - 1/2^n directly: doubling S_n = 1/2 + 1/4 + ... + 1/2^n yields 2S_n = 1 + 1/2 + ... + 1/2^(n-1); subtracting S_n cancels every middle term, leaving S_n = 1 - 1/2^n.

## Audience Misconceptions
The viewer handles fractions comfortably but has not studied infinite series or limits:
- **"Infinitely many positive terms must grow to infinity."** Countered by showing each new term takes only half of the remaining room below 1.
- **"Since no finite step equals 1, the sum is slightly less than 1."** Countered by showing every shortfall below 1 is surpassed in finitely many steps.

## Scope Boundaries
Stay grounded in concrete fractions and plain language. Omit sigma notation, formal epsilon-N limit definitions, the general a/(1-r) formula, convergence tests, harmonic-series comparisons, and philosophical Zeno detours.
