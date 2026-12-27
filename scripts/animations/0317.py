#!/usr/bin/env python3
"""#317 Shortest Distance from All Buildings: one search per building, on land that all earlier ones reached.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. All squares of one ring share a step.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403


def grid_of(s):
    return [[int(x) for x in row] for row in s.split()]


MAIN = grid_of("10201 00000 00100")                    # LeetCode example 1
SAMPLES = [(MAIN, 7), ([[1, 0]], 1), ([[1]], -1)]
# Notes are keyed by (kind of step, building, distance) or by the kind, and hold the frame.
NOTES_MAIN = {
    ('go', 1, 0): "The path from a house to a building is as long as the path back. So we may start at the buildings.",
    ('ring', 1, 1): "They're lowered from 0 to -1 as well, so this walk never steps on them again.",
    ('go', 2, 0): "It only walks on squares that say -1. That's where building A has been.",
    ('ring', 2, 3): "The square below the rock has 3 + 3 now.",
    ('ring', 3, 1): "The square below the rock gets its third number: 3 + 3 + 1 = 7.",
    'done': "It's the only square with 7. Each building walked over the map once, and we never had to search from the empty squares.",
}

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# 1) Count rows plus columns, as the crow flies.
HARD_WALLS = grid_of("12000 02020 02021 00020")
NOTES_WALLS = {
    ('go', 1, 0): "The other building is 4 columns and 2 rows away. As the crow flies, that's 6.",
    ('ring', 1, 6): "Six steps, and we aren't even halfway through the walls.",
    ('ring', 2, 1): "Here the two walks meet: 11 steps from one side, 1 from the other.",
    'done': "Every square on this path has 12, because the path is the only one there is. Rows plus columns would give 6.",
}
# 2) The smallest sum, no matter how many buildings are in it.
HARD_YARD = grid_of("01000 12021 00000")
NOTES_YARD = {
    ('ring', 1, 1): "One of them is in the corner at the top left, in a small yard.",
    ('ring', 2, 1): "The corner has a sum of 2 now. No other square will ever get below that.",
    ('go', 3, 0): "It walks on squares that say -2. The corner says -2, too. But is there a way in?",
    ('end', 3, 0): "The corner still says -2. It has the smallest sum, but this building never got there.",
    'done': "If you took the smallest sum on the map, you'd return 2.",
}


def by_every_square(grid):
    """The slow, certain answer: search from every empty square."""
    rows, cols, best = len(grid), len(grid[0]), -1
    count = sum(v == 1 for row in grid for v in row)
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 0:
                seen, todo, found = {(r, c)}, [(r, c, 0)], []
                for i, j, d in todo:
                    if grid[i][j] == 1:
                        found.append(d)
                        continue
                    for x, y in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                        if 0 <= x < rows and 0 <= y < cols and grid[x][y] != 2 and (x, y) not in seen:
                            seen.add((x, y))
                            todo.append((x, y, d + 1))
                if len(found) == count and (best < 0 or sum(found) < best):
                    best = sum(found)
    return best


def as_the_crow_flies(grid):
    """First attempt 1: rows plus columns, without looking at walls."""
    cells = [(r, c, v) for r, row in enumerate(grid) for c, v in enumerate(row)]
    houses = [(r, c) for r, c, v in cells if v == 1]
    return min((sum(abs(r - a) + abs(c - b) for a, b in houses) for r, c, v in cells if v == 0), default=-1)


def smallest_sum(grid):
    """First attempt 2: add up all walks, and take the smallest sum on the map."""
    rows, cols, total = len(grid), len(grid[0]), {}
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1:
                seen, todo = {(r, c)}, [(r, c, 0)]
                for i, j, d in todo:
                    for x, y in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                        if 0 <= x < rows and 0 <= y < cols and grid[x][y] == 0 and (x, y) not in seen:
                            seen.add((x, y))
                            todo.append((x, y, d + 1))
                            total[x, y] = total.get((x, y), 0) + d + 1
    return min(total.values(), default=-1)


def trace(grid):
    grid = [row[:] for row in grid]
    houses = [(r, c) for r, row in enumerate(grid) for c, v in enumerate(row) if v == 1]
    events, reached, st = [], [], dict(k=0)

    def rec(kind, total, **kw):
        events.append(dict(kind=kind, grid=[row[:] for row in grid], total=[row[:] for row in total], k=st['k'], houses=houses, reached=list(reached), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def shortestDistance(self, grid: list[list[int]]) -> int:
            rows, cols = len(grid), len(grid[0])
            total = [[0] * cols for _ in range(rows)]
            land = 0
            best = -1

            for r in range(rows):
                for c in range(cols):
                    if grid[r][c] != 1:
                        continue
                    best = float('inf')
                    ring = [(r, c)]
                    steps = 0
                    st['k'] += 1                                                   # display only
                    reached.append(0)                                              # display only
                    rec('go', total, land=land, steps=0, at=(r, c), ring=[])
                    while ring:
                        steps += 1
                        next_ring = []
                        for i, j in ring:
                            for x, y in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                                if 0 <= x < rows and 0 <= y < cols and grid[x][y] == land:
                                    grid[x][y] -= 1
                                    total[x][y] += steps
                                    best = min(best, total[x][y])
                                    next_ring.append((x, y))
                        if next_ring:                                              # display only
                            reached[-1] += len(next_ring)                          # display only
                            rec('ring', total, land=land, steps=steps, at=(r, c), ring=list(next_ring), best=best)
                        ring = next_ring
                    if best == float('inf'):
                        return -1
                    land -= 1
                    rec('end', total, land=land, steps=0, at=(r, c), ring=[], best=best)
            try:                                                                   # so this step is tied to the return line
                return best
            finally:
                rec('done', total, land=land, steps=0, at=None, ring=[], best=best)

    before = [row[:] for row in grid]
    assert Solution().shortestDistance(grid) == by_every_square(before) == events[-1]['best']
    return events


def words(e, note):
    kind, k, n = e['kind'], e['k'], len(e['houses'])
    name = 'ABCDE'[k - 1]
    if kind == 'go':
        r, c = e['at']
        return f"Building {name}, at ({r},{c}), starts to walk. It walks on squares that say {e['land']}.", note, KEY if note else STEP + .4
    if kind == 'ring':
        s, m = e['steps'], len(e['ring'])
        return f"{'1 square is' if m == 1 else f'{m} squares are'} {s} step{'' if s == 1 else 's'} away. Add {s} to {'it' if m == 1 else 'each of them'}.", note, KEY if note else STEP - .3
    if kind == 'end':
        return f"Building {name} is done. It got to {e['reached'][-1]} squares, and they all say {e['land']} now.", note or (f"Only these squares are still in the race. The smallest sum there is {e['best']}." if k < n else ''), KEY if note else STEP + .4
    return f"{'Both' if n == 2 else f'All {n}'} buildings are done. The smallest sum that every building is part of is {e['best']}.", note, END


def build(grid, subtitle, notes=None):
    sc = Scene('#317 Shortest Distance from All Buildings', subtitle, side_width=290, height=600)
    notes = notes or {}
    legend = [(ACTIVE, 'this ring'), (style('window')[1], 'reached in this walk'), (style('region4')[1], 'building'), (style('bad')[1], 'out of the race')]
    for e in trace(grid):
        kind, land = e['kind'], e['land']
        now = land if kind in ('end', 'done') else land - 1            # what a square says once this building has been there
        cells = []
        for r, row in enumerate(e['grid']):
            cells.append([])
            for c, v in enumerate(row):
                if v == 1:
                    cell = {'style': 'region4', 'label': 'ABCDE'[e['houses'].index((r, c))], 'sub': 'building'}
                elif v == 2:
                    cell = {'water': True}
                else:
                    t = e['total'][r][c]
                    look = 'active' if (r, c) in e['ring'] else 'window' if v == now and kind != 'go' else 'plain'
                    if v > land or (kind in ('end', 'done') and v > now):
                        look = 'bad'
                    if kind == 'done':
                        look = 'good' if v == now and t == e['best'] else 'bad' if v > now else 'plain'
                    cell = {'style': look, 'label': str(t) if t else '', 'sub': f'says {v}'}
                cells[-1].append(cell)
        rings = [(e['at'], CURSOR, 4)] if e['at'] else []
        rows = [(f"building {'ABCDE'[i]}", f'{x} squares', 'active' if i == e['k'] - 1 and kind != 'done' else None) for i, x in enumerate(e['reached'])]
        rows += [(f"building {'ABCDE'[i]}", 'waiting') for i in range(len(rows), len(e['houses']))]
        key = (kind, e['k'], e['steps']) if kind != 'done' else kind
        cap, sub, hold = words(e, notes.get(key, ''))
        sc.frame([GridView(cells, outlines=rings, bridges=False)], cap, sub, hold, legend=legend, side=MapView(rows, 'Who has been where', ('', 'got to')),
                 counters={'walk': f"{e['k']} of {len(e['houses'])}"})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for grid, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert as_the_crow_flies(grid) == smallest_sum(grid) == by_every_square(grid) == want
    assert as_the_crow_flies(HARD_WALLS) == 6 and by_every_square(HARD_WALLS) == 12
    assert smallest_sum(HARD_YARD) == 2 and by_every_square(HARD_YARD) == 9
    return [
        (build(HARD_WALLS, 'Hard example: a long way round. grid = [[1,2,0,0,0],[0,2,0,2,0],[0,2,0,2,1],[0,0,0,2,0]]. Answer: 12.', NOTES_WALLS),
         "Use the difference in rows plus the difference in columns as the distance. That passes all three of LeetCode's examples. Here, the walls force a path of 12 steps. You'd return 6."),
        (build(HARD_YARD, 'Hard example: a yard that one building can\'t reach. grid = [[0,1,0,0,0],[1,2,0,2,1],[0,0,0,0,0]]. Answer: 9.', NOTES_YARD),
         "Add up the distances from all buildings, and return the smallest sum on the map. That passes all three of LeetCode's examples. Here, the corner has a sum of 2, but one building can't get there. You'd return 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'grid = [[1,0,2,0,1],[0,0,0,0,0],[0,0,1,0,0]]. Large number = sum of the steps so far, slashed = obstacle.', NOTES_MAIN)
    finish(sc, 317, "Watch the square below the obstacle: it gets a 3, another 3 and then a 1, one from each building. No other square ends up with less.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
