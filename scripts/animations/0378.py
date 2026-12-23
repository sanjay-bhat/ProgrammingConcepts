#!/usr/bin/env python3
"""#378 Kth Smallest Element in a Sorted Matrix: guess a value, then count what's not above it.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import heapq
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

GRID = ([[1, 5, 9], [10, 11, 13], [12, 13, 15]], 8)   # LeetCode example 1
SAMPLES = [(GRID, 13), (([[-5]], 1), -5)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, guess) or by kind, replace the second caption line and hold the frame.
# 1) Turning k into a row and a column.
HARD_ORDER = ([[1, 3, 3, 4], [1, 6, 10, 12], [1, 9, 11, 12], [2, 13, 17, 19]], 9)
NOTES_ORDER = {
    ('guess', 10): "Turn 9 into a row and a column, and you'd land on the 1 at the start of the third row.",
    ('enough', 10): "There are 10, more than we need. So the answer is 10 or something smaller.",
    ('enough', 9): "Eight numbers are 8 or less, and nine are 9 or less. So the 9 is the one in place 9.",
    'done': "Read the grid row by row and you'd say 1. It's only sorted along each row and down each column.",
}
# 2) A heap that goes right and down without remembering where it has been.
HARD_TWICE = ([[-7, -3, 0, 2], [-6, 1, 4, 7], [-6, 4, 5, 7], [-4, 4, 6, 10]], 9)
NOTES_TWICE = {
    ('enough', 6): "Every cell is counted once here, because each column is counted once.",
    ('enough', 4): "There are three 4s, so the count jumps from 8 to 11. Places 9, 10 and 11 are all a 4.",
    'done': "A heap that goes right and down reaches most cells in two ways. It counts some twice, and you'd get 2.",
}


def sort_all(matrix, k):
    """The definition: put everything in order and take place k."""
    return sorted(x for row in matrix for x in row)[k - 1]


def row_and_column(matrix, k):
    """The first attempt that treats the grid as one sorted list."""
    return matrix[(k - 1) // len(matrix)][(k - 1) % len(matrix)]


def forgetful_heap(matrix, k):
    """The first attempt with a heap that goes right and down, and doesn't remember which cells it has seen."""
    n, heap = len(matrix), [(matrix[0][0], 0, 0)]
    for _ in range(k):
        value, r, c = heapq.heappop(heap)
        for y, x in ((r, c + 1), (r + 1, c)):
            if y < n and x < n:
                heapq.heappush(heap, (matrix[y][x], y, x))
    return value


def trace(matrix, k):
    events, tries, counted, out = [], [], set(), set()

    def rec(kind, lo, hi, mid=None, count=None, at=None, got=None):
        events.append(dict(kind=kind, lo=lo, hi=hi, mid=mid, count=count, at=at, got=got,
                           tries=list(tries), counted=set(counted), out=set(out)))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def kthSmallest(self, matrix: list[list[int]], k: int) -> int:
            n = len(matrix)
            lo, hi = matrix[0][0], matrix[n - 1][n - 1]
            rec('start', lo, hi)
            while lo < hi:
                mid = (lo + hi) // 2
                counted.clear(), out.clear()                    # display only
                rec('guess', lo, hi, mid)
                count = 0
                row, col = n - 1, 0
                while row >= 0 and col < n:
                    at = (row, col)                             # display only
                    if matrix[row][col] <= mid:
                        count += row + 1
                        counted.update((r, col) for r in range(row + 1))        # display only
                        rec('small', lo, hi, mid, count, at, row + 1)
                        col += 1
                    else:
                        out.update((row, c) for c in range(col, n))             # display only
                        rec('big', lo, hi, mid, count, at)
                        row -= 1
                tries.append((mid, count))                      # display only
                assert len(counted) == count == sum(x <= mid for r in matrix for x in r)
                if count >= k:
                    hi = mid
                    rec('enough', lo, hi, mid, count)
                else:
                    lo = mid + 1
                    rec('few', lo, hi, mid, count)
            try:                                                # so the step is tied to the return line
                return lo
            finally:
                rec('done', lo, hi)

    assert Solution().kthSmallest(matrix, k) == sort_all(matrix, k)
    return events


