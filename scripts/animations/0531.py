#!/usr/bin/env python3
"""#531 Lonely Pixel I: count the black pixels of every row and column first, then check each pixel.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

STYLES['ink'] = ('#3a4358', '#1f2430', '#ffffff')             # a black pixel

MAIN = ['WWB', 'WBW', 'BWW']                                    # LeetCode example 1
SAMPLES = [(MAIN, 3), (['BBB', 'BBW', 'BBB'], 0)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (pass, row, column), or by the kind of step, and hold the frame.
# 1) Check only the row.
HARD_COLUMN = ['WBWWW', 'WWWBW', 'WBWWW', 'BWWWW', 'WWWWB']
NOTES_COLUMN = {
    (1, 2, 1): "This is the second black pixel in column 1. That spoils it for both of them.",
    'counted': "Every row has exactly one black pixel. So if we checked only the rows, we'd say 5.",
    (2, 0, 1): "Alone in its row, but there's another one further down in the same column.",
    'done': "Two of the five share a column. Checking only the rows gives 5.",
}
# 2) Count the rows and the columns with a single black pixel, and take the smaller number.
HARD_LINES = ['BWWWB', 'WWBWW', 'WWBWW', 'WBWWW']
NOTES_LINES = {
    'counted': "Three rows say 1, and three columns say 1. So is the answer 3? Let's check each pixel.",
    (2, 0, 0): "This is one of the columns that say 1. But its row says 2.",
    (2, 1, 2): "And this is one of the rows that say 1. But its column says 2.",
    (2, 3, 1): "Here, both numbers are 1, and for the same pixel.",
    'done': "Three rows and three columns have a single black pixel. But only once do they meet in the same one.",
}


def by_searching(rows):
    """The slow, certain answer: walk along the row and the column of every black pixel."""
    return sum(c == 'B' and row.count('B') == 1 and [r[j] for r in rows].count('B') == 1
               for row in rows for j, c in enumerate(row))


def only_rows(rows):
    """First attempt 1: a pixel is lonely if it's alone in its row."""
    return sum(r.count('B') == 1 for r in rows)


def lines_only(rows):
    """First attempt 2: count the rows with one pixel and the columns with one pixel, and take the smaller number."""
    return min(sum(r.count('B') == 1 for r in rows), sum(c.count('B') == 1 for c in zip(*rows)))


