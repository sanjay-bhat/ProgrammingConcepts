#!/usr/bin/env python3
"""#1368 Minimum Cost to Make at Least One Valid Path in a Grid: free steps go to the front of the line.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[1, 1, 1, 1], [2, 2, 2, 2], [1, 1, 1, 1], [2, 2, 2, 2]]  # LeetCode example 1
SAMPLES = [(MAIN, 3), ([[1, 1, 3], [3, 2, 2], [1, 1, 4]], 0), ([[1, 2], [4, 3]], 1)]
ARROW = {1: '→', 2: '←', 3: '↓', 4: '↑'}
WAYS = ('right', 'left', 'down', 'up')

# Hard examples (interactive page only). Notes are keyed by (kind, row, column) or by 'start' / 'done', and hold the frame.
# 1) "The goal is at the bottom, so I never have to go up." This passes all three of LeetCode's examples.
HARD_UP = [[3, 1, 3, 1, 3], [3, 4, 3, 4, 3], [1, 4, 1, 4, 3]]
NOTES_UP = {
    'start': "The goal is at the bottom right. Do you think a good path ever has to go up?",
    ('free', 1, 1): "This is a step up, away from the goal. But it's free, so we don't say no.",
    ('free', 1, 3): "Up again, and still nothing paid.",
    'done': "If you never go up, you'd have to turn two arrows.",
}
# 2) Ticking a cell off when it's first put into the line, as in a normal breadth-first search.
HARD_MARK = [[1, 4, 4], [3, 1, 3], [3, 4, 3]]
NOTES_MARK = {
    'start': "Watch the cell in row 1, column 2. It'll get a price, and then a better one.",
    ('paid', 1, 2): "It has a price now. In a normal breadth-first search, you'd tick it off here.",
    ('free', 1, 2): "The first price was 2, and this one is 1. A cell that's in the line may still get cheaper.",
    'done': "If you tick cells off when they first get into the line, you'd return 3.",
}


def by_relaxing(grid, moves=((0, 1), (0, -1), (1, 0), (-1, 0))):
    """The slow, certain answer: improve all prices until nothing changes any more."""
    price, changed = {(0, 0): 0}, True
    while changed:
        changed = False
        for (r, c), p in list(price.items()):
            for d, (dr, dc) in enumerate(moves):
                z, q = (r + dr, c + dc), p + (grid[r][c] != d + 1)
                if 0 <= z[0] < len(grid) and 0 <= z[1] < len(grid[0]) and q < price.get(z, 10**9):
                    price[z], changed = q, True
    return price[len(grid) - 1, len(grid[0]) - 1]


def never_up(grid):
    """First attempt 1: only right, left and down."""
    return by_relaxing(grid, ((0, 1), (0, -1), (1, 0)))


def tick_off_early(grid):
    """First attempt 2: the right deque, but a cell that has a price never gets a new one."""
    price, line = {(0, 0): 0}, deque([(0, 0)])
    while line:
        r, c = line.popleft()
        for d, (dr, dc) in enumerate(((0, 1), (0, -1), (1, 0), (-1, 0))):
            z, paid = (r + dr, c + dc), grid[r][c] != d + 1
            if 0 <= z[0] < len(grid) and 0 <= z[1] < len(grid[0]) and z not in price:
                price[z] = price[r, c] + paid
                (line.append if paid else line.appendleft)(z)
    return price[len(grid) - 1, len(grid[0]) - 1]


def trace(grid):
    events, parent, st = [], {}, dict(dist=None, dq=())

    def rec(kind, at=None, to=None, d=None, old=None):
        events.append(dict(kind=kind, dist=[r[:] for r in st['dist']], dq=list(st['dq']), at=at, to=to, d=d, old=old, parent=dict(parent)))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minCost(self, grid):
            rows, cols = len(grid), len(grid[0])
            dirs = [(0, 1), (0, -1), (1, 0), (-1, 0)]
            dist = [[float('inf')] * cols for _ in range(rows)]
            dist[0][0] = 0
            dq = deque([(0, 0)])
            st.update(dist=dist, dq=dq)                         # display only
            rec('start')

            while dq:
                r, c = dq.popleft()
                rec('take', (r, c))
                for d, (dr, dc) in enumerate(dirs):
                    nr, nc = r + dr, c + dc
                    if not (0 <= nr < rows and 0 <= nc < cols):
                        continue
                    cost = 0 if grid[r][c] == d + 1 else 1
                    new_dist = dist[r][c] + cost
                    if new_dist < dist[nr][nc]:
                        old = dist[nr][nc]                      # display only
                        parent[nr, nc] = (r, c, d)              # display only
                        dist[nr][nc] = new_dist
                        if cost == 0:
                            dq.appendleft((nr, nc))
                            rec('free', (r, c), (nr, nc), d, old)
                        else:
                            dq.append((nr, nc))
                            rec('paid', (r, c), (nr, nc), d, old)
            try:                                                # so the step is tied to the return line
                return dist[rows-1][cols-1]
            finally:
                rec('done')

    assert Solution().minCost([r[:] for r in grid]) == by_relaxing(grid)
    return events


def best_path(e, grid):
    """The cells of a cheapest path, and the arrows that have to be turned: {cell: new arrow}."""
    at, cells, turned = (len(grid) - 1, len(grid[0]) - 1), [], {}
    cells.append(at)
    while at != (0, 0):
        r, c, d = e['parent'][at]
        at = (r, c)
        cells.append(at)
        if grid[r][c] != d + 1:
            turned[at] = d + 1
    return cells, turned


name = lambda z: f'row {z[0]}, column {z[1]}'
arrows = lambda k: f"{k} arrow{'' if k == 1 else 's'}"


def words(e, grid, notes, useless, seen):
    k, at, to = e['kind'], e['at'], e['to']
    note = (notes or {}).get(k if at is None else (k, *(to or at)), '')
    if k == 'start':
        return ("Start at the top left. Going where the arrow points is free, and any other way costs 1.",
                note or "The number in a cell is the cheapest price for getting there, as far as we know.", KEY if note else 3.0)
    if k == 'done':
        p = e['dist'][-1][-1]
        return (f"Nobody's left in line. The cheapest way to the goal costs {p}.",
                note or ("Just follow the arrows. No arrow has to be turned." if p == 0 else f"Turn {arrows(p)}, and you can walk there."), END)
    price = e['dist'][at[0]][at[1]]
    if k == 'take':
        return (f"Take the cell in front: {name(at)}. It costs {price} to get here.",
                note or ("There's nothing to improve from here." if useless else f"Its arrow points {WAYS[grid[at[0]][at[1]] - 1]}."),
                KEY if note else 0.8 if useless else 1.3)
    first = k not in seen
    seen.add(k)
    way, new = WAYS[e['d']], e['dist'][to[0]][to[1]]
    if k == 'free':
        return (f"{way.capitalize()} is where the arrow points, so {name(to)} costs {new} too. It goes to the front.",
                note or ("Nobody in line is cheaper than that, so it may cut in." if first else ''), KEY if first or note else 1.5)
    return (f"Going {way} means turning the arrow. So {name(to)} costs {new}, and goes to the back.",
            note or ("Everybody who's cheaper gets their turn first." if first else ''), KEY if note else 2.4 if first else 1.2)


def build(grid, subtitle, notes=None):
    rows, cols = len(grid), len(grid[0])
    sc = Scene('#1368 Minimum Cost to Make a Valid Path', subtitle, side_width=230)
    legend = [(ACTIVE, 'we are here'), (style('good')[1], 'just got a price'), (style('window')[1], 'has a price')]
    events, seen = trace(grid), set()
    for i, e in enumerate(events):
        k, at, to = e['kind'], e['at'], e['to']
        dist = e['dist']
        cells = [[dict(label=ARROW[grid[r][c]], style='plain' if dist[r][c] == float('inf') else 'window',
                       sub='' if dist[r][c] == float('inf') else f'price {dist[r][c]}') for c in range(cols)] for r in range(rows)]
        rings = []
        if at:
            cells[at[0]][at[1]]['style'] = 'active'
        if to:
            cells[to[0]][to[1]]['style'] = 'good'
            rings = [(to, style('good')[1] if k == 'free' else ACTIVE, 4)]
        if k == 'done':
            path, turned = best_path(e, grid)
            for r, c in path:
                cells[r][c]['style'] = 'good'
            for (r, c), d in turned.items():
                cells[r][c].update(style='active', label=ARROW[d])
        useless = k == 'take' and events[i + 1]['kind'] in ('take', 'done')
        last = max(j for j, x in enumerate(events) if x['kind'] in ('free', 'paid'))       # after this, nothing gets cheaper
        if last + 2 < i < len(events) - 2 and len(events) - last > 5:
            continue                                            # show the first idle turn, and then the rest as one step
        cap, sub, hold = words(e, grid, notes, useless, seen)
        if i == len(events) - 2 and len(events) - last > 5:
            cap, sub, hold = 'The others in line can\'t improve anything either.', "They're finished, or they're old entries with a higher price.", 1.8
        line = e['dq'][:8]
        row = [(f'({r},{c})', f'price {dist[r][c]}', *(['good'] if (r, c) == to else [])) for r, c in line]
        sc.frame(GridView(cells, outlines=rings), cap, sub, hold, side=MapView(row, 'The line, front first', ('cell', ''), '(nobody)'),
                 legend=[(ACTIVE, 'this arrow was turned'), (style('good')[1], 'the path')] if k == 'done' else legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for g, want in SAMPLES:                                     # attempt 1 passes LeetCode's examples; attempt 2 fails the second one
        assert by_relaxing(g) == never_up(g) == want
    assert [tick_off_early(g) for g, _ in SAMPLES] == [3, 1, 1]
    assert by_relaxing(HARD_UP) == 0 and never_up(HARD_UP) == 2
    assert by_relaxing(HARD_MARK) == 1 and tick_off_early(HARD_MARK) == 3
    return [
        (build(HARD_UP, 'Hard example: grid = [[3,1,3,1,3],[3,4,3,4,3],[1,4,1,4,3]]. Answer: 0.', NOTES_UP),
         "The goal is at the bottom, so why go up? If you leave that direction out, all three of LeetCode's examples pass. Here the arrows lead down, up, down, "
         "up and down again, and you'd say 2 although the path is free."),
        (build(HARD_MARK, 'Hard example: grid = [[1,4,4],[3,1,3],[3,4,3]]. Answer: 1.', NOTES_MARK),
         "In a normal breadth-first search, you tick a cell off as soon as you put it in the line. Here the cell in row 1, column 2 gets a price of 2 first, and "
         "then a price of 1. Tick it off too early, and you'd return 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: grid = [[1,1,1,1],[2,2,2,2],[1,1,1,1],[2,2,2,2]]')
    finish(sc, 1368, "Watch the line on the right. A free step goes to the front, and a paid one to the back, so the cheapest cell is always next.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
