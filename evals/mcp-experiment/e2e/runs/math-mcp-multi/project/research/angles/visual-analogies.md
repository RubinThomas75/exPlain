# visual-analogies

Sources: https://www.matpic.com/essays/the-sum-that-fits-in-one-square/; https://stevejtrettel.site/notes/2010s/geometric-series/; https://en.wikipedia.org/wiki/1/2_%2B_1/4_%2B_1/8_%2B_1/16_%2B_%E2%8B%AF; https://en.wikipedia.org/wiki/Geometric_series; https://commons.wikimedia.org/wiki/File:Geometric_Segment.svg; https://commons.wikimedia.org/wiki/File:Eye_of_Horus_square.svg; https://caseyaedwards.github.io/math_training/diagrams/geometric-series-square/index.html; https://plus.maths.org/content/when-things-get-weird-infinite-sums; https://mathcs.org/analysis/reals/numser/answers/geomharm.html; https://academics.uccs.edu/aepstein/calculus2/secseriesbasics.html

Angle: visual analogies for 1/2 + 1/4 + 1/8 + 1/16 + … = 1.

Audience: someone who can add and compare fractions and who has not studied series. The words “series,” “limit,” and “converge” are not needed to see the pictures. They name a definition that the pictures agree with and do not replace.

Takeaway the pictures are built to carry: each new term is half of what remains, so the leftover shrinks to nothing and the partial sums approach one.

## What can be checked with fractions, before any picture

Write the running totals and the amount still missing from 1.

- 1/2. Missing 1/2.
- 1/2 + 1/4 = 3/4. Missing 1/4.
- 3/4 + 1/8 = 7/8. Missing 1/8.
- 7/8 + 1/16 = 15/16. Missing 1/16.
- 15/16 + 1/32 = 31/32. Missing 1/32.

Two regularities show up in every row. The new term is half of the missing amount from the row above. After the new term is added, the missing amount equals the term just added. The running total is 1 minus that missing amount.

Wikipedia’s article on this series records the finite identity in general: the sum of the first n terms is s_n = 1 − 1/2^n. Its footnote derives it with one finite manipulation. Double the sum. Each fraction doubles into the previous one, so twice the sum is 1 plus every term except the last:

2 s_n = 1 + (s_n − 1/2^n), hence s_n = 1 − 1/2^n.

MathCS.org’s real-analysis notes reach the same closed form by subtracting half the sum: s_n − (1/2) s_n = 1/2 − 1/2^{n+1}, so s_n = 1 − 1/2^n. Either derivation talks about every finite n at once. A drawing of four rows talks about four rows.

Casey Edwards’s step diagram states the same identity as areas: after four cuts the shaded total is 15/16 = 1 − 1/16, and the white gap equals the last piece added. After n cuts the gap is 1/2^n.

“The sums approach one” has a meaning that can be said with fractions. The infinite sum is defined to be this approach. Wikipedia: the sum means the limit of s_n, if that limit exists, and because 1/2^n approaches 0, s_n approaches 1. Plus Magazine (Rila, 2014) says the same thing in partial sums 1/2, 3/4, 7/8, 15/16, which get arbitrarily close to 1. Matpic’s essay is explicit that this is a definition doing the work: nothing infinite is added in one sitting; finite additions are taken, and their limit is given the name of a sum. Andrew Epstein’s calculus notes (UCCS) use the same definition and the same list, read as water in a one-gallon tank: s_n = 1 − (empty space) = 1 − 1/2^n, and the empty space goes to 0.

A concrete challenge makes “arbitrarily close” visible without that vocabulary. Suppose the worry is that the running totals stay at least 1/1000 away from 1. Ten terms leave 1/1024, and 1/1024 is smaller than 1/1000, so 1 − 1/1024 is within 1/1000 of 1. Twenty terms leave 1/1,048,576. Every later total is closer still, and every one of them is still short of 1. That is the whole claim.

## Picture 1 — the shrinking leftover, as a square cut in half, then half of what is left

Propose one square of area 1, cut so that a single white rectangle is always the leftover.

1. Start with the whole square. Nothing is shaded. The leftover is 1.
2. Cut the square in half by a line parallel to one side. Shade one rectangle. That piece is the first term, 1/2. The white rectangle is the other half, area 1/2. The new term was half of what remained.
3. Cut the white rectangle in half the other way. Shade one of the two pieces. The new shaded piece has area 1/4, half of the white region you just cut. The new white rectangle also has area 1/4. Shaded total 3/4.
4. Cut the white rectangle in half again, alternating the direction so the leftover stays one rectangle in a corner. Shade half of it (area 1/8). The white corner left behind has area 1/8.
5. Continue. After n shaded pieces the white corner has area 1/2^n, the shaded area is 1 − 1/2^n, the pieces meet edge to edge, and nothing sticks out of the square.

