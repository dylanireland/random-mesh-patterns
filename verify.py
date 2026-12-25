"""Checks for the paper "Mesh patterns in random mesh patterns". Python 3.8 or later, no packages.

A mesh pattern is a pair (s, S). s is a permutation of 1, ..., k, written as a tuple, and S is a set of shaded
boxes (i, j) with 0 <= i, j <= k. The box (i, j) lies between the positions i and i+1 and between the values j
and j+1. A random mesh pattern of length n is one of the n! 2^((n+1)^2) mesh patterns of length n, all with the
same probability. The last line of the output has to be CONFIRMED.
"""
import json
import math
import os
import random
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations


def check(ok, text):
    if not ok:
        raise SystemExit("ERROR: " + text)


# ---------------------------------------------------------------- containment, straight from the definition

def occurs_at(small, big, places):
    """Do the points of big at these places (1 = first place) form an occurrence of small in big?"""
    (s, S), (p, P) = small, big
    xs = [0] + list(places) + [len(p) + 1]
    ys = [0] + sorted(p[x - 1] for x in places) + [len(p) + 1]
    if any(p[places[t] - 1] != ys[s[t]] for t in range(len(s))):
        return False                                    # the points are not in the same order as in s
    for i, j in S:                                      # the area of the box (i, j)
        for a in range(xs[i], xs[i + 1]):
            for b in range(ys[j], ys[j + 1]):
                if (a, b) not in P:
                    return False                        # a box of the area is not shaded
            if a > xs[i] and ys[j] < p[a - 1] < ys[j + 1]:
                return False                            # a point lies inside the area
    return True


def contains(big, small):
    return any(occurs_at(small, big, c) for c in combinations(range(1, len(big[0]) + 1), len(small[0])))


def all_mesh_patterns(n):
    boxes = [(a, b) for a in range(n + 1) for b in range(n + 1)]
    for p in permutations(range(1, n + 1)):
        for code in range(1 << len(boxes)):
            yield p, frozenset(x for t, x in enumerate(boxes) if code >> t & 1)


def random_mesh_pattern(n, rng):
    p = list(range(1, n + 1))
    rng.shuffle(p)
    return tuple(p), {(a, b) for a in range(n + 1) for b in range(n + 1) if rng.random() < 0.5}


# ---------------------------------------------------------------- the criterion of Theorem 3

@lru_cache(maxsize=None)
def excesses(s, columns, rows):
    """columns, rows: the marked ones. Returns the largest excess of a component, the excess of the component of
    every marked column and of every marked row, and the sum of all excesses."""
    k = len(s)

    def groups(marked):
        number = {1: 0}
        for i in range(1, k):
            number[i + 1] = number[i] + (0 if i in marked else 1)
        tied = {number[1]} if 0 in marked else set()
        return number, tied | ({number[k]} if k in marked else set())

    place, tied_place = groups(columns)
    value, tied_value = groups(rows)
    part = {t: t for t in range(1, k + 1)}              # part[t]: the component of the point (t, s[t-1])
    changed = True
    while changed:
        changed = False
        for t, u in combinations(range(1, k + 1), 2):
            if part[t] != part[u] and (place[t] == place[u] or value[s[t - 1]] == value[s[u - 1]]):
                part[t] = part[u] = min(part[t], part[u])
                changed = True
    excess = {}
    for c in set(part.values()):
        points = [t for t in part if part[t] == c]
        free = {place[t] for t in points} - tied_place, {value[s[t - 1]] for t in points} - tied_value
        excess[c] = len(points) - len(free[0]) - len(free[1])
    of_column = {i: excess[part[max(i, 1)]] for i in columns}
    of_row = {j: excess[part[s.index(max(j, 1)) + 1]] for j in rows}
    return max(excess.values()), of_column, of_row, sum(excess.values())


def limit_class(s, S):
    """'0': the probability tends to 0. 'between': it stays between two constants in (0,1). '1': it tends to 1."""
    S = set(S)
    if excesses(s, frozenset(i for i, j in S), frozenset(j for i, j in S))[0] > 0:
        return "0"
    while True:
        largest, column, row, total = excesses(s, frozenset(i for i, j in S), frozenset(j for i, j in S))
        check(largest <= 0, "a removal of boxes made an excess positive")
        keep = {(i, j) for i, j in S if column[i] == 0 and row[j] == 0}
        if keep == S:
            return "between" if S else "1"
        S = keep


# ---------------------------------------------------------------- the checks

