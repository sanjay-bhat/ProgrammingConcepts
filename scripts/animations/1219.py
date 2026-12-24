#!/usr/bin/env python3
"""#1219 Path with Maximum Gold: walk on, and put the gold back on the way home.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[0, 6, 0], [5, 8, 7], [0, 9, 0]]                         # LeetCode example 1
SAMPLES = [(MAIN, 24), ([[1, 0, 7], [2, 0, 6], [3, 4, 5], [0, 3, 0], [9, 0, 20]], 28)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by the numbers on the path, or by the kind of step, and hold the frame.
# 1) Always walking to the neighbor with the most gold.
HARD_GREEDY = [[0, 4, 9], [5, 4, 0], [0, 4, 9]]
NOTES_GREEDY = {
    'start': "In the middle, you have to choose between a 5 and a 4. Which way would you go?",
    (9, 4, 4, 5): "If you always go to the larger neighbor, you end up here. There's no way on from the 5.",
    (9, 4, 4, 4): "The 4 is less than the 5. But from here, the path goes on.",
    (9, 4, 4, 4, 9): "The second 9 was behind the smaller number.",
    'done': "If you always went to the larger neighbor, 22 would be the best you could get, from any start.",
}
# 2) Only starting at the ends, so at cells with one neighbor or none.
HARD_ENDS = [[5, 2], [6, 3]]
NOTES_ENDS = {
    'start': "Every cell has two neighbors with gold here. So where is the end of a path?",
    (5, 2, 3, 6): "This path takes everything. And it starts at a cell with two neighbors.",
    'done': "If you only started at cells with one neighbor, you wouldn't start at all, and you'd return 0.",
}


def near(grid, r, c):
    return [(r + a, c + b) for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0))
            if 0 <= r + a < len(grid) and 0 <= c + b < len(grid[0]) and grid[r + a][c + b]]


def all_paths(grid):
    """The slow, certain answer: make all paths longer, one step at a time, and compare what they collect."""
    cells = [(r, c) for r in range(len(grid)) for c in range(len(grid[0])) if grid[r][c]]
    paths, best = [(x,) for x in cells], 0
    while paths:
        best = max(best, max(sum(grid[r][c] for r, c in p) for p in paths))
        paths = [p + (x,) for p in paths for x in near(grid, *p[-1]) if x not in p]
    return best


def always_larger(grid):
    """First attempt: from every start, always walk to the neighbor with the most gold."""
    best = 0
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            at, seen, got = (r, c), set(), 0
            while at and grid[at[0]][at[1]]:
                seen.add(at)
                got += grid[at[0]][at[1]]
                at = max((x for x in near(grid, *at) if x not in seen), key=lambda x: grid[x[0]][x[1]], default=None)
            best = max(best, got)
    return best


def from_the_ends(grid):
    """First attempt: try all paths, but only start at cells with one neighbor or none."""
    best = 0

    def go(path):
        nonlocal best
        best = max(best, sum(grid[r][c] for r, c in path))
        for x in near(grid, *path[-1]):
            if x not in path:
                go(path + [x])
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if grid[r][c] and len(near(grid, r, c)) <= 1:
                go([(r, c)])
    return best


def trace(grid):
    events, want = [], all_paths(grid)
    st = dict(path=[], got=0, best=0, top=())

    def rec(kind, **kw):
        events.append(dict(kind=kind, path=tuple(st['path']), got=st['got'], best=st['best'], top=st['top'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def getMaximumGold(self, grid):
            rows, cols = len(grid), len(grid[0])
            best = 0
            rec('start')

            def dfs(r, c, collected):
                nonlocal best
                collected += grid[r][c]
                st['path'].append((r, c))                       # display only
                st['got'] = collected                           # display only
                rec('step', new=collected > best)
                best = max(best, collected)
                if best > st['best']:                           # display only
                    st['best'], st['top'] = best, tuple(st['path'])  # display only
                    events[-1].update(best=best, top=st['top'])  # display only
                saved = grid[r][c]
                grid[r][c] = 0
                for dr, dc in ((0,1),(0,-1),(1,0),(-1,0)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != 0:
                        dfs(nr, nc, collected)
                grid[r][c] = saved
                st['path'].pop()                                # display only
                st['got'] -= saved                              # display only
                rec('back', cells=[(r, c)])

            for r in range(rows):
                for c in range(cols):
                    if grid[r][c] != 0:
                        dfs(r, c, 0)
            try:                                                # so the step is tied to the return line
                return best
            finally:
                rec('done')

    copy = [row[:] for row in grid]
    assert Solution().getMaximumGold(copy) == want and copy == grid
    return events


def shorten(events):
    """Several steps back in a row are shown as one."""
    out = []
    for e in events:
        if e['kind'] == 'back' and out[-1]['kind'] == 'back':
            out[-1]['cells'] += e['cells']
            out[-1].update(path=e['path'], got=e['got'])
        else:
            out.append(e)
    return out


def words(e, grid, note, first):
    kind, v = e['kind'], [grid[r][c] for r, c in e['path']]
    if kind == 'start':
        return ('Walk from cell to cell, and collect as much gold as you can. You must not use a cell twice.',
                note or "You can start anywhere, and stop anywhere. Empty cells are off limits. So let's just try all the paths.", KEY)
    if kind == 'step':
        best = "That's the best so far." if e['new'] else ''
        if len(v) == 1:
            return f'Start at the {v[0]}, and take the gold.', note or best, KEY if note else 1.2
        return f"Go on to the {v[-1]}. That makes {e['got']}.", note or best, KEY if note else 1.4 if e['new'] else 0.9
    if kind == 'back':
        put = [str(grid[r][c]) for r, c in e['cells']]
        put = put[0] if len(put) == 1 else ', '.join(put[:-1]) + ' and ' + put[-1]
        if v:
            return (f"There's no new way on. Put the {put} back, and return to the {v[-1]}.",
                    'Another path may want to use this gold, so it has to be there again.' if first else '', KEY if first else 0.9)
        return f"We've tried every path from this start. Put the {put} back.", '', 1.1
    return (f"We've tried every path from every start. The best one was {' + '.join(str(grid[r][c]) for r, c in e['top'])} = {e['best']}.", note, END)


def build(grid, subtitle, notes=None):
    sc = Scene('#1219 Path with Maximum Gold: try all paths, and put the gold back', subtitle, side_width=250)
    legend = [(ACTIVE, 'we are here'), (style('good')[1], 'taken'), (style('window')[1], 'put back')]
    notes, first = dict(notes or {}), True
    for e in shorten(trace(grid)):
        kind, path = e['kind'], e['path']
        note = notes.pop(tuple(grid[r][c] for r, c in path) if kind == 'step' else kind, '')
        shown = e['top'] if kind == 'done' else path
        cells = [[{'style': 'good' if (r, c) in shown else 'window' if kind == 'back' and (r, c) in e['cells'] else 'plain' if v else 'muted',
                   'label': str(v) if v else ''} for c, v in enumerate(row)] for r, row in enumerate(grid)]
        rings = [(path[-1], ACTIVE, 4)] if path else []
        text = ' '.join(str(grid[r][c]) for r, c in shown) or '-'
        rows = [('path', text), ('gold', sum(grid[r][c] for r, c in shown)), ('best', e['best'], 'good') if e.get('new') or kind == 'done' else ('best', e['best'])]
        cap, sub, hold = words(e, grid, note, first)
        first = first and kind != 'back'
        sc.frame([GridView(cells, outlines=rings, bridges=False, indices=False, cell=76)], cap, sub, hold, legend=legend,
                 side=MapView(rows, 'The answer' if kind == 'done' else 'Right now', headers=('what', 'is')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for g, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert all_paths(g) == always_larger(g) == from_the_ends(g) == want
    assert all_paths(HARD_GREEDY) == 30 and always_larger(HARD_GREEDY) == 22
    assert all_paths(HARD_ENDS) == 16 and from_the_ends(HARD_ENDS) == 0
    return [
        (build(HARD_GREEDY, 'Hard example: the larger neighbor is a dead end. Answer: 30.', NOTES_GREEDY),
         "Try every start, but then always go to the neighbor with the most gold. That passes both of LeetCode's examples. "
         "Here the 5 in the middle row is larger than the 4, but there's no way on from it. You'd return 22. If you go to the 4 instead, you get to the second 9. The answer is 30."),
        (build(HARD_ENDS, 'Hard example: a ring, where no cell is an end. Answer: 16.', NOTES_ENDS),
         "A path should start at an end, so only try the cells with one neighbor or none. That saves time, and it passes both examples. "
         "But in this block of four, every cell has two neighbors. You'd never start, and return 0. In fact, you can take everything, and the answer is 16."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: grid = [[0,6,0],[5,8,7],[0,9,0]]')
    finish(sc, 1219, "Watch what happens at the end of a path: the gold goes back into its cell, so that the next path can use it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
