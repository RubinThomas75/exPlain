# summary

Sources: Elementary real analysis: partial sums and convergence of geometric series sum_{k=1}^infty r^k = r/(1-r) for |r| < 1; Counterexample: divergence of the harmonic series sum_{k=1}^infty 1/k

CORE MECHANISM
The infinite sum 1/2 + 1/4 + 1/8 + 1/16 + ... is a geometric series with first term a = 1/2 and ratio r = 1/2. After n terms, the partial sum is S_n = 1 - 1/2^n and the leftover gap to 1 is R_n = 1 - S_n = 1/2^n.

Why the gap always equals the last term: starting with a gap of 1, the first term (1/2) takes half of that gap and leaves 1/2. At every step n, the next term 1/2^(n+1) is exactly half of the current remainder 1/2^n, splitting the leftover evenly so half joins the sum and half remains: S_(n+1) = (1 - 1/2^n) + 1/2^(n+1) = 1 - 1/2^(n+1).

What 'adds up to 1' means: no finite step lands on 1 (since 1 - 1/2^n < 1 for every finite n). Instead, 1 is the unique limit of the partial sums. Two facts lock it in: (1) S_n never exceeds 1, and (2) the remainder 1/2^n can be made smaller than any positive tolerance epsilon by taking enough terms. Equivalently, no smaller target 1 - delta (for any delta > 0) can be the sum, because once 1/2^n < delta, the partial sum has already passed 1 - delta.

Algebraic cross-check (valid once convergence is established): if S = 1/2 + 1/4 + 1/8 + ..., then 2S = 1 + 1/2 + 1/4 + ... = 1 + S, giving S = 1. This mirrors the general convergent geometric series formula a / (1 - r) = (1/2) / (1 - 1/2) = 1.

KEY VERIFIED NUMBERS
- n=1: S_1 = 1/2 = 0.5, remainder = 1/2
- n=2: S_2 = 3/4 = 0.75, remainder = 1/4
- n=3: S_3 = 7/8 = 0.875, remainder = 1/8
- n=4: S_4 = 15/16 = 0.9375, remainder = 1/16
- n=5: S_5 = 31/32 = 0.96875, remainder = 1/32
- n=10: S_10 = 1023/1024 ≈ 0.999023 (remainder 1/1024, under 0.1%)
- n=20: S_20 = 1,048,575/1,048,576 ≈ 0.99999905 (remainder < 10^-6, less than one-millionth)
- Base-2 equivalence: 1/2 + 1/4 + 1/8 + ... = 0.111... (base 2) = 1, the binary counterpart to 0.999... (base 10) = 1 (where each digit removes 9/10 of what remains).

WHERE SIMPLE ANALOGIES STOP BEING TRUE
1. 'It eventually hits 1 at the last step': False. There is no final term and no finite n with S_n = 1. Equality to 1 is a statement about the limit of the sequence of partial sums (zero gap left over), not the outcome of completing a last addition.
2. 'Any sum whose terms shrink to zero must have a finite total': False. Terms approaching 0 is necessary but not sufficient. The harmonic series 1 + 1/2 + 1/3 + 1/4 + ... has terms shrinking to 0 yet grows without bound. Here convergence holds because terms shrink geometrically, cutting the remaining gap by a constant factor (1/2) at every step.
3. 'The 2S - S algebraic trick proves any infinite sum': False. Treating an infinite sum like a finite variable requires knowing it converges first. Applied blindly to 1 + 2 + 4 + 8 + ..., setting T = 1 + 2T produces the invalid claim T = -1.
4. 'Step-by-step physical completion': Analogies framed as performing steps sequentially in the physical world run into two snags—physical matter/measurement is not infinitely divisible, and constant time per step means infinitely many steps never finish (whereas assuming step durations also halve presupposes the very convergent sum being explained).
