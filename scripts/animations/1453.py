#!/usr/bin/env python3
"""#1453 Maximum Number of Darts Inside of a Circular Dartboard: two darts on the edge fix the circle.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The wall is drawn as a grid of whole-number points, with y going up.
"""
import math
import os
import sys
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([[-3, 0], [3, 0], [2, 6], [5, 4], [0, 9], [7, 8]], 5)     # LeetCode example 2
SAMPLES = [(([[-2, 0], [2, 0], [0, 2], [0, -2]], 2), 4), (MAIN, 5)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (first dart, second dart, which circle), or by 'start' / 'done', and hold the frame.
# 1) Trying only the whole-number points as the center.
HARD_WHOLE = ([[0, 0], [0, 3], [3, 1]], 2)
NOTES_WHOLE = {
    'start': "All darts are at whole numbers. So is it enough to try the whole-number spots as the center?",
    ('A', 'B', 1): "The center lies between the whole-number points. Moved to any of them, the board would lose a dart.",
    'done': "Try only the whole-number spots, and you'd return 2.",
}
# 2) Checking only that all darts of a group are close enough to each other.
HARD_CLOSE = ([[0, 0], [4, 0], [2, 3]], 2)
NOTES_CLOSE = {
    'start': "The board is 4 wide, and no two darts are more than 4 apart. So do all three fit?",
    ('A', 'B', 0): "The board can't move at all, or it would lose one of them. C is 3 away from the center, and that's too far.",
    'done': "Any two of them fit, but not all three. Check only the pairs, and you'd return 3.",
}


def exactly(darts, r):
    """The slow, certain answer, in whole numbers only, so nothing is ever rounded."""
    best = 1
    for a in darts:
        for b in darts:
            dx, dy = b[0] - a[0], b[1] - a[1]
            d = dx * dx + dy * dy
            if not 0 < d <= 4 * r * r:
                continue
            count = 0
            for c in darts:
                ex, ey = c[0] - a[0], c[1] - a[1]
                left, cross, q = ex * ex + ey * ey - dx * ex - dy * ey, dx * ey - dy * ex, 4 * r * r - d
                # inside means: left <= cross * sqrt(q / d)
                if left <= 0:
                    count += cross >= 0 or left * left * d >= cross * cross * q
                else:
                    count += cross > 0 and left * left * d <= cross * cross * q
            best = max(best, count)
    return best


def whole_spots(darts, r):
    """First attempt 1: the center is always at a whole-number point."""
    xs, ys = [x for x, _ in darts], [y for _, y in darts]
    return max(sum((x - a) ** 2 + (y - b) ** 2 <= r * r for x, y in darts) for a in range(min(xs) - r, max(xs) + r + 1) for b in range(min(ys) - r, max(ys) + r + 1))


def close_together(darts, r):
    """First attempt 2: the largest group in which any two darts are at most 2r apart."""
    return max(len(g) for size in range(1, len(darts) + 1) for g in combinations(darts, size)
               if all((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 <= 4 * r * r for a, b in combinations(g, 2)))


def trace(darts, r):
    events, st = [], dict(best=1)
    few = len(darts) < 5                                        # with few darts, every circle gets its own step

    def rec(kind, **kw):
        events.append(dict(kind=kind, best=st['best'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numPoints(self, darts: list[list[int]], r: int) -> int:
            n = len(darts)
            best = 1
            rec('start')
            for i in range(n):
                for j in range(i + 1, n):
                    dx = darts[j][0] - darts[i][0]
                    dy = darts[j][1] - darts[i][1]
                    dist = math.hypot(dx, dy)
                    if dist > 2 * r:
                        rec('far', i=i, j=j, dist=dist)
                        continue
                    mx = (darts[i][0] + darts[j][0]) / 2
                    my = (darts[i][1] + darts[j][1]) / 2
                    h = math.sqrt(r * r - (dist / 2) ** 2)
                    px, py = -dy / dist * h, dx / dist * h
                    circles = []                                # display only
                    for cx, cy in [(mx + px, my + py), (mx - px, my - py)]:
                        cnt = sum(
                            1 for x, y in darts
                            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + 1e-6
                        )
                        old = best                              # display only
                        best = max(best, cnt)
                        circles.append((cx, cy, cnt))           # display only
                        st['best'] = best                       # display only
                        if few or (i, j) == (0, 1):             # display only
                            if not (h == 0 and len(circles) == 2):
                                rec('circle', i=i, j=j, circles=list(circles), old=old, one=h == 0, dist=dist)
                    if not few and (i, j) != (0, 1):            # display only
                        rec('pair', i=i, j=j, circles=circles, old=old, dist=dist)
            try:                                                # so the step is tied to the return line
                return best
            finally:
                rec('done')

    assert Solution().numPoints(darts, r) == exactly(darts, r)
    return events


NAMES = 'ABCDEF'


def near(v):
    return f'{round(v, 1) + 0:g}'


def spot(c):
    return f'({near(c[0])}, {near(c[1])})'


def inside(darts, r, c):
    return [k for k, (x, y) in enumerate(darts) if (x - c[0]) ** 2 + (y - c[1]) ** 2 <= r * r + 1e-6]


def count(n):
    return f"{n} dart{'' if n == 1 else 's'}"


def words(e, darts, r, note, seen):
    kind = e['kind']
    first = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return (f"Hang up a round board that reaches {r} in every direction. How many of the {len(darts)} darts can it cover?",
                note or "It could hang anywhere. But we only need to try the spots where two darts lie exactly on the edge.", KEY if note else 3.4)
    if kind == 'done':
        return f"All pairs are done. The best board covers {e['best']} darts.", note or "Any board can be pushed until two of its darts are on the edge. So we've missed nothing.", END
    a, b = NAMES[e['i']], NAMES[e['j']]
    if kind == 'far':
        return f"{a} and {b} are {near(e['dist'])} apart. The board is only {2 * r} wide, so they never fit together.", note, KEY if note else 1.9
    if kind == 'circle':
        cx, cy, n = e['circles'][-1]
        which = len(e['circles'])
        if e['one']:
            return (f"{a} and {b} are exactly {2 * r} apart, so there's only one spot, right between them. The board covers {count(n)}.", note, KEY if note else 2.2)
        lead = f"Put {a} and {b} on the edge. The center can be at {spot((cx, cy))}" if which == 1 else f"The other spot for {a} and {b} is {spot((cx, cy))}, on the opposite side"
        return (f"{lead}. The board covers {count(n)}.", note or ("Both darts are at the same distance from the center. A dart exactly on the edge counts, too." if which == 1 and (e['i'], e['j']) == (0, 1) else ''),
                KEY if note or (which == 1 and (e['i'], e['j']) == (0, 1)) else 2.0)
    n1, n2 = e['circles'][0][2], e['circles'][1][2]
    tail = f"Both boards cover {count(n1)}." if n1 == n2 else f"One board covers {n1}, the other one {n2}."
    return (f"{a} and {b} on the edge. {tail}", note or ("The picture shows the better one of the two." if first else ''), KEY if note else 1.8 if first else 1.4)


def wall(darts, r, pad, hue, center=None):
    """The whole-number points of the wall. Points on the board are blue; y goes up."""
    xs, ys = [x for x, _ in darts], [y for _, y in darts]
    cells = []
    for y in range(max(ys) + pad, min(ys) - pad - 1, -1):
        row = []
        for x in range(min(xs) - pad, max(xs) + pad + 1):
            on = center is not None and (x - center[0]) ** 2 + (y - center[1]) ** 2 <= r * r + 1e-6
            if [x, y] in darts:
                k = darts.index([x, y])
                row.append({'style': hue.get(k, 'plain'), 'label': NAMES[k]})
            elif center is not None and abs(x - center[0]) + abs(y - center[1]) < 1e-6:
                row.append({'style': 'window', 'label': '+'})
            else:
                row.append({'style': 'window'} if on else {'style': 'muted'})
        cells.append(row)
    return cells


def build(case, subtitle, notes=None):
    darts, r = case
    sc = Scene('#1453 Darts: two on the edge fix the board', subtitle, side_width=270)
    pad, cell = (0, 32) if len(darts) > 4 else (1, 38)
    legend = [(style('window')[1], 'on the board'), (ACTIVE, 'on the edge'), (style('good')[1], 'also covered'), (style('bad')[1], 'missed')]
    seen, top = set(), None
    for e in trace(*case):
        kind = e['kind']
        note = (notes or {}).get((NAMES[e['i']], NAMES[e['j']], len(e['circles']) - 1) if kind == 'circle' else kind, '')
        hue, center, heads = {}, None, ('', '')
        if kind == 'start':
            hue = {k: 'active' for k in range(len(darts))}
            title, heads, rows = 'The darts', ('dart', 'x, y'), [(NAMES[k], f'{x}, {y}') for k, (x, y) in enumerate(darts)]
        if kind == 'far':
            hue = {e['i']: 'bad', e['j']: 'bad'}
            title, rows = 'Too far apart', [('distance', near(e['dist']), 'bad'), ('board', f'{2 * r} wide')]
        if kind in ('circle', 'pair'):
            center = e['circles'][-1] if kind == 'circle' else max(e['circles'], key=lambda c: c[2])
            if top is None or center[2] > top[2]:
                top = center
            title, heads = f"{NAMES[e['i']]} and {NAMES[e['j']]}", ('center', 'darts')
            rows = [(spot(c), str(c[2]), 'window' if c == center else 'plain') for c in e['circles']]
        if kind == 'done':
            center = top
            title, heads, rows = 'The best board', ('center', 'darts'), [(spot(top), str(top[2]), 'good')]
        if center:
            got = inside(darts, r, center)
            hue = {k: 'good' if k in got else 'bad' for k in range(len(darts))}
            if kind != 'done':
                hue[e['i']] = hue[e['j']] = 'active'
        cap, sub, hold = words(e, darts, r, note, seen)
        sc.frame([GridView(wall(darts, r, pad, hue, center), bridges=False, indices=False, cell=cell)],
                 cap, sub, hold, side=MapView(rows, title, headers=heads, empty=''), counters={'best': e['best']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert exactly(*case) == whole_spots(*case) == close_together(*case) == want
    assert exactly(*HARD_WHOLE) == 3 and whole_spots(*HARD_WHOLE) == 2
    assert exactly(*HARD_CLOSE) == 2 and close_together(*HARD_CLOSE) == 3
    return [
        (build(HARD_WHOLE, 'Hard example: darts = [[0,0],[0,3],[3,1]], r = 2. Answer: 3.', NOTES_WHOLE),
         "Try every whole-number point as the center. That passes both of LeetCode's examples, because their best centers happen to be at whole numbers. "
         "Here, every one of those points covers two darts at most, and you'd return 2. The board that covers all three has its center at about (1.3, 1.5)."),
        (build(HARD_CLOSE, 'Hard example: darts = [[0,0],[4,0],[2,3]], r = 2. Answer: 2.', NOTES_CLOSE),
         "Find the largest group in which no two darts are further apart than the board is wide. That passes both examples, too. Here, all three darts are close enough "
         "to each other, so you'd return 3. But A and B already use the full width, and C sticks out at the top. The answer is 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: 6 darts, r = 5')
    finish(sc, 1453, "Watch A and B: with both on the edge, there are only two places for the board. Above them, it covers five darts. Below them, only those two.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
