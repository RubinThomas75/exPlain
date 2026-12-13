# Scan versus jump

- **id:** scan-versus-jump
- **title:** A finger that walks, then a finger that jumps
- **angle:** Understanding is built by contrast. A one-by-one scan needs no order. The jump is allowed to ignore a side only because the order makes that side impossible.

## Key ideas

1. On a shuffled row, a finger can still find Patel by touching Ash’s neighbors one name at a time. Nothing is thrown away, and the order does not matter.
2. The same finger on a sorted row could do that too, and it would, slowly.
3. Because the sorted row is a dictionary, a jump to the middle name answers a yes-or-no about every name on one side.
4. Each jump leaves about half the remaining names untouched and unneeded. The scan never earns that.
5. Put the shuffled row back and try the jump: the alphabetical answer is still true, and the finger throws Patel away. The scan would not have.

## Order

Earn the scan first, on the unsorted row, so the viewer has a method that already works. Sort the row. Let the scan take one step so its slowness is visible, then switch to the jump and play Patel’s three probes. Return to the shuffle only to show the jump becoming unsafe. Close by saying which method needed the sort.

## Leave out

Two full searches played to completion side by side for every probe; the scan is there to be abandoned, not to be timed. Also left out: claiming the jump is always faster once sorting cost is included, hash tables, and the logarithm. “About ten looks for a thousand names” can be one closing clause, as a worst-case count, after the contrast is clear.

## Central visual

The same eight cards. First a small marker steps from card to card and the touched card is the only one that changes. Then the marker leaps to the middle card, and a whole side drops to the dim grey of “not possible” in one move. The change that teaches the idea is the difference between one card lighting and half the row going quiet.
