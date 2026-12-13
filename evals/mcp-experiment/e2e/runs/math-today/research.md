# Research

The series is one half, plus one quarter, plus one eighth, and so on:

\[
\frac{1}{2} + \frac{1}{4} + \frac{1}{8} + \frac{1}{16} + \cdots = \sum_{k=1}^{\infty} \left(\frac{1}{2}\right)^k
\]

The claim used in the video: the sum is 1, because the partial sums are \(1 - 1/2^n\) and the leftover \(1/2^n\) goes to 0. Nothing below is taken from another exPlain scene.

## Sources opened

1. Wikipedia, "1/2 + 1/4 + 1/8 + 1/16 + ⋯", https://en.wikipedia.org/wiki/1/2_%2B_1/4_%2B_1/8_%2B_1/16_%2B_%E2%8B%AF (page fetched 2026-12-10).
2. Gregory Hartman, *APEX Calculus*, section 9.2 "Infinite Series", with editors Sean Fitzpatrick, Alex Jordan, and Carly Vollet. https://opentext.uleth.ca/apex-calculus/sec_series.html (full section text opened).
3. MathCS.org, Real Analysis, Example 4.1.3(a), https://mathcs.org/analysis/reals/numser/answers/geomharm.html (page fetched 2026-12-10).

A SymPy check, run in this workspace, agrees with those partial sums. It is a calculation, not a fourth published source. For \(k\) from 1 to \(n\), `summation((1/2)**k, (k, 1, n))` equals \(1 - 1/2^n\) for each \(n\) from 1 through 10.

## What the sum means

Wikipedia defines the sum as the limit of the partial sums, if that limit exists. The partial sum of the first \(n\) terms is

\[
s_n = \frac{1}{2} + \frac{1}{4} + \cdots + \frac{1}{2^n}.
\]

Wikipedia states that \(s_n = 1 - 1/2^n\), and that \(1/2^n\) approaches 0, so \(s_n\) approaches 1.

APEX starts from the same sequence \(\{1/2^n\} = 1/2, 1/4, 1/8, \ldots\) and computes

- \(S_1 = 1/2\)
- \(S_2 = 1/2 + 1/4 = 3/4\)
- \(S_3 = 7/8\)
- \(S_4 = 15/16\)

and the general formula \(S_n = (2^n - 1)/2^n = 1 - 1/2^n\). The limit of \(S_n\) is 1, and APEX defines that to be the sum of the series. In APEX's words, the series \(\sum 1/2^n\) converges, and the sum is 1. APEX's definition: \(S_n\) is the sum of the first \(n\) terms; the series converges to \(L\) when the sequence of partial sums converges to \(L\).

Checked partial sums, all equal to \(1 - 1/2^n\):

| \(n\) | \(S_n\) | leftover \(1/2^n\) |
| --- | --- | --- |
| 1 | 1/2 | 1/2 |
| 2 | 3/4 | 1/4 |
| 3 | 7/8 | 1/8 |
| 4 | 15/16 | 1/16 |
| 5 | 31/32 | 1/32 |
| 6 | 63/64 | 1/64 |
| 7 | 127/128 | 1/128 |
| 8 | 255/256 | 1/256 |
| 9 | 511/512 | 1/512 |
| 10 | 1023/1024 | 1/1024 |

\(1/1024 < 1/1000\). After ten pieces the leftover is already smaller than one thousandth, and the partial sum is \(1023/1024\).

## Two derivations of the closed form

Wikipedia's note multiplies the finite sum by 2:

\[
2 s_n = 1 + \left(s_n - \frac{1}{2^n}\right),
\]

because doubling shifts every term one place to the left and produces a leading 1, while the last doubled term \(1/2^{n-1}\) is \(s_n\) with the final \(1/2^n\) removed. Subtracting \(s_n\) leaves \(s_n = 1 - 1/2^n\).

MathCS Example 4.1.3(a) divides by 2 instead of multiplying by 2:

\[
s_n - \tfrac{1}{2} s_n = \tfrac{1}{2} - \tfrac{1}{2^{n+1}},
\]

