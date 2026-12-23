#!/usr/bin/env python3
"""#221 Maximal Square: every 1 asks its three neighbours how big a square it can finish.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

GRID = ["10100", "10111", "11111", "10010"]           # LeetCode example 1: 4
SAMPLES = [(GRID, 4), (["01", "10"], 1), (["0"], 0)]

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# Notes are keyed by square; they replace the second caption line and hold the frame.
# 1) Asking only the left and the upper neighbour, and forgetting the corner.
HARD_CORNER = ["0111", "1111", "1111", "1111"]
NOTES_CORNER = {
    (1, 1): "Left and above both say 1. Without asking the corner, you'd claim a 2×2 square with a hole in it.",
    (2, 2): "Left and above both say 2. The corner says 1, because its square runs into the hole.",
    (3, 3): "Left and above both say 3, and the corner says 2. That one missing square is felt all the way down here.",
    'done': "Forget the corner, and every step along the diagonal is one too big. You'd answer 16.",
}
# 2) Leaving the old number in dp when the square is a 0.
HARD_STALE = ["11111", "11111", "11011", "11011"]
NOTES_STALE = {
    (2, 2): "The row above left a 2 here. It has to be wiped, or the next square will believe it.",
    (2, 3): "The left neighbour is 0, so this can only be 1. With the old 2 still there, you'd write 3.",
    (3, 4): "A real 2×2 square ends here, and nothing bigger. With old numbers left in dp, you'd write 4.",
    'done': "Leave old numbers where the zeros are, and you'd answer 16: a 4×4 square with two holes in it.",
}


def plain_solution(rows):
    """The notebook's solution, to cross-check the traced run."""
    m, n = len(rows), len(rows[0])
    dp, best, prev = [0] * (n + 1), 0, 0
    for i in range(m):
        for j in range(1, n + 1):
            temp = dp[j]
            dp[j] = min(dp[j - 1], dp[j], prev) + 1 if rows[i][j - 1] == '1' else 0
            best = max(best, dp[j])
            prev = temp
        prev = 0
    return best * best


def no_corner(rows):
    """First attempt 1: only the left and the upper neighbour."""
    m, n = len(rows), len(rows[0])
    d = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m):
        for j in range(n):
            if rows[i][j] == '1':
                d[i + 1][j + 1] = min(d[i][j + 1], d[i + 1][j]) + 1
    return max(map(max, d)) ** 2


def not_wiped(rows):
    """First attempt 2: one row, but a 0 leaves the old number standing."""
    m, n = len(rows), len(rows[0])
    dp, best, prev = [0] * (n + 1), 0, 0
    for i in range(m):
        for j in range(1, n + 1):
            temp = dp[j]
            if rows[i][j - 1] == '1':
                dp[j] = min(dp[j - 1], dp[j], prev) + 1
                best = max(best, dp[j])
            prev = temp
        prev = 0
    return best * best