def words(e, matrix, k, notes):
    kind, lo, hi, mid, count, at = (e[x] for x in ('kind', 'lo', 'hi', 'mid', 'count', 'at'))
    note = (notes or {}).get(kind if kind == 'done' else (kind, mid))
    if kind == 'start':
        return (f"The answer is somewhere between {lo}, the smallest number, and {hi}, the largest.",
                f"We guess a value and count how many numbers are that or less. We need at least {k}.", STEP)
    if kind == 'guess':
        return (f"Halfway between {lo} and {hi} is {mid}. How many numbers are {mid} or less?",
                note or "Start in the bottom left corner. Up is smaller, right is bigger.", KEY if note else 1.4)
    if kind in ('small', 'big'):
        v = matrix[at[0]][at[1]]
        if kind == 'big':
            right = "Everything to its right is too big as well." if at[1] < len(matrix) - 1 else "Smaller numbers are further up."
            if at[0] == 0:
                return f"{v} is more than {mid}, and this is the top row.", f"There's nowhere left to go, so the count is {count}.", 0.9
            return f"{v} is more than {mid}, so go up.", right, 0.9
        got = e['got']
        what = "It's in the top row, so count 1." if got == 1 else f"Everything above it is small enough too, so count {got}."
        return f"{v} is {mid} or less. {what}", f"That makes {count}. " + ("Go one column to the right." if at[1] < len(matrix) - 1 else "That was the last column."), 0.9
    if kind == 'few':
        return (f"Only {count} number{' is' if count == 1 else 's are'} {mid} or less, and we need {k}.",
                note or f"The answer is bigger than {mid}. Now we look from {lo} to {hi}.", KEY if note else STEP)
    if kind == 'enough':
        there = any(mid in row for row in matrix)
        first = f"{count} numbers are {mid} or less. That's enough, so {mid} stays possible."
        if note:
            return first, note, KEY
        if not there:
            return first, f"But there's no {mid} in the grid. So don't stop here, look for something smaller.", KEY if notes is None else STEP
        return first, f"The answer is {mid} or smaller. Now we look from {lo} to {hi}.", STEP
    return (f"Only {lo} is left, so {lo} is the answer.",
            note or f"It's the smallest value with at least {k} numbers at or below it, and that's always a number in the grid.", END)


def build(problem, subtitle, notes=None):
    matrix, k = problem
    n = len(matrix)
    first, last = matrix[0][0], matrix[-1][-1]
    inside = {x for row in matrix for x in row}
    sc = Scene('#378 Kth Smallest Element in a Sorted Matrix', subtitle, side_width=230)
    legend = [(ACTIVE, 'looking here'), (style('good')[1], 'counted'), (style('window')[1], 'still possible, and in the grid')]
    for e in trace(matrix, k):
        kind, lo, hi, mid = e['kind'], e['lo'], e['hi'], e['mid']
        cells = [[{'label': v, 'style': 'good' if kind == 'done' and v == lo else 'plain' if kind in ('start', 'guess', 'done') else
                   'active' if (r, c) == e['at'] else 'good' if (r, c) in e['counted'] else 'muted' if (r, c) in e['out'] else 'plain'}
                  for c, v in enumerate(row)] for r, row in enumerate(matrix)]
        values = list(range(first, last + 1))
        st = {i: 'muted' if not lo <= v <= hi else 'good' if kind == 'done' else 'window' if v in inside else 'plain' for i, v in enumerate(values)}
        rows = [(str(g), c, 'good' if c >= k else 'bad') for g, c in e['tries']]
        cap, sub, hold = words(e, matrix, k, notes)
        sc.frame([GridView(cells, bridges=False, cell=min(54, 216 // n)),
                  TextView(['values it could be:'], size=14),
                  ArrayView(values, styles=st, pointers={'guess': mid - first} if mid is not None else {}, cell=min(35, 620 // len(values) - 5),
                            indices=False)], cap, sub, hold,
                 side=MapView(rows, f'We need {k}', headers=('guess', 'or less'), empty='(no guesses yet)'),
                 counters={'answer': lo} if kind == 'done' else {'counted': e['count'] or 0}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for args, want in SAMPLES:                                 # both shortcuts pass both samples
        assert sort_all(*args) == row_and_column(*args) == forgetful_heap(*args) == want
    assert sort_all(*HARD_ORDER) == 9 and row_and_column(*HARD_ORDER) == 1
    assert sort_all(*HARD_TWICE) == 4 and forgetful_heap(*HARD_TWICE) == 2
    return [
        (build(HARD_ORDER, 'k = 9. Hard example: the rows overlap, so this is far from one sorted list.', NOTES_ORDER),
         "The first column is full of small numbers. Turning 9 into a row and a column passes both samples, but here it gives 1. The "
         "answer is 9."),
        (build(HARD_TWICE, 'k = 9. Hard example: negative numbers, and several that are equal.', NOTES_TWICE),
         "Some numbers are negative and some are equal. A heap that forgets which cells it has seen passes both samples, but here it "
         "gives 2. The answer is 4."),
    ]


def main():
    args = cli()
    sc = build(GRID, 'k = 8. Rows and columns are sorted. Find the number in place 8.')
    finish(sc, 378, "Watch the guess 14: exactly eight numbers are 14 or less, but there's no 14 in the grid, so the search goes on.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
