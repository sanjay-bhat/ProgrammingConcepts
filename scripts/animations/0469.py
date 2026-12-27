#!/usr/bin/env python3
"""#469 Convex Polygon: walk around it, and check that all turns go the same way.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The drawing is to scale, with y going up. The circle with
number i is points[i].
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[0, 0], [0, 10], [10, 10], [10, 0], [5, 5]]     # LeetCode's second example
SAMPLES = [([[0, 0], [0, 5], [5, 5], [5, 0]], True), (MAIN, False)]

# Notes are keyed by (kind, corner) or by the kind, and hold the frame.
NOTES_MAIN = {
    'start': "A left turn at one corner and a right turn at another one mean that there's a dent.",
    ('turn', 1): "The sign tells us the direction: below 0 is right, above 0 is left.",
    ('turn', 3): "It's a sharp turn, but it's still a right one. How sharp it is doesn't matter.",
    'dent': "This is the tip of the dent. We don't need to check corner 0 anymore.",
}
# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
HARD_LINE = [[0, 0], [3, 0], [6, 0], [6, 2], [6, 4], [0, 4]]             # 1) every turn has to be a real one
NOTES_LINE = {
    ('straight', 1): "If you demand a real turn at each corner, you return false right here.",
    ('turn', 2): "The points go around the other way this time, so all turns are left ones.",
    ('turn', 0): "The % n took us around the end, so the first corner is checked, too.",
    'done': "Four left turns, two times straight on, and no dent.",
}
HARD_ZERO = [[0, 0], [0, 4], [2, 4], [2, 3], [2, 2], [3, 2], [4, 2], [4, 0]]  # 2) compare only with the corner right before
NOTES_ZERO = {
    ('straight', 3): "The right turn from before stays in our memory. If you store the 0 instead, you forget it.",
    'dent': "The corner right before was a 0, so comparing only these two shows nothing. After this one comes a 0 again.",
}


def cross_at(points, j):
    """The cross product at corner j."""
    (ax, ay), (bx, by), (cx, cy) = points[j - 1], points[j], points[(j + 1) % len(points)]
    return (bx - ax) * (cy - by) - (by - ay) * (cx - bx)


def one_side(points):
    """The slow way: for each edge, all points are on the same side of its line."""
    for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
        side = [(bx - ax) * (y - ay) - (by - ay) * (x - ax) for x, y in points]
        if min(side) < 0 < max(side):
            return False
    return True


def real_turns(points):
    """First attempt: all cross products above 0, or all below 0."""
    turns = [cross_at(points, j) for j in range(len(points))]
    return min(turns) > 0 or max(turns) < 0


def neighbors_only(points):
    """First attempt: two corners next to each other must never turn in different directions."""
    return all(cross_at(points, j - 1) * cross_at(points, j) >= 0 for j in range(len(points)))


def trace(points):
    events = []

    def rec(kind, i=None, cross=None, turn=0):
        events.append(dict(kind=kind, i=i, cross=cross, turn=turn))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def isConvex(self, points: list[list[int]]) -> bool:
            n = len(points)
            turn = 0
            rec('start')

            for i in range(n):
                a, b, c = points[i], points[(i + 1) % n], points[(i + 2) % n]
                cross = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
                if cross == 0:
                    rec('straight', i, cross, turn)
                    continue
                if turn != 0 and (cross > 0) != (turn > 0):
                    try:                                                        # so this step is tied to the return line
                        return False
                    finally:
                        rec('dent', i, cross, turn)
                turn = cross
                rec('turn', i, cross, turn)

            rec('done', turn=turn)
            return True

    assert Solution().isConvex(points) == one_side(points)
    return events


def way(x):
    return 'left' if x > 0 else 'right'


def words(e, points, notes):
    k, n = e['kind'], len(points)
    if k == 'start':
        return "Walk around the polygon once, and look at the turn at each corner.", notes.get(k, "If all turns go the same way, there's no dent."), KEY
    if k == 'done':
        return f"All {n} corners are checked, and every turn goes {way(e['turn'])}. The answer is true.", notes.get(k, ''), END
    i = e['i']
    j, c = (i + 1) % n, (i + 2) % n
    note = notes.get((k, j), notes.get(k, ''))
    hold = KEY if note else 1.6
    path = f"From {i} to {j}, and on to {c}: "
    if k == 'straight':
        return path + "the cross product is 0. We go straight on, so skip it.", note, hold
    if k == 'dent':
        return path + f"{e['cross']}, a {way(e['cross'])} turn. The last one went {way(e['turn'])}, so the answer is false.", note, END
    return path + f"the cross product is {e['cross']}. That's a {way(e['cross'])} turn.", note, hold


def build(points, subtitle, notes=None):
    n, notes = len(points), notes or {}
    sc = Scene('#469 Convex Polygon: always the same turn', subtitle, height=650, side_width=250)
    xs, ys = [x for x, _ in points], [y for _, y in points]
    wide, high = 580, 370                                                # the free area for the centers of the circles
    unit = min(wide / (max(xs) - min(xs)), (high - 66) / (max(ys) - min(ys)))
    left = (wide - unit * (max(xs) - min(xs))) / 2 / wide
    nodes = {str(i): (left + unit * (x - min(xs)) / wide, (max(ys) - y) / (max(ys) - min(ys))) for i, (x, y) in enumerate(points)}
    edges = [(str(i), str((i + 1) % n)) for i in range(n)]
    legend = [(ACTIVE, 'the two edges at this corner'), (style('window')[1], 'right turn'), (style('good')[1], 'left turn'), (style('bad')[1], 'the dent')]
    seen = {}
    for e in trace(points):
        k, i = e['kind'], e['i']
        styles, looks = {}, {}
        if i is not None:
            seen[(i + 1) % n] = e['cross']
            looks = {edges[i]: 'active', edges[(i + 1) % n]: 'active'}
        for j, v in seen.items():
            styles[str(j)] = 'muted' if v == 0 else 'good' if v > 0 else 'window'
        if k == 'dent':
            styles[str((i + 1) % n)] = 'bad'
        rows = []
        for j, (x, y) in enumerate(points):
            here = i is not None and j == (i + 1) % n
            text = '-' if j not in seen else 'straight' if seen[j] == 0 else f'{seen[j]} {way(seen[j])}'
            rows.append((f'{j}: ({x},{y})', text, ('bad' if k == 'dent' else 'active') if here else None))
        cap, sub, hold = words(e, points, notes)
        sc.frame(GraphView(nodes, edges, directed=True, styles=styles, edge_styles=looks, height=high), cap, sub, hold, legend=legend,
                 side=MapView(rows, 'Corners', ('point', 'turn')), counters={'last turn': way(e['turn']) if e['turn'] else 'none'})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for p, want in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert real_turns(p) == neighbors_only(p) == want == one_side(p)
    assert not real_turns(HARD_LINE) and one_side(HARD_LINE)
    assert neighbors_only(HARD_ZERO) and not one_side(HARD_ZERO)
    return [
        (build(HARD_LINE, 'Hard example: points in the middle of an edge. Answer: true.', NOTES_LINE),
         "Demand that all cross products are above 0, or all below 0. That passes both of LeetCode's examples. "
         "But at a point in the middle of a straight edge, the cross product is exactly 0. You'd return false for a plain rectangle."),
        (build(HARD_ZERO, 'Hard example: a dent between two straight points. Answer: false.', NOTES_ZERO),
         "Accept the zeros, but compare each corner only with the one right before it. That also passes both of LeetCode's examples. "
         "Here, the left turn has a straight point on each side, so it never meets a right turn directly. You'd return true."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'points = [[0,0],[0,10],[10,10],[10,0],[5,5]]', NOTES_MAIN)
    finish(sc, 469, "The circle with a number is a point from the list. Follow the arrows, and watch which way you turn at each corner.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
