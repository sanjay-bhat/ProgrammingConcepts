#!/usr/bin/env python3
"""#391 Perfect Rectangle: the areas must fill the box, and only its four corners may be alone.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. On the left, the tiles lie on a floor
of 1 by 1 squares. On the right is the same picture with all the corners.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[1, 1, 3, 3], [3, 1, 4, 2], [3, 2, 4, 4], [1, 3, 2, 4], [2, 3, 3, 4]]          # LeetCode example 1
SAMPLES = [(MAIN, True),
           ([[1, 1, 2, 3], [1, 3, 2, 4], [3, 1, 4, 2], [3, 2, 4, 4]], False),
           ([[1, 1, 3, 3], [3, 1, 4, 2], [1, 3, 2, 4], [2, 2, 4, 4]], False)]

# Hard examples (interactive page only). The first attempts pass all three of LeetCode's examples.
# Notes are keyed by (tile, kind of step) or (tile, corner); they replace the second line and hold the frame.
# 1) Checking only the area: a hole and an overlap of the same size.
HARD_HOLE = [[0, 0, 2, 1], [2, 0, 3, 2], [1, 2, 3, 3], [0, 0, 1, 3]]
NOTES_HOLE = {
    (3, 'place'): "D covers a square that A has already. And the middle is still empty.",
    (3, (0, 0)): "This is a corner of the box, and it should be alone. The overlap has crossed it out.",
    'area': "The hole takes 1 away, and the overlap adds 1. Look only at the area, and you'd say true.",
    'corners': "(0,0) is missing, and there are others that shouldn't be here. The hole has left its corners, too.",
}
# 2) Checking only the corners: a spot with three layers.
HARD_LAYERS = [[0, 0, 2, 2], [1, 0, 3, 2], [1, 0, 2, 2], [0, 2, 3, 3]]
NOTES_LAYERS = {
    (1, 'place'): "A and B overlap in the middle. That should be the end of it, but let's go on.",
    (2, 'place'): "C lies on the same spot. Now there are three layers.",
    (2, (2, 2)): "All four corners of C meet another one. The third layer has wiped out every trace of the overlap.",
    'area': "In the set there are exactly the four corners of the box. Look only at the corners, and you'd say true.",
}


def only_area(tiles):
    """First attempt 1: is the sum of the areas as large as the box?"""
    xs, ys = [x for t in tiles for x in t[::2]], [y for t in tiles for y in t[1::2]]
    return sum((a - x) * (b - y) for x, y, a, b in tiles) == (max(xs) - min(xs)) * (max(ys) - min(ys))


def only_corners(tiles):
    """First attempt 2: are only the four corners of the box alone?"""
    alone = set()
    for x, y, a, b in tiles:
        alone ^= {(x, y), (x, b), (a, y), (a, b)}
    xs, ys = [x for t in tiles for x in t[::2]], [y for t in tiles for y in t[1::2]]
    return alone == {(x, y) for x in (min(xs), max(xs)) for y in (min(ys), max(ys))}


def by_painting(tiles):
    """The certain answer for the check: every square of the box is covered exactly once."""
    layers = floor(tiles)
    xs, ys = [x for x, _ in layers], [y for _, y in layers]
    return all(len(layers.get((x, y), '')) == 1 for x in range(min(xs), max(xs) + 1) for y in range(min(ys), max(ys) + 1))


def floor(tiles):
    """{square: the letters of the tiles on it}"""
    out = {}
    for k, (x, y, a, b) in enumerate(tiles):
        for i in range(x, a):
            for j in range(y, b):
                out[i, j] = out.get((i, j), '') + 'ABCDEFGH'[k]
    return out


def trace(tiles):
    events = []
    st = dict(tile=None, area=0, old=0, box=None, grown=False, corners=[], at=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, **{**st, 'corners': set(st['corners'])}, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def isRectangleCover(self, rectangles: list[list[int]]) -> bool:
            left, bottom, right, top = rectangles[0]
            area = 0
            corners = set()
            st['corners'] = corners                                          # display only
            rec('start')
            for x, y, a, b in rectangles:
                left, bottom = min(left, x), min(bottom, y)
                right, top = max(right, a), max(top, b)
                area += (a - x) * (b - y)
                box = (left, bottom, right, top)                             # display only
                st.update(tile=0 if st['tile'] is None else st['tile'] + 1, old=st['area'], area=area,
                          grown=box != st['box'], box=box, at=None)          # display only
                rec('place')
                for corner in ((x, y), (x, b), (a, y), (a, b)):
                    st['at'] = corner                                        # display only
                    if corner in corners:
                        corners.remove(corner)
                        rec('out')
                    else:
                        corners.add(corner)
                        rec('in')
            st['at'] = None                                                  # display only
            if area != (right - left) * (top - bottom):
                rec('area', answer=False)
                return False
            rec('area', answer=None)
            try:                                                             # so the step is tied to the return line
                return corners == {(left, bottom), (left, top), (right, bottom), (right, top)}
            finally:
                rec('corners', answer=corners == {(left, bottom), (left, top), (right, bottom), (right, top)})

    assert Solution().isRectangleCover(tiles) is by_painting(tiles) is events[-1]['answer']
    return events


def words(e, tiles, notes, seen):
    k, t = e['kind'], e['tile']
    note = notes.get((t, e['at'] or k)) or (notes.get(k) if k in ('area', 'corners') else None)
    hold = KEY if note else STEP
    if k == 'start':
        return (f"{('Three', 'Four', 'Five')[len(tiles) - 3]} tiles, glued to the floor. Do they fill one large rectangle, without a gap or an overlap?",
                "We check two things: the area, and which corners are alone.", KEY)
    if k == 'place':
        x, y, a, b = tiles[t]
        cap = f"Tile {'ABCDEFGH'[t]} is {a - x} wide and {b - y} tall. " + (f"The area is {e['old']} + {e['area'] - e['old']} = {e['area']}." if t else f"That's an area of {e['area']}.")
        l, bo, r, to = e['box']
        return cap, note or (f"The box around everything goes from ({l},{bo}) to ({r},{to})." if e['grown'] else ''), hold
    p = f"({e['at'][0]},{e['at'][1]})" if e['at'] else ''
    if k == 'in':
        return f"The corner {p} is alone so far. We put it into the set.", note or '', KEY if note else QUICK * 2
    if k == 'out':
        first = 'out' not in seen
        return (f"The corner {p} is in the set already. Two corners meet, so we take it out.",
                note or ("Inside a perfect picture, corners always come in pairs." if first else ''), KEY if note or first else STEP)
    l, bo, r, to = e['box']
    size = f"The box is {r - l} by {to - bo}, and that's {(r - l) * (to - bo)}."
    if k == 'area':
        if e['answer'] is False:
            return f"{size} But the areas add up to {e['area']}. The answer is false.", note or '', END
        return f"All tiles are down. {size} The areas add up to {e['area']} as well.", note or "That's not enough yet. A gap and an overlap could cancel each other out.", KEY
    if e['answer']:
        return ("Only the four corners of the box are left in the set. The answer is true.",
                note or "One look at each tile, and four corners each. That's O(n) time.", END)
    return f"There are {len(e['corners'])} corners in the set, and not the four of the box. The answer is false.", note or '', END


class Row(View):
    """The floor and the corners side by side."""

    def __init__(self, left, right):
        self.left, self.right = left, right

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        mid = x0 + (x1 - x0) * 0.44
        self.left.draw(p, (x0, y0 + 10, mid - 14, y1))
        self.right.draw(p, (mid + 14, y0, x1, y1))
        self.used = max(self.left.used, self.right.used)


COLORS = ['region1', 'region3', 'region4', 'region5', 'region6']


def picture(e, tiles):
    xs, ys = [x for t in tiles for x in t[::2]], [y for t in tiles for y in t[1::2]]
    l, r, bo, to = min(xs), max(xs), min(ys), max(ys)
    shown = tiles if e['kind'] == 'start' else tiles[:e['tile'] + 1]
    on = floor(shown) if e['kind'] != 'start' else {}
    rows, styles = [], {}
    for i, y in enumerate(range(to - 1, bo - 1, -1)):
        rows.append([])
        for c, x in enumerate(range(l, r)):
            s = on.get((x, y), '')
            rows[-1].append(s or None)
            styles[i, c] = 'muted' if not s else 'bad' if len(s) > 1 else COLORS['ABCDE'.index(s)]
    here = 'ABCDEFGH'[e['tile']] if e['kind'] == 'place' else None
    rings = [((i, c), ACTIVE) for i, line in enumerate(rows) for c, s in enumerate(line) if here and s and here in s]
    table = TableView(rows, row_labels=list(range(to - 1, bo - 1, -1)), col_labels=list(range(l, r)), styles=styles, rings=rings)
    name = lambda p: f'{p[0]},{p[1]}'
    nodes, edges, edge_styles = {}, [], {}
    for k, (x, y, a, b) in enumerate(shown):
        ring = [(x, y), (a, y), (a, b), (x, b)]
        for p, q in zip(ring, ring[1:] + ring[:1]):
            nodes[name(p)] = ((p[0] - l) / (r - l), (to - p[1]) / (to - bo))
            edges.append((name(p), name(q)))
            if k == e['tile'] and e['kind'] in ('place', 'in', 'out'):
                edge_styles[name(p), name(q)] = 'active'
    if e['kind'] == 'place':                               # its corners haven't been looked at yet
        fresh = {name(p) for p in ((x, y), (x, b), (a, y), (a, b))}
    else:
        fresh = set()
    alone = {name(p) for p in e['corners']}
    look = {n: 'good' if n in alone else 'plain' if n in fresh or e['kind'] == 'start' else 'muted' for n in nodes}
    rings = [(name(e['at']), ACTIVE)] if e['at'] else []
    return Row(table, GraphView(nodes, edges, styles=look, edge_styles=edge_styles, rings=rings, height=300))


def build(tiles, subtitle, notes=None):
    sc = Scene('#391 Perfect Rectangle: areas and corners', subtitle, side_width=220)
    seen = set()
    legend = [(style('good')[1], 'corner in the set'), (style('muted')[1], 'taken out'), (REJECT, 'overlap')]
    for e in trace(tiles):
        cap, sub, hold = words(e, tiles, notes or {}, seen)
        seen.add(e['kind'])
        rows = []
        if e['box']:
            l, bo, r, to = e['box']
            size, end = (r - l) * (to - bo), e['kind'] in ('area', 'corners')
            rows = [('area', str(e['area']), *(['good' if size == e['area'] else 'bad'] if end else [])), ('box', str(size)),
                    ('corners', str(len(e['corners'])), *(['good' if e['answer'] else 'bad'] if e['kind'] == 'corners' else []))]
        sc.frame(picture(e, tiles), cap, sub, hold, side=MapView(rows, 'So far', headers=('name', 'value'), empty='(no tile yet)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for tiles, want in SAMPLES:                             # the first attempts pass all the samples
        assert trace(tiles)[-1]['answer'] is only_area(tiles) is only_corners(tiles) is want
    assert trace(HARD_HOLE)[-1]['answer'] is False and only_area(HARD_HOLE) and not only_corners(HARD_HOLE)
    assert trace(HARD_LAYERS)[-1]['answer'] is False and only_corners(HARD_LAYERS) and not only_area(HARD_LAYERS)
    return [
        (build(HARD_HOLE, 'Hard example: a hole in the middle, and an overlap of the same size. Answer false.', NOTES_HOLE),
         "The hole and the overlap cancel each other out, so the area is exactly right. Check only the area, and you pass all "
         "three of LeetCode's examples, but here you'd say true. The answer is false."),
        (build(HARD_LAYERS, 'Hard example: three layers on the same spot. Answer false.', NOTES_LAYERS),
         "With three layers on one spot, the corners cancel out as if nothing had happened. Check only the corners, and you pass "
         "all three of LeetCode's examples, but here you'd say true. The answer is false."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'The boxes are the floor, one for each 1 by 1 square. The circles are the corners of the tiles.')
    finish(sc, 391, "Watch the corners: when two of them meet, both are gone. In the end, only the four of the outer box are left.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
