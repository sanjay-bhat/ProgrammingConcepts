#!/usr/bin/env python3
"""#407 Trapping Rain Water II: close in from the lowest place of the wall.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import heapq
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[1, 4, 3, 1, 3, 2], [3, 2, 1, 3, 2, 4], [2, 3, 3, 2, 3, 1]]          # LeetCode example 1
BOWL = [[3, 3, 3, 3, 3], [3, 2, 2, 2, 3], [3, 2, 1, 2, 3], [3, 2, 2, 2, 3], [3, 3, 3, 3, 3]]     # example 2
# Notes are keyed by the square that's looked at, or by the kind of step, and hold the frame.
NOTES_MAIN = {
    (1, 2): "The block is 1 high, but its neighbours will see the water, and that stands at 3.",
    (1, 3): "Any other place in the wall is at least as high as this one, so nothing can fill it later.",
}

# Hard examples (interactive page only).
# 1) Look for the highest block in all four directions. That passes both of LeetCode's examples.
HARD_BEND = [[5, 5, 5, 5, 5], [5, 1, 1, 5, 5], [5, 5, 1, 5, 5], [5, 5, 1, 1, 3], [5, 5, 5, 5, 5]]
NOTES_BEND = {
    'start': "The low squares form a winding valley. At its end, on the right, the wall is only 3 high.",
    (3, 3): "This is the end of the valley. The water here stands at 3 and not at 5.",
    (2, 2): "Around the first corner, it's still 3. To the left and right of here, there are only walls of height 5.",
    (1, 1): "This square sees a 5 in all four directions. But its water runs around two corners and leaves over the 3.",
    'done': "If you look for the highest block in all four directions, you miss the way around the corners, and you'd return 16.",
}
# 2) Take the wall squares in the order you find them, from a plain queue.
HARD_ORDER = [[3, 4, 3, 3], [4, 1, 4, 1], [4, 3, 3, 2]]
NOTES_ORDER = {
    'start': "The wall around the 1 is 4 high on three sides, and 3 high below it.",
    (1, 1): "We came over the 3 below it. A plain queue would have come over the 4 above it, and filled it up to 4.",
    'done': "With a plain queue, the first wall square to find the 1 is a 4. You'd fill in 3 units, and return 3.",
}


def by_sinking(grid):
    """The slow, certain answer: start with the water at the sky, and let it sink until nothing changes."""
    m, n = len(grid), len(grid[0])
    level = [[grid[r][c] if r in (0, m - 1) or c in (0, n - 1) else 10 ** 9 for c in range(n)] for r in range(m)]
    changed = True
    while changed:
        changed = False
        for r in range(1, m - 1):
            for c in range(1, n - 1):
                now = max(grid[r][c], min(level[r + 1][c], level[r - 1][c], level[r][c + 1], level[r][c - 1]))
                if now < level[r][c]:
                    level[r][c], changed = now, True
    return sum(map(sum, level)) - sum(map(sum, grid))


def four_directions(grid):
    """First attempt 1: the lowest of the four highest blocks to the left, right, above and below."""
    total = 0
    for r, row in enumerate(grid):
        for c, height in enumerate(row):
            col = [line[c] for line in grid]
            total += min(max(row[:c + 1]), max(row[c:]), max(col[:r + 1]), max(col[r:])) - height
    return total


def plain_queue(grid):
    """First attempt 2: the same as the solution, but with a queue instead of a heap."""
    m, n = len(grid), len(grid[0])
    queue = [(grid[r][c], r, c) for r in range(m) for c in range(n) if r in (0, m - 1) or c in (0, n - 1)]
    seen, water = {(r, c) for _, r, c in queue}, 0
    for level, r, c in queue:
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < m and 0 <= nc < n and (nr, nc) not in seen:
                seen.add((nr, nc))
                water += max(0, level - grid[nr][nc])
                queue.append((max(level, grid[nr][nc]), nr, nc))
    return water


def trace(grid):
    events, st = [], dict(water=0, at=None, new=None, level=None)
    surface, done = {}, set()

    def rec(kind, **kw):
        events.append(dict(kind=kind, wall=sorted(wall), surface=dict(surface), done=set(done), **{**st, **kw}))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def trapRainWater(self, heightMap: list[list[int]]) -> int:
            nonlocal wall
            rows, cols = len(heightMap), len(heightMap[0])
            seen = [[False] * cols for _ in range(rows)]
            wall = []
            for r in range(rows):
                for c in range(cols):
                    if r in (0, rows - 1) or c in (0, cols - 1):
                        wall.append((heightMap[r][c], r, c))
                        seen[r][c] = True
                        surface[r, c] = heightMap[r][c]                       # display only
            heapq.heapify(wall)
            rec('start')

            water = 0
            while wall:
                level, r, c = heapq.heappop(wall)
                st.update(at=(r, c), level=level, new=None)                   # display only
                fresh = sum(0 <= a < rows and 0 <= b < cols and not seen[a][b] for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)))   # display only
                done.add((r, c))                                              # display only
                rec('take', fresh=fresh)
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < rows and 0 <= nc < cols and not seen[nr][nc]:
                        seen[nr][nc] = True
                        height = heightMap[nr][nc]
                        water += max(0, level - height)
                        heapq.heappush(wall, (max(level, height), nr, nc))
                        surface[nr, nc] = max(level, height)                  # display only
                        st.update(water=water, new=(nr, nc))                  # display only
                        rec('new', height=height)
            st.update(at=None, new=None)                                      # display only
            try:                                                              # so the last step is tied to the return line
                return water
            finally:
                rec('done')

    wall = []
    assert Solution().trapRainWater([r[:] for r in grid]) == by_sinking(grid)
    return events


def place(cell):
    return f'({cell[0]},{cell[1]})'


def words(e, note):
    kind = e['kind']
    if kind == 'start':
        return "The outer squares can't hold any water. Together, they're the wall around all the rest.", note or "We always go on from the lowest place in the wall, because water runs off there first.", KEY
    if kind == 'done':
        return f"The wall has closed in completely. {e['water']} units of water stay.", note or "We always came from the lowest place, so each square got its final level at once.", END
    if kind == 'take':
        text = f"The lowest place in the wall is {place(e['at'])}, at height {e['level']}."
        return (text + (" There's nothing new next to it." if not e['fresh'] else " Now look behind it."), '', STEP if e['fresh'] else QUICK + .3)
    level, height = e['level'], e['height']
    text = f"The block at {place(e['new'])} is {height} high. "
    if height < level:
        units = level - height
        return (text + f"Water rises to {level} here, so it holds {units} unit{'s' if units > 1 else ''}.",
                note or f"It joins the wall with a height of {level}, the surface of the water.", KEY if note else STEP + .7)
    return (text + f"No water stays on it, and it joins the wall with its own height.", note, KEY if note else STEP + .5)


def build(grid, subtitle, notes=None):
    sc = Scene('#407 Trapping Rain Water II: the lowest wall first', subtitle, height=640)
    notes = notes or {}
    legend = [(style('gold')[1], 'wall'), (ACTIVE, 'lowest place'), (style('region1')[1], 'under water')]
    for e in trace(grid):
        note = notes.get(e['new']) if e['kind'] == 'new' else notes.get(e['kind'])
        waiting = {(r, c) for _, r, c in e['wall']}
        cells = []
        for r, row in enumerate(grid):
            cells.append([])
            for c, height in enumerate(row):
                top = e['surface'].get((r, c), height)
                wet = top > height
                look = 'region1' if wet else 'gold' if (r, c) in waiting else 'muted' if (r, c) in e['done'] else 'plain'
                cells[-1].append({'style': look, 'label': str(height), **({'sub': f'water +{top - height}'} if wet else {})})
        rings = [((r, c), style('gold')[1], 3) for r, c in waiting if cells[r][c]['style'] == 'region1']
        if e['at']:
            rings.append((e['at'], ACTIVE, 5))
        if e['new']:
            rings.append((e['new'], CURSOR, 4))
        rows = [(place((r, c)), h, 'gold' if k == 0 else None) for k, (h, r, c) in enumerate(e['wall'][:7])]
        if len(e['wall']) > 7:
            rows.append((f"and {len(e['wall']) - 7} more", ''))
        cap, sub, hold = words(e, note or '')
        sc.frame(GridView(cells, outlines=rings, bridges=False), cap, sub, hold, legend=legend,
                 side=MapView(rows, 'Wall, lowest first', headers=('square', 'height'), empty='(empty: all done)'),
                 counters={'water': e['water']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert by_sinking(MAIN) == four_directions(MAIN) == 4 and by_sinking(BOWL) == four_directions(BOWL) == 10
    assert by_sinking(HARD_BEND) == 10 and four_directions(HARD_BEND) == 16
    assert by_sinking(HARD_ORDER) == 2 and plain_queue(HARD_ORDER) == 3
    return [
        (build(HARD_BEND, 'Hard example: a winding valley with a way out at the bottom right. Answer: 10.', NOTES_BEND),
         "For each square, find the highest block to the left, to the right, above and below, and take the lowest of the four. That works in the version with a "
         "single row, and it passes both of LeetCode's examples. But water can run around corners. You'd return 16, and the right answer is 10."),
        (build(HARD_ORDER, 'Hard example: heightMap = [[3,4,3,3],[4,1,4,1],[4,3,3,2]]. The order decides. Answer: 2.', NOTES_ORDER),
         "Start at the outer squares, but take them from a plain queue, in the order they came. Then a wall of height 4 finds the low square first, and you'd fill "
         "it up to 4. But the water runs off over the 3 on the other side. You'd return 3, and the right answer is 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1. The numbers are heights. Water runs off at the outer squares.', NOTES_MAIN)
    finish(sc, 407, "Watch where we go on: always at the lowest place in the wall, because that's where the water would run off.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
