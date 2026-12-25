#!/usr/bin/env python3
"""#1391 Check if There is a Valid Path in a Grid: two streets connect only if both of them lead to each other.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[2, 4, 3], [6, 5, 2]]                                    # LeetCode example 1
SAMPLES = [(MAIN, True), ([[1, 2, 1], [1, 2, 1]], False), ([[1, 1, 2]], False)]
STREET = {1: '━', 2: '┃', 3: '┓', 4: '┏', 5: '┛', 6: '┗'}
WAYS = ('left', 'right', 'up', 'down')
EXITS = {1: (0, 1), 2: (2, 3), 3: (0, 3), 4: (1, 3), 5: (0, 2), 6: (1, 2)}
STEP_BY = ((0, -1), (0, 1), (-1, 0), (1, 0))

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind, row, column) or by 'start' / 'done', and hold the frame.
# 1) Leaving the start in one direction only.
HARD_FORK = [[4, 1, 3], [2, 6, 5], [6, 1, 1]]
NOTES_FORK = {
    'start': "The first street has two ends, right and down. Both of them lead to another street.",
    ('dead', 1, 1): "The way to the right ends here. If you'd only tried that one, you'd say there's no path.",
    'done': "The way down gets there. You have to try both ends of the first street.",
}
# 2) Only remembering the cell you came from.
HARD_LOOP = [[4, 1, 3, 2], [2, 1, 2, 2], [6, 1, 5, 2]]
NOTES_LOOP = {
    'start': "The streets on the left form a ring. What happens if you follow it?",
    ('seen', 2, 1): "The two ways around the ring meet here. If you only remember the last cell, you'd drive around for ever.",
    'done': "The ring never touches the last column. Without the list of visited cells, the search wouldn't even end.",
}


def connected(grid):
    """The slow, certain answer: paint the start, and spread the paint until nothing changes."""
    rows, cols = len(grid), len(grid[0])
    links = {frozenset(((r, c), (r + 1, c))) for r in range(rows - 1) for c in range(cols) if grid[r][c] in (2, 3, 4) and grid[r + 1][c] in (2, 5, 6)}
    links |= {frozenset(((r, c), (r, c + 1))) for r in range(rows) for c in range(cols - 1) if grid[r][c] in (1, 4, 6) and grid[r][c + 1] in (1, 3, 5)}
    paint, grown = {(0, 0)}, True
    while grown:
        more = {z for ln in links if ln & paint for z in ln}
        grown = not more <= paint
        paint |= more
    return (rows - 1, cols - 1) in paint


def steps_from(grid, at, came):
    """The cells that connect to `at`, except the one we came from."""
    out = []
    for d in EXITS[grid[at[0]][at[1]]]:
        z = at[0] + STEP_BY[d][0], at[1] + STEP_BY[d][1]
        if 0 <= z[0] < len(grid) and 0 <= z[1] < len(grid[0]) and z != came and d ^ 1 in EXITS[grid[z[0]][z[1]]]:
            out.append(z)
    return out


def one_way(grid):
    """First attempt 1: leave the start by the first end that works, and follow the street."""
    at, came, seen = (0, 0), None, set()
    while at not in seen:
        seen.add(at)
        if at == (len(grid) - 1, len(grid[0]) - 1):
            return True
        nxt = steps_from(grid, at, came)
        if not nxt:
            return False
        at, came = nxt[0], at
    return False


def no_marks(grid, limit=10000):
    """First attempt 2: try both ways, but only remember the cell we came from. None means: it doesn't end."""
    queue = deque([((0, 0), None)])
    for _ in range(limit):
        if not queue:
            return False
        at, came = queue.popleft()
        if at == (len(grid) - 1, len(grid[0]) - 1):
            return True
        queue.extend((z, at) for z in steps_from(grid, at, came))
    return None


def trace(grid):
    events, came = [], {}

    def rec(kind, visited, q, at=None, to=None, d=None):
        events.append(dict(kind=kind, visited=[r[:] for r in visited], q=list(q), at=at, to=to, d=d, came=dict(came)))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def hasValidPath(self, grid: list[list[int]]) -> bool:
            rows, cols = len(grid), len(grid[0])
            connects = {
                1: (0, 1),
                2: (2, 3),
                3: (0, 3),
                4: (1, 3),
                5: (0, 2),
                6: (1, 2),
            }
            dr = [0, 0, -1, 1]
            dc = [-1, 1, 0, 0]
            opposite = [1, 0, 3, 2]

            visited = [[False]*cols for _ in range(rows)]
            visited[0][0] = True
            q = deque([(0, 0)])
            rec('start', visited, q)

            while q:
                r, c = q.popleft()
                rec('take', visited, q, (r, c))
                if r == rows-1 and c == cols-1:
                    try:                                        # so the step is tied to this return line
                        return True
                    finally:
                        rec('done', visited, q, (r, c))
                moved = False                                   # display only
                for d in connects[grid[r][c]]:
                    nr, nc = r + dr[d], c + dc[d]
                    if 0 <= nr < rows and 0 <= nc < cols and not visited[nr][nc]:
                        if opposite[d] in connects[grid[nr][nc]]:
                            visited[nr][nc] = True
                            q.append((nr, nc))
                            came[nr, nc] = (r, c)               # display only
                            moved = True                        # display only
                            rec('go', visited, q, (r, c), (nr, nc), d)
                        else:                                   # display only
                            rec('wall', visited, q, (r, c), (nr, nc), d)
                    elif 0 <= nr < rows and 0 <= nc < cols and came.get((r, c)) != (nr, nc) and opposite[d] in connects[grid[nr][nc]] and came.get((nr, nc)) != (r, c):
                        moved = True                            # display only
                        rec('seen', visited, q, (r, c), (nr, nc), d)
                if not moved:                                   # display only
                    rec('dead', visited, q, (r, c))
            try:                                                # so the step is tied to the return line
                return visited[rows-1][cols-1]
            finally:
                rec('done', visited, q)

    assert Solution().hasValidPath([r[:] for r in grid]) == connected(grid)
    return events


