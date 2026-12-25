#!/usr/bin/env python3
"""#1411 Number of Ways to Paint N x 3 Grid: only two kinds of rows, so two counts are enough.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The rows that fit below are listed by trying all 12.
"""
import os
import sys
from itertools import product
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 3
MAIN_TAB = 'Main example'                                        # not one of LeetCode's examples (they are 1 and 5000)
PAINT = {'R': 'region8', 'Y': 'region3', 'G': 'region0'}
ROWS = [''.join(r) for r in product('RYG', repeat=3) if r[0] != r[1] != r[2]]
KIND = lambda r: 'ABA' if r[0] == r[2] else 'ABC'
FITS = lambda a, b: all(x != y for x, y in zip(a, b))

# Hard examples (interactive page only). Both first attempts are right for LeetCode's first example, n = 1.
# Notes are keyed by the number of the row, or by 'start' / 'done', and hold the frame.
# 1) Changing aba first, and then using it for abc.
HARD_ORDER = 4
NOTES_ORDER = {
    'start': "Write the two updates below each other, and the second one can go wrong.",
    2: "Both use the old 6 and 6. If aba were 30 already, abc would come out as 72 instead of 24.",
    3: "Again, both sums use the 30 and the 24 from the row above.",
    'done': "Change aba first and use the new value for abc, and you'd return 7,002.",
}
# 2) A 32-bit number.
HARD_INT = 14
NOTES_INT = {
    'start': "In C#, Java or Rust, is a normal 32-bit number enough? After all, we take the remainder after each row.",
    14: "The first sum is above 2,147,483,647. That's too much for 32 bits, and it happens before we take the remainder.",
    'done': "With an int in C#, you'd return 81,403,250. Use a long.",
}


def by_rows(n):
    """The slow, certain answer: one counter for each of the 12 rows, and every pair is compared. No remainder."""
    count = {r: 1 for r in ROWS}
    for _ in range(n - 1):
        count = {r: sum(c for q, c in count.items() if FITS(q, r)) for r in ROWS}
    return sum(count.values())


def one_after_the_other(n, mod=10**9 + 7):
    """First attempt 1: abc is worked out with the new aba."""
    aba = abc = 6
    for _ in range(n - 1):
        aba = (aba * 3 + abc * 2) % mod
        abc = (aba * 2 + abc * 2) % mod
    return (aba + abc) % mod


def with_int(n, mod=10**9 + 7):
    """First attempt 2: what C# does with int. Too large wraps around, and % keeps the sign."""
    wrap = lambda x: (x + 2**31) % 2**32 - 2**31
    rest = lambda x: abs(x) % mod * (1 if x >= 0 else -1)
    aba = abc = 6
    for _ in range(n - 1):
        aba, abc = rest(wrap(aba * 3 + abc * 2)), rest(wrap(aba * 2 + abc * 2))
    return rest(wrap(aba + abc))


def trace(n, explain):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numOfWays(self, n: int) -> int:
            MOD = 10**9 + 7
            rec('start')
            aba, abc = 6, 6
            counts = [(6, 6)]
            rec('one', counts=counts)

            for _ in range(n - 1):
                if explain and len(counts) == 1:
                    rec('below', top='RYR', counts=counts)
                    rec('below', top='RYG', counts=counts)
                old = (aba, abc)
                aba, abc = (aba * 3 + abc * 2) % MOD, (aba * 2 + abc * 2) % MOD
                counts = counts + [(aba, abc)]
                rec('step', row=len(counts), old=old, counts=counts, cut=old[0] * 3 + old[1] * 2 >= MOD or old[0] * 2 + old[1] * 2 >= MOD)

            try:                                                 # so the step is tied to the return line
                return (aba + abc) % MOD
            finally:
                rec('done', counts=counts, answer=(aba + abc) % MOD)

    assert Solution().numOfWays(n) == by_rows(n) % (10**9 + 7)
    return events


NAME = {'R': 'red', 'Y': 'yellow', 'G': 'green'}
spell = lambda r: ', '.join(NAME[x] for x in r)


def words(e, n, note):
    k = e['kind']
    if k == 'start':
        return f"How many ways are there to paint {n} rows of 3 cells with 3 colors? Neighbors must be different.", note or "Red, yellow and green. This is one of the ways.", KEY if note else 2.6
    if k == 'one':
        return "One row alone: 6 ways where the outer cells match, and 6 where all three are different.", note or "Call them ABA and ABC. We only need these two kinds.", KEY
    if k == 'below':
        a = sum(KIND(r) == 'ABA' for r in ROWS if FITS(e['top'], r))
        c = sum(KIND(r) == 'ABC' for r in ROWS if FITS(e['top'], r))
        if a == 3:
            return f"Above is {spell(e['top'])}, an ABA row. Five rows fit below: {a} ABA and {c} ABC.", "With other colors, it's the same. Just swap the names of the colors.", KEY
        return f"Above is {spell(e['top'])}, an ABC row. Here, only four fit: {a} ABA and {c} ABC.", "So it's not the same number for every row. That's why we need two counts.", KEY
    if k == 'step':
        a, c = e['counts'][-1]
        if e['cut']:
            return f"Row {e['row']}. The sums are over 1 billion now, so we take the remainder.", note, KEY if note else 1.8
        first = e['row'] == 2
        return (f"Row {e['row']}: {a:,} ways end in ABA, and {c:,} end in ABC.",
                note or ("Both sums use the counts from the row above." if first else ''), KEY if note else 2.4 if e['row'] < 5 and n < 10 else 0.7)
    a, c = e['counts'][-1]
    return f"{a:,} plus {c:,} is {a + c:,}." + (f" Take the remainder: {e['answer']:,}." if e['answer'] != a + c else ' All done!'), note or "Two numbers, and one small step per row. That's fast for 5,000 rows, too.", END


