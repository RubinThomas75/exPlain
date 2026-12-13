# summary

# Binary Search on a Sorted List of Names

## Core Invariant & Loop Mechanics
Maintain an inclusive active range `[low, high]`, starting at `low = 0` and `high = N - 1`.

**Invariant:** If `target` is in `list`, it lies within `list[low..high]`.

While `low <= high`:
1. Set `mid = floor((low + high) / 2)`.
2. Compare `list[mid]` against `target` alphabetically:
   - `target == list[mid]`: **found** at `mid`.
   - `target < list[mid]`: set `high = mid - 1` (discard `mid` and everything after).
   - `target > list[mid]`: set `low = mid + 1` (discard `mid` and everything before).
3. When `low > high`, the range is empty: **not found**.

## Why Sorted Order Is Mandatory
Alphabetical order is the **only** guarantee that `target < list[mid]` rules out the entire right half (every entry from `mid` onward is at least `list[mid]`, and symmetrically for `target > list[mid]` on the left). On an unsorted list, that guarantee breaks: `target` could still hide on the discarded side, causing binary search to miss a name that is actually present.

## Exact Worst-Case Comparison Counts
Worst-case checks follow `floor(log2(N)) + 1` (reached when the target sits in the last remaining slot or is absent):
- **`N = 15`**: at most **4** checks (`15 -> 7 -> 3 -> 1`; each step discards `mid` plus one half).
- **`N = 16`**: at most **5** checks (`16 -> 8 -> 4 -> 2 -> 1`; `floor(log2(16)) + 1 = 5` -- do **not** claim 4 checks for 16 items).
- **`N = 1,000,000`**: at most **20** checks (`2^20 = 1,048,576`, vs up to 1,000,000 checks for a linear scan).

## Pitfalls & Caveats
- **Off-by-one bounds (`mid - 1` / `mid + 1`):** Using `low = mid` or `high = mid` fails to exclude the already-checked element and can trap the loop in an infinite cycle (for example, when `low` and `high` are adjacent and `mid == low`). Always move strictly past `mid` so `[low, high]` shrinks every iteration and termination is guaranteed.
- **Blind middle-splitting vs. guessing by letter:** Guessing by letter position breaks down on skewed name distributions (such as heavy clusters of `S` names). Always splitting at the middle index guarantees at least half of what remains is discarded on every step regardless of distribution.
- **Upfront sorting cost:** Sorting an unsorted list costs more than a single linear scan, so binary search pays off when the list is already sorted or queried repeatedly (no need to cover sorting algorithms).
