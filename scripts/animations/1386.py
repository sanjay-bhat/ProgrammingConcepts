#!/usr/bin/env python3
"""#1386 Cinema Seat Allocation: only look at rows with reserved seats, three blocks for each.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import groupby
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (3, [[1, 2], [1, 3], [1, 8], [2, 6], [3, 1], [3, 10]])    # LeetCode example 1
SAMPLES = [(MAIN, 4), ((2, [[2, 1], [1, 8], [2, 6]]), 2), ((4, [[4, 3], [1, 4], [4, 6], [1, 7]]), 4)]
BLOCKS = {'left': range(2, 6), 'middle': range(4, 8), 'right': range(6, 10)}

# Hard examples (interactive page only). Notes are keyed by (kind, row) or by 'start' / 'free' / 'done', and hold the frame.
# 1) Going through the list and assuming that the seats of a row come one after the other. Passes all of LeetCode's examples.
HARD_MIXED = (4, [[2, 3], [1, 5], [2, 8], [1, 6], [3, 1], [2, 10], [3, 10]])
NOTES_MIXED = {
    'start': "Row 2 comes up, then row 1, and then row 2 again. The seats of a row aren't next to each other in the list.",
    ('row', 1): "Seats 5 and 6 are far apart in the list. Only together do they block all three.",
    'done': "If you start a new row whenever the row number changes, you'd return 4.",
}
# 2) Any four free seats next to each other.
HARD_ANY = (1000000000, [[1, 5], [500, 6], [1000000000, 1]])
NOTES_ANY = {
    'start': "A billion rows. We can't go through all of them, so what do we do?",
    'free': "That's one subtraction and one multiplication. We never touch these rows.",
    ('row', 1): "Seats 1 to 4 are free too. But a group can only have one of the three blocks, and 1 to 4 isn't one of them.",
    'done': "Take any four free seats in a row, and you'd return 2 more: 2,000,000,000.",
}


def in_row(taken):
    """How many groups fit in one row: try all ways to choose blocks that don't overlap."""
    free = [set(b) for b in BLOCKS.values() if not taken & set(b)]
    return 2 if any(not a & b for a in free for b in free) else min(1, len(free))


def by_rows(n, seats, fits=in_row):
    """The slow, certain answer for each row with reserved seats, plus two groups for every other row."""
    rows = {}
    for r, c in seats:
        rows.setdefault(r, set()).add(c)
    return 2 * (n - len(rows)) + sum(fits(t) for t in rows.values())


def without_sorting(n, seats):
    """First attempt 1: groupby starts a new group whenever the row number changes."""
    runs = [{c for _, c in run} for _, run in groupby(seats, key=lambda s: s[0])]
    return 2 * (n - len(runs)) + sum(in_row(t) for t in runs)


def any_four(taken):
    """First attempt 2: from left to right, take any four free seats in a row."""
    k, run = 0, 0
    for c in range(1, 11):
        run = 0 if c in taken else run + 1
        if run == 4:
            k, run = k + 1, 0
    return k


def trace(n, seats):
    events = []

    def rec(kind, row_mask, count, row=None, seat=None, free=None, used=()):
        rows = {r: [c for c in range(1, 11) if m >> (c - 1) & 1] for r, m in row_mask.items()}
        events.append(dict(kind=kind, rows=rows, count=count, row=row, seat=seat, free=free, used=list(used)))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxNumberOfFamilies(self, n: int, reservedSeats: list[list[int]]) -> int:
            LEFT  = 0b0_0001_1110
            MID   = 0b0_0111_1000
            RIGHT = 0b1_1110_0000

            row_mask: dict[int, int] = {}
            rec('start', row_mask, 0)
            for row, col in reservedSeats:
                row_mask[row] = row_mask.get(row, 0) | (1 << (col - 1))
                rec('seat', row_mask, 0, row, col)

            count = 2 * (n - len(row_mask))
            rec('free', row_mask, count)

            order = iter(list(row_mask))                        # display only: which row is this mask?
            for mask in row_mask.values():
                here = next(order)                              # display only
                left_free  = (mask & LEFT)  == 0
                mid_free   = (mask & MID)   == 0
                right_free = (mask & RIGHT) == 0
                free = dict(left=left_free, middle=mid_free, right=right_free)      # display only
                rec('row', row_mask, count, here, None, free)

                if left_free and right_free:
                    count += 2
                    rec('two', row_mask, count, here, None, free, ['left', 'right'])
                elif left_free or mid_free or right_free:
                    count += 1
                    rec('one', row_mask, count, here, None, free, ['left' if left_free else 'right' if right_free else 'middle'])
                else:                                           # display only
                    rec('none', row_mask, count, here, None, free)

            try:                                                # so the step is tied to the return line
                return count
            finally:
                rec('done', row_mask, count)

    assert Solution().maxNumberOfFamilies(n, seats) == by_rows(n, seats)
    return events


listing = lambda x: str(x[0]) if len(x) == 1 else ', '.join(map(str, x[:-1])) + f' and {x[-1]}'


