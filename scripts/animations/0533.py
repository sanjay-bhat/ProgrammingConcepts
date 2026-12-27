#!/usr/bin/env python3
"""#533 Lonely Pixel II: count the equal rows, so that no two rows ever have to be compared.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

STYLES['ink'] = ('#3a4358', '#1f2430', '#ffffff')             # a black pixel

MAIN, TARGET = ['WBWBBW', 'WBWBBW', 'WBWBBW', 'WWBWBW'], 3      # LeetCode example 1
SAMPLES = [(MAIN, TARGET, 6), (['WWB'] * 3, 1, 0)]
NOTES_MAIN = {
    ('col', 'WBWBBW', 4): "The fourth one comes from the last row, and that row looks different.",
    'done': "No two rows were ever compared. Counting them was enough.",
}

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by ('row', number), ('pile', row), ('col', row, column) or the kind of step, and hold the frame.
# 1) Skip the second rule.
HARD_RULE = ['BBWWW', 'WWBBW', 'BBWWW', 'WWBWB', 'WWWBB']
NOTES_RULE = {
    ('row', 2): "The first row with this look was row 0. It doesn't matter that another row lies between them.",
    'counted': "Every row has 2 black pixels, and so does every column. By the counts alone, all ten would qualify.",
    ('pile', 'WWBBW'): "In columns 2 and 3, there are 2 black pixels each. But they come from rows that look different.",
    'done': "Check only the counts of the rows and columns, and you'd get 10.",
}
# 2) Forget to check how many black pixels the row itself has.
HARD_COUNT = ['BBBWW', 'WWWBB', 'BBBWW', 'WWWBB']
NOTES_COUNT = {
    'counted': "There are two piles with 2 rows each, and every column has 2 black pixels. It all looks fine.",
    ('pile', 'BBBWW'): "There are enough equal rows, and the columns fit too. But each of these rows has one black pixel too many.",
    'done': "Forget the row's own count, and the first pile would add 6 as well. You'd get 10.",
}


def by_comparing(rows, target):
    """The slow, certain answer: check both rules for every black pixel, exactly as they're written."""
    cols = [''.join(c) for c in zip(*rows)]
    return sum(p == 'B' and row.count('B') == target and cols[c].count('B') == target and all(r == row for r in rows if r[c] == 'B')
               for row in rows for c, p in enumerate(row))


def only_counts(rows, target):
    """First attempt 1: check the counts of the row and the column, and nothing else."""
    cols = [''.join(c) for c in zip(*rows)]
    return sum(p == 'B' and row.count('B') == target and cols[c].count('B') == target for row in rows for c, p in enumerate(row))


def no_row_count(rows, target):
    """First attempt 2: group the equal rows, but don't check how many black pixels they have."""
    cols = [''.join(c) for c in zip(*rows)]
    return sum(target for row, times in Counter(rows).items() if times == target for c, p in enumerate(row) if p == 'B' and cols[c].count('B') == target)


