#!/usr/bin/env python3
"""#149 Max Points on a Line: stand on each point, count how many others share a direction.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The points are drawn at their real
coordinates, with y going up.
"""
import os
import sys
from collections import defaultdict
from math import gcd
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

POINTS = [[1, 1], [3, 2], [5, 3], [4, 1], [2, 3], [1, 4]]            # LeetCode example 2

# Hard examples (interactive page only). Notes are keyed by (kind, i, j) and replace that
# frame's second caption line (held as a KEY moment).
# 1) Two parallel lines. One slope table for the whole picture, with the set of points seen for each
#    slope, passes both LeetCode samples and answers 6 here.
HARD1 = ([[0, 0], [1, 2], [2, 4], [3, 0], [4, 2], [5, 4]], {
    ('count', 0, 2): "Same direction from the same starting point, so all three are on one line.",
    ('end', 0, None): "Now throw the table away. Slope 2/1 from a different point could be a different line.",
    ('count', 3, 4): "Slope 2/1 again, but this is the other line. One table for the whole picture would add these to the first three.",
    ('done', None, None): "Two parallel lines of three. A single table for all the points says 6.",
})
# 2) Shallow slopes that all round down to 0. Whole-number division passes both LeetCode samples
#    and answers 5 here. The best line is vertical, so skipping vertical pairs answers 2.
HARD2 = ([[0, 0], [5, 1], [3, 2], [5, 2], [5, 4]], {
    ('count', 0, 1): "Keep the fraction. Whole-number division would turn 1/5 into 0.",
    ('count', 0, 4): "Four directions, four entries. Whole-number division gives 0 for all of them and claims one line of 5.",
    ('vert', 1, 3): "The sideways step is 0, so there's no fraction to write down. Skipping these pairs would lose the best line.",
    ('vert', 1, 4): "Straight up again, so three points are on x = 5.",
    ('done', None, None): "The winner is the vertical line x = 5. Whole-number division says 5, and ignoring vertical pairs says 2.",
})


