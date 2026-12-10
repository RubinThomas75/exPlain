# Mechanism in steps

Sources: Wikipedia, Binary search, Procedure, https://en.wikipedia.org/wiki/Binary_search (page read 2026-12-10); Frank Pfenning, 15-122 Lecture 6 Binary Search, Carnegie Mellon University, https://www.cs.cmu.edu/~122q/handouts/lectures/06-binsearch.pdf; Knuth, The Art of Computer Programming, section 6.2.1 Algorithm B, as summarized at https://marcelaldecoa.github.io/knuth-taocp/course/module-07-searching/

The procedure used here is the inclusive-bound loop from Wikipedia, not a variant. For a list A of n items sorted so that A[0] <= A[1] <= ... <= A[n-1], and a target T:

1. Set L to 0 and R to n-1. The target, if it is present, lies somewhere from L through R, inclusive.
2. If L > R, the range is empty. Stop. The target is not in the list.
3. Set m to L + floor((R - L) / 2). That is the middle index of what remains. Wikipedia uses this form rather than (L+R)/2.
4. If A[m] < T, every still-possible index at or before m is too small, because the list is sorted. Set L to m+1 and go back to step 2.
5. If A[m] > T, every still-possible index at or after m is too large. Set R to m-1 and go back to step 2.
6. Otherwise A[m] equals T. Return m.

The same loop in the form a viewer who can follow a loop can read:

lo = 0
hi = n - 1
while lo <= hi:
    mid = lo + (hi - lo) // 2
    if names[mid] < target:
        lo = mid + 1
    else if names[mid] > target:
        hi = mid - 1
    else:
        found at mid

Pfenning's lecture uses a different bound convention (lo inclusive, hi exclusive, loop while lo < hi) and the same idea: the middle of the current subarray tells you which half can still hold the target. Knuth's Algorithm B, in the course summary of section 6.2.1, uses 1-based bounds l and u, sets i to floor((l+u)/2), and then sets u to i-1 or l to i+1. The invariant in that summary is: if the key is present, it lies between K_l and K_u. Each successful shrink excludes the middle index, so the range actually gets smaller. Setting lo to mid, instead of mid+1, when the middle is too small can leave the range unchanged and the loop may never end.

Why a whole side becomes impossible, once the list is sorted: if the middle name is alphabetically before the target, every name before that middle is also before the target, because those names come before the middle. None of them is the target. The middle itself was just compared, so it is out too. The mirror argument applies when the middle name is after the target.

The eliminated part is the half that cannot contain the target. It is not always a perfect split of the current count. floor((R-L)/2) picks one index. The two sides of that index can differ by one name, and the middle name leaves as well. CLRS still describes the step as eliminating half the sequence and halving what remains; Wikipedia says the half that cannot contain the target is eliminated. For teaching, say that, and show the real counts rather than painting a 50 percent cut the arithmetic did not make.

Pfenning's count, for a length that is a power of two, 2^k: each iteration cuts the subarray size in half, so there are at most about k+1 iterations. That is the honest meaning of a handful of looks on a long list. This video can show the handful on one short list without introducing big-O notation.
