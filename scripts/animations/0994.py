#!/usr/bin/env python3
"""#994 Rotting Oranges: all the rotten oranges start in the same minute.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[2, 1, 1], [1, 1, 0], [0, 1, 1]]                         # LeetCode example 1
SAMPLES = [(MAIN, 4), ([[2, 1, 1], [0, 1, 1], [1, 0, 1]], -1), ([[0, 2]], 0)]

# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# Notes are keyed by (kind of step, square or minute), or by the kind alone, and hold the frame.
# 1) Following only one rotten orange.
HARD_TWO = [[2, 1, 1, 1, 0], [0, 1, 0, 1, 1], [0, 1, 1, 1, 2]]
NOTES_TWO = {
    'start': "There are two rotten oranges, far apart. Both of them go into the queue before the first minute.",
    ('minute', 1): "Two oranges get their turn in this minute. They work at the same time, not one after the other.",
    ('rot', (2, 3)): "From the top left, the way to this orange is five steps long. The other rotten one is right next to it.",
    ('minute', 2): "The two waves are coming towards each other now.",
    'done': "Follow only the rotten orange at the top left, and you'd say 5.",
}
# 2) Looking for lonely oranges to find the -1.
HARD_PAIR = [[2, 1, 0, 1], [1, 1, 0, 1]]
NOTES_PAIR = {
    'start': "Every fresh orange has a neighbour here. So is everybody going to rot?",
    ('minute', 2): "The left side is nearly done. Nothing has happened on the right.",
    ('minute', 3): "Two are still fresh, so the clock goes on. But only one orange is left in the queue.",
    'done': "The two on the right have each other, but no rot can get to them. Looking for lonely oranges wouldn't have found that.",
}


def around(r, c):
    return [(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)]


def by_scanning(grid):
    """The slow, certain answer: go through the whole grid every minute."""
    now = {(r, c): v for r, row in enumerate(grid) for c, v in enumerate(row)}
    minutes = 0
    while True:
        new = [p for p, v in now.items() if v == 1 and any(now.get(q) == 2 for q in around(*p))]
        if not new:
            return -1 if 1 in now.values() else minutes
        now.update({p: 2 for p in new})
        minutes += 1


def first_only(grid):
    """First attempt 1: a search from the first rotten orange. The others are just oranges on the way."""
    now = {(r, c): v for r, row in enumerate(grid) for c, v in enumerate(row)}
    start = next((p for p, v in now.items() if v == 2), None)
    far = {start: 0} if start else {}
    queue = deque(far)
    while queue:
        p = queue.popleft()
        for q in around(*p):
            if now.get(q) and q not in far:
                far[q] = far[p] + 1
                queue.append(q)
    if any(v == 1 and p not in far for p, v in now.items()):
        return -1
    return max([d for p, d in far.items() if now[p] == 1], default=0)


def lonely_check(grid):
    """First attempt 2: -1 if a fresh orange has no neighbour. Otherwise, wait until nothing changes."""
    now = {(r, c): v for r, row in enumerate(grid) for c, v in enumerate(row)}
    if any(v == 1 and not any(now.get(q) for q in around(*p)) for p, v in now.items()):
        return -1
    minutes = 0
    while True:
        new = [p for p, v in now.items() if v == 1 and any(now.get(q) == 2 for q in around(*p))]
        if not new:
            return minutes
        now.update({p: 2 for p in new})
        minutes += 1


def trace(grid):
    events, turned = [], {}                                      # turned: the minute each orange went bad, for the drawing
    st = dict(queue=(), fresh=0, minutes=0, left=0)
    want = by_scanning(grid)

    def rec(kind, **kw):
        events.append(dict(kind=kind, grid=[r[:] for r in grid], queue=list(st['queue']), turned=dict(turned),
                           fresh=st['fresh'], minutes=st['minutes'], left=st['left'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def orangesRotting(self, grid):
            m, n = len(grid), len(grid[0])
            queue = deque()
            fresh = 0
            for r in range(m):
                for c in range(n):
                    if grid[r][c] == 2:
                        queue.append((r, c))
                        turned[r, c] = 0                         # display only
                    elif grid[r][c] == 1:
                        fresh += 1
            st.update(queue=queue, fresh=fresh, left=0)          # display only
            minutes = 0
            rec('start')
            while queue and fresh > 0:
                minutes += 1
                st.update(minutes=minutes, left=len(queue))      # display only
                rec('minute')
                for _ in range(len(queue)):
                    r, c = queue.popleft()
                    st['left'] -= 1                              # display only
                    hit = 0                                      # display only
                    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < m and 0 <= nc < n and grid[nr][nc] == 1:
                            grid[nr][nc] = 2
                            fresh -= 1
                            queue.append((nr, nc))
                            turned[nr, nc] = minutes             # display only
                            st['fresh'] = fresh                  # display only
                            hit += 1                             # display only
                            rec('rot', cell=(r, c), new=(nr, nc))
                    if not hit:                                  # display only
                        rec('nothing', cell=(r, c))
            try:                                                 # so the last step is tied to the return line
                return minutes if fresh == 0 else -1
            finally:
                rec('done')

    answer = Solution().orangesRotting(grid)
    assert answer == want
    events[-1]['answer'] = answer
    return events


def at(p):
    return f'({p[0]},{p[1]})'


def words(e, note, seen):
    kind, first = e['kind'], e['kind'] not in seen
    if kind == 'start':
        k = len(e['queue'])
        return (f"Put {'the rotten orange' if k == 1 else ('both' if k == 2 else f'all {k}') + ' rotten oranges'} into the queue, and count the fresh ones: {e['fresh']}.",
                note or "The queue holds the oranges that still have to infect their neighbours. The minutes start at 0.", KEY)
    if kind == 'minute':
        k = e['left']
        return (f"Minute {e['minutes']}. {k} orange{'s get their' if k > 1 else ' gets its'} turn.",
                note or ("Only the ones that are in the queue now. Whoever joins has to wait for the next minute." if k > 1 and 'round' not in seen else ''),
                KEY if note or (k > 1 and 'round' not in seen) else STEP)
    if kind == 'rot':
        return (f"{at(e['cell'])} infects {at(e['new'])}. {'Nothing is' if not e['fresh'] else str(e['fresh']) + (' is' if e['fresh'] == 1 else ' are')} fresh now.",
                note or ("It turns rotten right away, so nobody else can infect it a second time. It joins the end of the queue." if first else ''), KEY if note or first else STEP)
    if kind == 'nothing':
        return f"{at(e['cell'])} has no fresh neighbour.", note, KEY if note else 0.8
    if e['answer'] < 0:
        return f"The queue is empty, but {e['fresh']} oranges are still fresh. The answer is -1.", note, END
    return (f"Nothing is fresh any more, so we stop. The answer is {e['answer']}.",
            note or f"There's still an orange in the queue. If we went on, we'd count a minute in which nothing happens.", END)


def build(grid, subtitle, notes=None):
    sc = Scene('#994 Rotting Oranges: everybody starts at once', subtitle, side_width=250)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'infects its neighbours'), (style('land')[1], 'fresh'), (style('bad')[1], 'rotten, with its minute')]
    for e in trace([r[:] for r in grid]):
        kind = e['kind']
        note = notes.get(kind) or notes.get((kind, e.get('new', e['minutes'])), '')
        cells = [[{'water': True} if v == 0 else {'style': 'land', 'label': '1'} if v == 1 else
                  {'style': 'bad', 'label': '2', 'sub': f"min {e['turned'][r, c]}"} for c, v in enumerate(row)] for r, row in enumerate(e['grid'])]
        rings = []
        if 'cell' in e:
            rings.append((e['cell'], ACTIVE, 5))
        if kind == 'rot':
            rings.append((e['new'], REJECT, 4))
        if kind == 'minute':
            rings = [(p, ACTIVE, 4) for p in e['queue']]
        items = [(at(p), 'active' if i < e['left'] else 'bad') for i, p in enumerate(e['queue'])]
        cap, sub, hold = words(e, note, seen)
        seen.add(kind)
        if kind == 'minute' and e['left'] > 1:
            seen.add('round')
        sc.frame(GridView(cells, outlines=rings, cell=74), cap, sub, hold, legend=legend,
                 counters={'minute': e['minutes'], 'fresh': e['fresh']},
                 side=StackView(items[::-1], 'Queue', note='front on top', empty='(empty)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for grid, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_scanning(grid) == first_only(grid) == lonely_check(grid) == want
    assert by_scanning(HARD_TWO) == 3 and first_only(HARD_TWO) == 5
    assert by_scanning(HARD_PAIR) == -1 and lonely_check(HARD_PAIR) == 2
    return [
        (build(HARD_TWO, 'Hard example: two rotten oranges, one in each corner. Answer: 3.', NOTES_TWO),
         "In all of LeetCode's examples, there's exactly one rotten orange. So a search from the first one you find passes them all. Here, there are two, "
         "and you'd return 5. They spread at the same time and meet in the middle, so the answer is 3."),
        (build(HARD_PAIR, 'Hard example: two fresh oranges that only have each other. Answer: -1.', NOTES_PAIR),
         "To find the -1, you could look for a fresh orange without neighbours. That passes all of LeetCode's examples. Here, everybody has a neighbour, and "
         "you'd return 2. But two of the oranges only have each other, and no rot ever gets there. The answer is -1."),
    ]


def main():
    args = cli()
    sc = build(MAIN, "LeetCode example 1: 1 = fresh, 2 = rotten, slashed = no orange. Below each 2 is the minute when it went bad.")
    finish(sc, 994, "Watch the queue. Only the oranges that are in it when a minute begins get their turn. The new ones wait for the next minute.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
