# Visual analogies

Sources: David Gries, searchBinary notes, Cornell, https://www.cs.cornell.edu/courses/JavaAndDS/files/searchBinary.pdf; Wikipedia, Binary search, https://en.wikipedia.org/wiki/Binary_search (page read 2026-12-10); Bentley, Programming Pearls: Writing correct programs, CACM 1983, https://doi.org/10.1145/358476.358484

Dictionary or phone book. Gries uses this picture: you do not start at the first word and read forward. You open somewhere in the middle, and you throw half of the book away according to whether your word is earlier or later than the word you see. Then you repeat on the pages still in your hands. That matches the discard rule, and it is a picture many people already trust.

Where the book stops being the algorithm: a physical book is not an array. You cannot land on index L + floor((R-L)/2) by eye, a thumb index is extra structure, and the pages you drop are an approximate half. The algorithm's next probe is an exact index in the range that is still legal. If the video uses a book, it should show the exact middle of the remaining pages, not a vague flip, and it should not pretend the paper object computes the floor formula.

Higher or lower on a number line. Guessing a secret number by asking the midpoint of the remaining range is the same halving idea Bentley describes: keep a range, compare the middle, discard half, about log2 N questions. It is a weak picture for names. The order is the number line itself, so the viewer never sees a stored list that had to be sorted, and there is no row of names to throw away. Useful as a side remark, poor as the main picture for this brief.

A bracket on a row of name cards. The row is the array. A bracket from L through R is the range that can still hold the target. The card at m is the only card read on that step. After the comparison, the cards that fail the sorted-order argument leave the bracket, including m. This is not an analogy laid on top of the algorithm. It is the algorithm, with the loop variables drawn. It can show both the legal discard on a sorted row and the illegal discard on an unsorted row.

What should change on screen if the picture is doing the teaching: the range gets smaller, the discarded names are visibly out, and the next middle is the middle of the new range, not of the original list. A label that only says half, while the highlighted cards do not match the midpoint the loop would choose, teaches the wrong measurement.

Gries's own loop in those notes is a different procedure. He searches for an insertion boundary with an invariant about values <= v and values > v, and he does not test equality on every probe. Do not draw his index updates and call them the Wikipedia loop. The dictionary sentence is the part worth keeping.