def build(n, subtitle, notes=None, explain=False):
    sc = Scene('#1411 Paint N x 3 Grid: only two kinds of rows', subtitle)
    legend = [(style(PAINT['R'])[1], 'red'), (style(PAINT['Y'])[1], 'yellow'), (style(PAINT['G'])[1], 'green')]
    paint = lambda rows: {(r, c): PAINT[x] for r, row in enumerate(rows) for c, x in enumerate(row)}
    demo = ['RYG', 'YGR', 'RYG']
    for e in trace(n, explain):
        k = e['kind']
        cap, sub, hold = words(e, n, (notes or {}).get(e.get('row', k), ''))
        if k == 'start':
            views = [DPTableView([list(r) for r in demo], styles=paint(demo), max_cell=62, font=22, gap=6) if explain else
                     TextView(['below ABA:  3 ABA  2 ABC', 'below ABC:  2 ABA  2 ABC'], title='How many rows fit below', size=17)]
        elif k == 'one':
            six = [[r for r in ROWS if KIND(r) == t] for t in ('ABA', 'ABC')]
            views = [ChipsView([(r, 'gold') for r in six[0]], title='ABA: 6 rows', size=20), ChipsView([(r, 'window') for r in six[1]], title='ABC: 6 rows', size=20)]
        elif k == 'below':
            fit = sorted((r for r in ROWS if FITS(e['top'], r)), key=KIND)
            rows = [e['top']] + fit
            views = [DPTableView([list(r) for r in rows], row_labels=['above'] + [KIND(r) for r in fit], styles=paint(rows), max_cell=44, font=18, gap=5)]
        else:
            wide = n > 9                                         # long numbers: shorter lines, so they fit on a phone
            last = [f'{i:>2} {a:>12,} {c:>12,}' if wide else f'row {i}:  ABA {a:,}  ABC {c:,}' for i, (a, c) in enumerate(e['counts'], 1)][-3 if wide else -4:]
            views = [TextView(last[:-1] + [(last[-1], 'good')], title='Row, ways in ABA, ways in ABC' if wide else 'Ways that end in', size=17)]
            if k == 'step':
                a, c = e['old']
                lines = []
                for t, x, y in (('ABA', 3, 2), ('ABC', 2, 2)):
                    total = f'{a * x + c * y:,}'
                    lines += [f'{t}: {a:,} x {x}', f'   + {c:,} x {y}', f'   = {total}'] if wide else [f'{t}: {a} x {x} + {c} x {y} = {total}']
                views.insert(0, TextView(lines, title=f"Row {e['row']}, from row {e['row'] - 1}", size=17))
        sc.frame(views, cap, sub, hold, legend=legend if k == 'below' or k == 'start' and explain else None)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert one_after_the_other(1) == with_int(1) == by_rows(1) == 12
    assert by_rows(HARD_ORDER) == 1122 and one_after_the_other(HARD_ORDER) == 7002
    assert all(with_int(n) == by_rows(n) for n in range(1, HARD_INT))            # 14 is the first one that goes wrong
    assert by_rows(HARD_INT) == 4376370546 and by_rows(HARD_INT) % (10**9 + 7) == 376370518 and with_int(HARD_INT) == 81403250
    return [
        (build(HARD_ORDER, 'Hard example: n = 4. Answer: 1122.', NOTES_ORDER),
         "Write two lines: first change aba, then work out abc. For n = 1, that's still right, because the loop doesn't run. "
         "But the second line uses the new aba and not the old one. For n = 4, you'd get 7002 instead of 1122."),
        (build(HARD_INT, 'Hard example: n = 14. Answer: 376370518.', NOTES_INT),
         "Use a 32-bit number, and take the remainder after each row. That's right for up to 13 rows. But the sum is there before the remainder is, "
         "and for row 14, it doesn't fit anymore. In C#, you'd get 81403250 instead of 376370518, and no error. Python's numbers can't overflow."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'n = 3 (LeetCode\'s examples are n = 1 and n = 5000)', explain=True)
    finish(sc, 1411, "Watch the rows that fit below. Under a row with two colors, there are five, and under a row with three colors, only four. The rest is two small sums.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
