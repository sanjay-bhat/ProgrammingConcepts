#!/usr/bin/env python3
"""#1020 Number of Enclaves: flood the land linked to the edge, count what stays dry.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ["0000", "1010", "0110", "0000"]                          # LeetCode example 1
SAMPLES = [(MAIN, 3), (["0110", "0010", "0010", "0000"], 0)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind, square) or 'start' / 'count', and hold the frame.
# 1) Looking for the edge in a straight line. The way out has two bends.
HARD_BEND = ["010000", "011110", "000010", "011010", "000000"]
NOTES_BEND = {
    'start': "The long piece of land touches the edge only at the top. From its other end, no straight line leads out.",
    ('flood', (1, 4)): "The way turns here. From this square on, you can't see the way out in a straight line any more.",
    ('flood', (3, 4)): "The far end of the path is flooded too. It doesn't matter how long or how winding the way is.",
    'count': "Look only in straight lines, and you'd count 7: these two, and five squares of the winding path.",
}
# 2) One pass from the top left, asking only the squares above and to the left. The way out is at the bottom.
HARD_BOTTOM = ["00000", "00110", "01010", "01000", "01000"]
NOTES_BOTTOM = {
    'start': "The column on the left leads out, but only at the bottom. Reading from the top, you'd get there too late.",
    ('flood', (4, 1)): "The walk comes in from the bottom edge and goes up from here.",
    ('flood', (2, 1)): "Its neighbor at the top right touches it only at a corner, so the walk ends here.",
    'count': "Ask only the squares above and to the left, and you'd count 5. Two squares of the column would be in it.",
}


def by_searching(grid):
    """The slow, certain answer: search from every land square."""
    m, n, total = len(grid), len(grid[0]), 0
    for a in range(m):
        for b in range(n):
            if not grid[a][b]:
                continue
            seen, todo, out = {(a, b)}, [(a, b)], False
            while todo:
                r, c = todo.pop()
                for x, y in ((r-1, c), (r+1, c), (r, c-1), (r, c+1)):
                    if not (0 <= x < m and 0 <= y < n):
                        out = True
                    elif grid[x][y] and (x, y) not in seen:
                        seen.add((x, y))
                        todo.append((x, y))
            total += not out
    return total


def straight_lines(grid):
    """First attempt 1: a square is free if there's only land between it and the edge in one direction."""
    m, n = len(grid), len(grid[0])
    free = lambda r, c: (all(grid[x][c] for x in range(r)) or all(grid[x][c] for x in range(r, m))
                         or all(grid[r][y] for y in range(c)) or all(grid[r][y] for y in range(c, n)))
    return sum(1 for r in range(m) for c in range(n) if grid[r][c] and not free(r, c))


def one_pass(grid):
    """First attempt 2: a square is free if it's on the edge, or if the one above or to the left is free."""
    m, n = len(grid), len(grid[0])
    free = [[False] * n for _ in range(m)]
    for r in range(m):
        for c in range(n):
            free[r][c] = bool(grid[r][c]) and (r in (0, m-1) or c in (0, n-1) or free[r-1][c] or free[r][c-1])
    return sum(1 for r in range(m) for c in range(n) if grid[r][c] and not free[r][c])


