#!/usr/bin/env python3
"""#308 Range Sum Query 2D - Mutable: a Fenwick tree in both directions.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# LeetCode example 1. Three arguments are an update, four are a question.
MAIN = ([[3, 0, 1, 4, 2], [5, 6, 3, 2, 1], [1, 2, 0, 1, 5], [4, 1, 0, 1, 7], [1, 0, 3, 0, 5]],
        [(2, 1, 4, 3), (3, 2, 2), (2, 1, 4, 3)])

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's example.
# Notes are keyed by (kind, number of the call) and hold the frame.
# 1) Adding the new value to the blocks, not the change.
HARD_VALUE = ([[4, 1, 2], [3, 5, 1], [2, 6, 7]], [(1, 1, 2, 2), (1, 1, 2), (1, 1, 2, 2)])
NOTES_VALUE = {
    ('delta', 1): "In LeetCode's example the cell was 0 before, so the change and the new value are the same number. Here they aren't.",
    ('sum', 2): "The 5 became a 2, so the sum went down by 3. Add the new value to the blocks, and you'd answer 21.",
}
# 2) Never storing the new value, so the next change starts from an old one.
HARD_TWICE = ([[2, 1, 3, 4], [0, 5, 1, 2], [3, 2, 2, 1]], [(0, 1, 6), (0, 0, 1, 1), (0, 1, 3), (0, 0, 1, 1)])
NOTES_TWICE = {
    ('delta', 0): "The matrix says 6 now. The next update of this cell will need that number.",
    ('sum', 1): "Still right, even if you forgot to store the 6. One update per cell can't show the mistake.",
    ('delta', 2): "From 6 to 3. If the 6 was never stored, you'd still see the 1, and add 2 where you should take away 3.",
    ('sum', 3): "Forget to store the new value, and you'd answer 15.",
}


def plain(matrix, calls):
    """The slow, certain answer: change the cell, add up the cells."""
    g, out = [r[:] for r in matrix], []
    for c in calls:
        if len(c) == 3:
            g[c[0]][c[1]] = c[2]
        else:
            out.append(sum(sum(r[c[1]:c[3] + 1]) for r in g[c[0]:c[2] + 1]))
    return out


def wrong(matrix, calls, mistake):
    """The answers if the blocks get the new value ('value') or it's never stored ('forget')."""
    old, g, out = [r[:] for r in matrix], [r[:] for r in matrix], []       # g = what the blocks add up to
    for c in calls:
        if len(c) == 3:
            r, k, v = c
            g[r][k] += v if mistake == 'value' else v - old[r][k]
            if mistake == 'value':
                old[r][k] = v
        else:
            out.append(sum(sum(r[c[1]:c[3] + 1]) for r in g[c[0]:c[2] + 1]))
    return out


