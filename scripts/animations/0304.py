#!/usr/bin/env python3
"""#304 Range Sum Query 2D - Immutable: one table of block sums, four lookups per question.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[3, 0, 1, 4, 2], [5, 6, 3, 2, 1], [1, 2, 0, 1, 5], [4, 1, 0, 1, 7], [1, 0, 3, 0, 5]]     # LeetCode example 1
ASKED = [((2, 1, 4, 3), 8), ((1, 1, 2, 2), 11), ((1, 2, 2, 4), 12)]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's example.
# Notes are keyed by (question number, part) or by 'zeros', and hold the frame.
# 1) No row and column of zeros: look at row1 - 1 and col1 - 1 directly.
HARD_WRAP = ([[2, -1, 3, 1], [4, 0, -2, 5], [1, 6, 2, -3]], [((0, 1, 1, 2), 0), ((0, 0, 1, 3), 12)])
NOTES_WRAP = {
    'zeros': "The extra zeros stand for no rows and no columns. Without them, the row above row 0 would be row -1.",
    (0, 2): "Nothing lies above the top row, and the table says so: 0. In Python, row -1 is the last row, so you'd take away 15 here.",
    (0, 4): "Without the zeros you'd read the last row again, and the answer would be -8.",
    (1, 4): "Three of the four lookups are zeros here, and nobody had to write an if.",
}
# 2) "It touches the edge, so there's nothing to take away."
HARD_EDGE = ([[1, 5, 2], [3, 1, 4], [2, 2, 2], [6, 0, 1]], [((1, 0, 2, 1), 8), ((0, 1, 3, 2), 17)])
NOTES_EDGE = {
    (0, 2): "It touches the left edge, but there's still a strip above it. Return the big block at once, and you'd answer 14.",
    (1, 3): "Now it's the other way round: nothing above, but a strip on the left. Return early, and you'd answer 29.",
}


WRAP_WRONG, EDGE_WRONG = [-8, 0], [14, 29]                    # what the two first attempts answer


def add_up(matrix, q):
    """The slow, certain answer."""
    r1, c1, r2, c2 = q
    return sum(matrix[r][c] for r in range(r1, r2 + 1) for c in range(c1, c2 + 1))


def block_sums(matrix):
    return [[sum(sum(row[:c + 1]) for row in matrix[:r + 1]) for c in range(len(matrix[0]))] for r in range(len(matrix))]


def no_zeros(matrix, q):
    """First attempt 1: no padding, so the edges ask for index -1, which Python reads from the end."""
    p, (r1, c1, r2, c2) = block_sums(matrix), q
    return p[r2][c2] - p[r1 - 1][c2] - p[r2][c1 - 1] + p[r1 - 1][c1 - 1]


def early_return(matrix, q):
    """First attempt 2: a rectangle at the edge has nothing to take away."""
    p, (r1, c1, r2, c2) = block_sums(matrix), q
    if r1 == 0 or c1 == 0:
        return p[r2][c2]
    return p[r2][c2] - p[r1 - 1][c2] - p[r2][c1 - 1] + p[r1 - 1][c1 - 1]


def trace(matrix, questions):
    events = []

    def rec(kind, table, **kw):
        events.append(dict(kind=kind, p=[r[:] for r in table], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class NumMatrix:
        def __init__(self, matrix):
            m, n = len(matrix), len(matrix[0])
            self.prefix = [[0] * (n + 1) for _ in range(m + 1)]
            rec('zeros', self.prefix)
            for i in range(1, m + 1):
                for j in range(1, n + 1):
                    self.prefix[i][j] = (matrix[i-1][j-1] + self.prefix[i-1][j]
                                         + self.prefix[i][j-1] - self.prefix[i-1][j-1])
                    rec('cell', self.prefix, i=i, j=j)
            rec('built', self.prefix)

        def sumRegion(self, row1, col1, row2, col2):
            p = self.prefix
            try:                                               # so the steps are tied to the return line
                return p[row2+1][col2+1] - p[row1][col2+1] - p[row2+1][col1] + p[row1][col1]
            finally:
                got = 0
                for part, (sign, r, c) in enumerate(((1, row2 + 1, col2 + 1), (-1, row1, col2 + 1), (-1, row2 + 1, col1), (1, row1, col1)), 1):
                    got += sign * p[r][c]
                    rec('ask', p, q=(row1, col1, row2, col2), n=st['n'], part=part, total=got)

    st = {'n': 0}
    obj = NumMatrix(matrix)
    for st['n'], (q, want) in enumerate(questions):
        assert obj.sumRegion(*q) == add_up(matrix, q) == want
    return events


class Panel(View):
    """A titled panel around another view (the table of sums in the side area)."""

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


def minus(x):
    """Subtracting x, written without a double sign."""
    return f'- ({x})' if x < 0 else f'- {x}'


def plus(x):
    return f'+ ({x})' if x < 0 else f'+ {x}'


def words(e, matrix, notes):
    k, own, notes = e['kind'], notes is None, notes or {}
    p = e['p']
    if k == 'zeros':
        return ("The table starts with zeros. It has one more row and one more column than the matrix.",
                notes.get('zeros') or "Each place will hold the sum of a whole block that starts in the top-left corner.", KEY if 'zeros' in notes else 2.2)
    if k == 'cell':
        i, j = e['i'], e['j']
        v = matrix[i - 1][j - 1]
        if own and (i, j) == (2, 2):
            return (f"This cell is {v}. Add {p[i-1][j]} from above and {p[i][j-1]} from the left, and take away the {p[i-1][j-1]} they share: {p[i][j]}.",
                    "The two blocks overlap. Without taking that part away once, it would be counted twice.", KEY)
        return (f"{v}, plus {p[i-1][j]} from above, plus {p[i][j-1]} from the left, minus the shared {p[i-1][j-1]}: {p[i][j]}.", '',
                0.6 if own and (i, j) != (1, 1) else 1.0)
    if k == 'built':
        return (f"The table is finished: one step for each of the {len(matrix) * len(matrix[0])} cells.",
                "From now on, every question takes four lookups, whatever the size of the rectangle.", STEP if not own else 2.0)
    r1, c1, r2, c2 = e['q']
    part, note = e['part'], notes.get((e['n'], e['part']))
    x = [p[r2 + 1][c2 + 1], p[r1][c2 + 1], p[r2 + 1][c1], p[r1][c1]][part - 1]
    hold = KEY if note else STEP
    if part == 1:
        return (f"Sum from ({r1},{c1}) to ({r2},{c2}): start with everything up to ({r2},{c2}). That's {x}.", note or '', hold)
    if part == 2:
        return f"Take away everything above the rectangle: {x}. That leaves {e['total']}.", note or '', hold
    if part == 3:
        return (f"Take away everything to its left: {x}. That leaves {e['total']}.",
                note or ("But the block in the corner was above and to the left, so now it's been taken away twice." if own and e['n'] == 0 else ''), hold)
    first = own and e['n'] == 0
    return (f"Add the corner block back once: {x}. The answer is {e['total']}.",
            note or (f"Four lookups instead of {(r2 - r1 + 1) * (c2 - c1 + 1)} additions. The size of the rectangle doesn't matter." if first else ''),
            KEY if note or first else 2.0)


def build(matrix, questions, subtitle, notes=None):
    sc = Scene('#304 Range Sum Query 2D: cut it out of bigger blocks', subtitle, side_width=400)
    legend = [(style('window')[1], 'added'), (REJECT, 'taken away'), (style('good')[1], 'the rectangle'), (ACTIVE, 'just worked out')]
    m, n = len(matrix), len(matrix[0])
    for e in trace(matrix, questions):
        k, p = e['kind'], e['p']
        ms, ps, lines = {}, {}, []
        ps.update({(r, c): 'muted' for r in range(m + 1) for c in range(n + 1) if r == 0 or c == 0})
        if k == 'cell':
            i, j = e['i'], e['j']
            ps.update({(r, c): 'muted' for r in range(1, m + 1) for c in range(1, n + 1) if (r, c) > (i, j)})
            ms = {(r, c): 'window' for r in range(i) for c in range(j)}
            ms[(i - 1, j - 1)] = 'active'
            ps[(i - 1, j)] = ps[(i, j - 1)] = 'window'
            ps[(i - 1, j - 1)] = 'bad'
            ps[(i, j)] = 'active'
            lines = [f'{matrix[i-1][j-1]} {plus(p[i-1][j])} {plus(p[i][j-1])} {minus(p[i-1][j-1])} = {p[i][j]}']
        if k == 'ask':
            r1, c1, r2, c2 = e['q']
            part = e['part']
            for r in range(r2 + 1):
                for c in range(c2 + 1):
                    ms[(r, c)] = 'good' if r >= r1 and c >= c1 else 'window'
                    if part >= 2 and r < r1 or part >= 3 and c < c1:
                        ms[(r, c)] = 'bad'
                    if part == 4 and r < r1 and c < c1:
                        ms[(r, c)] = 'window'
            spots = [((r2 + 1, c2 + 1), 'window'), ((r1, c2 + 1), 'bad'), ((r2 + 1, c1), 'bad'), ((r1, c1), 'window')][:part]
            for at, s in spots:
                ps[at] = s
            vals = [p[r][c] for (r, c), _ in spots]
            lines = [' '.join([str(vals[0])] + [minus(v) for v in vals[1:3]] + [plus(v) for v in vals[3:]]) + (f" = {e['total']}" if part > 1 else '')]
        left = DPTableView([list(r) for r in matrix], row_labels=list(range(m)), col_labels=list(range(n)), styles=ms, title='matrix', max_cell=48, font=18)
        table = [[v if k in ('built', 'ask') or r == 0 or c == 0 or k == 'cell' and (r, c) <= (e['i'], e['j']) else None
                  for c, v in enumerate(row)] for r, row in enumerate(p)]
        right = TableView(table, row_labels=list(range(m + 1)), col_labels=list(range(n + 1)), styles=ps)
        cap, sub, hold = words(e, matrix, notes)
        views = [left] + ([TextView([(lines[0], None)], size=20)] if lines else [])
        done = e['n'] + (e['part'] == 4) if k == 'ask' else 0
        sc.frame(views, cap, sub, hold, side=Panel('prefix', right, 'sum of the first i rows and first j columns'),
                 counters={'questions': f'{done} of {len(questions)}'}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for q, want in ASKED:                                      # both first attempts pass LeetCode's example
        assert add_up(MAIN, q) == no_zeros(MAIN, q) == early_return(MAIN, q) == want
    grid, qs = HARD_WRAP
    assert [add_up(grid, q) for q, _ in qs] == [0, 12] and [no_zeros(grid, q) for q, _ in qs] == WRAP_WRONG
    grid, qs = HARD_EDGE
    assert [add_up(grid, q) for q, _ in qs] == [8, 17] and [early_return(grid, q) for q, _ in qs] == EDGE_WRONG
    return [
        (build(*HARD_WRAP, 'Hard example: rectangles in the top row, and negative numbers. Answers 0 and 12.', NOTES_WRAP),
         "LeetCode's example never asks about the top row or the left column. Without the extra zeros you'd look up row -1, which "
         f"Python reads as the last row. That gives {WRAP_WRONG[0]} and {WRAP_WRONG[1]}. The answers are 0 and 12."),
        (build(*HARD_EDGE, 'Hard example: one rectangle at the left edge, one at the top. Answers 8 and 17.', NOTES_EDGE),
         "It's tempting to return the big block at once if the rectangle touches an edge. LeetCode's example passes, but here you'd "
         f"answer {EDGE_WRONG[0]} and {EDGE_WRONG[1]}. The answers are 8 and 17, because only one of the two strips is empty."),
    ]


def main():
    args = cli()
    sc = build(MAIN, ASKED[:1], "LeetCode's matrix, then sumRegion(2, 1, 4, 3). Left: the matrix. Right: the table built from it.")
    finish(sc, 304, "Watch the last three steps: the strip above and the strip on the left are taken away, and the corner that was in both comes back once.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
