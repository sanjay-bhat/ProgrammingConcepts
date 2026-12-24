#!/usr/bin/env python3
"""#1263 Minimum Moves to Move a Box to Their Target Location: one step of the search is one push.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ['######', '#T####', '#..B.#', '#.##.#', '#...S#', '######']   # LeetCode example 1
SAMPLES = [(MAIN, 3), (['######', '#T####', '#..B.#', '####.#', '#...S#', '######'], -1),
           (['######', '#T..##', '#.#B.#', '#....#', '#...S#', '######'], 5)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind, box, player) or (kind, box, player, direction), or by 'start' / 'done', and hold the frame.
# 1) Remembering only where the box has been.
HARD_BACK = ['..', '..', 'B.', '.#', 'TS']
NOTES_BACK = {
    'start': "The target is right below the box, two cells down. But we'd have to push from above.",
    ('cant', (2, 0), (4, 1), 'down'): "The box itself blocks the only way up. So we have to push it in the wrong direction first.",
    ('push', (1, 0), (2, 0), 'down'): "The box is back where it started. But now we're above it, and that's a new situation.",
    'done': "If a cell counts as finished once the box has been there, you'd never push it back. You'd return -1.",
}
# 2) A walk check that ignores the box.
HARD_WALL = ['S..#.', '.#.B.', '....T']
NOTES_WALL = {
    'start': "Right, then down. That would be only 2 pushes.",
    ('cant', (1, 4), (1, 3), 'down'): "The free cell in the corner is closed off: there's a wall on its left, and the box is below it.",
    'done': "If the player could walk through the box, right and down would seem to work, and you'd return 2.",
}
NOTES_MAIN = {
    ('push', (2, 1), (2, 2), 'up'): "The longest walk of all, and it's free. Only the push counts.",
}
DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
NAMES = {(-1, 0): 'up', (1, 0): 'down', (0, -1): 'left', (0, 1): 'right'}
BEHIND = {'up': 'below', 'down': 'above', 'left': 'to the right of', 'right': 'to the left of'}


def find(grid):
    return {v: (r, c) for r, row in enumerate(grid) for c, v in enumerate(row) if v in 'SBT'}


def by_steps(grid):
    """An independent answer: move the player one cell at a time. A step costs 0, a push costs 1."""
    at = find(grid)
    free = lambda c: 0 <= c[0] < len(grid) and 0 <= c[1] < len(grid[0]) and grid[c[0]][c[1]] != '#'
    dist = {(at['B'], at['S']): 0}
    todo = deque(dist)
    while todo:
        box, me = todo.popleft()
        if box == at['T']:
            return dist[box, me]
        for a, b in DIRS:
            step = (me[0] + a, me[1] + b)
            push = step == box
            moved = (box[0] + a, box[1] + b) if push else box
            if free(step) and free(moved) and dist.get((moved, step), 1e9) > dist[box, me] + push:
                dist[moved, step] = dist[box, me] + push
                (todo.append if push else todo.appendleft)((moved, step))
    return -1


def way(grid, start, end, box):
    """The cells on a shortest walk from start to end around the box (None: walk through it), or None."""
    before, todo = {start: None}, deque([start])
    while todo:
        cell = todo.popleft()
        if cell == end:
            out = []
            while cell:
                out.append(cell)
                cell = before[cell]
            return out[::-1]
        for a, b in DIRS:
            nxt = (cell[0] + a, cell[1] + b)
            if 0 <= nxt[0] < len(grid) and 0 <= nxt[1] < len(grid[0]) and grid[nxt[0]][nxt[1]] != '#' and nxt != box and nxt not in before:
                before[nxt] = cell
                todo.append(nxt)
    return None


def first_attempt(grid, box_only=False, through_box=False):
    at = find(grid)
    free = lambda c: 0 <= c[0] < len(grid) and 0 <= c[1] < len(grid[0]) and grid[c[0]][c[1]] != '#'
    key = lambda box, me: box if box_only else (box, me)
    seen, todo = {key(at['B'], at['S'])}, deque([(at['B'], at['S'], 0)])
    while todo:
        box, me, d = todo.popleft()
        if box == at['T']:
            return d
        for a, b in DIRS:
            nxt, need = (box[0] + a, box[1] + b), (box[0] - a, box[1] - b)
            if free(nxt) and free(need) and way(grid, me, need, None if through_box else box) and key(nxt, box) not in seen:
                seen.add(key(nxt, box))
                todo.append((nxt, box, d + 1))
    return -1


def blocked(grid, r, c):
    """The directions in which a push needs a cell that is a wall or outside the grid."""
    free = lambda a, b: 0 <= a < len(grid) and 0 <= b < len(grid[0]) and grid[a][b] != '#'
    return [NAMES[a, b] for a, b in DIRS if not (free(r + a, c + b) and free(r - a, c - b))]


def trace(grid):
    events = []
    st = dict(todo=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, todo=[(s, st['dist'][s[0]][s[1]][s[2]][s[3]]) for s in st['todo']], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minPushBox(self, grid: list[list[str]]) -> int:
            m, n = len(grid), len(grid[0])
            br = bc = pr = pc = tr = tc = 0
            for r in range(m):
                for c in range(n):
                    if grid[r][c] == 'B': br, bc = r, c
                    elif grid[r][c] == 'S': pr, pc = r, c
                    elif grid[r][c] == 'T': tr, tc = r, c
            dirs = [(-1,0),(1,0),(0,-1),(0,1)]
            def can_reach(sr, sc, er, ec, box_r, box_c):
                if sr == er and sc == ec: return True
                q = deque([(sr, sc)])
                seen = {(sr, sc)}
                while q:
                    r, c = q.popleft()
                    for dr, dc in dirs:
                        nr, nc = r+dr, c+dc
                        if 0<=nr<m and 0<=nc<n and (nr,nc) not in seen and grid[nr][nc]!='#' and (nr,nc)!=(box_r,box_c):
                            if nr==er and nc==ec: return True
                            seen.add((nr,nc)); q.append((nr,nc))
                return False
            INF = float('inf')
            dist = [[[[INF]*n for _ in range(m)] for _ in range(n)] for _ in range(m)]
            dist[br][bc][pr][pc] = 0
            dq = deque([(br, bc, pr, pc)])
            st.update(todo=dq, dist=dist)                       # display only
            goal = (tr, tc)                                     # display only
            rec('start', box=(br, bc), me=(pr, pc), pushes=0)
            while dq:
                bR, bC, pR, pC = dq.popleft()
                pushes = dist[bR][bC][pR][pC]
                now = dict(box=(bR, bC), me=(pR, pC), pushes=pushes)    # display only
                if now['box'] != goal:                          # display only
                    rec('take', walls=blocked(grid, *now['box']), **now)
                try:                                            # so the last step is tied to the return line
                    if bR == tr and bC == tc: return pushes
                finally:
                    if now['box'] == goal:                      # display only
                        rec('done', **now)
                for dr, dc in dirs:
                    nbR, nbC = bR+dr, bC+dc
                    needR, needC = bR-dr, bC-dc
                    if not (0<=nbR<m and 0<=nbC<n) or grid[nbR][nbC]=='#': continue
                    if not (0<=needR<m and 0<=needC<n) or grid[needR][needC]=='#': continue
                    now.update(dir=NAMES[dr, dc], next=(nbR, nbC), need=(needR, needC), way=way(grid, (pR, pC), (needR, needC), (bR, bC)))    # display only
                    if not can_reach(pR, pC, needR, needC, bR, bC):
                        rec('cant', **now)
                        continue
                    if dist[nbR][nbC][bR][bC] > pushes+1:
                        dist[nbR][nbC][bR][bC] = pushes+1
                        dq.append((nbR, nbC, bR, bC))
                        rec('push', **now)
                    else:                                       # display only
                        rec('seen', **now)
            return -1

    assert Solution().minPushBox([list(r) for r in grid]) == by_steps(grid)
    return events


def count(x, what):
    return f"{x} {what}{'' if x == 1 else 'es'}"


def words(e, note, first):
    k = e['kind']
    if k == 'start':
        return ("Get the box B to the target T. The player S can push it, but never pull it.",
                note or "Only pushes count. Walking is free, as long as no wall and no box is in the way.", KEY)
    if k == 'done':
        return f"The box is on the target after {count(e['pushes'], 'push')}.", note or "Fewer pushes come out of the queue first, so there can't be a shorter way.", END
    if k == 'take':
        head = 'This is how it begins.' if e['pushes'] == 0 else f"Next in the queue: {count(e['pushes'], 'push')}, and the box is at row {e['box'][0]}, column {e['box'][1]}."
        w = e['walls']
        sub = f"{' and '.join([', '.join(w[:-1]), w[-1]] if len(w) > 1 else w).capitalize()} can't work: there's a wall{' or the edge' if note is None else ''} on one side of the box." if w else 'All four directions have free cells.'
        return head, sub, 1.7
    d = e['dir']
    if k == 'cant':
        return f"To push it {d}, we'd have to stand {BEHIND[d]} it. There's no way to get there.", note or "The box itself is in the way.", KEY if note or first else 1.9
    steps = len(e['way']) - 1
    walk = "We're already" if steps == 0 else f"We walk {steps} step{'' if steps == 1 else 's'} to stand"
    if k == 'seen':
        return f"{walk} {BEHIND[d]} the box. But pushing it {d} gives a situation that we know.", note or "Same place for the box, same place for the player. So skip it.", KEY if note else 1.7
    return (f"{walk} {BEHIND[d]} the box, and push it {d}. That makes {count(e['pushes'] + 1, 'push')}.",
            note or ("Walking is free, no matter how far it is." if steps > 4 else "The new situation goes to the end of the queue." if first else ''), KEY if note else 1.9)


def build(grid, subtitle, notes=None):
    m, n = len(grid), len(grid[0])
    at, notes = find(grid), notes or {}
    sc = Scene('#1263 Minimum Moves to Move a Box: one push at a time', subtitle, side_width=280)
    legend = [(ACTIVE, 'where the player has to stand'), (style('good')[1], 'the walk'), (style('land')[1], 'the box'), (style('gold')[1], 'the target')]
    seen_kinds = set()
    edge = any('#' not in (grid[r][0], grid[r][-1]) for r in range(m))
    for e in trace(grid):
        k, box, me = e['kind'], e['box'], e['me']
        cells = [[{'water': True} if v == '#' else {'style': 'plain'} for v in row] for row in grid]
        put = lambda c, st, label='': cells[c[0]][c[1]].update(style=st, label=label)
        put(at['T'], 'gold', 'T')
        rings = []
        if k in ('push', 'seen'):
            for c in e['way']:
                put(c, 'good', 'T' if c == at['T'] else '')
        if k in ('push', 'seen', 'cant'):
            rings = [(e['need'], REJECT if k == 'cant' else ACTIVE, 4)]
        put(me, 'window', 'S')
        put(box, 'land', 'B')
        if k in ('push', 'seen'):
            put(e['next'], 'region0' if k == 'push' else 'muted', 'B')
            put(box, 'land', '')
            cells[box[0]][box[1]]['label'] = {'up': '↑', 'down': '↓', 'left': '←', 'right': '→'}[e['dir']]
        if k == 'done':
            put(box, 'good', 'B')
        note = notes.get(k if k in ('start', 'done') else (k, box, me) if k == 'take' else (k, box, me, e['dir']), '')
        cap, sub, hold = words(e, note if not (k == 'take' and edge) else None, k not in seen_kinds)
        seen_kinds.add(k)
        side = {(1, 0): 'below', (-1, 0): 'above', (0, 1): 'right', (0, -1): 'left'}
        rows = [(f'box {a},{b}', f"S {side.get((c - a, d - b), f'at {c},{d}')}, {x}", 'good' if k == 'push' and q == len(e['todo']) - 1 else None) for q, ((a, b, c, d), x) in enumerate(e['todo'])]
        sc.frame([GridView(cells, outlines=rings, bridges=False)], cap, sub, hold,
                 side=MapView(rows, 'Queue', headers=('situation', 'player, pushes')), legend=legend, counters={'pushes': e['pushes'] + (k == 'push')})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for g, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert by_steps(g) == first_attempt(g, box_only=True) == first_attempt(g, through_box=True) == want
    assert by_steps(HARD_BACK) == 4 and first_attempt(HARD_BACK, box_only=True) == -1
    assert by_steps(HARD_WALL) == 4 and first_attempt(HARD_WALL, through_box=True) == 2
    return [
        (build(HARD_BACK, 'Hard example: push the box away first, to get to its other side. Answer: 4.', NOTES_BACK),
         "Mark each cell once the box has been there, and never look at it again. That passes all three of LeetCode's examples. Here, the box has to go up first, "
         "and then back through the cell where it started. With that mark, the search gives up and returns -1. The right answer is 4."),
        (build(HARD_WALL, 'Hard example: the shortest way needs a cell that nobody can reach. Answer: 4.', NOTES_WALL),
         "Forget that the box is in the player's way, and you still pass all three of LeetCode's examples. Here, you'd push the box right and then down, for 2. "
         "But once it's at the right edge, it blocks the only way to the cell above it. The real answer is 4."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1. Slashed cells are walls.', NOTES_MAIN)
    finish(sc, 1263, "Watch the last push. The player walks all the way around the wall to get below the box, and that costs nothing.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
