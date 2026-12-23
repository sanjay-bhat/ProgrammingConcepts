#!/usr/bin/env python3
"""#329 Longest Increasing Path in a Matrix: ask each square once, and write its answer on it.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from functools import cache
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

STEPS = ((0, 1), (0, -1), (1, 0), (-1, 0))
GRID = [[9, 9, 4], [6, 6, 8], [2, 1, 1]]              # LeetCode example 1
SAMPLES = [(GRID, 4), ([[3, 4, 5], [3, 2, 6], [2, 2, 1]], 4), ([[1]], 1)]

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# Notes are keyed by (kind, square) or by kind, replace the second caption line and hold the frame.
# 1) Always climbing to the smallest bigger neighbour.
HARD_FORK = [[1, 7, 6, 7], [8, 4, 5, 8], [3, 2, 1, 1]]
NOTES_FORK = {
    ('enter', (2, 1)): "Two ways up: a 3 on the left and a 4 above. The smaller step looks better. Is it?",
    ('hit', (2, 1), (2, 0)): "The 3 only leads to an 8, and that's the end. Climbing slowly didn't help.",
    ('hit', (2, 1), (1, 1)): "The bigger step was the better one. From the 4 you can go on to 5, 6, 7 and 8.",
    'done': "Always take the smallest step up and you'd find 4. The 2 has to go to the 4, not to the 3.",
}
# 2) Filling in the grid row by row, once forwards and once backwards.
HARD_SNAKE = [[1, 2, 3, 4], [8, 7, 6, 5], [9, 10, 11, 12], [16, 15, 14, 13]]
NOTES_SNAKE = {
    ('enter', (3, 0)): "This is the end of the snake. Sixteen calls are open, and not one of them has an answer yet.",
    ('back', (3, 1), (3, 0)): "Now the answers come back one at a time, each one bigger by 1.",
    'done': "Go over the grid once forwards and once backwards and you'd get 10. This walk turns too often for two passes.",
}


def by_height(grid):
    """The answer worked out another way: go through the squares from the highest down."""
    m, n, best = len(grid), len(grid[0]), {}
    for v, i, j in sorted(((grid[i][j], i, j) for i in range(m) for j in range(n)), reverse=True):
        best[i, j] = 1 + max((best[i + a, j + b] for a, b in STEPS if (i + a, j + b) in best and grid[i + a][j + b] > v), default=0)
    return max(best.values())


def smallest_step(grid):
    """The first attempt that always climbs to the smallest bigger neighbour."""
    m, n, best = len(grid), len(grid[0]), 0
    for i in range(m):
        for j in range(n):
            x, y, length = i, j, 1
            while up := [(grid[x + a][y + b], x + a, y + b) for a, b in STEPS
                         if 0 <= x + a < m and 0 <= y + b < n and grid[x + a][y + b] > grid[x][y]]:
                _, x, y = min(up)
                length += 1
            best = max(best, length)
    return best


def two_passes(grid):
    """The first attempt that fills in the grid row by row, forwards and then backwards."""
    m, n = len(grid), len(grid[0])
    best = [[1] * n for _ in grid]
    order = [(i, j) for i in range(m) for j in range(n)]
    for i, j in order + order[::-1]:
        for a, b in STEPS:
            if 0 <= i + a < m and 0 <= j + b < n and grid[i + a][j + b] > grid[i][j]:
                best[i][j] = max(best[i][j], 1 + best[i + a][j + b])
    return max(map(max, best))


def trace(matrix):
    events, known, open_, bests = [], {}, [], {}

    def rec(kind, sq=None, **kw):
        events.append(dict(kind=kind, sq=sq, known=dict(known), open=list(open_), bests=dict(bests), **kw))

    def watched(fn):
        def ask(i, j):
            if (i, j) in known and not open_:                   # the sweep reached a finished square
                rec('skip', (i, j))
            return fn(i, j)
        return ask

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def longestIncreasingPath(self, matrix: list[list[int]]) -> int:
            m, n = len(matrix), len(matrix[0])
            rec('start')

            @cache
            def dfs(i: int, j: int) -> int:
                best = 1
                open_.append((i, j))                            # display only
                bests[i, j] = best                              # display only
                rec('enter', (i, j))
                for di, dj in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                    ni, nj = i + di, j + dj
                    if 0 <= ni < m and 0 <= nj < n and matrix[ni][nj] > matrix[i][j]:
                        old, was = best, (ni, nj) in known      # display only
                        best = max(best, 1 + dfs(ni, nj))
                        bests[i, j] = best                      # display only
                        rec('hit' if was else 'back', (i, j), up=(ni, nj), old=old, best=best)
                known[i, j] = best                              # display only
                open_.pop()                                     # display only
                try:                                            # so the step is tied to the return line
                    return best
                finally:
                    rec('store', (i, j), best=best)

            dfs = watched(dfs)                                  # display only
            try:                                                # so the step is tied to the return line
                return max(dfs(i, j) for i in range(m) for j in range(n))
            finally:
                rec('done', best=max(known.values()))

    assert Solution().longestIncreasingPath(matrix) == by_height(matrix)
    return events


def best_walk(grid, known):
    sq = max(known, key=known.get)
    walk = [sq]
    while known[sq] > 1:
        i, j = sq
        sq = next((i + a, j + b) for a, b in STEPS if known.get((i + a, j + b)) == known[i, j] - 1
                  and grid[i + a][j + b] > grid[i][j])
        walk.append(sq)
    return walk


def words(e, grid, notes):
    k, sq = e['kind'], e['sq']
    val = lambda s: grid[s[0]][s[1]]
    key = (k, sq, e['up']) if 'up' in e else (k, sq)
    note = (notes or {}).get(k if k == 'done' else key)
    if k == 'start':
        return ("For every square, ask: if I start here, how many squares can I visit going only uphill?",
                "The answer for a square never changes, so we'll write it down.", STEP)
    if k == 'skip':
        return (f"The {val(sq)} already has its answer: {e['known'][sq]}. Move on.", "", QUICK)
    if k == 'enter':
        i, j = sq
        ups = [val((i + a, j + b)) for a, b in STEPS if 0 <= i + a < len(grid) and 0 <= j + b < len(grid[0])
               and grid[i + a][j + b] > val(sq)]
        cap = (f"Start at the {val(sq)}." if len(e['open']) == 1 else f"Now ask the {val(sq)}.")
        if not ups:
            return cap + " None of its neighbours is bigger.", note or "So a walk that starts here is 1 square long.", KEY if note else STEP
        w = f"One neighbour is bigger: the {ups[0]}." if len(ups) == 1 else f"{['', '', 'Two', 'Three', 'Four'][len(ups)]} neighbours are bigger: {', '.join(map(str, ups[:-1]))} and {ups[-1]}."
        return cap + ' ' + w, note or "Its answer is 1 more than the best of theirs.", KEY if note else 1.0
    if k in ('hit', 'back'):
        up, got = val(e['up']), e['known'][e['up']]
        better = e['best'] > e['old']
        tail = (f"So the {val(sq)} can do {got + 1}." if better else
                f"That would make {got + 1}, and we already have {e['old']}.")
        if k == 'hit':
            first = notes is None and got > 1 and better
            return (f"The {up} has its answer already: {got}. {tail}", note or ("We only read it. Nothing above it is explored again." if better else "Keep the better one."),
                    KEY if note or first else 1.0)
        return f"Back at the {val(sq)}. The {up} said {got}. {tail}", note or "", KEY if note else 0.9
    if k == 'store':
        return (f"Write {e['best']} on the {val(sq)}. It's final.", "", 0.8)
    walk = [val(s) for s in best_walk(grid, e['known'])]
    return (f"The largest answer is {e['best']}: {', '.join(map(str, walk))}.",
            note or "Every square was worked out once, and looked at its four neighbours once.", END)


def build(grid, subtitle, notes=None):
    sc = Scene('#329 Longest Increasing Path: write each answer down', subtitle, side_width=290)
    legend = [(ACTIVE, 'waiting for an answer'), (style('window')[1], 'answer written down'), (style('good')[1], 'the longest walk')]
    for e in trace(grid):
        k, sq = e['kind'], e['sq']
        walk = best_walk(grid, e['known']) if k == 'done' else []
        cells = [[{'label': v, 'style': 'good' if (i, j) in walk else 'window' if (i, j) in e['known'] else
                   'active' if (i, j) in e['open'] else 'plain',
                   'sub': f"answer {e['known'][i, j]}" if (i, j) in e['known'] else f"best {e['bests'][i, j]}" if (i, j) in e['open'] else ''}
                  for j, v in enumerate(row)] for i, row in enumerate(grid)]
        rings = [(sq, CURSOR if k == 'skip' else ACTIVE, 4)] if sq else []
        if 'up' in e:
            rings.append((e['up'], style('window')[1], 5))
        stack = [f'({i},{j}) is {grid[i][j]}, best {e["bests"][i, j]}' for i, j in e['open']]
        cap, sub, hold = words(e, grid, notes)
        sc.frame(GridView(cells, outlines=rings, bridges=False, cell=86 if len(grid) < 4 else None), cap, sub, hold,
                 side=StackView(stack, 'Open calls', empty='(none open)'),
                 counters={'longest': e['best'] if k == 'done' else max(e['known'].values(), default=0)}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for grid, want in SAMPLES:                                 # both shortcuts pass all three samples
        assert by_height(grid) == smallest_step(grid) == two_passes(grid) == want
    assert by_height(HARD_FORK) == 7 and smallest_step(HARD_FORK) == 4
    assert by_height(HARD_SNAKE) == 16 and two_passes(HARD_SNAKE) == 10
    return [
        (build(HARD_FORK, 'Hard example: the smallest step up leads to a dead end.', NOTES_FORK),
         "At the 2 there are two ways up. Always taking the smallest step passes all three samples, but here it walks into a dead end "
         "and finds 4 squares. The answer is 7."),
        (build(HARD_SNAKE, 'Hard example: one walk winds through all 16 squares.', NOTES_SNAKE),
         "One long walk that keeps turning round, with 16 calls open at once. Filling in the grid once forwards and once backwards "
         "passes all three samples, but here it gives 10. The answer is 16."),
    ]


def main():
    args = cli()
    sc = build(GRID, 'Step up, down, left or right, but only onto a bigger number. How many squares can one walk visit?')
    finish(sc, 329, "Watch the 2 in the bottom row: the 6 above it already has its answer, so the 2 just reads it and adds 1.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
