#!/usr/bin/env python3
"""#1463 Cherry Pickup II: both robots at once, with one table for each row.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[3, 1, 1], [2, 5, 1], [1, 5, 5], [2, 1, 1]]              # LeetCode example 1
WIDE = [[1, 0, 0, 0, 0, 0, 1], [2, 0, 0, 0, 0, 3, 0], [2, 0, 9, 0, 0, 0, 0], [0, 3, 0, 5, 4, 0, 0], [1, 0, 2, 3, 0, 0, 6]]
SAMPLES = [(MAIN, 24), (WIDE, 28)]

# Hard examples (interactive page only). The first one breaks an attempt that passes both of LeetCode's examples.
# The second attempt already misses LeetCode's first example, by one cherry. Here it misses more.
# Notes are keyed by ('from', row, column 1, column 2), ('row', row) or by 'start' / 'done', and hold the frame.
# 1) A table that starts with 0 for all pairs.
HARD_ZERO = [[1, 0, 0, 0, 1], [2, 0, 9, 0, 3], [0, 4, 0, 5, 0]]
NOTES_ZERO = {
    'start': "The empty entries mean: impossible. With 0 there, the robots could start anywhere in the first row.",
    ('row', 1): "The 9 stays where it is. After one step, nobody can be in the middle column.",
    'done': "Fill the table with 0 at the start, and you'd return 21, with a 9 that no robot can get.",
}
# 2) One robot after the other.
HARD_ALONE = [[1, 0, 0, 1], [1, 0, 0, 0], [0, 6, 2, 5], [4, 0, 5, 0]]
NOTES_ALONE = {
    'start': "Alone, robot 1 would go 1, 1, 6, 5, for 13 cherries. Then robot 2 would find only 6 more.",
    ('from', 3, 1, 3): "Together, robot 1 goes left to the 4 and leaves the 5 in the last row to robot 2.",
    'done': "Plan one robot at a time, and you'd return 19.",
}


def all_paths(grid, start):
    paths = [[start]]
    for _ in grid[1:]:
        paths = [p + [p[-1] + d] for p in paths for d in (-1, 0, 1) if 0 <= p[-1] + d < len(grid[0])]
    return paths


def by_trying(grid):
    """The slow, certain answer: every pair of paths."""
    n = len(grid[0])
    if len(grid) * n > 30:                                      # LeetCode's example 2: too many pairs, so only the two best halves of it
        return None
    return max(sum(row[a] + (row[b] if a != b else 0) for row, a, b in zip(grid, p, q))
               for p in all_paths(grid, 0) for q in all_paths(grid, n - 1))


def one_by_one(grid):
    """First attempt 2: the best path for one robot, then the best one through what's left. The better order of the two."""
    out = []
    for g in (grid, [row[::-1] for row in grid]):
        total = lambda p: sum(row[c] for row, c in zip(g, p))
        first = all_paths(g, 0)
        most = max(map(total, first))
        for p in first:
            if total(p) == most:
                left = [[0 if c == x else v for c, v in enumerate(row)] for row, x in zip(g, p)]
                out.append(most + max(sum(row[c] for row, c in zip(left, q)) for q in all_paths(left, len(g[0]) - 1)))
    return max(out)


def with_zeros(grid):
    """First attempt 1: every pair of columns starts with 0 and counts as possible."""
    n = len(grid[0])
    dp = [[0] * n for _ in range(n)]
    dp[0][n - 1] = grid[0][0] + grid[0][n - 1]
    for row in grid[1:]:
        dp = [[max(dp[a][b] for a in range(max(0, x - 1), min(n, x + 2)) for b in range(max(0, y - 1), min(n, y + 2)))
               + row[x] + (row[y] if x != y else 0) for y in range(n)] for x in range(n)]
    return max(map(max, dp))


def best_paths(tables, grid):
    """One best pair of paths, walked back through the tables of all rows: [(column 1, column 2)]."""
    n = len(grid[0])
    r = len(grid) - 1
    a, b = max(((a, b) for a in range(n) for b in range(n)), key=lambda p: tables[r][p[0]][p[1]])
    out = [(a, b)]
    while r:
        got = grid[r][a] + (grid[r][b] if a != b else 0)
        a, b = next((x, y) for x in range(max(0, a - 1), min(n, a + 2)) for y in range(max(0, b - 1), min(n, b + 2))
                    if tables[r - 1][x][y] + got == tables[r][a][b])
        r -= 1
        out.append((a, b))
    return out[::-1]


