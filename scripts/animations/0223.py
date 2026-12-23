#!/usr/bin/env python3
"""#223 Rectangle Area: add both areas, then take the shared part off once.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The picture is made of 1 by 1
squares, so every area can be checked by counting.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLE = (-3, 0, 3, 4, 0, -1, 9, 2)                   # LeetCode example 1: 45
SAMPLES = [(SAMPLE, 45), ((-2, -2, 2, 2, -2, -2, 2, 2), 16)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by step; they replace the second caption line and hold the frame.
# 1) Leaving out the max(0, ...).
HARD_APART = (0, 0, 3, 2, 5, 4, 8, 6)
NOTES_APART = {
    'x': "Minus 2 isn't a width. It's the size of the gap between them, so it has to become 0.",
    'y': "Another gap of 2. On its own a negative would look wrong. Two of them hide each other.",
    'shared': "Without the zeros you'd have minus 2 times minus 2, which is a healthy-looking 4.",
    'done': "Skip the max with 0, and you'd take away 4 squares that were never shared. You'd answer 8.",
}
# 2) Deciding whether they overlap by looking for a corner of one inside the other.
HARD_CROSS = (-3, -1, 3, 1, -1, -3, 1, 3)
NOTES_CROSS = {
    'start': "Look at the corners. No corner of either rectangle is inside the other one.",
    'both': "They clearly share the middle, and yet a test that only looks at corners says they don't touch.",
    'x': "The code never asks whether they overlap. It measures, and the measurement answers the question.",
    'done': "Test the corners first, and you'd skip the overlap and answer 24.",
}


def no_clamp(ax1, ay1, ax2, ay2, bx1, by1, bx2, by2):
    """First attempt 1: the overlap without max(0, ...)."""
    shared = (min(ax2, bx2) - max(ax1, bx1)) * (min(ay2, by2) - max(ay1, by1))
    return (ax2 - ax1) * (ay2 - ay1) + (bx2 - bx1) * (by2 - by1) - shared


def corner_test(ax1, ay1, ax2, ay2, bx1, by1, bx2, by2):
    """First attempt 2: subtract an overlap only if a corner of one is inside the other."""
    def inside(x, y, x1, y1, x2, y2):
        return x1 <= x <= x2 and y1 <= y <= y2
    touch = (any(inside(x, y, ax1, ay1, ax2, ay2) for x in (bx1, bx2) for y in (by1, by2))
             or any(inside(x, y, bx1, by1, bx2, by2) for x in (ax1, ax2) for y in (ay1, ay2)))
    total = (ax2 - ax1) * (ay2 - ay1) + (bx2 - bx1) * (by2 - by1)
    if not touch:
        return total
    w = min(ax2, bx2) - max(ax1, bx1)
    h = min(ay2, by2) - max(ay1, by1)
    return total - max(0, w) * max(0, h)


def trace(box):
    events, known = [], {}

    def rec(kind, **kw):
        known.update(kw)
        events.append(dict(kind=kind, **known))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def computeArea(self, ax1, ay1, ax2, ay2, bx1, by1, bx2, by2) -> int:
            rec('start')
            area1 = (ax2 - ax1) * (ay2 - ay1)
            rec('a', area1=area1)
            area2 = (bx2 - bx1) * (by2 - by1)
            rec('b', area2=area2)
            rec('both')
            overlap_x = max(0, min(ax2, bx2) - max(ax1, bx1))
            rec('xright', xr=min(ax2, bx2))
            rec('xleft', xl=max(ax1, bx1))
            rec('x', ox=overlap_x)
            overlap_y = max(0, min(ay2, by2) - max(ay1, by1))
            rec('yends', yt=min(ay2, by2), yb=max(ay1, by1))
            rec('y', oy=overlap_y)
            try:
                return area1 + area2 - overlap_x * overlap_y
            finally:
                rec('shared', shared=overlap_x * overlap_y)
                rec('done', answer=area1 + area2 - overlap_x * overlap_y)

    got = Solution().computeArea(*box)
    covered = {(x, y) for x1, y1, x2, y2 in (box[:4], box[4:]) for x in range(x1, x2) for y in range(y1, y2)}
    assert got == len(covered) == events[-1]['answer']
    return events


class Row(View):
    """Two views side by side."""

    def __init__(self, left, right, split=0.5):
        self.left, self.right, self.split = left, right, split

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        mid = x0 + (x1 - x0) * self.split
        self.left.draw(p, (x0, y0, mid - 12, y1))
        self.right.draw(p, (mid + 12, y0, x1, y1))
        self.used = max(self.left.used, self.right.used)


class Short(View):
    """Keeps a table out of the space needed by what's drawn below it."""

    def __init__(self, view, height):
        self.view, self.height = view, height

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        self.view.draw(p, (x0, y0, x1, min(y1, y0 + self.height)))
        self.used = self.view.used


