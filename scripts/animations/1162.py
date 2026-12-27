#!/usr/bin/env python3
"""#1162 As Far from Land as Possible: all the land spreads at once, and the last square reached is the answer.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403


def rows(text):
    return [[int(v) for v in row] for row in text.split()]


MAIN = rows('101 000 101')                                       # LeetCode example 1
SAMPLES = [(MAIN, 2), (rows('100 000 000'), 4)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, square), or by the kind alone, and hold the frame.
# 1) Searching in growing squares around each water square.
HARD_SQUARES = rows('01000 00010 00000 00000 00001')
NOTES_SQUARES = {
    'start': "Look at the bottom left corner. Which land is nearest: (1,3), (0,1) or (4,4)?",
    ('spread', (4, 3)): "The wave from (4,4) runs along the bottom row, straight towards the corner.",
    ('spread', (4, 1)): "The corner is reached from the right, by the wave from (4,4). It took 4 steps.",
    'done': "Search in growing squares around the corner, and you'd meet (1,3) first. That's 6 steps away, so you'd return 6.",
}
# 2) One sweep from the top left.
HARD_SWEEP = rows('00100 00000 00000 00000 10001')
NOTES_SWEEP = {
    'start': "Two of the three pieces of land are in the last row. Everybody above them has to hear of them, too.",
    ('spread', (4, 4)): "This wave goes up and to the left. A single sweep from the top left never looks in these directions.",
    ('spread', (0, 2)): "And this one goes down and to both sides.",
    'done': "Sweep once from the top left, and (3,4) only knows the land at the top. You'd say it's 5 steps away, although land is right below it.",
}


def near(r, c):
    return [(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)]


def by_pairs(grid):
    """The slow, certain answer: every water square against every land square."""
    spots = {(r, c): v for r, row in enumerate(grid) for c, v in enumerate(row)}
    land = [p for p, v in spots.items() if v]
    return max(min(abs(r - a) + abs(c - b) for a, b in land) for (r, c), v in spots.items() if not v)


def growing_squares(grid):
    """First attempt 1: search outwards in squares, and stop at the first one with land in it."""
    n, best = len(grid), -1
    for r in range(n):
        for c in range(n):
            if grid[r][c] == 0:
                for k in range(1, n):
                    found = [abs(r - a) + abs(c - b) for a in range(n) for b in range(n) if grid[a][b] and max(abs(r - a), abs(c - b)) == k]
                    if found:
                        best = max(best, min(found))
                        break
    return best


def one_sweep(grid):
    """First attempt 2: every square asks the one above and the one on the left, once."""
    dist = {}
    for r, row in enumerate(grid):
        for c, v in enumerate(row):
            dist[r, c] = 0 if v else min(dist.get((r - 1, c), 999), dist.get((r, c - 1), 999)) + 1
    return max([d for d in dist.values() if 0 < d < 999], default=-1)


def trace(grid):
    events = []
    st = dict(dist=(), queue=(), farthest=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, dist=[row[:] for row in st['dist']], queue=list(st['queue']), farthest=st['farthest'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxDistance(self, grid: list[list[int]]) -> int:
            n = len(grid)
            dist = [[0 if value == 1 else -1 for value in row] for row in grid]
            queue = deque((r, c) for r in range(n) for c in range(n) if grid[r][c] == 1)
            st.update(dist=dist, queue=queue)                    # display only
            rec('start')

            farthest = 0
            while queue:
                r, c = queue.popleft()
                farthest = dist[r][c]
                st['farthest'] = farthest                        # display only
                new = []                                         # display only
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < n and 0 <= nc < n and dist[nr][nc] == -1:
                        dist[nr][nc] = dist[r][c] + 1
                        queue.append((nr, nc))
                        new.append((nr, nc))                     # display only
                rec('spread' if new else 'nothing', cell=(r, c), new=new)

            try:                                                 # so the last step is tied to the return line
                return farthest if farthest > 0 else -1
            finally:
                rec('done', cell=(r, c))

    assert Solution().maxDistance(grid) == by_pairs(grid)
    return events


def at(p):
    return f'({p[0]},{p[1]})'


def words(e, note, seen):
    kind = e['kind']
    if kind == 'start':
        k = len(e['queue'])
        return (f"All {k} land squares go into the queue. They start together, at distance 0.",
                note or "Nobody has to look for the nearest land. The nearest land is going to arrive first.", KEY)
    r, c = e['cell']
    d = e['dist'][r][c]
    if kind == 'spread':
        new, first = e['new'], ('spread', d) not in seen
        names = at(new[0]) if len(new) == 1 else ', '.join(map(at, new[:-1])) + ' and ' + at(new[-1])
        sub = {0: "They get their number right away, so no other wave takes them again.", 1: "Everything at distance 0 has had its turn. Now the squares at distance 1 go on."}
        return (f"{at((r, c))} is at distance {d}. It reaches {names}, so that's distance {d + 1}.", note or (sub.get(d, '') if first else ''), KEY if note or first and d < 2 else STEP)
    if kind == 'nothing':
        return f"{at((r, c))} is at distance {d}. All of its neighbours have been reached.", note, 0.8
    return (f"The queue is empty. The last square was {at((r, c))}, at distance {d}. The answer is {d}.",
            note or "Squares leave the queue in the order of their distance, so the last one is the farthest.", END)


def build(grid, subtitle, notes=None):
    n = len(grid)
    size = 72 if n < 5 else 60
    sc = Scene('#1162 As Far from Land as Possible: one wave from all the land', subtitle, height=(size + 10) * max(n, 3) + 320, side_width=230)
    notes, seen = notes or {}, set()
    legend = [(style('land')[1], 'land'), (ACTIVE, 'taking its turn'), (style('region1')[1], 'colour = distance')]
    for e in trace(grid):
        kind = e['kind']
        note = notes.get(kind) or notes.get((kind, e.get('cell')), '')
        cells = [[{'style': 'land', 'label': '0', 'sub': 'land'} if v == 0 else {'water': True} if v < 0 else {'style': f'region{v}', 'label': str(v)} for v in row] for row in e['dist']]
        rings = [(p, REJECT, 3) for p in e.get('new', ())]
        if 'cell' in e:
            rings.append((e['cell'], ACTIVE, 5))
        shade = lambda p: 'land' if e['dist'][p[0]][p[1]] == 0 else f"region{e['dist'][p[0]][p[1]]}"
        items = [(f"{at(p)}: {e['dist'][p[0]][p[1]]}", shade(p)) for p in e['queue']]
        room = max(4, ((size + 10) * n - 80) // 38)
        if len(items) > room:
            items = items[:room - 1] + [(f'… {len(items) - room + 1} more', 'muted')]
        cap, sub, hold = words(e, note, seen)
        seen.add((kind, e['dist'][e['cell'][0]][e['cell'][1]] if 'cell' in e else 0))
        sc.frame(GridView(cells, outlines=rings, bridges=False, cell=size), cap, sub, hold, legend=legend, counters={'distance': e['farthest']},
                 side=StackView(items[::-1], 'Queue', note='front on top', empty='(empty)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for grid, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_pairs(grid) == growing_squares(grid) == one_sweep(grid) == want
    assert by_pairs(HARD_SQUARES) == 4 and growing_squares(HARD_SQUARES) == 6
    assert by_pairs(HARD_SWEEP) == 3 and one_sweep(HARD_SWEEP) == 5
    return [
        (build(HARD_SQUARES, 'Hard example: the first land you see is not the nearest. Answer: 4.', NOTES_SQUARES),
         "Search around each water square in growing squares, and stop at the first land. That passes both of LeetCode's examples. But the corner of such a square is farther "
         "away than the middle of its side. Here, you'd find land at 6 steps and miss the one at 4. The answer is 4."),
        (build(HARD_SWEEP, 'Hard example: land below and on the right. Answer: 3.', NOTES_SWEEP),
         "Sweep over the grid once, and let each square ask the one above and the one on the left. That passes both of LeetCode's examples, too. Here, the squares never hear of the "
         "land below them, and you'd return 5. The answer is 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, "LeetCode example 1: slashed = water that hasn't been reached. The numbers are steps to the nearest land.")
    finish(sc, 1162, "Watch the queue. All four corners are in it before the first step, and the square that leaves it last is the answer.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
