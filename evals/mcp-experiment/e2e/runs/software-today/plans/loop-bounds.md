# Loop bounds

- **id:** loop-bounds
- **title:** A loop that moves one end of the range
- **angle:** Understanding is built from a loop the viewer can already read. The picture is what `L` and `R` do, and the discarded names are a consequence of one assignment.

## Key ideas

1. Three lines are the whole body: pick the middle between `L` and `R`, then either move `L` past that middle or move `R` before it, or stop because the names match.
2. `L` and `R` are marks on the roster. The invariant is the sentence between them: if Patel is anywhere, Patel is between the marks.
3. Assigning `L = m + 1` is the early names becoming impossible. Assigning `R = m - 1` is the later names becoming impossible.
4. The loop condition `L ≤ R` is why a missing name stops instead of running forever.
5. The marks only mean “Patel is in here if Patel is anywhere” while the roster is sorted. Move one card out of order and the same assignment drops Patel outside the marks.

## Order

Open on the loop, not on the roster. Read one iteration in words. Then put the roster under the code and run Patel’s three iterations, lighting the line that just ran and moving only the mark that line assigns. After the match, break the order and run the first assignment again so the invariant fails in public.

## Leave out

A physical pile of cards flying offstage. That motion would compete with the assignment the viewer is supposed to learn. Also left out: writing a recursive version beside the loop, big-O notation, and `bisect`’s insertion point. The empty-range stop is one line of code, not a second full search.

## Central visual

A code panel on the left, the eight names on the right, and two vertical ticks labeled `L` and `R`. When a line runs, that line writes on and the corresponding tick slides to its new name. Cards outside the ticks dim; they do not travel. The change that carries the idea is a tick jumping past the middle name.
