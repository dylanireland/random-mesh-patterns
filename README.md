# Mesh patterns in random mesh patterns

By Dylan Ireland, December 2026. Not peer reviewed. Corrections are welcome: please open an issue.

The paper is on Hexagon: [hexagon:2612.07620](https://hexagonmath.org/2612.07620).

In 2018 J. P. Smith and H. Ulfarsson [1] conjectured that a small picture of a certain kind, as soon as it has a shaded
box, becomes rarer and rarer inside large random pictures of the same kind. The paper in this repository,
[paper.tex](paper.tex), shows that this is false. It also finds out for every small picture what happens.

## The pictures

Put n points into a square grid, exactly one on every vertical line and one on every horizontal line. Then shade some of
the boxes between the lines. This is a mesh pattern of length n. In a random mesh pattern all n! ways to place the points
are equally likely, and a coin toss decides for every box whether it is shaded.

Here is a mesh pattern of length 2. The points are marked with o, and only the box in the lower left corner is shaded.

           |     |
        ---o-----+---
           |     |
        ---+-----o---
        ###|     |
        ###|     |

A large mesh pattern contains a small one if some of its points lie like the points of the small one, and if every shaded
box of the small one becomes a rectangle in the large one that has only shaded boxes and no point inside.

## The question and the answer

The conjecture: if a small mesh pattern has at least one shaded box, then the probability that a random mesh pattern of
length n contains it tends to 0 as n grows.

For the pattern above the probability is exactly 1/2 - 1/(2n), so it tends to 1/2. The reason is short. The box in the
lower left corner of the large pattern has to be shaded, and this happens in half of all cases. If it is shaded, look at the
leftmost point and at the lowest point. If they are different, they lie like the two points above, and there is nothing
between them and the corner. The leftmost point is the lowest one with probability 1/n, and only then the small pattern is
not contained.

The paper decides for every small pattern which of three things happens. The probability tends to 0, or it stays between two
numbers that are strictly between 0 and 1, or it tends to 1. The rule needs only pencil and paper. The first step is to
count the columns and the rows that contain a shaded box. If together they are more than the points of the small pattern,
then the probability tends to 0. So the conjecture is true for all patterns with k points and more than k^2/4 shaded boxes.
In the other cases one has to draw a small graph.

| points | patterns with a shaded box | tends to 0 | in between | tends to 1 |
| --- | --- | --- | --- | --- |
| 1 | 15 | 15 | 0 | 0 |
| 2 | 1022 | 1008 | 14 | 0 |
| 3 | 393210 | 392922 | 256 | 32 |
| 4 | 805306344 | 805292572 | 12896 | 876 |

If only one box is shaded, there is always a limit. It depends on the place of the box and on the number of points that lie
on the lines around it.

| place of the box | points on the lines around it | limit |
| --- | --- | --- |
| in a corner | 1 | 0 |
| in a corner | 2 | 1/2 |
| at the border, not in a corner | 2 | 0.71121... |
| at the border, not in a corner | 3 | 1 |
| inside | 2 | 0.79945... |
| inside | 3 or 4 | 1 |

The two decimal numbers are 1 minus the product of all 1 - 1/2^a, and 1 - e^(-c), where c is the sum of all 1/(2^a - 1).

## The idea of the proof

A long row of boxes is almost never completely shaded. So a shaded box forces the points next to it to be close together in
the large pattern, or close to the border. Points that have to be close to each other form a group. A group can be put in
about n places, and every point costs a factor 1/n, because the large pattern has only one point on every line. So one only has
to compare numbers of points and numbers of groups. If there are more points than groups in some part of the pattern, then
the probability tends to 0. The other cases need a count of pairs of places (the second moment method), with distances of very
different sizes.

## A question about intervals

Smith and Ulfarsson also asked what proportion of the intervals between two mesh patterns is shellable. This is a property
that makes the topology of an interval simple. The answer depends on what is counted. Among all intervals whose larger end
has length n almost all are shellable, but only because the smaller end almost always has length n as well. If the smaller end
is a fixed pattern without shaded boxes and the larger end is random, then almost no interval is shellable.

## What is new and what is not

- The conjecture and the question are from [1]. That paper proves the conjecture for the patterns with one point.
- D. Govc and J. P. Smith [2] studied which mesh patterns occur in random permutations, where all boxes count as shaded. They
  found limits strictly between 0 and 1 for that question.
- D. Bevan announced in a [talk of 2023](https://2023.permutationpatterns.com/p/bevan.pdf), on joint work with J. Smith, a rule
  of the same kind for random permutations. It holds for small patterns in which every shaded box lies in a completely shaded
  row or column, and it uses a graph that is closely related to the one in the paper.
- P. R. W. McNamara and E. Steingrimsson [3] proved that almost no interval between permutations is shellable if the smaller
  end is fixed.
- The way to the number 0.79945... in the table above, a count of pairs of points that are close together, goes back to
  J. Wolfowitz (1944) and I. Kaplansky (1945), who studied neighboring elements of random permutations.
- No earlier answer to the conjecture was found.

How the work was made is stated in the Acknowledgments of the paper.

## Check it

    python3 verify.py

This needs Python 3.8 or later and no other packages, and it takes about twenty seconds. The last line has to be CONFIRMED.
The program goes through all mesh patterns of length 1, 2 and 3 and counts how many contain the pattern above. It applies the
rule to all small patterns with at most 4 points, compares the limits for one shaded box with random samples, and counts
intervals.

    python3 second_check.py

This takes less than ten seconds, shares no code with the first program and uses other methods.
They cover only small cases. That the statements hold for all patterns rests on the proofs, which do not use
the programs. The file data.json has the exceptions with 2 and 3 points and the numbers of the first table above.

## What stays open

Does the probability always converge in the cases in between, and which numbers can be limits? Is there a similar rule for random
permutations and all small patterns? And what proportion of the intervals is shellable if the smaller end is any other fixed pattern?

## References

1. J. P. Smith and H. Ulfarsson, [The poset of mesh patterns](https://arxiv.org/abs/1802.08672), *Discrete Mathematics* 343
   (2020), 111848. Conjecture 3.10 and Question 5.6 of the arXiv version.
2. D. Govc and J. P. Smith, [Asymptotic behaviour of the containment of certain mesh
   patterns](https://arxiv.org/abs/2011.11382), *Discrete Mathematics* 345 (2022), 112813.
3. P. R. W. McNamara and E. Steingrimsson, [On the topology of the permutation pattern
   poset](https://arxiv.org/abs/1305.5569), *Journal of Combinatorial Theory, Series A* 134 (2015), 1-35.

The paper has the full list of references.

## License and citation

Programs and data: MIT License. Paper and text: CC BY 4.0. See [LICENSE](LICENSE) and
[LICENSE-TEXT.md](LICENSE-TEXT.md). To cite this work, use [CITATION.cff](CITATION.cff) or the "Cite this
repository" button on GitHub.
