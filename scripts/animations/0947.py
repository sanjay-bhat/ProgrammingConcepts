#!/usr/bin/env python3
"""#947 Most Stones Removed: a stone ties its row to its column, and every group keeps one stone.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from functools import lru_cache
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[0, 0], [0, 2], [1, 1], [2, 0], [2, 2]]                  # LeetCode example 2
SAMPLES = [([[0, 0], [0, 1], [1, 0], [1, 2], [2, 1], [2, 2]], 5), (MAIN, 3), ([[0, 0]], 0)]

# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# Notes are keyed by (kind of step, stone), or by the kind alone, and hold the frame.
# 1) The same name for row 1 and column 1.
HARD_NAMES = [[0, 1], [0, 2], [1, 3], [2, 3], [3, 0]]
NOTES_NAMES = {
    'start': "The rows are on the left, the columns on the right. Row 1 and column 1 are two different dots.",
    ('join', (0, 1)): "This is column 1. The stones in row 1 have nothing to do with it.",
    ('join', (1, 3)): "Row 1 comes in now. If it had the same name as column 1, this stone would be tied to the first two.",
    ('join', (3, 0)): "Row 3 and column 3 are both in use, and so are row 0 and column 0. They're all different dots.",
    'done': "With the same names for rows and columns, everything would be one group, and you'd return 4.",
}
# 2) Taking stones away in the order of the list.
HARD_ORDER = [[1, 1], [1, 0], [0, 1], [1, 3], [3, 1], [3, 2]]
NOTES_ORDER = {
    'start': "The stone at (1,1) is the first in the list. It could be taken right away, since it isn't alone.",
    ('join', (1, 1)): "This stone holds everything together. We don't take it away, we only write down what it connects.",
    ('join', (3, 2)): "This one is in the group only because of its row.",
    'done': "Take them in the order of the list, and (1,1) goes first. The rest falls into two parts, and you'd only get 4.",
}


def by_orders(stones):
    """The slow, certain answer: every order of taking stones away."""
    @lru_cache(None)
    def best(left):
        return max((1 + best(left - {a}) for a in left if any(a != b and (a[0] == b[0] or a[1] == b[1]) for b in left)), default=0)
    return best(frozenset(map(tuple, stones)))


def same_names(stones):
    """First attempt 1: row 1 and column 1 are both called 1."""
    groups = {x: {x} for stone in stones for x in stone}
    for row, col in stones:
        both = groups[row] | groups[col]
        for x in both:
            groups[x] = both
    return len(stones) - len({min(groups[row]) for row, _ in stones})


def in_list_order(stones):
    """First attempt 2: go through the list, and take every stone that's allowed at that moment."""
    left, taken = [tuple(s) for s in stones], 0
    for a in list(left):
        if any(a != b and (a[0] == b[0] or a[1] == b[1]) for b in left):
            left.remove(a)
            taken += 1
    return taken


