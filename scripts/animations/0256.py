#!/usr/bin/env python3
"""#256 Paint House: for every house, the cheapest total if it ends up red, blue or green.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The code writes the totals over the
prices. The drawing keeps a copy of the prices on the left, so both can be seen.
"""
import os
import sys
from itertools import product
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

NAMES = ['red', 'blue', 'green']
STYLE = ['region8', 'region1', 'region0']
MAIN = [[17, 2, 17], [16, 16, 5], [14, 3, 19]]                  # LeetCode example 1
SAMPLES = [(MAIN, 10), ([[7, 6, 2]], 2)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (house, colour) or 'start' / 'done' and hold the frame.
# 1) Always take the cheapest colour that's allowed.
HARD_GREEDY = [[4, 5, 12], [1, 9, 10], [6, 2, 9], [3, 8, 1]]
NOTES_GREEDY = {
    'start': "Red is the cheapest colour for house 0. Taking it feels right.",
    (1, 0): "Red costs only 1 here. To use it, house 0 has to be blue, which is 1 more expensive. That's a bargain.",
    (2, 1): "This is where the bargain shows: a total of 8 after three houses.",
    'done': "Always take the cheapest colour that's allowed, and you'd pay 4, 9, 6 and 1. That's 20.",
}
# 2) Alternate between two colours, and pick the best pair.
HARD_THREE = [[3, 8, 9], [7, 2, 10], [11, 6, 1], [4, 9, 12]]
NOTES_THREE = {
    (1, 1): "Red, then blue. So far, two colours are enough.",
    (2, 2): "Green is by far the cheapest here, and it's allowed after blue. That's a third colour.",
    'done': "Red, blue, green, red. If you only alternate between two colours, the best you can do is 21.",
}


def every_way(costs):
    """The slow, certain answer: try every painting that follows the rule."""
    return min(sum(row[c] for row, c in zip(costs, way))
               for way in product(range(3), repeat=len(costs)) if all(a != b for a, b in zip(way, way[1:])))


def cheapest_allowed(costs):
    """First attempt 1: at each house, the cheapest colour that differs from the last one."""
    last, total = None, 0
    for row in costs:
        last = min((c for c in range(3) if c != last), key=lambda c: row[c])
        total += row[last]
    return total


def two_colours(costs):
    """First attempt 2: two colours in turn, for the best pair."""
    return min(sum(row[(a, b)[i % 2]] for i, row in enumerate(costs)) for a in range(3) for b in range(3) if a != b)


def trace(prices):
    events = []

    def rec(kind, costs, **kw):
        events.append(dict(kind=kind, costs=[r[:] for r in costs], **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def minCost(self, costs: list[list[int]]) -> int:
            if not costs:
                return 0
            for i in range(1, len(costs)):
                if i == 1:                                     # recorder only: the row the loop starts from
                    rec('start', costs)
                costs[i][0] += min(costs[i-1][1], costs[i-1][2])
                rec('cell', costs, i=i, c=0)
                costs[i][1] += min(costs[i-1][0], costs[i-1][2])
                rec('cell', costs, i=i, c=1)
                costs[i][2] += min(costs[i-1][0], costs[i-1][1])
                rec('cell', costs, i=i, c=2)
            try:                                               # so the step is tied to the return line
                return min(costs[-1])
            finally:
                rec('done', costs, answer=min(costs[-1]))

    assert Solution().minCost([r[:] for r in prices]) == every_way(prices)
    return events


def best_way(totals):
    """Follow the totals back from the last house (for the last frame only)."""
    way = [min(range(3), key=lambda c: totals[-1][c])]
    for row in reversed(totals[:-1]):
        way.append(min((c for c in range(3) if c != way[-1]), key=lambda c: row[c]))
    return way[::-1]


class Row(View):
    """Two views side by side."""

    def __init__(self, left, right, split=0.5):
        self.left, self.right, self.split = left, right, split

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        mid = x0 + (x1 - x0) * self.split
        self.left.draw(p, (x0, y0, mid - 12, y1))
        self.right.draw(p, (mid + 12, y0, x1, y1))
        self.used = max(self.left.used, self.right.used)


def plus(xs):
    return ' + '.join(map(str, xs))


def words(e, prices, notes):
    k, own = e['kind'], notes is None
    note = (notes or {}).get((e['i'], e['c']) if k == 'cell' else k)
    if k == 'start':
        return ("The first house has nobody before it, so its totals are just its prices.",
                note or "Don't choose a colour yet. Keep the best total for each of the three.", KEY)
    if k == 'cell':
        i, c = e['i'], e['c']
        a, b = [x for x in range(3) if x != c]
        ta, tb = e['costs'][i - 1][a], e['costs'][i - 1][b]
        best = a if ta <= tb else b
        cap = (f"House {i} in {NAMES[c]}: {prices[i][c]}, plus the cheaper of {NAMES[a]} {ta} and {NAMES[b]} {tb} before it. "
               f"That's {e['costs'][i][c]}.")
        if own and (i, c) == (1, 0):
            return cap, "House 0 can't be red then, so its red total isn't even looked at.", KEY
        if own and (i, c) == (2, 1):
            return cap, "Blue here is cheap, and so was everything on the way: house 1 green, and house 0 blue.", STEP
        return cap, note or '', KEY if note else STEP
    way = best_way(e['costs'])
    path = ', '.join(NAMES[c] for c in way)
    return (f"The smallest total in the last row is {e['answer']}. That's the answer.",
            note or f"The way there was {path}: {plus(prices[i][c] for i, c in enumerate(way))}.", END)


def build(prices, subtitle, notes=None):
    sc = Scene('#256 Paint House: three totals per house', subtitle)
    legend = [(ACTIVE, 'being filled in'), (style('good')[1], 'the cheaper one it came from'), (style('muted')[1], 'not worked out yet, or not allowed')]
    n = len(prices)
    rows = [f'house {i}' for i in range(n)]
    for e in trace(prices):
        k = e['kind']
        i, c = e.get('i', 0), e.get('c', 2)
        done = lambda r, q: r < i or (r == i and q <= c) or k == 'done'
        vals = [[e['costs'][r][q] if done(r, q) else None for q in range(3)] for r in range(n)]
        ts = {(r, q): 'plain' if done(r, q) else 'muted' for r in range(n) for q in range(3)}
        ps = {(r, q): STYLE[q] for r in range(n) for q in range(3)}
        links, rings, text = [], [], ' '
        if k == 'cell':
            a, b = [x for x in range(3) if x != c]
            prev = e['costs'][i - 1]
            best = a if prev[a] <= prev[b] else b
            ts[(i, c)], ts[(i - 1, best)], ts[(i - 1, c)] = 'active', 'good', 'muted'
            links = [dict(src=(i - 1, best), dst=(i, c))]
            rings = [((i, c), ACTIVE)]
            text = f"{prices[i][c]} + min({prev[a]}, {prev[b]}) = {e['costs'][i][c]}"
        if k == 'done':
            way = best_way(e['costs'])
            for r, q in enumerate(way):
                ts[(r, q)] = 'good'
            for r in range(n):
                for q in range(3):
                    if q != way[r]:
                        ps[(r, q)] = 'muted'
            text = f"{plus(prices[r][q] for r, q in enumerate(way))} = {e['answer']}"
        size = 62 if n < 4 else 54
        cap, sub, hold = words(e, prices, notes)
        sc.frame([Row(DPTableView(prices, rows, NAMES, styles=ps, title='The prices', max_cell=size, gap=14, rings=rings, font=18),
                      DPTableView(vals, rows, NAMES, styles=ts, title='The cheapest total so far, ending in this colour', max_cell=size, gap=14, links=links, font=18),
                      split=0.42),
                  TextView([text], size=20)], cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for costs, want in SAMPLES:                                # both first attempts pass both samples
        assert every_way(costs) == cheapest_allowed(costs) == two_colours(costs) == want
    assert every_way(HARD_GREEDY) == 9 and cheapest_allowed(HARD_GREEDY) == 20
    assert every_way(HARD_THREE) == 10 and two_colours(HARD_THREE) == 21
    return [
        (build(HARD_GREEDY, 'Hard example: paying 1 more for the first house saves 11 in the end. Answer 9.', NOTES_GREEDY),
         "The cheapest colour for the first house is a trap. Taking the cheapest colour that's allowed at every house passes both "
         "samples, but here it costs 20. The answer is 9."),
        (build(HARD_THREE, 'Hard example: the best way uses all three colours. Answer 10.', NOTES_THREE),
         "The best way uses all three colours. Alternating between the best two passes both samples, but here it costs 21. The answer "
         "is 10."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'costs = [[17,2,17],[16,16,5],[14,3,19]]. Neighbours must have different colours.')
    finish(sc, 256, "Watch where the arrow comes from: always from the cheaper of the two other colours, never from the same colour.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
