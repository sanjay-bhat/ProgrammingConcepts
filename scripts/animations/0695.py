#!/usr/bin/env python3
"""#695 Max Area of Island: count each square once, and turn it into water when it goes on the list.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0],
        [0, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0], [0, 1, 0, 0, 1, 1, 0, 0, 1, 0, 1, 0, 0],
        [0, 1, 0, 0, 1, 1, 0, 0, 1, 1, 1, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0]]     # LeetCode example 1
SAMPLES = [(MAIN, 6), ([[0] * 8], 0)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, square), or by the kind alone, and hold the frame.
# 1) Turning a square into water only when it leaves the stack.
HARD_LATE = [[1, 1, 1, 0, 0], [1, 1, 1, 0, 1], [0, 0, 0, 0, 1], [1, 1, 1, 1, 1]]
NOTES_LATE = {
    'start': "The block has 6 squares, and the island below it has 7. But in the block, there's more than one way to a square.",
    ('count', (0, 0)): "They turn to water right now, while they're still waiting.",
    ('count', (1, 2)): "It touches (1,1), which is still waiting on the list. That's water already, so it isn't written down again.",
    ('count', (1, 1)): "The same with (1,0). It's still waiting, and it isn't added a second time.",
    ('best', (0, 0)): "Turn the squares to water later, when they leave the stack, and two of them would be counted twice. That's 8.",
    'done': "Counting some squares twice, you'd have said 8, and the wrong island would've won.",
}
# 2) Looking down, up and right, but never left.
HARD_LEFT = [[0, 0, 1, 0, 1], [0, 0, 1, 0, 1], [1, 1, 1, 0, 1], [1, 0, 0, 0, 1]]
NOTES_LEFT = {
    'start': "We go from left to right. So do we ever have to look to the left?",
    ('count', (2, 2)): "The next square is on the left. We haven't been in this row yet, so nobody has seen it.",
    ('count', (3, 0)): "That's square number 6. Without looking left, we'd have stopped at 3.",
    'done': "Never look left, and this island falls apart into two pieces of 3. The other one would've won with 4.",
}


def by_growing(grid):
    """The slow, certain answer: grow each island from every one of its squares until nothing is added."""
    land = {(r, c) for r, row in enumerate(grid) for c, v in enumerate(row) if v}
    best = 0
    for p in land:
        island, size = {p}, 0
        while len(island) > size:
            size = len(island)
            island |= {q for r, c in island for q in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)) if q in land}
        best = max(best, size)
    return best


def fill(grid, late, directions):
    grid, best = [r[:] for r in grid], 0
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if grid[r][c] == 1:
                stack, area = [(r, c)], 0
                grid[r][c] = 1 if late else 0
                while stack:
                    x, y = stack.pop()
                    grid[x][y] = 0
                    area += 1
                    for dr, dc in directions:
                        nx, ny = x + dr, y + dc
                        if 0 <= nx < len(grid) and 0 <= ny < len(grid[0]) and grid[nx][ny] == 1:
                            grid[nx][ny] = 1 if late else 0
                            stack.append((nx, ny))
                best = max(best, area)
    return best


def marked_late(grid):
    """First attempt 1: a square turns to water when it leaves the stack."""
    return fill(grid, True, ((1, 0), (-1, 0), (0, 1), (0, -1)))


def never_left(grid):
    """First attempt 2: the search looks down, up and right."""
    return fill(grid, False, ((1, 0), (-1, 0), (0, 1)))


def trace(grid):
    events, number, owner = [], {}, {}                           # number, owner: only for the drawing
    want = by_growing(grid)
    st = dict(stack=(), area=0, best=0, home=None, islands=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, grid=[r[:] for r in grid], stack=list(st['stack']), number=dict(number), owner=dict(owner),
                           area=st['area'], best=st['best'], home=st['home'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxAreaOfIsland(self, grid: list[list[int]]) -> int:
            m, n = len(grid), len(grid[0])
            best = 0
            rec('start')

            for r in range(m):
                for c in range(n):
                    if grid[r][c] == 1:
                        grid[r][c] = 0
                        stack = [(r, c)]
                        area = 0
                        st['islands'] += 1                       # display only
                        owner[r, c] = st['islands']              # display only
                        st.update(stack=stack, area=0, home=(r, c))   # display only
                        rec('found', cell=(r, c))
                        while stack:
                            x, y = stack.pop()
                            area += 1
                            number[x, y] = st['area'] = area     # display only
                            new = []                             # display only
                            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                                nx, ny = x + dr, y + dc
                                if 0 <= nx < m and 0 <= ny < n and grid[nx][ny] == 1:
                                    grid[nx][ny] = 0
                                    stack.append((nx, ny))
                                    owner[nx, ny] = st['islands']   # display only
                                    new.append((nx, ny))         # display only
                            rec('count', cell=(x, y), new=new)
                        before = best                            # display only
                        best = max(best, area)
                        st['best'] = best                        # display only
                        rec('best', cell=(r, c), before=before)
            st['home'] = None                                    # display only
            try:                                                 # so the last step is tied to the return line
                return best
            finally:
                rec('done')

    assert Solution().maxAreaOfIsland(grid) == want
    return events


def at(p):
    return f'({p[0]},{p[1]})'


def words(e, note, seen):
    kind, first = e['kind'], e['kind'] not in seen
    if kind == 'start':
        return ("Go through the map, row by row, and look for land.",
                note or "Whenever we find some, we measure the whole island before we go on.", KEY)
    if kind == 'found':
        return (f"Land at {at(e['cell'])}. That's a new island, so it goes on the to-do list.",
                note or ("It turns to water at once, so we'll never find it again. The area starts at 0." if first else ''), KEY if note or first else STEP)
    if kind == 'count':
        new, left = e['new'], len(e['stack'])
        got = ' and '.join(at(p) for p in new) if len(new) < 3 else ', '.join(at(p) for p in new[:-1]) + ' and ' + at(new[-1])
        two = len(new) > 1 and 'two' not in seen
        return (f"Count {at(e['cell'])}. It's square number {e['area']}. " + (f"{got} go{'es' if len(new) == 1 else ''} on the list." if new else "No new land around it."),
                note or ("They turn to water now, not when it's their turn. So nobody can put them on the list again." if two else
                         "But there's still something on the list." if not new and left and 'back' not in seen else ''),
                KEY if note or two else 1.0)
    if kind == 'best':
        return (f"The list is empty, so this island has {e['area']} square{'s' if e['area'] > 1 else ''}. " +
                (f"That's the largest so far." if e['area'] > e['before'] else f"The best is still {e['best']}."), note, KEY if note else STEP)
    return f"The whole map is done. The largest island has {e['best']} squares.", note or "Every square was counted at most once.", END


def build(grid, subtitle, notes=None, cell=None):
    sc = Scene('#695 Max Area of Island: count it once', subtitle, side_width=210)
    notes, seen = notes or {}, set()
    legend = [(style('land')[1], 'land'), (style('window')[1], 'on the to-do list'), (ACTIVE, 'being counted')]
    for e in trace([r[:] for r in grid]):
        kind = e['kind']
        note = notes.get(kind) or notes.get((kind, e.get('cell')), '')
        waiting = set(e['stack'])
        cells = []
        for r, row in enumerate(e['grid']):
            cells.append([])
            for c, v in enumerate(row):
                p = (r, c)
                if v == 1:
                    cells[-1].append({'style': 'land'})
                elif p in waiting:
                    cells[-1].append({'style': 'window'})
                elif p in e['number']:
                    cells[-1].append({'style': ('good', 'gold', 'region4', 'region5', 'region6', 'region2')[(e['owner'][p] - 1) % 6], 'label': str(e['number'][p])})
                else:
                    cells[-1].append({'water': True})
        rings = [(e['cell'], ACTIVE, 4)] if kind in ('found', 'count') else []
        items = [(at(p), 'window') for p in e['stack']]
        cap, sub, hold = words(e, note, seen)
        seen.add(kind)
        if kind == 'count':
            if len(e['new']) > 1:
                seen.add('two')
            if not e['new'] and e['stack']:
                seen.add('back')
        sc.frame(GridView(cells, outlines=rings, cell=cell, bridges=False), cap, sub, hold, legend=legend,
                 counters={'area': e['area'], 'best': e['best']},
                 side=StackView(items, 'To-do list', note='next one on top', empty='(empty)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for grid, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_growing(grid) == marked_late(grid) == never_left(grid) == want
    assert by_growing(HARD_LATE) == 7 and marked_late(HARD_LATE) == 8
    assert by_growing(HARD_LEFT) == 6 and never_left(HARD_LEFT) == 4
    return [
        (build(HARD_LATE, 'Hard example: a block of 6 squares and a longer island of 7. Answer: 7.', NOTES_LATE, 66),
         "Turn a square to water when it leaves the to-do list, not when it goes on. That passes both of LeetCode's examples. In a solid block, though, "
         "some squares get onto the list twice. You'd count 8 squares in a block of 6. The right answer is 7, and it's the other island."),
        (build(HARD_LEFT, 'Hard example: an island that goes down and then to the left. Answer: 6.', NOTES_LEFT, 66),
         "The search over the map goes from left to right, so why look left at all? That passes both of LeetCode's examples. But this island goes down first, "
         "and then to the left. You'd miss half of it, and return 4. The right answer is 6."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1. The numbers show the order in which the squares of an island are counted.')
    finish(sc, 695, "Watch what happens to a square when it goes on the to-do list. It turns to water at that moment, so it can't be counted twice.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