def words(e, case, notes, seen):
    n, seats = case
    k, r = e['kind'], e['row']
    note = (notes or {}).get((k, r) if r else k, '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return (f"{n:,} rows with 10 seats each, and {len(seats)} seats are reserved.",
                note or "A group of four needs seats 2 to 5, 4 to 7, or 6 to 9. All four seats have to be free.", KEY if note else 3.2)
    if k == 'done':
        return f"That's {e['count']:,} groups in total.", note or "We looked at each row with reserved seats once, and at no other row.", END
    if k == 'seat':
        return f"Seat {e['seat']} in row {r:,} is reserved. Write it down for that row.", '', 1.0
    if k == 'free':
        z = n - len(e['rows'])
        if not z:
            return "There's no row without a reserved seat.", note or "Such a row would get two groups right away, without looking at it.", STEP
        return (f"{z:,} row{' has' if z == 1 else 's have'} no reserved seat at all. Two groups fit in {'it' if z == 1 else 'each'}, so that's {e['count']:,}.",
                note, KEY)
    if k == 'row':
        good = [b for b, f in e['free'].items() if f]
        said = ("All three blocks are free." if len(good) == 3 else f"Only the {good[0]} block is free." if len(good) == 1 else
                f"The {good[0]} and the {good[1]} block are free." if good else "None of the three blocks is free.")
        return f"Row {r:,}: seat{'s' if len(e['rows'][r]) > 1 else ''} {listing(e['rows'][r])} {'are' if len(e['rows'][r]) > 1 else 'is'} taken. {said}", note, KEY if note else 2.0
    if k == 'two':
        return (f"Left and right are both free, so two groups fit in row {r:,}.",
                "The middle block doesn't matter then. It overlaps with both of them.", KEY if first else 1.5)
    if k == 'one':
        b = e['used'][0]
        return (f"One group fits in row {r:,}, in the {b} block.",
                "Both sides are blocked, and the middle is still free." if b == 'middle' else
                "The middle overlaps with it, so there's no room for a second one." if e['free']['middle'] else '', KEY if b == 'middle' and first else 1.6)
    return f"No group fits in row {r:,}.", '', 1.5


def build(case, subtitle, notes=None):
    n, seats = case
    sc = Scene('#1386 Cinema Seat Allocation: three blocks per row', subtitle, side_width=230)
    seen, done = set(), {}
    for e in trace(*case):
        k = e['kind']
        shown = sorted(e['rows']) if n > 4 else list(range(1, n + 1))
        shown = shown or sorted({r for r, _ in seats})
        if k == 'free':
            done.update({r: ['left', 'right'] for r in shown if r not in e['rows']})
        if e['used']:
            done[e['row']] = e['used']
        st, vals = {}, []
        for y, r in enumerate(shown):
            taken = e['rows'].get(r, [])
            vals.append(['X' if c in taken else '' for c in range(1, 11)])
            st.update({(y, c - 1): 'muted' for c in taken})
            for b in done.get(r, []):
                st.update({(y, c - 1): 'region1' if b == 'right' else 'region0' for c in BLOCKS[b]})
        wide = max(len('middle'), *(len(f'{r:,}') for r in shown))   # so the columns of both tables line up
        if e['row'] in shown and k == 'seat':
            st[shown.index(e['row']), e['seat'] - 1] = 'active'
        main = [DPTableView(vals, row_labels=[f'{r:,}'.rjust(wide) for r in shown], col_labels=[str(c) for c in range(1, 11)], styles=st,
                            title='the cinema' if n < 5 else 'rows with reserved seats', max_cell=36)]
        if e['free']:
            taken = e['rows'][e['row']]
            look = {(y, c - 1): 'bad' if c in taken else 'good' if e['free'][b] else 'window' for y, b in enumerate(BLOCKS) for c in BLOCKS[b]}
            main.append(DPTableView([['X' if c in taken and c in BLOCKS[b] else '' for c in range(1, 11)] for b in BLOCKS], row_labels=[b.rjust(wide) for b in BLOCKS],
                                    col_labels=[str(c) for c in range(1, 11)], styles=look,
                                    title=f"the three blocks in row {e['row']:,}", max_cell=36))
        cap, sub, hold = words(e, case, notes, seen)
        sc.frame(main, cap, sub, hold, side=MapView([(f'{r:,}', ', '.join(map(str, c)), *(['active'] if r == e['row'] else [])) for r, c in e['rows'].items()],
                                                   'Reserved', ('row', 'seats'), '(nothing yet)'), counters={'groups': f"{e['count']:,}"})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # attempt 1 passes all of LeetCode's examples, attempt 2 fails the first one
        assert by_rows(*case) == without_sorting(*case) == want
    assert by_rows(*MAIN, any_four) == 5
    assert by_rows(*HARD_MIXED) == 5 and without_sorting(*HARD_MIXED) == 4
    assert by_rows(*HARD_ANY) == 1999999998 and by_rows(*HARD_ANY, any_four) == 2000000000
    return [
        (build(HARD_MIXED, 'Hard example: n = 4, reservedSeats = [[2,3],[1,5],[2,8],[1,6],[3,1],[2,10],[3,10]]. Answer: 5.', NOTES_MIXED),
         "Go through the list and start a new row whenever the row number changes, for example with Python's groupby. That passes all three of LeetCode's examples, even the "
         "unsorted ones. Here, rows 1, 2 and 3 fall into 7 pieces. You'd return 4, and the answer is 5."),
        (build(HARD_ANY, 'Hard example: n = 1000000000, reservedSeats = [[1,5],[500,6],[1000000000,1]]. Answer: 1999999998.', NOTES_ANY),
         "Take any four free seats next to each other, and you'd put a group on seats 1 to 4 or 7 to 10. That isn't allowed. You'd return 2,000,000,000, and that's 2 too many. "
         "And if you go through all the rows one by one, you'd need a billion steps."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: n = 3, reservedSeats = [[1,2],[1,3],[1,8],[2,6],[3,1],[3,10]]')
    finish(sc, 1386, "Watch row 1. Both sides are blocked, but there's still room for one group in the middle.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
