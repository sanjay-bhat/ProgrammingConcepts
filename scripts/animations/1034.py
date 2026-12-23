#!/usr/bin/env python3
"""#1034 Coloring A Border: search the region, note where it ends, and paint at the end.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
MAIN = ([[1, 1, 1], [1, 1, 1], [1, 1, 1]], 1, 1, 2)              # LeetCode example 3
SAMPLES = [(([[1, 1], [1, 2]], 0, 0, 3), [[3, 3], [3, 2]]), (([[1, 2, 2], [2, 3, 2]], 0, 1, 3), [[1, 3, 3], [2, 3, 3]]),
           (MAIN, [[2, 2, 2], [2, 1, 2], [2, 2, 2]])]
NOTES_MAIN = {(1, 1): "This is the start square, and it will keep its color. Not every search paints where it begins.",
              (0, 1): "Above it, there's no square at all. That counts as an end too."}

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by the square being looked at, or 'start' / 'paint' / 'done', and hold the frame.
# 1) Taking only the squares at the edge of the grid.
HARD_INSIDE = ([[1, 1, 1, 1, 1, 1], [1, 2, 2, 2, 2, 1], [1, 2, 2, 2, 2, 2], [1, 2, 2, 2, 2, 1], [1, 1, 1, 1, 2, 1]], 2, 2, 3)
NOTES_INSIDE = {
    'start': "Most of this region lies in the middle of the grid. Only two of its squares touch the edge.",
    (1, 2): "Nowhere near the edge of the grid, and still on the border: the square above has another color.",
    (2, 4): "The region goes on to the right, up to the edge. So this square is inside.",
    'done': "Paint only what touches the edge of the grid, and you'd get 2 squares and not 11.",
}
# 2) Painting during the search.
HARD_CORNER = ([[1] * 5 for _ in range(4)], 0, 0, 2)
NOTES_CORNER = {
    'start': "The same kind of grid as in LeetCode's third example, but the search starts at a corner.",
    (0, 0): "If you paint it right away, the squares next to it see another color here from now on.",
    (1, 1): "All four neighbors still show a 1, so this square is inside. If the ones above and to the left were painted already, it would look like border.",
    'paint': "Nobody looks at the neighbors any more, so painting can't do any harm now.",
    'done': "Paint during the search, and all 20 squares would change color.",
}


def by_definition(grid, row, col, color):
    """The slow, certain answer: the region first, then every square of it against the definition."""
    m, n = len(grid), len(grid[0])
    region, grew = {(row, col)}, True
    while grew:
        more = {(r + a, c + b) for r, c in region for a, b in DIRS
                if 0 <= r + a < m and 0 <= c + b < n and grid[r + a][c + b] == grid[row][col]}
        grew = not more <= region
        region |= more
    return [[color if (r, c) in region and any((r + a, c + b) not in region for a, b in DIRS) else grid[r][c]
             for c in range(n)] for r in range(m)]


def attempt(grid, row, col, color, edge_only=False, paint_now=False):
    """The notebook's search with one common slip switched on."""
    grid = [r[:] for r in grid]
    m, n, original = len(grid), len(grid[0]), grid[row][col]
    seen, queue, border = {(row, col)}, deque([(row, col)]), []
    while queue:
        r, c = queue.popleft()
        ends = False
        for a, b in DIRS:
            x, y = r + a, c + b
            if not (0 <= x < m and 0 <= y < n):
                ends = True
            elif grid[x][y] != original:
                ends = ends or not edge_only
            elif (x, y) not in seen:
                seen.add((x, y))
                queue.append((x, y))
        if ends and paint_now:
            grid[r][c] = color
        elif ends:
            border.append((r, c))
    for r, c in border:
        grid[r][c] = color
    return grid