def trace(rows):
    events, table, st = [], {}, {'best': 0, 'where': None}

    def rec(kind, dp, prev, at=None, **kw):
        if at:
            table[at] = dp[at[1] + 1]
        events.append(dict(kind=kind, dp=dp[:], prev=prev, at=at, table=dict(table), **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maximalSquare(self, matrix) -> int:
            m, n = len(matrix), len(matrix[0])
            dp = [0] * (n + 1)
            max_side = 0
            prev = 0
            rec('start', dp, prev)
            for i in range(m):
                for j in range(1, n + 1):
                    temp = dp[j]
                    if matrix[i][j - 1] == '1':
                        ask = (dp[j - 1], dp[j], prev)                    # display only
                        dp[j] = min(dp[j - 1], dp[j], prev) + 1
                        rec('one', dp, prev, (i, j - 1), ask=ask)
                        grew = dp[j] > max_side                           # display only
                        max_side = max(max_side, dp[j])
                        if grew:
                            st.update(best=max_side, where=(i, j - 1))
                            rec('best', dp, prev, (i, j - 1))
                    else:
                        dp[j] = 0
                        rec('zero', dp, prev, (i, j - 1), old=temp)
                    prev = temp
                prev = 0
            try:                                                          # so the last step is tied to the return line
                return max_side * max_side
            finally:
                rec('done', dp, prev)

    got = Solution().maximalSquare([list(r) for r in rows])
    assert got == plain_solution(rows)
    events[-1]['answer'] = got
    return events


class Row(View):
    """Two views side by side."""

    def __init__(self, left, right, split=0.5):
        self.left, self.right, self.split = left, right, split

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        mid = x0 + (x1 - x0) * self.split
        self.left.draw(p, (x0, y0, mid - 10, y1))
        self.right.draw(p, (mid + 10, y0, x1, y1))
        self.used = max(self.left.used, self.right.used)


def words(e, notes):
    k, at = e['kind'], e['at']
    note = (notes or {}).get(at if at else k)
    if k == 'start':
        return ("For every square, ask: how big is the biggest all-1 square that ends here, at its bottom-right corner?",
                "The table on the right collects the answers. The code only keeps one row of them, called dp.", STEP)
    if k == 'zero':
        return (f"({at[0]},{at[1]}) is 0. No square can end here, so write 0.", note or '', KEY if note else QUICK * 1.4)
    if k == 'one':
        left, up, corner = e['ask']
        side = min(e['ask']) + 1
        cap = f"({at[0]},{at[1]}) is 1. Left says {left}, above says {up}, the corner says {corner}. Smallest plus one: {side}."
        if note:
            return cap, note, KEY
        if notes is None and at == (2, 2):
            return cap, "Left and above are fine. But there's a 0 at the corner, so a 2×2 square here would have a hole.", KEY
        if notes is None and at == (2, 3):
            return cap, "All three have a square of their own. Put together, with this 1, they make a full 2×2.", KEY
        return cap, '', STEP if side > 1 else STEP * 0.75
    if k == 'best':
        s = e['best']
        return (f"That's the biggest so far: a {s}×{s} square.", "Remember its side in max_side.", STEP)
    return (f"The biggest side is {e['best']}, so the area is {e['best']} × {e['best']} = {e['answer']}.",
            (notes or {}).get('done') or "Every square was looked at once: O(m × n) time, and one row of memory.", END)


def build(rows, subtitle, notes=None):
    sc = Scene('#221 Maximal Square: ask three neighbours', subtitle)
    legend = [(ACTIVE, 'this square'), (style('window')[1], 'the three it asks'), (style('good')[1], 'biggest square so far')]
    m, n = len(rows), len(rows[0])
    for e in trace(rows):
        k, at = e['kind'], e['at']
        gs, ts = {}, {}
        for i in range(m):
            for j in range(n):
                if rows[i][j] == '0':
                    gs[(i, j)] = 'muted'
        if e['where'] and k in ('best', 'done', 'zero', 'one'):
            i, j = e['where']
            for a in range(e['best']):
                for b in range(e['best']):
                    gs[(i - a, j - b)] = 'good'
            ts[e['where']] = 'good'
        dstyle = {}
        if at:
            gs[at] = ts[at] = 'active' if k != 'best' else 'good'
            dstyle[at[1] + 1] = 'active' if k != 'best' else 'good'
            if k == 'one':
                i, j = at
                for q in ((i, j - 1), (i - 1, j), (i - 1, j - 1)):
                    if min(q) >= 0:
                        ts[q] = 'window'
                dstyle[j] = 'window'
        table = [[e['table'].get((i, j)) for j in range(n)] for i in range(m)]
        ptr = {'j': at[1] + 1} if at else {}
        views = [Row(DPTableView([list(r) for r in rows], row_labels=range(m), col_labels=range(n), styles=gs, title='matrix', max_cell=50),
                     DPTableView(table, row_labels=range(m), col_labels=range(n), styles=ts, title='biggest side ending here', max_cell=50)),
                 Row(ArrayView(e['dp'], styles=dstyle, pointers=ptr, title='dp', cell=44),
                     TextView([f"prev = {e['prev']}   (the corner)", f"max_side = {e['best']}"], size=18), split=0.58)]
        cap, sub, hold = words(e, notes)
        sc.frame(views, cap, sub, hold, legend=legend, counters={'max_side': e['best']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for g, want in SAMPLES:                                    # both first attempts pass every sample
        assert plain_solution(g) == no_corner(g) == not_wiped(g) == want
    assert plain_solution(HARD_CORNER) == 9 and no_corner(HARD_CORNER) == 16
    assert plain_solution(HARD_STALE) == 4 and not_wiped(HARD_STALE) == 16
    return [
        (build(HARD_CORNER, 'Hard example: a full 4×4 grid with only its first square missing. Answer 9.', NOTES_CORNER),
         "Only the top-left square is a 0. Ask just the left and upper neighbours and all three samples pass, but here "
         "you'd say 16. The answer is 9."),
        (build(HARD_STALE, 'Hard example: two holes under a full block. Answer 4.', NOTES_STALE),
         "Two zeros sit under a block of ones. Forget to write 0 over the old number and all three samples pass, but here "
         "you'd say 16. The answer is 4."),
    ]


def main():
    args = cli()
    sc = build(GRID, 'matrix = ["10100","10111","11111","10010"]. The biggest all-1 square is 2×2.')
    finish(sc, 221, "Compare (2,2) with (2,3): both are 1, but only the second has three neighbours that each finish a square, so only it grows to 2.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
