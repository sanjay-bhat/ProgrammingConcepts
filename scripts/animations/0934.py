#!/usr/bin/env python3
"""#934 Shortest Bridge: collect one island, then let it grow until it touches the other one.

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


MAIN = rows('11111 10001 10101 10001 11111')                     # LeetCode example 3
SAMPLES = [(rows('01 10'), 1), (rows('010 000 001'), 2), (MAIN, 1)]

# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# Notes are keyed by (kind of step, square or ring), or by the kind alone, and hold the frame.
# 1) Growing from the first land square only.
HARD_ARM = rows('110000 011110 001100 000100 000001 000011')
NOTES_ARM = {
    'start': "It's in the corner, far away from the other island. But the bridge doesn't have to start here.",
    'whole': "The one at the end of the arm is among them, and it has the shortest way.",
    ('ring', 1): "The coast has moved on all sides at once, also around the end of the arm.",
    'done': "Start from the corner square only, and the search goes through the water along the edge first. That way, it finds a bridge of 8.",
}
# 2) Flooding only to the right and down.
HARD_HOOK = rows('000110 010100 011100 000000 000000 000110')
NOTES_HOOK = {
    'start': "Nothing is above it and nothing is on its left. So is it enough to look right and down?",
    ('flood', (2, 3)): "The island goes on to the left here. Look only right and down, and you'd stop at this square.",
    ('flood', (2, 1)): "And now it even goes up again.",
    'whole': "Without the hook, three of these squares would still be a 1, and they'd look like the other island.",
    'done': "With half of the hook left out, you'd bump into it right away and return 0.",
}


def near(p):
    r, c = p
    return [(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)]


def by_pairs(grid):
    """The slow, certain answer: the smallest distance between a square of one island and one of the other."""
    left = {(r, c) for r, row in enumerate(grid) for c, v in enumerate(row) if v}
    islands = []
    while left:
        part = [left.pop()]
        for p in part:
            new = [q for q in near(p) if q in left]
            left -= set(new)
            part += new
        islands.append(part)
    one, two = islands
    return min(abs(a - c) + abs(b - d) for a, b in one for c, d in two) - 1


def first_only(grid):
    """First attempt 1: one search from the first land square. Land is free and water costs 1, but all in one queue."""
    left = {(r, c): v for r, row in enumerate(grid) for c, v in enumerate(row)}
    start = next(p for p, v in left.items() if v)
    mine = [start]
    for p in mine:
        mine += [q for q in near(p) if left.get(q) and q not in mine]
    cost, queue = {start: 0}, deque([start])
    while queue:
        p = queue.popleft()
        for q in near(p):
            if q in left and q not in cost:
                if left[q] and q not in mine:
                    return cost[p]
                cost[q] = cost[p] + (left[q] == 0)
                queue.append(q)


def right_and_down(grid):
    """First attempt 2: the right search, but the flood only goes right and down."""
    left = {(r, c): v for r, row in enumerate(grid) for c, v in enumerate(row)}
    mine = [next(p for p, v in left.items() if v)]
    for r, c in mine:
        mine += [q for q in ((r + 1, c), (r, c + 1)) if left.get(q) and q not in mine]
    rest = [p for p, v in left.items() if v and p not in mine]
    return min(abs(a - c) + abs(b - d) for a, b in mine for c, d in rest) - 1


def trace(grid):
    events, ring = [], {}                                        # ring: the round in which a water square was filled
    st = dict(stack=(), queue=(), flips=0, job=1)
    want = by_pairs(grid)
    grid = [row[:] for row in grid]

    def rec(kind, **kw):
        events.append(dict(kind=kind, grid=[row[:] for row in grid], stack=list(st['stack']), queue=list(st['queue']), flips=st['flips'],
                           job=st['job'], ring=dict(ring), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def shortestBridge(self, grid: list[list[int]]) -> int:
            n = len(grid)

            start = next((r, c) for r in range(n) for c in range(n) if grid[r][c] == 1)
            grid[start[0]][start[1]] = 2
            stack = [start]
            queue = deque()
            st.update(stack=stack, queue=queue)                  # display only
            rec('start', cell=start)
            while stack:
                r, c = stack.pop()
                new = []                                         # display only
                queue.append((r, c))
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == 1:
                        grid[nr][nc] = 2
                        stack.append((nr, nc))
                        new.append((nr, nc))                     # display only
                rec('flood', cell=(r, c), new=new)

            flips = 0
            st['job'] = 2                                        # display only
            rec('whole')
            while queue:
                for _ in range(len(queue)):
                    r, c = queue.popleft()
                    new = []                                     # display only
                    for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                        if not (0 <= nr < n and 0 <= nc < n) or grid[nr][nc] == 2:
                            continue
                        if grid[nr][nc] == 1:
                            try:                                 # so the last step is tied to the return line
                                return flips
                            finally:
                                rec('done', cell=(r, c), new=[(nr, nc)], answer=flips)
                        grid[nr][nc] = 2
                        queue.append((nr, nc))
                        ring[nr, nc] = flips + 1                 # display only
                        new.append((nr, nc))                     # display only
                    if new:                                      # display only
                        rec('grow', cell=(r, c), new=new)
                flips += 1
                st['flips'] = flips                              # display only
                rec('ring')
            return -1

    assert Solution().shortestBridge(grid) == want
    return events


def at(p):
    return f'({p[0]},{p[1]})'


def words(e, note, seen):
    kind, first = e['kind'], e['kind'] not in seen
    if kind == 'start':
        return f"The first land square we find is {at(e['cell'])}. Mark it with a 2. Its island is going to be ours.", note or "First job: collect the whole island.", KEY
    if kind == 'flood':
        k = len(e['new'])
        cap = f"{at(e['cell'])} goes into the queue. " + ('No new land next to it.' if not k else f"The land next to it is ours, too: {' and '.join(map(at, e['new']))}." if k < 3 else "Three more squares next to it are ours, too.")
        return cap, note, KEY if note else STEP if first else 0.6
    if kind == 'whole':
        k = len(e['queue'])
        return (f"The whole island is marked. All {k} squares are in the queue, and they start together.",
                note or "Second job: let it grow. Any 1 that's left belongs to the other island.", KEY)
    if kind == 'grow':
        k = len(e['new'])
        return (f"{at(e['cell'])} fills {'the water at ' + at(e['new'][0]) if k == 1 else f'{k} water squares'} next to it.",
                note or ("Mark the water right away, so that no other square fills it a second time." if first else ''), KEY if first else 0.9)
    if kind == 'ring':
        k = e['flips']
        return (f"The round is over. {k} full ring{'s' if k > 1 else ''} of water {'are' if k > 1 else 'is'} filled.", note or ("If we touch the other island now, that's the length of the bridge." if first else ''), KEY if note or first else STEP)
    return (f"{at(e['cell'])} touches {at(e['new'][0])}, and that's still a 1. It's the other island. The answer is {e['answer']}.",
            note or "Stepping onto the other island isn't a filled square, so there's nothing to subtract.", END)


def build(grid, subtitle, notes=None):
    n = len(grid)
    sc = Scene('#934 Shortest Bridge: let one island grow', subtitle, height=68 * n + 336, side_width=210)
    notes, seen = notes or {}, set()
    legend = [(style('region0')[1], 'our island'), (style('region1')[1], 'filled water, with its ring'), (style('land')[1], 'land that is still a 1')]
    for e in trace(grid):
        kind = e['kind']
        note = notes.get(kind) or notes.get((kind, e.get('cell', e['flips'])), '')
        cells = [[{'water': True} if v == 0 else {'style': 'land', 'label': '1'} if v == 1 else
                  {'style': f"region{e['ring'].get((r, c), 0)}", 'label': '2', 'sub': f"ring {e['ring'][r, c]}" if (r, c) in e['ring'] else ''}
                  for c, v in enumerate(row)] for r, row in enumerate(e['grid'])]
        rings = [(p, REJECT if kind == 'done' else ACTIVE, 3) for p in e.get('new', ())]
        if 'cell' in e:
            rings.append((e['cell'], ACTIVE, 5))
        items = [(at(p), f"region{e['ring'].get(p, 0)}") for p in (e['queue'] if e['job'] == 2 else e['stack'])]
        if e['job'] == 2:
            items = items[::-1]
        room = max(3, (68 * n - 90) // 38)
        if len(items) > room:
            items = [(f'… {len(items) - room + 1} more', 'muted')] + items[1 - room:]
        cap, sub, hold = words(e, note, seen)
        seen.add(kind)
        sc.frame(GridView(cells, outlines=rings, cell=60), cap, sub, hold, legend=legend, counters={'rings': e['flips']},
                 side=StackView(items, 'Stack' if e['job'] == 1 else 'Queue', note='land to visit' if e['job'] == 1 else 'front on top', empty='(empty)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for grid, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_pairs(grid) == first_only(grid) == right_and_down(grid) == want
    assert by_pairs(HARD_ARM) == 2 and first_only(HARD_ARM) == 8
    assert by_pairs(HARD_HOOK) == 2 and right_and_down(HARD_HOOK) == 0
    return [
        (build(HARD_ARM, 'Hard example: an island with a long arm. Answer: 2.', NOTES_ARM),
         "Start one search from the first land square. Land is free and water costs 1, but they all wait in the same queue. That passes all of LeetCode's examples. "
         "Here, the search gets to the other island through the water first and returns 8. The arm comes much closer, so the answer is 2."),
        (build(HARD_HOOK, 'Hard example: an island that turns back. Answer: 2.', NOTES_HOOK),
         "The first land square is in the top row of its island. So it seems enough to flood to the right and down, and that passes all of LeetCode's examples. "
         "This island turns to the left and up again. You'd take its hook for the other island and return 0. The answer is 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, "LeetCode example 3: 1 = land, slashed = water. Our island gets a 2, and so does the water we fill.")
    finish(sc, 934, "Watch the moment when the whole ring is in the queue. All of its squares grow at the same time, so the closest one arrives first.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
