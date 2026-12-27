#!/usr/bin/env python3
"""#1293 Shortest Path in a Grid with Obstacles Elimination: come back if you've got more left.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

STYLES['dark'] = ('#39424e', '#2a3038', '#ffffff')                # an obstacle

MAIN, K = [[0, 0, 0], [1, 1, 0], [0, 0, 0], [0, 1, 1], [0, 0, 0]], 1   # LeetCode example 1
SAMPLES = [(MAIN, K, 6), ([[0, 1, 1], [1, 1, 1], [1, 0, 0]], 1, -1)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, square, removals left), or by the kind of step alone, and hold the frame.
# 1) One "visited" mark for each square.
HARD_WALL, K_WALL = [[0, 0, 0], [1, 1, 0], [0, 0, 0], [0, 1, 1], [1, 1, 1], [0, 0, 0]], 1
NOTES_WALL = {
    'start': "Row 4 is a wall from side to side. The only removal has to be spent there, and nowhere else.",
    ('enter', (1, 0), 0): "This saves a lot of steps. But whoever goes on from here can't break the wall in row 4.",
    ('take', (3, 0), 0): "The quick one is stuck in front of the wall, with nothing left.",
    ('back', (2, 1), 1): "Mark only the square, and this one is turned away here. Then nobody is left who could break the wall, and you'd return -1.",
    ('back', (3, 0), 1): "Four steps later than the first visitor, but with one removal left. That's the one we need.",
    'done': "The way around the first wall is longer, and it's the only one that works.",
}
# 2) Taking away the best single obstacle, k times.
HARD_THICK, K_THICK = [[0, 0, 0], [1, 1, 1], [1, 1, 1], [0, 0, 0]], 2
NOTES_THICK = {
    'start': "This wall is two squares thick. Taking away one obstacle, whichever it is, doesn't open a way.",
    ('enter', (1, 0), 1): "Now this square is one removal deep in the wall. We don't have to know yet if that's a good idea.",
    ('enter', (2, 0), 0): "The second removal, and that's the one that makes the first one useful.",
    'done': "Look for the best single obstacle first, and none of them helps. You'd give up and return -1.",
}


def plain(grid):
    """The shortest way without removing anything (None if there isn't any)."""
    m, n, dist = len(grid), len(grid[0]), {(0, 0): 0}
    queue = deque(dist)
    while queue:
        r, c = queue.popleft()
        for q in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= q[0] < m and 0 <= q[1] < n and not grid[q[0]][q[1]] and q not in dist:
                dist[q] = dist[r, c] + 1
                queue.append(q)
    return dist.get((m - 1, n - 1))


def without(grid, squares):
    return [[0 if (r, c) in squares else v for c, v in enumerate(row)] for r, row in enumerate(grid)]


def by_removing(grid, k):
    """The slow, certain answer: really take away every choice of k obstacles, and search each time."""
    ones = [(r, c) for r, row in enumerate(grid) for c, v in enumerate(row) if v]
    ways = [plain(without(grid, pick)) for pick in combinations(ones, min(k, len(ones)))]
    return min((w for w in ways if w is not None), default=-1)


def one_mark(grid, k):
    """First attempt 1: BFS that marks each square, and never goes back there."""
    m, n = len(grid), len(grid[0])
    seen, queue = {(0, 0)}, deque([(0, 0, k, 0)])
    while queue:
        r, c, left, steps = queue.popleft()
        if (r, c) == (m - 1, n - 1):
            return steps
        for a, b in ((r, c + 1), (r + 1, c), (r, c - 1), (r - 1, c)):
            if 0 <= a < m and 0 <= b < n and (a, b) not in seen and left >= grid[a][b]:
                seen.add((a, b))
                queue.append((a, b, left - grid[a][b], steps + 1))
    return -1


def best_single(grid, k):
    """First attempt 2: take away the obstacle that helps most, k times."""
    far = 10 ** 9
    length = lambda g: far if plain(g) is None else plain(g)
    for _ in range(k):
        ones = [(r, c) for r, row in enumerate(grid) for c, v in enumerate(row) if v]
        pick = min(ones, key=lambda q: length(without(grid, {q})), default=None)
        if pick is None or length(without(grid, {pick})) >= length(grid):
            break
        grid = without(grid, {pick})
    return -1 if plain(grid) is None else plain(grid)


def trace(grid, k):
    events = []
    st = dict(best=(), queue=(), steps=0)
    came = {}

    def rec(kind, **kw):
        events.append(dict(kind=kind, best=[list(row) for row in st['best']], queue=list(st['queue']), steps=st['steps'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def shortestPath(self, grid: list[list[int]], k: int) -> int:
            m, n = len(grid), len(grid[0])
            if k >= m + n - 3:
                return m + n - 2

            best = [[-1] * n for _ in range(m)]
            best[0][0] = k
            queue = deque([(0, 0, k)])
            steps = 0
            st.update(best=best, queue=queue)                    # display only
            rec('start')
            while queue:
                for _ in range(len(queue)):
                    r, c, left = queue.popleft()
                    st['steps'] = steps                          # display only
                    if (r, c) != (m - 1, n - 1):                 # display only
                        rec('take', at=(r, c), left=left)
                    mine = events[-1]                            # display only
                    if r == m - 1 and c == n - 1:
                        way = [(r, c, left)]                     # display only
                        while way[-1] in came:                   # display only
                            way.append(came[way[-1]])            # display only
                        try:                                     # so the last step is tied to the return line
                            return steps
                        finally:
                            rec('done', at=(r, c), left=left, way=way[::-1])
                    for a, b in ((r, c + 1), (r + 1, c), (r, c - 1), (r - 1, c)):
                        if a < 0 or a >= m or b < 0 or b >= n:
                            continue
                        rest = left - grid[a][b]
                        if rest > best[a][b]:
                            old = best[a][b]                     # display only
                            best[a][b] = rest
                            queue.append((a, b, rest))
                            came[a, b, rest] = (r, c, left)      # display only
                            mine['news'] = True                  # display only
                            rec('enter' if old < 0 else 'back', at=(a, b), left=rest, old=old, origin=(r, c), broke=grid[a][b])
                steps += 1
            return -1

    answer = Solution().shortestPath(grid, k)
    assert answer == by_removing(grid, k) and events[-1]['kind'] == 'done'
    return events


def words(e, k, note, seen):
    kind = e['kind']
    if kind == 'start':
        return f"Start at (0,0) with {k} removal{'s' * (k != 1)} left. No other square has a number yet.", note or "A number on a square is the most removals that anybody had left there.", KEY
    (r, c), left = e['at'], e['left']
    if kind == 'done':
        return f"The goal comes out of the queue after {e['steps']} steps. That's the answer.", note or "Everybody who's still waiting has walked at least as far.", END
    if kind == 'take':
        tail = '' if e.get('news') else " Nothing new from here."
        why = '' if e.get('news') or 'dead' in seen else "Going back would mean coming with no more than what's written there already."
        return f"After {e['steps']} step{'s' * (e['steps'] != 1)}, take ({r},{c}) with {left} left.{tail}", note or why, KEY if note or why else STEP * 0.7
    if kind == 'enter':
        if e['broke']:
            return f"({r},{c}) is an obstacle. Remove it, and {left} {'is' if left == 1 else 'are'} left.", note or ("It's one step like any other. Only the number goes down." if 'broke' not in seen else ''), KEY if note or 'broke' not in seen else STEP
        return f"({r},{c}) is new. Write down the {left}, and put it into the queue.", note, KEY if note else STEP * 0.8
    return f"Somebody was at ({r},{c}) before, with {e['old']} left. We come with {left}, so we go in again.", note or "More left means that there may be ways that the first visitor couldn't take.", KEY


def build(grid, k, subtitle, notes=None):
    m, n = len(grid), len(grid[0])
    sc = Scene('#1293 Shortest Path in a Grid with Obstacles Elimination', subtitle, height=260 + 66 * m, side_width=300)
    notes, seen = notes or {}, set()
    for e in trace(grid, k):
        kind, at = e['kind'], e.get('at')
        note = notes.get(kind) or notes.get((kind, at, e.get('left')), '')
        way = {(r, c) for r, c, _ in e.get('way', [])}
        cells = [[{'style': 'good' if (r, c) in way else ('bad' if grid[r][c] else 'window') if e['best'][r][c] >= 0 else 'dark' if grid[r][c] else 'plain',
                   'label': str(e['best'][r][c]) if e['best'][r][c] >= 0 else ''} for c in range(n)] for r in range(m)]
        rings = [(e['origin'], CURSOR, 3)] if 'origin' in e else []
        rings += [(at, ACTIVE, 5)] if at else []
        cap, sub, hold = words(e, k, note, seen)
        seen.add(kind)
        if kind == 'take' and not e.get('news'):
            seen.add('dead')
        if e.get('broke'):
            seen.add('broke')
        rows = [(f'({r},{c})', f'{left} left', 'active' if kind in ('enter', 'back') and i == len(e['queue']) - 1 else None) for i, (r, c, left) in enumerate(e['queue'])]
        legend = ([(style('good')[1], 'the way'), (style('window')[1], 'also reached')] if kind == 'done' else
                  [(ACTIVE, 'this square'), (CURSOR, 'where we come from'), ('#39424e', 'obstacle'), (style('bad')[1], 'removed obstacle')])
        sc.frame(GridView(cells, outlines=rings, bridges=False, cell=54), cap, sub, hold, legend=legend,
                 side=MapView(rows, 'Queue, first on top', headers=('square', 'removals'), empty='(empty)'), counters={'steps': e['steps']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for grid, k, want in SAMPLES:                                # both first attempts pass LeetCode's examples
        assert by_removing(grid, k) == one_mark(grid, k) == best_single(grid, k) == want
    assert by_removing(HARD_WALL, K_WALL) == 11 and one_mark(HARD_WALL, K_WALL) == -1
    assert by_removing(HARD_THICK, K_THICK) == 5 and best_single(HARD_THICK, K_THICK) == -1
    return [
        (build(HARD_WALL, K_WALL, 'Hard example: LeetCode example 1 with one more wall in row 4, and k = 1. Answer: 11.', NOTES_WALL),
         "Mark every square that you've seen, as in a normal search. That passes both of LeetCode's examples. Here, somebody who has nothing left marks the squares in front of "
         "the wall first. The one who could break the wall is turned away, and you'd return -1."),
        (build(HARD_THICK, K_THICK, 'Hard example: a wall that is two squares thick, and k = 2. Answer: 5.', NOTES_THICK),
         "Take away the obstacle that helps most, then look for the next one. That passes both of LeetCode's examples, too, because k is 1 there. Here, no single obstacle "
         "opens a way, so you'd return -1."),
    ]


def main():
    args = cli()
    sc = build(MAIN, K, 'LeetCode example 1: 5 rows, 3 columns, k = 1. From the top left to the bottom right.')
    finish(sc, 1293, "The number on a square is the most removals that anybody had left there. Only somebody who has more left may go in again.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
