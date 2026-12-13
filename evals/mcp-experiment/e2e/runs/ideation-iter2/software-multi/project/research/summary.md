# summary

Sources: Donald E. Knuth, The Art of Computer Programming, Vol. 3: Sorting and Searching, Section 6.2.1 (Searching an Ordered Table); Thomas H. Cormen et al., Introduction to Algorithms (CLRS), Binary Search analysis; Jon Bentley, Programming Pearls, Column 4: Writing Correct Programs (binary search loop invariants and termination)

## Core Mechanism
Binary search locates a target name in a sorted, indexable list of N items by tracking the active candidate range with two integer bounds: `low = 0` and `high = N - 1`. While `low <= high`, each iteration:
1. Computes the midpoint index `mid = floor((low + high) / 2)` (equivalently `low + floor((high - low) / 2)` to prevent fixed-width integer overflow).
2. Compares the target against `list[mid]` using the same alphabetical ordering that sorted the list.
3. Branches on three outcomes: if equal, return `mid`; if target comes before `list[mid]`, discard `mid` and everything after it (`high = mid - 1`); if target comes after `list[mid]`, discard `mid` and everything before it (`low = mid + 1`).
4. Clean stop on a missing name: if the target is absent, the candidate range shrinks to empty (`low > high`), the loop terminates cleanly, and the search reports not found.

## Verified Numbers & Scaling
Each check eliminates at least half of the remaining candidates (the midpoint plus one full side). For a list of N names, the exact worst-case number of comparisons is `floor(log2(N)) + 1` (equivalently `ceil(log2(N + 1))`):
- N = 15: at most 4 checks (`floor(log2(15)) + 1 = 3 + 1 = 4`)
- N = 16: at most 5 checks (`floor(log2(16)) + 1 = 4 + 1 = 5`)
- N = 1,000: at most 10 checks (`2^9 = 512 <= 1,000 < 1,024 = 2^10`)
- N = 1,000,000: at most 20 checks (`2^19 = 524,288 <= 1,000,000 < 1,048,576 = 2^20`)
Doubling the list size adds at most one extra comparison. By contrast, a one-by-one linear scan takes up to N checks (up to 1,000,000 in the worst case; ~N/2 on average when present).

## Required Invariants & Termination
- Why sorted order is required: a single comparison at `mid` only rules out an entire half because every item at index `< mid` is guaranteed `<= list[mid]` and every item at index `> mid` is `>= list[mid]`. If the list is unsorted—or if comparison rules disagree with sort order (e.g., case sensitivity)—discarding a half can discard the target.
- Why `mid - 1` / `mid + 1` exclusion is required: `list[mid]` has already been tested and failed. Setting `low = mid` or `high = mid` can stall on a 1- or 2-element range (e.g., `low = 4, high = 5` yields `mid = 4`, looping forever when target > `list[4]`). Moving strictly past `mid` guarantees the interval shrinks every step, proving termination.

## Where Simple Analogies Break
1. Direct index access vs. sequential storage: binary search requires O(1) jumping to `mid` (arrays). On a linked list or sequential stream, walking to each midpoint costs O(N) total steps, eliminating the speedup.
2. Sorting cost for one-off lookups: sorting an unsorted list costs O(N log N) work. For a single search on unsorted data, a linear scan (O(N)) is faster; binary search pays off when data is already sorted or queried repeatedly.
3. Skewed letter distributions vs. strict midpoint: real name lists cluster heavily under some letters (e.g., M, S) and sparsely under others (e.g., X, Z). Humans often estimate proportionally by alphabet position (closer to interpolation search), which degrades on skewed distributions; binary search ignores letter frequency and always splits by item count (`mid`), preserving its logarithmic worst-case bound.
4. Duplicate names: basic binary search returns whichever matching copy it hits first, not necessarily the first or last occurrence; finding range boundaries requires continuing past the first match.
