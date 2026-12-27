#!/usr/bin/env python3
"""#478 Generate Random Point in a Circle: a random direction, and a square root for the distance.

The trace comes from running the notebook's Python class with a recorder added; the
algorithm lines are unchanged. The random numbers are seeded, so every run gives the same
animation. The circle is drawn on a board of 8 x 8 squares, so that the points in each
square can be counted at the end.
"""
import math
import os
import random
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SIDE = 8                                              # the circle fills a board of SIDE x SIDE squares
DRAWS = 20000                                         # so many points at the end, to compare the odds

# (radius, x of the center, y of the center, calls, seed). The circle is the one from LeetCode's example.
MAIN = (1.0, 0.0, 0.0, 3, 425)

# Hard examples (interactive page only). Notes are keyed by (call, kind of step).
HARD_ROOT = (2.0, 3.0, -1.0, 2, 32)
NOTES_ROOT = {
    (1, 'distance'): "You might leave out the root and take any distance. The point would still be inside the circle, so nothing would look wrong.",
}
HARD_STRIP = (10.0, -5.0, 5.0, 2, 31)
NOTES_STRIP = {
    (1, 'angle'): "You might pick x first instead, and then a y that fits into the circle. That always gives a point inside, too.",
}


class Reference:
    """The notebook's class."""
    def __init__(self, radius, x_center, y_center):
        self.radius, self.x_center, self.y_center = radius, x_center, y_center

    def randPoint(self):
        angle = random.random() * 2 * math.pi
        distance = self.radius * math.sqrt(random.random())
        return [self.x_center + distance * math.cos(angle), self.y_center + distance * math.sin(angle)]


class NoRoot(Reference):
    """First attempt 1: any distance from 0 to the radius."""
    def randPoint(self):
        angle = random.random() * 2 * math.pi
        distance = self.radius * random.random()
        return [self.x_center + distance * math.cos(angle), self.y_center + distance * math.sin(angle)]


class Strips(Reference):
    """First attempt 2: any x from left to right, then any y inside the circle at that x."""
    def randPoint(self):
        x = self.radius * (2 * random.random() - 1)
        half = math.sqrt(self.radius ** 2 - x * x)
        return [self.x_center + x, self.y_center + half * (2 * random.random() - 1)]


def square(point, circle):
    """(row, column) of a point on the board. Row 0 is at the top, where y is largest."""
    r, x, y = circle
    at = lambda v: min(SIDE - 1, max(0, int((v / r + 1) / 2 * SIDE)))
    return at(y - point[1]), at(point[0] - x)


def kind_of(row, col):
    """Does this square lie inside the circle ('in'), on its edge ('edge') or outside ('out')?"""
    near = [min(abs(v), abs(v + 1)) for v in (row - SIDE / 2, col - SIDE / 2)]
    far = [max(abs(v), abs(v + 1)) for v in (row - SIDE / 2, col - SIDE / 2)]
    return 'in' if math.hypot(*far) <= SIDE / 2 else 'edge' if math.hypot(*near) < SIDE / 2 else 'out'


def many(cls, circle, seed=1):
    """DRAWS points: how many there are in each square, and how many are within half the radius."""
    random.seed(seed)
    obj, r = cls(*circle), circle[0]
    points = [obj.randPoint() for _ in range(DRAWS)]
    assert all(math.dist(p, circle[1:]) <= r * (1 + 1e-9) for p in points)
    count = {}
    for p in points:
        count[square(p, circle)] = count.get(square(p, circle), 0) + 1
    return count, sum(math.dist(p, circle[1:]) < r / 2 for p in points)