This is the standard dissection. Plus Magazine describes it in that order: a square of side 1, halved into two rectangles of area 1/2, one of those halved into two squares of area 1/4, one of those halved into two rectangles of area 1/8, and so on. The regions left undivided are the terms. Steve Trettel draws the same filling and names the rule in the words of the takeaway: each new term uses half of the remaining white space. Casey Edwards’s steps label both quantities at once: S_1 = 1/2 with 1/2 left, S_2 = 3/4, S_4 = 15/16 = 1 − 1/16, and after n terms the gap is 1/2^n. Matpic’s first figure is a unit square after seven cuts: the seven pieces are the first seven terms, and the uncut corner is everything not yet added, under a hundredth of the square (1/128).

The Wikimedia file “Eye of Horus square.svg,” used on the Wikipedia article, is this dissection drawn through six labeled pieces: 1/2, 1/4, 1/8, 1/16, 1/32, 1/64, with one small corner left blank. Those six labels add to 63/64, so the blank corner is 1/64, the same area as the last labeled piece. The file caption calls them Eye of Horus fractions drawn as a square. The article’s history section, citing Ian Stewart, says the parts of the Eye of Horus were once thought to represent the first six summands. The drawn square is a picture of six fractions and a matching leftover. The historical attribution is a separate claim.

How to draw the action, rather than only the finished tiling. A finished tiling shows that the pieces fit. The takeaway is a rule about the next piece. So the useful frame is the moment of the cut: the current white rectangle, a cut through its middle, one half turning shaded, the other half remaining white and equal to the piece just taken. Trettel’s sequence of partial-sum pictures does this for the first several stages. Casey Edwards’s steps do it with the running total and the leftover written beside the square.

The same leftover can be stood upright as Epstein’s tank. A one-gallon tank is filled halfway, then by a quarter gallon, then by an eighth, each pour half of the previous pour and half of the space still empty. The empty region is picture 1. The water line is picture 2.

Zeno’s dichotomy is this square told as a walk. To cross a room, cross half, then half of what remains, then half of that. Wikipedia and Matpic both use that telling. The lengths of the stages are the terms, and the distance still ahead is the white corner. Matpic’s further point is worth keeping next to the picture: at constant speed the times halve as well, so the same figure sums the times. The article, via Huggett and Papa-Grimaldi, separates that summing question from the question of whether a continuum can be divided into infinitely many parts. The square answers the sum of the lengths.

### Where the square stops being a proof

The square proves a finite area statement, and it proves it only while the cuts are exact.

It is a proof of this much. Each cut is parallel to a side, so it really does halve the area of the current white rectangle, rather than merely looking like half. The shaded pieces and the white rectangle tile the square: no overlap, nothing outside. Matpic calls that tiling check complete, and it needs no limit. Trettel draws the same bound: the blue area is inside a square of area 1, so it never exceeds 1. From the halving rule, a one-step argument covers every finite stage someone is willing to count. If the white area is w, the next shade is w/2 and the new white area is w/2. Starting from w = 1, after n cuts the white area is 1/2^n and the shaded area is 1 − 1/2^n. That is the finite identity, read off the cutting rule. Casey Edwards records it as S_n = 1 − 1/2^n.

It stops being a proof at each of these steps.

1. A drawing contains finitely many cuts. Matpic says seven cuts are drawn and the eighth would be invisible; a figure with thirty cuts would look the same as one with seven and would be a worse picture. The ink establishes the stages it shows. The statement “after every n, the leftover is exactly 1/2^n” is the halving rule applied again, which a finite diagram does not display for a stage it does not contain. The Eye of Horus square stops even earlier: six labeled fractions and a blank corner of 1/64. It is silent about the seventh cut.

2. “The corner shrinks to nothing” is a look. Smaller on the page is a different claim from “smaller than any positive fraction someone names.” The corner drops out of sight while 1/2^n is still a definite fraction. Matpic: the remainder is the whole content, and it is the hardest thing to draw; everything interesting is in the corner that shrinks out of visibility long before the argument is over. Casey Edwards writes the arrow S_n → 1 after naming the gap 1/2^n. The arrow is the step the drawing does not perform. Trettel’s sentence “the whitespace tends to zero, so the sum is 1” is this same step, said as if the later pictures had already taken it.

3. Staying under 1 does not choose the target. Matpic states this plainly: every partial sum is less than 1, and a collection of quantities all less than 1 could be heading for three quarters. The remainder rules that out, and only once it is known exactly. A square that is merely “almost filled” is compatible with a leftover that settles at some positive amount the pen cannot show.