def trace(matrix, calls):
    events, answers = [], []
    st = {'build': True, 'call': None, 'n': -1, 'parts': [], 'seen': []}

    def rec(kind, obj, **kw):
        events.append(dict(kind=kind, m=[r[:] for r in obj.matrix], bit=[r[:] for r in obj.bit], call=st['call'], n=st['n'],
                           parts=list(st['parts']), seen=list(st['seen']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class NumMatrix:
        def __init__(self, matrix):
            self.m, self.n = len(matrix), len(matrix[0])
            self.matrix = [[0] * self.n for _ in range(self.m)]
            self.bit = [[0] * (self.n + 1) for _ in range(self.m + 1)]
            for i in range(self.m):
                for j in range(self.n):
                    self.update(i, j, matrix[i][j])
            rec('built', self)

        def update(self, row, col, val):
            old = self.matrix[row][col]
            delta = val - self.matrix[row][col]
            self.matrix[row][col] = val
            if not st['build']:
                rec('delta', self, old=old, delta=delta)
            i = row + 1
            while i <= self.m:
                j = col + 1
                while j <= self.n:
                    self.bit[i][j] += delta
                    if not st['build']:
                        rec('write', self, i=i, j=j, delta=delta)
                    j += j & -j
                i += i & -i

        def sumRegion(self, row1, col1, row2, col2):
            try:                                               # so the step is tied to the return line
                return (self._query(row2, col2) - self._query(row1 - 1, col2)
                        - self._query(row2, col1 - 1) + self._query(row1 - 1, col1 - 1))
            finally:
                rec('sum', self)

        def _query(self, row, col):
            s = 0
            i = row + 1
            while i > 0:
                j = col + 1
                while j > 0:
                    s += self.bit[i][j]
                    rec('read', self, i=i, j=j, s=s, to=(row, col))
                    st['seen'].append((i, j))
                    j -= j & -j
                i -= i & -i
            if row < 0 or col < 0:
                rec('none', self, to=(row, col))
            st['parts'].append(s)
            st['seen'].clear()
            return s

    obj = NumMatrix(matrix)
    st['build'] = False
    for st['n'], st['call'] in enumerate(calls):
        st['parts'].clear()
        if len(st['call']) == 3:
            obj.update(*st['call'])
        else:
            answers.append(obj.sumRegion(*st['call']))
    assert answers == plain(matrix, calls)
    return events


class Panel(View):
    """A titled panel around another view (the tree in the side area)."""

    def __init__(self, title, inner, note=''):
        self.title, self.inner, self.note = title, inner, note

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        p.box(box, PANEL, PANEL_BORDER, 2, 12)
        p.text((x0 + 16, y0 + 14), self.title, 'bold', 18)
        if self.note:
            p.text((x0 + 16, y0 + 40), self.note, 'sans', 13, MUTED)
        self.inner.draw(p, (x0 + 18, y0 + 68, x1 - 14, y1 - 12))
        self.used = y1 - y0


def block(i, j):
    """The cells (counted from 0) that tree entry (i, j) covers."""
    return range(i - (i & -i), i), range(j - (j & -j), j)


def span(name, r):
    return f'{name} {r[0]}' if len(r) == 1 else f'{name}s {r[0]} to {r[-1]}'


def total(parts):
    """The four corner sums put together, as text and as a number."""
    text, v = '', 0
    for k, x in enumerate(parts):
        s = (1, -1, -1, 1)[k]
        v += s * x
        text += str(x) if k == 0 else f" {'+' if s > 0 else '-'} {x if x >= 0 else f'({x})'}"
    return text, v


WHERE = ['Everything up to', 'Take away the part above, up to', 'Take away the part on the left, up to', 'Add the corner back, up to']


def words(e, notes, seen):
    k, own = e['kind'], notes is None
    note = (notes or {}).get((k, e['n']))
    if k == 'built':
        return ("Each entry of the tree is the sum of a block of cells. The blocks have different sizes.",
                "Entry (4,4) covers the first 4 rows and 4 columns. Entry (5,5) covers just one cell, the last one." if own else "The tree counts rows and columns from 1.", 2.4)
    if k == 'delta':
        r, c, v = e['call']
        d = e['delta']
        return (f"update({r}, {c}, {v}): the cell goes from {e['old']} to {v}, so the change is {d}. Remember the new value.",
                note or "Now find the blocks that contain this cell. Only those have to change.", KEY)
    if k == 'write':
        a, b = block(e['i'], e['j'])
        first = own and 'write' not in seen
        seen.add('write')
        d = e['delta']
        return (f"Entry ({e['i']},{e['j']}) covers {span('row', a)}, {span('column', b)}: {'add ' + str(d) if d >= 0 else 'take away ' + str(-d)}. Now it's {e['bit'][e['i']][e['j']]}.",
                '' if first or not own else "And that was the last one. 2 of the 25 entries changed, and the other 23 don't contain this cell.", STEP if first or not own else KEY)
    part = len(e['parts'])
    if k == 'none':
        return (f"{WHERE[part]} ({e['to'][0]},{e['to'][1]}). There's nothing there, so it's 0.", "The loop starts at 0 and doesn't run.", STEP)
    if k == 'read':
        a, b = block(e['i'], e['j'])
        where = f"{WHERE[part]} ({e['to'][0]},{e['to'][1]}). " if not e['seen'] else ''
        so = f"That's {e['bit'][e['i']][e['j']]}." if not e['seen'] else f"That's {e['bit'][e['i']][e['j']]}, and {e['s']} together."
        first = own and 'read' not in seen
        seen.add('read')
        return (f"{where}Entry ({e['i']},{e['j']}) covers {span('row', a)}, {span('column', b)}. {so}",
                "One block doesn't reach all the way back to the corner, so there's a second one for the rest." if first else '', 2.2 if first else STEP)
    text, v = total(e['parts'])
    done = own and e['n'] == 2
    return (f"{text} = {v}. That's the sum of the rectangle.",
            note or ("The update changed 2 entries, and the answer is right again." if done else ''), KEY if note else END if done else 2.0)


def build(matrix, calls, subtitle, notes=None):
    sc = Scene('#308 Range Sum Query 2D, Mutable: blocks of all sizes', subtitle, side_width=360)
    legend = [(ACTIVE, 'this block'), (style('window')[1], 'blocks already added'), (style('good')[1], 'the rectangle asked for')]
    m, n = len(matrix), len(matrix[0])
    seen = set()
    for e in trace(matrix, calls):
        k = e['kind']
        ms, bs = {}, {}
        q = e['call'] if e['call'] and len(e['call']) == 4 else None
        if q:
            ms = {(r, c): 'good' for r in range(q[0], q[2] + 1) for c in range(q[1], q[3] + 1)}
        for i, j in e['seen']:
            a, b = block(i, j)
            ms.update({(r, c): 'window' for r in a for c in b})
            bs[(i - 1, j - 1)] = 'window'
        if 'i' in e:
            a, b = block(e['i'], e['j'])
            ms.update({(r, c): 'active' for r in a for c in b})
            bs[(e['i'] - 1, e['j'] - 1)] = 'active'
        rings = []
        if e['call'] and not q:
            rings = [(tuple(e['call'][:2]), CURSOR)]
            if k == 'delta':
                ms[tuple(e['call'][:2])] = 'active'
        line = ''
        if q:
            parts = e['parts'] + ([e['s']] if k == 'read' else [0] if k == 'none' else [])
            text, v = total(parts)
            line = f'{text} = {v}' if k == 'sum' else text
        left = DPTableView(e['m'], row_labels=list(range(m)), col_labels=list(range(n)), styles=ms, rings=rings, title='matrix', max_cell=48, font=18)
        right = DPTableView([r[1:] for r in e['bit'][1:]], row_labels=list(range(1, m + 1)), col_labels=list(range(1, n + 1)), styles=bs, max_cell=54, font=18)
        what = 'constructor' if not e['call'] else ('sumRegion' if q else 'update') + str(tuple(e['call']))
        cap, sub, hold = words(e, notes, seen)
        sc.frame([left, TextView([line], size=20)], cap, sub, hold, side=Panel('the tree (bit)', right, what), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for kind in ('value', 'forget'):                           # both first attempts pass LeetCode's example
        assert wrong(*MAIN, kind) == plain(*MAIN) == [8, 10]
    assert plain(*HARD_VALUE) == [19, 16] and wrong(*HARD_VALUE, 'value') == [19, 21]
    assert plain(*HARD_TWICE) == [13, 10] and wrong(*HARD_TWICE, 'forget') == [13, 15]
    return [
        (build(*HARD_VALUE, 'Hard example: a cell that isn\'t 0 before the update. Answers 19 and 16.', NOTES_VALUE),
         "LeetCode's example changes a 0, so adding the new value to the blocks looks right. Here a 5 becomes a 2. The blocks have to lose "
         "3, and adding the new value answers 21. The answer is 16."),
        (build(*HARD_TWICE, 'Hard example: the same cell is updated twice. Answers 13 and 10.', NOTES_TWICE),
         "The change is measured from the current value, so that has to be stored. If you forget it, one update per cell still works, and "
         "LeetCode's example passes. The second update of the same cell goes wrong: you'd answer 15. The answer is 10."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, "LeetCode's example: a question, an update, and the same question again. Left: the matrix. Right: the tree.")
    finish(sc, 308, "Watch the update: the cell sits inside only two of the tree's blocks, so two entries change and the other 23 stay as they are.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
