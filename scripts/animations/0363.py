#!/usr/bin/env python3
"""#363 Max Sum of Rectangle No Larger Than K: squeeze columns, then search the running totals.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from bisect import bisect_left, insort
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403


class SortedList(list):
    """The two methods of sortedcontainers.SortedList the solution uses, so this script needs no package."""

    def bisect_left(self, x):
        return bisect_left(self, x)

    def add(self, x):
        insort(self, x)


GRID = [[1, 0, 1], [0, -2, 3]]                        # LeetCode example 1
SAMPLES = [((GRID, 2), 2), (([[2, 2, -1]], 3), 3)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, left column, right column, row) or by kind, replace the second caption line and hold the frame.
# 1) The usual largest-run trick, ignoring sums above k.
HARD_RUN = ([[3, 4], [-5, 2], [1, 5], [4, -2]], 8)
NOTES_RUN = {
    ('find', 0, 1, 2): "The largest run ending here is 10, which is too much. So take away 4 instead of 0.",
    ('better', 0, 1, 3): "This is the last two rows, 6 and 2. The largest run ending here is 12, but that's over the limit.",
    'done': "The usual largest-run trick only ever sees 7, 4, 10 and 12 here, so it would say 7.",
}
# 2) A sliding window that drops rows from the top when the sum is too big.
HARD_WINDOW = ([[2, 3], [4, 2], [-1, -3], [1, 2]], 7)
NOTES_WINDOW = {
    ('find', 0, 1, 1): "The first two rows add up to 11, over the limit. A sliding window would drop the first row now.",
    ('better', 0, 1, 2): "The -4 brings all three rows down to exactly 7. Drop the first row early and you'd never see this.",
    'done': "Drop rows as soon as the sum is too big and you'd get 6.",
}


def strips(grid):
    """Every pair of columns, squeezed into one number per row."""
    for l in range(len(grid[0])):
        for r in range(l, len(grid[0])):
            yield [sum(row[l:r + 1]) for row in grid]


def every_rectangle(grid, k):
    """The definition: try every rectangle."""
    return max(sum(v[a:b]) for v in strips(grid) for a in range(len(v)) for b in range(a + 1, len(v) + 1) if sum(v[a:b]) <= k)


def largest_run(grid, k):
    """The first attempt that uses the usual largest-run trick and ignores sums above k."""
    seen = []
    for v in strips(grid):
        run = 0
        for x in v:
            run = x + max(run, 0)
            seen.append(run)
    return max(s for s in seen if s <= k)


def sliding_window(grid, k):
    """The first attempt that drops rows from the top while the sum is too big."""
    seen = []
    for v in strips(grid):
        a = total = 0
        for b, x in enumerate(v):
            total += x
            while total > k and a <= b:
                total, a = total - v[a], a + 1
            if a <= b:
                seen.append(total)
    return max(seen)


def trace(matrix, k):
    events = []
    st = {'best': None}

    def rec(kind, l=None, r=None, i=None, row_sum=(), sl=(), prefix=0, sub=None):
        events.append(dict(kind=kind, l=l, r=r, i=i, row_sum=list(row_sum), sl=list(sl), prefix=prefix, sub=sub, **st))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxSumSubmatrix(self, matrix: list[list[int]], k: int) -> int:
            m, n = len(matrix), len(matrix[0])
            ans = float('-inf')
            rec('start')
            for l in range(n):
                row_sum = [0] * m
                for r in range(l, n):
                    for i in range(m):
                        row_sum[i] += matrix[i][r]
                    rec('squeeze', l, r, None, row_sum, [0])
                    sl = SortedList([0])
                    prefix = 0
                    totals = [0]                                # display only: in the order of the rows
                    row = -1                                    # display only
                    for v in row_sum:
                        prefix += v
                        row += 1                                # display only
                        idx = sl.bisect_left(prefix - k)
                        sub = sl[idx] if idx < len(sl) else None        # display only
                        rec('find', l, r, row, row_sum, sl, prefix, sub)
                        if idx < len(sl):
                            old = ans                           # display only
                            ans = max(ans, prefix - sl[idx])
                            if ans != old:                      # display only
                                top = len(totals) - 1 - totals[::-1].index(sub)
                                st['best'] = (ans, l, r, top, row)
                                rec('better', l, r, row, row_sum, sl, prefix, sub)
                        sl.add(prefix)
                        totals.append(prefix)                   # display only
            try:                                                # so the step is tied to the return line
                return ans
            finally:
                rec('done')

    assert Solution().maxSumSubmatrix(matrix, k) == every_rectangle(matrix, k) == st['best'][0]
    total, l, r, a, b = st['best']
    assert sum(sum(row[l:r + 1]) for row in matrix[a:b + 1]) == total
    return events


def words(e, k, notes):
    kind, l, r, i, p, sub = (e[x] for x in ('kind', 'l', 'r', 'i', 'prefix', 'sub'))
    note = (notes or {}).get(kind if kind == 'done' else (kind, l, r, i))
    if kind == 'start':
        return ("Choose a left and a right column, and squeeze everything between them into one number per row.",
                f"Then look for the best run of rows with a sum of {k} or less.", STEP)
    if kind == 'squeeze':
        cols = f"only column {l}" if l == r else f"columns {l} to {r}"
        return (f"Take {cols}. The rows add up to {', '.join(map(str, e['row_sum']))}.",
                "Now a rectangle is just a run of rows in this list.", 1.0)
    if kind == 'find':
        need = (f"Row {i}: the running total is {p}. To stay within {k}, take away at least {p - k}." if p > k else
                f"Row {i}: the running total is {p}, already within {k}. Any earlier total from {p - k} up is allowed.")
        if sub is None:
            return need, note or "None of the earlier totals is that big, so every rectangle ending here is over the limit.", KEY if note or notes is None else STEP
        if e['best'] and p - sub <= e['best'][0]:
            tail = f"That leaves {p - sub}, and we already have {e['best'][0]}."
        else:
            tail = f"That leaves {p - sub}."
        return need, note or f"The smallest one we can use is {sub}. {tail}", KEY if note else STEP
    if kind == 'better':
        b = e['best']
        rows = f"row {b[3]}" if b[3] == b[4] else f"rows {b[3]} to {b[4]}"
        return (f"{p} minus {sub} is {b[0]}. That's the best so far: {rows} of these columns.",
                note or ("It's exactly the limit, so nothing can beat it." if b[0] == k else "We take away as little as we're allowed to, because that leaves the most."),
                KEY if note or b[0] == k else STEP)
    return (f"The best sum that isn't above {k} is {e['best'][0]}.", note or "Every pair of columns was squeezed and searched once.", END)


def build(grid, k, subtitle, notes=None):
    m, n = len(grid), len(grid[0])
    sc = Scene('#363 Max Sum of Rectangle No Larger Than K', subtitle, side_width=270)
    legend = [(style('window')[1], 'squeezed columns'), (ACTIVE, 'this row'), (style('good')[1], 'best rectangle so far')]
    size = min(58, 270 // m - 6)
    for e in trace(grid, k):
        kind, l, r, i, b = (e[x] for x in ('kind', 'l', 'r', 'i', 'best'))
        show = b and kind in ('better', 'done')
        cells = [[{'label': v, 'style': 'good' if show and b[1] <= c <= b[2] and b[3] <= q <= b[4] else
                   'active' if l is not None and l <= c <= r and q == i else
                   'window' if l is not None and l <= c <= r else 'plain'} for c, v in enumerate(row)] for q, row in enumerate(grid)]
        cap, sub, hold = words(e, k, notes)
        rs = [[v] for v in e['row_sum']] or [[''] for _ in grid]
        rst = {(q, 0): 'good' if show and l is not None and b[3] <= q <= b[4] else 'active' if q == i else 'window' if l is not None else 'muted' for q in range(m)}
        want = [('good' if kind == 'better' else 'active') if x == e['sub'] and kind in ('find', 'better') else
                'muted' if i is not None and x < e['prefix'] - k else 'plain' for x in e['sl']]
        rows = [('limit k', k)]
        if i is not None:
            rows += [('total', e['prefix'], 'active'), ('at least', e['prefix'] - k, 'window'),
                     ('take away', 'none' if e['sub'] is None else e['sub'], 'bad' if e['sub'] is None else 'good')]
            if e['sub'] is not None:
                rows.append(('sum', e['prefix'] - e['sub'], 'good'))
        if kind == 'done':
            rows.append(('best sum', b[0], 'good'))
        main = [Row(GridView(cells, bridges=False, cell=size), TableView(rs, col_labels=['row sum'], styles=rst), 24 + n * (size + 9) + 50, size),
                ChipsView([(str(x), s) for x, s in zip(e['sl'], want)], 'earlier totals, in order', empty='(all done)' if kind == 'done' else '(none yet)')]
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'What to take away?', headers=('name', 'value')),
                 counters={'best': b[0] if b else '-'}, legend=legend)
    return sc


class Row(View):
    """The grid with the squeezed column to the right of it."""

    def __init__(self, left, right, split, size):
        self.left, self.right, self.split, self.size = left, right, split, size

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        self.left.draw(p, (x0, y0, x0 + self.split - 40, y1))
        self.right.draw(p, (x0 + self.split, y0 + 2, x0 + self.split + self.size + 2, y1))
        self.used = max(self.left.used, self.right.used)


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for args, want in SAMPLES:                                 # both shortcuts pass both samples
        assert every_rectangle(*args) == largest_run(*args) == sliding_window(*args) == want
    assert every_rectangle(*HARD_RUN) == 8 and largest_run(*HARD_RUN) == 7
    assert every_rectangle(*HARD_WINDOW) == 7 and sliding_window(*HARD_WINDOW) == 6
    return [
        (build(*HARD_RUN, 'k = 8. Hard example: the largest run is too big, and a smaller one is exactly right.', NOTES_RUN),
         "The best rectangle is the last two rows, inside a larger run that's over the limit. The usual largest-run trick passes both "
         "samples, but here it gives 7. The answer is 8."),
        (build(*HARD_WINDOW, 'k = 7. Hard example: a negative row brings the sum back under the limit.', NOTES_WINDOW),
         "After two rows the sum is too big, but the third row is negative. A sliding window that drops rows passes both samples, but "
         "here it gives 6. The answer is 7."),
    ]


def main():
    args = cli()
    (grid, k), _ = SAMPLES[0]
    sc = build(grid, k, f'matrix = {grid}, k = {k}. Find the largest rectangle sum that isn\'t above {k}.')
    finish(sc, 363, "Watch how the amount to take away is chosen: it's the smallest earlier total that brings the sum within the limit.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