4. The filled look is not an infinite addition. Plus Magazine says the undivided pieces make the series appear equal to 1, because their total area is the large square, and then replaces that appearance with the partial sums getting arbitrarily close to 1. Matpic: the sum is one in the only sense the phrase has, which is that definition. Under that definition the picture and the arithmetic agree, which is why the definition is trustworthy here. Agreement still has to be said. The square does not contain a last piece labeled “the rest of the infinite tail” whose area is 0. The tail is the white corner after n cuts, and that corner has area 1/2^n > 0 for every n someone draws.

5. The eye is not the measurement. A sketch that looks halved is not the argument. The argument is the cut parallel to a side, or an equivalent exact halving. Matpic also notes that the square was chosen because the pieces stay rectangles. A triangle cut into similar triangles, or a segment cut in successive halves, is the same series. A reader who takes the square for the object has taken one representation for the sum.

6. The halving rule is part of what is proved, and it is special to this ratio. Matpic: the picture cannot show why the ratio must be constant; a dissection that cut off a different fraction each time would be a different series. The harmonic series is the standing counterexample, in Trettel, in Plus Magazine, and in Matpic. Its terms 1, 1/2, 1/3, 1/4, … shrink, and the running total passes every bound. Matpic recalls Oresme’s grouping into blocks each worth more than 1/2, so any proposed square would be exceeded. Plus Magazine says the tempting line “the terms get small, so the sum cannot exceed 1” is flawed, and gives a proof that the harmonic series diverges. A picture of pieces shrinking inside a square is available for this halving process. It is not a picture of “terms that get smaller.”

7. Areas cannot go negative. Matpic works the ratio −1/2: the terms alternate and the closed form gives 2/3, and no dissection exists, because pieces cannot have negative area. The arithmetic continues where this picture has already stopped.

Archimedes’ exhaustion, as Matpic recounts it for the parabola, is the old way of closing step 2 without a pre-made definition of limit. He shows an area cannot be more than the proposed sum and cannot be less: a supposed difference would eventually be exceeded by pieces already accounted for. For this square the same maneuver is elementary. Name a positive fraction first, say 1/1000. Some power of two exceeds its denominator; here 2^10 = 1024, so after ten exact cuts the white area 1/1024 is smaller than the named fraction, and the shaded area is 1 minus that. A supposed fixed gap between the shaded area and 1 would be undercut by a late enough leftover, while shaded area plus leftover remains 1. That sentence is a proof. The drawing of the tenth cut is only an illustration of it, and a drawing that stops at seven cuts (leftover 1/128) has not yet met a challenge as small as 1/1000.

## Picture 2 — the partial sums approaching one, as marks on the segment from 0 to 1

Propose the unit segment with the running totals marked and the missing piece drawn as the gap still left to the right-hand end.

- The segment runs from 0 to 1.
- After one term, mark 1/2. The gap from the mark to 1 has length 1/2.
- The next jump starts at that mark and covers half the gap, landing at 3/4. The new gap has length 1/4.
- The next jump covers half of what remains, landing at 7/8. Gap 1/8.
- Then 15/16, gap 1/16; then 31/32, gap 1/32.

Each jump is the next term. It is half of the gap that was still open, which is the takeaway in one dimension. The mark moves only to the right. It stays short of 1. The position of the mark is the partial sum, and the gap is the leftover from picture 1. They are the same number written two ways: position = 1 − gap, and after n jumps the gap is 1/2^n.

Jim Belk’s public-domain figure Geometric Segment.svg, captioned as illustrating 1/2 + 1/4 + 1/8 + 1/16 + ⋯ = 1 and used on the Wikipedia article (“the geometric series on the real line”), is this segment. The rendered drawing has 0 at the left and 1 at the right. Tall marks begin at the first partial sum and pack tightly against the end labeled 1, over a ruler of finer ticks. The packing is the approach, made spatial. The figure does not print s_n = 1 − 1/2^n; the Wikipedia article states that identity beside the figure.

Epstein’s tank is the same marks stood vertically. The water line after n pours sits at s_n, and the air above it is the gap. A bar chart of the running totals is the same list again: heights 1/2, 3/4, 7/8, 15/16, … against a horizontal line at height 1, each vertical gap half the previous gap. Matpic’s bar figure is the cousin that starts with 1 rather than 1/2, so the bars close on 2. Wikipedia’s general formula explains the shift: a first term a and ratio r, with |r| < 1, sums to a/(1 − r). Here a = 1/2 and r = 1/2 give 1. Starting at 1 with the same ratio gives 2. For this question the line to draw is the line at 1, and the heights are 1/2, 3/4, 7/8, 15/16.

How to draw the action. Show one jump at a time: the current gap, its midpoint, the jump from the current mark to that midpoint, and the new gap labeled with the same fraction as the jump just made. For ratio 1/2 the new gap equals the jump. That equality is special to halving, and it is why “half of what remains” and “the leftover equals the last term” are the same picture.

