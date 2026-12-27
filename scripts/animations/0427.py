#!/usr/bin/env python3
"""#427 Construct Quad Tree: four equal leaves are glued into one, everything else gets a parent.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

EX1 = [[0, 1], [1, 0]]
EX2 = [[1, 1, 1, 1, 0, 0, 0, 0]] * 2 + [[1] * 8] * 2 + [[1, 1, 1, 1, 0, 0, 0, 0]] * 4

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (row, column, size) of the area, or by the kind of step, and hold the frame.
# 1) Merge four parts as soon as their values are the same.
HARD_VALUES = [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]]
NOTES_VALUES = {
    'start': "Mostly 0s, and only two 1s. They must not get lost.",
    (2, 2, 2): "A mixed node needs some value too. The solution stores a 0, but it means nothing.",
    (0, 0, 4): "All four parts have the value 0. But one of them isn't a leaf, so they can't be glued.",
    'done': "Compare only the values, and you'd glue all four together. The answer would be one leaf with a 0, and the 1s are gone.",
}
# 2) Look at the four corners of an area to see whether it has only one value.
HARD_CORNERS = [[1] * 8, [1] * 8, [1, 1, 1, 1, 0, 0, 1, 1], [1, 1, 1, 1, 0, 0, 1, 1]] + [[1] * 8] * 4
NOTES_CORNERS = {
    'start': "All four corners of the grid are 1. But there's a hole with 0s inside.",
    (2, 4, 2): "Here's the hole.",
    (0, 4, 4): "Three of the parts are 1, and the one with the hole is 0. So this quarter is mixed.",
    (0, 0, 8): "The corners say nothing about the inside. The four finished parts do.",
    'done': "Look only at the corners, and the whole grid would be one leaf with a 1. Nobody would see the hole.",
}


class Node:
    def __init__(self, val, isLeaf, topLeft, topRight, bottomLeft, bottomRight):
        self.val, self.isLeaf = val, isLeaf
        self.topLeft, self.topRight, self.bottomLeft, self.bottomRight = topLeft, topRight, bottomLeft, bottomRight


def children(node):
    return [node.topLeft, node.topRight, node.bottomLeft, node.bottomRight]


def shape(node):
    """The tree as nested lists; a leaf is its value."""
    return int(node.val) if node.isLeaf else [shape(x) for x in children(node)]


def quarters(row, col, size):
    h = size // 2
    return [(row, col, h), (row, col + h, h), (row + h, col, h), (row + h, col + h, h)]


def cut(grid, uniform, area=None):
    """From the top: is this area uniform? If not, cut it into four."""
    row, col, size = area = area or (0, 0, len(grid))
    if uniform(grid, *area):
        return grid[row][col]
    return [cut(grid, uniform, q) for q in quarters(*area)]


def every_cell(grid, row, col, size):
    return len({x for r in grid[row:row + size] for x in r[col:col + size]}) == 1


def corners(grid, row, col, size):
    """First attempt 2: only the four corners."""
    e = size - 1
    return len({grid[row][col], grid[row][col + e], grid[row + e][col], grid[row + e][col + e]}) == 1


def values_only(grid, area=None):
    """First attempt 1: glue four parts when their values are the same, leaf or not. (value, shape)"""
    area = area or (0, 0, len(grid))
    if area[2] == 1:
        return grid[area[0]][area[1]], grid[area[0]][area[1]]
    parts = [values_only(grid, q) for q in quarters(*area)]
    if len({v for v, _ in parts}) == 1:
        return parts[0]
    return 0, [s for _, s in parts]


def trace(grid):
    events = []
    made = {(r, c, 1): grid[r][c] for r in range(len(grid)) for c in range(len(grid))}     # display only: area -> value, or 'mix'

    def rec(kind, **kw):
        events.append(dict(kind=kind, made=dict(made), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def construct(self, grid):
            def build(row, col, size):
                if size == 1:
                    return Node(grid[row][col] == 1, True, None, None, None, None)

                half = size // 2
                parts = [build(row, col, half),
                         build(row, col + half, half),
                         build(row + half, col, half),
                         build(row + half, col + half, half)]

                old = [made[q] for q in quarters(row, col, size)]            # display only
                if all(part.isLeaf and part.val == parts[0].val for part in parts):
                    for q in quarters(row, col, size):                       # display only
                        del made[q]                                          # display only
                    made[row, col, size] = int(parts[0].val)                 # display only
                    try:                                                     # so the step is tied to the return line
                        return parts[0]
                    finally:
                        rec('glue', area=(row, col, size), parts=old)
                made[row, col, size] = 'mix'                                 # display only
                try:                                                         # so the step is tied to the return line
                    return Node(False, False, *parts)
                finally:
                    rec('parent', area=(row, col, size), parts=old)

            rec('start')
            return build(0, 0, len(grid))

    root = Solution().construct(grid)
    rec('done')
    events[-1]['shape'] = shape(root)
    assert shape(root) == cut(grid, every_cell)
    return events


def place(area, n):
    """'rows 0-1, columns 2-3', or the name of a quarter"""
    r, c, s = area
    if s == n:
        return 'the whole grid'
    if s * 2 == n:
        return f"the {'bottom' if r else 'top'} {'right' if c else 'left'} quarter"
    return f"rows {r} and {r + 1}, columns {c} and {c + 1}" if s == 2 else f"rows {r} to {r + s - 1}, columns {c} to {c + s - 1}"


def words(e, n, notes, seen):
    k = e['kind']
    note = notes.get(e['area'] if 'area' in e else k, '')
    if k == 'start':
        return f"{n} × {n} cells. At the start, each one is a small leaf.", note or "Now glue four neighbours together wherever we can, and then do the same with the larger pieces.", KEY
    if k == 'done':
        return f"The tree is finished. It has {len(e['made'])} nodes, {sum(v != 'mix' for v in e['made'].values())} of them leaves.", note or f"That's enough to describe all {n * n} cells.", END
    where, s = place(e['area'], n), e['area'][2]
    where = where[0].upper() + where[1:]
    fresh = (k, s > 2) not in seen
    seen.add((k, s > 2))
    hold = KEY if note or fresh or s > 2 else QUICK * 2
    if k == 'glue':
        v = e['parts'][0]
        return f"{where}: four leaves with a {v}. Glue them into one.", note or (("One leaf can stand for all four." if s == 2 else "They're larger now, but it's still just four comparisons.") if fresh else ''), hold
    if 'mix' in e['parts']:
        return f"{where}: not all four parts are leaves. So they get a parent.", note or "If one part is mixed, the whole area is mixed, too.", hold
    return f"{where}: four leaves, but {' and '.join(sorted({str(v) for v in e['parts']}))} are different. So they get a parent.", note or ("The parent isn't a leaf. It only holds the four parts together." if fresh else ''), hold


def layout(made, n):
    """Spot for every node of the finished tree: leaves from left to right, one row per size."""
    pos, count = {}, [0]
    deep = [0]

    def walk(area, d):
        deep[0] = max(deep[0], d)
        if made[area] == 'mix':
            xs = [walk(q, d + 1) for q in quarters(*area)]
            x = (xs[0] + xs[-1]) / 2
        else:
            x = count[0]
            count[0] += 1
        pos[area] = (x, d)
        return x
    walk((0, 0, n), 0)
    wide = max(1, count[0] - 1)
    return {a: (x / wide if count[0] > 1 else 0.5, d / max(1, deep[0])) for a, (x, d) in pos.items()}


def build(grid, subtitle, notes=None):
    n, events, seen = len(grid), trace(grid), set()
    sc = Scene('#427 Construct Quad Tree: glue four equal leaves', subtitle, width=900, height=585, side_width=440)
    legend = [(ACTIVE, 'this area'), (style('gold')[1], 'mixed node')] + [(style('plain')[1], 'TL = top left, BR = bottom right')] * (n > 2)
    pos = layout(events[-1]['made'], n)
    names = dict(zip(quarters(0, 0, n), ('TL', 'TR', 'BL', 'BR')))
    size = min(56, 290 // n - 4)
    for e in events:
        now, made = e.get('area'), e['made']
        cells = [[{'label': str(v)} for v in row] for row in grid]
        for (r, c, s), v in made.items():
            if v != 'mix' and s > 1:
                look = f"region{(r // s % 2) * 2 + c // s % 2 + (4 if s > 2 else 0) if s < n else 8}"
                for i in range(r, r + s):
                    for j in range(c, c + s):
                        cells[i][j]['style'] = look
        rings = []
        if now and now[2] < n:
            r, c, s = now
            rings = [((i, j), ACTIVE, 2) for i in range(r, r + s) for j in range(c, c + s) if i in (r, r + s - 1) or j in (c, c + s - 1)]
        done = e['kind'] == 'done'
        show = [a for a in pos if a in made and (a[2] > 1 or done or any(a in quarters(*p) for p, v in made.items() if v == 'mix'))]
        edges = [(p, q) for p in show if made[p] == 'mix' for q in quarters(*p)]
        key = lambda a: '.'.join(map(str, a))
        tree = GraphView({key(a): pos[a] for a in show}, [(key(p), key(q)) for p, q in edges],
                         styles={key(a): 'active' if a == now else 'gold' if made[a] == 'mix' else 'plain' for a in show},
                         text={key(a): 'mix' if made[a] == 'mix' else str(made[a]) for a in show},
                         labels={key(a): names[a] for a in show if a in names and n > 2}, height=280)
        cap, sub, hold = words(e, n, notes or {}, seen)
        sc.frame(GridView(cells, outlines=rings, indices=True, cell=size), cap, sub, hold, legend=legend,
                 side=tree if show else TextView(['The tree appears here,', 'piece by piece.'], size=15))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for ex in (EX1, EX2):
        assert values_only(ex)[1] == cut(ex, corners) == trace(ex)[-1]['shape']
    assert trace(HARD_VALUES)[-1]['shape'] == [0, 0, 0, [0, 1, 1, 0]] and values_only(HARD_VALUES)[1] == 0
    assert trace(HARD_CORNERS)[-1]['shape'] == [1, [1, 1, 0, 1], 1, 1] and cut(HARD_CORNERS, corners) == 1
    return [
        (build(HARD_VALUES, 'Hard example: three quarters with 0s and one mixed quarter. Answer: 9 nodes.', NOTES_VALUES),
         "Build the four parts, and glue them together if they have the same value. Both of LeetCode's examples pass. "
         "Here, the mixed node's own value is 0, just like the three leaves. So you'd return a single leaf with a 0, and the two 1s are gone."),
        (build(HARD_CORNERS, 'Hard example: 1s everywhere, with a hole inside. Answer: 9 nodes.', NOTES_CORNERS),
         "To see whether an area has only one value, compare its four corners. Both of LeetCode's examples pass. "
         "Here, all four corners are 1, so you'd return a single leaf with a 1 and miss the hole."),
    ]


def main():
    args = cli()
    sc = build(EX2, "LeetCode's example 2: an 8 × 8 grid")
    finish(sc, 427, "Watch the areas grow. Four equal leaves become one larger one, and where they differ, a parent node appears on the right.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
