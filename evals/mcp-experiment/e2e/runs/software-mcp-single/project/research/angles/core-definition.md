# Core definition

Sources: Wikipedia, Binary search, https://en.wikipedia.org/wiki/Binary_search (page read 2026-12-10); Cormen, Leiserson, Rivest, Stein, Introduction to Algorithms, exercise 2.3-5, as quoted at https://clrs.skanev.com/02/03/05.html; Bentley, Programming Pearls: Writing correct programs, Communications of the ACM 26(9), 1983, https://doi.org/10.1145/358476.358484

Binary search finds the position of a target value in a sorted array. Wikipedia also calls it half-interval search, logarithmic search, and binary chop. It compares the target with the middle element. If they differ, it eliminates the half where the target cannot lie and repeats on what remains. If the remaining range becomes empty, the target is not in the array.

The array has to be sorted first. Wikipedia states that binary search is faster than linear search except on small arrays, and that the array must be sorted before the method applies. CLRS exercise 2.3-5 makes the same precondition: only if the sequence is already sorted can you check the midpoint and drop half the sequence from further consideration.

For names, sorted means alphabetical order under ordinary string comparison. A name that comes earlier in the alphabet is a smaller key. The comparison is the whole name, not a guess from the first letter alone, though the first differing letter decides names that do not share a prefix.

This video's job is that definition in plain language: on a sorted list, look at the middle name, and throw away the half that cannot contain the name you want. Logarithmic running time is the same fact counted: Wikipedia gives a worst case of O(log n) comparisons. Bentley describes the same process as making roughly log2 N comparisons. The audience has not studied algorithms, so the concrete count of comparisons matters more than the notation.

What this definition is not: a binary search tree, a hash table, or starting at the middle and then reading neighbors one by one. Wikipedia notes that trees are data structures based on the same idea, and that hash tables can be faster for some searches. Those are outside this explanation.