### Where the segment stops being a proof

The segment proves the same finite identity as the square, in length instead of area, and it stops at the same kind of sentence.

It is a proof of this much. On a segment of length 1, the first mark is the midpoint, so the first partial sum is 1/2 and the gap is 1/2. If a mark sits with gap g still to go, the next jump has length g/2 and the new gap is g/2. After n jumps the position is 1 − 1/2^n. The first several values can be checked by adding fractions, as in the list above, and they match. Epstein computes those four sums both by addition and as 1 minus the empty space, then reads off s_n = 1 − 1/2^n. The doubling argument on Wikipedia, and the subtraction argument on MathCS.org, prove that formula for every n. While the jumps are exact halves of the remaining gap, the segment is a picture of that proof.

It stops being a proof at each of these steps.

1. Four marks, or the handful of tall ticks in Belk’s figure, display a pattern. They become the identity for every n only when the halving step is granted at a stage the figure does not draw, or when the doubling algebra is written with n in it. Treating the next unseen mark as known is where this picture stops.

2. Marks that crowd against 1, at the thickness of a pen, do not show which number they are crowding against. A sequence headed for 1 − 1/1000 looks, past the first ten marks, like a sequence headed for 1. Belk’s figure packs 31/32, 63/64, 127/128 and the later marks into a blur at the endpoint. The blur is the point at which eyesight stops. The proof resumes when the gap is named 1/2^n and set against a positive fraction chosen in advance. Wikipedia and Epstein both take that step only after the closed form is in hand, and only because 1/2^n becomes 0 in the limit. Matpic’s warning about the square applies unchanged: partial sums that are all less than 1 could be heading for three quarters. The named gap is what excludes that.

3. There is no partial-sum mark at 1. Every finite sum stops short, by exactly the last term. That fact is easy to misread as “the sum is never 1.” The sum is 1 because the marks come within any named positive distance of 1 and stay at least that close from then on. Plus Magazine’s phrase is “arbitrarily close.” The endpoint is the target. It is not one more jump, and the figure cannot plot the limit as a last dot distinct from the endpoint. Matpic: calling that target the sum is the definition, trusted here because the gaps really are 1/2^n.

4. Once the marks are closer than the drawing can separate, further approach is invisible. That is Matpic’s remark about the corner, moved to the endpoint. A segment that shows up through 31/32 has shown a gap of 1/32. It has not shown the response to a challenge of 1/1000. The powers of two show that response; the ink does not.

5. The same marching dots would look persuasive for a different rule. If each jump were a shrinking fraction of the gap other than exactly half, the dots would still move toward 1 or toward something else, and the drawing of the first few would not say which. The harmonic series, drawn as additions on an unbounded line, has shrinking steps and positions that pass every bound (Plus Magazine, Trettel, Matpic). Grandi’s series, which Plus Magazine sets next to this one, has partial sums that hop between 1 and 0 and never settle on a single value; a picture that “assigns” 1/2 by grouping is a picture of a different operation. The segment for 1/2 + 1/4 + 1/8 + … is a proof only while each jump is exactly half the remaining gap, so the gap after n jumps is exactly 1/2^n.

6. Wikipedia’s general convergence proof makes the same cut. The finite sum a + ar + … + ar^n equals a(1 − r^{n+1})/(1 − r) by a finite subtraction, for r ≠ 1. The infinite sum equals a/(1 − r) only after r^{n+1} is shown to vanish, which requires |r| < 1. The “proof without words” caption on that page says the r^n term vanishes as n grows. Vanishing is the step the words add. For a = 1/2 and r = 1/2 the finite formula specializes to 1 − 1/2^n, and the vanishing term is the gap on this segment.

## What the two pictures are, together

They are one accounting. In the square the white area after n pieces is 1/2^n and the shaded area is 1 − 1/2^n. On the segment the open gap after n jumps is 1/2^n and the mark sits at 1 − 1/2^n. “Each new term is half of what remains” is the instruction that produces both. After the term is added, what remains equals that term, so the running total is one minus the last fraction you added.

The leftover shrinks to nothing in a precise sense: name any positive fraction, and some n makes 1/2^n smaller than it, because the denominators 2, 4, 8, 16, … eventually pass the denominator of the named fraction. The partial sums approach one because they are exactly one minus that leftover. They approach it from below, and no one of them lands on it.

For a viewer who knows fractions, the sentence that matches the definition is: you add finitely many of these fractions; the amount still missing equals the last one you added; that missing amount can be made smaller than any fraction you name in advance; “adds up to one” means exactly that approach.

The pictures carry the finite identity and make the halving rule obvious. They stop being a proof where the drawing gives out — at the unseen next cut, at the corner or the endpoint thinner than the pen — and the named comparison 1/2^n < (the fraction just named) begins.
