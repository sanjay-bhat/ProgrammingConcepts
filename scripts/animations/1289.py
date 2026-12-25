#!/usr/bin/env python3
"""#1289 Minimum Falling Path Sum II: of the row above, only the two smallest totals matter.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import product
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]                         # LeetCode example 1
SAMPLES = [(MAIN, 13), ([[7]], 7)]

# Hard examples (interactive page only). The first attempts below pass both of LeetCode's examples.
# Notes are keyed by (kind, row, column) or by 'start' / 'done', and hold the frame.
# 1) Taking the smallest number in every row. Or only moving to a neighboring column.
HARD_GREEDY = [[7, 4, -2], [8, 7, 8], [8, 2, 8]]
NOTES_GREEDY = {
    'start': "The smallest numbers are -2, then 7, then 2. But the 7 and the 2 are both in column 1.",
    ('sum', 1, 0): "So 8 is worse than 7 in this row. But it keeps column 1 free for later.",
    ('sum', 2, 1): "The 2 can be used, because the best way so far ends in column 0.",
    'done': "Take the smallest number in every row, and you'd get -2, 7 and 8. That's 13.",
}
# 2) Forgetting that the old smallest total becomes the second smallest.
HARD_SHIFT = [[6, 1, 4], [6, 1, 8], [8, 2, 6]]
NOTES_SHIFT = {
    ('sum', 1, 1): "Don't lose the 7. It was the smallest until now, so it becomes the second smallest.",
    ('blocked', 2, 1): "And here we need it. If the 7 had been overwritten, we'd have to add 9.",
    'done': "Overwrite the smallest without moving it down, and you'd return 11.",
}


def by_all_paths(grid):
    """The slow, certain answer: every choice of one column per row."""
    n = len(grid)
    return min(sum(grid[r][c] for r, c in enumerate(p)) for p in product(range(n), repeat=n)
               if all(a != b for a, b in zip(p, p[1:])))


def greedy(grid):
    """First attempt 1: in every row, the smallest number that's allowed."""
    total, last = 0, -1
    for row in grid:
        last = min((c for c in range(len(row)) if c != last), key=lambda c: row[c])
        total += row[last]
    return total


def neighbors_only(grid):
    """First attempt 2: like the other falling path problem, only one column to the left or right."""
    best = grid[0]
    for row in grid[1:]:
        best = [v + min(best[k] for k in (c - 1, c + 1) if 0 <= k < len(row)) for c, v in enumerate(row)]
    return min(best)


def no_shift(grid):
    """First attempt 3: a new smallest total overwrites the old one, which is then lost."""
    def two(totals):
        a = b = float('inf')
        at = -1
        for c, v in enumerate(totals):
            if v < a:
                a, at = v, c
            elif v < b:
                b = v
        return a, b, at
    a, b, at = two(grid[0])
    for row in grid[1:]:
        a, b, at = two([v + (b if c == at else a) for c, v in enumerate(row)])
    return a


