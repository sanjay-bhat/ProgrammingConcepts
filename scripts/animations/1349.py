#!/usr/bin/env python3
"""#1349 Maximum Students Taking Exam: row by row, one result per pattern of the row.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ['#.##.#', '.####.', '#.##.#']                            # LeetCode example 1
SAMPLES = [(MAIN, 4), (['.#', '##', '#.', '##', '.#'], 3), (['#...#', '.#.#.', '..#..', '.#.#.', '#...#'], 10)]

# Notes are keyed by (row, pattern as text) or by 'start' / 'done', and hold the frame.
NOTES_MAIN = {
    (1, '.####.'): "Nobody sits in this row, and it still keeps a 2. Will any other pattern of this row beat that?",
}
# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# 1) Checking only one of the two diagonals.
HARD_DIAGONAL = ['.#.#', '.##.', '#...']
NOTES_DIAGONAL = {
    'start': "Six students would fit if only the neighbors in the row counted. How many are left with the diagonals?",
    (1, '.##S'): "The clash is with seat 2 in front, diagonally to the left. That's the side that's easy to forget.",
    (2, '#S.S'): "Seat 1 clashes with seat 0 in front, diagonally to the left again. So the middle row can't be full.",
    'done': "Check only the diagonal to the right, and all six would seem to fit.",
}
# 2) Every row as full as possible, or empty.
HARD_FULL = ['#.##', '.#..', '#.##']
NOTES_FULL = {
    'start': "The middle row has room for two students. Is it worth it?",
    (1, '.#.S'): "Only one student, although the first seat is free as well. Keep an eye on this pattern.",
    (1, 'S#.S'): "This row is full now, but it doesn't go with the student in front.",
    (2, '#S##'): "The best partner is the row with only one student in it.",
    'done': "Allow only full or empty rows, and you'd return 2. One free seat in the middle makes room for two others.",
}


def text(row, mask):
    """A row as text: S is a student."""
    return ''.join('S' if mask >> j & 1 else x for j, x in enumerate(row))


def every_set(seats):
    """The slow, certain answer: try each good seat with a student and without one."""
    cells = [(i, j) for i, row in enumerate(seats) for j, x in enumerate(row) if x == '.']

    def go(k, taken):
        if k == len(cells):
            return len(taken)
        i, j = cells[k]
        free = not {(i, j - 1), (i - 1, j - 1), (i - 1, j + 1)} & taken
        return max(go(k + 1, taken), go(k + 1, taken | {(i, j)}) if free else 0)
    return go(0, frozenset())


def by_rows(seats, both=True, only_full=False):
    """The first attempts: with one diagonal only, or with rows that are full or empty."""
    prev = {0: 0}
    for row in seats:
        good = [k for k in range(1 << len(row)) if not k & k >> 1 and all(row[j] == '.' for j in range(len(row)) if k >> j & 1)]
        if only_full:
            good = [k for k in good if k == 0 or not any(q != k and q & k == k for q in good)]
        prev = {k: max(c + bin(k).count('1') for p, c in prev.items() if not k & p >> 1 and not (both and k & p << 1)) for k in good}
    return max(prev.values())


def trace(seats):
    events = []
    st = dict(i=0, before={}, now={}, chain={})

    def rec(kind, **kw):
        events.append(dict(kind=kind, i=st['i'], before=dict(st['before']), now=dict(st['now']), chain=dict(st['chain']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxStudents(self, seats: list[list[str]]) -> int:
            m, n = len(seats), len(seats[0])
            good = [
                sum(1 << j for j in range(n) if seats[i][j] == '.') for i in range(m)
            ]
            prev = {0: 0}
            rec('start')

            result = 0
            for i in range(m):
                curr = {}
                st.update(i=i, before=prev, now=curr)           # display only
                for mask in range(1 << n):
                    if (mask & good[i]) != mask: continue
                    if mask & (mask >> 1): continue

                    pairs = []                                  # display only
                    for prev_mask, prev_count in prev.items():
                        pairs.append((prev_mask, prev_count, not (mask & prev_mask >> 1 or mask & prev_mask << 1)))     # display only
                        if mask & (prev_mask >> 1): continue
                        if mask & (prev_mask << 1): continue
                        count = prev_count + bin(mask).count('1')
                        if mask not in curr or curr[mask] < count:
                            curr[mask] = count
                            st['chain'][i, mask] = prev_mask    # display only
                        result = max(result, curr[mask])
                    rec('plan', mask=mask, pairs=pairs)

                prev = curr if curr else {0: 0}

            try:                                                # so the step is tied to the return line
                return result
            finally:
                rec('done')

    assert Solution().maxStudents([list(row) for row in seats]) == every_set(seats)
    return events


def taken(mask):
    """'nobody', 'a student in seat 0' or 'students in seats 0 and 5'."""
    at = [str(j) for j in range(mask.bit_length()) if mask >> j & 1]
    if len(at) < 2:
        return f'a student in seat {at[0]}' if at else 'nobody'
    return f"students in seats {', '.join(at[:-1])} and {at[-1]}"


def words(e, seats, note):
    k, i = e['kind'], e['i']
    if k == 'start':
        return ("Seat as many students as you can. Nobody may have someone on the left, on the right, or diagonally in front.",
                note or "Go from the front row to the back row, and try all the patterns of each row.", KEY)
    if k == 'done':
        return f"The best number in the last row is {max(e['now'].values())}. That's the answer.", note or "The middle row stays empty, so that the front and the back can both be full.", END
    mask, pairs = e['mask'], e['pairs']
    here, total = bin(mask).count('1'), e['now'][mask]
    where = f"Row {i} with {taken(mask)}"
    if i == 0:
        return f"{where}: that's the first row, so nothing can clash.", note or ("A row that stays empty is a pattern too." if here == 0 else ''), KEY if note else 1.4
    clash = sum(1 for p in pairs if not p[2])
    if here == 0:
        return f"{where}: that fits behind every pattern. The best one brings {total}.", note, KEY if note else 1.7
    how = 'no pattern in front clashes.' if clash == 0 else f"{clash} of the {len(pairs)} patterns in front {'clashes' if clash == 1 else 'clash'}."
    return f"{where}: {how} The best sum is {total}.", note, KEY if note else 1.9


def build(seats, subtitle, notes=None):
    m, n = len(seats), len(seats[0])
    sc = Scene('#1349 Maximum Students Taking Exam', subtitle, side_width=290)
    legend = [(ACTIVE, 'students in this row'), (style('good')[1], 'best rows in front'), (style('muted')[1], 'broken seat')]
    for e in trace(seats):
        k, i = e['kind'], e['i']
        plan, rows = {}, []
        mask = e.get('mask')
        if k == 'done':
            mask = max(e['now'], key=lambda q: e['now'][q])
        if mask is not None:                                    # the best rows in front of this pattern
            r, q = i, mask
            while r >= 0:
                plan[r] = q
                r, q = r - 1, e['chain'][r, q]
        if k == 'plan' and i:
            for p, c, ok in e['pairs']:
                here = bin(mask).count('1')
                rows.append((text(seats[i - 1], p), f'{c} + {here} = {c + here}' if ok else 'clash', 'bad' if not ok else 'good' if p == e['chain'][i, mask] else 'plain'))
        cells = [[{'style': 'muted', 'label': '#'} if x == '#' else
                  {'style': 'active' if r == i and k == 'plan' else 'good', 'label': 'S'} if plan.get(r, 0) >> c & 1 else {'style': 'plain'}
                  for c, x in enumerate(row)] for r, row in enumerate(seats)]
        chips = [(f'{text(seats[i], q)} {c}', 'good' if k == 'done' and q == mask else 'active' if q == mask else 'plain') for q, c in e['now'].items()] if k != 'start' else []
        cap, sub, hold = words(e, seats, (notes or {}).get((i, text(seats[i], mask)) if k == 'plan' else k, ''))
        sc.frame([GridView(cells, bridges=False, cell=54), ChipsView(chips, title=f'Best number for each pattern of row {i}', empty='(none yet)')],
                 cap, sub, hold,
                 side=MapView(rows, f'Row {i - 1}, in front' if rows else 'Row in front', headers=('pattern', 'sum') if rows else ('', ''), empty='(no row in front)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for seats, want in SAMPLES:                                 # both first attempts pass LeetCode's examples
        assert every_set(seats) == by_rows(seats) == by_rows(seats, both=False) == by_rows(seats, only_full=True) == want
    assert every_set(HARD_DIAGONAL) == 4 and by_rows(HARD_DIAGONAL, both=False) == 6
    assert every_set(HARD_FULL) == 3 and by_rows(HARD_FULL, only_full=True) == 2
    return [
        (build(HARD_DIAGONAL, 'Hard example: seats = [".#.#", ".##.", "#..."]. Answer: 4.', NOTES_DIAGONAL),
         "Shift the row in front by one place, and compare. That finds one diagonal, and it's easy to forget the other. With only one of them, all three of LeetCode's examples "
         "still come out right. Here you'd return 6, and the answer is 4."),
        (build(HARD_FULL, 'Hard example: seats = ["#.##", ".#..", "#.##"]. Answer: 3.', NOTES_FULL),
         "Save some work: only try rows that are full, so that nobody else fits in, or completely empty. That passes all three examples. Here the middle row has to be "
         "half full. You'd return 2, and the answer is 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: three rows with six seats each', NOTES_MAIN)
    finish(sc, 1349, "Every pattern of a row looks for its best partner in the row in front. Only that one row is needed, because nobody can see any further.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
