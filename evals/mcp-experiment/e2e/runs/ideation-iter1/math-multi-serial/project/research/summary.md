# summary

Sources: Geometric series partial sum identity: sum_{k=1}^n (1/2)^k = 1 - 1/2^n; Limit definition of convergent infinite series and harmonic series divergence counterexample; Binary representation identity: 0.111..._2 = 1

## Core Mechanism

The infinite sum 1/2 + 1/4 + 1/8 + 1/16 + ... adds terms of the form 1/2^n for n = 1, 2, 3, ... . Rather than trying to complete infinitely many additions one by one, mathematics defines the value of an infinite sum as the limit of its partial sums S_n (the running total after n terms): the unique number those totals approach arbitrarily closely.

The key invariant is the remaining shortfall to 1, written R_n = 1 - S_n:
- Before any terms (n = 0): S_0 = 0, remaining shortfall R_0 = 1.
- Each step adds exactly half of the current shortfall: at step n, the shortfall is 1/2^(n-1), so adding 1/2^n cuts the shortfall in half to R_n = 1/2^n.
- Therefore, for every finite n: S_n = (2^n - 1) / 2^n = 1 - 1/2^n. The leftover gap after n terms always equals the last term just added.

Why this forces the infinite sum to equal exactly 1 (neither smaller nor larger):
- No partial sum ever exceeds 1, because each step claims only half of what remains.
- No number strictly less than 1 can be the total. Pick any candidate x < 1; the gap 1 - x is positive. Since repeated halving shrinks 1/2^n below any positive threshold in finitely many steps, S_n eventually surpasses x and stays closer to 1 than x is.
- With every value below 1 eventually surpassed and 1 itself never crossed, 1 is the unique limit.

## Key Verified Numbers

Early partial sums (exact fractions and decimals):
- n = 1: term = 1/2, S_1 = 1/2 (0.5), gap = 1/2
- n = 2: term = 1/4, S_2 = 3/4 (0.75), gap = 1/4
- n = 3: term = 1/8, S_3 = 7/8 (0.875), gap = 1/8
- n = 4: term = 1/16, S_4 = 15/16 (0.9375), gap = 1/16
- n = 5: term = 1/32, S_5 = 31/32 (0.96875), gap = 1/32

Rapid collapse of the shortfall:
- n = 10: 2^10 = 1,024; S_10 = 1,023/1,024 (~0.999023); gap < 1/1,000
- n = 20: 2^20 = 1,048,576; S_20 = 1,048,575/1,048,576; gap < 10^-6 (under one-millionth)
- n = 30: 2^30 = 1,073,741,824; gap < 10^-9 (under one-billionth)

Base-2 equivalence: in binary, S_n is 0.11...1_2 (n ones), so the infinite sum is 0.111..._2 = 1, the base-2 counterpart of 0.999... = 1 in base 10.

## Where Simple Analogies Stop Being True

1. "You never reach 1, so the sum is just slightly less than 1." Every finite partial sum is strictly less than 1, which tempts learners to imagine a final step stopping infinitesimally short. In the real numbers, no positive gap is smaller than every 1/2^n; the limit is exactly 1, not "almost 1."
2. "Shrinking terms automatically add to a finite total." Terms approaching 0 is necessary for convergence, not sufficient: the harmonic series 1/2 + 1/3 + 1/4 + 1/5 + ... has terms shrinking to 0 yet diverges to infinity. Convergence here depends on geometric halving (each term taking a constant fraction of what remains), not merely shrinking terms.
3. "Doing infinitely many steps takes infinite time." Treating addition as equal-duration physical actions triggers Zeno's paradox objections ("you can never finish"). An infinite sum is a static limit of partial sums, not a task executed at one tick per term.
4. "The doubling trick alone proves S = 1." Writing 2S = 1 + S => S = 1 is valid only after convergence is established. Applied to a divergent sum like 1 + 2 + 4 + 8 + ..., the same algebra yields 2S = S - 1 => S = -1; the halving-shortfall mechanism is what justifies that a finite limit exists.
