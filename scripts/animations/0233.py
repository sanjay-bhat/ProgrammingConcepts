#!/usr/bin/env python3
"""#233 Number of Digit One: count the 1s one place at a time, in rounds.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLE = 13                                            # LeetCode example 1: 6
SAMPLES = [(13, 6), (0, 0)]
PLACES = ['units', 'tens', 'hundreds', 'thousands', 'ten thousands']

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, factor); they replace the second caption line and hold the frame.
# 1) No separate case for a 0.
HARD_ZERO = 3050
NOTES_ZERO = {
    ('case', 1): "The next one would be 3051, and that's past the end.",
    ('case', 100): "We stop at 3050. The next numbers with a 1 here start at 3100. Count them anyway, and you'd be 100 too high.",
    'end': "There's no 0 to deal with in 13, so both samples pass without a case for it. Here you'd get 2016.",
}
# 2) Taking only the next digit as "what's to the right".
HARD_REST = 4127
NOTES_REST = {
    ('split', 100): "To the right means everything to the right: 27, not just the 2.",
    ('case', 100): "From 4100 to 4127 is 28 numbers. Look only at the 2, and you'd count 3 of them.",
    'end': "In 13 there's only one digit to the right of the 1, so the samples can't tell the difference. Here you'd get 2236.",
}


def no_zero_case(n):
    """First attempt 1: a 1 is special, and every other digit gets a full extra round."""
    count, f = 0, 1
    while f <= n:
        high, cur, low = n // (f * 10), n // f % 10, n % f
        count += high * f + low + 1 if cur == 1 else (high + 1) * f
        f *= 10
    return count


def next_digit_only(n):
    """First attempt 2: low is the single digit to the right."""
    digits, count = str(n), 0
    for i, ch in enumerate(digits):
        f = 10 ** (len(digits) - 1 - i)
        high, low = int(digits[:i] or 0), int(digits[i + 1:i + 2] or 0)
        count += high * f if ch == '0' else high * f + low + 1 if ch == '1' else (high + 1) * f
    return count


def trace(n):
    events, now = [], {}

    def rec(kind, count, f, **kw):
        now.update(kw)
        events.append(dict(kind=kind, count=count, f=f, **now))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def countDigitOne(self, n: int) -> int:
            count = 0
            f = 1
            rec('start', count, f)
            while f <= n:
                high = n // (f * 10)
                cur = (n // f) % 10
                low = n % f
                rec('split', count, f, high=high, cur=cur, low=low)
                before = count                              # display only
                if cur == 0:
                    rec('case', count, f)
                    count += high * f
                elif cur == 1:
                    rec('case', count, f)
                    count += high * f + low + 1
                else:
                    rec('case', count, f)
                    count += (high + 1) * f
                rec('add', count, f, added=count - before)
                f *= 10
            try:
                return count
            finally:
                rec('end', count, f)

    got = Solution().countDigitOne(n)
    assert got == sum(str(i).count('1') for i in range(n + 1))
    return events


class Row(View):
    """Two views side by side."""

    def __init__(self, left, right, split=0.5):
        self.left, self.right, self.split = left, right, split

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        mid = x0 + (x1 - x0) * self.split
        self.left.draw(p, (x0, y0, mid - 12, y1))
        self.right.draw(p, (mid + 12, y0, x1, y1))
        self.used = max(self.left.used, self.right.used)


class Column(View):
    """Views on top of each other."""

    def __init__(self, *views, gap=26):
        self.views, self.gap = list(views), gap

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        y = y0
        for v in self.views:
            v.draw(p, (x0, y, x1, y1))
            y += v.used + self.gap
        self.used = y - y0 - self.gap


def place(f):
    return PLACES[len(str(f)) - 1]


def rounds(e, n):
    """The runs of numbers with a 1 in this place: (first, last) for each finished round, then the last round."""
    f = e['f']
    full = [(h * 10 * f + f, h * 10 * f + 2 * f - 1) for h in range(e['high'])]
    a = e['high'] * 10 * f + f
    return full, (a, min(n, a + f - 1)) if e['cur'] else (a, a + f - 1)


def span(a, b):
    return f'{a}' if a == b else f'{a} to {b}'


def words(e, n, notes):
    k, f = e['kind'], e['f']
    note, own = (notes or {}).get((k, f)), notes is None
    if k == 'start':
        return (f"Write down every number from 0 to {n}. How many 1s did you write?",
                "Take one place at a time: first the units, then the tens, and so on.", STEP)
    if k == 'end':
        return (f"No places left. The answer is {e['count']}.",
                (notes or {}).get('end') or "The 11 was counted once for its units and once for its tens, as it should be. One step per digit: O(log n).", END)
    high, cur, low = e['high'], e['cur'], e['low']
    if k == 'split':
        left = f"{high} to its left" if high else "nothing to its left"
        right = f"{low} to its right" if f > 1 else "nothing to its right"
        run = "one number" if f == 1 else f"{f} numbers in a row"
        return (f"The {place(f)}. The digit here is {cur}, with {left} and {right}.",
                note or f"As you count up, this digit goes round every {f * 10} numbers, and each time it's a 1 for {run}.",
                KEY if note else STEP * 1.2)
    full = f"{high or 'No'} round{'s' if high != 1 else ''} finished"
    if k == 'case':
        if cur == 0:
            cap = f"{full}. The digit is 0, so the last round hasn't got to its 1s yet."
            sub = "Nothing extra to count."
        elif cur == 1 and f > 1:
            cap = f"{full}. The digit is 1, so the last round is still in the middle of its 1s."
            sub = f"From {n - low} to {n} is {low + 1} numbers. That's {low}, plus 1 for {n - low} itself."
        else:
            cap = f"{full}. The digit is {cur}, so the last round has done its 1s as well."
            sub = "That's one more full run."
        return cap, note or sub, KEY if note or (own and cur == 1 and f > 1) else STEP * 1.2
    if cur == 0:
        sum_ = f"{high} times {f}"
    elif cur == 1:
        sum_ = f"{high} times {f}, plus {low}, plus 1" if high else f"{low} plus 1"
    else:
        sum_ = f"{high} plus 1 is {high + 1}, times {f}" if high else f"One run of {f}"
    return f"{sum_}: add {e['added']}. The count is now {e['count']}.", note or '', KEY if note else STEP


def build(n, subtitle, notes=None):
    sc = Scene('#233 Number of Digit One: one place at a time', subtitle)
    legend = [(ACTIVE, 'this place'), (style('region1')[1], 'high: to its left'), (style('region2')[1], 'low: to its right'),
              (style('good')[1], 'has a 1 here')]
    digits = str(n)
    done = {}
    for e in trace(n):
        k, f = e['kind'], e['f']
        idle = k in ('start', 'end')
        at = len(digits) - len(str(f))
        ds = {} if idle else {(0, j): 'region1' if j < at else 'active' if j == at else 'region2' for j in range(len(digits))}
        labels = [f'{10 ** (len(digits) - 1 - j)}s' for j in range(len(digits))]
        vals = [['', '', '']] if idle else [[e['high'], e['cur'], e['low']]]
        vs = {} if idle else {(0, 0): 'region1', (0, 1): 'active', (0, 2): 'region2'}
        if k == 'add':
            done[f] = e['added']
        tally = [[done.get(10 ** j, '') for j in range(len(digits))[::-1]] + [e['count']]]
        ts = {(0, len(digits)): 'good' if k == 'end' else 'active' if k == 'add' else None}
        if k == 'add':
            ts[(0, at)] = 'active'
        ts = {a: b for a, b in ts.items() if b}
        chips = []
        if not idle:
            full, last = rounds(e, n)
            show = [(span(*r), 'good') for r in full]
            if len(show) > 4:
                show = show[:2] + [('...', 'muted')] + show[-1:]
            chips = show
            if k != 'split':
                chips = show + [(f'{span(*last)}: past the end', 'bad') if e['cur'] == 0 else
                                (span(*last) + (', cut short' if e['cur'] == 1 and last[1] - last[0] + 1 < f else ''), 'good')]
        views = [Row(DPTableView([list(digits)], row_labels=['n'], col_labels=labels, styles=ds, max_cell=54, gap=8, font=24),
                     DPTableView(vals, col_labels=['high', 'cur', 'low'], styles=vs, max_cell=54, gap=8, font=20), split=0.58)]
        if n <= 14:
            hit = {x for x in range(n + 1) if k == 'end' and '1' in str(x) or k in ('case', 'add') and x // f % 10 == 1}
            views.append(ArrayView(list(range(n + 1)), styles={x: 'good' for x in hit}, indices=False))
        else:
            views.append(Column(TextView(['numbers with a 1 in this place'], size=15), ChipsView(chips, empty='(no place yet)' if k == 'start' else '(none finished)' if k != 'end' else '(all done)', size=16), gap=8))
        views.append(DPTableView(tally, row_labels=['1s found'], col_labels=labels + ['count'], styles=ts, max_cell=54, gap=8, font=18))
        cap, sub, hold = words(e, n, notes)
        sc.frame([Column(*views)], cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for n, want in SAMPLES:                                    # both first attempts pass both samples
        assert no_zero_case(n) == next_digit_only(n) == trace(n)[-1]['count'] == want
    assert trace(HARD_ZERO)[-1]['count'] == 1915 and no_zero_case(HARD_ZERO) == 2016
    assert trace(HARD_REST)[-1]['count'] == 2261 and next_digit_only(HARD_REST) == 2236
    return [
        (build(HARD_ZERO, f'Hard example: n = {HARD_ZERO}, with a 0 in two places. Answer 1915.', NOTES_ZERO),
         "A 0 means the last round hasn't reached its 1s. Treat it like any other digit and both samples pass, but here you'd count 101 "
         "too many and get 2016. The answer is 1915."),
        (build(HARD_REST, f'Hard example: n = {HARD_REST}, with two digits after the 1. Answer 2261.', NOTES_REST),
         "The round that gets cut short has 28 numbers in it, 4100 to 4127. Look only at the next digit and both samples pass, but here "
         "you'd count 3 of them and get 2236. The answer is 2261."),
    ]


def main():
    args = cli()
    sc = build(SAMPLE, f'n = {SAMPLE}: count every 1 written from 0 to {SAMPLE}')
    finish(sc, 233, "Watch the tens: 10, 11, 12 and 13 make four, one more than the 3 at the end of 13, because the 10 counts too.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
