#!/usr/bin/env python3
"""#1401 Circle and Rectangle Overlapping: only the closest point matters.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The picture shows the points with whole coordinates. Each one
holds its squared distance to the center, so "closest" is something you can check by eye.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (1, 0, 0, 1, -1, 3, 1)                                    # LeetCode example 1
SAMPLES = [(MAIN, True), ((1, 1, 1, 1, -3, 2, -1), False), ((1, 0, 0, -1, 0, 0, 1), True)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# 1) Making the rectangle larger by the radius on all four sides.
HARD_CORNER = (3, 0, 0, 2, 3, 5, 4)
NOTES_CORNER = {
    'start': "The rectangle begins 2 to the right and 3 up. The radius is 3. Is that enough?",
    'dy': "Each direction alone is within 3. But we have to go right and up at the same time.",
    'compare': "The way to a corner is diagonal, and that's longer.",
    'done': "Make the rectangle larger by 3 on each side, and the center lies inside it. You'd say true.",
}
# 2) Checking a few special points: the corners, the center, and the four ends of the circle.
HARD_STRIP = (3, 0, 0, 1, -3, 2, 3)
NOTES_STRIP = {
    'start': "A thin, tall rectangle goes right through the circle. All its corners are outside, and it misses the right end of the circle too.",
    'near_y': "The closest point is in the middle of a side. It's not a corner, and it's not one of the circle's four ends.",
    'done': "Check only the corners, the center and the four ends of the circle, and you'd say false.",
}


def by_points(r, a, b, x1, y1, x2, y2):
    """The slow, certain answer: try every point with whole coordinates. The closest one is always among them."""
    return any((x - a) ** 2 + (y - b) ** 2 <= r * r for x in range(x1, x2 + 1) for y in range(y1, y2 + 1))


def larger_rectangle(r, a, b, x1, y1, x2, y2):
    return x1 - r <= a <= x2 + r and y1 - r <= b <= y2 + r


def special_points(r, a, b, x1, y1, x2, y2):
    ends = any(x1 <= a + p <= x2 and y1 <= b + q <= y2 for p, q in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r)))
    return ends or any((x - a) ** 2 + (y - b) ** 2 <= r * r for x in (x1, x2) for y in (y1, y2))


def trace(*case):
    events, known = [], {}

    def rec(kind, **kw):
        known.update(kw)
        events.append(dict(kind=kind, known=dict(known)))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def checkOverlap(self, radius: int, xCenter: int, yCenter: int,
                         x1: int, y1: int, x2: int, y2: int) -> bool:
            rec('start')
            near_x = max(x1, min(xCenter, x2))
            rec('near_x', near_x=near_x)
            near_y = max(y1, min(yCenter, y2))
            rec('near_y', near_y=near_y)

            dx = xCenter - near_x
            rec('dx', dx=dx)
            dy = yCenter - near_y
            rec('dy', dy=dy)
            try:                                                 # so the step is tied to the return line
                return dx * dx + dy * dy <= radius * radius
            finally:
                rec('compare', dist=dx * dx + dy * dy, square=radius * radius)
                rec('done')

    assert Solution().checkOverlap(*case) == by_points(*case)
    return events


say = lambda v: f'minus {-v}' if v < 0 else str(v)


def words(e, case, note):
    k, w = e['kind'], e['known']
    r, a, b, x1, y1, x2, y2 = case
    if k == 'start':
        return "Do the circle and the rectangle share a point? Touching counts.", note or "Only one point matters: the one in the rectangle that's closest to the center.", KEY
    if k in ('near_x', 'near_y'):
        c, lo, hi, axis, less, more = (a, x1, x2, 'x', 'left of', 'right of') if k == 'near_x' else (b, y1, y2, 'y', 'below', 'above')
        got = w[k]
        head = (f"The center's {axis} is {say(c)}. That's {less} the rectangle, so take its nearer edge: {say(got)}." if c < lo else
                f"The center's {axis} is {say(c)}. That's {more} the rectangle, so take its nearer edge: {say(got)}." if c > hi else
                f"The center's {axis} is {say(c)}, and the rectangle covers that. So we don't have to move: {say(got)}.")
        sub = f"Whatever the y is, no point of the rectangle gets closer in x." if k == 'near_x' else f"So the closest point is at {say(w['near_x'])}, {say(w['near_y'])}. No other point of the rectangle has a smaller number."
        return head, note or sub, KEY if k == 'near_y' or note else 2.4
    if k in ('dx', 'dy'):
        d, way = abs(w[k]), 'left or right' if k == 'dx' else 'up or down'
        return f"How far do we have to go {way}? {'Not at all' if d == 0 else d}.", note, KEY if note else 1.6
    if k == 'compare':
        dx, dy = abs(w['dx']), abs(w['dy'])
        return (f"{dx} squared plus {dy} squared is {w['dist']}. The radius squared is {w['square']}.",
                note or "Compare the squares, and we don't need a root.", KEY)
    ok = w['dist'] <= w['square']
    return (f"{w['dist']} is {'more than' if not ok else 'equal to' if w['dist'] == w['square'] else 'less than'} {w['square']}, so the answer is {str(ok).lower()}.",
            note or ("The circle just touches the rectangle at its closest point." if w['dist'] == w['square'] else ''), END)


def build(case, subtitle, notes=None):
    r, a, b, x1, y1, x2, y2 = case
    sc = Scene('#1401 Circle and Rectangle: only the closest point matters', subtitle, side_width=230)
    legend = [(style('gold')[1], 'in the circle'), (style('window')[1], 'in the rectangle'), (style('good')[1], 'in both'), (ACTIVE, 'closest so far')]
    xs, ys = range(min(a - r, x1), max(a + r, x2) + 1), range(max(b + r, y2), min(b - r, y1) - 1, -1)
    inc = lambda x, y: (x - a) ** 2 + (y - b) ** 2 <= r * r
    inr = lambda x, y: x1 <= x <= x2 and y1 <= y <= y2
    vals = [[(x - a) ** 2 + (y - b) ** 2 for x in xs] for y in ys]
    base = {(i, j): 'good' if inc(x, y) and inr(x, y) else 'gold' if inc(x, y) else 'window' if inr(x, y) else 'muted' for i, y in enumerate(ys) for j, x in enumerate(xs)}
    for e in trace(*case):
        k, w = e['kind'], e['known']
        marks, rings = dict(base), [((list(ys).index(b), list(xs).index(a)), CURSOR)]
        if k == 'near_x':
            marks.update({(i, list(xs).index(w['near_x'])): 'active' for i, y in enumerate(ys) if y1 <= y <= y2})
        elif 'near_y' in w:
            at = (list(ys).index(w['near_y']), list(xs).index(w['near_x']))
            rings.append((at, ACTIVE if k != 'done' else style('good')[1] if w['dist'] <= w['square'] else REJECT))
            if k == 'near_y':
                marks[at] = 'active'
        cap, sub, hold = words(e, case, (notes or {}).get(k, ''))
        rows = [('near_x', w.get('near_x')), ('near_y', w.get('near_y')), ('dx', w.get('dx')), ('dy', w.get('dy')), ('distance²', w.get('dist')), ('radius²', w.get('square'))]
        rows = rows[4:] if 'dist' in w else rows[2:4] if 'dx' in w else rows[:2]          # only what this step is about
        new = {'compare': ('distance²', 'radius²')}.get(k, (k,))
        sc.frame([DPTableView(vals, row_labels=[f'y={y}' for y in ys], col_labels=list(xs), styles=marks, rings=rings, max_cell=56, gap=5)],
                 cap, sub, hold, side=MapView([(n, v, 'active' if n in new else None) for n, v in rows if v is not None], 'Known', ('name', 'value')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert larger_rectangle(*case) == special_points(*case) == want
    assert by_points(*HARD_CORNER) is False and larger_rectangle(*HARD_CORNER) is True
    assert by_points(*HARD_STRIP) is True and special_points(*HARD_STRIP) is False
    return [
        (build(HARD_CORNER, 'Hard example: radius 3, center (0,0), rectangle from (2,3) to (5,4). Answer: false.', NOTES_CORNER),
         "Make the rectangle larger by the radius on each side, and check if the center is inside. That passes all three of LeetCode's examples. Here, it says true. "
         "But the corner is 2 to the right and 3 up, and that's further away than 3."),
        (build(HARD_STRIP, 'Hard example: radius 3, center (0,0), rectangle from (1,-3) to (2,3). Answer: true.', NOTES_STRIP),
         "Check a few special points: the four corners, the center, and the four ends of the circle. That passes LeetCode's examples too. Here, none of them helps, "
         "although the rectangle goes right through the circle."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: radius 1, center (0,0), rectangle from (1,-1) to (3,1). Each point shows its squared distance to the center.')
    finish(sc, 1401, "Watch how x and y are settled one after the other. Together, they give the one point of the rectangle that's closest to the center.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