so \(s_n = 2\left(1/2 - 1/2^{n+1}\right) = 1 - 1/2^n\). The limit is 1 because \(1/2^{n+1}\) goes to 0. MathCS is explicit that this is the definition of convergence for this geometric series.

Both derivations are finite algebra plus a limit. They do not require a convergence test beyond the closed form. APEX also records the general geometric sum starting at \(n = 0\): for \(r \neq 1\), \(1 + r + \cdots + r^{n-1} = (1 - r^n)/(1 - r)\), and the infinite sum is \(1/(1-r)\) when \(|r| < 1\). Our series drops the leading 1. With \(r = 1/2\), \(\sum_{k=1}^{n} (1/2)^k = 1 - 1/2^n\), and the infinite sum is 1. The video does not need the general-\(r\) formula on screen. The halving story is this ratio.

## The leftover piece

After \(n\) terms, the unpainted amount is \(1 - S_n = 1/2^n\).

That leftover equals the term just added, which is also \(1/2^n\). It equals the whole tail still unpainted, \(\sum_{k=n+1}^{\infty} (1/2)^k\), because that tail is a copy of the original series scaled by \(1/2^n\), and the original series sums to 1. So three descriptions name one number:

- the empty region after \(n\) pieces,
- the piece just painted,
- the sum of every piece still to come.

The middle and the first match because each new term is half of what remained. Before the \(n\)th stroke the empty area is \(1/2^{n-1}\). The stroke paints half of it, \(1/2^n\), and leaves the other half, also \(1/2^n\). The two rectangles are congruent, not merely equal in area. This equality is special to cutting the remainder in half. A different ratio would leave a remainder that is not the same shape as the piece just added.

Wikipedia's lead figure draws the first six summands as portions of a square, and a second figure places the same series on the real line. The square in the video is that identity drawn as area: a unit square has area 1, the painted area after \(n\) cuts is \(S_n\), and the empty rectangle has area \(1/2^n\). It is not a separate theorem.

The real functions \(s(x) = 1 - 2^{-x}\) and \(r(x) = 2^{-x}\) pass through those integer values. They are the closed form extended off the positive integers so a graph can be sampled. The checked claims are the integer partial sums. The graph must pass through those points and must not show a different partial sum.

## Where the picture stops being the whole truth

- No finite partial sum equals 1. \(S_n = 1 - 1/2^n\) is always a little under one. "Adds up to one" means the limit of the partial sums is 1, which is how Wikipedia and APEX define the sum of the series. The screen should not show a finite stack that lands exactly on 1.
- You do not finish infinitely many brushstrokes. The empty area after \(n\) strokes is an exact fraction. The infinite sum is the limit of those fractions' complements, not a last stroke that closes the square.
- Wikipedia ties the series to Zeno's dichotomy and to Achilles and the tortoise: the lengths (or the times, if each piece takes time proportional to its length) add to a finite total. Wikipedia also records the objection that a finite sum does not answer Zeno if the puzzle is about dividing a continuum into infinitely many actual parts, rather than about the sum of those parts. This video explains the sum. It does not claim to dissolve that philosophical question. The narration should not say the square "solves Zeno."
- Pieces getting smaller is visible here, and \(1/2^n \to 0\) is the reason this remainder vanishes. APEX's same section shows other series whose partial sums do not settle (squares of the integers grow; an alternating 1, −1 oscillates). The video does not teach those examples. One spoken caution is enough: the reason is this leftover, not merely that the pieces get small.
- The phrase "the leftover matches the piece you just painted" is exact for ratio 1/2. It is not a fact about every series of fractions.

## What the audience can take without a series course

They already add halves, quarters, and eighths. The new idea is the partial sum: stop after \(n\) pieces and look at the total and at what is still empty. The general statement is one sentence they can see: after \(n\) pieces the empty amount is \(1/2^n\), and the painted amount is one minus that. "Forever" means \(n\) can be as large as you like, so the empty amount can be driven under any positive fraction you name, including one thousandth.
