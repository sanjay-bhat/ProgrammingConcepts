#!/usr/bin/env python3
"""#1039 Minimum Score Triangulation of Polygon: one triangle on the closing side, and two smaller pieces.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 3, 1, 4, 1, 5]                                        # LeetCode example 3
SAMPLES = [([1, 2, 3], 6), ([3, 7, 4, 5], 144), (MAIN, 13)]

# Hard example (interactive page only): the first attempt passes all three of LeetCode's examples.
# Notes are keyed by (i, j, k) or 'start' / 'done', and hold the frame.
HARD = [9, 8, 5, 1, 7]
NOTES = {
    'start': "The 9 is the most expensive corner. It sits between the 8 and the 7. Should it be cut off first?",
    (0, 4, 1): "This is the triangle you'd get by cutting off the 9 first: 9, 8 and 7. It alone costs 504.",
    (0, 4, 3): "Here the 9 is in two triangles instead of one. But both of them use the 1, so they're cheap.",
    'done': "Cut off the largest corner first, and you'd pay 819. Being in one triangle isn't cheap if the neighbors are large.",
}


def by_trying(v):
    """The slow, certain answer: the same choice for the side between first and last, without a table."""
    if len(v) < 3:
        return 0
    return min(v[0] * v[k] * v[-1] + by_trying(v[:k + 1]) + by_trying(v[k:]) for k in range(1, len(v) - 1))


def largest_first(v):
    """First attempt: cut off the corner with the largest value, again and again."""
    v, total = list(v), 0
    while len(v) > 2:
        i = max(range(len(v)), key=lambda i: v[i])
        total += v[i - 1] * v[i] * v[(i + 1) % len(v)]
        v.pop(i)
    return total


def trace(values):
    events = []
    best = {}                                                    # recorder only: the cheapest third corner of each piece

    def rec(kind, dp, **kw):
        events.append(dict(kind=kind, dp=[r[:] for r in dp], best=dict(best), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minScoreTriangulation(self, values):
            n = len(values)
            dp = [[0] * n for _ in range(n)]
            rec('start', dp)

            for length in range(2, n):
                for i in range(n - length):
                    j = i + length
                    dp[i][j] = float('inf')
                    for k in range(i + 1, j):
                        before = dp[i][j]
                        dp[i][j] = min(dp[i][j],
                            dp[i][k] + values[i] * values[k] * values[j] + dp[k][j])
                        if dp[i][j] < before:
                            best[i, j] = k
                        rec('try', dp, i=i, j=j, k=k, before=before)

            try:                                               # so the step is tied to the return line
                return dp[0][n - 1]
            finally:
                rec('done', dp)

    assert Solution().minScoreTriangulation(list(values)) == by_trying(list(values))
    return events


def cuts(best, i, j):
    """The lines of the cheapest way to cut the piece from i to j."""
    if j - i < 2:
        return []
    k = best[i, j]
    return [(i, k), (k, j)] + cuts(best, i, k) + cuts(best, k, j)


def costs(best, v, i, j):
    """What each triangle of the cheapest way costs, from left to right."""
    if j - i < 2:
        return []
    k = best[i, j]
    return costs(best, v, i, k) + [v[i] * v[k] * v[j]] + costs(best, v, k, j)


def words(e, v, note, seen):
    k, dp = e['kind'], e['dp']
    n = len(v)
    if k == 'start':
        return (f"A shape with {n} corners. Cutting it up always gives {n - 2} triangles. Which ones are the cheapest?",
                note or "The table holds the lowest cost for each piece, from one corner to another.", KEY)
    if k == 'done':
        return f"The full shape costs {dp[0][-1]}. That's the answer.", note or "Three green lines cut off the 3, the 4 and the 5. The triangle in the middle only costs 1.", END
    i, j, m = e['i'], e['j'], e['k']
    tri = v[i] * v[m] * v[j]
    left, right = dp[i][m], dp[m][j]
    total = left + tri + right
    if j - i == 2:
        first = 'small' not in seen
        seen.add('small')
        return (f"Corners {i} to {j} are just one triangle. {v[i]} times {v[m]} times {v[j]} is {tri}.",
                note or ("With three corners, there's nothing to choose." if first else ''), KEY if note else 2.0 if first else 1.2)
    more = (f", plus {left} for {i} to {m}" if left else '') + (f", plus {right} for {m} to {j}" if right else '')
    cap = f"Corners {i} to {j}, third corner {m}: {tri} for the triangle{more}. That's {total}."
    first = 'big' not in seen
    seen.add('big')
    full = j - i == n - 1
    if first:
        why = f"The line from {i} to {j} belongs to exactly one triangle. We try every third corner."
    elif full and m == i + 1:
        why = "Now it's the full shape. Both parts are always in the table already."
    elif total < e['before'] and m > i + 1:
        why = f"Better than {e['before']}, so we keep it."
    else:
        why = ''
    return cap, note or why, KEY if note or first or full and m == i + 1 else 1.7


def build(v, subtitle, notes=None):
    n = len(v)
    sc = Scene('#1039 Polygon: one triangle, two smaller pieces', subtitle, side_width=380)
    legend = [(ACTIVE, 'triangle now'), (style('good')[1], 'cheapest cuts'), (style('window')[1], 'in this piece')]
    sides = [(x, (x + 1) % n) for x in range(n)]
    turn = [2 * math.pi * x / n - math.pi / 2 for x in range(n)]
    spots = {x: (0.5 + 0.42 * math.cos(t), 0.5 + 0.5 * math.sin(t)) for x, t in enumerate(turn)}
    seen = set()
    for e in trace(v):
        k, dp = e['kind'], e['dp']
        note = (notes or {}).get((e['i'], e['j'], e['k']) if k == 'try' else k, '')
        looks, styles, table = {}, {}, {}
        for a in range(n):
            for b in range(n):
                if b <= a:
                    table[(a, b)] = 'muted'
        edges = list(sides)

        def draw(pairs, st):
            for a, b in pairs:
                if (a, b) not in edges and (b, a) not in edges:
                    edges.append((a, b))
                looks[(b, a) if (b, a) in edges else (a, b)] = st

        if k == 'try':
            i, j, m = e['i'], e['j'], e['k']
            styles = {x: 'window' if i <= x <= j else 'muted' for x in range(n)}
            draw(cuts(e['best'], i, m) + cuts(e['best'], m, j), 'good')
            draw([(i, m), (m, j), (i, j)], 'active')
            styles.update({x: 'active' for x in (i, m, j)})
            table.update({(i, m): 'window', (m, j): 'window', (i, j): 'active'})
            rule = [f"triangle  {v[i]} x {v[m]} x {v[j]} = {v[i] * v[m] * v[j]}",
                    f"total     {dp[i][m]} + {v[i] * v[m] * v[j]} + {dp[m][j]} = {dp[i][m] + v[i] * v[m] * v[j] + dp[m][j]}"]
        else:
            rule = ['one box per piece'] if k == 'start' else [' + '.join(map(str, costs(e['best'], v, 0, n - 1))) + f' = {dp[0][-1]}']
            if k == 'done':
                draw([c for c in cuts(e['best'], 0, n - 1) if (c[1] - c[0]) % n not in (1, n - 1)], 'good')
                table[(0, n - 1)] = 'good'
        now = (e.get('i'), e.get('j'))
        shown = [[None if b <= a or b - a > 1 and dp[a][b] == 0 and (a, b) != now else dp[a][b] for b in range(n)] for a in range(n)]
        cap, sub, hold = words(e, v, note, seen)
        sc.frame([ArrayView(v, styles, title='corners', cell=40),
                  GraphView(spots, edges, styles=styles, edge_styles=looks, text=dict(enumerate(v)), height=218),
                  TextView(rule, size=15)],
                 cap, sub, hold, side=DPTableView(shown, row_labels=list(range(n)), col_labels=list(range(n)), styles=table,
                                                  title='Lowest cost, from corner (row) to corner (column)', max_cell=54, font=16),
                 counters={'lowest': dp[0][-1]} if k == 'done' else None, legend=legend)
    return sc


def hard():
    """A harder input for the interactive page (scripts/motion_build.py)."""
    for v, want in SAMPLES:                                     # the first attempt passes LeetCode's examples
        assert by_trying(v) == largest_first(v) == want
    assert by_trying(HARD) == 175 and largest_first(HARD) == 819
    return build(HARD, 'Hard example: values = [9,8,5,1,7]. The largest corner has large neighbors. Answer: 175.', NOTES), \
        ("Cut off the largest corner first, so that it's only in one triangle. That passes all three of LeetCode's examples. Here the 9 goes "
         "together with the 8 and the 7, and that one triangle costs 504. You'd pay 819. With the 1 in every triangle, it's 175.")


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 3: values = [1,3,1,4,1,5]')
    finish(sc, 1039, "Watch the line between the first and the last corner of each piece: it belongs to exactly one triangle, and only the third corner has to be chosen.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
