#!/usr/bin/env python3
"""#1210 Minimum Moves to Reach Target with Rotations: search over positions of the whole snake.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[0, 0, 0, 0, 0, 1], [1, 1, 0, 0, 1, 0], [0, 0, 0, 0, 1, 1],
        [0, 0, 1, 0, 1, 0], [0, 1, 1, 0, 0, 0], [0, 1, 1, 0, 0, 0]]                          # LeetCode example 1
SAMPLES = [(MAIN, 11), ([[0, 0, 1, 1, 1, 1], [0, 0, 0, 0, 1, 1], [1, 1, 0, 0, 0, 1],
                         [1, 1, 1, 0, 0, 1], [1, 1, 1, 0, 0, 1], [1, 1, 1, 0, 0, 0]], 9)]

# Hard example (interactive page only). The first attempt passes both of LeetCode's examples.
# Notes are keyed by a position (row and column of the front, 1 if upright) or by the kind of step, and hold the frame.
# Checking only the cell in which the snake lands after a rotation.
HARD = [[0, 0, 1, 0, 0], [0, 0, 0, 0, 0], [0, 0, 1, 0, 1], [0, 0, 1, 0, 0], [0, 0, 1, 0, 0]]
NOTES = {
    'start': "To get to the bottom right, the snake has to stand upright in column 3. Can it?",
    (1, 4, 0): "Column 3 is free all the way down. But to turn, the front has to swing through (2,4), and that cell is blocked.",
    'stuck': "If you only checked the cell where the front lands, you'd let it turn into column 3, and return 9.",
}


def by_cells(grid, corner=True):
    """The slow, certain answer: positions are plain pairs of cells, and each rule is applied word for word.
    With corner=False, a rotation only needs the cell that the front lands in."""
    n = len(grid)
    free = lambda cells: all(r < n and c < n and not grid[r][c] for r, c in cells)
    wave, seen, moves = {((0, 0), (0, 1))}, set(), 0
    while wave:
        if ((n - 1, n - 2), (n - 1, n - 1)) in wave:
            return moves
        seen |= wave
        new = set()
        for (r, c), (r2, c2) in wave:
            for dr, dc in ((0, 1), (1, 0)):
                to = (r + dr, c + dc), (r2 + dr, c2 + dc)
                if free(to):
                    new.add(to)
            land = (r + 1, c) if r == r2 else (r, c + 1)
            if free([land] + [(r + 1, c + 1)] * corner):
                new.add(((r, c), land))
        wave, moves = new - seen, moves + 1
    return -1


def cells_of(r, c, orient):
    """The two cells of the snake. The front is the right end, or the lower end if it stands upright."""
    return [(r - 1, c), (r, c)] if orient else [(r, c - 1), (r, c)]


def options(grid, r, c, orient, visited):
    """For the drawing: the three moves from here, and what becomes of them."""
    n = len(grid)
    right = [(r, c + 1)] + ([(r - 1, c + 1)] if orient else [])
    down = [(r + 1, c)] + ([] if orient else [(r + 1, c - 1)])
    turn, to = (right, (r - 1, c + 1, 0)) if orient else (down, (r + 1, c - 1, 1))
    out = []
    for name, need, new in (('slide right', right, (r, c + 1, orient)), ('slide down', down, (r + 1, c, orient)), ('turn', turn, to)):
        bad = [s for s in need if not (s[0] < n and s[1] < n and not grid[s[0]][s[1]])]
        out.append((name, new, 'edge' if any(max(s) >= n for s in bad) else 'blocked' if bad else 'known' if new in visited else 'new', bad))
    return out


def trace(grid):
    events = []
    want = by_cells(grid)
    came = {(0, 1, 0): None}

    def rec(kind, **kw):
        events.append(dict(kind=kind, reached=set(came), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minimumMoves(self, grid):
            n = len(grid)
            visited = set()
            queue = deque([(0, 1, 0, 0)])
            visited.add((0, 1, 0))
            rec('start')
            while queue:
                r, c, orient, moves = queue.popleft()
                if r == n-1 and c == n-1 and orient == 0:
                    path, at = [], (r, c, orient)               # display only
                    while at:
                        path.append(at)
                        at = came[at]
                    try:                                        # so the steps are tied to the return line
                        return moves
                    finally:
                        rec('found', at=(r, c, orient), moves=moves, way=path[::-1])
                        for k, p in enumerate(path[::-1]):
                            if k:
                                rec('replay', at=p, moves=k, before=path[::-1][k - 1], way=path[::-1][:k + 1])
                        rec('done', at=(r, c, orient), moves=moves, way=path[::-1])
                def enqueue(nr, nc, no):
                    if (nr, nc, no) not in visited:
                        visited.add((nr, nc, no)); queue.append((nr, nc, no, moves+1))
                        came[nr, nc, no] = (r, c, orient)       # display only
                three = options(grid, r, c, orient, visited)    # display only
                if orient == 0:
                    if c+1 < n and grid[r][c+1] == 0: enqueue(r, c+1, 0)
                    if r+1 < n and grid[r+1][c] == 0 and grid[r+1][c-1] == 0:
                        enqueue(r+1, c, 0)
                        enqueue(r+1, c-1, 1)
                else:
                    if r+1 < n and grid[r+1][c] == 0: enqueue(r+1, c, 1)
                    if c+1 < n and grid[r][c+1] == 0 and grid[r-1][c+1] == 0:
                        enqueue(r, c+1, 1)
                        enqueue(r-1, c+1, 0)
                assert all(new in visited for _, new, what, _ in three if what in ('new', 'known'))     # display only
                rec('look', at=(r, c, orient), moves=moves, three=three, left=len(queue))
            rec('stuck')
            return -1

    assert Solution().minimumMoves(grid) == want
    return events


WHAT = {'new': 'new', 'known': 'been there', 'blocked': 'blocked', 'edge': 'off the grid'}


def move_name(a, b):
    return ('turn' if a[2] != b[2] else 'slide right' if b[1] > a[1] else 'slide down')


def runs(path):
    """The way so far, with equal moves in a row put together: ('moves 1 to 2', 'slide right')."""
    rows = []
    for k, (a, b) in enumerate(zip(path, path[1:]), 1):
        name = move_name(a, b)
        if rows and rows[-1][2] == name:
            rows[-1][1] = k
        else:
            rows.append([k, k, name])
    return [(f'move {a}' if a == b else f'moves {a} to {b}', name) for a, b, name in rows]


def words(e, n, note, first_turn):
    k = e['kind']
    if k == 'start':
        return ('The snake covers two cells. It wants to lie flat in the last two cells of the bottom row.',
                note or 'It can slide right, slide down, or turn around its back end.', KEY)
    if k == 'found':
        return f"The snake lies flat in the bottom right corner. That took {e['moves']} moves, so the answer is {e['moves']}.", "Let's look at the whole way once more.", KEY
    if k == 'replay':
        return f"Move {e['moves']}: {move_name(e['before'], e['at'])}.", '', 0.8
    if k == 'done':
        return f"{e['moves']} moves. The answer is {e['moves']}.", note or 'We looked at the positions in order of their moves, so there is no shorter way.', END
    if k == 'stuck':
        return 'No position is waiting anymore, and the target never came up. The answer is -1.', note, END
    r, c, up = e['at']
    new = [name for name, _, what, _ in e['three'] if what == 'new']
    how = 'stands upright' if up else 'lies flat'
    count = f"After {e['moves']} {'move' if e['moves'] == 1 else 'moves'}, " if e['moves'] else 'At the start, '
    if (r, c) == (n - 1, n - 1) and up:
        return (f"{count}the front is on the last cell, but the snake {how}. That doesn't count.",
                note or 'A position is the front cell and the direction. Only both together tell us whether we have arrived.', KEY)
    cap = f"{count}the snake {how} with its front at ({r},{c}). " + (f"New: {', '.join(new)}." if new else 'Nothing new from here.')
    turn = e['three'][2]
    if first_turn:
        return cap, note or 'For a turn, both cells beside the snake have to be free, because the front swings through one of them.', KEY
    return cap, note, KEY if note else 1.1 if new else 0.9


def build(grid, subtitle, notes=None):
    n = len(grid)
    sc = Scene('#1210 Minimum Moves with Rotations: a position is two cells', subtitle, side_width=270)
    legend = [(ACTIVE, 'snake now'), (style('gold')[1], 'new positions'), (REJECT, 'in the way')]
    turned = False
    for e in trace(grid):
        k = e['kind']
        cells = [[{'water': True} if v else {'style': 'plain'} for v in row] for row in grid]
        for s in e['reached']:
            for r, c in cells_of(*s):
                cells[r][c]['style'] = 'window'
        rings, rows, first = [], [], False
        if k == 'look':
            for name, new, what, bad in e['three']:
                rows.append((name, WHAT[what], {'new': 'gold', 'known': 'muted'}.get(what, 'bad')))
                if what == 'new':
                    for r, c in cells_of(*new):
                        cells[r][c]['style'] = 'gold'
                rings += [(s, REJECT, 4) for s in bad if max(s) < n]
            first = e['three'][2][2] == 'new' and not turned
            turned |= first
        at = (0, 1, 0) if k == 'start' else e.get('at')
        if at:
            back, front = cells_of(*at)
            for (r, c), label in ((back, 'back'), (front, 'front')):
                cells[r][c] = {'style': 'good' if k in ('found', 'done') else 'active', 'label': label}
        if k == 'start':
            rings = [((n - 1, n - 2), CURSOR, 4), ((n - 1, n - 1), CURSOR, 4)]
        note = (notes or {}).get(e['at'] if k == 'look' else k, '')
        cap, sub, hold = words(e, n, note, first)
        if k == 'look':
            side = MapView(rows, 'From here', headers=('move', 'result'))
        elif 'way' in e:
            side = MapView(runs(e['way']), 'The way', headers=('when', 'what'))
        elif k == 'start':
            side = MapView([('slide right', 'one cell'), ('slide down', 'one cell'), ('turn', 'flat/upright')], 'The moves', headers=('move', 'how'))
        else:
            up = sum(s[2] for s in e['reached'])
            side = MapView([('lying flat', len(e['reached']) - up), ('upright', up)], 'Reached', headers=('position', 'how many'))
        sc.frame([GridView(cells, outlines=sorted(set(rings)), bridges=False)], cap, sub, hold, legend=legend, side=side,
                 counters={'moves': e['moves']} if 'moves' in e else None)
    return sc


def hard():
    """A harder input for the interactive page (scripts/motion_build.py)."""
    for g, want in SAMPLES:                                     # the first attempt passes LeetCode's examples
        assert by_cells(g) == by_cells(g, corner=False) == want
    assert by_cells(HARD) == -1 and by_cells(HARD, corner=False) == 9
    return (build(HARD, 'Hard example: one blocked cell stops the only turn. Answer: -1.', NOTES),
            "For a turn, check only the cell where the front lands. That passes both of LeetCode's examples. Here it lets the snake turn into column 3, "
            "right past a blocked cell, and you'd return 9. The rule asks for both cells beside the snake to be free. So it can't turn there, and the answer is -1.")


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: a 6 x 6 grid. Slashed cells are blocked.')
    finish(sc, 1210, "Watch the moment when the front reaches the last cell with the snake standing upright: it's in the corner, but it hasn't arrived.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
