# Brief

**Question.** How does binary search find a name in a sorted list?

**Audience.** Someone who can follow a loop and has not studied algorithms. They already know what a list is, what it means to compare two names, and how a loop repeats one step. They have not met big-O, recurrence relations, or the name of this procedure.

**Length.** About 120 seconds of spoken narration. After export, 90 to 150 seconds is acceptable.

**Takeaway.** On a sorted list, compare the middle name and throw away the half that cannot contain the target.

**What must be true on screen by the end.**

1. The list is in alphabetical order, and that order is why a discarded half can be ignored.
2. Each step looks at the middle of what remains, then throws away the half that cannot contain the name being sought.
3. The same step repeats on the names that are left, until the name is the one in the middle or nothing is left.

**Domain.** Software. The picture is names moving through a search procedure, not a graph and not a biological schematic.

**Voice and picture.** Kokoro `af_heart`. Locked camera. Computer Modern. Manim palette on black. Motion is a pure function of time.

**Faithfulness.** Claims about the procedure, including what “half” means when the count is even and when the middle name itself is set aside, come from the research note. An analogy has to stop where the procedure stops being that analogy.

**Left for the plans.** Whether understanding is built by discarding a span, by walking a familiar loop, or by contrasting a one-by-one scan. Recursion, overflow-safe midpoint arithmetic, and finding every duplicate are out of the two-minute takeaway unless a plan needs one sentence to say they are a different question.
