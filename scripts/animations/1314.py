#!/usr/bin/env python3
"""#1314 Matrix Block Sum: four lookups in a table of corner sums give any block.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([[1, 2, 3], [4, 5, 6], [7, 8, 9]], 1)                    # LeetCode example 1
SAMPLES = [(MAIN, [[12, 21, 16], [27, 45, 33], [24, 39, 28]]), ((MAIN[0], 2), [[45] * 3] * 3)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples,
# because the matrix there is square. Notes are keyed by (kind of step, row, column), or by
# 'start' / 'done', and hold the frame.
# 1) One size for rows and columns.
HARD_WIDE = ([[2, 7, 1, 8], [3, 1, 4, 1]], 1)
NOTES_WIDE = {
    'start': "This matrix is wider than it's tall: 2 rows, 4 columns. LeetCode's examples have as many rows as columns.",
    ('ask', 0, 1): "The block goes from column 0 to column 2. Take the 2 rows as the limit for columns too, and it would end at column 1.",
    ('ask', 0, 2): "With one size for both, there'd be no answer for this column at all.",
    'done': "With one size for both, you'd return a 2 by 2 matrix with 13 everywhere.",
}
# 2) "The block covers everything" checked with the columns only.
HARD_TALL = ([[3, 1], [4, 1], [5, 9]], 1)
NOTES_TALL = {
    'start': "3 rows, but only 2 columns. A block that reaches 1 step always covers both columns. Does it cover all the rows too?",
    ('ask', 0, 0): "All the columns are in the block, but row 2 isn't. So it's 9, and not the total of 23.",
    ('ask', 1, 0): "Only from the middle row does the block reach everything.",
    'done': "Return the total as soon as all the columns are covered, and you'd get 23 everywhere.",
}


def by_adding(mat, k):
    """The slow, certain answer: add up every block."""
    m, n = len(mat), len(mat[0])
    return [[sum(mat[r][c] for r in range(m) for c in range(n) if abs(r - i) <= k and abs(c - j) <= k) for j in range(n)] for i in range(m)]


def one_size(mat, k):
    """First attempt 1: the number of rows is used for the columns too."""
    n = len(mat)
    return [[sum(mat[r][c] for r in range(max(0, i - k), min(n - 1, i + k) + 1) for c in range(max(0, j - k), min(n - 1, j + k) + 1))
             for j in range(n)] for i in range(n)]


def total_shortcut(mat, k):
    """First attempt 2: if the block covers all the columns, answer with the total."""
    m, n = len(mat), len(mat[0])
    return [[sum(map(sum, mat))] * n for _ in range(m)] if k >= n - 1 else by_adding(mat, k)


def trace(mat, k):
    events = []
    st = dict(p=None, answer=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, p=[list(r) for r in st['p']], answer=[list(r) for r in st['answer']], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def matrixBlockSum(self, mat: list[list[int]], k: int) -> list[list[int]]:
            m, n = len(mat), len(mat[0])
            st['answer'] = [[None] * n for _ in range(m)]       # display only

            p = [[0] * (n + 1) for _ in range(m + 1)]
            st['p'] = [[0 if 0 in (r, c) else None for c in range(n + 1)] for r in range(m + 1)]  # display only
            rec('start')
            for i in range(1, m + 1):
                for j in range(1, n + 1):
                    p[i][j] = mat[i-1][j-1] + p[i-1][j] + p[i][j-1] - p[i-1][j-1]
                    st['p'][i][j] = p[i][j]                     # display only
                    rec('build', i=i, j=j)

            answer = [[0] * n for _ in range(m)]
            for i in range(m):
                for j in range(n):
                    r1, r2 = max(0, i - k), min(m - 1, i + k)
                    c1, c2 = max(0, j - k), min(n - 1, j + k)
                    answer[i][j] = p[r2+1][c2+1] - p[r1][c2+1] - p[r2+1][c1] + p[r1][c1]
                    st['answer'][i][j] = answer[i][j]           # display only
                    rec('ask', i=i, j=j, r1=r1, r2=r2, c1=c1, c2=c2)
            try:                                                # so the step is tied to the return line
                return answer
            finally:
                rec('done')

    assert Solution().matrixBlockSum(mat, k) == by_adding(mat, k)
    return events


def words(e, mat, k, note):
    kind, p = e['kind'], e['p']
    m, n = len(mat), len(mat[0])
    if kind == 'start':
        return (f"For each cell, add up the block around it, up to {k} step{'s' * (k > 1)} away in every direction.",
                note or "First we build a table of corner sums. It starts with a row and a column of zeros.", KEY if note else 3.2)
    if kind == 'done':
        return 'Every answer took four lookups, no matter how large the block was.', note, END
    i, j = e['i'], e['j']
    hold = KEY if note else None
    if kind == 'build':
        v = mat[i - 1][j - 1]
        if (i, j) == (1, 1):
            return "Each entry is the sum of everything from the top left corner to that cell. The first one is only the cell itself.", note, hold or 2.6
        if (i, j) == (2, 2):
            return (f"{v} + {p[i-1][j]} above + {p[i][j-1]} on the left - {p[i-1][j-1]} = {p[i][j]}.",
                    note or f"The {p[i-1][j-1]} is part of both sums, above and left. It was added twice, so take it away once.", KEY)
        return f"{v} + {p[i-1][j]} above + {p[i][j-1]} on the left - {p[i-1][j-1]} = {p[i][j]}.", note, hold or 0.9
    a, b, c, d = p[e['r2'] + 1][e['c2'] + 1], p[e['r1']][e['c2'] + 1], p[e['r2'] + 1][e['c1']], p[e['r1']][e['c1']]
    cap = f"Block around the {mat[i][j]}: {a} - {b} - {c} + {d} = {e['answer'][i][j]}."
    if note:
        return cap, note, KEY
    if (i, j) == (0, 0):
        return cap, 'Above and on the left, the matrix ends. The zeros take care of that, without any special case.', 3.2
    if d and (i, j) == (m - 1, n - 1):
        return cap, f"Take away the rows above and the columns on the left. The {d} is in both, so give it back once.", KEY
    return cap, '', 1.3


def build(case, subtitle, notes=None):
    mat, k = case
    m, n = len(mat), len(mat[0])
    sc = Scene('#1314 Matrix Block Sum: four lookups per block', subtitle, height=740, side_width=420)
    legend = [(ACTIVE, 'now'), (style('window')[1], 'added up'), (style('good')[1], 'plus'), (style('bad')[1], 'minus')]
    for e in trace(mat, k):
        kind = e['kind']
        i, j = e.get('i', -1), e.get('j', -1)
        note = (notes or {}).get((kind, i, j) if i >= 0 else kind, '')
        ms, ps, an = {}, {}, {}
        if kind == 'build':
            ms = {(r, c): 'window' for r in range(i) for c in range(j)}
            ms[i - 1, j - 1] = 'active'
            ps = {(i - 1, j): 'good', (i, j - 1): 'good', (i - 1, j - 1): 'bad', (i, j): 'active'}
        elif kind == 'ask':
            ms = {(r, c): 'window' for r in range(e['r1'], e['r2'] + 1) for c in range(e['c1'], e['c2'] + 1)}
            ms[i, j] = 'active'
            ps = {(e['r2'] + 1, e['c2'] + 1): 'good', (e['r1'], e['c1']): 'good', (e['r1'], e['c2'] + 1): 'bad', (e['r2'] + 1, e['c1']): 'bad'}
            an = {(i, j): 'active'}
        elif kind == 'done':
            an = {(r, c): 'good' for r in range(m) for c in range(n)}
        cap, sub, hold = words(e, mat, k, note)
        sc.frame([DPTableView(mat, styles=ms, max_cell=50, gap=6, title='The matrix'),
                  DPTableView(e['p'], styles=ps, max_cell=50, gap=6, title='Corner sums')],
                 cap, sub, hold, side=DPTableView(e['answer'], styles=an, max_cell=58, gap=6, title='Answer'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for (mat, k), want in SAMPLES:                              # both first attempts pass LeetCode's examples
        assert by_adding(mat, k) == one_size(mat, k) == total_shortcut(mat, k) == want
    assert by_adding(*HARD_WIDE) == [[13, 18, 22, 14]] * 2 and one_size(*HARD_WIDE) == [[13, 13]] * 2
    assert by_adding(*HARD_TALL) == [[9, 9], [23, 23], [19, 19]] and total_shortcut(*HARD_TALL) == [[23, 23]] * 3
    return [
        (build(HARD_WIDE, 'Hard example: mat = [[2,7,1,8],[3,1,4,1]], k = 1', NOTES_WIDE),
         "The matrix in both of LeetCode's examples is square, so nothing shows whether you mixed up rows and columns. Use the number of rows for both, "
         "and those examples pass. Here you'd lose two columns of the answer, and column 1 would be cut off too early."),
        (build(HARD_TALL, 'Hard example: mat = [[3,1],[4,1],[5,9]], k = 1', NOTES_TALL),
         "A tempting shortcut: if the block is wide enough for all the columns, just return the total. With a square matrix, that covers all the rows too, "
         "so both examples pass. Here the block covers every column, but from the first and the last row, it misses a row."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: mat = [[1,2,3],[4,5,6],[7,8,9]], k = 1')
    finish(sc, 1314, "Watch the last block, around the 9: from 45, two strips are taken away. The 1 in the corner is in both of them, so it's given back once.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
