#!/usr/bin/env python3
"""#447 Number of Boomerangs: stand on one point, and count which distances come up again.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The points are drawn at their real places, so that equal
distances look equal.
"""
import os
import sys
from itertools import permutations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = [[0, 0], [1, 0], [2, 0], [1, 1]]                          # LeetCode example 1, plus one point
SAMPLES = [([[0, 0], [1, 0], [2, 0]], 2), ([[1, 1], [2, 2], [3, 3]], 2), ([[1, 1]], 0)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's three examples.
# Notes are keyed by (corner, other point), or by a kind of step.
# 1) Adding 2 every time a distance comes up again.
HARD_FOUR = [[1, 1], [0, 1], [2, 1], [1, 0], [1, 2]]
NOTES_FOUR = {
    ('1,1', '2,1'): "Up to here, plus 2 for each repeated distance would be right.",
    ('1,1', '1,0'): "It makes a pair with 0,1 and a pair with 2,1. If you only add 2, you lose one of them.",
    ('1,1', '1,2'): "Three new pairs at once. So this corner alone has 12.",
    'done': "If you add only 2 for each repeated distance, you get 14.",
}
# 2) Counting the steps along the grid, in place of the straight line.
HARD_STEPS = [[0, 0], [2, 0], [1, 1]]
NOTES_STEPS = {
    ('0,0', '1,1'): "Along the grid, it takes two steps to 2,0 and two steps to 1,1. But this line is shorter.",
    ('2,0', '1,1'): "It's the same from this side. Two steps along the grid, but not the same distance.",
    ('1,1', '2,0'): "These two really are equally far. That's the only V with two equal arms.",
    'done': "If you count steps along the grid, all three corners look right, and you get 6.",
}


def straight(p, q):
    return (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2


def steps(p, q):
    return abs(p[0] - q[0]) + abs(p[1] - q[1])


def by_triples(points, far=straight):
    """The slow, certain answer: every three points in every order. With far=steps, it's first attempt 2."""
    return sum(far(i, j) == far(i, k) for i, j, k in permutations(points, 3))


def add_two(points):
    """First attempt 1: plus 2 whenever a distance has been seen before."""
    total = 0
    for p in points:
        seen = set()
        for q in points:
            if straight(p, q) in seen:
                total += 2
            seen.add(straight(p, q))
    return total


def trace(points):
    events = []

    def rec(kind, total, seen=None, **kw):
        events.append(dict(kind=kind, total=total, seen=dict(seen or {}), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numberOfBoomerangs(self, points: list[list[int]]) -> int:
            total = 0
            rec('start', total)
            for x, y in points:
                seen = {}
                rec('corner', total, seen, corner=(x, y), met=[])
                met = []                                         # display only
                for a, b in points:
                    far = (x - a) ** 2 + (y - b) ** 2

                    same = seen.get(far, 0)
                    total += 2 * same
                    seen[far] = same + 1
                    if (a, b) != (x, y):                         # the corner itself is only shown in the map
                        met.append((a, b))
                        rec('again' if same else 'new', total, seen, corner=(x, y), other=(a, b), far=far, same=same, met=list(met))
            rec('done', total)
            return total

    assert Solution().numberOfBoomerangs(points) == by_triples(points)
    return events


def tag(p):
    return f'{p[0]},{p[1]}'


def words(e, points, notes, first):
    k = e['kind']
    if k == 'start':
        return (f"{len(points)} points. A boomerang is a V: a corner, and two ends that are equally far from it.",
                "Let's choose the corner first. Each point gets its turn.", KEY)
    if k == 'done':
        return (f"Every point was the corner once. The answer is {e['total']}.",
                notes.get('done') or "We never looked for three points at once. One corner and a tally were enough.", END)
    c = tag(e['corner'])
    if k == 'corner':
        return (f"Stand on {c}, with an empty tally. How far is it to each of the others?",
                "The corner is in the list as well, at distance 0. It's alone there, so it never adds anything." if first else '', KEY if first else 1.6)
    p, far, same = tag(e['other']), e['far'], e['same']
    dx, dy = abs(e['corner'][0] - e['other'][0]), abs(e['corner'][1] - e['other'][1])
    note = notes.get((c, p), '')
    head = f"To {p}: {dx} across and {dy} up or down. {dx}² + {dy}² = {far}." if dx and dy else f"To {p}, it's {dx or dy} in a straight line. Squared, that's {far}."
    if k == 'new':
        return (f"{head} It's the first one at this distance.", note or ("We compare the squares. If they're equal, the distances are equal, too." if first else ''),
                KEY if note or first else 1.6)
    if same == 1:
        return (f"{head} One point is there already. That's a pair, in two orders: plus 2.",
                note or (f"{tag(e['partners'][0])} and {p} are the two ends, and you can name either one first." if first else ''), KEY)
    return (f"{head} {same} points are there already. A pair with each of them, in two orders: plus {2 * same}.", note or "The more points there are at a distance, the more each new one adds.", KEY)


def build(points, subtitle, notes=None):
    notes, met = notes or {}, set()
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    wide, high = max(xs) - min(xs), max(ys) - min(ys)
    unit = min(200, 400 / wide, 300 / max(1, high))                  # pixels for a distance of 1
    pos = {tag(p): ((p[0] - min(xs)) * unit / 554 + 0.12, (max(ys) - p[1]) / max(1, high)) for p in points}
    tall = high * unit + 66
    sc = Scene('#447 Number of Boomerangs: who is equally far?', subtitle, side_width=230, height=int(tall) + 268)
    legend = [(style('gold')[1], 'the corner'), (ACTIVE, 'we measure this'), (style('good')[1], 'equally far'), (style('window')[1], 'measured')]
    for e in trace([list(p) for p in points]):
        k, looks, edges, lines, rows = e['kind'], {tag(p): 'plain' for p in points}, [], {}, []
        if 'corner' in e:
            c = tag(e['corner'])
            looks[c] = 'gold'
            for q in e['met']:
                looks[tag(q)] = 'window'
                edges.append((c, tag(q)))
                lines[c, tag(q)] = 'window'
            if 'other' in e:
                e['partners'] = [q for q in e['met'][:-1] if straight(q, e['corner']) == e['far']]
                for q in e['partners']:
                    looks[tag(q)] = lines[c, tag(q)] = 'good'
                looks[tag(e['other'])] = lines[c, tag(e['other'])] = 'active'
            rows = [(str(d), str(m), 'active' if d == e.get('far') else 'plain') for d, m in sorted(e['seen'].items())]
        cap, sub, hold = words(e, points, notes, k not in met)
        met.add(k)
        sc.frame(GraphView(pos, edges, styles=looks, edge_styles=lines, height=tall), cap, sub, hold, legend=legend,
                 side=MapView(rows, 'Tally of this corner', headers=('squared', 'points')), counters={'boomerangs': e['total']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for points, want in SAMPLES:                                 # both first attempts pass LeetCode's examples
        assert by_triples(points) == add_two(points) == by_triples(points, steps) == want
    assert by_triples(HARD_FOUR) == 20 and add_two(HARD_FOUR) == 14
    assert by_triples(HARD_STEPS) == 2 and by_triples(HARD_STEPS, steps) == 6
    return [
        (build(HARD_FOUR, 'Hard example: one point in the center, and four around it. Answer: 20.', NOTES_FOUR),
         "Add 2 whenever a distance comes up again. LeetCode's examples never have more than two points at the same distance, so you pass them. Here, there are "
         "four. The fourth one makes a pair with each of the other three. You'd get 14. The answer is 20."),
        (build(HARD_STEPS, 'Hard example: 2,0 and 1,1 both take two steps from 0,0. Answer: 2.', NOTES_STEPS),
         "Add the difference in x and the difference in y, and call that the distance. In LeetCode's examples, all the points are on a line, and it comes out "
         "right. Here, two steps straight on are longer than one across and one up. You'd get 6. The answer is 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'points = [[0,0],[1,0],[2,0],[1,1]]. Each point is the corner once.')
    finish(sc, 447, "Watch the corner on 1,0. All three others are equally far away. The second one adds 2, and the third one adds 4.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