def trace(rows):
    picture = [list(r) for r in rows]
    events = []
    st = dict(rows=[], cols=[], lonely=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, rows=list(st['rows']), cols=list(st['cols']), lonely=st['lonely'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findLonelyPixel(self, picture: list[list[str]]) -> int:
            m, n = len(picture), len(picture[0])
            row_count = [0] * m
            col_count = [0] * n
            st['rows'], st['cols'] = row_count, col_count            # display only
            rec('start')
            for i in range(m):
                for j in range(n):
                    if picture[i][j] == 'B':
                        row_count[i] += 1
                        col_count[j] += 1
                        rec('count', at=(i, j))
            lonely = 0
            rec('counted')
            for i in range(m):
                for j in range(n):
                    if picture[i][j] == 'B' and row_count[i] == 1 and col_count[j] == 1:
                        lonely += 1
                        st['lonely'] = lonely                        # display only
                        rec('lonely', at=(i, j))
                    elif picture[i][j] == 'B':                       # display only
                        rec('not', at=(i, j))
            try:                                                     # so the last step is tied to the return line
                return lonely
            finally:
                rec('done')

    assert Solution().findLonelyPixel(picture) == by_searching(rows)
    return events


def words(e, notes, seen):
    k = e['kind']
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return "Keep one number for each row and one for each column. They all start at 0.", "They'll say how many black pixels are in that line.", STEP
    if k == 'counted':
        return ("The first pass is finished, and all the counts are complete. Now go over the black pixels again.",
                notes.get(k) or "During the first pass, we couldn't decide yet. Another one could have come further down.", KEY)
    if k == 'done':
        s = f"That was the last pixel. {e['lonely']} of the black pixels {'is' if e['lonely'] == 1 else 'are'} lonely."
        return s, notes.get(k) or "Each check was only a look at two numbers.", END
    i, j = e['at']
    r, c = e['rows'][i], e['cols'][j]
    note = notes.get((1 if k == 'count' else 2, i, j), '')
    if k == 'count':
        return (f"({i},{j}) is black. Add 1 to row {i} and 1 to column {j}.", note or ("Each black pixel counts once for its row and once for its column." if first else ''),
                KEY if note else STEP)
    if k == 'lonely':
        return f"({i},{j}): its row says 1, and its column says 1. It's lonely.", note or ("The only black pixel in both lines is this one itself." if first else ''), KEY if first or note else STEP
    return (f"({i},{j}): its row says {r}, and its column says {c}. It isn't lonely.", note or ("Both numbers have to be 1." if first else ''), KEY if first or note else STEP)


def build(rows, subtitle, notes=None):
    m, n = len(rows), len(rows[0])
    sc = Scene('#531 Lonely Pixel I: count first, decide later', subtitle, width=860, height=330 + 56 * (m + 1), side_width=230)
    legend = [(ACTIVE, 'this pixel'), (style('good')[1], 'lonely'), (style('window')[1], 'counts')]
    seen, found = set(), set()
    for e in trace(rows):
        k, at = e['kind'], e.get('at')
        if k == 'lonely':
            found.add(at)
        table = [list(r) + [e['rows'][i]] for i, r in enumerate(rows)] + [list(e['cols']) + [None]]
        looks = {(i, j): 'ink' if c == 'B' else 'muted' for i, r in enumerate(rows) for j, c in enumerate(r)}
        looks |= {p: 'good' for p in found}
        looks |= {(i, n): 'window' for i in range(m)} | {(m, j): 'window' for j in range(n)} | {(m, n): 'muted'}
        rings, facts = [], []
        if at:
            i, j = at
            rings.append((at, ACTIVE))
            one = (lambda v: 'good' if v == 1 else 'bad') if k != 'count' else (lambda v: 'active')
            looks[i, n], looks[m, j] = one(e['rows'][i]), one(e['cols'][j])
            facts = [(f'row {i}', e['rows'][i], one(e['rows'][i])), (f'column {j}', e['cols'][j], one(e['cols'][j]))]
        cap, sub, hold = words(e, notes or {}, seen)
        view = DPTableView(table, row_labels=[f'row {i}' for i in range(m)] + ['count'], col_labels=list(range(n)) + ['count'], styles=looks, rings=rings, max_cell=48)
        sc.frame(view, cap, sub, hold, legend=legend, counters={'lonely': e['lonely']},
                 side=MapView(facts, 'Black pixels in', headers=('line', 'how many'), empty='(no pixel chosen)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for rows, want in SAMPLES:
        assert by_searching(rows) == only_rows(rows) == lines_only(rows) == want
    assert by_searching(HARD_COLUMN) == 3 and only_rows(HARD_COLUMN) == 5
    assert by_searching(HARD_LINES) == 1 and lines_only(HARD_LINES) == 3
    return [
        (build(HARD_COLUMN, 'Hard example: two pixels share a column. Answer: 3.', NOTES_COLUMN),
         "Check only whether a pixel is alone in its row. That passes both of LeetCode's examples. Here, each of the five rows has a single black pixel, "
         "so you'd get 5. But two of them share a column. The right answer is 3."),
        (build(HARD_LINES, 'Hard example: three rows and three columns have a single pixel. Answer: 1.', NOTES_LINES),
         "Count the rows with a single black pixel and the columns with a single one, and take the smaller number. That passes both of LeetCode's examples too. "
         "Here, it gives 3, but the pixels in those rows aren't the ones in those columns. The right answer is 1."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1. The last column and the last row hold the counts.')
    finish(sc, 531, "Watch the step in the middle, when all the counts are complete. From there on, each pixel needs only a look at two numbers.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