def trace(points):
    events = []

    def rec(kind, i=None, j=None, **kw):
        events.append(dict(kind=kind, i=i, j=j, **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def maxPoints(self, points: List[List[int]]) -> int:
            n = len(points)
            if n <= 2:
                return n
            result = 2
            for i in range(n):
                slopes = defaultdict(int)
                if i < n - 1:                                    # recorder only
                    rec('anchor', i, slopes={}, vert=0, result=result)
                dups = 1
                vert = 0
                max_slope = 0
                for j in range(i + 1, n):
                    dx = points[j][0] - points[i][0]
                    dy = points[j][1] - points[i][1]
                    if dx == 0 and dy == 0:
                        dups += 1
                        continue
                    if dx == 0:
                        vert += 1
                        rec('vert', i, j, slopes=dict(slopes), vert=vert, result=result, dx=dx, dy=dy)
                        max_slope = max(max_slope, vert)
                        continue
                    g = gcd(abs(dx), abs(dy))
                    step = (dx, dy)                              # recorder only
                    if dx < 0:
                        dx, dy = -dx, -dy
                    key = (dx // g, dy // g)
                    slopes[key] += 1
                    rec('count', i, j, slopes=dict(slopes), vert=vert, result=result, key=key, dx=step[0], dy=step[1])
                    max_slope = max(max_slope, slopes[key])
                old = result                                     # recorder only
                result = max(result, max_slope + dups, vert + dups)
                rec('end', i, slopes=dict(slopes), vert=vert, result=result, old=old, here=max_slope + dups)
            try:
                return result
            finally:                                             # recorder only
                rec('done', slopes={}, vert=0, result=result)

    answer = Solution().maxPoints(points)
    assert not events or events[-1]['result'] == answer
    return events


def answer(points):
    ev = trace(points)
    return ev[-1]['result'] if ev else len(points)


def same_line(points, i, j):
    """Every point on the line through points i and j (cross-multiplying, no division)."""
    (ax, ay), (bx, by) = points[i], points[j]
    return [k for k, (x, y) in enumerate(points) if (bx - ax) * (y - ay) == (by - ay) * (x - ax)]


def best_line(points):
    pairs = [(i, j) for i in range(len(points)) for j in range(i + 1, len(points))]
    return max((same_line(points, i, j) for i, j in pairs), key=len)


def spots(points, wide=344, high=222):
    """Fractions for GraphView: the same scale both ways, and y going up."""
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    k = min(wide / (max(xs) - min(xs)), high / (max(ys) - min(ys)))
    return {i: ((x - min(xs)) * k / wide, (max(ys) - y) * k / high) for i, (x, y) in enumerate(points)}


def build(points, notes=None):
    sc = Scene('#149 Max Points on a Line: same start, same slope, same line', f'points = {points}')
    legend = [(style('active')[1], 'starting point'), (style('good')[1], 'on this line'), (style('muted')[1], 'already done')]
    pos, name = spots(points), lambda i: f"({points[i][0]},{points[i][1]})"
    frac = lambda key: f'{key[1]}/{key[0]}'
    first = {'repeat': False, 'reset': False}
    for e in trace(points):
        k, i, j = e['kind'], e['i'], e['j']
        sub, hold, styles, edges, lit = '', STEP, {}, [], {}
        if i is not None:
            styles = {a: 'muted' for a in range(i)}
            styles[i] = 'active'
        if k == 'anchor':
            left = len(points) - 1 - i
            cap = f"Start from {name(i)} with an empty table. Measure the slope to " + (
                "the last point." if left == 1 else f"each of the {left} points after it.")
            if i == 0:
                sub = "Lines from the same starting point with the same slope are the same line."
            elif not first['reset'] and notes is None:
                first['reset'] = True
                sub = "The points before it are finished: every line through them has been counted."
        elif k in ('count', 'vert'):
            mates = [b for b in range(i + 1, j + 1) if b in same_line(points, i, j)]
            edges = [(i, b) for b in range(i + 1, j + 1)]
            lit = {(i, b): 'good' for b in mates}
            styles.update({b: 'good' for b in mates})
            count = len(mates)
            assert count == (e['vert'] if k == 'vert' else e['slopes'][e['key']])
            ups = f"{'up' if e['dy'] > 0 else 'down'} {abs(e['dy'])}" if e['dy'] else 'no change in height'
            side = f"{'right' if e['dx'] > 0 else 'left'} {abs(e['dx'])}"
            if k == 'vert':
                cap = f"To {name(j)}: {ups}, and no step sideways. " + (
                    "That's a vertical line, so count it separately." if count == 1
                    else f"Vertical again, so {count + 1} points are on this line.")
            else:
                cap = f"To {name(j)}: {ups}, {side}. " + (
                    f"That's slope {frac(e['key'])}" if count == 1 else f"Slope {frac(e['key'])} again") + (
                    ", which is new." if count == 1 else f", so {count + 1} points are on this line.")
            if count > 1 and not first['repeat'] and notes is None:
                first['repeat'] = True
                sub, hold = "Same start and same slope, so it has to be the same line.", KEY
            elif notes is None and k == 'count' and count > 1 and e['dx'] < 0:
                sub = f"Up and to the left is the same line as down and to the right, so both are written {frac(e['key'])}."
                hold = KEY
            elif count == 1:
                hold = 1.2
        elif k == 'end':
            if i == len(points) - 1:
                cap = f"{name(i)} has no points after it, so there's nothing left to measure."
            else:
                cap = f"Best line from {name(i)}: {e['here']} points. " + (
                    f"That beats {e['old']}." if e['here'] > e['old'] else f"The best stays at {e['result']}.")
            hold = 1.2
        else:
            win = best_line(points)
            assert len(win) == e['result']
            styles = {a: 'good' if a in win else 'muted' for a in range(len(points))}
            win = sorted(win, key=lambda a: points[a])
            edges = list(zip(win, win[1:]))
            lit = {x: 'good' for x in edges}
            cap = f"The answer is {e['result']}: " + ', '.join(name(a) for a in win) + '.'
            sub, hold = "Every pair was measured once, and each starting point had its own table.", END
        if notes and (k, i, j) in notes:
            sub, hold = notes[(k, i, j)], (END if k == 'done' else KEY)
        rows = [(frac(s), c, 'good' if k == 'count' and s == e['key'] else None) for s, c in e['slopes'].items()]
        if e['vert']:
            rows.append(('vertical', e['vert'], 'good' if k == 'vert' else None))
        sc.frame(GraphView(pos, edges, styles=styles, edge_styles=lit, text={a: f'{x},{y}' for a, (x, y) in enumerate(points)}),
                 cap, sub, hold,
                 side=MapView(rows, 'Slope table' if i is None else f'Slopes from {name(i)}', ('slope (up/across)', 'other points')),
                 counters={'best': e['result']}, legend=legend)
    return sc


def one_table(points):
    """First attempt: one slope table for the whole picture, collecting the points seen for each slope."""
    seen = defaultdict(set)
    for i in range(len(points)):
        for j in range(i + 1, len(points)):
            dx, dy = points[j][0] - points[i][0], points[j][1] - points[i][1]
            seen[dy / dx if dx else 'vertical'] |= {i, j}
    return max(map(len, seen.values()))


def per_anchor(points, slope, vertical=True):
    """First attempts that keep one table per point but get the slope itself wrong."""
    best = 2
    for i in range(len(points)):
        table = defaultdict(int)
        for j in range(i + 1, len(points)):
            dx, dy = points[j][0] - points[i][0], points[j][1] - points[i][1]
            if dx or vertical:
                table[slope(dy, dx) if dx else 'vertical'] += 1
        best = max([best] + [c + 1 for c in table.values()])
    return best


def prove():
    """The first attempts pass both LeetCode samples and go wrong on the hard examples."""
    whole, exact = lambda dy, dx: dy // dx, lambda dy, dx: dy / dx
    for pts, right in (([[1, 1], [2, 2], [3, 3]], 3), (POINTS, 4)):
        assert answer(pts) == one_table(pts) == per_anchor(pts, whole) == per_anchor(pts, exact, False) == right
    assert answer(HARD1[0]) == 3 and one_table(HARD1[0]) == 6
    assert answer(HARD2[0]) == 3 and per_anchor(HARD2[0], whole) == 5 and per_anchor(HARD2[0], exact, False) == 2


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(*HARD1),
             "Two parallel lines. One slope table for the whole picture passes both LeetCode samples, then joins the "
             "two lines together and answers 6 here. The answer is 3."),
            (build(*HARD2),
             "Shallow slopes and a vertical line. Whole-number division passes both LeetCode samples, then rounds every "
             "slope from (0,0) down to 0 and answers 5. Skipping vertical pairs answers 2. The answer is 3.")]


def main():
    args = cli()
    sc = build(POINTS)
    finish(sc, 149, "Watch the table when the start moves to (3,2): the same slope turns up three times, and that's the "
                    "line of four.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
