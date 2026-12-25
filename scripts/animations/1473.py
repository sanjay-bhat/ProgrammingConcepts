#!/usr/bin/env python3
"""#1473 Paint House III: remember the last color and the number of neighborhoods, nothing else.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

PRICES = [[1, 10], [10, 1], [10, 1], [1, 10], [5, 1]]
MAIN = ([0] * 5, PRICES, 5, 2, 3)                                # LeetCode example 1
SAMPLES = [(MAIN, 9), (([0, 2, 1, 2, 0], PRICES, 5, 2, 3), 11), (([3, 1, 2, 3], [[1] * 3] * 4, 4, 3, 3), -1)]
NAMES = ['red', 'blue']

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (house, color, neighborhoods), ('house', house) or by 'start' / 'done', and hold the frame.
# 1) At most as many neighborhoods as wanted.
HARD_EXACT = ([0] * 4, [[3, 7], [1, 7], [1, 9], [9, 8]], 4, 2, 3)
NOTES_EXACT = {
    'start': "The cheapest colors are red, red, red, blue, for 13. That's only two neighborhoods, and we need three.",
    (3, 1, 2): "Here's the 13. It's the cheapest painting of all, but it has one neighborhood too few.",
    (3, 1, 3): "This one starts in blue for 7, only to get a third neighborhood.",
    'done': "Accept fewer neighborhoods as well, and you'd return 13.",
}
# 2) Repairing the cheapest painting, one house at a time.
HARD_REPAIR = ([0] * 4, [[8, 9], [9, 3], [3, 5], [9, 1]], 4, 2, 2)
NOTES_REPAIR = {
    'start': "The cheapest colors are red, blue, red, blue, for 15. That's four neighborhoods, and we need two.",
    (2, 1, 2): "House 2 in blue costs 2 more than in red. But it saves two neighborhoods at once.",
    'done': "Repair the cheapest painting, one house at a time, and you'd get stuck at 24.",
}


def groups(colors):
    return 1 + sum(a != b for a, b in zip(colors, colors[1:]))


def by_trying(houses, cost, m, n, target, enough=lambda count, target: count == target):
    """The slow, certain answer: every painting."""
    best = float('inf')
    for colors in itertools.product(range(n), repeat=m):
        if all(h in (0, c + 1) for h, c in zip(houses, colors)) and enough(groups(colors), target):
            best = min(best, sum(cost[i][c] for i, c in enumerate(colors) if not houses[i]))
    return best if best < float('inf') else -1


def at_most(*case):
    """First attempt 1: fewer neighborhoods than the target are fine too."""
    return by_trying(*case, enough=lambda count, target: count <= target)


def repair(houses, cost, m, n, target):
    """First attempt 2: start with the cheapest colors, and make the cheapest change that gets closer to the target."""
    colors = [h - 1 if h else min(range(n), key=lambda c: cost[i][c]) for i, h in enumerate(houses)]
    while groups(colors) != target:
        off = abs(groups(colors) - target)
        changes = [(cost[i][c] - cost[i][colors[i]], i, c) for i in range(m) if not houses[i] for c in range(n)
                   if abs(groups(colors[:i] + [c] + colors[i + 1:]) - target) < off]
        if not changes:
            return -1
        _, i, c = min(changes)
        colors[i] = c
    return sum(cost[i][c] for i, c in enumerate(colors) if not houses[i])


def walk_back(dp, houses, cost, m, n, target):
    """The colors of a cheapest painting, read from the finished table."""
    j, k = min(range(n), key=lambda c: dp[m - 1][c][target]), target
    out = [j]
    for i in range(m - 1, 0, -1):
        rest = dp[i][j][k] - (0 if houses[i] else cost[i][j])
        j, k = next((p, k - (p != j)) for p in range(n) if dp[i - 1][p][k - (p != j)] == rest)
        out.append(j)
    return out[::-1]


def trace(houses, cost, m, n, target):
    events = []
    st = dict(dp=[], i=0)

    def rec(kind, **kw):
        i = st['i']
        copy = lambda t: [row[:] for row in t]
        events.append(dict(kind=kind, i=i, now=copy(st['dp'][i]), old=copy(st['dp'][i - 1]) if i else None, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minCost(self, houses: List[int], cost: List[List[int]], m: int, n: int, target: int) -> int:
            INF = float('inf')
            dp = [[[INF] * (target + 1) for _ in range(n)] for _ in range(m)]
            st['dp'] = dp                                       # display only
            rec('start')

            if houses[0] != 0:
                dp[0][houses[0] - 1][1] = 0
            else:
                for j in range(n):
                    dp[0][j][1] = cost[0][j]
            rec('first')

            for i in range(1, m):
                st['i'] = i                                     # display only
                for j in range(n):
                    if houses[i] != 0 and houses[i] - 1 != j:
                        continue
                    paint_cost = 0 if houses[i] != 0 else cost[i][j]
                    for k in range(1, target + 1):
                        ways = []                               # display only
                        for pj in range(n):
                            prev_k = k - 1 if pj != j else k
                            if prev_k < 1 or dp[i - 1][pj][prev_k] == INF:
                                continue
                            dp[i][j][k] = min(dp[i][j][k], dp[i - 1][pj][prev_k] + paint_cost)
                            ways.append((dp[i - 1][pj][prev_k], pj, prev_k))    # display only
                        if k <= i + 1:                          # display only: i + 1 houses can't have more neighborhoods
                            rec('entry', j=j, k=k, paint=paint_cost, ways=ways)

            ans = min(dp[m - 1][j][target] for j in range(n))
            colors = walk_back(dp, houses, cost, m, n, target) if ans < INF else []     # display only
            rec('done', colors=colors)
            return ans if ans < INF else -1

    assert Solution().minCost(houses, cost, m, n, target) == by_trying(houses, cost, m, n, target)
    return events


class Row(View):
    """Views side by side, each with a small title above it."""

    def __init__(self, views, titles):
        self.views, self.titles = views, titles

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        gap = 40
        w, used = (x1 - x0 - gap * (len(self.views) - 1)) / len(self.views), 0
        for v, t in zip(self.views, self.titles):
            p.text((x0, y0 + 8), t, 'bold', 16)
            v.draw(p, (x0, y0 + 30, x0 + w, y1))
            used = max(used, v.used + 30)
            x0 += w + gap
        self.used = used


def many(k):
    return f"{k} neighborhood{'' if k == 1 else 's'}"


def words(e, case, note):
    houses, cost, m, n, target = case
    k, i = e['kind'], e['i']
    if k == 'start':
        return (f"Paint every house, for as little as possible, with exactly {target} neighborhoods.",
                note or "Next to each other and the same color means: one neighborhood. The table on top has the prices.", KEY)
    if k == 'first':
        return ("House 0 alone is one neighborhood, in either color. Write down both prices.",
                note or "We don't choose a color yet. The cheaper one may turn out to be the wrong one.", KEY)
    if k == 'done':
        price = e['now'][e['colors'][-1]][target]
        told = [f"{NAMES[c]}" for c in e['colors']]
        return f"With exactly {target} neighborhoods, the lowest cost is {price}: {', '.join(told)}.", note or "The other entries of the last house have the wrong number of neighborhoods, or cost more.", END
    j, count, ways = e['j'], e['k'], e['ways']
    head = f"House {i} in {NAMES[j]}, {many(count)}"
    if not ways:
        return f"{head}: there's no way.", note, KEY if note else 0.9
    low, pj, before = min(ways)
    total = low + e['paint']
    if len(ways) == 1:
        how = f"house {i - 1} must be {NAMES[pj]} too" if pj == j else f"house {i - 1} must be {NAMES[pj]}"
        sub = ("The same color, so the neighborhood goes on, and the number stays." if pj == j else "Another color, so a new neighborhood starts. There was one less before.") if i == 1 else ''
        return f"{head}: {how}. {low} plus {e['paint']} is {total}.", note or sub, KEY if note or i == 1 else 1.6
    other = max(ways)
    tie = low == other[0]
    return (f"{head}: before, it was {low} with {NAMES[pj]}{' or' if tie else ', or'} {other[0]} with {NAMES[other[1]]}. {low} plus {e['paint']} is {total}.",
            note or (f"House {i - 1} was in {NAMES[pj]} with {many(before)}. " + ("That neighborhood goes on." if pj == j else "Now a new one starts.") if i == 2 else ''),
            KEY if note or i == m - 1 and count == target else 2 if i == 2 else 1.6)


def build(case, subtitle, notes=None):
    houses, cost, m, n, target = case
    sc = Scene('#1473 Paint House III: exactly this many neighborhoods', subtitle, side_width=250)
    legend = [(ACTIVE, 'this entry'), (style('window')[1], 'what it can build on'), (style('good')[1], 'cheapest')]
    low = float('inf')
    for e in trace(*case):
        k, i = e['kind'], e['i']
        note = (notes or {}).get((i, e['j'], e['k']) if k == 'entry' else k, '')
        prices = [[cost[h][c] if not houses[h] else (0 if houses[h] == c + 1 else '-') for h in range(m)] for c in range(n)]
        plook, old, now = {}, {}, {}
        shown = lambda t: [[None if v == low else v for v in row[1:]] for row in t] if t else [[None] * target for _ in range(n)]
        after = shown(e['now'])
        rows = []
        if k == 'first':
            plook = {(c, 0): 'active' for c in range(n)}
            now = {(c, 0): 'good' for c in range(n)}
        if k == 'entry':
            j, count = e['j'], e['k']
            plook = {(j, i): 'active'}
            now = {(j, count - 1): 'active'}
            old = {(p, b - 1): 'window' for _, p, b in e['ways']}
            if e['ways']:
                _, p, b = min(e['ways'])
                old[p, b - 1] = 'good'
            else:
                after[j][count - 1] = '-'
            for v, p, b in sorted(e['ways']):
                rows.append((f'{NAMES[p]}, {b}', f"{v} + {e['paint']} = {v + e['paint']}", *(['good'] if (v, p, b) == min(e['ways']) else [])))
        if k == 'done':
            plook = {(c, h): 'good' for h, c in enumerate(e['colors'])}
            now = {(e['colors'][-1], target - 1): 'good'}
            rows = [(f'house {h}', f"{NAMES[c]}, {0 if houses[h] else cost[h][c]}", 'good') for h, c in enumerate(e['colors'])]
        heads = [f'{c}' for c in range(1, target + 1)]
        table = lambda t, s: DPTableView(t, row_labels=NAMES[:n], col_labels=heads, styles=s, max_cell=60)
        price = DPTableView(prices, row_labels=NAMES[:n], col_labels=[f'house {h}' for h in range(m)], styles=plook, max_cell=50, gap=14, title='Prices')
        if i == 0:
            low_row = Row([table(after, now)], ['House 0: cost by number of neighborhoods'])
        else:
            low_row = Row([table(shown(e['old']), old), table(after, now)], [f'Up to house {i - 1}', f'Up to house {i}'])
        cap, sub, hold = words(e, case, note)
        sc.frame([price, low_row], cap, sub, hold, legend=legend, counters={'wanted': target},
                 side=MapView(rows, 'The painting' if k == 'done' else 'House before', headers=('', '') if k == 'done' else ('color, number', 'cost'), empty='(nothing)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_trying(*case) == at_most(*case) == repair(*case) == want
    assert by_trying(*HARD_EXACT) == 17 and at_most(*HARD_EXACT) == 13
    assert by_trying(*HARD_REPAIR) == 17 and repair(*HARD_REPAIR) == 24
    return [
        (build(HARD_EXACT, 'Hard example: the cheapest painting has too few neighborhoods. Answer: 17.', NOTES_EXACT),
         "Take the cheapest painting with at most three neighborhoods. That passes all three of LeetCode's examples. Here, the cheapest one has only two, "
         "and you'd return 13. The task says exactly three, so somebody has to pay for an extra one: 17."),
        (build(HARD_REPAIR, 'Hard example: the cheapest repair goes in the wrong direction. Answer: 17.', NOTES_REPAIR),
         "Paint each house in its cheapest color, and then change one house at a time until the number is right. That passes all three examples too. "
         "Here, the cheapest first change is the wrong one, and you end at 24. The answer is 17."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: 5 houses, 2 colors (here: red and blue), target = 3')
    finish(sc, 1473, "Watch the last house in red with 3 neighborhoods: it can join the red house before it, or start a new one after a blue house.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
