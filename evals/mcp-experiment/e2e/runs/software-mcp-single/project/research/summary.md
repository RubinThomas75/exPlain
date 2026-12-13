# Merged summary

Sources: Wikipedia, Binary search, https://en.wikipedia.org/wiki/Binary_search (page read 2026-12-10); Cormen, Leiserson, Rivest, Stein, Introduction to Algorithms, exercise 2.3-5; Bentley, Programming Pearls: Writing correct programs, CACM 1983, https://doi.org/10.1145/358476.358484; Pfenning, 15-122 Lecture 6, Carnegie Mellon, https://www.cs.cmu.edu/~122q/handouts/lectures/06-binsearch.pdf; Knuth, TAOCP 6.2.1 Algorithm B, via the course summary at https://marcelaldecoa.github.io/knuth-taocp/course/module-07-searching/; Gries, searchBinary notes, Cornell, https://www.cs.cornell.edu/courses/JavaAndDS/files/searchBinary.pdf

Binary search finds a target in a sorted array by comparing it with the middle of the range that is still possible and eliminating the half where the target cannot lie (Wikipedia; CLRS exercise 2.3-5). If that range becomes empty, the target is absent. The array must already be sorted. Sorting is what makes a whole side impossible, not a speed trick you may skip.

Use Wikipedia's inclusive loop. L starts at 0, R at n-1. While L <= R, m = L + floor((R-L)/2). If A[m] < T, set L = m+1. If A[m] > T, set R = m-1. If equal, stop at m. If L > R, stop unsuccessful. Knuth's Algorithm B is the same shrink with 1-based bounds. Pfenning teaches the same halving with an exclusive upper bound. Do not mix those bound updates in one picture. Gries's notes are a different loop, aimed at an insertion boundary. Keep only his dictionary sentence.

On a sorted list the discard is forced. Names before a middle name that is already before the target are also before the target. The middle was compared, so it leaves too. The next probe is the middle of the new range.

Worked search, original roster, alphabetical: Imani, Jonah, Keiko, Leila, Mateo, Noor, Owen, Pilar, Rafi, Soren, Talia. Target Owen.
- m=5 Noor, Noor before Owen, L=6. Still possible: 5 names (Owen through Talia). Out: 6.
- m=8 Rafi, Rafi after Owen, R=7. Still possible: Owen, Pilar. Out this pass: Rafi, Soren, Talia.
- m=6 Owen. Equal. Three comparisons.
Remaining lengths 11, then 5, then 2. That is the half-interval idea. It is not a perfect split, and a graphic that greys exactly half the cards on every pass would fake the measurement. Honest line: each step throws away the half that cannot contain the target.

Unsorted counterexample, Owen present at the first slot: Owen, Talia, Jonah, Keiko, Noor, Pilar, Rafi. The first middle is Keiko, which is before Owen, so the rule sets L=4 and Owen is discarded. The search then ends without finding him.

For this audience, show the loop and the two traces. Leave out big-O as the main point, trees, hash tables, duplicate-name variants, recursion, and the overflow story behind the floor formula. A dictionary may introduce the action if the video marks where the book stops being an array. The picture that matches the mechanism is a row of names and a range that shrinks to the middle the loop actually chose.
