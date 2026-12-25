#!/usr/bin/env python3
"""#778 Swim in Rising Water: always go to the square that floods first, wherever it is.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import heapq
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[0, 1, 2, 3, 4], [24, 23, 22, 21, 5], [12, 13, 14, 15, 16], [11, 17, 18, 19, 20], [10, 9, 8, 7, 6]]   # LeetCode example 2
SAMPLES = [([[0, 2], [1, 3]], 3), (MAIN, 16)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, row, column), or by 'start' / 'done', and hold the frame.
# 1) Walk on from where you are, always to the lowest neighbor, and never look back.
HARD_WALK = [[0, 1, 2, 3], [5, 13, 14, 4], [6, 12, 15, 11], [7, 8, 9, 10]]
NOTES_WALK = {
    'start': "Two ways lead around the high ground in the middle. The one along the top looks better at first.",
    ('push', 1, 3): "The top path is stuck now. The only ways on are 14 and 11. But the 5 at the start is still in the heap.",
    ('pop', 1, 0): "The lowest entry isn't next to us. It's back at the start, and the heap hasn't forgotten it.",
    'done': "Walk on from the 4 without looking back, and you'd need time 11.",
}
# 2) Starting at time 0, no matter how high the first square is.
HARD_START = [[7, 2, 1], [3, 8, 0], [4, 5, 6]]
NOTES_START = {
    'start': "The first square is almost the highest one. Can we just set off at time 0?",
    ('pop', 0, 0): "Until time 7, even the square we're standing on is dry. So the clock starts at 7, not at 0.",
    ('push', 0, 0): "Both neighbors are lower. But nobody gets there before time 7.",
    'done': "Start the clock at 0, and you'd return 6. Then you'd have swum away from a dry square.",
}


def by_waiting(grid):
    """The slow, certain answer: for each time, see how far the water reaches."""
    n = len(grid)
    for t in range(n * n):
        seen = {(0, 0)} if grid[0][0] <= t else set()
        todo = list(seen)
        while todo:
            r, c = todo.pop()
            for p in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if p not in seen and 0 <= p[0] < n and 0 <= p[1] < n and grid[p[0]][p[1]] <= t:
                    seen.add(p)
                    todo.append(p)
        if (n - 1, n - 1) in seen:
            return t


def walk(grid):
    """First attempt 1: always step to the lowest neighbor; step back only when there's none."""
    n, path, seen, high = len(grid), [(0, 0)], {(0, 0)}, grid[0][0]
    while path[-1] != (n - 1, n - 1):
        r, c = path[-1]
        near = [(grid[a][b], a, b) for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)) if 0 <= a < n and 0 <= b < n and (a, b) not in seen]
        if not near:
            path.pop()
            continue
        h, a, b = min(near)
        path.append((a, b))
        seen.add((a, b))
        high = max(high, h)
    return high


def from_zero(grid):
    """First attempt 2: the right search, but the clock starts at 0."""
    n, heap, seen = len(grid), [(0, 0, 0)], set()
    while heap:
        t, r, c = heapq.heappop(heap)
        if (r, c) in seen:
            continue
        seen.add((r, c))
        if r == c == n - 1:
            return t
        for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= a < n and 0 <= b < n:
                heapq.heappush(heap, (max(t, grid[a][b]), a, b))