def trace(rows_in, target):
    picture = [list(r) for r in rows_in]
    events = []
    st = dict(total=0, good=set())

    def rec(kind, rows, cols, **kw):
        events.append(dict(kind=kind, piles=dict(rows), cols=list(cols), total=st['total'], good=set(st['good']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findBlackPixel(self, picture: list[list[str]], target: int) -> int:
            rows = Counter()
            cols = [0] * len(picture[0])
            rec('start', rows, cols)
            r = -1                                                   # display only
            for row in picture:
                rows[''.join(row)] += 1
                for c, pixel in enumerate(row):
                    if pixel == 'B':
                        cols[c] += 1
                r += 1                                               # display only
                rec('row', rows, cols, row=r, pattern=''.join(row))
            total = 0
            rec('counted', rows, cols)
            for pattern, times in rows.items():
                if times != target or pattern.count('B') != target:
                    rec('skip', rows, cols, pattern=pattern)
                    continue
                rec('pile', rows, cols, pattern=pattern)             # display only
                for c, pixel in enumerate(pattern):
                    if pixel == 'B' and cols[c] == target:
                        total += target
                        st['total'] = total                          # display only
                        st['good'] |= {(i, c) for i, q in enumerate(rows_in) if q == pattern}   # display only
                        rec('add', rows, cols, pattern=pattern, col=c)
                    elif pixel == 'B':                               # display only
                        rec('spoiled', rows, cols, pattern=pattern, col=c)
            try:                                                     # so the last step is tied to the return line
                return total
            finally:
                rec('done', rows, cols)

    assert Solution().findBlackPixel(picture, target) == by_comparing(rows_in, target)
    return events


def words(e, names, target, notes, seen):
    k = e['kind']
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return "Equal rows go onto the same pile. We also count the black pixels of each column.", "A row, written as a text, is the name of its pile.", STEP
    if k == 'row':
        p, r = e['pattern'], e['row']
        note = notes.get(('row', r), '')
        n = e['piles'][p]
        where = f"starts a new pile, {names[p]}" if n == 1 else f"looks like the rows on pile {names[p]}. That makes {n}"
        return f"Row {r} {where}.", note or ("Its black pixels are added to their columns as well." if first else ''), KEY if note else STEP
    if k == 'counted':
        return f"All rows are counted. Now go over the piles. We need exactly {target} rows, with {target} black pixels each.", notes.get(k, ''), KEY if k in notes else STEP
    if k == 'done':
        return f"All piles are done. {e['total']} black pixels meet both rules.", notes.get(k, ''), END
    p = e['pattern']
    n, black = e['piles'][p], p.count('B')
    if k in ('skip', 'pile'):
        note = notes.get(('pile', p), '')
        rows = f"{n} row{'s' if n > 1 else ''}"
        if k == 'pile':
            return f"Pile {names[p]} has {rows} with {black} black pixel{'s' if black > 1 else ''} each. That fits.", note or "Now look at the columns where these rows are black.", KEY if note else STEP
        why = f"{rows}, but we need {target}" if n != target else f"{rows}, but each has {black} black pixels and not {target}"
        return f"Skip pile {names[p]}. It has {why}.", note, KEY if note else STEP
    c = e['col']
    note = notes.get(('col', p, c), '')
    if k == 'add':
        return (f"Column {c} has {target} black pixels, and pile {names[p]} brings all of them. Add {target}.", note or
                ("There's no room for a different row. So all rows that are black here look the same." if first else ''), KEY if first or note else STEP)
    return f"Column {c} has {e['cols'][c]} black pixels, and not {target}. Nothing counts here.", note, KEY if first or note else STEP


def build(rows, target, subtitle, notes):
    m, n = len(rows), len(rows[0])
    names = {}
    for r in rows:
        names.setdefault(r, 'ABCDEFG'[len(names)])
    sc = Scene('#533 Lonely Pixel II: count the equal rows', subtitle, width=880, height=330 + 52 * (m + 1), side_width=270)
    legend = [(ACTIVE, 'what we look at'), (style('good')[1], 'counts'), (style('window')[1], 'counts of the columns')]
    seen = set()
    for e in trace(rows, target):
        k, p, c = e['kind'], e.get('pattern'), e.get('col')
        table = [list(r) for r in rows] + [list(e['cols'])]
        looks = {(i, j): 'ink' if x == 'B' else 'muted' for i, r in enumerate(rows) for j, x in enumerate(r)}
        looks |= {q: 'good' for q in e['good']} | {(m, j): 'window' for j in range(n)}
        labels = [(names[r] if r in e['piles'] and (k != 'row' or i <= e['row']) else '') + f' {i}' for i, r in enumerate(rows)] + ['count']
        rings = []
        if k == 'row':
            rings = [((e['row'], j), ACTIVE) for j in range(n)]
            looks |= {(m, j): 'active' for j in range(n) if rows[e['row']][j] == 'B'}
        elif k in ('skip', 'pile'):
            rings = [((i, j), ACTIVE) for i, r in enumerate(rows) if r == p for j in range(n)]
        elif c is not None:
            rings = [((i, c), ACTIVE) for i, r in enumerate(rows) if r[c] == 'B']
            looks[m, c] = 'good' if k == 'add' else 'bad'
        look = {'skip': 'bad', 'pile': 'good', 'add': 'good', 'spoiled': 'good', 'row': 'active'}.get(k)
        side = [(f"{names[q]} {q}", f"{t} row{'s' if t > 1 else ''}, {q.count('B')} black", look if q == p else None) for q, t in e['piles'].items()]
        cap, sub, hold = words(e, names, target, notes, seen)
        view = DPTableView(table, row_labels=labels, col_labels=list(range(n)), styles=looks, rings=rings, max_cell=46)
        sc.frame(view, cap, sub, hold, legend=legend, counters={'target': target, 'total': e['total']},
                 side=MapView(side, 'The piles', headers=('name', 'size, black per row'), empty='(none yet)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for rows, target, want in SAMPLES:
        assert by_comparing(rows, target) == only_counts(rows, target) == no_row_count(rows, target) == want
    assert by_comparing(HARD_RULE, 2) == 4 and only_counts(HARD_RULE, 2) == 10
    assert by_comparing(HARD_COUNT, 2) == 4 and no_row_count(HARD_COUNT, 2) == 10
    return [
        (build(HARD_RULE, 2, 'Hard example: all the counts fit, but not all the rows. Answer: 4.', NOTES_RULE),
         "Check only the counts of the row and the column, and forget the second rule. That passes both of LeetCode's examples. Here, every row and every "
         "column has exactly 2 black pixels, so you'd get 10. But only two of the rows look the same. The right answer is 4."),
        (build(HARD_COUNT, 2, 'Hard example: a pile of the right size, with too many black pixels. Answer: 4.', NOTES_COUNT),
         "Group the equal rows, and check the size of the group and the columns, but not how many black pixels the rows have. That passes both of LeetCode's "
         "examples too. Here, one of the groups has rows with 3 black pixels, and you'd get 10. The right answer is 4."),
    ]


def main():
    args = cli()
    sc = build(MAIN, TARGET, 'LeetCode example 1, target = 3. The letter beside a row says which pile it belongs to.', NOTES_MAIN)
    finish(sc, 533, "Watch column 1. It has exactly as many black pixels as there are equal rows on the pile, so there can't be a different row among them.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
