#!/usr/bin/env python3
"""#1284 Minimum Number of Flips to Convert Binary Matrix to Zero Matrix: breadth-first search over whole boards.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. On the left is the board that's taken from the queue, on the
right the board after a flip. Flips that lead to a board we've seen are shown only once.
"""
import os
import sys
from collections import deque
from itertools import combinations, permutations
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[0, 0], [0, 1]]                                          # LeetCode example 1
SAMPLES = [(MAIN, 3), ([[0]], 0), ([[1, 0, 0], [1, 0, 0]], -1)]

# Hard examples (interactive page only), each breaking a plausible first attempt.
# 1) Go through all sets of cells and stop at the first one that works. Passes all three of LeetCode's examples.
HARD_FIRST = [[1, 1, 0], [0, 0, 1]]
DONE_FIRST = "Go through all sets of cells and stop at the first one that works, and you'd return 4. The search checks fewer flips first."
# 2) Always make the flip that leaves the fewest ones.
HARD_WORSE = [[0, 0, 0], [1, 0, 1]]
DONE_WORSE = "Always go for the fewest ones, and you'd run in circles. Every way to zero passes a board with three ones or more."


def cross(h, w, r, c):
    """The cells that change when (r, c) is flipped."""
    return [(a, b) for a, b in ((r, c), (r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)) if 0 <= a < h and 0 <= b < w]


def flipped(grid, spots):
    grid = [list(row) for row in grid]
    for r, c in spots:
        for a, b in cross(len(grid), len(grid[0]), r, c):
            grid[a][b] ^= 1
    return grid


def ones(grid):
    return sum(map(sum, grid))


def by_sets(grid):
    """The slow, certain answer: every set of cells, small sets first."""
    spots = [(r, c) for r in range(len(grid)) for c in range(len(grid[0]))]
    return next((k for k in range(len(spots) + 1) for q in combinations(spots, k) if not ones(flipped(grid, q))), -1)


def first_set(grid):
    """The first attempt: count through the sets of cells, and stop at the first one that works."""
    spots = [(r, c) for r in range(len(grid)) for c in range(len(grid[0]))]
    sets = ([p for x, p in enumerate(spots) if q >> x & 1] for q in range(1 << len(spots)))
    return next((len(q) for q in sets if not ones(flipped(grid, q))), -1)


def fewest_ones(grid):
    """The first attempt: always make the flip that leaves the fewest ones. After 2^cells flips, it's going in circles."""
    spots = [(r, c) for r in range(len(grid)) for c in range(len(grid[0]))]
    for k in range(1 << len(spots)):
        if not ones(grid):
            return k
        grid = min((flipped(grid, [p]) for p in spots), key=ones)
    return -1