def words(e, box, notes):
    ax1, ay1, ax2, ay2, bx1, by1, bx2, by2 = box
    k = e['kind']
    note, own = (notes or {}).get(k), notes is None
    key = KEY if note else STEP
    if k == 'start':
        return ("Two rectangles, given by their bottom-left and top-right corners. How much ground do they cover?",
                note or "Each square here is 1 by 1, so an area is just a number of squares.", key)
    if k == 'a':
        return (f"A is {ax2 - ax1} wide and {ay2 - ay1} tall. That's {e['area1']} squares.", '', STEP)
    if k == 'b':
        return (f"B is {bx2 - bx1} wide and {by2 - by1} tall. That's {e['area2']} squares.", '', STEP)
    if k == 'both':
        return (f"Add them: {e['area1']} + {e['area2']} = {e['area1'] + e['area2']}. But any square that's in both was counted twice.",
                note or "So find the size of the shared part, and take it off once.", KEY)
    if k == 'xright':
        return (f"Going right, A ends at {ax2} and B ends at {bx2}. The shared part has to stop at the first one: {e['xr']}.", '', STEP)
    if k == 'xleft':
        return (f"A starts at {ax1} and B starts at {bx1}. The shared part can't start before the later one: {e['xl']}.", '', STEP)
    if k == 'x':
        w = e['xr'] - e['xl']
        cap = f"From {e['xl']} to {e['xr']}: the shared part is {w} wide." if w > 0 else f"{e['xr']} minus {e['xl']} is {w}. They don't meet, so the width is 0."
        return cap, note or "The smaller right edge, minus the bigger left edge.", KEY if note or own else STEP
    if k == 'yends':
        return (f"The same going up. The lower top edge is {e['yt']}, and the higher bottom edge is {e['yb']}.", '', STEP)
    if k == 'y':
        h = e['yt'] - e['yb']
        cap = f"From {e['yb']} to {e['yt']}: the shared part is {h} tall." if h > 0 else f"{e['yt']} minus {e['yb']} is {h}. They don't meet here either, so the height is 0."
        return cap, note or '', key
    if k == 'shared':
        return (f"The shared part is {e['ox']} by {e['oy']}. That's {e['shared']} squares.",
                note or "Those are the ones that were counted twice.", key)
    return (f"{e['area1']} + {e['area2']} - {e['shared']} = {e['answer']}.",
            note or "A handful of sums, however big the rectangles are: O(1) time and memory.", END)


def build(box, subtitle, notes=None):
    ax1, ay1, ax2, ay2, bx1, by1, bx2, by2 = box
    sc = Scene('#223 Rectangle Area: add both, take the shared part off once', subtitle, side_width=250)
    A, B, C = 'region1', 'region3', 'region2'
    legend = [(style(A)[1], 'rectangle A'), (style(B)[1], 'rectangle B'), (style(C)[1], 'in both')]
    xs = range(min(ax1, bx1), max(ax2, bx2))
    ys = range(max(ay2, by2) - 1, min(ay1, by1) - 1, -1)
    for e in trace(box):
        k = e['kind']
        table, styles = [], {}
        for r, y in enumerate(ys):
            table.append([])
            for c, x in enumerate(xs):
                a, b = ax1 <= x < ax2 and ay1 <= y < ay2, bx1 <= x < bx2 and by1 <= y < by2
                table[-1].append('AB' if a and b else 'A' if a else 'B' if b else None)
                styles[(r, c)] = C if a and b else A if a else B if b else 'muted'
                if (k == 'a' and not a) or (k == 'b' and not b):
                    styles[(r, c)] = 'muted'
                    table[-1][-1] = None
                elif k in ('a', 'b'):
                    styles[(r, c)] = A if k == 'a' else B
                    table[-1][-1] = k.upper()
        mark = {'xright': e.get('xr'), 'xleft': e.get('xl')}.get(k)
        across = IntervalView([(ax1, ax2, 'A', A), (bx1, bx2, 'B', B)], title='left to right', marker=mark)
        up = IntervalView([(ay1, ay2, 'A', A), (by1, by2, 'B', B)], title='bottom to top')
        rows = []
        for name, key, on in (('area1', 'area1', 'a'), ('area2', 'area2', 'b'), ('overlap_x', 'ox', 'x'),
                              ('overlap_y', 'oy', 'y'), ('shared', 'shared', 'shared'), ('answer', 'answer', 'done')):
            if key in e:
                rows.append((name, str(e[key]), 'good') if k == on else (name, str(e[key])))
        cap, sub, hold = words(e, box, notes)
        sc.frame([Short(TableView(table, row_labels=list(ys), col_labels=list(xs), styles=styles), 226), Row(across, up)],
                 cap, sub, hold, side=MapView(rows, 'Worked out so far', headers=('name', 'value'), empty='(nothing yet)'),
                 legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for box, want in SAMPLES:                                  # both first attempts pass both samples
        assert no_clamp(*box) == corner_test(*box) == trace(box)[-1]['answer'] == want
    assert trace(HARD_APART)[-1]['answer'] == 12 and no_clamp(*HARD_APART) == 8
    assert trace(HARD_CROSS)[-1]['answer'] == 20 and corner_test(*HARD_CROSS) == 24
    return [
        (build(HARD_APART, 'Hard example: two rectangles that are apart in both directions. Answer 12.', NOTES_APART),
         "They don't touch, and both gaps are negative overlaps. Leave out the max with 0 and both samples pass, but here two "
         "minuses make a plus and you'd say 8. The answer is 12."),
        (build(HARD_CROSS, 'Hard example: a flat one and a tall one that cross in the middle. Answer 20.', NOTES_CROSS),
         "They cross like a plus sign, so no corner is inside the other. Check the corners first and both samples pass, but here "
         "you'd say 24. The answer is 20."),
    ]


def main():
    args = cli()
    sc = build(SAMPLE, 'A goes from (-3,0) to (3,4), and B from (0,-1) to (9,2). Each label is the left or bottom edge of its square.')
    finish(sc, 223, "Watch the shared part being measured: it stops at the first right edge and starts at the last left edge, and those squares are taken off once.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
