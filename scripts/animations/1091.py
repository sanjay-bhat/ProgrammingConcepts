#!/usr/bin/env python3
"""#1091 Shortest Path in Binary Matrix: go in rings, and the first time you find a square is the shortest.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'          # the input isn't one of LeetCode's examples, or adds to one

STYLES['dark'] = ('#39424e', '#39424e', '#ffffff')              # a wall

MAIN = ["00011", "01101", "01000", "00110", "10010"]
SAMPLES = [(["01", "10"], 2), (["000", "110", "110"], 4), (["100", "110", "110"], -1)]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by the square that is served, or by 'start' / 'done', and hold the frame.
# 1) Only right, down and down-right, because the goal is there.
HARD_LEFT = ["00000", "11110", "00000", "01111", "00000"]
NOTES_LEFT = {
    'start': "The goal is at the bottom right. But the two gaps in the walls are on opposite sides.",
    (1, 4): "Through the first gap. From here, the way goes to the left, away from the goal.",
    (3, 0): "The second gap is all the way on the left. Only now can we turn towards the goal.",
    'done': "Go only right, down and down-right, and you'd be stuck in the third row. You'd return -1.",
}
# 2) One long walk that tries the diagonal first, and takes the first way that arrives.
HARD_GREEDY = ["01000", "00000", "10000", "11011", "11100"]
NOTES_GREEDY = {
    'start': "The only gap in the fourth row is in the middle. A walk that rushes to the bottom right goes past it.",
    (2, 2): "The gap is straight below, and it already has a 4. A walk that prefers to go sideways leaves it for later.",
    'done': "Follow one path, diagonal first, and it wanders around the open part. It arrives after 14 squares.",
}


def by_relaxing(grid):
    """The slow, certain answer: improve all distances until nothing changes."""
    n, far = len(grid), 10 ** 9
    dist = [[far] * n for _ in range(n)]
    dist[0][0] = far if grid[0][0] else 1
    changed = True
    while changed:
        changed = False
        for r in range(n):
            for c in range(n):
                near = min(dist[x][y] + 1 for x in range(max(0, r-1), min(n, r+2)) for y in range(max(0, c-1), min(n, c+2)))
                if not grid[r][c] and near < dist[r][c] and near < far:
                    dist[r][c], changed = near, True
    return dist[-1][-1] if dist[-1][-1] < far else -1


def three_ways(grid):
    """First attempt 1: rings, but only right, down and down-right."""
    n, ring, seen = len(grid), [(0, 0)], {(0, 0)}
    if grid[0][0] or grid[-1][-1]:
        return -1
    k = 1
    while ring:
        if (n-1, n-1) in ring:
            return k
        new = {(r+a, c+b) for r, c in ring for a, b in ((0, 1), (1, 0), (1, 1)) if r+a < n and c+b < n and not grid[r+a][c+b]} - seen
        seen |= new
        ring, k = list(new), k + 1
    return -1


def one_walk(grid):
    """First attempt 2: walk towards the goal, diagonal first, and return the first way that arrives."""
    n, seen = len(grid), set()

    def go(r, c, k):
        if not (0 <= r < n and 0 <= c < n) or grid[r][c] or (r, c) in seen:
            return -1
        if r == c == n-1:
            return k
        seen.add((r, c))
        for a, b in ((1, 1), (0, 1), (1, 0), (-1, 1), (1, -1), (0, -1), (-1, 0), (-1, -1)):
            got = go(r+a, c+b, k+1)
            if got > 0:
                return got
        return -1
    return -1 if grid[-1][-1] else go(0, 0, 1)


def trace(rows):
    events, dists, came = [], {(0, 0): 1}, {}
    want = by_relaxing([list(map(int, r)) for r in rows])
    queue = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, dists=dict(dists), queue=list(queue), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    from collections import deque

    class Solution:
        def shortestPathBinaryMatrix(self, grid: list[list[int]]) -> int:
            nonlocal queue
            n = len(grid)
            if grid[0][0] == 1 or grid[n-1][n-1] == 1:
                return -1
            if n == 1:
                return 1

            queue = deque([(0, 0, 1)])
            grid[0][0] = 1
            rec('start')
            dirs = [(0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)]

            while queue:
                r, c, dist = queue.popleft()
                new = [(r+a, c+b) for a, b in dirs if 0 <= r+a < n and 0 <= c+b < n and grid[r+a][c+b] == 0]
                if not new:
                    rec('nothing', cell=(r, c), dist=dist)
                for dr, dc in dirs:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == 0:
                        dists[(nr, nc)], came[(nr, nc)] = dist + 1, (r, c)
                        if nr == n-1 and nc == n-1:
                            way = [(nr, nc)]
                            while way[-1] in came:
                                way.append(came[way[-1]])
                            try:
                                return dist + 1
                            finally:
                                rec('done', cell=(r, c), ans=dist + 1, way=way[::-1])
                        grid[nr][nc] = 1
                        queue.append((nr, nc, dist + 1))
                        if (nr, nc) == new[-1]:
                            rec('found', cell=(r, c), dist=dist, new=new)
            return -1

    assert Solution().shortestPathBinaryMatrix([list(map(int, r)) for r in rows]) == want == events[-1]['ans']
    return events


def a(k):
    return f"an {k}" if k in (8, 11, 18) else f"a {k}"


def words(e, notes, seen):
    k = e['kind']
    note = (notes or {}).get(k) or (notes or {}).get(e.get('cell') if k != 'done' else None, '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return ("How many squares does the shortest way to the bottom right have?",
                note or "You can step to all eight squares around you. The start counts, so it has a 1.", KEY if note else 2.8)
    if k == 'done':
        return (f"The bottom right square gets {a(e['ans'])}. That's the answer.",
                note or f"It was found from {a(e['ans'] - 1)}, and no smaller number is left. So no way can be shorter.", END)
    r, c = e['cell']
    d = e['dist']
    waiting = [x[2] for x in e['queue']]
    over = waiting and waiting[0] == d + 1                      # the last square of its ring
    if k == 'nothing':
        head = f"Serve ({r},{c}). There's nothing new around it."
        why = "Its neighbors are walls, or they have a number already." if first else ''
    else:
        m = len(e['new'])
        head = f"Serve ({r},{c}), {a(d)}. " + (f"It finds one new square, and that gets {a(d + 1)}." if m == 1 else f"It finds {m} new squares, and they get {a(d + 1)}.")
        why = "Everyone new goes to the back of the queue." if first else ''
    if over and d > 1 and len(waiting) > 1 and 'ring' not in seen:
        seen.add('ring')
        return head, note or f"That was the last {d}. Only {d + 1}s are waiting now. Which squares will get {a(d + 2)}?", KEY
    return head, note or why, KEY if note else 2.4 if why else 1.3


def build(rows, subtitle, notes=None):
    sc = Scene('#1091 Shortest Path in Binary Matrix: go in rings', subtitle, side_width=230)
    legend = [(ACTIVE, 'served now'), (style('gold')[1], 'just found'), (style('window')[1], 'has its number'), ('#39424e', 'wall')]
    seen, n = set(), len(rows)
    for e in trace(rows):
        k, new, way = e['kind'], e.get('new', []), e.get('way', [])
        cells = []
        for r, row in enumerate(rows):
            cells.append([])
            for c, v in enumerate(row):
                p = (r, c)
                if v == '1':
                    cells[-1].append({'style': 'dark', 'label': ''})
                elif p in e['dists']:
                    cells[-1].append({'style': 'good' if p in way else 'gold' if p in new else 'window', 'label': str(e['dists'][p])})
                else:
                    cells[-1].append({'style': 'plain', 'label': ''})
        rings = [(e['cell'], ACTIVE, 5)] if k in ('found', 'nothing') else []
        cap, sub, hold = words(e, notes, seen)
        items = [f'({r},{c}): {d}' for r, c, d in e['queue']]
        lg = [(style('good')[1], 'a shortest way'), (style('window')[1], 'also reached'), ('#39424e', 'wall')] if k == 'done' else legend
        sc.frame(GridView(cells, outlines=rings, bridges=False, cell=60), cap, sub, hold,
                 side=StackView(items[::-1], 'Queue', note='the top one is next', empty='(empty)'),
                 counters={'answer': e['ans']} if k == 'done' else {'waiting': len(items)}, legend=lg)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    num = lambda rows: [list(map(int, r)) for r in rows]
    for rows, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_relaxing(num(rows)) == three_ways(num(rows)) == one_walk(num(rows)) == want
    assert by_relaxing(num(HARD_LEFT)) == 13 and three_ways(num(HARD_LEFT)) == -1
    assert by_relaxing(num(HARD_GREEDY)) == 6 and one_walk(num(HARD_GREEDY)) == 14
    return [
        (build(HARD_LEFT, 'Hard example: the way has to go left for a while. Answer: 13.', NOTES_LEFT),
         "The goal is at the bottom right, so going only right, down and down-right seems enough. All of LeetCode's examples come out right that way. "
         "Here, the way has to go back to the left. That version finds no way and returns -1. The answer is 13."),
        (build(HARD_GREEDY, 'Hard example: the first way you find isn\'t the shortest. Answer: 6.', NOTES_GREEDY),
         "Follow one path, always try the diagonal first, and return the length when you arrive. That passes all of LeetCode's examples. Here, that walk "
         "misses the gap and wanders around, and it arrives after 14 squares. In rings, the answer is 6."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'white = free, dark = wall. You can step in all eight directions.')
    finish(sc, 1091, "Watch the queue: the numbers in it never go down from top to bottom. That's why the first number a square gets is the right one.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
