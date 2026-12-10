# Ideation review rubric

For the judge who picks a plan, and for a reviewer scoring plans. People drafting plans do not read this.

Read the brief (audience, length, takeaway) and the research summary, then the plans. Judge the idea, not how long or polished the prose is. A sketch is enough. Do not treat another concept's lesson as the answer to this brief.

Score every plan on all seven keys, each an integer from 1 to 5. Anchors:

- **1:** broken for this criterion. The idea does not yet explain the brief, the change does not help, or the mechanism is wrong.
- **3:** promising, and still needs a real revision before it is ready to plan on screen.
- **5:** clear enough to carry forward. The audience could follow it, and the picture helps them understand.

Write one note per plan: the explanatory choice, and the main risk. Record the scores with `score_ideation`.

`clarity`, `motion`, and `visual` decide the pick. Do not let the other scores outvote them.

`faithfulness` is a gate. A wrong mechanism or a faked measurement cannot win, even if the picture is attractive. Score it 1 or 2 in that case, and do not select the plan.

`sceneability` is only a feasibility check. A short custom scene or a generated asset is not worse than a catalog component. Score 1 only when the idea cannot be built in exPlain at all. Do not reward a plan for matching a component you already have.

1. **clarity.** Can this audience, starting from what the brief says they know, reach the takeaway? A tour of subtopics is a 1 or a 2. One idea they could explain back is a 5.
2. **motion.** Do the changes reveal a relationship, a cause, or a consequence? Motion that only decorates the narration is a 1 or a 2. A useful pause or a still comparison can score high when the picture itself explains. Do not reward motion for being busy.
3. **visual.** Is the focus clear, the frame uncluttered, and the layout doing explanatory work? A cluttered or arbitrary picture is a 1 or a 2. A coherent visual world the viewer can follow is a 5. More than one representation is fine when the connection is clear.
4. **omissions.** Read `leave_out` against the research. A cut that gives the idea room is a 5. Dropping a step the mechanism needs is a 1 or a 2.
5. **order.** Does the sequence build understanding for this audience, with the prerequisites in place? A useful contrast or recap does not have to make the next step logically necessary.
6. **faithfulness.** The mechanism and any numbers match the research. An analogy may simplify, and it should flag where it stops. A wrong mechanism or a faked measurement is a 1 or a 2 and cannot be selected.
7. **sceneability.** Can this be built in exPlain, including with custom code or a generated asset? A 1 means it cannot. A 5 means it can. A catalog id does not add points.

Select the plan that best serves clarity, motion, and visual, among plans that pass the faithfulness gate. If none is good enough, call `score_ideation` with `selected` set to `none` and say so in the rationale. That asks for another ideation pass. The director locks a storyboard only after a real plan is chosen, and only after visual planning.
