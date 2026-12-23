#!/usr/bin/env python3
"""#668 Kth Smallest Number in Multiplication Table: guess a value, then count row by row.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

TABLE = (3, 3, 5)                                             # LeetCode example 1
SAMPLES = [(TABLE, 3), ((2, 3, 6), 6)]
WORDS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten',
         'eleven', 'twelve']

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, guess) or by kind, replace the second caption line and hold the frame.
# 1) Stopping as soon as the count is k.
HARD_STOP = (4, 5, 11)
NOTES_STOP = {
    ('enough', 7): "Exactly eleven, so it's tempting to stop here. But there's no 7 in this table.",
    ('enough', 6): "The count didn't change between 6 and 7. Of the two, only the 6 is really in the table.",
    'done': "Stop as soon as the count is 11, and you'd return 7, a number that isn't in the table.",
}
# 2) Cutting a row off after m numbers, the number of rows, and not after n.
HARD_WIDE = (3, 7, 15)
NOTES_WIDE = {
    ('enough', 11): "Row 1 alone gave 7. A row has as many numbers as there are columns, not as there are rows.",
    ('enough', 10): "The fifteenth number is 10. It's in row 2, at 2 times 5.",
    'done': "Allow only 3 numbers per row, and the count never gets past 9. Then you'd end up at 21.",
}


def sort_all(m, n, k):
    """The definition: write out the table, put it in order and take place k."""
    return sorted(i * j for i in range(1, m + 1) for j in range(1, n + 1))[k - 1]


def stop_at_k(m, n, k):
    """The first attempt that returns the guess as soon as the count is right."""
    lo, hi = 1, m * n
    while lo < hi:
        mid = (lo + hi) // 2
        count = sum(min(mid // i, n) for i in range(1, m + 1))
        if count == k:
            return mid
        lo, hi = (lo, mid) if count > k else (mid + 1, hi)
    return lo


def cap_at_rows(m, n, k):
    """The first attempt that takes the number of rows for the length of a row."""
    lo, hi = 1, m * n
    while lo < hi:
        mid = (lo + hi) // 2
        count = sum(min(mid // i, m) for i in range(1, m + 1))
        lo, hi = (lo, mid) if count >= k else (mid + 1, hi)
    return lo


def trace(m, n, k):
    events, tries = [], []

    def rec(kind, lo, hi, mid=None, count=0, row=0, got=0):
        events.append(dict(kind=kind, lo=lo, hi=hi, mid=mid, count=count, row=row, got=got, tries=list(tries)))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findKthNumber(self, m: int, n: int, k: int) -> int:
            lo, hi = 1, m * n
            rec('start', lo, hi)
            while lo < hi:
                mid = lo + (hi - lo) // 2
                rec('guess', lo, hi, mid)
                count = sum(min(mid // i, n) for i in range(1, m + 1))
                sofar = 0                                       # display only: the same sum, row by row
                for i in range(1, m + 1):
                    sofar += min(mid // i, n)
                    rec('row', lo, hi, mid, sofar, i, min(mid // i, n))
                assert sofar == count
                tries.append((mid, count))                      # display only
                if count >= k:
                    hi = mid
                    rec('enough', lo, hi, mid, count, m)
                else:
                    lo = mid + 1
                    rec('few', lo, hi, mid, count, m)
            try:                                                # so the step is tied to the return line
                return lo
            finally:
                rec('done', lo, hi)

    assert Solution().findKthNumber(m, n, k) == sort_all(m, n, k)
    return events


def times(x):
    return 'once' if x == 1 else 'twice' if x == 2 else f'{WORDS[x]} times'


def words(e, m, n, k, notes):
    kind, lo, hi, mid, count = (e[x] for x in ('kind', 'lo', 'hi', 'mid', 'count'))
    note = (notes or {}).get(kind if kind == 'done' else (kind, mid))
    there = mid is not None and any(mid % i == 0 and mid // i <= n for i in range(1, m + 1))
    if kind == 'start':
        return (f"The answer is somewhere between 1 and {hi}, the last number in the table.",
                f"We guess a value and count how many numbers are that or less. We need at least {k}.", STEP)
    if kind == 'guess':
        return (f"Halfway between {lo} and {hi} is {mid}. How many numbers are {mid} or less?",
                "Go through the rows. One division per row is enough.", 1.4)
    if kind == 'row':
        i, got = e['row'], e['got']
        if mid // i > n:
            first = f"Row {i}: {i} fits into {mid} {times(mid // i)}, but the row has only {n} numbers. Count {got}."
        elif got == 0:
            first = f"Row {i}: {i} is already more than {mid}, so nothing counts here."
        else:
            first = f"Row {i}: {i} fits into {mid} {times(got)}, so the first {WORDS[got] + ' numbers count' if got > 1 else 'number counts'}."
        return first, f"That makes {count} so far.", 1.1 if mid // i > n else 0.85
    if kind == 'few':
        return (f"Only {count} number{' is' if count == 1 else 's are'} {mid} or less, and we need {k}.",
                f"So the answer is larger than {mid}. " + (f"Now we look from {lo} to {hi}." if lo < hi else f"That leaves only {lo}."), STEP)
    if kind == 'enough':
        first = f"{count} numbers are {mid} or less. That's enough, so {mid} stays possible."
        if note:
            return first, note, KEY
        if notes is None and not there:
            return first, f"But look, there's no {mid} in the table. So don't stop, look for something smaller.", KEY
        if notes is None and count == k:
            return first, f"The count is exactly {k}, but a smaller number could have {k} as well. Keep going.", KEY
        return first, f"The answer is {mid} or smaller. " + (f"Now we look from {lo} to {hi}." if lo < hi else f"That leaves only {lo}."), STEP
    return (f"Only {lo} is left, so {lo} is the answer.",
            note or f"It's the smallest value with at least {k} numbers at or below it, and that's always a number in the table.", END)


def build(problem, subtitle, notes=None):
    m, n, k = problem
    values = [[i * j for j in range(1, n + 1)] for i in range(1, m + 1)]
    sc = Scene('#668 Kth Smallest Number in Multiplication Table', subtitle, side_width=230)
    legend = [(ACTIVE, 'row we count'), (style('good')[1], 'counted'), (style('window')[1], 'values still possible')]
    for e in trace(m, n, k):
        kind, lo, hi, mid = e['kind'], e['lo'], e['hi'], e['mid']
        st, counted = {}, kind in ('row', 'enough', 'few')
        for r in range(m):
            for c in range(n):
                v = values[r][c]
                if kind == 'done':
                    st[r, c] = 'good' if v == lo else 'plain'
                elif counted and r + 1 <= e['row']:
                    here = kind == 'row' and r + 1 == e['row']
                    st[r, c] = ('active' if here else 'good') if v <= mid else 'muted'
        rows = [(str(g), c, 'good' if c >= k else 'bad') for g, c in e['tries']]
        cap, sub, hold = words(e, m, n, k, notes)
        span = IntervalView([(lo, hi, '', 'good' if kind == 'done' else 'window')], lo=1, hi=m * n, marker=mid,
                            title=f'The answer is between {lo} and {hi}' if lo < hi else f'The answer is {lo}')
        sc.frame([DPTableView(values, row_labels=[f'row {i}' for i in range(1, m + 1)], styles=st, max_cell=64 if m < 4 else 48), span],
                 cap, sub, hold,
                 side=MapView(rows, f'We need {k}', headers=('guess', 'or less'), empty='(no guesses yet)'),
                 counters={'answer': lo} if kind == 'done' else {'counted': e['count']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for args, want in SAMPLES:                                 # both first attempts pass both samples
        assert sort_all(*args) == stop_at_k(*args) == cap_at_rows(*args) == want
    assert sort_all(*HARD_STOP) == 6 and stop_at_k(*HARD_STOP) == 7
    assert sort_all(*HARD_WIDE) == 10 and cap_at_rows(*HARD_WIDE) == 21
    return [
        (build(HARD_STOP, 'm = 4 rows, n = 5 columns, k = 11. Hard example: one guess has the right count and is still wrong.', NOTES_STOP),
         "The guess 7 has exactly eleven numbers at or below it, but it isn't in the table. Stopping when the count is right passes both "
         "samples, but here it gives 7. The answer is 6."),
        (build(HARD_WIDE, 'm = 3 rows, n = 7 columns, k = 15. Hard example: a table that is much wider than it is tall.', NOTES_WIDE),
         "A row has as many numbers as there are columns. Cutting it off after 3, the number of rows, passes both samples, but here it "
         "gives 21. The answer is 10."),
    ]


def main():
    args = cli()
    sc = build(TABLE, 'm = 3 rows, n = 3 columns, k = 5. Find the number in place 5.')
    finish(sc, 668, "Watch the guess 5: six numbers are 5 or less, but there's no 5 in the table, so the search goes on.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
