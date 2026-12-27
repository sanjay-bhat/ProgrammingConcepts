#!/usr/bin/env python3
"""#311 Sparse Matrix Multiplication: an entry in column j only meets row j of the other matrix.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([[1, 0, 0], [-1, 0, 3]], [[7, 0, 0], [0, 0, 0], [0, 0, 1]])          # LeetCode example 1
SAMPLES = [(MAIN, [[7, 0, 0], [-7, 0, 3]]), (([[0]], [[0]]), [[0]])]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, ...place), or by the kind alone, and hold the frame.
# 1) Writing the product into the result instead of adding it.
HARD_ADD = ([[2, 0, -3, 1], [0, 0, 0, 0], [0, 5, 0, 2]], [[3, 0, 1], [0, -2, 0], [2, 0, 0], [0, 5, 4]])
NOTES_ADD = {
    'start': "Several entries of a row will end up at the same place of the result.",
    ('add', 0, 2, 0): "The two parts cancel out. That's a 0 which we had to work for.",
    ('add', 0, 3, 2): "There was a 2 here already. Overwrite it, and it's lost.",
    'done': "Overwrite in place of adding, and the first row would be -6, 5, 4.",
}
# 2) Giving the result as many columns as the first matrix has.
HARD_SHAPE = ([[0, 3], [0, 0], [-1, 0]], [[0, 0, 2, 0, 0], [4, 0, 0, 0, 1]])
NOTES_SHAPE = {
    'start': "The first matrix has 3 rows, and the second one has 5 columns. So the result is 3 by 5.",
    ('add', 0, 1, 4): "Column 4 doesn't even exist in the first matrix.",
    ('add', 2, 0, 2): "This one would be lost, too, if the result had only two columns.",
    'done': "Take the columns from the first matrix, and the result has only two. Then only the 12 would be left.",
}


class Row(View):
    """Two views side by side."""

    def __init__(self, left, right, split=0.5):
        self.left, self.right, self.split = left, right, split

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        mid = x0 + (x1 - x0) * self.split
        self.left.draw(p, (x0, y0, mid - 14, y1))
        self.right.draw(p, (mid + 14, y0, x1, y1))
        self.used = max(self.left.used, self.right.used)


def row_times_column(a, b, columns=None):
    """The slow, certain answer: row times column, for each place.
    First attempt 2 (columns): the result is as wide as the first matrix."""
    return [[sum(a[r][j] * b[j][c] for j in range(len(b))) for c in range(columns or len(b[0]))] for r in range(len(a))]


def overwrite(a, b):
    """First attempt 1: write each product into its place, without adding."""
    out = [[0] * len(b[0]) for _ in a]
    for r, row in enumerate(a):
        for j, v in enumerate(row):
            for c, w in enumerate(b[j]):
                if v * w:
                    out[r][c] = v * w
    return out


def trace(a, b):
    events = []
    st = dict(filled=[], result=None, count=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, filled=[list(x) for x in st['filled']], result=[r[:] for r in st['result'] or [[0] * len(b[0]) for _ in a]], count=st['count'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def multiply(self, mat1, mat2):
            rec('start')
            filled = []
            st['filled'] = filled                                # display only
            for row in mat2:
                filled.append([(c, w) for c, w in enumerate(row) if w != 0])
                rec('list', j=len(filled) - 1)

            result = [[0] * len(mat2[0]) for _ in mat1]
            st['result'] = result                                # display only
            rec('empty')
            for r, row in enumerate(mat1):
                for j, v in enumerate(row):
                    if v == 0:
                        rec('zero', r=r, j=j)
                        continue
                    rec('take', r=r, j=j, v=v)
                    for c, w in filled[j]:
                        old = result[r][c]                       # display only
                        result[r][c] += v * w
                        st['count'] += 1                         # display only
                        rec('add', r=r, j=j, v=v, c=c, w=w, old=old)

            try:                                                 # so the last step is tied to the return line
                return result
            finally:
                rec('done')

    assert Solution().multiply(a, b) == row_times_column(a, b)
    return events


def words(e, a, b, note, seen):
    k = e['kind']
    hold = KEY if note else STEP
    if k == 'start':
        return "Multiply two matrices with lots of zeros. A zero adds nothing to the result.", note or "So we only want to work with the numbers that aren't 0.", KEY
    if k == 'list':
        f = e['filled'][e['j']]
        what = ' and '.join(f"the {w} in column {c}" for c, w in f)
        if not f:
            return f"Row {e['j']} has only zeros. Its list stays empty.", note, hold
        return f"From row {e['j']} of mat2, write down {what}.", note or ("The zeros are left out. We won't meet them again." if k not in seen else ''), hold
    if k == 'empty':
        return f"The result starts with zeros: {len(a)} rows like mat1, and {len(b[0])} columns like mat2.", note, hold
    if k == 'zero':
        return "Here's a 0. Skip it.", note or ("One look saves us a whole row of mat2." if k not in seen else ''), KEY if note or k not in seen else QUICK
    if k == 'take':
        f = e['filled'][e['j']]
        if not f:
            return f"The {e['v']} is in column {e['j']}, and list {e['j']} is empty. It adds nothing.", note, hold
        return (f"The {e['v']} is in column {e['j']}. So it only meets list {e['j']}.",
                note or ("The column of the entry says which row of mat2 it's multiplied with." if k not in seen else ''), KEY if note or k not in seen else STEP)
    if k == 'add':
        r, c = e['r'], e['c']
        now = e['result'][r][c]
        x = f"{e['v']} times {e['w']} is {e['v'] * e['w']}."
        if e['old']:
            return f"{x} Add it in row {r}, column {c}: {e['old']} becomes {now}.", note, hold
        return f"{x} Add it in row {r}, column {c}.", note or ("We're in row " + f"{r} of mat1, and the {e['w']} comes from column {c} of mat2." if k not in seen else ''), KEY if note or k not in seen else STEP
    n = len(a) * len(b) * len(b[0])
    return f"Done, with {e['count']} multiplications. Row times column would take {n}.", note or "The emptier the matrices, the bigger the difference.", END


def build(pair, subtitle, notes=None):
    a, b = pair
    tall = 392 + 60 * (max(len(a), len(b)) + len(a))              # room for full-size cells in both rows
    sc = Scene('#311 Sparse Matrix Multiplication: skip the zeros', subtitle, width=900, height=tall)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'happening now'), (style('window')[1], "isn't 0"), (style('good')[1], 'in the result')]
    looks = lambda m: {(r, c): 'window' if v else 'muted' for r, row in enumerate(m) for c, v in enumerate(row)}
    for e in trace(a, b):
        k = e['kind']
        key = (k, e['r'], e['j'], e['c']) if k == 'add' else k
        cap, sub, hold = words(e, a, b, notes.get(key, ''), seen)
        seen.add(k)
        sa, sb = looks(a), looks(b)
        sr = {(r, c): 'good' for r, row in enumerate(e['result']) for c, v in enumerate(row) if v}
        rows = []
        for j in range(len(b)):
            text = '...' if j >= len(e['filled']) else 'empty' if not e['filled'][j] else ', '.join(f'{w} in col {c}' for c, w in e['filled'][j])
            rows.append((f'list {j}: {text}', 'active' if e.get('j') == j and k in ('list', 'take', 'add') else None if j < len(e['filled']) else 'muted'))
        if k == 'list':
            sb |= {(e['j'], c): 'active' for c, _ in e['filled'][e['j']]}
        if k in ('zero', 'take', 'add'):
            sa[e['r'], e['j']] = 'active'
        if k == 'add':
            sb[e['j'], e['c']] = 'active'
            sr[e['r'], e['c']] = 'active'
        sc.frame([Row(TableView(a, list(range(len(a))), list(range(len(b))), styles=sa, title='mat1'),
                      TableView(b, list(range(len(b))), list(range(len(b[0]))), styles=sb, title='mat2')),
                  Row(TableView(e['result'], list(range(len(a))), list(range(len(b[0]))), styles=sr, title='result'),
                      TextView([(s, st) if st else s for s, st in rows], title='mat2 without its zeros'))],
                 cap, sub, hold, legend=legend, counters={'multiplications': e['count']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for (a, b), want in SAMPLES:
        assert row_times_column(a, b) == overwrite(a, b) == row_times_column(a, b, len(a[0])) == want
    a, b = HARD_ADD
    assert row_times_column(a, b) == [[0, 5, 6], [0, 0, 0], [0, 0, 8]] and overwrite(a, b) == [[-6, 5, 4], [0, 0, 0], [0, 10, 8]]
    a, b = HARD_SHAPE
    assert row_times_column(a, b) == [[12, 0, 0, 0, 3], [0] * 5, [0, 0, -2, 0, 0]] and row_times_column(a, b, len(a[0])) == [[12, 0], [0, 0], [0, 0]]
    return [
        (build(HARD_ADD, 'Hard example: several products land on the same place. Answer: [[0,5,6],[0,0,0],[0,0,8]].', NOTES_ADD),
         "Write each product into its place, without adding. In LeetCode's two examples, no place gets more than one product, so that passes. "
         "But here, the first row would be [-6,5,4]. The answer is [0,5,6]."),
        (build(HARD_SHAPE, 'Hard example: 3 by 2, times 2 by 5. Answer: [[12,0,0,0,3],[0,0,0,0,0],[0,0,-2,0,0]].', NOTES_SHAPE),
         "Give the result as many columns as the first matrix. In both of LeetCode's examples, the second matrix is square, so nobody notices. "
         "But here, the result would have two columns, and the 3 and the -2 would be missing."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: mat1 = [[1,0,0],[-1,0,3]], mat2 = [[7,0,0],[0,0,0],[0,0,1]]')
    finish(sc, 311, "Watch the 3. It's in column 2, so it goes straight to list 2, and never looks at anything else.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
