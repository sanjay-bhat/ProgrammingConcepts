#!/usr/bin/env python3
"""#265 Paint House II: carry the best total, its color, and the runner-up from house to house.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

COSTS = [[1, 5, 3], [2, 9, 4]]                        # LeetCode example 1: 5
SAMPLES = [(COSTS, 5), ([[1, 3], [2, 4]], 5)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, house, color), replace the second caption line and hold the frame.
# 1) Taking the cheapest allowed color at every house.
HARD_GREEDY = [[10, 1, 6, 7], [5, 7, 8, 11], [1, 7, 7, 12], [9, 1, 5, 4]]
NOTES_GREEDY = {
    ('cost', 1, 0): "The cheapest color for house 1 costs 5. Grabbing it looks right, and it's a trap.",
    ('cost', 2, 0): "Color 0 costs only 1 here. The best plan so far used color 0, so this builds on the runner-up.",
    'done': "House 1 paid 8 when 5 was on offer, and that kept the two 1s open. Always taking the cheapest gives 17.",
}
# 2) Not moving the old best down to runner-up when a new best arrives.
HARD_LOST = [[2, 1, 8, 11], [9, 1, 12, 7], [3, 6, 2, 10]]
NOTES_LOST = {
    ('keep', 0, 1): "This is the step people forget. Drop the 2 here, and the 8 would become the runner-up.",
    ('cost', 1, 1): "The runner-up is the 2 that moved down. If it had been lost, this would come out as 9.",
    'done': "Forget to move the old best down and you get 10.",
}


def plain_solution(costs):
    """The notebook's solution, to cross-check the traced run."""
    if not costs:
        return 0
    n, k = len(costs), len(costs[0])
    min1, min2, min_idx = 0, 0, -1
    for i in range(n):
        cur_min1, cur_min2, cur_idx = float('inf'), float('inf'), -1
        for j in range(k):
            cost = costs[i][j] + (min2 if j == min_idx else min1)
            if cost < cur_min1:
                cur_min2, cur_min1, cur_idx = cur_min1, cost, j
            elif cost < cur_min2:
                cur_min2 = cost
        min1, min2, min_idx = cur_min1, cur_min2, cur_idx
    return min1


def cheapest_each_time(costs):
    """First attempt 1: at every house, the cheapest color that isn't next door's."""
    total, last = 0, -1
    for row in costs:
        price, last = min((v, j) for j, v in enumerate(row) if j != last)
        total += price
    return total


def runner_up_lost(costs):
    """First attempt 2: a new best overwrites the old one instead of pushing it down."""
    min1, min2, min_idx = 0, 0, -1
    for row in costs:
        a, b, at = float('inf'), float('inf'), -1
        for j, v in enumerate(row):
            cost = v + (min2 if j == min_idx else min1)
            if cost < a:
                a, at = cost, j
            elif cost < b:
                b = cost
        min1, min2, min_idx = a, b, at
    return min1