def trace(grid):
    events, tables = [], []
    st = dict(dp=[], ndp=None, r=0)

    def rec(kind, **kw):
        copy = lambda t: t and [row[:] for row in t]
        events.append(dict(kind=kind, r=st['r'], dp=copy(st['dp']), ndp=copy(st['ndp']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def cherryPickup(self, grid: List[List[int]]) -> int:
            rows, cols = len(grid), len(grid[0])
            NEG_INF = float('-inf')
            dp = [[NEG_INF] * cols for _ in range(cols)]
            dp[0][cols - 1] = grid[0][0] + (grid[0][cols - 1] if cols > 1 else 0)
            st['dp'] = dp                                       # display only
            tables.append(dp)                                   # display only
            rec('start')

            for r in range(1, rows):
                ndp = [[NEG_INF] * cols for _ in range(cols)]
                st.update(r=r, ndp=ndp)                         # display only
                for c1 in range(cols):
                    for c2 in range(cols):
                        if dp[c1][c2] == NEG_INF:
                            continue
                        better, tried = {}, 0                   # display only
                        for d1 in (-1, 0, 1):
                            nc1 = c1 + d1
                            if not 0 <= nc1 < cols:
                                continue
                            for d2 in (-1, 0, 1):
                                nc2 = c2 + d2
                                if not 0 <= nc2 < cols:
                                    continue
                                cherries = grid[r][nc1] + (grid[r][nc2] if nc1 != nc2 else 0)
                                val = dp[c1][c2] + cherries
                                tried += 1                      # display only
                                if val > ndp[nc1][nc2]:
                                    ndp[nc1][nc2] = val
                                    better[nc1, nc2] = val      # display only
                        rec('from', c1=c1, c2=c2, better=better, tried=tried)
                dp = ndp
                st.update(dp=dp, ndp=None)                      # display only
                tables.append(dp)                               # display only
                rec('row')

            try:                                                # so the step is tied to the return line
                return max(v for row in dp for v in row if v != NEG_INF)
            finally:
                rec('done', paths=best_paths(tables, grid))

    got, want = Solution().cherryPickup(grid), by_trying(grid)
    assert want is None or got == want
    return events


class Row(View):
    """Views side by side, each with a small title above it."""

    def __init__(self, views, titles, shares):
        self.views, self.titles, self.shares = views, titles, shares

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        gap, used = 34, 0
        room = x1 - x0 - gap * (len(self.views) - 1)
        for v, t, s in zip(self.views, self.titles, self.shares):
            p.text((x0 + 4, y0 + 8), t, 'bold', 16)
            v.draw(p, (x0, y0 + 30, x0 + room * s, y1))
            used = max(used, v.used + 30)
            x0 += room * s + gap
        self.used = used


def top_pair(table):
    most = max(map(max, table))
    return most, next((a, b) for a, row in enumerate(table) for b, v in enumerate(row) if v == most)


def words(e, grid, note):
    k, r = e['kind'], e['r']
    if k == 'start':
        return (f"Robot 1 starts in the left corner, robot 2 in the right one. Together they have {top_pair(e['dp'])[0]} cherries.",
                note or "The table has one entry for each pair of columns. Only this one is possible at the start.", KEY)
    if k == 'row':
        most, (a, b) = top_pair(e['dp'])
        return (f"Row {r} is done. The most so far is {most}, with the robots in columns {a} and {b}.",
                note or ("Every pair that's possible has its best total now. The way there doesn't matter anymore." if r == 1 else ''), KEY if note or r == 1 else 1.6)
    if k == 'done':
        most, (a, b) = top_pair(e['dp'])
        one, two = [[row[p[x]] for row, p in zip(grid, e['paths'])] for x in (0, 1)]
        return (f"The answer is {most}. Robot 1 picks {', '.join(map(str, one))}. Robot 2 picks {', '.join(map(str, two))}.",
                note or "We never had to look at whole paths. One table per row was enough.", END)
    a, b, better = e['c1'], e['c2'], e['better']
    where = f"in columns {a} and {b}" if a != b else f"both in column {a}"
    have = e['dp'][a][b]
    if not better:
        return f"With the robots {where}, there are {have} cherries. No move beats what's in the table.", note, KEY if note else 0.9
    x, y = max(better, key=lambda p: better[p])
    got = better[x, y] - have
    to = f"To columns {x} and {y}" if x != y else f"Both to column {x}"
    more = 'the only entry that gets better' if len(better) == 1 else f'the best of {len(better)} new totals'
    cap = f"The robots are {where}, with {have}. {to}, it's {have} plus {got}: {better[x, y]}."
    shared = next((p for p in better if p[0] == p[1]), None)
    sub = ("If both go to the same column, its cherries count only once." if shared is not None and r == 1 else
           f"That's {more}." if r == 2 else '')
    return cap, note or sub, KEY if note or r == 1 else 1.5


def build(grid, subtitle, notes=None):
    n, low = len(grid[0]), float('-inf')
    sc = Scene('#1463 Cherry Pickup II: both robots at once', subtitle, side_width=210)
    legend = [(style('region0')[1], 'robot 1'), (style('region1')[1], 'robot 2'), (ACTIVE, 'cells they can reach, and new totals')]
    for e in trace(grid):
        k, r = e['kind'], e['r']
        note = (notes or {}).get({'from': ('from', r, e.get('c1'), e.get('c2')), 'row': ('row', r)}.get(k, k), '')
        cells = [[{'label': str(v), 'style': 'plain'} for v in row] for row in grid]
        look = lambda row, a, b: [cells[row][a].update(style='region0'), cells[row][b].update(style='region1' if a != b else 'gold')]
        looks = {}
        table = e['dp']
        if k == 'start':
            look(0, 0, n - 1)
            looks[0, n - 1] = 'good'
        if k == 'from':
            table = e['ndp']
            for c in {x for m in (e['c1'], e['c2']) for x in (m - 1, m, m + 1) if 0 <= x < n}:
                cells[r][c]['style'] = 'active'
            look(r - 1, e['c1'], e['c2'])
            looks = {p: 'active' for p in e['better']}
        if k == 'row':
            most, (a, b) = top_pair(table)
            look(r, a, b)
            looks[a, b] = 'good'
        if k == 'done':
            for row, (a, b) in enumerate(e['paths']):
                look(row, a, b)
            looks[top_pair(table)[1]] = 'good'
        shown = [[None if v == low else v for v in row] for row in table]
        cap, sub, hold = words(e, grid, note)
        kind = lambda t, s, title: TableView(t, row_labels=[str(c) for c in range(n)], col_labels=[str(c) for c in range(n)], styles=s, title=title)
        old = [[None if v == low else v for v in row] for row in e['dp']] if k == 'from' else None
        side = kind(old, {(e['c1'], e['c2']): 'good'}, f'Row {r - 1}: totals') if old else TextView(['R1:0 means that', 'robot 1 is in column 0.', '', 'R2:2 means that', 'robot 2 is in column 2.', '', 'Empty: impossible.'], 'How to read it', 14)
        sc.frame([Row([GridView(cells, bridges=False, indices=False, cell=56 if n < 5 else 50), TableView(shown, row_labels=[f'R1:{c}' for c in range(n)], col_labels=[f'R2:{c}' for c in range(n)], styles=looks)],
                      ['The field', f'Row {r}: most cherries'], (0.46, 0.54))], cap, sub, hold, legend=legend, side=side)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert [with_zeros(g) for g, _ in SAMPLES] == [w for _, w in SAMPLES]       # passes both of LeetCode's examples
    assert one_by_one(MAIN) == 23                                               # already misses the first one
    assert by_trying(HARD_ZERO) == 16 and with_zeros(HARD_ZERO) == 21
    assert by_trying(HARD_ALONE) == 23 and one_by_one(HARD_ALONE) == 19
    return [
        (build(HARD_ZERO, 'Hard example: a wide field with a 9 in the middle that nobody can reach. Answer: 16.', NOTES_ZERO),
         "Fill the table with 0 at the start: there are no negative cherries, so what could go wrong? It even passes both of LeetCode's examples. "
         "But 0 means that the robots may start anywhere. Here you'd collect a 9 that's out of reach, and return 21. The answer is 16."),
        (build(HARD_ALONE, "Hard example: robot 1's best path is bad for robot 2. Answer: 23.", NOTES_ALONE),
         "Send robot 1 on its best path, and then robot 2 through what's left. On LeetCode's first example, that's one cherry short. Here, it's four: "
         "robot 1 takes a 5 that robot 2 could've had, and leaves a 4 that only robot 1 can reach. You'd return 19. The answer is 23."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: grid = [[3,1,1],[2,5,1],[1,5,5],[2,1,1]]')
    finish(sc, 1463, "Watch the first step down: four pairs of columns are possible, and after that, nobody asks again how the robots got there.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
