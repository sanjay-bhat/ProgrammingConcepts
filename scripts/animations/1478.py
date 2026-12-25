#!/usr/bin/env python3
"""#1478 Allocate Mailboxes: try every size for the last group, and look up the rest.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLES = [(([1, 4, 8, 10, 20], 3), 5), (([2, 3, 5, 12, 18], 2), 9)]
MAIN = SAMPLES[0][0]                                             # LeetCode example 1

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (mailboxes, houses), or by 'start' / 'costs' / 'done', and hold the frame.
# 1) Cut the street at the widest gaps.
HARD_GAPS = ([1, 2, 8, 12, 13, 20], 2)
NOTES_GAPS = {
    'start': "The widest gap is the one between 13 and 20. Would you cut there?",
    (1, 5): "This is what the first five houses pay if house 20 gets a mailbox of its own: 22.",
    (2, 6): "House 20 joins the others. That's 8 steps for one person, and it leaves a mailbox for 1 and 2.",
    'done': "Cut at the widest gap, and you'd return 22.",
}
# 2) One mailbox at a time, each time with the best cut.
HARD_ONE_BY_ONE = ([1, 2, 9, 10, 17, 19], 3)
NOTES_ONE_BY_ONE = {
    'start': "What if we add one mailbox at a time, and cut where it helps the most?",
    (2, 6): "With two mailboxes, the best cut is between 9 and 10. Keep that cut, and those two never share a mailbox.",
    (3, 6): "With three, it's between other houses. The table never decided on a cut, so it can still change.",
    'done': "Keep the first cut, and you'd return 10.",
}


def walk(group):
    return sum(abs(h - group[(len(group) - 1) // 2]) for h in group)


def by_cuts(houses, k):
    """The slow, certain answer: every way to divide the street."""
    houses = sorted(houses)
    n = len(houses)
    return min(sum(walk(houses[a:b]) for a, b in zip((0,) + c, c + (n,))) for c in itertools.combinations(range(1, n), k - 1))


def widest_gaps(houses, k):
    """First attempt 1: cut at the k - 1 widest gaps."""
    houses = sorted(houses)
    n = len(houses)
    cuts = tuple(sorted(sorted(range(1, n), key=lambda i: houses[i - 1] - houses[i])[:k - 1]))
    return sum(walk(houses[a:b]) for a, b in zip((0,) + cuts, cuts + (n,)))


def one_by_one(houses, k):
    """First attempt 2: k - 1 times, make the single cut that helps the most."""
    groups = [sorted(houses)]
    for _ in range(k - 1):
        options = [groups[:i] + [g[:c], g[c:]] + groups[i + 1:] for i, g in enumerate(groups) for c in range(1, len(g))]
        groups = min(options, key=lambda gs: sum(map(walk, gs)))
    return sum(map(walk, groups))


def trace(houses, k):
    houses = houses[:]
    events = []
    st = dict(dp=None, cost=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, houses=houses[:], dp=[r[:] for r in st['dp']] if st['dp'] else None,
                           cost=[r[:] for r in st['cost']] if st['cost'] else None, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minDistance(self, houses: list[int], k: int) -> int:
            n = len(houses)
            houses.sort()
            rec('start')

            cost = [[0] * n for _ in range(n)]
            for i in range(n):
                for j in range(i, n):
                    mid = (i + j) // 2
                    for h in range(i, j + 1):
                        cost[i][j] += abs(houses[h] - houses[mid])
            st['cost'] = cost                                   # display only
            rec('costs')

            INF = float('inf')
            dp = [[INF] * (k + 1) for _ in range(n + 1)]
            dp[0][0] = 0
            st['dp'] = dp                                       # display only

            for m in range(1, k + 1):
                for i in range(m, n + 1):
                    ways = []                                   # display only
                    for j in range(m - 1, i):
                        if dp[j][m - 1] < INF:
                            dp[i][m] = min(dp[i][m], dp[j][m - 1] + cost[j][i - 1])
                            ways.append((dp[j][m - 1] + cost[j][i - 1], j))     # display only
                    rec('entry', m=m, i=i, ways=ways)

            try:
                return dp[n][k]
            finally:
                rec('done', m=k, i=n)

    assert Solution().minDistance(houses, k) == by_cuts(houses, k)
    return events


def groups_of(dp, cost, m, i):
    """The groups (first, last) behind one entry, from left to right."""
    out = []
    while m:
        j = next(j for j in range(m - 1, i) if dp[j][m - 1] + cost[j][i - 1] == dp[i][m])
        out.append((j, i - 1))
        i, m = j, m - 1
    return out[::-1]


def listed(xs):
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def boxes(m):
    return f"{m} mailbox{'' if m == 1 else 'es'}"


def words(e, note):
    k, hs = e['kind'], e['houses']
    if k == 'start':
        return "Put up the mailboxes so that everybody together walks as little as possible.", note or "After sorting, people who share a mailbox are next to each other. So we only have to cut the street into groups.", KEY
    if k == 'costs':
        return "First, work out what each group would walk with one mailbox, at its middle house.", note or f"The top right corner is the whole street, from {hs[0]} to {hs[-1]}: {e['cost'][0][-1]} steps with one mailbox.", KEY
    if k == 'done':
        parts = [f"{listed(hs[a:b + 1])}" for a, b in groups_of(e['dp'], e['cost'], e['m'], e['i'])]
        return f"The lowest total is {e['dp'][e['i']][e['m']]}. The groups: " + ', then '.join(parts) + ".", note or "Every mailbox is at the middle house of its group.", END
    m, i = e['m'], e['i']
    a, b = groups_of(e['dp'], e['cost'], m, i)[-1]
    mid = hs[(a + b) // 2]
    if m == 1:
        first = i == 3
        if i == 1:
            return f"One mailbox, only house {hs[0]}: put it at the door. Nobody walks.", note, KEY if note else 1.6
        sums = ' plus '.join(str(abs(h - mid)) for h in hs[:i])
        return (f"One mailbox up to house {hs[i - 1]}: put it at {mid}. {sums} is {e['dp'][i][1]}.",
                note or ("The middle house is the best place. One step to either side makes it longer for more people than it helps." if first else ''), KEY if note or first else 1.7)
    if i == m:
        return f"{boxes(m)} up to house {hs[i - 1]}: one for each house. Nobody walks.", note, KEY if note else 1.4
    rest = e['dp'][a][m - 1]
    first = m == 2 and i == 3
    return (f"{boxes(m)} up to house {hs[i - 1]}: the last one serves {listed(hs[a:b + 1])}, for {e['cost'][a][b]}. Before that, it's {rest}. The total is {rest + e['cost'][a][b]}.",
            note or (f"We've tried every size for the last group. For the houses before, {boxes(m - 1)} is a row that we have already." if first else ''),
            KEY if note or first or i == len(hs) and m == len(e['dp'][0]) - 1 else 2)


def build(case, subtitle, notes=None):
    k = case[1]
    sc = Scene('#1478 Allocate Mailboxes: where does the last group start?', subtitle, side_width=260)
    legend = [(ACTIVE, 'last group'), (style('window')[1], 'houses before'), (style('good')[1], 'what we build on')]
    for e in trace(*case):
        kind, hs = e['kind'], e['houses']
        n = len(hs)
        note = (notes or {}).get((e['m'], e['i']) if kind == 'entry' else kind, '')
        look, cuts, marks, cells, rows = {}, [], {}, {}, []
        if kind in ('entry', 'done'):
            m, i = e['m'], e['i']
            gs = groups_of(e['dp'], e['cost'], m, i)
            for x, (a, b) in enumerate(gs):
                last = x == len(gs) - 1
                look.update({h: 'good' if kind == 'done' else 'active' if last else 'window' for h in range(a, b + 1)})
                marks[f'M{x + 1}'] = (a + b) // 2
            cuts = [a for a, _ in gs[1:]]
            cells = {(m - 1, i - 1): 'good' if kind == 'done' else 'active'}
            if kind == 'entry':
                a = gs[-1][0]
                if m > 1:
                    cells[m - 2, a - 1] = 'good'
                for total, j in e['ways']:
                    group = f'{hs[j]}..{hs[i - 1]}' if j < i - 1 else f'{hs[j]}'
                    rows.append((group, f"{e['dp'][j][m - 1]} + {e['cost'][j][i - 1]} = {total}", *(['good'] if j == a else [])))
            else:
                rows = [(f'M{x + 1} at {hs[(a + b) // 2]}', f"{e['cost'][a][b]} step{'' if e['cost'][a][b] == 1 else 's'}", 'good') for x, (a, b) in enumerate(gs)]
        street = ArrayView(hs, styles=look, pointers=marks, cuts=cuts, indices=False, title='house', cell=54)
        if kind == 'costs':
            cost = [[c if j >= i else None for j, c in enumerate(row)] for i, row in enumerate(e['cost'])]
            table = DPTableView(cost, row_labels=[f'from {h}' for h in hs], col_labels=[f'to {h}' for h in hs], styles={(0, n - 1): 'active'}, max_cell=44, title='Total walk for one group')
        else:
            low = [[None if e['dp'] is None or e['dp'][i][m] == float('inf') else e['dp'][i][m] for i in range(1, n + 1)] for m in range(1, k + 1)]
            table = DPTableView(low, row_labels=[f'{m} box{"" if m == 1 else "es"}' for m in range(1, k + 1)], col_labels=[f'{h}' for h in hs], styles=cells, max_cell=54, title='Lowest total up to this house')
        cap, sub, hold = words(e, note)
        sc.frame([street, table], cap, sub, hold, legend=legend, counters={'mailboxes': k},
                 side=MapView(rows, 'The groups' if kind == 'done' else 'Last group', headers=('', '') if kind == 'done' else ('houses', 'before + group'), empty='(nothing)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_cuts(*case) == widest_gaps(*case) == one_by_one(*case) == want
    assert by_cuts(*HARD_GAPS) == 14 and widest_gaps(*HARD_GAPS) == 22
    assert by_cuts(*HARD_ONE_BY_ONE) == 4 and one_by_one(*HARD_ONE_BY_ONE) == 10
    return [
        (build(HARD_GAPS, 'Hard example: the widest gap is the wrong place to cut. Answer: 14.', NOTES_GAPS),
         "Cut the street at the widest gaps. That passes both of LeetCode's examples. Here, house 20 would get its own mailbox, and the other five would share one. "
         "You'd return 22. It's better to cut after house 2, and the answer is 14."),
        (build(HARD_ONE_BY_ONE, 'Hard example: the best cut for two mailboxes is in the way for three. Answer: 4.', NOTES_ONE_BY_ONE),
         "Add one mailbox at a time, and cut where it helps the most. That passes both examples too. Here, the first cut separates 9 and 10, and those two should share a mailbox. "
         "You'd return 10, and the answer is 4."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: houses = [1, 4, 8, 10, 20], k = 3')
    finish(sc, 1478, "Watch the last group: we try every size for it, and look up the houses before it in the row above.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
