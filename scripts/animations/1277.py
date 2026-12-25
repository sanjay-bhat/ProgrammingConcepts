#!/usr/bin/env python3
"""#1277 Count Square Submatrices with All Ones: the largest square that ends at each cell.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. On the left is the matrix with the largest square that ends
at the current cell, on the right the dp table with the three neighbors.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[0, 1, 1, 1], [1, 1, 1, 1], [0, 1, 1, 1]]               # LeetCode example 1
SAMPLES = [(MAIN, 15), ([[1, 0, 1], [1, 1, 0], [1, 1, 0]], 7)]
NOTES_MAIN = {
    (1, 1): "There's a 0 on the diagonal, so nothing larger than 1×1 fits here.",
    (1, 2): "Now all three neighbors are ones. Together with this cell, they make a 2×2 square.",
    (2, 3): "That's three squares with the same corner: one with side 1, one with side 2 and one with side 3.",
}

# Hard examples (interactive page only), each breaking a plausible first attempt.
# Notes are keyed by the cell, or 'done', and hold the frame.
# 1) Check only the four sides of every square. Passes both of LeetCode's examples.
HARD_HOLE = [[1, 1, 1, 1], [1, 0, 1, 1], [1, 1, 1, 1], [1, 1, 1, 1]]
NOTES_HOLE = {
    (2, 2): "All four sides of the 3×3 square up here are ones. But there's a hole in the middle, and the neighbors know it.",
    (3, 3): "The outline of the whole matrix is full of ones, too. The hole still limits the square to side 2.",
    'done': "Check only the outlines, and you'd count 22. The 3×3 square and the 4×4 square around the hole aren't full.",
}
# 2) Look only at the cell above and the cell to the left.
HARD_STAIRS = [[0, 0, 0, 1], [0, 0, 1, 1], [0, 1, 1, 1], [1, 1, 1, 1]]
NOTES_STAIRS = {
    (1, 3): "Above and to the left, everything's fine. Only the diagonal neighbor shows that a corner is missing.",
    (3, 3): "Without the diagonal, this cell would have the value 4, as if the whole matrix were full.",
    'done': "Without the diagonal, you'd count 20. One wrong value makes the next ones wrong, too.",
}


def full(grid, r, c, k):
    return all(grid[r + a][c + b] for a in range(k) for b in range(k))


def outline(grid, r, c, k):
    return all(grid[r][c + t] and grid[r + k - 1][c + t] and grid[r + t][c] and grid[r + t][c + k - 1] for t in range(k))


def by_checking(grid, ok=full):
    """The slow, certain answer: check every square (with ok=outline, the first attempt)."""
    h, w = len(grid), len(grid[0])
    return sum(ok(grid, r, c, k) for r in range(h) for c in range(w) for k in range(1, min(h - r, w - c) + 1))


def no_diagonal(grid):
    """The first attempt that forgets one of the three neighbors."""
    val, total = {}, 0
    for r, row in enumerate(grid):
        for c, x in enumerate(row):
            val[r, c] = 1 + min(val.get((r - 1, c), 0), val.get((r, c - 1), 0)) if x else 0
            total += val[r, c]
    return total


def trace(grid):
    events, st = [], {}

    def rec(kind, at, total, **kw):
        events.append(dict(kind=kind, at=at, total=total, dp=[list(r) for r in st['dp']], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def countSquares(self, matrix: list[list[int]]) -> int:
            m, n = len(matrix), len(matrix[0])
            dp = [[0]*n for _ in range(m)]
            st['dp'] = dp                                       # display only
            ans = 0
            rec('start', None, 0)
            for i in range(m):
                for j in range(n):
                    if matrix[i][j] == 0: rec('zero', (i, j), ans)          # display only
                    if matrix[i][j] == 0: continue
                    if i == 0 or j == 0:
                        dp[i][j] = 1
                        rec('edge', (i, j), ans + 1)
                    else:
                        dp[i][j] = min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1]) + 1
                        rec('cell', (i, j), ans + dp[i][j])
                    ans += dp[i][j]
            try:                                                # so the step is tied to the return line
                return ans
            finally:
                rec('done', None, ans)

    assert Solution().countSquares(grid) == by_checking(grid)
    return events


def build(grid, subtitle, notes=None):
    h, w, notes = len(grid), len(grid[0]), notes or {}
    sc = Scene('#1277 Count Squares of Ones: the largest one per corner', subtitle, side_width=360)
    legend = [(style('good')[1], 'largest square that ends here'), (style('window')[1], 'the three neighbors')]
    seen = set()
    for e in trace(grid):
        k, at, dp = e['kind'], e['at'], e['dp']
        cells = [[dict(style='plain' if x else 'muted', label=str(x)) for x in row] for row in grid]
        looks, rings = {(r, c): 'muted' for r in range(h) for c in range(w) if not grid[r][c]}, []
        order = (h * w if at is None else at[0] * w + at[1]) if k != 'start' else -1
        values = [[dp[r][c] if r * w + c <= order else None for c in range(w)] for r in range(h)]
        looks = {rc: s for rc, s in looks.items() if values[rc[0]][rc[1]] is not None}
        note, first = notes.get(k if at is None else at, ''), k not in seen
        seen.add(k)
        if at:
            r, c = at
            v = dp[r][c]
            for a in range(v):
                for b in range(v):
                    cells[r - a][c - b]['style'] = 'good'
            rings = [((r, c), ACTIVE, 4)]
            looks[r, c] = 'good' if v else 'muted'
        if k == 'start':
            cap, sub, hold = "How many squares contain only ones? We sort them by their bottom right corner.", "Go through the cells row by row. For each one, find the largest square that ends there.", 3.4
        elif k == 'zero':
            cap, sub, hold = f"Row {r}, column {c} is a 0. No square of ones can end here.", '', 1.2
        elif k == 'edge':
            cap = f"Row {r}, column {c} is a 1 at the edge. The largest square has side 1."
            sub, hold = "There's no room above it or to its left." if first else '', 2.2 if first else 1.2
        elif k == 'cell':
            up, left, diag = dp[r - 1][c], dp[r][c - 1], dp[r - 1][c - 1]
            looks.update({(r - 1, c): 'window', (r, c - 1): 'window', (r - 1, c - 1): 'window'})
            low = min(up, left, diag)
            cap = f"Above is {up}, on the left {left}, on the diagonal {diag}. The smallest is {low}, so the side here is {low} + 1 = {v}."
            sub, hold = note, KEY if note else 1.8
        else:
            cap, sub, hold = f"The values add up to {e['total']}, and that's the number of squares.", note or "Every square was counted once, at its bottom right corner.", END
        table = DPTableView(values, row_labels=[str(i) for i in range(h)], col_labels=[str(i) for i in range(w)], styles=looks, max_cell=66, font=22, gap=10, title='Side of the largest square')
        size = 72 if h < 4 else 62
        sc.frame([GridView(cells, outlines=rings, bridges=False, cell=size)], cap, sub, hold, side=table, legend=legend, counters={'squares': e['total']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for grid, want in SAMPLES:
        assert by_checking(grid) == want == by_checking(grid, outline)     # the outline check passes both examples
    assert [no_diagonal(g) for g, _ in SAMPLES] == [16, 7]
    assert by_checking(HARD_HOLE) == 20 and by_checking(HARD_HOLE, outline) == 22
    assert by_checking(HARD_STAIRS) == 13 and no_diagonal(HARD_STAIRS) == 20
    return [
        (build(HARD_HOLE, 'Hard example: a hole in the middle. Two squares have a perfect outline and still do not count. Answer: 20.', NOTES_HOLE),
         "To save time, you could check only the four sides of each square. That passes both of LeetCode's examples. "
         "Here, there's a single 0 inside: the outline of the 3×3 square around it is fine, and so is the outline of the whole matrix. You'd count 22 and not 20."),
        (build(HARD_STAIRS, 'Hard example: stairs. The cells above and on the left look fine, the diagonal does not. Answer: 13.', NOTES_STAIRS),
         "Three neighbors, but do you really need the one on the diagonal? Without it, LeetCode's second example still passes. "
         "Here, every step of the stairs has a missing corner that only the diagonal neighbor knows about. The mistakes build on each other, and you'd count 20 and not 13."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: 3 rows, 4 columns', NOTES_MAIN)
    finish(sc, 1277, "Watch the three blue neighbors. The smallest of them decides how large the green square can be.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
