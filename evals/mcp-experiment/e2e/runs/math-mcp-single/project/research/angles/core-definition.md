# core-definition

Sources: https://en.wikipedia.org/wiki/Geometric_series; Young, Cynthia Y. Precalculus. John Wiley & Sons, 2010, p. 966 (finite geometric sum, cited from the Wikipedia article); Varberg, Dale; Purcell, Edwin J.; Rigdon, Steven E. Calculus. 9th ed. Pearson Prentice Hall, p. 456 (convergence for |r|<1, cited from the Wikipedia article)

The series in the brief is the infinite geometric series

1/2 + 1/4 + 1/8 + 1/16 + … = sum_{k=1}^{∞} (1/2)^k.

A geometric series sums a geometric progression: each term is the previous term multiplied by one fixed common ratio. Here the first term is a = 1/2 and the common ratio is r = 1/2. Counting from k = 1, the k-th term is (1/2)^k. Each term is also the geometric mean of its neighbors.

The partial sum of the first n terms is exact, with no limit involved:

s_n = sum_{k=1}^{n} (1/2)^k = 1 − (1/2)^n = (2^n − 1) / 2^n.

The finite formula for a + ar + … + ar^n (n+1 terms, starting at the 0-th power) is a(1 − r^{n+1})/(1 − r) when r ≠ 1. Starting instead at k = 1 with a = r = 1/2 gives (1/2)·(1 − (1/2)^n)/(1/2) = 1 − (1/2)^n.

The same identity is a finite subtraction. Let s_n be the sum of the first n terms. Then (1/2)·s_n is that list shifted one term forward, so

s_n − (1/2)·s_n = 1/2 − 1/2^{n+1},

and therefore s_n = 1 − 1/2^n.

An infinite geometric series sum_{k=0}^{∞} a r^k converges when |r| < 1, and the sum is a/(1 − r). It diverges when |r| > 1, and it does not converge when |r| = 1. For this series a = 1/2 and r = 1/2, so |r| < 1 and

sum_{k=1}^{∞} (1/2)^k = (1/2) / (1 − 1/2) = 1.

“The sum is 1” means the limit of the partial sums is 1. No finite partial sum equals 1. After n terms the missing amount is exactly (1/2)^n, which tends to 0, so s_n tends to 1.

SymPy’s summation of (1/2)**k from k = 1 to n agrees with 1 − (1/2)^n. The first partial sums are 1/2, 3/4, 7/8, 15/16, 31/32, 63/64, and 127/128. After ten terms the sum is 1023/1024.

This video uses only the ratio 1/2. The general formula is the reason the arithmetic is not a coincidence, but the audience does not need a symbol for an arbitrary ratio.
