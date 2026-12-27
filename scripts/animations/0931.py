#!/usr/bin/env python3
"""#931 Minimum Falling Path Sum: the cheapest way to each square, from the row above.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The path at the end is read back from the recorded totals.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[2, 1, 3], [6, 5, 4], [7, 8, 9]]                         # LeetCode example 1
SAMPLES = [(MAIN, 13), ([[-19, 57], [-40, -5]], -59)]

# Notes are keyed by (kind of step, row, column), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    ('cell', 1, 0): "We don't ask where to go next. We ask where the path came from.",
    ('cell', 1, 2): "Only the finished row above counts. The 6 beside it belongs to the new row.",
    'done': "Each square was worked out once, however many paths go through it.",
}
# Hard examples (interactive page only).
# 1) Stepping to the smallest number each time, even if it's tried from every start. Passes both of LeetCode's examples.
HARD_GREEDY = [[8, 9, 8, 6], [5, 8, 6, 1], [5, 3, 2, 1], [2, 1, 5, 6]]
NOTES_GREEDY = {
    ('cell', 2, 2): "This path took the 2, although there was a 1 right beside it. We keep both totals.",
    ('cell', 2, 3): "The 1 looks like the better step, and for now, it is: 8 instead of 9.",
    ('cell', 3, 1): "From the 2, the path gets to this 1. From the 1 beside it, that's too far away.",
    'done': "Step to the smallest number each time, and you'd end up at 6, 1, 1, 5. That's 13.",
}
# 2) Writing the new totals into the row that's still being read. Passes LeetCode's first example, but not the second.
HARD_SAME_ROW = [[7, 1, 4], [4, 2, 8], [7, 7, 4]]
NOTES_SAME_ROW = {
    ('cell', 1, 1): "The new row is separate, so the 7 to the upper left is still there. It just isn't the smallest.",
    ('cell', 1, 2): "This square needs the 1 to its upper left. In a shared row, that 1 would be gone, and there'd be a 3 instead.",
    ('cell', 2, 2): "The 3 to the upper left again. That's the end of the best path.",
    'done': "Write the new totals into the same row, and the last square never sees the 3. You'd get 10.",
}


def by_every_path(m):
    """The slow, certain answer: follow every path."""
    n = len(m)

    def go(r, c):
        return m[r][c] + (min(go(r + 1, x) for x in (c - 1, c, c + 1) if 0 <= x < n) if r < n - 1 else 0)
    return min(go(0, c) for c in range(n))


def smallest_step(m):
    """First attempt 1: from every start, always step to the smallest number, and take the best of those paths."""
    n, sums = len(m), []
    for c in range(n):
        total = m[0][c]
        for r in range(1, n):
            c = min((x for x in (c - 1, c, c + 1) if 0 <= x < n), key=lambda x: m[r][x])
            total += m[r][c]
        sums.append(total)
    return min(sums)


def same_row(m):
    """First attempt 2: one row of totals, read and written at the same time."""
    n, best = len(m), m[0][:]
    for r in range(1, n):
        for c in range(n):
            best[c] = m[r][c] + min(best[max(c - 1, 0):c + 2])
    return min(best)


def trace(matrix):
    events, totals = [], []

    def rec(kind, **kw):
        events.append(dict(kind=kind, totals=[t[:] for t in totals], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minFallingPathSum(self, matrix: list[list[int]]) -> int:
            n = len(matrix)
            best = matrix[0][:]
            totals.append(best)                                  # display only
            rec('start')

            for r in range(1, n):
                below = [0] * n
                totals.append([])                                # display only
                for c in range(n):
                    cheapest = best[c]
                    if c > 0:
                        cheapest = min(cheapest, best[c - 1])
                    if c < n - 1:
                        cheapest = min(cheapest, best[c + 1])
                    below[c] = matrix[r][c] + cheapest
                    totals[-1].append(below[c])                  # display only
                    rec('cell', r=r, c=c, cheapest=cheapest)
                best = below
            try:                                                 # so the last step is tied to the return line
                return min(best)
            finally:
                rec('done')

    assert Solution().minFallingPathSum([r[:] for r in matrix]) == by_every_path(matrix)
    return events


def way_back(m, totals):
    """The squares of one best path, from the last row up."""
    n = len(m)
    c = totals[-1].index(min(totals[-1]))
    out = [(n - 1, c)]
    for r in range(n - 1, 0, -1):
        c = next(x for x in (c, c - 1, c + 1) if 0 <= x < n and totals[r - 1][x] == totals[r][c] - m[r][c])
        out.append((r - 1, c))
    return out[::-1]


def words(m, e, note):
    k, n = e['kind'], len(m)
    if k == 'start':
        return "In the top row, each path has only one number so far. So that number is its total.", note or "Below, there are still the plain numbers of the grid. We'll turn them into totals, row by row.", KEY
    if k == 'done':
        path = [m[r][c] for r, c in way_back(m, e['totals'])]
        return f"The smallest total in the last row is {min(e['totals'][-1])}. The path is {', '.join(map(str, path))}.", note, END
    r, c = e['r'], e['c']
    up = [str(e['totals'][r - 1][x]) for x in (c - 1, c, c + 1) if 0 <= x < n]
    return (f"Row {r}, column {c}: above are {', '.join(up[:-1])} and {up[-1]}. The smallest is {e['cheapest']}, plus its own {m[r][c]} makes {e['totals'][r][c]}.",
            note, KEY if note else STEP)


def build(m, subtitle, notes):
    n = len(m)
    sc = Scene('#931 Minimum Falling Path Sum: where did it come from?', subtitle, side_width=270, height=590)
    legend = [(ACTIVE, 'square being worked out'), (style('good')[1], 'cheapest above, or the best path'), (style('window')[1], 'finished total'), (style('muted')[1], 'number of the grid')]
    for e in trace(m):
        k, t = e['kind'], e['totals']
        note = notes.get(k) or notes.get((k, e.get('r'), e.get('c')), '')
        grid = [[t[r][c] if r < len(t) and c < len(t[r]) else m[r][c] for c in range(n)] for r in range(n)]
        st = {(r, c): 'window' if r < len(t) and c < len(t[r]) else 'muted' for r in range(n) for c in range(n)}
        links, rows, title = [], [], 'Top row'
        if k == 'cell':
            r, c = e['r'], e['c']
            st[(r, c)] = 'active'
            names = {c - 1: 'upper left', c: 'above', c + 1: 'upper right'}
            won = next(x for x in (c, c - 1, c + 1) if 0 <= x < n and t[r - 1][x] == e['cheapest'])
            for x in names:
                if 0 <= x < n:
                    links.append(dict(src=(r - 1, x), dst=(r, c), color=style('good')[1] if x == won else '#a3abb8'))
                    rows.append((names[x], t[r - 1][x], 'good' if x == won else None))
            links.sort(key=lambda q: q['color'] == style('good')[1])
            st[(r - 1, won)] = 'good'
            rows += [('own number', m[r][c]), ('total', f"{e['cheapest']} + {m[r][c]} = {t[r][c]}", 'active')]
            title = f'Row {r}, column {c}'
        elif k == 'done':
            path = way_back(m, t)
            st.update({q: 'good' for q in path})
            links = [dict(src=a, dst=b, color=style('good')[1]) for a, b in zip(path, path[1:])]
            rows = [(f'row {r}', m[r][c]) for r, c in path] + [('sum', min(t[-1]), 'good')]
            title = 'The best path'
        else:
            rows = [(f'column {c}', v) for c, v in enumerate(m[0])]
        cap, sub, hold = words(m, e, note)
        table = DPTableView(grid, row_labels=[f'row {r}' for r in range(n)], col_labels=[str(c) for c in range(n)], styles=st, links=links, max_cell=66 if n < 4 else 58, gap=26)
        sc.frame([table], cap, sub, hold, legend=legend, side=MapView(rows, title, headers=('where', 'value')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for m, want in SAMPLES:                                      # the first attempt passes both of LeetCode's examples
        assert by_every_path(m) == smallest_step(m) == want
    assert [same_row(m) for m, _ in SAMPLES] == [13, -64]        # the second attempt only passes the first one
    assert by_every_path(HARD_GREEDY) == 10 and smallest_step(HARD_GREEDY) == 13
    assert by_every_path(HARD_SAME_ROW) == 7 and same_row(HARD_SAME_ROW) == 10
    return [
        (build(HARD_GREEDY, 'Hard example: a grid with 4 rows. The cheapest next step leads the wrong way. Answer: 10.', NOTES_GREEDY),
         "Always step to the smallest number, and even try that from every start. That passes both of LeetCode's examples. Here, you'd get 13, because the best "
         "path has to pass a cheaper square. The right answer is 10."),
        (build(HARD_SAME_ROW, 'Hard example: matrix = [[7,1,4],[4,2,8],[7,7,4]]. The old total is still needed. Answer: 7.', NOTES_SAME_ROW),
         "Keep one row of totals, and write the new ones right into it. LeetCode's first example comes out right that way. Here, the total you need is "
         "overwritten one step too early, and you'd get 10. The right answer is 7."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: matrix = [[2,1,3],[6,5,4],[7,8,9]]. Each step goes straight down or one column to the side.', NOTES_MAIN)
    finish(sc, 931, "Watch the arrows: each square looks back at the row above and takes the cheapest total it can reach.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
