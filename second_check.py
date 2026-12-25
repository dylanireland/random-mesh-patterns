"""Second checks for the paper "Mesh patterns in random mesh patterns", with other methods than verify.py and without
shared code. Python 3.8 or later, no packages. The last line of the output has to be CONFIRMED.

A mesh pattern of length k is stored as a word, for example "2413", and a whole number whose binary digits say which
boxes are shaded: the box (i, j) is the digit number i(k+1)+j.
"""
import itertools
import json
import math
import pathlib
import random
from fractions import Fraction


def require(condition, message):
    if not condition:
        raise SystemExit("ERROR in " + message)


def words(k):
    return ["".join(map(str, w)) for w in itertools.permutations(range(1, k + 1))]


# ------------------------------------------------------------ exact probabilities by inclusion and exclusion

def shaded_areas(pi, sigma, box):
    """For every occurrence of the word sigma in pi whose area for the box has no point inside: the area as a number."""
    n, k = len(pi), len(sigma)
    i, j = box
    result = set()
    for chosen in itertools.combinations(range(n), k):
        values = [pi[x] for x in chosen]
        order = sorted(values)
        if "".join(str(order.index(v) + 1) for v in values) != sigma:
            continue
        left, right = ([-1] + list(chosen) + [n])[i:i + 2]
        low, high = ([0] + order + [n + 1])[j:j + 2]
        if any(low < pi[x] < high for x in range(left + 1, right)):
            continue
        result.add(sum(1 << (a * (n + 1) + b) for a in range(left + 1, right + 1) for b in range(low, high)))
    return result


def probability(n, sigma, box):
    """The exact probability that a random mesh pattern of length n contains sigma with this one shaded box."""
    total = Fraction(0)
    for pi in itertools.permutations(range(1, n + 1)):
        areas = shaded_areas(pi, sigma, box)
        areas = [a for a in areas if not any(b != a and b & a == b for b in areas)]
        union = {0: 1}                                  # union of some areas -> sum of the signs
        for a in areas:
            new = dict(union)
            for u, sign in union.items():
                new[u | a] = new.get(u | a, 0) - sign
            union = new
        total += 1 - sum(Fraction(sign, 2 ** bin(u).count("1")) for u, sign in union.items())
    return total / math.factorial(n)


def exact_values():
    print("A. Exact probabilities for one shaded box, patterns of length 2")
    corner_1, corner_2 = [("12", (0, 0)), ("12", (2, 2)), ("21", (0, 2)), ("21", (2, 0))], \
                         [("21", (0, 0)), ("21", (2, 2)), ("12", (0, 2)), ("12", (2, 0))]
    border = [(w, b) for w in ("12", "21") for b in ((0, 1), (1, 0), (1, 2), (2, 1))]
    inside = [(w, (1, 1)) for w in ("12", "21")]
    last = {}
    for n in range(2, 6):
        row = []
        for name, group in (("corner, one side point", corner_1), ("corner, two", corner_2), ("border", border), ("inside", inside)):
            values = {probability(n, w, b) for w, b in group}
            require(len(values) == 1, "symmetry")
            row.append(values.pop())
        require(row[1] == Fraction(n - 1, 2 * n), "the formula 1/2 - 1/(2n)")
        # the border again: given the permutation, the point at the place a is good with probability 2^(-a) if the next larger
        # value stands to the right of it, independently for different a
        average = Fraction(0)
        for pi in itertools.permutations(range(1, n + 1)):
            miss = Fraction(1)
            for a in range(1, n + 1):
                if pi[a - 1] < n and pi.index(pi[a - 1] + 1) > a - 1:
                    miss *= 1 - Fraction(1, 2 ** a)
            average += miss
        require(row[2] == 1 - average / math.factorial(n), "the border formula")
        require(not last or all(row[t] > last[t] for t in (1, 2, 3)), "the growth of the last three")
        require(n < 4 or row[0] < last[0], "the decrease of the first one")
        last = dict(enumerate(row))
        print("   n = %d: corner with one side point %.4f, corner with two %.4f, border %.4f, inside %.4f" % ((n,) + tuple(map(float, row))))


# ------------------------------------------------------------ the criterion as a matching problem

def blocks(k, marks):
    """Groups as strings of digits, for example ["12", "3"], with a star if the group is tied."""
    result, word = [], ""
    for v in range(1, k + 1):
        word += str(v)
        if v == k or v not in marks:
            result.append(word)
            word = ""
    if 0 in marks:
        result[0] += "*"
    if k in marks:
        result[-1] += "*"
    return result


