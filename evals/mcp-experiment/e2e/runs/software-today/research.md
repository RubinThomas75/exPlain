# Research: finding one name by binary search

The video follows the ordinary iterative search that compares the middle entry and returns when it matches. It does not follow insertion-point bisection, and it does not follow the version that postpones the equality test until one entry remains.

## Sources actually opened

1. Wikipedia, “Binary search algorithm,” https://en.wikipedia.org/wiki/Binary_search_algorithm (opened 2026-12-10).
2. Robert Sedgewick and Kevin Wayne, *Algorithms, 4th Edition*, §1.1, the binary-search subsection and `BinarySearch.java`, https://algs4.cs.princeton.edu/11model/ and https://algs4.cs.princeton.edu/11model/BinarySearch.java.html (opened 2026-12-10).
3. Paul E. Black, “binary search,” *Dictionary of Algorithms and Data Structures*, NIST, 21 April 2022, https://xlinux.nist.gov/dads/HTML/binarySearch.html (opened 2026-12-10).
4. Python Software Foundation, `bisect` — Array bisection algorithm, Python 3.15.3 documentation, https://docs.python.org/3/library/bisect.html (opened 2026-12-10). Used as a neighboring procedure to keep distinct from the one on screen.

## What the procedure is

Wikipedia’s opening statement, which is the sentence this video is responsible for:

> Binary search compares the target value to the middle element of the array. If they are not equal, the half in which the target cannot lie is eliminated and the search continues on the remaining half, again taking the middle element to compare to the target value, and repeating this until the target value is found. If the search ends with the remaining half being empty, the target is not in the array.

The same page: binary search “finds the position of a target value within a sorted array,” and “the array must be sorted first to be able to apply binary search.” It is faster than linear search except for small arrays. A hash table can answer some lookups with fewer comparisons; that is a different structure, and this video does not claim binary search is the fastest possible dictionary.

NIST’s one-sentence definition matches the picture, with looser wording about equality: “Search a sorted array by repeatedly dividing the search interval in half. Begin with an interval covering the whole array. If the value of the search key is less than the item in the middle of the interval, narrow the interval to the lower half. Otherwise narrow it to the upper half. Repeatedly check until the value is found or the interval is empty.” NIST also notes the worst-case run time is O(ln n). The video uses the equality-checking loop below, so a match returns immediately rather than always falling into NIST’s “otherwise.”

Sedgewick and Wayne state the invariant the picture has to keep. `indexOf` “takes an integer key and a sorted array” and “maintain[s] variables `lo` and `hi` such that the key is in `a[lo..hi]` if it is in the array,” then “tests the middle entry.” If it matches, return that index; “otherwise the method cuts the interval size about in half, looking at the left half if the key is less than `a[mid]` and at the right half if the key is greater.” The process stops when the key is found or the interval is empty. Their code comment is “Key is in a[lo..hi] or not present.” The array “must be sorted in ascending order.” Their allowlist client sorts once with `Arrays.sort`, then searches many keys. One search, on a roster that is already in order, does not include the cost of sorting.

## The loop the video uses

Wikipedia’s iterative procedure, for an array sorted so A0 ≤ A1 ≤ … ≤ A(n−1):

```
L := 0
R := n − 1
while L ≤ R do
    m := L + floor((R − L) / 2)
    if A[m] < T then
        L := m + 1
    else if A[m] > T then
        R := m − 1
    else
        return m
return unsuccessful
```

Sedgewick and Wayne write the same test with the key on the left, and the same midpoint, which NIST records as the form that does not overflow for non-negative indices: `mid = low + (high - low)/2`. The form `(high + low)/2` can overflow when the indices are near the top of a fixed-width integer. This roster is tiny, so overflow does not arise. The picture still uses the safe form.

Names are compared in dictionary order. With every name capitalized, that order is the same three-way test as the integer test: the middle name comes before the target, after it, or is it. The video does not show case-folding, prefixes, or locale-specific collation.

## What “half” means, and where the word stops

Each step removes the middle entry from the live interval, because the next bounds are `m+1` or `m−1`. If the current interval has length n = R − L + 1:

- target after the middle: the next length is ceil((n − 1) / 2)
- target before the middle: the next length is floor((n − 1) / 2)