def trace(circle, calls, seed):
    events, out = [], []
    st = {'call': 0}

    def rec(kind, **kw):
        events.append(dict(kind=kind, out=out[:], **st, **kw))

    # ---- the notebook's class, with rec() calls added ----
    class Solution:

        def __init__(self, radius: float, x_center: float, y_center: float):
            self.radius = radius
            self.x_center = x_center
            self.y_center = y_center

        def randPoint(self) -> list[float]:
            angle = random.random() * 2 * math.pi
            rec('angle', angle=angle)
            distance = self.radius * math.sqrt(random.random())
            rec('distance', angle=angle, distance=distance)
            try:                                                                     # so the step can show the answer on its way out
                return [self.x_center + distance * math.cos(angle), self.y_center + distance * math.sin(angle)]
            finally:
                out.append([self.x_center + distance * math.cos(angle), self.y_center + distance * math.sin(angle)])
                rec('point', angle=angle, distance=distance)

    random.seed(seed)
    obj, answers = Solution(*circle), []
    for st['call'] in range(1, calls + 1):
        answers.append(obj.randPoint())
    random.seed(seed)
    check = Reference(*circle)
    assert answers == out == [check.randPoint() for _ in range(calls)]
    return events


def num(v):
    return f'{v:.2f}'


def toward(angle):
    names = ['to the right', 'up to the right', 'up', 'up to the left', 'to the left', 'down to the left', 'down', 'down to the right']
    return names[round(angle / (math.pi / 4)) % 8]


def words(e, circle, notes, seen):
    kind, r = e['kind'], circle[0]
    note, first = notes.get((e['call'], kind), ''), kind not in seen
    seen.add(kind)
    if kind == 'angle':
        return f"Call {e['call']}: we pick a direction, {math.degrees(e['angle']):.0f} degrees. That points {toward(e['angle'])}.", \
            note or ("No direction is special, so any angle will do." if first else ''), KEY if first else STEP
    share = (e['distance'] / r) ** 2
    if kind == 'distance':
        times = '' if r == 1 else f"{r:g} times "
        return f"We pick a share of the area, {num(share)}. The distance is {times}its root, {num(e['distance'])}.", \
            note or (f"About {share * 100:.0f} percent of the circle lies closer to the center than that." if first else ''), KEY if first or note else STEP
    x, y = e['out'][-1]
    return f"With the center added, that's the point ({num(x)}, {num(y)}).", note, STEP


def board(circle, looks=None, labels=None, rings=()):
    looks, labels = looks or {}, labels or {}
    base = {'in': 'plain', 'edge': 'plain', 'out': 'muted'}
    cells = [[{'style': looks.get((r, c), base[kind_of(r, c)]), 'label': str(labels.get((r, c), ''))} for c in range(SIDE)] for r in range(SIDE)]
    return GridView(cells, outlines=rings, bridges=False, indices=False)


def share_of(row, col, fine=60):
    """Which part of the circle's area lies in this square, worked out on a fine grid."""
    at = [(k + 0.5) / fine for k in range(fine)]
    hits = sum(math.hypot(row + a - SIDE / 2, col + b - SIDE / 2) <= SIDE / 2 for a in at for b in at)
    return hits / fine ** 2 / (math.pi * (SIDE / 2) ** 2)


FAIR = {(r, c): share_of(r, c) for r in range(SIDE) for c in range(SIDE)}


def heat(count):
    """For each square: how many points it got, in percent of its fair share."""
    got = {at: round(100 * count.get(at, 0) / (DRAWS * f)) for at, f in FAIR.items() if f > 0.001}
    return {at: 'good' if 75 <= v <= 125 else 'bad' if v > 125 else 'gold' for at, v in got.items()}, got