def trace(grid):
    events, totals, came = [], {}, {}

    def rec(kind, r=None, c=None, now=(None, None, None), new=None, **kw):
        events.append(dict(kind=kind, r=r, c=c, now=now, new=new, totals=dict(totals), came=dict(came), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minFallingPathSum(self, grid: list[list[int]]) -> int:
            n = len(grid)
            INF = float('inf')
            rec('start')

            min1, min2, min_col = INF, INF, -1
            for c, v in enumerate(grid[0]):
                old = min1                                       # display only
                if v < min1: min2, min1, min_col = min1, v, c
                elif v < min2: min2 = v
                totals[0, c] = v                                 # display only
                rec('first', 0, c, (min1, min2, min_col), old=old)

            for r in range(1, n):
                new_min1, new_min2, new_col = INF, INF, -1
                second = [k for k in range(n) if k != min_col and totals[r - 1, k] == min2][:1]    # display only
                for c in range(n):
                    old = new_min1                               # display only
                    prev = min2 if c == min_col else min1
                    came[r, c] = second[0] if c == min_col else min_col                            # display only
                    if c == min_col:
                        rec('blocked', r, c, (min1, min2, min_col), (new_min1, new_min2, new_col), prev=prev)
                    cur = grid[r][c] + prev
                    if cur < new_min1: new_min2, new_min1, new_col = new_min1, cur, c
                    elif cur < new_min2: new_min2 = cur
                    totals[r, c] = cur                           # display only
                    rec('sum', r, c, (min1, min2, min_col), (new_min1, new_min2, new_col), prev=prev, cur=cur, old=old)
                min1, min2, min_col = new_min1, new_min2, new_col
                rec('row', r, None, (min1, min2, min_col))

            try:                                                 # so the step is tied to the return line
                return min1
            finally:
                rec('done', n - 1, min_col, (min1, min2, min_col))

    assert Solution().minFallingPathSum(grid) == by_all_paths(grid)
    return events


plus = lambda a, b: f"{a} plus {b} is {a + b}" if b >= 0 else f"{a} minus {-b} is {a + b}"


def words(e, grid, notes, seen):
    k, r, c = e['kind'], e['r'], e['c']
    note = (notes or {}).get(k if k in ('start', 'done') else (k, r, c), '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return ("Pick one number in every row, and never the same column twice in a row. Make the sum as small as possible.",
                note or "In each row, we'll only remember the two smallest totals, and where the smallest one is.", KEY if note else 3.2)
    if k == 'first':
        v, (a, b, at) = grid[0][c], e['now']
        if c == 0:
            return f"Row 0. The totals are just the numbers. The first one is {v}, so it's the smallest so far.", '', 1.8
        if at == c:
            return f"{v} is smaller than {e['old']}. It's the new smallest, and {e['old']} moves down to second place.", '', 2.0
        return f"{v} is {'the second smallest' if b == v else 'too large for both places'}.", '', 1.3
    v = grid[r][c] if c is not None else None
    a, b, at = e['now']
    if k == 'blocked':
        return (f"Column {c} is taken: the smallest total above, {a}, is in the same column. So use the second smallest, {b}.",
                note or ("That's the only place where the smallest one isn't allowed. So two totals are always enough." if first else ''), KEY if note or first else 2.0)
    if k == 'sum':
        x, y, _ = e['new']
        end = ''
        if e['cur'] == x and e['new'][2] == c and e['old'] != float('inf'):
            end = f"That's the new smallest, and {e['old']} moves down to second place."
        return f"In column {c}, {plus(v, e['prev'])}.", note or end or ("The smallest total above is in another column, so we can use it." if c != at and first else ''), KEY if note else 1.6 if end else 1.3
    if k == 'row':
        return f"Row {r} is done. The smallest total is {a}, in column {at}. The second smallest is {b}.", ("The same total twice is fine. " if a == b else '') + ("These three numbers are all we need for the next row." if r == 1 else ''), 1.9
    return f"That was the last row, so the answer is {a}.", note or f"The green path has this sum. We never had to store it.", END


def build(grid, subtitle, notes=None):
    n = len(grid)
    sc = Scene('#1289 Minimum Falling Path Sum II: remember two totals', subtitle, side_width=300)
    legend = [(ACTIVE, 'we are here'), (style('good')[1], 'smallest total above'), (style('region3')[1], 'second smallest')]
    seen = set()
    show = lambda x: '-' if x is None or x in (float('inf'), -1) else x
    for e in trace(grid):
        k, r, c = e['kind'], e['r'], e['c']
        cells = [[{'style': 'plain', 'label': str(grid[a][b]), 'sub': f"total {e['totals'][a, b]}" if (a, b) in e['totals'] else ''} for b in range(n)] for a in range(n)]
        rings = []
        for (a, b) in e['totals']:
            cells[a][b]['style'] = 'window'
        if k in ('blocked', 'sum'):
            m2 = [b for b in range(n) if b != e['now'][2] and e['totals'][r - 1, b] == e['now'][1]][0]
            cells[r - 1][e['now'][2]]['style'] = 'good'
            cells[r - 1][m2]['style'] = 'region3'
            rings.append(((r - 1, m2 if c == e['now'][2] else e['now'][2]), ACTIVE, 4))
        if k in ('first', 'blocked', 'sum'):
            cells[r][c]['style'] = 'active'
        if k == 'row':
            at = e['now'][2]
            m2 = [b for b in range(n) if b != at and e['totals'][r, b] == e['now'][1]][0]
            cells[r][at]['style'], cells[r][m2]['style'] = 'good', 'region3'
        if k == 'done':
            for row in cells:
                for d in row:
                    d['style'] = 'plain'
            a, b = r, c
            while True:
                cells[a][b]['style'] = 'good'
                if a == 0:
                    break
                a, b = a - 1, e['came'][a, b]
        rows = [(name, show(x), st if show(x) != '-' else None) for name, x, st in zip(('min1', 'min2', 'min_col'), e['now'], ('good', 'region3', 'good'))]
        if e['new']:
            rows += [(name, show(x)) for name, x in zip(('new_min1', 'new_min2', 'new_col'), e['new'])]
        cap, sub, hold = words(e, grid, notes, seen)
        sc.frame([GridView(cells, outlines=rings, bridges=False)], cap, sub, hold, side=MapView(rows, 'What we remember', ('name', 'value')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for g, want in SAMPLES:                                      # the first attempts pass LeetCode's examples
        assert greedy(g) == no_shift(g) == by_all_paths(g) == want and (len(g) == 1 or neighbors_only(g) == want)
    assert by_all_paths(HARD_GREEDY) == 8 and greedy(HARD_GREEDY) == neighbors_only(HARD_GREEDY) == 13
    assert by_all_paths(HARD_SHIFT) == 9 and no_shift(HARD_SHIFT) == 11
    return [
        (build(HARD_GREEDY, 'Hard example: grid = [[7,4,-2],[8,7,8],[8,2,8]]. Answer: 8.', NOTES_GREEDY),
         "Take the smallest number that's allowed in every row. That passes both of LeetCode's examples. Here, you'd take -2, then 7. Now the 2 is in the same column "
         "as the 7, so you'd have to take an 8, and the sum is 13. With an 8 in the middle row, it's -2, 8 and 2, so 8."),
        (build(HARD_SHIFT, 'Hard example: grid = [[6,1,4],[6,1,8],[8,2,6]]. Answer: 9.', NOTES_SHIFT),
         "Keep the two smallest totals, but overwrite the smallest one without moving it to second place. That passes both examples, because the smallest total always comes "
         "first there. Here, column 1 has the smallest number in every row. The forgotten 7 costs you two: you'd return 11, not 9."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: grid = [[1,2,3],[4,5,6],[7,8,9]]')
    finish(sc, 1289, "Watch column 0 in every row. It can't use the smallest total from above, because that one is in the same column.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
