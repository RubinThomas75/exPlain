# Fact check

Sources: Wikipedia, Binary search, Procedure, https://en.wikipedia.org/wiki/Binary_search (page read 2026-12-10); Traces below, computed with m = L + floor((R - L) / 2) and the Wikipedia bound updates

The video should use one sorted roster and one unsorted counterexample, with every midpoint computed, not estimated.

Sorted roster, alphabetical, distinct names, indices 0 through 10:
Imani, Jonah, Keiko, Leila, Mateo, Noor, Owen, Pilar, Rafi, Soren, Talia.
Target: Owen, which is index 6. Alphabetical order was checked: each name is strictly before the next under ordinary string comparison.

Pass 1. L=0, R=10, m=0+floor(10/2)=5, name Noor. Noor < Owen, so L=6. Discarded, and impossible if the list is sorted: Imani, Jonah, Keiko, Leila, Mateo, Noor (6 names). Still possible: Owen, Pilar, Rafi, Soren, Talia (5 names).
Pass 2. L=6, R=10, m=6+floor(4/2)=8, name Rafi. Rafi > Owen, so R=7. Discarded this pass: Rafi, Soren, Talia (3 names). Still possible: Owen, Pilar (2 names).
Pass 3. L=6, R=7, m=6+floor(1/2)=6, name Owen. Equal. Stop. Three comparisons, not eleven.

Remaining lengths are 11, then 5, then 2, then a hit. That is the half-interval idea with integer arithmetic. It is not the sequence 11, 6, 3. The first pass removes six of eleven because the left side had five names and the checked middle leaves too. The second pass removes three of the five that remained. Saying each step throws away the half that cannot contain Owen is accurate. Saying each step greys exactly half the cards is not, and a graphic that does so would be a faked measurement.

Unsorted counterexample, same seven strings, target Owen, who is present at index 0:
Owen, Talia, Jonah, Keiko, Noor, Pilar, Rafi.
Pass 1. L=0, R=6, m=3, Keiko < Owen, L=4. Owen is already outside the range.
Pass 2. L=4, R=6, m=5, Pilar > Owen, R=4.
Pass 3. L=4, R=4, m=4, Noor < Owen, L=5.
Then L > R. The procedure returns unsuccessful. This trace is the fact check for the sentence the list must be sorted.

Names in this roster are original to this explanation. They are not a renamed copy of another worked example.

Checked claims the narration may say:
- The list has to be in order or the discard is not valid. Supported by the counterexample and by Wikipedia's sorted-array precondition.
- Compare the middle of what remains, not the middle of the original list on later passes. Pass 2's middle is Rafi, index 8, which is the middle of indices 6 through 10, not of 0 through 10.
- Throw away the half that cannot contain the target, including the middle name you just compared when it was not the target.
- On this roster, Owen is found on the third comparison.

Claims the narration should not make:
- Exactly n/2 names leave on every pass.
- The search looks at only log2(11) names as a rounded slogan. log2(11) is about 3.46. This successful search made 3 comparisons. Worst-case language, if used at all, should stay at about a handful, or at most on the order of the base-2 logarithm, and should not equate one run with the worst case.
- Any missing-name trace, unless it is computed the same way and shown. Not required for the takeaway.
- Duplicate-name behavior. All names here are unique.
- That a book opened by eye implements floor((R-L)/2).