def trace(grid, row, col, color):
    events = []
    grid = [r[:] for r in grid]
    want = by_definition(grid, row, col, color)
    st = {'queue': [], 'border': [], 'visited': set(), 'done': []}

    def rec(kind, **kw):
        events.append(dict(kind=kind, grid=[r[:] for r in grid], queue=list(st['queue']), border=list(st['border']),
                           visited=set(st['visited']), looked=list(st['done']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def colorBorder(self, grid, row, col, color):
            m, n = len(grid), len(grid[0])
            original = grid[row][col]
            visited = [[False] * n for _ in range(m)]
            queue = deque([(row, col)])
            visited[row][col] = True
            border = []
            st.update(queue=queue, border=border)
            st['visited'].add((row, col))
            rec('start')

            dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
            while queue:
                r, c = queue.popleft()
                is_border = False
                ends, new = [], []
                for dr, dc in dirs:
                    nr, nc = r + dr, c + dc
                    if not (0 <= nr < m and 0 <= nc < n) or grid[nr][nc] != original:
                        is_border = True
                        ends.append((dr, dc, 0 <= nr < m and 0 <= nc < n))
                    elif not visited[nr][nc]:
                        visited[nr][nc] = True
                        queue.append((nr, nc))
                        st['visited'].add((nr, nc))
                        new.append((nr, nc))
                st['done'].append((r, c))
                if is_border:
                    border.append((r, c))
                    rec('border', at=(r, c), ends=ends, new=new)
                else:
                    rec('inside', at=(r, c), ends=ends, new=new)

            for r, c in border:
                grid[r][c] = color
            rec('paint')
            rec('done')
            return grid

    assert Solution().colorBorder(grid, row, col, color) == want == events[-1]['grid']
    return events


SIDE = {(-1, 0): 'above', (1, 0): 'below', (0, -1): 'to the left', (0, 1): 'to the right'}


def words(e, start, color, note):
    k = e['kind']
    if k == 'start':
        return (f"Start at row {start[0]}, column {start[1]}. Find everything that hangs together with it, and note where it ends.",
                note or "Nothing is painted during the search.", KEY)
    if k in ('border', 'inside'):
        r, c = e['at']
        n = len(e['new'])
        more = '' if note else f"{n} new square{'s' if n > 1 else ''} for the queue." if n else ''
        if k == 'inside':
            return f"({r},{c}) has its own color on all four sides. It's inside, so it stays.", note or more, KEY
        a, b, there = e['ends'][0]
        what = f"The square {SIDE[a, b]} has another color" if there else f"There's no square {SIDE[a, b]}"
        return f"({r},{c}): {what[0].lower() + what[1:]}, so it's on the border. Write it down.", note or more, KEY if note else 1.1
    n = len(e['border'])
    if k == 'paint':
        return f"The queue is empty, so the search is over. Now paint the {n} squares on the list.", note or "Before this step, every color was still the original one.", KEY
    left = len(e['visited']) - n
    return (f"Done: {n} squares are painted, and {left} inside {'keeps its' if left == 1 else 'keep their'} color.",
            note or "One search found the region and its border.", END)


def build(data, subtitle, notes=None):
    grid, row, col, color = data
    sc = Scene('#1034 Coloring A Border: find where the region ends, then paint', subtitle, side_width=270)
    legend = [(ACTIVE, 'being looked at'), (style('window')[1], 'found'), (style('good')[1], 'inside'), (style('bad')[1], 'border')]
    for e in trace(*data):
        k = e['kind']
        note = (notes or {}).get(e.get('at', k), '')
        painted = k in ('paint', 'done')
        cells = []
        for r, line in enumerate(e['grid']):
            cells.append([])
            for c, v in enumerate(line):
                s = ('bad' if (r, c) in e['border'] else 'good' if (r, c) in e['looked'] else
                     'window' if (r, c) in e['visited'] else 'plain')
                cells[-1].append({'style': s, 'label': str(v)})
        rings = [(e['at'], ACTIVE, 5)] if 'at' in e else [((row, col), ACTIVE, 5)] if k == 'start' else []
        cap, sub, hold = words(e, (row, col), color, note)
        name = lambda q: f'{q[0]},{q[1]}'
        if painted:
            side = ChipsView([(name(q), 'bad') for q in e['border']], title='Border squares, painted')
        else:
            side = ChipsView([(name(q), 'window') for q in e['queue']], title='Queue, next one first', empty='(empty)')
        sc.frame(GridView(cells, outlines=rings, bridges=False, cell=78 if len(grid) < 4 else 62 if len(grid) < 5 else 54), cap, sub, hold,
                 side=side, counters={'new color': color, 'border': len(e['border'])}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    count = lambda before, after: sum(a != b for x, y in zip(before, after) for a, b in zip(x, y))
    for data, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert attempt(*data, edge_only=True) == attempt(*data, paint_now=True) == attempt(*data) == by_definition(*data) == want
    g = HARD_INSIDE[0]
    assert count(g, by_definition(*HARD_INSIDE)) == 11 and count(g, attempt(*HARD_INSIDE, edge_only=True)) == 2
    g = HARD_CORNER[0]
    assert count(g, by_definition(*HARD_CORNER)) == 14 and count(g, attempt(*HARD_CORNER, paint_now=True)) == 20
    return [
        (build(HARD_INSIDE, 'Hard example: a region in the middle of the grid, new color 3. 11 squares are painted.', NOTES_INSIDE),
         "Take the border to be the squares at the edge of the grid, and all three of LeetCode's examples come out right. Here, only two squares of the "
         "region touch the edge. The other nine face a square with another color, and that's a border too. The answer has 11 painted squares."),
        (build(HARD_CORNER, 'Hard example: one color, starting at the corner, new color 2. 14 squares are painted.', NOTES_CORNER),
         "Paint every border square as soon as you find it, and all three examples come out right. Here, the paint spreads: each painted square makes its "
         "neighbors look like border, and all 20 squares change. The answer has 14, and the 6 squares inside stay."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'grid: 3 rows of 1, row = 1, col = 1, color = 2', NOTES_MAIN)
    finish(sc, 1034, "Watch the colors: nothing is painted until the queue is empty, so every square sees its neighbors as they were.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
