# summary

# Why 1/2 + 1/4 + 1/8 + ... = 1

## Core Mechanism
Define the n-th partial sum as `S_n = 1/2 + 1/4 + ... + 1/2^n` and the leftover (gap to 1) as `R_n = 1 - S_n`. At each step, the next term is half of what remains:

`1/2^{n+1} = (1/2) * (1/2^n) = (1/2) * R_n`

Taking half of the leftover leaves the other half behind, so the remainder always equals the last term added:

`R_n = 1/2^n` and `S_n = 1 - 1/2^n`

Thus `S_n + R_n = 1` at every step, while repeated halving shrinks `R_n` toward 0 and pushes `S_n` toward 1.

## Verified Concrete Milestones
- `S_1 = 1/2 = 0.5` (`R_1 = 1/2`)
- `S_2 = 3/4 = 0.75` (`R_2 = 1/4`)
- `S_3 = 7/8 = 0.875` (`R_3 = 1/8`)
- `S_4 = 15/16 = 0.9375 > 0.9` (`R_4 = 1/16 = 0.0625`)
- `S_7 = 127/128 ≈ 0.9922 > 0.99` (`R_7 = 1/128 ≈ 0.0078`)
- `S_10 = 1023/1024 ≈ 0.99902 > 0.999` (`R_10 = 1/1024 ≈ 0.00098`)
- `R_20 = 1/2^20 = 1/1,048,576 < 1/1,000,000` (less than one millionth remains)

## Equivalent Intuition Checks
Three ways to verify the result (leaving visual choices open):
1. **Geometric halving**: Repeatedly claiming half of what remains from a whole unit leaves an unclaimed piece equal to the term just added, directly giving `S_n = 1 - 1/2^n`.
2. **Rival-ceiling elimination**: Partial sums never pass 1 because each step takes only half the remaining gap. No smaller ceiling `c < 1` can cap the sum either: for any gap `1 - c > 0`, repeated halving eventually makes `1/2^n < 1 - c`, so `S_n > c` (`n=4` passes 0.9, `n=7` passes 0.99, `n=10` passes 0.999). Never exceeding 1 while surpassing every value below 1 singles out 1 as the limit.
3. **Finite doubling**: Avoid writing `2S = 1 + S` before justifying convergence. Double the finite partial sum instead: `2S_n = 1 + 1/2 + ... + 1/2^{n-1} = 1 + S_n - 1/2^n`. Subtracting `S_n` gives `S_n = 1 - 1/2^n` via ordinary arithmetic; only then let `n` grow so `1/2^n -> 0`.

## Pitfalls & Caveats
- **No finite step reaches 1**: For every finite `n`, `S_n = 1 - 1/2^n < 1`. "Adds up to 1" means the partial sums approach 1 as the leftover shrinks to nothing, not that a final term hits 1.
- **Zeno equal-time-step confusion**: Assuming each halved step takes a fixed amount of time makes infinitely many steps seem unfinishable. An infinite sum measures a limit of partial sums, and at constant rate, halved portions take halved times that sum to a finite total.
- **Shrinking terms do not always converge**: Terms tending to 0 is necessary, not sufficient (e.g., `1/2 + 1/3 + 1/4 + ...` grows without bound). Convergence holds here because each term halves the remaining gap, driving `R_n = 1/2^n` to 0.