def part_1():
    print("1. The counterexample: 21 with the box (0,0) shaded")
    m = ((2, 1), {(0, 0)})
    second = ((1, 2), {(0, 1)})                         # for part 3
    for n in (1, 2, 3):
        number = other = 0
        for q in all_mesh_patterns(n):
            number += contains(q, m)
            other += contains(q, second)
        everything = math.factorial(n) * 2 ** ((n + 1) ** 2)
        check(Fraction(number, everything) == Fraction(1, 2) - Fraction(1, 2 * n), "Theorem 2, n = %d" % n)
        print("   n = %d: %d of the %d mesh patterns contain it, that is 1/2 - 1/(2n)" % (n, number, everything))
        EXACT[n] = Fraction(other, everything)
    figure = DATA["figure"]
    big = (tuple(figure["permutation"]), {tuple(x) for x in figure["shaded"]})
    check(occurs_at(m, big, figure["places"]), "Figure 1")
    print("   the mesh pattern of length 6 in Figure 1 contains it, with %d of 49 boxes shaded" % len(big[1]))


def part_2():
    print("2. The criterion for all mesh patterns of length 1 to 4 (Corollary 4 and the numbers after it)")
    for k in (1, 2, 3, 4):
        numbers = {"0": 0, "between": 0, "1": 0}
        found = []
        sets = [frozenset(c) for r in range(k + 2) for c in combinations(range(k + 1), r)]
        for s in permutations(range(1, k + 1)):
            for columns in sets[1:]:
                for rows in sets[1:]:
                    largest, _, _, total = excesses(s, columns, rows)
                    if len(columns) <= k and len(rows) <= k:
                        check(total == len(columns) + len(rows) - k, "sum of the excesses")
                    check(len(columns) + len(rows) <= k or largest > 0, "Corollary 4")
        few = []                                        # sets S with (marked columns) + (marked rows) <= k
        for columns in sets[1:]:
            for rows in sets[1:]:
                if len(columns) + len(rows) <= k:
                    cells = [(i, j) for i in sorted(columns) for j in sorted(rows)]
                    for code in range(1, 1 << len(cells)):
                        S = [x for t, x in enumerate(cells) if code >> t & 1]
                        if {i for i, j in S} == columns and {j for i, j in S} == rows:
                            few.append(S)
        check(all(4 * len(S) <= k * k for S in few), "more than k^2/4 boxes")
        for s in permutations(range(1, k + 1)):
            for S in few:
                c = limit_class(s, S)
                numbers[c] += 1
                if c != "0" and k <= 3:
                    found.append(["".join(map(str, s)), sorted(map(list, S)), c])
        shaded = math.factorial(k) * (2 ** ((k + 1) ** 2) - 1)
        numbers["0"] = shaded - numbers["between"] - numbers["1"]
        check([shaded, numbers["0"], numbers["between"], numbers["1"]] == DATA["table"][str(k)], "the numbers for length %d" % k)
        if k in (2, 3):
            check(sorted(found) == sorted(DATA["not zero"][str(k)]), "list of the patterns of length %d" % k)
        print("   length %d: %d with a shaded box; limit 0: %d, between: %d, limit 1: %d"
              % (k, shaded, numbers["0"], numbers["between"], numbers["1"]))
    for k in range(2, 7):
        odd = range(1, k, 2)
        S = [(i, j) for i in odd for j in (odd if k % 2 == 0 else range(0, k, 2))]
        check(len(S) == k * k // 4, "number of boxes")
        check(all(limit_class(s, S) != "0" for s in permutations(range(1, k + 1))), "sharpness for k = %d" % k)
    print("   k^2/4 boxes are possible without the limit 0: checked for all permutations of length 2 to 6")
    for text, s, S, c in DATA["examples"]:
        check(limit_class(tuple(s), [tuple(x) for x in S]) == c, "example " + text)
    print("   the examples of the paper: " + ", ".join(e[0] + " -> " + e[3] for e in DATA["examples"]))


def limits():
    product = total = 1.0
    for a in range(1, 80):
        product *= 1 - 0.5 ** a
        total *= math.exp(-1 / (2 ** a - 1))
    return 1 - product, 1 - total


def one_box(s, i, j):
    """The limit of Theorem 5 for the box (i, j)."""
    k = len(s)
    sides = {t for t in (i, i + 1) if 1 <= t <= k} | {s.index(v) + 1 for v in (j, j + 1) if 1 <= v <= k}
    borders = (i in (0, k)) + (j in (0, k))
    if borders == 2:
        return 0.0 if len(sides) == 1 else 0.5
    if len(sides) > 2:
        return 1.0
    return limits()[2 - borders - 1]


def part_3():
    print("3. One shaded box (Theorem 5)")
    beta, gamma = limits()
    print("   beta = %.10f, gamma = %.10f" % (beta, gamma))
    for k in range(1, 6):
        for s in permutations(range(1, k + 1)):
            for i in range(k + 1):
                for j in range(k + 1):
                    x = one_box(s, i, j)
                    check(limit_class(s, [(i, j)]) == ("0" if x == 0 else "1" if x == 1 else "between"), "Theorem 5")
    print("   agrees with the criterion for all patterns of length 1 to 5 with one shaded box")
    for n in (1, 2, 3):
        bound = 1 - math.prod(1 - Fraction(1, 2 ** a) for a in range(1, n + 1))
        check(EXACT[n] <= bound < beta, "upper bound for the border")
        print("   12 with (0,1), n = %d: the exact probability %s is at most %s" % (n, EXACT[n], bound))
    rng = random.Random(2026)
    n, samples = 40, 1000
    tests = [((2, 1), (0, 0)), ((1, 2), (0, 0)), ((1, 2), (0, 1)), ((2, 1), (1, 1)), ((1, 3, 2), (2, 0))]
    hits = [0] * len(tests)
    for _ in range(samples):
        q = random_mesh_pattern(n, rng)
        for t, (s, box) in enumerate(tests):
            hits[t] += contains(q, (s, {box}))
    for (s, box), h in zip(tests, hits):
        x = one_box(s, *box)
        print("   %d random mesh patterns of length %d, %s with %s: frequency %.3f, limit %.3f"
              % (samples, n, "".join(map(str, s)), box, h / samples, x))
        check(abs(h / samples - x) < 0.08, "frequency")


def subpatterns(y, x):
    """All mesh patterns z with x <= z <= y, z different from x and y."""
    p, P = y
    n = len(p)
    found = set()
    for r in range(len(x[0]), n + 1):
        for places in combinations(range(1, n + 1), r):
            xs = [0] + list(places) + [n + 1]
            ys = [0] + sorted(p[a - 1] for a in places) + [n + 1]
            s = tuple(ys.index(p[a - 1]) for a in places)
            possible = [(i, j) for i in range(r + 1) for j in range(r + 1) if occurs_at((s, [(i, j)]), y, places)]
            for c in range(len(possible) + 1):
                for S in combinations(possible, c):
                    z = (s, frozenset(S))
                    if z not in found and z not in (x, y) and contains(z, x):
                        found.add(z)
    return found


def part_4():
    print("4. Intervals (Theorem 6)")
    for n in (1, 2):
        numbers = {}
        small = [m for k in range(n + 1) for m in all_mesh_patterns(k)]
        for q in all_mesh_patterns(n):
            for m in small:
                if contains(q, m):
                    numbers[len(m[0])] = numbers.get(len(m[0]), 0) + 1
        check(numbers[n] == math.factorial(n) * 3 ** ((n + 1) ** 2), "pairs with the same length")
        print("   pairs m <= p with p of length %d, by the length of m: %s" % (n, numbers))
    check(all((2 ** t + 1) ** 2 <= 5 ** t for t in range(2, 400)), "2^t + 1 <= 5^(t/2)")
    for text, s, S in (("21", (2, 1), []), ("321", (3, 2, 1), []), ("231 with (1,1)", (2, 3, 1), [(1, 1)]), ("2413 with (1,1)", (2, 4, 1, 3), [(1, 1)])):
        k = len(s)
        x = s, frozenset(S)
        y = s + tuple(v + k for v in s), frozenset(S) | {(i + k, j + k) for i, j in S}    # two copies of x
        check(limit_class(*x) == limit_class(*y) == "1", "the limit 1")
        inside = subpatterns(y, x)
        part = {z: z for z in inside}

        def root(z):
            while part[z] != z:
                z = part[z]
            return z
        for z in inside:
            for q in inside:
                if root(z) != root(q) and contains(z, q):
                    part[root(z)] = root(q)
        sizes = sorted(sum(root(z) == r for z in inside) for r in inside if root(r) == r)
        check(len(sizes) == 2 and (sizes[0] > 1) == (k > 2), "the interval should have two parts")
        print("   m = %s: %d mesh patterns lie strictly between m and two copies of m, in two parts of sizes %s" % (text, len(inside), sizes))


with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")) as f:
    DATA = json.load(f)
EXACT = {}
part_1()
part_2()
part_3()
part_4()
print("CONFIRMED")
