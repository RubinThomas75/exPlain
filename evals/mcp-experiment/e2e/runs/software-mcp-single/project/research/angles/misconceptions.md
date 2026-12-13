# Misconceptions

Sources: Wikipedia, Binary search, https://en.wikipedia.org/wiki/Binary_search (page read 2026-12-10); Frank Pfenning, 15-122 Lecture 6 Binary Search, https://www.cs.cmu.edu/~122q/handouts/lectures/06-binsearch.pdf; Worked traces computed for this project from the Wikipedia inclusive-bound procedure

Misconception: the method works on any list, and sorting is only about speed. It does not. The discard rule uses order. If the middle name is before the target, the rule throws away every name at that middle and before it. That is legal only when no earlier slot can hold a later name.

Counterexample, same rule, list not in alphabetical order. Names in slot order: Owen, Talia, Jonah, Keiko, Noor, Pilar, Rafi. Target: Owen, who is sitting in slot 0.

- L=0, R=6, m=3, middle name Keiko. Keiko comes before Owen, so the rule sets L to 4. Owen was in the discarded side.
- L=4, R=6, m=5, middle name Pilar. Pilar comes after Owen, so R becomes 4.
- L=4, R=4, m=4, middle name Noor. Noor comes before Owen, so L becomes 5.
- L=5 and R=4, so L > R. The search stops and reports that Owen is absent.

Owen was in the list the whole time. One comparison that trusted alphabetical order on an unordered row threw the target away. Sorting is a requirement of the rule, not a performance tip.

Misconception: you open the middle, then walk left or right one name at a time. That is a different search. Binary search does not scan the neighbors. The next look is the middle of what is still possible.

Misconception: every step deletes exactly half the original list, or exactly half the remaining names as a drawn 50/50 cut. The step deletes the side that cannot contain the target, together with the middle name already checked. When the current count is odd, the two sides of the middle differ. A picture that greys a perfect half on every pass, regardless of the midpoint the loop computed, is a fake measurement.

Misconception: binary search and a binary search tree are the same procedure. Wikipedia treats the tree as a separate data structure based on the idea. This video is the loop on one sorted list.

Misconception: if several entries share the target name, the loop returns the first one. Wikipedia says the ordinary procedure may return any matching index. This video uses distinct names so that question does not arise. Finding the leftmost duplicate is a different bound update and is left out.

Misconception: if the name is missing, the loop runs forever. It stops when L > R. The missing-name case is real and is not needed to teach the takeaway, as long as the narration does not claim the loop always hits.

Misconception: the bounds can be updated to the middle index itself. If A[m] is not the target and the code sets L = m or R = m, the range can stop shrinking. The Wikipedia updates are L = m+1 and R = m-1.
