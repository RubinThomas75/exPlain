# summary

Sources: Donald Knuth, The Art of Computer Programming, Vol. 3: Sorting and Searching (Section 6.2.1); Thomas H. Cormen et al., Introduction to Algorithms (CLRS); Jon Bentley, Programming Pearls (Column 4: Writing Correct Programs)

CORE MECHANISM
Binary search finds a target name in a sorted, indexed list of length n by tracking an active search window with two bounds: low = 0 and high = n - 1. While low <= high:
1. Pick the middle index: mid = low + floor((high - low) / 2).
2. Compare target against list[mid]:
   - Equal: found at mid.
   - target < list[mid]: discard mid and everything right of it (high = mid - 1).
   - target > list[mid]: discard mid and everything left of it (low = mid + 1).
Each non-matching check eliminates at least half of the remaining candidates.

KEY VERIFIED NUMBERS (WORST-CASE CHECKS)
Worst-case comparisons for a list of size n equal floor(log2(n)) + 1 (compared to n for a linear scan):
- n = 8: 4 checks
- n = 16: 5 checks
- n = 100: 7 checks (vs. 100 linear)
- n = 1,000: 10 checks (vs. 1,000 linear)
- n = 1,000,000: 20 checks (vs. 1,000,000 linear)
- n = 1,000,000,000: 30 checks (vs. 1,000,000,000 linear)
Doubling the list adds at most 1 extra check. Best case is 1 check (target is at the first midpoint).

TERMINATION WHEN TARGET IS MISSING
Excluding mid on every update (mid - 1 or mid + 1) forces the window to shrink strictly on every iteration, even with 1 or 2 names left. When the target is absent, the bounds inevitably cross (low > high), the loop exits cleanly, and the search reports "not found" within the same floor(log2(n)) + 1 bound.

WHY SORTED ORDER IS REQUIRED
Discarding an entire half after one comparison is valid only because sorted order guarantees every name before mid is <= list[mid] and every name after mid is >= list[mid]. Even one out-of-place name can cause binary search to discard the half holding the target and silently return "not found." Because sorting an unsorted list costs far more than scanning it once, binary search pays off when data is already sorted or searched repeatedly.

WHERE SIMPLE ANALOGIES BREAK DOWN
1. Blind 50/50 split vs. human guessing: Looking up "Zoe" in a phone book, people jump near the end using letter intuition (interpolation). Binary search always probes the exact middle index regardless of spelling—which is why its worst-case guarantee holds even on skewed lists (e.g., 90% of names starting with "S").
2. Direct midpoint access: Binary search requires jumping to index mid in one step (as in an array). On sequential structures without direct indexing (such as a linked list), walking to the middle destroys the speedup.
3. Off-by-one boundary bugs: Saying "cut the list in half" hides the classic bug of setting low = mid or high = mid instead of mid - 1 / mid + 1, which loops forever on 1- or 2-item windows (and (low + high) / 2 can overflow fixed-width integers on huge lists).
4. Duplicates and sort rules: Standard binary search stops at whichever copy of a duplicate name it hits first (not necessarily the first or last), and its comparison must match the exact sort rule used (case, accents, spaces).