def assignment(sigma, columns, rows, memory={}):
    """Try to give every point a free group of its own. Returns None if this is impossible. Otherwise returns the marked
    columns and rows whose component contains a free group that is left over."""
    key = (sigma, columns, rows)
    if key in memory:
        return memory[key]
    k = len(sigma)
    P, V = blocks(k, columns), blocks(k, rows)
    ends = [(("P", next(b for b in P if str(t + 1) in b)), ("V", next(b for b in V if sigma[t] in b))) for t in range(k)]
    owner = {}

    def place(t, seen):
        for g in ends[t]:
            if "*" not in g[1] and g not in seen:
                seen.add(g)
                if g not in owner or place(owner[g], seen):
                    owner[g] = t
                    return True
        return False
    answer = None
    if all(place(t, set()) for t in range(k)):
        reached = {("P", b) for b in P if "*" not in b} | {("V", b) for b in V if "*" not in b}
        reached -= set(owner)
        size = -1
        while size != len(reached):
            size = len(reached)
            for a, b in ends:
                if a in reached or b in reached:
                    reached |= {a, b}
        loose = lambda kind, B, m: (kind, next(b for b in B if str(max(m, 1)) in b)) in reached
        answer = (frozenset(i for i in columns if loose("P", P, i)), frozenset(j for j in rows if loose("V", V, j)))
    memory[key] = answer
    return answer


def marks(S, k):
    boxes = [divmod(t, k + 1) for t in range((k + 1) ** 2) if S >> t & 1]
    return frozenset(i for i, j in boxes), frozenset(j for i, j in boxes)


def behaviour(sigma, S):
    k = len(sigma)
    if assignment(sigma, *marks(S, k)) is None:
        return "0"
    T = S
    while T:                                            # all non-empty subsets T of S
        if assignment(sigma, *marks(T, k)) == (frozenset(), frozenset()):
            return "between"
        T = (T - 1) & S
    return "1"


def criterion():
    print("B. Theorem 3 in another form: every point needs a free group of its own")
    data = json.loads(pathlib.Path(__file__).with_name("data.json").read_text())
    for k in (1, 2, 3):
        found, count = [], {"0": 0, "between": 0, "1": 0}
        by_marks = {}
        for S in range(1, 1 << (k + 1) ** 2):
            by_marks.setdefault(marks(S, k), []).append(S)
        for sigma in words(k):
            for m, sets in by_marks.items():
                if assignment(sigma, *m) is None:
                    count["0"] += len(sets)
                    continue
                for S in sets:
                    c = behaviour(sigma, S)
                    count[c] += 1
                    found.append([sigma, sorted(list(divmod(t, k + 1)) for t in range((k + 1) ** 2) if S >> t & 1), c])
        require([sum(count.values()), count["0"], count["between"], count["1"]] == data["table"][str(k)], "the numbers for length %d" % k)
        if k > 1:
            require(sorted(found) == sorted(data["not zero"][str(k)]), "the list for length %d" % k)
        print("   length %d: %s, equal to the data file" % (k, count))
    k, count = 4, {"between": 0, "1": 0}
    lines = [frozenset(c) for r in range(1, k + 2) for c in itertools.combinations(range(k + 1), r)]
    for m in itertools.product(lines, lines):
        ways = [sigma for sigma in words(k) if assignment(sigma, *m) is not None]
        require(not ways or len(m[0]) + len(m[1]) <= k, "Corollary 4")
        if ways:
            cells = [1 << (i * (k + 1) + j) for i in m[0] for j in m[1]]
            for r in range(1, len(cells) + 1):
                for c in itertools.combinations(cells, r):
                    if marks(sum(c), k) == m:
                        for sigma in ways:
                            count[behaviour(sigma, sum(c))] += 1
    require([count["between"], count["1"]] == data["table"]["4"][2:], "the numbers for length 4")
    print("   length 4: %s, equal to the data file" % count)
    for text, s, S, c in data["examples"]:
        k = len(s)
        require(behaviour("".join(map(str, s)), sum(1 << (i * (k + 1) + j) for i, j in S)) == c, "example " + text)
    print("   the examples of the paper agree")


# ------------------------------------------------------------ the two constants and a simulation with large n

