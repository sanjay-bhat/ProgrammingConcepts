#!/usr/bin/env python3
"""#1329 Sort the Matrix Diagonally: row minus column names the diagonal.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import defaultdict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[3, 3, 1, 1], [2, 2, 1, 2], [1, 1, 1, 2]]                # LeetCode example 1
SAMPLES = [(MAIN, [[1, 1, 1, 1], [1, 2, 2, 2], [1, 2, 3, 3]]),
           ([[11, 25, 66, 1, 69, 7], [23, 55, 17, 45, 15, 52], [75, 31, 36, 44, 58, 8], [22, 27, 33, 25, 68, 4], [84, 28, 14, 11, 5, 50]],
            [[5, 17, 4, 1, 52, 7], [11, 11, 25, 45, 8, 69], [14, 23, 25, 44, 58, 15], [22, 27, 31, 36, 50, 66], [84, 28, 75, 33, 55, 68]])]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, row or diagonal, column), or by 'start' / 'done', and hold the frame.
# 1) A set for each diagonal, so that the same number only counts once.
HARD_TWICE = [[3, 8, 5], [6, 3, 8], [4, 2, 1]]
NOTES_TWICE = {
    'start': "In LeetCode's examples, no diagonal has the same number twice. Here, two of them do.",
    ('collect', 1, 1): "Now diagonal 0 has two 3s. A set would only keep one of them.",
    ('write', 2, 2): "Diagonal 0 needs a third number here. A set would have run out: it only holds 1 and 3.",
    'done': "With sets, you'd run out of numbers in the last row, and the program would crash.",
}
# 2) As many lists as a wide matrix needs.
HARD_TALL = [[5, 9], [6, 7], [8, 4], [2, 3]]
NOTES_TALL = {
    'start': "4 rows, but only 2 columns. Both of LeetCode's examples are wider than they're tall.",
    ('collect', 3, 0): "Row minus column is 3 here. Prepare 2 lists per column, so 4 in total, and minus 1 and 3 would land in the same one.",
    ('write', 0, 1): "The 9 is alone on its diagonal, so it stays. Share a list with the 2 at the bottom left, and the 2 would end up here.",
    'done': "With too few lists, the 9 and the 2 would trade places, although they're on different diagonals.",
}


def by_swapping(mat):
    """The slow, certain answer: swap neighbors on a diagonal until nothing changes."""
    a = [list(r) for r in mat]
    changed = True
    while changed:
        changed = False
        for i in range(len(a) - 1):
            for j in range(len(a[0]) - 1):
                if a[i][j] > a[i + 1][j + 1]:
                    a[i][j], a[i + 1][j + 1] = a[i + 1][j + 1], a[i][j]
                    changed = True
    return a


def with_sets(mat):
    """First attempt 1: a set for each diagonal. None if it runs out of numbers."""
    d = defaultdict(set)
    for i, row in enumerate(mat):
        for j, x in enumerate(row):
            d[i - j].add(x)
    left = {q: sorted(s) for q, s in d.items()}
    try:
        return [[left[i - j].pop(0) for j in range(len(mat[0]))] for i in range(len(mat))]
    except IndexError:
        return None


def too_few_lists(mat):
    """First attempt 2: 2 * n lists. A negative place counts from the end, as Python does it."""
    n = len(mat[0])
    lists = [[] for _ in range(2 * n)]
    for i, row in enumerate(mat):
        for j, x in enumerate(row):
            lists[(j - i) % (2 * n)].append(x)
    for q in lists:
        q.sort()
    return [[lists[(j - i) % (2 * n)].pop(0) for j in range(n)] for i in range(len(mat))]


def trace(mat):
    mat = [list(r) for r in mat]
    want = by_swapping(mat)
    events = []
    st = dict(diags={}, idx={}, seen=0)

    def rec(kind, **kw):
        used = dict(st['idx'])
        if kind == 'write':                                     # the last cell of the row has taken its number too
            used[kw['i'] - kw['j']] = used.get(kw['i'] - kw['j'], 0) + 1
        left = {q: v[used.get(q, 0):] for q, v in st['diags'].items()}
        events.append(dict(kind=kind, mat=[list(r) for r in mat], left=left, seen=st['seen'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def diagonalSort(self, mat: list[list[int]]) -> list[list[int]]:
            m, n = len(mat), len(mat[0])
            diags: dict[int, list[int]] = defaultdict(list)
            st['diags'] = diags                                 # display only
            rec('start')

            for i in range(m):
                for j in range(n):
                    diags[i - j].append(mat[i][j])
                    st['seen'] += 1                             # display only
                    rec('collect', i=i, j=j)

            for key in diags:
                before = list(diags[key])                       # display only
                diags[key].sort()
                if len(before) > 1:                             # display only
                    rec('sort', i=key, j=0, before=before)

            idx: dict[int, int] = defaultdict(int)
            st['idx'] = idx                                     # display only
            for i in range(m):
                for j in range(n):
                    key = i - j
                    mat[i][j] = diags[key][idx[key]]
                    if j == n - 1:                              # display only
                        rec('write', i=i, j=j)
                    idx[key] += 1

            try:                                                # so the step is tied to the return line
                return mat
            finally:
                rec('done')

    assert Solution().diagonalSort(mat) == want
    return events


def say(x):
    return f'minus {-x}' if x < 0 else str(x)


def build(mat, subtitle, notes=None):
    m, n = len(mat), len(mat[0])
    sc = Scene('#1329 Sort the Matrix Diagonally: row minus column', subtitle, side_width=310)
    legend = [(ACTIVE, 'now'), (MUTED, 'same color = same diagonal')]
    look = lambda q: f'region{(q + n - 1) % 10}'
    longest = 0
    for e in trace(mat):
        kind = e['kind']
        i, j = e.get('i', 0), e.get('j', 0)
        note = (notes or {}).get((kind, i, j) if 'i' in e else kind, '')
        cells = [[{'label': e['mat'][r][c], 'style': look(r - c) if r * n + c < e['seen'] else 'plain'} for c in range(n)] for r in range(m)]
        rings = []
        hold = KEY if note else None
        if kind == 'start':
            cap = 'Each diagonal runs down to the right. Sort every one of them on its own.'
            sub, hold = note or "On a diagonal, row and column grow together. So row minus column stays the same.", KEY if note else 3.2
        elif kind == 'collect':
            rings = [((i, j), ACTIVE, 4)]
            q = i - j
            size = len(e['left'][q])
            cap = f"Row {i}, column {j}: {i} - {j} is {say(q)}, so the {e['mat'][i][j]} goes into list {say(q)}."
            sub, hold = note, hold or 0.8
            if not note and size > longest and size in (1, 2):
                sub = 'Each diagonal gets its own list.' if size == 1 else "The same list as one step up and to the left. They're on the same diagonal."
                hold = 2.0 if size == 1 else KEY
            longest = max(longest, size)
        elif kind == 'sort':
            now = e['left'][i]
            rings = [((r, r - i), ACTIVE, 4) for r in range(m) if 0 <= r - i < n]
            cap = f"Sort list {say(i)}: " + ', '.join(map(str, e['before'])) + (' becomes ' + ', '.join(map(str, now)) + '.' if now != e['before'] else ' is in order already.')
            sub, hold = note, hold or 1.4
        elif kind == 'write':
            rings = [((i, c), ACTIVE, 4) for c in range(n)]
            cap = f"Fill row {i}. Each cell takes the front number of its own list."
            sub, hold = note or ("We go through the cells in the same order as before, so each list is used from small to large." if i == 0 else ''), KEY if note or i == 0 else 1.6
        else:
            cap, sub, hold = 'All the lists are used up, and every diagonal goes from small to large.', note, END
        rows = [(say(q).replace('minus ', '-'), ', '.join(map(str, v)) or 'used up', look(q)) for q, v in e['left'].items()]
        sc.frame(GridView(cells, outlines=rings, bridges=False, cell=50), cap, sub, hold,
                 side=MapView(rows, 'One list per diagonal', headers=('row - col', 'numbers')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for mat, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_swapping(mat) == with_sets(mat) == too_few_lists(mat) == want
    assert by_swapping(HARD_TWICE) == [[1, 8, 5], [2, 3, 8], [4, 6, 3]] and with_sets(HARD_TWICE) is None
    assert by_swapping(HARD_TALL) == [[5, 9], [4, 7], [3, 6], [2, 8]] and too_few_lists(HARD_TALL) == [[5, 2], [4, 7], [3, 6], [9, 8]]
    return [
        (build(HARD_TWICE, 'Hard example: mat = [[3,8,5],[6,3,8],[4,2,1]]', NOTES_TWICE),
         "Some sets keep themselves sorted, so why not use one for each diagonal? In both of LeetCode's examples, no diagonal has a number twice, so that passes. "
         "But a set drops the second 3 and the second 8 here, and then there's nothing left to fill the last cells with."),
        (build(HARD_TALL, 'Hard example: mat = [[5,9],[6,7],[8,4],[2,3]]', NOTES_TALL),
         "Say you use an array of 2 lists per column. Both of LeetCode's examples are wider than they're tall, so that's enough. "
         "This matrix is tall and has 5 diagonals, but only 4 lists. In Python, a negative place counts from the end, so two diagonals share one, without any error."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: mat = [[3,3,1,1],[2,2,1,2],[1,1,1,2]]')
    finish(sc, 1329, "Watch row 1, column 1: 1 minus 1 is 0, the same as for the cell one step up and to the left. So both land in the same list.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