name = lambda z: f'row {z[0]}, column {z[1]}'


def words(e, grid, notes, seen):
    k, at, to = e['kind'], e['at'], e['to']
    note = (notes or {}).get(k if at is None or k == 'done' else (k, *(to or at)), '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return ("Start at the top left. Can we follow the streets to the bottom right?",
                note or "We can only drive on if the next street has an end that points back at us.", KEY if note else 3.0)
    if k == 'done':
        return (("We're at the bottom right, so there's a path." if at else "There's nowhere left to go, and we never got to the bottom right. So there's no path."),
                note or (f"The path has {len(path_to(e, at))} cells." if at else ''), END)
    a, b = (WAYS[d] for d in EXITS[grid[at[0]][at[1]]])
    if k == 'take':
        return f"Drive to {name(at)}. This street has two ends: {a} and {b}.", note, KEY if note else 1.4
    if k == 'dead':
        return "There's no way on from here.", note or '', KEY if note else 1.4
    way, back = WAYS[e['d']], WAYS[e['d'] ^ 1]
    if k == 'go':
        return (f"Look {way}: the street there has an end that points {back}, so they connect.",
                note or ("Mark it as visited, and drive on from there later." if first else ''), KEY if note or first else 1.4)
    if k == 'wall':
        return (f"Look {way}: the street there has no end that points {back}. They don't connect.", note or "Our street leads there, but theirs doesn't lead here.", KEY if note or first else 1.8)
    return f"Look {way}: we've been there already.", note, KEY if note else 1.8


def path_to(e, at):
    cells = [at]
    while cells[-1] in e['came']:
        cells.append(e['came'][cells[-1]])
    return cells


def build(grid, subtitle, notes=None):
    rows, cols = len(grid), len(grid[0])
    sc = Scene('#1391 Valid Path: both streets have to agree', subtitle, side_width=230)
    seen = set()
    for e in trace(grid):
        k, at, to = e['kind'], e['at'], e['to']
        st = {(r, c): 'window' for r in range(rows) for c in range(cols) if e['visited'][r][c]}
        rings = [((rows - 1, cols - 1), STYLES['gold'][1])]
        if at:
            st[at] = 'active'
        if to:
            st[to] = 'good' if k == 'go' else 'bad' if k == 'wall' else 'gold'
        if k == 'done' and at:
            st = {z: 'good' for z in path_to(e, at)}
        cap, sub, hold = words(e, grid, notes, seen)
        sc.frame(DPTableView([[STREET[v] for v in row] for row in grid], row_labels=[str(r) for r in range(rows)], col_labels=[str(c) for c in range(cols)],
                             styles=st, rings=rings, max_cell=92, font=60, gap=6), cap, sub, hold,
                 side=MapView([(f'({r},{c})', STREET[grid[r][c]]) for r, c in e['q']], 'Still to visit', ('cell', 'street'), '(nothing)'),
                 legend=[(STYLES['gold'][1], 'the goal'), (ACTIVE, 'we are here'), (style('window')[1], 'visited')])
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for g, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert connected(g) == one_way(g) == no_marks(g) == want
    assert connected(HARD_FORK) and not one_way(HARD_FORK)
    assert not connected(HARD_LOOP) and no_marks(HARD_LOOP) is None
    return [
        (build(HARD_FORK, 'Hard example: grid = [[4,1,3],[2,6,5],[6,1,1]]. Answer: true.', NOTES_FORK),
         "A street has only two ends, so you might just drive along it, starting with the first end that connects. All three of LeetCode's examples pass, because their "
         "first street has only one useful end. Here it has two. The one to the right is a dead end, and you'd return false. The answer is true."),
        (build(HARD_LOOP, 'Hard example: grid = [[4,1,3,2],[2,1,2,2],[6,1,5,2]]. Answer: false.', NOTES_LOOP),
         "Try both ends, but only remember the cell you came from, so that you don't turn around. LeetCode's examples pass. Here the streets form a ring, and the search "
         "never ends. With a mark on every visited cell, it stops, and the answer is false."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: grid = [[2,4,3],[6,5,2]]')
    finish(sc, 1391, "Watch how each step asks two questions: does our street lead there, and does theirs lead back to us?",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
