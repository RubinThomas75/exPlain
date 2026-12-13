# summary

Sources: Direct mathematical verification of worst-case 3-way midpoint comparisons: floor(log2(n)) + 1; Donald E. Knuth, The Art of Computer Programming, Vol. 3: Sorting and Searching, Section 6.2.1 (Searching an Ordered Table)

MECHANISM
Binary search locates a target name in a sorted, indexable list of n names by maintaining two boundary indices, low (initially 0) and high (initially n - 1), that bracket all remaining candidates. While low <= high:
1. Compute mid = floor((low + high) / 2).
2. Compare target against list[mid].
3. Three outcomes:
   - target == list[mid]: found at index mid; stop.
   - target < list[mid]: set high = mid - 1 (eliminating mid and everything after it).
   - target > list[mid]: set low = mid + 1 (eliminating mid and everything before it).

TERMINATION ON MISSING TARGET
Because every failed comparison excludes mid itself (moving to mid - 1 or mid + 1), the candidate range strictly shrinks on every iteration, even on 1- or 2-item ranges. If the target is absent, the boundaries eventually cross (low > high), leaving zero candidates and guaranteeing clean termination with a 'not found' result.

KEY VERIFIED NUMBERS
With standard 3-way comparison at each midpoint, the worst-case number of comparisons (both for finding an item and confirming absence) on n names is floor(log2(n)) + 1:
- n = 15: at most 4 checks
- n = 16: at most 5 checks
- n = 100: at most 7 checks
- n = 1,000: at most 10 checks
- n = 1,000,000: at most 20 checks (vs. up to 1,000,000 for a linear scan)
- n = 1,000,000,000: at most 30 checks
Doubling the list size adds at most 1 extra comparison, because a single midpoint check cuts the doubled list back to the original size.

WHY SORTING IS REQUIRED
Eliminating an entire half depends on order monotonicity: if target > list[mid], every entry at index <= mid is guaranteed to be <= list[mid] < target, so the target cannot be there. If the list is unsorted, the target may sit on the discarded side and binary search silently returns a false 'not found'. Because sorting an arbitrary list takes far more work than a single linear scan, binary search pays off when the list is already sorted or will be searched repeatedly.

WHERE SIMPLE ANALOGIES BREAK DOWN
1. Letter-estimation vs. strict midpoint: People looking up 'Zoe' jump near the back using alphabet intuition. Binary search never estimates by letter distribution; it always probes the exact middle index. That makes it immune to skewed distributions (e.g., 90% of names starting with 'S') where letter-guessing stalls.
2. Discarding/slicing vs. moving two bounds: Saying 'throw away half the list' captures logical elimination, but the algorithm never deletes or copies data. Only low and high move; copying the surviving half each step would cost linear work and erase the speedup.
3. Sorted order alone is insufficient (direct access required): Jumping straight to index mid in one step is essential. On a sequential structure where reaching the middle requires stepping through items one by one, the logarithmic speedup vanishes.
4. Even-length ranges and duplicate names: Even-sized ranges have no single exact center, so floor((low + high) / 2) picks the lower-middle index, leaving halves differing by 1 (still strictly shrinking). If duplicate names exist, basic binary search stops at whichever copy it encounters first, not necessarily the first or last occurrence.
