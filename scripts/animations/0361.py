#!/usr/bin/env python3
"""#361 Bomb Enemy: count each stretch between two walls once, and use it for all its squares.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ['0E00', 'E0WE', '0E00']                                  # LeetCode example 1
SAMPLES = [(MAIN, 3), (['WWW', '000', 'EEE'], 1)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's examples.
# Notes are keyed by (kind of step, square), or by the kind alone, and hold the frame.
# 1) The blast stops at the first enemy.
HARD_BEHIND = ['EE0E', '0WE0', '00EE']
NOTES_BEHIND = {
    'start': "Some enemies stand right behind others here. The blast goes through them.",
    ('row', (0, 0)): "The two on the left stand in a line, one behind the other. Both count.",
    ('col', (0, 2)): "In this column, too, two enemies are in a line.",
    ('sum', (0, 2)): "If the blast stopped at the first enemy, this square would hit only 3.",
    ('sum', (1, 3)): "One enemy above, one below and one on the left.",
    'done': "Stop at the first enemy in each direction, and you'd get 3.",
}
# 2) Counting each row only once, at its left edge.
HARD_WALL = ['0WE0E', '00WE0', 'EW00E']
NOTES_WALL = {
    'start': "Every row has a wall in it. So every row has two stretches.",
    ('row', (0, 0)): "Up to the first wall, there's nothing at all. But that's only true for this side of the wall.",
    ('row', (0, 2)): "On the other side of the wall, there are two enemies. So we have to count again.",
    ('sum', (0, 3)): "With the old number from the left side, this square would have only 1.",
    ('sum', (1, 4)): "Again, the enemy in the row is only seen because we counted after the wall.",
    'done': "If you count each row only once, at the left edge, you'd get 2.",
}


def by_walking(grid, stop=False):
    """The slow, certain answer: walk in four directions from each empty square. stop=True is the first attempt 1."""
    m, n, best = len(grid), len(grid[0]), 0
    for i in range(m):
        for j in range(n):
            hits = 0
            for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                x, y = i + a, j + b
                while 0 <= x < m and 0 <= y < n and grid[x][y] != 'W':
                    hits += grid[x][y] == 'E'
                    if stop and grid[x][y] == 'E':
                        break
                    x, y = x + a, y + b
            if grid[i][j] == '0':
                best = max(best, hits)
    return best


def row_only_once(grid):
    """First attempt 2: the row is counted at its left edge, up to the first wall, and never again."""
    m, n, best = len(grid), len(grid[0]), 0
    for i in range(m):
        row = grid[i].split('W')[0].count('E')
        for j in range(n):
            if grid[i][j] == '0':
                column = ''.join(r[j] for r in grid)
                best = max(best, row + column[column.rfind('W', 0, i) + 1:].split('W')[0].count('E'))
    return best


def trace(rows):
    grid = [list(r) for r in rows]
    events, sums = [], {}
    st = dict(row=None, cols=[None] * len(rows[0]), best=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, row=st['row'], cols=list(st['cols']), best=st['best'], sums=dict(sums), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxKilledEnemies(self, grid: list[list[str]]) -> int:
            m, n = len(grid), len(grid[0])
            rec('start')
            best = 0
            row_hits = 0
            col_hits = [0] * n

            for i in range(m):
                for j in range(n):
                    if j == 0 or grid[i][j - 1] == 'W':
                        row_hits = 0
                        k = j
                        while k < n and grid[i][k] != 'W':
                            row_hits += grid[i][k] == 'E'
                            k += 1
                        st['row'] = row_hits                     # display only
                        if k > j:                                # display only
                            rec('row', at=(i, j), cells=[(i, x) for x in range(j, k)], hits=row_hits)
                    if i == 0 or grid[i - 1][j] == 'W':
                        col_hits[j] = 0
                        k = i
                        while k < m and grid[k][j] != 'W':
                            col_hits[j] += grid[k][j] == 'E'
                            k += 1
                        st['cols'][j] = col_hits[j]              # display only
                        if k > i:                                # display only
                            rec('col', at=(i, j), cells=[(x, j) for x in range(i, k)], hits=col_hits[j])

                    if grid[i][j] == '0':
                        before = best                            # display only
                        best = max(best, row_hits + col_hits[j])
                        st['best'] = best                        # display only
                        sums[i, j] = row_hits + col_hits[j]      # display only
                        rec('sum', at=(i, j), r=row_hits, c=col_hits[j], better=best > before)
                    else:                                        # display only
                        rec('skip', at=(i, j), what=grid[i][j])
            try:                                                 # so the last step is tied to the return line
                return best
            finally:
                rec('done')

    assert Solution().maxKilledEnemies(grid) == by_walking(rows)
    return events


def enemies(k):
    return ('no enemies', '1 enemy')[k] if k < 2 else f'{k} enemies'


def words(e, notes, seen):
    kind, at = e['kind'], e.get('at')
    note = notes.get((kind, at)) or (notes.get(kind, '') if at is None else '')
    first = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return ("Find the empty square from which a bomb hits the most enemies. Only a wall stops the blast.", note or
                "Two neighbours with no wall in between see the same enemies. So we count each stretch only once.", KEY)
    if kind in ('row', 'col'):
        i, j = at
        edge = i == 0 if kind == 'col' else j == 0
        where = {('row', True): f"Row {i} starts here.", ('row', False): "Behind the wall, a new stretch of the row starts.",
                 ('col', True): f"Column {j} starts here.", ('col', False): "Below the wall, a new stretch of the column starts."}[kind, edge]
        key = bool(note) or first or (not edge and f'{kind} wall' not in seen)
        if not edge:
            seen.add(f'{kind} wall')
        return (f"{where} Count {'up to the next wall or the edge' if first else 'it'}: {enemies(e['hits'])}.", note or
                ("All squares in this stretch can use this number." if first and kind == 'row' else
                 "We remember this number for the column, because we'll come back to it in the next rows." if first else ""), KEY if key else STEP)
    if kind == 'sum':
        return (f"Row {at[0]}, column {at[1]} is empty: {e['r']} in the row plus {e['c']} in the column is {e['r'] + e['c']}." + (" That's the best so far." if e['better'] else ""),
                note, KEY if note or e['better'] else STEP)
    if kind == 'skip':
        return (f"Row {at[0]}, column {at[1]} is {'an enemy' if e['what'] == 'E' else 'a wall'}. The bomb can't go here.", note, KEY if note else QUICK * 1.6)
    return (f"Every square is checked. The answer is {e['best']}.", note or "Each square was visited three times at most: once by itself, once for its row and once for its column.", END)


def build(rows, subtitle, notes=None):
    sc = Scene('#361 Bomb Enemy: count each stretch once', subtitle, side_width=230)
    legend = [(style('gold')[1], 'W, a wall'), (ACTIVE, 'where we are'), (style('window')[1], 'the stretch we count'), (style('good')[1], 'best so far')]
    seen = set()
    for e in trace(rows):
        kind, at = e['kind'], e.get('at')
        inside = set(e.get('cells', ()))
        cells = []
        for i, r in enumerate(rows):
            cells.append([])
            for j, x in enumerate(r):
                look = {'W': 'gold', 'E': 'region6', '0': 'plain'}[x]
                c = {'style': look, 'label': x if x != '0' else ''}
                if x == '0' and (i, j) in e['sums']:
                    c = {'style': 'good' if e['sums'][i, j] == e['best'] and e['best'] else 'plain', 'label': str(e['sums'][i, j]), 'sub': 'hits'}
                cells[-1].append(c)
        rings = [(c, style('window')[1], 4) for c in sorted(inside)] + ([(at, ACTIVE, 5 if not inside else 3)] if at else [])
        table = [(f'column {j}', '' if v is None else str(v), 'window' if kind == 'col' and at[1] == j else 'active' if kind == 'sum' and at[1] == j else 'plain')
                 for j, v in enumerate(e['cols'])]
        table.insert(0, ('this row', '' if e['row'] is None else str(e['row']), 'window' if kind == 'row' else 'active' if kind == 'sum' else 'plain'))
        cap, sub, hold = words(e, notes or {}, seen)
        sc.frame(GridView(cells, outlines=rings, bridges=False, cell=72 if len(rows[0]) < 6 else None), cap, sub, hold, legend=legend, counters={'best': e['best']},
                 side=MapView(table, 'Enemies in the stretch', headers=('where', 'enemies')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for grid, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_walking(grid) == by_walking(grid, stop=True) == row_only_once(grid) == want
    assert by_walking(HARD_BEHIND) == 5 and by_walking(HARD_BEHIND, stop=True) == 3
    assert by_walking(HARD_WALL) == 3 and row_only_once(HARD_WALL) == 2
    return [
        (build(HARD_BEHIND, 'Hard example: enemies behind other enemies. Answer: 5.', NOTES_BEHIND),
         "Let the blast stop at the first enemy, as a bullet would. From the empty squares in LeetCode's examples, you never see one enemy behind another, so "
         "you pass them. Here, two pairs stand in a line. You'd get 3, and the right answer is 5."),
        (build(HARD_WALL, 'Hard example: a wall in every row. Answer: 3.', NOTES_WALL),
         "Count each row once, at its left edge, and use that number for the whole row. LeetCode's second example shows you this slip for columns, but none of "
         "them shows it for rows. Here, the squares behind the walls would get the wrong number, and you'd get 2. The right answer is 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, "LeetCode example 1: E is an enemy, W is a wall. A number shows how many a bomb on that square would hit.")
    finish(sc, 361, "Watch how a stretch between two walls is counted only once. All its squares use the same number, until there's a wall.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