def constants():
    print("C. The constants of Theorem 5, computed in two ways, and a simulation with n = 400")
    x = Fraction(1, 2)
    euler = 1 + sum((-1) ** m * (x ** (m * (3 * m - 1) // 2) + x ** (m * (3 * m + 1) // 2)) for m in range(1, 12))
    direct = Fraction(1)
    for a in range(1, 200):
        direct *= 1 - x ** a
    require(abs(euler - direct) < Fraction(1, 10 ** 40), "Euler's pentagonal numbers")
    clausen = sum(Fraction(2 ** a + 1, (2 ** a - 1) * 2 ** (a * a)) for a in range(1, 15))
    lambert = sum(Fraction(1, 2 ** a - 1) for a in range(1, 200))
    divisors = sum(Fraction(sum(m % d == 0 for d in range(1, m + 1)), 2 ** m) for m in range(1, 200))
    require(abs(clausen - lambert) < Fraction(1, 10 ** 40) and abs(divisors - lambert) < Fraction(1, 10 ** 40), "the divisor sum")
    beta, gamma = 1 - float(direct), 1 - math.exp(-float(lambert))
    print("   sum of 1/(2^a - 1) = %.12f, beta = %.12f, gamma = %.12f" % (float(lambert), beta, gamma))
    rng = random.Random(24122026)
    n, samples, longest = 400, 1500, 11
    border = inside = 0
    for _ in range(samples):
        pi = list(range(1, n + 1))
        rng.shuffle(pi)
        place = [0] * (n + 1)
        for a, v in enumerate(pi):
            place[v] = a
        # 12 with (0,1): the point in the place a+1 and the next larger value to the right of it, a+1 shaded boxes
        border += any(v < n and place[v + 1] > a and rng.getrandbits(a + 1) == 0 for a, v in enumerate(pi[:40]))
        # 12 with (1,1): two points at distances c and d with c d shaded boxes between them and no point inside
        dark = {}
        good = False
        for c in range(1, longest + 1):
            for a in range(n - c):
                d = pi[a + c] - pi[a]
                if 1 <= d <= longest and c * d <= 16 and not good:
                    if any(pi[a] < pi[e] < pi[a + c] for e in range(a + 1, a + c)):
                        continue
                    good = all(dark.setdefault((e, f), rng.random() < 0.5) for e in range(a, a + c) for f in range(pi[a], pi[a + c]))
        inside += good
    print("   %d samples: border %.3f, inside %.3f" % (samples, border / samples, inside / samples))
    require(abs(border / samples - beta) < 0.05 and abs(inside / samples - gamma) < 0.05, "the simulation")


# ------------------------------------------------------------ pairs of mesh patterns of length 3, and the two parts

def pairs():
    print("D. Theorem 6")
    n, side = 3, 4
    below = {}                                          # all subsets of a set of boxes, as the binary digits of a number
    for k in (1, 2):
        size = 1 << (k + 1) ** 2
        for g in range(size):
            family, T = 0, g
            while True:
                family |= 1 << T
                if T == 0:
                    break
                T = (T - 1) & g
            below[k, g] = family
    number = 0
    for pi in itertools.permutations((1, 2, 3)):
        occurrences = []
        for k in (1, 2):
            for chosen in itertools.combinations(range(1, n + 1), k):
                v = [pi[a - 1] for a in chosen]
                xs, ys = [0, *chosen, n + 1], [0, *sorted(v), n + 1]
                areas = []
                for i in range(k + 1):
                    for j in range(k + 1):
                        if not any(ys[j] < pi[a - 1] < ys[j + 1] for a in range(xs[i] + 1, xs[i + 1])):
                            areas.append((1 << (i * (k + 1) + j), sum(1 << (a * side + b) for a in range(xs[i], xs[i + 1])
                                                                       for b in range(ys[j], ys[j + 1]))))
                occurrences.append((k, v == sorted(v), areas))
        for P in range(1 << side * side):
            families = {}
            for k, up, areas in occurrences:
                g = 0
                for bit, area in areas:
                    if P & area == area:
                        g |= bit
                families[k, up] = families.get((k, up), 0) | below[k, g]
            number += sum(bin(f).count("1") for f in families.values())
    same = 6 * 3 ** 16
    r = math.sqrt(5) / 3
    bound = same * sum(math.comb(n, d) * r ** ((d + 1) * (n + 1)) for d in (1, 2))
    print("   pairs m < p with p of length 3 and m of length 1 or 2: %d, bound of the proof %d; pairs of the same length: %d"
          % (number, bound, same))
    require(number <= bound, "the bound for the pairs")

    def has(big, small):
        return any(all((big[c[a]] < big[c[b]]) == (small[a] < small[b]) for a in range(len(small)) for b in range(a))
                   for c in itertools.combinations(range(len(big)), len(small)))
    for word in ("21", "321", "2413", "25314"):             # patterns without shaded boxes are just permutations
        x = tuple(map(int, word))
        y = x + tuple(v + len(x) for v in x)
        inner = set()
        for size in range(len(x) + 1, len(y)):
            for c in itertools.combinations(y, size):
                z = tuple(sorted(c).index(v) + 1 for v in c)
                if has(z, x):
                    inner.add(z)
        parts = []
        for z in inner:
            joined = [q for q in parts if any(has(z, u) or has(u, z) for u in q)]
            parts = [q for q in parts if q not in joined] + [set.union({z}, *joined)]
        require(len(parts) == 2 and (min(map(len, parts)) > 1) == (len(x) > 2), "two parts")
        print("   %s: %d permutations strictly between x and two copies of x, in parts of sizes %s"
              % (word, len(inner), sorted(map(len, parts))))


exact_values()
criterion()
constants()
pairs()
print("CONFIRMED")
