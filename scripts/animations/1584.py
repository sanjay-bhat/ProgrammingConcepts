#!/usr/bin/env python3
"""#1584 Min Cost to Connect All Points: one group grows, always by the cheapest step.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[0, 0], [2, 2], [3, 10], [5, 2], [7, 0]]                 # LeetCode example 1
SAMPLES = [(MAIN, 20), ([[3, 12], [-2, 5], [-4, 1]], 18)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, point), or by the kind alone, and hold the frame.
# 1) Connecting each point with its nearest neighbour.
HARD_GROUPS = [[0, 0], [2, 0], [1, 3], [9, 8], [11, 8], [10, 5]]
NOTES_GROUPS = {
    'start': "There are three points at the bottom left, and three at the top right. Something has to connect the two sides.",
    ('join', 5): "This is the bridge between the two sides. Neither of its ends is the nearest neighbour of the other, so it's easy to miss.",
    'done': "Connect each point with its nearest neighbour only, and you'd pay 12, for two networks that don't touch.",
}
# 2) Connecting the points in the order of the list.
HARD_ORDER = [[1, 1], [9, 1], [9, 8], [5, 2], [8, 5]]
NOTES_ORDER = {
    'start': "The second point in the list is (9,1). Is it a good idea to connect it right away?",
    ('better', 1, 3): "Just now, (9,1) would have cost 8. It was worth waiting for the point in between.",
    ('better', 2, 4): "The same thing again. From the point in the middle, it's much cheaper to get to (9,8).",
    'done': "Connect the points in the order of the list, and you'd pay 24.",
}


def distance(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def by_sorting(points):
    """Another certain way: sort all the pairs, and connect parts that are still separate."""
    part, total = list(range(len(points))), 0
    pairs = sorted((distance(points[i], points[j]), i, j) for i in range(len(points)) for j in range(i))
    for cost, i, j in pairs:
        if part[i] != part[j]:
            total += cost
            part = [part[i] if p == part[j] else p for p in part]
    return total


def nearest_neighbours(points):
    """First attempt 1: one connection per point, to its nearest neighbour."""
    pairs = set()
    for i, p in enumerate(points):
        j = min((k for k in range(len(points)) if k != i), key=lambda k: distance(p, points[k]))
        pairs.add((min(i, j), max(i, j)))
    return sum(distance(points[i], points[j]) for i, j in pairs)


def in_list_order(points):
    """First attempt 2: connect each point to the closest one that comes before it in the list."""
    return sum(min(distance(points[i], points[j]) for j in range(i)) for i in range(1, len(points)))


def trace(points):
    events = []
    st = dict(price=[], connected=[], total=0, partner={}, lines=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, price=list(st['price']), connected=list(st['connected']), total=st['total'],
                           partner=dict(st['partner']), lines=list(st['lines']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minCostConnectPoints(self, points: list[list[int]]) -> int:
            n = len(points)
            price = [float("inf")] * n
            price[0] = 0
            connected = [False] * n
            total = 0
            st.update(price=price, connected=connected)          # display only
            rec('start', at=0)

            for _ in range(n):
                here = -1
                for i in range(n):
                    if not connected[i] and (here == -1 or price[i] < price[here]):
                        here = i
                connected[here] = True
                total += price[here]
                st['total'] = total                              # display only
                if here in st['partner']:
                    st['lines'].append((st['partner'][here], here, price[here]))
                rec('join', at=here, cost=price[here])

                x, y = points[here]
                for i in range(n):
                    if not connected[i]:
                        old = price[i]                           # display only
                        price[i] = min(price[i], abs(points[i][0] - x) + abs(points[i][1] - y))
                        if price[i] < old:                       # display only
                            st['partner'][i] = here
                            rec('better', at=i, by=here, old=old)
            try:                                                 # so the last step is tied to the return line
                return total
            finally:
                rec('done', at=None)

    assert Solution().minCostConnectPoints(points) == by_sorting(points)
    return events


def words(e, points, note, seen):
    k, i = e['kind'], e['at']
    name = lambda j: f'({points[j][0]},{points[j][1]})'
    if k == 'start':
        return f"The group starts with {name(0)}. That costs nothing.", note or "For every other point, we remember its cheapest way into the group. We don't know any yet.", KEY
    if k == 'join':
        if not e['cost']:
            return f"{name(i)} is the first member of the group.", note or "Now find out what it costs to connect the others to it.", STEP
        left = [p for p, c in zip(e['price'], e['connected']) if not c]
        return (f"The cheapest point outside is {name(i)}, for {e['cost']}. Connect it to {name(e['partner'][i])}.",
                note or ("Every other way out of the group costs at least as much. So this one can't be a mistake." if 'join2' not in seen else
                         '' if left else "That was the last one."), KEY if note or 'join2' not in seen else STEP)
    if k == 'better':
        p, old = e['price'][i], e['old']
        if old == float('inf'):
            return f"From {name(e['by'])} to {name(i)} it's {p}.", note, QUICK if not note else KEY
        return (f"From {name(e['by'])}, it's only {p} to {name(i)}. Before, it was {old}.",
                note or ("The new member is closer. So the price drops." if 'drop' not in seen else ''), KEY if note or 'drop' not in seen else STEP)
    return f"Everybody is connected. The total price is {e['total']}.", note or f"{len(points)} points need {len(points) - 1} connections. One more would only close a circle.", END


def build(points, subtitle, notes=None):
    sc = Scene('#1584 Connect All Points: the cheapest step out of the group', subtitle, side_width=230)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'this step'), (style('window')[1], 'best way in so far'), (style('good')[1], 'in the group')]
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    spots = {str(i): (0.04 + 0.92 * (x - min(xs)) / (max(xs) - min(xs)), 0.94 - 0.92 * (y - min(ys)) / (max(ys) - min(ys)))
             for i, (x, y) in enumerate(points)}
    for e in trace(points):
        k, at = e['kind'], e['at']
        note = notes.get(k) or notes.get((k, at)) or notes.get((k, at, e.get('by')), '')
        looks = {str(i): 'good' for i, c in enumerate(e['connected']) if c}
        lines, edge_looks = [], {}
        for a, b, cost in e['lines']:
            lines.append((str(a), str(b), str(cost)))
            edge_looks[(str(a), str(b))] = 'active' if k == 'join' and b == at else 'good'
        rows = []
        for i, p in enumerate(e['price']):
            if e['connected'][i]:
                continue
            tag = f'({points[i][0]},{points[i][1]})'
            if i in e['partner']:
                a = e['partner'][i]
                lines.append((str(a), str(i), str(p)))
                edge_looks[(str(a), str(i))] = 'active' if k == 'better' and i == at else 'window'
            rows.append((tag, 'unknown' if p == float('inf') else str(p), 'active' if i == at and k == 'better' else 'plain'))
        cap, sub, hold = words(e, points, note, seen)
        if k == 'join' and e['cost']:
            seen.add('join2')
        if k == 'better' and e['old'] != float('inf'):
            seen.add('drop')
        sc.frame(GraphView(spots, lines, styles=looks, edge_styles=edge_looks, rings=[] if at is None else [(str(at), ACTIVE)],
                           text={str(i): f'{x},{y}' for i, (x, y) in enumerate(points)}, height=360),
                 cap, sub, hold, legend=legend, counters={'total': e['total']},
                 side=MapView(rows, 'Outside the group', headers=('point', 'price'), empty='(nobody left)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for points, want in SAMPLES:                                 # both first attempts pass LeetCode's examples
        assert by_sorting(points) == nearest_neighbours(points) == in_list_order(points) == want
    assert by_sorting(HARD_GROUPS) == 23 and nearest_neighbours(HARD_GROUPS) == 12
    assert by_sorting(HARD_ORDER) == 19 and in_list_order(HARD_ORDER) == 24
    return [
        (build(HARD_GROUPS, 'Hard example: points = [[0,0],[2,0],[1,3],[9,8],[11,8],[10,5]]. Answer: 23.', NOTES_GROUPS),
         "Connect each point with its nearest neighbour. That passes both of LeetCode's examples. Here, the points form two groups, and nobody has "
         "their nearest neighbour on the other side. You'd return 12, but the two halves wouldn't be connected. The right answer is 23."),
        (build(HARD_ORDER, 'Hard example: points = [[1,1],[9,1],[9,8],[5,2],[8,5]]. Answer: 19.', NOTES_ORDER),
         "Go through the list, and connect each point to the closest one before it. That passes both of LeetCode's examples too. Here, the best "
         "points in between come at the end of the list, when the expensive connections are paid for already. You'd return 24. The right answer is 19."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: points = [[0,0],[2,2],[3,10],[5,2],[7,0]]')
    finish(sc, 1584, "Watch the prices of the points outside. Each new member of the group can make some of them drop.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