def build(case, subtitle, notes=None, rival=None):
    *circle, calls, seed = case
    sc = Scene('#478 Random Point in a Circle: direction and distance', subtitle, side_width=290, height=690)
    notes, seen, r = notes or {}, set(), circle[0]
    legend = [(ACTIVE, 'this step'), (style('window')[1], 'this direction'), (style('good')[1], 'points so far'), (style('muted')[1], 'outside')]
    middle = f'({circle[1]:g}, {circle[2]:g})'

    for e in trace(circle, calls, seed):
        cap, sub, hold = words(e, circle, notes, seen)
        looks, kind = {}, e['kind']
        for p in e['out']:
            looks[square(p, circle)] = 'good'
        end = r if kind == 'angle' else e['distance']
        if kind != 'point':
            for k in range(101):
                d = end * k / 100 * 0.999
                at = square((circle[1] + d * math.cos(e['angle']), circle[2] + d * math.sin(e['angle'])), circle)
                looks[at] = 'window' if looks.get(at) != 'good' else 'good'
        rows = [('radius', f'{r:g}'), ('center', middle), ('direction', f"{math.degrees(e['angle']):.0f}°", 'active' if kind == 'angle' else None)]
        if kind != 'angle':
            rows.append(('distance', num(e['distance']), 'active' if kind == 'distance' else None))
            looks[square((circle[1] + e['distance'] * math.cos(e['angle']), circle[2] + e['distance'] * math.sin(e['angle'])), circle)] = 'active' if kind == 'distance' else 'good'
        rows += [(f'point {i}', f'{num(p[0])}, {num(p[1])}', 'good') for i, p in enumerate(e['out'], 1)]
        sc.frame([board(circle, looks)], cap, sub, hold, side=MapView(rows, 'randPoint()', headers=('', '')), legend=legend)

    count, inner = many(Reference, circle)
    looks, got = heat(count)
    assert set(looks.values()) == {'good'}
    legend = [(style('good')[1], 'about its fair share'), (style('bad')[1], 'too many'), (style('gold')[1], 'too few')]
    side = lambda n, st: MapView([('points', f'{DRAWS:,}'), ('fair share', '100'), ('half radius', f'{n:,}', st)], 'All points', headers=('', ''))
    sc.frame([board(circle, looks, got)], f"We call it {DRAWS:,} times and count. Every square gets about its fair share, and that's the 100.",
             "The share is the part of the circle that lies in the square." if rival else
             "The share is the part of the circle in that square. One point takes O(1) time, and nothing is stored.",
             KEY if rival else END, side=side(inner, 'good'), legend=legend[:1])
    if rival:
        cls, cap, sub = rival
        count, inner = many(cls, circle)
        looks, got = heat(count)
        assert max(got.values()) > 180 and min(got.values()) < 75
        sc.frame([board(circle, looks, got)], cap(got, inner), sub, END, side=side(inner, 'bad' if inner > DRAWS * 0.3 else None), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    # Every version gives points inside the circle. The odds tell them apart: a quarter of the points belongs into the inner half.
    for cls, share in ((Reference, 1 / 4), (NoRoot, 1 / 2)):
        assert abs(many(cls, HARD_ROOT[:3])[1] - DRAWS * share) < 300
    ends = lambda cls: sum(v for (r, c), v in many(cls, HARD_STRIP[:3])[0].items() if c in (0, SIDE - 1))
    assert abs(ends(Strips) - DRAWS / 4) < 300 and ends(Reference) < DRAWS / 4 - 1200                  # two of eight columns, whatever their height
    return [
        (build(HARD_ROOT, 'Hard example: radius 2, center (3, -1). Why the distance needs a root.', NOTES_ROOT,
               (NoRoot, lambda got, inner: f"Without the root, {inner:,} of {DRAWS:,} points are in the inner half. It should be about {DRAWS // 4:,}.",
                "Half the radius is only a quarter of the area. So the middle is far too crowded, and the outer squares get too little.")),
         "Any distance from 0 to the radius also gives points inside the circle, so a few calls look fine. "
         "But half of them land in the inner circle, which has only a quarter of the area. The last step counts it."),
        (build(HARD_STRIP, 'Hard example: radius 10, center (-5, 5). Why you can\'t pick x first.', NOTES_STRIP,
               (Strips, lambda got, inner: f"With x first and then y, the points pile up on the left and on the right, up to {max(got.values())} instead of 100.",
                "Each column gets the same number of points, but the outer columns have much less room.")),
         "Picking x first and then a y that fits always gives a point inside the circle. But the circle is low at its left and right edge, "
         "so the points are packed there. The last step counts it."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'Radius 1, center (0, 0), three calls. The board is only there so that we can count the points at the end.')
    finish(sc, 478, "Watch the distance: it's the root of a random share, because there's more room farther out. At the end, every square has its fair share of the points.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