def trace(mat):
    events, back, now = [], {}, {}

    def rec(kind, **kw):
        events.append(dict(kind=kind, **now, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minFlips(self, mat: List[List[int]]) -> int:
            m, n = len(mat), len(mat[0])
            total = m * n

            start = 0
            for r in range(m):
                for c in range(n):
                    if mat[r][c]:
                        start |= 1 << (r * n + c)
            now.update(board=start, flips=0, waiting=1)         # display only
            back[start] = None                                  # display only
            rec('start')

            if start == 0:
                return 0

            flip_masks = []
            for i in range(total):
                r, c = divmod(i, n)
                mask = 1 << i
                for dr, dc in ((0,1),(0,-1),(1,0),(-1,0)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < m and 0 <= nc < n:
                        mask |= 1 << (nr * n + nc)
                flip_masks.append(mask)

            visited = {start}
            queue = deque([start])
            steps = 0

            while queue:
                steps += 1
                for _ in range(len(queue)):
                    state = queue.popleft()
                    now.update(board=state, flips=steps, waiting=len(queue))    # display only
                    rec('take')
                    for mask in flip_masks:
                        nxt = state ^ mask
                        spot = flip_masks.index(mask)           # display only
                        back.setdefault(nxt, (state, spot))     # display only
                        if nxt in visited: rec('seen', to=nxt, spot=spot)       # display only
                        if nxt == 0:
                            rec('zero', to=nxt, spot=spot)
                            try:                                # so the last step is tied to the return line
                                return steps
                            finally:
                                rec('done', back=dict(back))
                        if nxt not in visited:
                            visited.add(nxt)
                            queue.append(nxt)
                            now.update(waiting=len(queue))      # display only
                            rec('new', to=nxt, spot=spot)

            return -1

    assert Solution().minFlips(mat) == by_sets(mat) > 0
    return events


class Row(View):
    """Views side by side, each with a small title above it."""

    def __init__(self, views, titles):
        self.views, self.titles = views, titles

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        gap = 34
        w = (x1 - x0 - gap * (len(self.views) - 1)) / len(self.views)
        used = 0
        for k, (v, t) in enumerate(zip(self.views, self.titles)):
            bx = x0 + k * (w + gap)
            p.text((bx + 4, y0 + 8), t, 'bold', 16)
            v.draw(p, (bx, y0 + 30, bx + w, y1))
            used = max(used, v.used + 30)
        self.used = used


def plural(x, word):
    return f"{x} {word}{'' if x == 1 else 's'}"


def build(grid, subtitle, done_note=None):
    h, w = len(grid), len(grid[0])
    sc = Scene('#1284 Flips to a Zero Matrix: search from board to board', subtitle, side_width=250)
    legend = [(style('gold')[1], 'a one'), (ACTIVE, 'the cell we flip'), (style('good')[1], 'all zeros')]
    size = 84 if w == 2 else 62
    bit = lambda v, r, c: v >> (r * w + c) & 1
    text = lambda v: ' / '.join(''.join(str(bit(v, r, c)) for c in range(w)) for r in range(h))

    def board(v, ring=None, looks=None, all_good=False):
        cells = [[dict(style='good' if all_good else (looks or {}).get((r, c)) or ('gold' if bit(v, r, c) else 'plain'), label=str(bit(v, r, c))) for c in range(w)] for r in range(h)]
        return GridView(cells, outlines=[(q, ACTIVE, 4) for q in ring or []], bridges=False, cell=size)

    empty = lambda: GridView([[dict(style='muted', label='') for _ in range(w)] for _ in range(h)], bridges=False, cell=size)
    found, told_seen, rounds = {}, False, set()
    for e in trace(grid):
        k, v = e['kind'], e['board']
        if k == 'start':
            found[v] = 0
        if k == 'new':
            found[e['to']] = e['flips']
        spot = divmod(e['spot'], w) if 'spot' in e else None
        per_round = {}
        for q in found.values():
            per_round[q] = per_round.get(q, 0) + 1
        side = MapView([(plural(q, 'flip'), plural(x, 'board'), 'window' if q == e['flips'] else None) for q, x in per_round.items()], 'Boards we know', headers=('after', 'how many'))
        count = {'queue': e['waiting']}
        if k == 'start':
            sc.frame([Row([board(v), empty()], ['The board', 'After a flip'])], "A flip changes a cell and its neighbors above, below, left and right. How many flips until everything is 0?",
                     f"{'There is a single 1' if ones(grid) == 1 else f'There are {ones(grid)} ones'}. That tells us nothing about the number of flips.", 3.8, side=side, legend=legend, counters=count)
        elif k == 'take':
            new_round = e['flips'] not in rounds
            rounds.add(e['flips'])
            sc.frame([Row([board(v), empty()], ['Now', 'After a flip'])],
                     f"Round {e['flips']}: from every board with {plural(e['flips'] - 1, 'flip')}, make one more." if new_round else f"Next in the queue: another board after {plural(e['flips'] - 1, 'flip')}.",
                     f"First in the queue: {text(v)}." if new_round and e['flips'] > 1 else '', 2.0 if new_round else 1.0, side=side, legend=legend, counters=count)
        elif k == 'seen':
            if told_seen:
                continue
            told_seen = True
            sc.frame([Row([board(v, [spot]), board(e['to'], [spot])], ['Now', 'After a flip'])], f"Flip row {spot[0]}, column {spot[1]}: we've seen this board before, so we skip it.",
                     "The same flip twice does nothing. From now on, we leave such steps out here.", 2.4, side=side, legend=legend, counters=count)
        elif k == 'new':
            a, b = ones([[bit(v, r, c) for c in range(w)] for r in range(h)]), ones([[bit(e['to'], r, c) for c in range(w)] for r in range(h)])
            first = len(found) == 2
            sc.frame([Row([board(v, [spot]), board(e['to'], [spot])], ['Now', 'After a flip'])], f"Flip row {spot[0]}, column {spot[1]}: a new board, with {'a single 1' if b == 1 else f'{b} ones'}.",
                     f"That's {'more than' if b > a else 'fewer than' if b < a else 'as many as'} before, but we don't judge. The board goes to the end of the queue." if first else '', 2.4 if first else 1.1, side=side, legend=legend, counters=count)
        elif k == 'zero':
            sc.frame([Row([board(v, [spot]), board(0, [spot], all_good=True)], ['Now', 'After a flip'])], f"Flip row {spot[0]}, column {spot[1]}: everything is 0. That's flip number {e['flips']}, and we can stop.",
                     "All boards with fewer flips have been checked already. So there's no shorter way.", KEY, side=side, legend=legend, counters=count)
        else:
            way, at = [], 0
            while e['back'][at]:
                at, q = e['back'][at]
                way.append(divmod(q, w))
            assert len(way) == e['flips'] and not ones(flipped(grid, way))
            start = sum(x << (r * w + c) for r, row in enumerate(grid) for c, x in enumerate(row))
            spots = sorted(way)
            sc.frame([Row([board(start, spots), board(0, all_good=True)], ['Flip the marked cells', 'All zeros'])], f"The answer is {e['flips']}. Flip the marked cells, in any order.",
                     done_note or "A single 1, and still three flips. The first one makes the board look worse, and only the last one clears it.", END, side=side, legend=legend, counters=count)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for grid, want in SAMPLES:                                  # stopping at the first set passes all three examples
        assert by_sets(grid) == first_set(grid) == want
    assert by_sets(HARD_FIRST) == 2 and first_set(HARD_FIRST) == 4
    assert by_sets(HARD_WORSE) == 3 and fewest_ones(HARD_WORSE) == -1
    spots = [(r, c) for r in range(2) for c in range(3)]
    ways = [q for q in permutations(spots, 3) if not ones(flipped(HARD_WORSE, q))]
    assert ones(HARD_WORSE) == 2 and all(max(ones(flipped(HARD_WORSE, q[:k])) for k in range(4)) >= 3 for q in ways)
    return [
        (build(HARD_FIRST, 'Hard example: [[1,1,0],[0,0,1]]. Several sets of cells work, and they have different sizes. Answer: 2.', DONE_FIRST),
         "The order of the flips doesn't matter, so you could go through all sets of cells and stop at the first one that works. That passes all three of LeetCode's examples. "
         "Here, four different sets work. The first one that you'd find has 4 cells, and the smallest one has only 2."),
        (build(HARD_WORSE, 'Hard example: [[0,0,0],[1,0,1]]. It has to get worse before it gets better. Answer: 3.', DONE_WORSE),
         "Always make the flip that leaves the fewest ones. That's a natural first idea, and here it goes in circles and never gets to zero. "
         "The right answer is 3. LeetCode's first example is a small version of the same trap."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: [[0,0],[0,1]]')
    finish(sc, 1284, "Every step is a whole board. The search spreads out one flip at a time, so the first time it sees only zeros is the shortest way.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