def trace(costs):
    events, totals = [], []

    def rec(kind, **kw):
        events.append(dict(kind=kind, totals=[r[:] for r in totals], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minCostII(self, costs: list[list[int]]) -> int:
            if not costs:
                return 0
            n, k = len(costs), len(costs[0])
            min1, min2, min_idx = 0, 0, -1
            rec('start', i=None, prev=(min1, min_idx, min2), cur=None)
            for i in range(n):
                cur_min1, cur_min2, cur_idx = float('inf'), float('inf'), -1
                totals.append([])                                   # display only
                for j in range(k):
                    cost = costs[i][j] + (min2 if j == min_idx else min1)
                    totals[-1].append(cost)                         # display only
                    rec('cost', i=i, j=j, cost=cost, prev=(min1, min_idx, min2), cur=(cur_min1, cur_idx, cur_min2))
                    old = (cur_min1, cur_min2)                      # display only
                    if cost < cur_min1:
                        cur_min2, cur_min1, cur_idx = cur_min1, cost, j
                        rec('keep', i=i, j=j, cost=cost, old=old, first=True, prev=(min1, min_idx, min2),
                            cur=(cur_min1, cur_idx, cur_min2))
                    elif cost < cur_min2:
                        cur_min2 = cost
                        rec('keep', i=i, j=j, cost=cost, old=old, first=False, prev=(min1, min_idx, min2),
                            cur=(cur_min1, cur_idx, cur_min2))
                min1, min2, min_idx = cur_min1, cur_min2, cur_idx
                rec('carry', i=i, prev=(min1, min_idx, min2), cur=None)
            try:                                                    # so the step is tied to the return line
                return min1
            finally:
                rec('done', i=None, prev=(min1, min_idx, min2), cur=None)

    assert Solution().minCostII(costs) == plain_solution(costs)
    return events


def plan(costs, totals):
    """One color per house that adds up to the best total, read back from the last house."""
    out, last = [], -1
    want = min(totals[-1])
    for i in range(len(costs) - 1, -1, -1):
        j = next(c for c, t in enumerate(totals[i]) if t == want and c != last)
        out.append(j)
        want -= costs[i][j]
        last = j
    assert want == 0
    return out[::-1]


def show(v):
    return '-' if v == float('inf') else v


def words(e, costs, notes):
    k, i, j = e['kind'], e['i'], e.get('j')
    note = (notes or {}).get('done' if k == 'done' else (k, i, j))
    if k == 'start':
        return ("Nothing is painted yet, so the best total and the runner-up both start at 0.",
                "We'll carry just three things from house to house: the best total, its color, and the runner-up.", STEP)
    if k == 'cost':
        price, (m1, mi, m2) = costs[i][j], e['prev']
        if i == 0:
            return (f"House 0 in color {j} costs {price}. There's no house before it, so that's the total.", note or "", KEY if note else 0.9)
        if j == mi:
            return (f"House {i} in color {j} costs {price}. The best plan ended in color {j} too, so add the runner-up, {m2}. That's {e['cost']}.",
                    note or "Two neighbors can't match, so the best is off limits here. This is why we carry a runner-up.", KEY)
        return (f"House {i} in color {j} costs {price}. The best plan ended in color {mi}, so it's fine to add it: {m1}. That's {e['cost']}.",
                note or "", KEY if note else STEP)
    if k == 'keep':
        c, (a, b) = e['cost'], e['old']
        if e['first'] and a == float('inf'):
            return (f"{c} is the first total for house {i}, so for now it's the best.", note or "", KEY if note else 0.8)
        if e['first']:
            return (f"{c} beats {a}, so it's the new best. The old best, {a}, moves down to runner-up.",
                    note or "", KEY if note else STEP)
        if b == float('inf'):
            return (f"{c} doesn't beat the best, {e['cur'][0]}, so it's the runner-up for now.", note or "", KEY if note else 0.9)
        return (f"{c} doesn't beat the best, {e['cur'][0]}, but it makes a better runner-up than {b}.", note or "", KEY if note else 0.9)
    m1, mi, m2 = e['prev']
    if k == 'carry':
        return (f"House {i} is done. Carry forward the best, {m1}, its color, {mi}, and the runner-up, {m2}.",
                "Everything else about this house can be forgotten.", STEP)
    p = plan(costs, e['totals'])
    return (f"The cheapest way to paint them all costs {m1}: " + ' plus '.join(str(costs[x][c]) for x, c in enumerate(p)) + '.',
            note or "Three numbers carried, and each price was looked at once.", END)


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


def build(costs, subtitle, notes=None):
    n, k = len(costs), len(costs[0])
    sc = Scene('#265 Paint House II: carry the best and the runner-up', subtitle, side_width=270)
    legend = [(ACTIVE, 'this color'), (style('window')[1], 'best so far'), (style('gold')[1], 'runner-up'),
              (style('good')[1], 'the cheapest plan')]
    for e in trace(costs):
        kind, i = e['kind'], e['i']
        prices, sums = {}, {}
        values = [[None] * k for _ in range(n)]
        for r, row in enumerate(e['totals']):
            for c, v in enumerate(row):
                values[r][c] = v
                sums[(r, c)] = 'muted'
                prices[(r, c)] = 'muted'
        if kind == 'done':
            for r, c in enumerate(plan(costs, e['totals'])):
                prices[(r, c)] = sums[(r, c)] = 'good'
        elif kind != 'start':
            here = i if kind == 'carry' else i - 1                  # the row the carried pair came from
            if here >= 0:
                m1, mi, m2 = e['prev']
                row = e['totals'][here]
                second = next(c for c, v in enumerate(row) if v == m2 and c != mi)
                sums[(here, mi)], sums[(here, second)] = 'window', 'gold'
            if kind != 'carry':
                for c in range(k):
                    prices[(i, c)] = 'plain'
                m1, mi, m2 = e['cur']
                for c, v in enumerate(e['totals'][i]):
                    sums[(i, c)] = 'plain'
                if mi >= 0:
                    sums[(i, mi)] = 'window'
                if m2 != float('inf'):
                    sums[(i, next(c for c, v in enumerate(e['totals'][i]) if v == m2 and c != mi))] = 'gold'
                prices[(i, e['j'])] = 'active'
                if kind == 'cost':
                    sums[(i, e['j'])] = 'active'
        heads = [f'c{c}' for c in range(k)]
        rows = [f'house {r}' for r in range(n)]
        left = DPTableView(costs, row_labels=rows, col_labels=heads, styles=prices, title='The price list', max_cell=52)
        right = DPTableView(values, col_labels=heads, styles=sums, title='Best total ending here', max_cell=52)
        rings = []
        if kind == 'cost' and i > 0:
            m1, mi, m2 = e['prev']
            use = mi if e['j'] != mi else next(c for c, v in enumerate(e['totals'][i - 1]) if v == m2 and c != mi)
            right.links = [dict(src=(i - 1, use), dst=(i, e['j']), color=ACTIVE)]
        right.rings = rings
        m1, mi, m2 = e['prev']
        info = [('best', m1, 'window'), ('its color', f'c{mi}' if mi >= 0 else '-'), ('runner-up', m2, 'gold')]
        if e['cur']:
            a, at, b = e['cur']
            info += [('new best', show(a), 'window'), ('its color', f'c{at}' if at >= 0 else '-'), ('new runner-up', show(b), 'gold')]
        cap, sub, hold = words(e, costs, notes)
        sc.frame([Row(left, right, 0.56)], cap, sub, hold,
                 side=MapView(info, 'Carried, then building' if e['cur'] else 'What we carry', headers=('name', 'value')),
                 counters={'best': m1}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for costs, want in SAMPLES:                                # both wrong versions pass both samples
        assert plain_solution(costs) == cheapest_each_time(costs) == runner_up_lost(costs) == want
    assert plain_solution(HARD_GREEDY) == 11 and cheapest_each_time(HARD_GREEDY) == 17
    assert plain_solution(HARD_LOST) == 5 and runner_up_lost(HARD_LOST) == 10
    return [
        (build(HARD_GREEDY, 'Hard example: the cheapest color for house 1 is a trap. Answer 11.', NOTES_GREEDY),
         "Taking the cheapest color you're allowed at every house passes both samples, but here it pays 17. "
         "The best plan pays 8 for house 1 when 5 was on offer, and the answer is 11."),
        (build(HARD_LOST, 'Hard example: the runner-up arrives before the best. Answer 5.', NOTES_LOST),
         "In the first house, the 2 is seen before the 1. If the 1 overwrites it instead of pushing it down to runner-up, "
         "both samples still pass, but here you get 10. The answer is 5."),
    ]


def main():
    args = cli()
    sc = build(COSTS, f'costs = {COSTS}. c0, c1, c2 are the colors. No two neighbors may match.')
    finish(sc, 265, "Watch house 1 in color 0: the best total so far also ended in color 0, so it has to use the runner-up instead.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
