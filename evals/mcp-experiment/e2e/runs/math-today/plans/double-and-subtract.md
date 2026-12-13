# Double the finite sum

- id: double-and-subtract
- title: Double the finite sum
- angle: finite algebra first. Understanding comes from canceling a doubled sum, and only then from a limit.

## key_ideas

1. Stop after n fractions and call that total s_n. No infinite sum yet.
2. Twice s_n shifts every term one place: 2 s_n = 1 + s_n - 1/2^n. Subtracting s_n yields s_n = 1 - 1/2^n. This is the Wikipedia doubling argument, also reachable by MathCS's half-and-subtract.
3. Check the formula on the first sums APEX lists: 1/2, 3/4, 7/8, 15/16.
4. Only after the formula is trusted, watch 1/2^n on a graph fall toward 0, which forces s_n toward 1.
5. The infinite sum is defined to be that limit. A finite sum never equals 1.

## order

Open with the finite sum written out, not with a picture of infinity. Double it, align like terms, and subtract, so the 1 and the final 1/2^n are what survive. Test the formula on four numbers the viewer can add by hand. Then plot s(x) = 1 - 2^(-x) against the line y = 1, with 2^(-x) falling away. The recap reads the definition: the series sums to 1 because these partial sums converge to 1.

## leave_out

The square and the "half of what remains" cutting story, so the reason is the cancellation rather than a geometric match. The tail-sum interpretation (the leftover equals every future term added together), which is true but is a second idea this algebra does not need. The general ratio r, beyond the one line that r = 1/2 is the case in the doubling. Zeno.

## central_visual

An equation that morphs in place. The finite sum doubles, matching terms slide onto each other, and they cancel, leaving 1 minus a power of one half. The power then shrinks through 1/2, 1/4, 1/8, 1/16 while a curve of the same closed form rises toward a horizontal line at 1. The viewer understands the sum by seeing the algebra produce a remainder that the graph can drive to zero.
