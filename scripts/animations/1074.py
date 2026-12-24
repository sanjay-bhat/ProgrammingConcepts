#!/usr/bin/env python3
"""#1074 Number of Submatrices That Sum to Target: squash a band of rows, then walk over it once.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([[1, -1], [-1, 1]], 0)                                  # LeetCode example 2
SAMPLES = [([[0, 1, 0], [1, 1, 1], [0, 1, 0]], 0, 4), (*MAIN, 5), ([[904]], 0, 0)]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (kind, top, bottom, column) or by kind alone, and hold the frame.
# 1) Looking for running + target. With target 0, as in all of LeetCode's examples, it's the same.
HARD_SIGN = ([[3, -3, 3], [4, -1, -3]], 3)
NOTES_SIGN = {
    'start': "In all of LeetCode's examples, the target is 0. There, adding or subtracting it makes no difference.",
    ('hit', 0, 0, 0): "Look for 3 plus 3 here, and you'd miss it. The earlier total has to be smaller by the target, not larger.",
    'done': "Look for the running total plus the target, and you'd return 2.",
}
# 2) One size for both directions. All of LeetCode's examples are square.
HARD_WIDE = ([[1, 2, 3, 2, 2], [3, 2, -2, 0, 2]], 2)
NOTES_WIDE = {
    'start': "Two rows, but five columns. LeetCode's examples are all square.",
    ('miss', 0, 0, 2): "If you take the number of rows for the columns, too, the walk ends after two columns. This one is never looked at.",
    'done': "Look at only two columns, and you'd return 2. And there's no error that would tell you.",
}


def by_rectangles(matrix, target):
    """The slow, certain answer: every rectangle."""
    m, n = len(matrix), len(matrix[0])
    return sum(sum(sum(row[c1:c2 + 1]) for row in matrix[r1:r2 + 1]) == target
               for r1 in range(m) for r2 in range(r1, m) for c1 in range(n) for c2 in range(c1, n))


def with_slip(matrix, target, plus=False, square=False):
    """The same method with one of the two slips switched on."""
    m = len(matrix)
    n = m if square else len(matrix[0])
    count = 0
    for r1 in range(m):
        col_sum = [0] * n
        for r2 in range(r1, m):
            for c in range(n):
                col_sum[c] += matrix[r2][c]
            freq, running = {0: 1}, 0
            for c in range(n):
                running += col_sum[c]
                count += freq.get(running + target if plus else running - target, 0)
                freq[running] = freq.get(running, 0) + 1
    return count


def trace(matrix, target):
    events = []

    def rec(kind, r1=None, r2=None, col_sum=(), totals=(), freq=None, count=0, c=None, starts=()):
        events.append(dict(kind=kind, r1=r1, r2=r2, col_sum=list(col_sum), totals=list(totals), freq=dict(freq or {}),
                           count=count, c=c, starts=list(starts)))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numSubmatrixSumTarget(self, matrix: List[List[int]], target: int) -> int:
            m, n = len(matrix), len(matrix[0])
            count = 0
            rec('start')

            for r1 in range(m):
                col_sum = [0] * n
                for r2 in range(r1, m):
                    for c in range(n):
                        col_sum[c] += matrix[r2][c]
                    rec('band', r1, r2, col_sum, count=count)

                    freq = {0: 1}
                    running = 0
                    totals = []
                    rec('fresh', r1, r2, col_sum, totals, freq, count)
                    for c in range(n):
                        running += col_sum[c]
                        starts = [i for i, t in enumerate([0] + totals) if t == running - target]
                        totals.append(running)
                        count += freq.get(running - target, 0)
                        rec('hit' if starts else 'miss', r1, r2, col_sum, totals, freq, count, c, starts)
                        freq[running] = freq.get(running, 0) + 1

            rec('done', count=count)
            return count

    assert Solution().numSubmatrixSumTarget(matrix, target) == by_rectangles(matrix, target)
    return events


def and_list(xs):
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ', and ' + xs[-1]


def words(e, target, notes, seen):
    kind, a, b, c = e['kind'], e['r1'], e['r2'], e['c']
    note = (notes or {}).get(kind) or (notes or {}).get((kind, a, b, c), '')
    first = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return (f"How many rectangles in this grid add up to {target}?",
                note or "We choose only the top and the bottom row. The columns take care of themselves.", KEY if note else 2.8)
    if kind == 'band':
        if a == b:
            why = "The band is only one row, so the sums are the row itself." if first else ''
            return f"The band is row {a} alone.", why, 2.4 if first else STEP
        why = "Add only the new row to the sums. Now two rows have become one." if ('band', 2) not in seen else ''
        seen.add(('band', 2))
        return f"The band grows. It's rows {a} to {b} now.", why, KEY if why else STEP
    if kind == 'fresh':
        why = "The 0 is the place before the first column. Nothing has been added up there." if first else ''
        return "A new band, so a new map. It starts with a 0.", why, KEY if first else 1.0
    if kind == 'done':
        return f"All bands are done. {e['count']} rectangles add up to {target}.", note or "Left and right were never tried in pairs. The map found them.", END
    t = e['totals'][-1]
    want = t - target
    head = f"The total is {t} now. We look for an earlier {want}."
    if kind == 'miss':
        return head, note or "It never came up, so no rectangle that ends here fits.", KEY if note else 2.0 if first else 1.3
    k = len(e['starts'])
    cols = [f"columns {s} to {c}" if s < c else f"column {c} alone" for s in e['starts']]
    how = "It came up once" if k == 1 else f"It came up {k} times"
    return head, note or f"{how}, so that's {'a hit' if k == 1 else f'{k} hits'}: {and_list(cols)}.", KEY if note or first or k > 1 else 2.2


def build(case, subtitle, notes=None):
    matrix, target = case
    m, n = len(matrix), len(matrix[0])
    sc = Scene('#1074 Submatrices That Sum to Target: squash the rows', subtitle, side_width=260)
    legend = [(style('window')[1], 'the band'), (ACTIVE, 'this column'), (style('good')[1], 'adds up to the target')]
    seen, prev = set(), 0
    for e in trace(matrix, target):
        kind, a, b, c = e['kind'], e['r1'], e['r2'], e['c']
        inside = lambda r: a is not None and a <= r <= b
        cells = [[{'label': str(v), 'style': 'window' if inside(r) else 'muted' if a is not None else 'plain'} for v in row] for r, row in enumerate(matrix)]
        cst = {(0, x): 'window' for x in range(n)} if a is not None else {}
        rings = []
        if c is not None:
            cst[(0, c)] = cst[(1, c)] = 'active'
            for s in e['starts']:
                for x in range(s, c + 1):
                    cst[(0, x)] = 'good'
                    for r in range(a, b + 1):
                        cells[r][x]['style'] = 'good'
            for r in range(a, b + 1):
                rings.append(((r, c), ACTIVE, 3))
        main = [GridView(cells, outlines=rings, bridges=False, cell=56)]
        if a is not None:
            tot = e['totals'] + [None] * (n - len(e['totals']))
            main.append(DPTableView([e['col_sum'], tot], row_labels=['sums', 'total'], styles=cst, max_cell=56, gap=8, font=17))
        want = e['totals'][-1] - target if c is not None else None
        rows = [(str(k), f"{v} time{'' if v == 1 else 's'}", 'good' if k == want else None) for k, v in e['freq'].items()]
        if want is not None and want not in e['freq']:
            rows.append((str(want), 'never', 'bad'))
        rows = [r if r[2] else r[:2] for r in rows]
        cap, sub, hold = words(e, target, notes, seen)
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Earlier totals', headers=('total', 'came up'), empty='(no walk yet)'),
                 counters={'target': target, 'found': e['count']}, legend=legend if a is not None else None)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for mat, t, want in SAMPLES:                                # both first attempts pass LeetCode's examples
        assert by_rectangles(mat, t) == with_slip(mat, t, plus=True) == with_slip(mat, t, square=True) == want
    assert by_rectangles(*HARD_SIGN) == 6 and with_slip(*HARD_SIGN, plus=True) == 2
    assert by_rectangles(*HARD_WIDE) == 8 and with_slip(*HARD_WIDE, square=True) == 2
    return [
        (build(HARD_SIGN, f'Hard example: matrix = {HARD_SIGN[0]}, target = 3. Answer: 6.', NOTES_SIGN),
         "Is it running minus target, or running plus target? In all of LeetCode's examples the target is 0, so both pass. Here the target is 3, and "
         "the version with the plus returns 2. The answer is 6."),
        (build(HARD_WIDE, f'Hard example: matrix = {HARD_WIDE[0]}, target = 2. Answer: 8.', NOTES_WIDE),
         "All of LeetCode's examples are square, so it doesn't show if you use the number of rows for the columns as well. Here that version only walks "
         "over the first two of the five columns. It returns 2, without any error. The answer is 8."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'matrix = {MAIN[0]}, target = 0')
    assert trace(*MAIN)[-1]['count'] == 5
    finish(sc, 1074, "Watch the band with both rows: at its second column, the total 0 has come up twice before, so two rectangles are found at once.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
