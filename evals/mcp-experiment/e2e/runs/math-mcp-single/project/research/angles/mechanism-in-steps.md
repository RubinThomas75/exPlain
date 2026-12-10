# mechanism-in-steps

Sources: https://en.wikipedia.org/wiki/Geometric_series; https://www.matpic.com/essays/the-sum-that-fits-in-one-square/

Start with one whole of length 1. Nothing has been added, so the leftover is 1 and the partial sum is 0.

Step 1. The first term is half of what remains: (1/2)·1 = 1/2. Adding it leaves an equal piece behind. The leftover is 1/2, and s_1 = 1/2.

Step 2. The next term is half of what now remains: (1/2)·(1/2) = 1/4. Adding it leaves 1/4. s_2 = 1/2 + 1/4 = 3/4.

Step 3. Half of the leftover 1/4 is 1/8. Adding it leaves 1/8. s_3 = 7/8.

Step 4. Half of 1/8 is 1/16. Adding it leaves 1/16. s_4 = 15/16.

The pattern is the takeaway. Each new term is half of the leftover that exists just before that term is taken. Because the ratio is exactly one half, the piece you take equals the piece you leave, so the new leftover equals the term just added, and it is half the previous leftover. This equality of “piece taken” and “piece left” is special to halving. For a different ratio the leftover after n terms is not equal to the last term.

After n terms, three quantities match:

- the n-th term is (1/2)^n
- the leftover is also (1/2)^n
- the partial sum is 1 − (1/2)^n

The leftover shrinks to nothing because each step multiplies it by 1/2. A positive length halved again and again becomes smaller than any positive length you name, and it never becomes negative. After 10 terms the leftover is 1/1024, under one thousandth of the whole. After 20 terms it is 1/1,048,576. No finite step makes it exactly zero.

The partial sums approach 1 because the partial sum is exactly one minus that leftover. Once the leftover is smaller than a chosen gap, the partial sum is within that gap of 1, and every later partial sum is closer still, because the leftover only gets smaller. That is what “approach one” means. The infinite sum is the name of this limit. Nothing infinite is added in a single step.

A picture of disjoint pieces inside a region of length or area 1 shows that no partial sum can exceed 1. Being always less than 1 does not by itself show that the totals are heading for 1; they could be heading for 3/4. The exact remainder (1/2)^n, and the fact that it can be made smaller than any named positive number, is what pins the limit at 1. The finite identity s_n = 1 − (1/2)^n needs no infinite process. The only limit is the limit of the single leftover term.