Both are at most n/2. Sedgewick’s “about in half” is the careful phrase. Wikipedia’s “eliminates the half in which the target cannot lie” is the audience phrase, and it is fair when the discarded side is drawn as the names that are impossible, with the checked middle leaving with them because it already failed the comparison. It is not a claim that the two sides always have the same count. For an even count, `floor((R−L)/2)` lands on the earlier of the two central entries. For eight names, indices 0..7, the first probe is index 3, the fourth name, not a gap between the fourth and the fifth.

Worst case, Wikipedia: floor(log2 n) + 1 iterations of the comparison loop. That is 4 for 8 names, 5 for 16, and 10 for 1,000. The best case is one iteration, when the target is the first middle entry. The video’s worked search is not the worst case. “About ten looks for a thousand names” means this worst-case bound, not a timed benchmark.

If the loop ends because L > R, the target is absent. The video does not dramatize a missing name. The stop condition is real and is the reason a search cannot run forever.

## The roster on screen

These surnames are invented for this video. They are not a textbook sequence. In dictionary order:

Ash, Cho, Diaz, Ellis, Frost, Gupta, Patel, Ruiz.

Worked search for Patel, using the loop above:

| Step | Live range | Middle | Comparison | What leaves |
| --- | --- | --- | --- | --- |
| 1 | Ash … Ruiz (8) | Ellis | Ellis comes before Patel, so L becomes 4 | Ash, Cho, Diaz, and Ellis |
| 2 | Frost … Ruiz (4) | Gupta | Gupta comes before Patel, so L becomes 6 | Frost and Gupta |
| 3 | Patel, Ruiz (2) | Patel | equal, return index 6 | the loop stops |

Eight names become four, then two, and the probe is the name itself. That is the clean halving. A search for Cho shows the other side: Ellis comes after Cho, so R becomes 2 and Ellis through Ruiz leave, including the middle already checked. The next probe is Cho. Three names remain out of eight, so this direction is “about half,” not an even split. The picture may show that discard; the narration should not call it an even cut.

## Why the list has to be sorted

The discard is safe only while the invariant holds: if the target is anywhere, it is inside the live range. That invariant uses the order. A name before the middle cannot sit to the right of it, and a name after the middle cannot sit to the left.

Counterexample, same eight spellings, not in order:

Patel, Cho, Diaz, Ellis, Frost, Gupta, Ash, Ruiz.

Running the sorted-list loop anyway, looking for Patel: the middle is Ellis, Ellis comes before Patel, so the loop sets L to 4 and throws away indices 0..3. Patel was sitting at index 0, so the name leaves with that side. Later probes (Gupta, then Ash, then Ruiz) never see it, and the search reports failure. The alphabetical comparison was true. The position was not.

A walk from the first name to the last would still find Patel in that shuffled row. Linear search does not need the order, and it does not throw a side away. Wikipedia’s comparison with linear search is only that binary search wins on a list that is already sorted, except for small arrays.

## Neighboring procedures this video will not run

Python’s `bisect` “uses a basic bisection algorithm” but “the functions never call an `__eq__()` method.” They return an insertion point that keeps the list sorted, using only `<`. `bisect_left` places the point before any existing equals. That is how you would insert a new name, or how you would then test equality yourself. It is not the loop above. The docs also note that for locating a specific value, a dictionary is often faster, and that an insert after the search is linear in the length of the list. None of that is on screen.

Duplicates: Wikipedia notes the basic procedure may return any matching index, and that finding the leftmost or rightmost copy is a different loop. Every surname here appears once, so the question does not come up.

The equality test can be postponed until one entry remains (Bottenbruch, 1962, as summarized on Wikipedia). That version can return a different index when duplicates exist. This video checks equality on every probe.

A phone-book metaphor — open near the middle, ignore the impossible side — stops being the procedure at three places: pages are not equal, a person estimates a page instead of computing `L + floor((R−L)/2)`, and a person may land between entries. The loop uses an index, repeats while the range is non-empty, and returns as soon as the middle name is the target.

Integer overflow, recursion versus the loop, fractional cascading, exponential search, and binary search trees are real variants or relatives. They are outside the two-minute takeaway.