def trace(grid):
    events = []
    st = dict(heap=[], seen=[], now=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, heap=sorted(st['heap']), seen=list(st['seen']), now=st['now'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def swimInWater(self, grid: list[list[int]]) -> int:
            n = len(grid)
            heap = [(grid[0][0], 0, 0)]
            st['heap'] = heap                                   # display only
            rec('start')
            visited = [[False] * n for _ in range(n)]
            while heap:
                elev, r, c = heapq.heappop(heap)
                if visited[r][c]:
                    rec('skip', r=r, c=c, t=elev)
                    continue
                visited[r][c] = True
                before, st['now'] = st['now'], elev             # display only
                st['seen'].append((r, c))
                if (r, c) != (n - 1, n - 1):                    # display only
                    rec('pop', r=r, c=c, t=elev, before=before)
                if r == n - 1 and c == n - 1:
                    try:                                        # so the step is tied to the return line
                        return elev
                    finally:
                        rec('done', r=r, c=c, t=elev)
                new = []                                        # display only
                free = sum(0 <= a < n and 0 <= b < n and not visited[a][b] for a, b in ((r-1, c), (r+1, c), (r, c-1), (r, c+1)))  # display only
                for nr, nc in [(r-1,c),(r+1,c),(r,c-1),(r,c+1)]:
                    if 0 <= nr < n and 0 <= nc < n and not visited[nr][nc]:
                        heapq.heappush(heap, (max(elev, grid[nr][nc]), nr, nc))
                        new.append((nr, nc))                    # display only
                        if len(new) == free:                    # display only
                            rec('push', r=r, c=c, t=elev, new=new)
            return -1

    assert Solution().swimInWater([row[:] for row in grid]) == by_waiting(grid)
    return events


def both(xs):
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else f"{', '.join(xs[:-1])} and {xs[-1]}"


def words(e, grid, note, seen):
    k = e['kind']
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return ("Get from the top left to the bottom right. At time t, all the squares up to height t are under water.",
                note or "The heap is a to-do list that always hands out the earliest entry. At first, it only has the start.", KEY if note else 3.4)
    t, h = e['t'], grid[e['r']][e['c']]
    if k == 'done':
        return f"The earliest entry is the goal itself. We can be there at time {t}.", note or "Every other way that's still open would take at least as long.", END
    if k == 'skip':
        return f"Height {h} came up a second time. We've been there, so skip it.", note, KEY if note else 0.9
    if k == 'pop':
        if t > h and e['before'] >= t:
            low = 'low' not in seen
            seen.add('low')
            return (f"Go to height {h}. It's been under water for a while, but we can't be here before time {t}.",
                    note or ("The highest square on the way decides, so the time stays the same." if low else ''), KEY if note or low else 1.0)
        if e['before'] and t > e['before'] + 1:
            return f"The earliest entry is {t}. So the water has to rise from {e['before']} to {t}.", note or "We've been to every square that we could reach before that. There's no way around waiting.", KEY
        return f"The earliest entry is {t}. At that time, height {h} is under water, so go there.", note, KEY if note else 1.7 if first else 0.9
    hs = [grid[a][b] for a, b in e['new']]
    return (f"Put {'its neighbor' if len(hs) == 1 else 'its neighbors'} {both(hs)} into the heap.",
            note or ("Each entry has the time when we could be there: the highest square so far." if first else ''), KEY if note else 2.4 if first else 0.9)


def build(grid, subtitle, notes=None):
    n = len(grid)
    sc = Scene('#778 Swim in Rising Water: the earliest square first', subtitle, side_width=300)
    legend = [(style('window')[1], 'visited'), (style('gold')[1], 'in the heap'), (ACTIVE, 'now')]
    seen = set()
    for e in trace(grid):
        k = e['kind']
        note = (notes or {}).get((k, e['r'], e['c']) if k in ('pop', 'push', 'skip') else k, '')
        waiting = {(r, c) for _, r, c in e['heap']}
        cells = [[{'style': 'plain', 'label': str(grid[r][c])} for c in range(n)] for r in range(n)]
        for r, c in waiting:
            cells[r][c]['style'] = 'gold'
        for r, c in e['seen']:
            cells[r][c]['style'] = 'window'
        if k in ('pop', 'push', 'skip', 'done'):
            cells[e['r']][e['c']]['style'] = 'good' if k == 'done' else 'active'
        new = set(e.get('new', ()))
        rings = [(p, ACTIVE, 4) for p in new]
        once = sorted(set(e['heap']))
        times = [e['heap'].count(x) for x in once]
        rows = [(str(t), f'{grid[r][c]} at ({r},{c})' + (f' x{q}' if q > 1 else ''), *(['gold'] if (r, c) in new else [])) for (t, r, c), q in zip(once[:5], times)]
        if len(once) > 5:
            rows.append(('later', f"{sum(times[5:])} more"))
        cap, sub, hold = words(e, grid, note, seen)
        sc.frame([GridView(cells, outlines=rings, bridges=False, cell=66 if n < 5 else 56)], cap, sub, hold,
                 side=MapView(rows, 'The heap', headers=('time', 'height'), empty='(empty)'), counters={'time': e['now']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for g, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert by_waiting(g) == walk(g) == from_zero(g) == want
    assert by_waiting(HARD_WALK) == 10 and walk(HARD_WALK) == 11
    assert by_waiting(HARD_START) == 7 and from_zero(HARD_START) == 6
    return [
        (build(HARD_WALK, 'Hard example: a tempting path along the top. Answer: 10.', NOTES_WALK),
         "Stand on a square, always step to the lowest neighbor, and remember the highest one. That passes both of LeetCode's examples. Here the top row looks "
         "good at first and then ends at an 11. The way down the left side only needs 10, but you'd have to go back for it."),
        (build(HARD_START, 'Hard example: the first square is high. Answer: 7.', NOTES_START),
         "In both of LeetCode's examples, the first square has height 0. So it doesn't matter if you start the clock at 0 or at the height of that square. "
         "Here it does: with 0, you'd return 6. But the start is dry until time 7."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: a path like a snail shell')
    finish(sc, 778, "Watch time 5: there's nothing lower left to visit, so the water has to rise all the way to 16.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
