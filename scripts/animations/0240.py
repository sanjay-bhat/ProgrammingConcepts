#!/usr/bin/env python3
"""#240 Search a 2D Matrix II: start top-right, and cross off a column or a row with every look.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

GRID = [[1, 4, 7, 11, 15], [2, 5, 8, 12, 19], [3, 6, 9, 16, 22], [10, 13, 14, 17, 24], [18, 21, 23, 26, 30]]
TARGET = 5                                            # LeetCode example 1: true
SAMPLES = [((GRID, 5), True), ((GRID, 20), False)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by the value looked at, or 'start', replace the second caption line and hold the frame.
# 1) #74's single binary search over all the cells: this grid isn't one sorted list.
HARD_FLAT = (GRID, 18)
NOTES_FLAT = {
    'start': "Read row by row it goes 11, 15, then back down to 2. It isn't one sorted list, so one binary search can't be trusted.",
    17: "A single binary search also lands on 17. It then keeps only the cells after it, and looks at 21 and 24 there.",
    18: "The single binary search stops at 24 and answers false, one place before the 18.",
}
# 2) col = len(matrix) - 1 is the last ROW number: fine on a square grid, wrong on a wide one.
HARD_WIDE = ([[1, 3, 6, 8, 12, 20], [2, 5, 7, 10, 15, 22], [4, 9, 11, 14, 18, 25]], 14)
NOTES_WIDE = {
    'start': "The last column is 5, the length of a row minus 1. Use the number of rows instead, and you'd start in column 2, on the 6.",
    14: "Start on the 6, and you'd go down 6, 7, 11 and off the grid. The 14 is in column 3, which that path never reaches.",
}


def plain_solution(matrix, target):
    row, col = 0, len(matrix[0]) - 1
    while row < len(matrix) and col >= 0:
        if matrix[row][col] == target:
            return True
        if matrix[row][col] > target:
            col -= 1
        else:
            row += 1
    return False


def one_binary_search(matrix, target):
    """First attempt 1: the solution to #74, which treats the grid as one sorted list."""
    n = len(matrix[0])
    lo, hi = 0, len(matrix) * n - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        val = matrix[mid // n][mid % n]
        if val == target:
            return True
        if val < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return False


def square_only(matrix, target):
    """First attempt 2: starts at len(matrix) - 1, the last row's number."""
    row, col = 0, len(matrix) - 1
    while row < len(matrix) and col >= 0:
        if matrix[row][col] == target:
            return True
        if matrix[row][col] > target:
            col -= 1
        else:
            row += 1
    return False


def trace(matrix, target):
    events, path = [], []

    def rec(kind, **kw):
        events.append(dict(kind=kind, row=row, col=col, path=list(path), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    row, col = 0, len(matrix[0]) - 1
    rec('start')
    while row < len(matrix) and col >= 0:
        at = (row, col)                                        # display only
        path.append(at)
        if matrix[row][col] == target:
            rec('found', at=at, val=matrix[row][col])
            assert plain_solution(matrix, target) is True
            return events
        if matrix[row][col] > target:
            col -= 1
            rec('left', at=at, val=matrix[at[0]][at[1]])
        else:
            row += 1
            rec('down', at=at, val=matrix[at[0]][at[1]])
    rec('off')
    assert plain_solution(matrix, target) is False
    return events


def words(e, target, notes, seen):
    k = e['kind']
    note = (notes or {}).get('start' if k == 'start' else e.get('val'))
    if k == 'start':
        return (f"We're looking for {target}. Start in the top-right corner.",
                note or "It's the biggest number in its row and the smallest in its column. That's what makes it useful.", KEY)
    first = k not in seen
    seen.add(k)
    if k == 'left':
        c = e['at'][1]
        why = "Everything below it is bigger still, so none of it can be the target. Step left." if first else ''
        return f"{e['val']} is too big. Cross off column {c}.", note or why, KEY if note or first else STEP
    if k == 'down':
        r = e['at'][0]
        why = "Everything to its left is smaller still, so none of it can be the target. Step down." if first else ''
        return f"{e['val']} is too small. Cross off row {r}.", note or why, KEY if note or first else STEP
    n = len(e['path'])
    if k == 'found':
        return f"{e['val']} is the target. Return true, after {n} looks.", note or "Every look crossed off a whole row or column, so it never takes more than rows plus columns.", END
    return f"We've stepped off the grid. Everything is crossed off, so return false after {n} looks.", '', END


def build(matrix, target, subtitle, notes=None):
    sc = Scene('#240 Search a 2D Matrix II: cross off a row or a column', subtitle, side_width=270)
    m, n = len(matrix), len(matrix[0])
    legend = [(style('window')[1], 'still possible'), (ACTIVE, 'looking here'), (REJECT, 'being crossed off'), (style('muted')[1], 'crossed off')]
    seen = set()
    for e in trace(matrix, target):
        k, at = e['kind'], e.get('at')
        gone = 'bad' if k in ('left', 'down') else 'muted'
        r0, c0 = (at if at else (e['row'], e['col']))          # the rows above and columns right of here were already gone
        cells = []
        for r in range(m):
            cells.append([])
            for c in range(n):
                st = 'muted' if r < r0 or c > c0 else 'window'
                if st == 'window' and ((k == 'left' and c == c0) or (k == 'down' and r == r0)):
                    st = gone
                if (r, c) == at:
                    st = 'good' if k == 'found' else 'active'
                cells[-1].append({'style': st, 'label': str(matrix[r][c])})
        spot = at or ((r0, c0) if k == 'start' else None)
        rings = [(spot, style('good')[1] if k == 'found' else ACTIVE, 5)] if spot else []
        rows = [('target', target)]
        if spot:
            rows += [('row', spot[0]), ('col', spot[1]), ('value', matrix[spot[0]][spot[1]], 'good' if k == 'found' else 'active')]
        cap, sub, hold = words(e, target, notes, seen)
        sc.frame(GridView(cells, outlines=rings, bridges=False, cell=62), cap, sub, hold,
                 side=MapView(rows, 'Where we are', headers=('', '')), counters={'looks': len(e['path'])}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for a, want in SAMPLES:                                    # both shortcuts pass both samples
        assert plain_solution(*a) is one_binary_search(*a) is square_only(*a) is want
    assert plain_solution(*HARD_FLAT) is True and one_binary_search(*HARD_FLAT) is False
    assert plain_solution(*HARD_WIDE) is True and square_only(*HARD_WIDE) is False
    return [
        (build(*HARD_FLAT, 'Hard example: the same grid, target 18, in the corner furthest from the start. Answer true.', NOTES_FLAT),
         "The same grid, looking for 18. Treating it as one long sorted list, which is the solution to #74, passes both samples. "
         "Here it answers false, with the 18 right there in the bottom-left corner."),
        (build(*HARD_WIDE, 'Hard example: 3 rows but 6 columns, target 14. Answer true.', NOTES_WIDE),
         "A grid that isn't square. Starting at the number of rows minus 1 passes both samples, because both use a 5 by 5 grid. "
         "Here it starts in column 2, never sees the right half, and answers false."),
    ]


def main():
    args = cli()
    sc = build(GRID, TARGET, 'LeetCode example 1. Rows grow to the right, columns grow downwards. Is 5 in the grid?')
    finish(sc, 240, "Watch the first look: 15 is too big, and everything below it is bigger still, so one look crosses off "
                    "the whole column.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