def trace(rows):
    events, calls, wet = [], [], set()
    want = by_searching([list(map(int, r)) for r in rows])

    def rec(kind, **kw):
        events.append(dict(kind=kind, calls=list(calls), wet=set(wet), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numEnclaves(self, grid):
            m, n = len(grid), len(grid[0])
            rec('start')

            def dfs(r, c):
                if r < 0 or r >= m or c < 0 or c >= n or grid[r][c] != 1:
                    inside = 0 <= r < m and 0 <= c < n
                    rec('stop', cell=(r, c), inside=inside, wetted=(r, c) in wet)
                    return
                grid[r][c] = 0
                wet.add((r, c))
                calls.append((r, c))
                rec('flood', cell=(r, c))
                dfs(r-1, c); dfs(r+1, c); dfs(r, c-1); dfs(r, c+1)
                calls.pop()
            for r in range(m): dfs(r, 0); dfs(r, n-1)
            for c in range(n): dfs(0, c); dfs(m-1, c)
            rec('count', total=sum(map(sum, grid)))
            return sum(grid[r][c] for r in range(m) for c in range(n))

    assert Solution().numEnclaves([list(map(int, r)) for r in rows]) == want == events[-1]['total']
    return events


def words(e, note, first):
    k = e['kind']
    if k == 'start':
        return ("Which land can get off the grid? Exactly the land that's linked to the edge.",
                note or "So go round the edge, and flood every piece of land you meet there.", KEY)
    if k == 'stop':
        r, c = e['cell']
        if not e['calls']:
            return f"Edge square ({r},{c}) is {'flooded already' if e['wetted'] else 'sea'}. Nothing to do.", '', QUICK * 0.8
        what = 'off the grid' if not e['inside'] else 'flooded already' if e['wetted'] else 'sea'
        return f"Its neighbor ({r},{c}) is {what}, so that call returns at once.", '', QUICK
    if k == 'flood':
        r, c = e['cell']
        if len(e['calls']) == 1:
            return (f"({r},{c}) is land on the edge. Flood it, then look at its four neighbors.",
                    note or "From here, you can step off the grid. The same goes for everything that's linked to it.", KEY if note or first else STEP)
        return f"({r},{c}) is linked to flooded land, so it can leave too. Flood it.", note or '', KEY if note else STEP * 0.8
    t = e['total']
    return (f"All the way round. {t} land squares are still dry, so the answer is {t}.",
            note or "They're one piece of land, but the question asks for squares.", END)


def build(rows, subtitle, notes=None):
    sc = Scene('#1020 Number of Enclaves: flood from the edge', subtitle, side_width=270)
    legend = [(ACTIVE, 'being flooded'), (REJECT, 'returns at once'), (style('window')[1], 'flooded'), (style('land')[1], 'land')]
    seen = False
    for e in trace(rows):
        k = e['kind']
        note = (notes or {}).get((k, e.get('cell')) if k == 'flood' else k, '')
        num, cells = 0, []
        for r, row in enumerate(rows):
            cells.append([])
            for c, v in enumerate(row):
                if (r, c) in e['wet']:
                    cells[-1].append({'style': 'window', 'label': '0'})
                elif v == '0':
                    cells[-1].append({'water': True})
                elif k == 'count':
                    num += 1
                    cells[-1].append({'style': 'good', 'label': str(num)})
                else:
                    cells[-1].append({'style': 'land', 'label': '1'})
        rings, marks = [], {}
        if e['calls']:
            rings.append((e['calls'][-1], ACTIVE, 5))
        if k == 'stop' and e['inside']:
            rings.append((e['cell'], REJECT if e['calls'] else CURSOR, 3))
            if e['calls']:
                marks[e['cell']] = '×'
        cap, sub, hold = words(e, note, k == 'flood' and not seen)
        seen = seen or k == 'flood'
        stack = [f'dfs({r},{c})' for r, c in e['calls']]
        sc.frame(GridView(cells, outlines=rings, marks=marks, bridges=False, cell=76 if len(rows) < 5 else 60), cap, sub, hold,
                 side=StackView(stack, 'Open calls', base='going round the edge' if k != 'count' else 'counting', empty='(no walk running)'),
                 counters={'flooded': len(e['wet'])} if k != 'count' else {'answer': e['total']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    num = lambda rows: [list(map(int, r)) for r in rows]
    for rows, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert straight_lines(num(rows)) == one_pass(num(rows)) == by_searching(num(rows)) == want
    assert by_searching(num(HARD_BEND)) == 2 and straight_lines(num(HARD_BEND)) == 7
    assert by_searching(num(HARD_BOTTOM)) == 3 and one_pass(num(HARD_BOTTOM)) == 5
    return [
        (build(HARD_BEND, 'Hard example: a winding path leads out at the top. Answer: 2.', NOTES_BEND),
         "Check whether there's only land between a square and the edge, straight up, down, left or right, and both of LeetCode's examples come out "
         "right. This way out has bends, so that check counts 7. The flood follows the bends, and the answer is 2."),
        (build(HARD_BOTTOM, 'Hard example: the way out is at the bottom. Answer: 3.', NOTES_BOTTOM),
         "One pass from the top left, where a square is free if the one above it or to its left is free, also passes both examples. But this column "
         "is linked to the edge only at the bottom. The pass counts 5 squares, and the answer is 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, '1 = land, slashed = sea. You can walk up, down, left and right.')
    finish(sc, 1020, "Watch the walk round the edge: it only ever starts from outside, so the three squares in the middle are never reached. "
                     "That's how you know they're cut off.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