def trace(stones):
    events, done = [], []
    st = dict(parent={}, groups=None)

    def leader(x):                                               # display only: find() without its shortcut
        while st['parent'][x] != x:
            x = st['parent'][x]
        return x

    def rec(kind, **kw):
        events.append(dict(kind=kind, head={x: leader(x) for x in st['parent']}, placed=list(done), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def removeStones(self, stones: list[list[int]]) -> int:
            parent = {}
            st['parent'] = parent                                # display only
            rec('start')

            def find(x):
                parent.setdefault(x, x)
                while parent[x] != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                return x

            for row, col in stones:
                old = (row in parent, ~col in parent, row in parent and ~col in parent and leader(row) == leader(~col))   # display only
                parent[find(row)] = find(~col)
                done.append((row, col))                          # display only
                rec('same' if old[2] else 'join', stone=(row, col), old=old)

            groups = {find(row) for row, col in stones}
            rec('count', groups=len(groups))
            try:                                                 # so the last step is tied to the return line
                return len(stones) - len(groups)
            finally:
                rec('done', groups=len(groups), answer=len(stones) - len(groups))

    assert Solution().removeStones(stones) == by_orders(stones)
    return events


class Row(View):
    """Views side by side, each with a small title above it."""

    def __init__(self, views, titles):
        self.views, self.titles = views, titles

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        gap = 60
        w, used = (x1 - x0 - gap * (len(self.views) - 1)) / len(self.views), 0
        for v, t in zip(self.views, self.titles):
            p.text((x0, y0 + 8), t, 'bold', 16)
            v.draw(p, (x0, y0 + 32, x0 + w, y1))
            used = max(used, v.used + 32)
            x0 += w + gap
        self.used = used


def words(e, n, note, seen):
    kind, first = e['kind'], e['kind'] not in seen
    if kind == 'start':
        return f"{n} stones. On the right, every row and every column is a dot. A stone is going to be the line between two of them.", note or "Nothing is connected yet.", KEY
    if kind == 'join':
        r, c = e['stone']
        new_row, new_col = not e['old'][0], not e['old'][1]
        if new_row and new_col:
            cap = f"The stone at ({r},{c}) ties row {r} to column {c}. Both are new, so that's a new group."
        elif new_row or new_col:
            who, other = (f'row {r}', f'column {c}') if new_row else (f'column {c}', f'row {r}')
            cap = f"The stone at ({r},{c}) ties row {r} to column {c}. We know {other} already, so {who} joins its group."
        else:
            cap = f"The stone at ({r},{c}) ties row {r} to column {c}. They were in two groups, and now it's one."
        return cap, note or ("Any other stone in this row or column will be tied to them, too." if first else ''), KEY if note or first else STEP
    if kind == 'same':
        r, c = e['stone']
        return f"The stone at ({r},{c}) ties row {r} to column {c}. They're in the same group already, so nothing changes.", note, KEY if note or first else STEP
    if kind == 'count':
        k = e['groups']
        return (f"All stones are in. The rows have {k} different leaders, so there are {k} groups." if k > 1 else "All stones are in. All rows have the same leader, so there's only 1 group."), note or "How many stones can go from one group?", KEY
    k = e['groups']
    return (f"All but one in each group: {n} stones minus {k} group{'s' if k > 1 else ''}. The answer is {e['answer']}.",
            note or "Take the farthest ones first. The last stone of a group is alone, so it has to stay.", END)


def last_ones(stones):
    """Display only: the stones that stay, one for each group (the first of each in the list)."""
    left, keep = [tuple(s) for s in stones], []
    while left:
        part = [left.pop(0)]
        keep.append(part[0])
        for a in part:
            new = [b for b in left if a[0] == b[0] or a[1] == b[1]]
            left = [b for b in left if b not in new]
            part += new
    return keep


def build(stones, subtitle, notes=None):
    n, R, C = len(stones), max(s[0] for s in stones) + 1, max(s[1] for s in stones) + 1
    tall = 66 * max(R, C) + 24
    sc = Scene('#947 Most Stones Removed: a stone ties a row to a column', subtitle, height=tall + 320)
    notes, seen, keep = notes or {}, set(), last_ones(stones)
    spots = {**{f'r{i}': (0.08, i / max(1, R - 1)) for i in range(R)}, **{f'c{j}': (0.92, j / max(1, C - 1)) for j in range(C)}}
    text = {**{f'r{i}': f'row {i}' for i in range(R)}, **{f'c{j}': f'col {j}' for j in range(C)}}
    name = lambda x: f'r{x}' if x >= 0 else f'c{~x}'
    tint = lambda x: f'region{x}' if x >= 0 else f'region{R + ~x}'
    legend = [(ACTIVE, 'this stone'), (style('land')[1], 'not read yet'), (style('region1')[1], 'colour = group')]
    for e in trace(stones):
        kind = e['kind']
        note = notes.get(kind) or notes.get((kind, e.get('stone')), '')
        cells, marks = [[{'style': 'muted'} for _ in range(C)] for _ in range(R)], {}
        for r, c in stones:
            cells[r][c] = {'style': tint(e['head'][r]) if (r, c) in e['placed'] else 'land', 'label': '●'}
            if kind == 'done':
                cells[r][c]['sub'] = 'stays' if (r, c) in keep else 'goes'
                if (r, c) not in keep:
                    cells[r][c]['style'] = 'plain'
        lines = [(f'r{r}', f'c{c}') for r, c in e['placed']]
        hot = {(f'r{r}', f'c{c}'): tint(e['head'][r]) for r, c in e['placed']}
        rings, dots = [], []
        if 'stone' in e:
            r, c = e['stone']
            rings, dots = [((r, c), ACTIVE, 5)], [(f'r{r}', ACTIVE), (f'c{c}', ACTIVE)]
            hot[f'r{r}', f'c{c}'] = 'active'
        cap, sub, hold = words(e, n, note, seen)
        seen.add(kind)
        counters = {'stones': n}
        if kind != 'start':
            counters['groups'] = len(set(e['head'].values()))
        sc.frame(Row([GridView(cells, outlines=rings, marks=marks, bridges=False, cell=60),
                      GraphView(spots, lines, styles={name(x): tint(h) for x, h in e['head'].items()}, edge_styles=hot, rings=dots, text=text, height=tall)],
                     ['The stones', 'Rows and columns']), cap, sub, hold, legend=legend, counters=counters)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for stones, want in SAMPLES:                                 # both first attempts pass LeetCode's examples
        assert by_orders(stones) == same_names(stones) == in_list_order(stones) == want
    assert by_orders(HARD_NAMES) == 2 and same_names(HARD_NAMES) == 4
    assert by_orders(HARD_ORDER) == 5 and in_list_order(HARD_ORDER) == 4
    return [
        (build(HARD_NAMES, 'Hard example: stones = [[0,1],[0,2],[1,3],[2,3],[3,0]]. Answer: 2.', NOTES_NAMES),
         "Join row and column by their plain numbers, so that row 1 and column 1 are the same thing. That passes all of LeetCode's examples. Here, it ties all "
         "the stones together, and you'd return 4. In fact there are three groups, so the answer is 2."),
        (build(HARD_ORDER, 'Hard example: stones = [[1,1],[1,0],[0,1],[1,3],[3,1],[3,2]]. Answer: 5.', NOTES_ORDER),
         "Go through the list, and take away every stone that's allowed at that moment. That passes all of LeetCode's examples, too. Here, the first stone is "
         "the one that holds the group together. You'd take it first and end up with 4. The answer is 5."),
    ]


def main():
    args = cli()
    sc = build(MAIN, "LeetCode example 2: stones = [[0,0],[0,2],[1,1],[2,0],[2,2]]")
    finish(sc, 947, "Watch the lines on the right. No stone is compared with another one, and still the ones that share a row or a column end up in one group.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
