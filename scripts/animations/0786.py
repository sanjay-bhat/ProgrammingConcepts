#!/usr/bin/env python3
"""#786 K-th Smallest Prime Fraction: guess a value, and count the fractions up to it.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from fractions import Fraction
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 2, 3, 5], 3)                                         # LeetCode example 1
SAMPLES = [(MAIN, [2, 5]), (([1, 7], 1), [1, 7])]
# Notes are keyed by (kind of step, number of the guess[, column]), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    'start': "In a column, the values grow from top to bottom. In a row, they get smaller from left to right.",
    ('column', 1, 3): "We didn't start again at the top. With a larger bottom, everything that counted before still counts.",
    ('many', 1): "So the third smallest must be below 0.5. We've ruled out half of the range without sorting anything.",
}

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# 1) Remembering the last fraction counted, and not the largest.
HARD_LAST = ([1, 3, 13, 31], 4)
NOTES_LAST = {
    ('column', 2, 3): "The lowest one here is 3/31, about 0.10. But 3/13 from the column before is larger, so we keep that.",
    'done': "If you always take over the last column's fraction, you'd return [3,31].",
}
# 2) Stopping when the range is shorter than 0.001.
HARD_CLOSE = ([1, 79, 83, 151], 2)
NOTES_CLOSE = {
    'start': "Look at 1/79 and 1/83. They're only 0.0006 apart.",
    ('many', 10): "The range is shorter than 0.001 now. If you stop here, the largest one counted is 1/79, but that's number 3.",
    'done': "Only the count tells us when we're done. With a stop at 0.001, you'd return [1,79].",
}


def by_sorting(arr, k):
    """The slow, certain answer: make all the fractions, exactly, and sort them."""
    best = sorted(Fraction(a, b) for j, b in enumerate(arr) for a in arr[:j])[k - 1]
    return [best.numerator, best.denominator]


def first_attempt(arr, k, last=False, stop=0.0):
    """The same search, but it takes the last fraction it counts (last), or stops at a short range (stop)."""
    low, high = 0.0, 1.0
    while True:
        guess = (low + high) / 2
        count, top, bottom, i = 0, 0, 1, 0
        for j in range(1, len(arr)):
            while arr[i] <= guess * arr[j]:
                i += 1
            count += i
            if i > 0 and (last or arr[i - 1] * bottom > top * arr[j]):
                top, bottom = arr[i - 1], arr[j]
        if count == k:
            return [top, bottom]
        if count < k:
            low = guess
        else:
            high = guess
        if high - low < stop:
            return [top, bottom]


def trace(arr, k):
    events = []
    st = dict(low=0.0, high=1.0, guess=None, r=0, count=0, best=None, ends={})   # ends: per column, how many tops count

    def rec(kind, **kw):
        events.append({**st, 'ends': dict(st['ends']), 'kind': kind, **kw})

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def kthSmallestPrimeFraction(self, arr: list[int], k: int) -> list[int]:
            low, high = 0.0, 1.0
            rec('start')

            while True:
                guess = (low + high) / 2
                st.update(guess=guess, r=st['r'] + 1, count=0, best=None, ends={})   # display only
                rec('guess')
                count = 0
                top, bottom = 0, 1
                i = 0
                for j in range(1, len(arr)):
                    while arr[i] <= guess * arr[j]:
                        i += 1
                    count += i
                    st['ends'][j] = i                            # display only
                    st['count'] = count                          # display only
                    st['best'] = (arr[i - 1], arr[j]) if i and arr[i - 1] * bottom > top * arr[j] else st['best']  # display only
                    rec('column', j=j, i=i)
                    if i > 0 and arr[i - 1] * bottom > top * arr[j]:
                        top, bottom = arr[i - 1], arr[j]

                if count == k:
                    try:                                         # so the last step is tied to the return line
                        return [top, bottom]
                    finally:
                        rec('done')
                if count < k:
                    low = guess
                    st['low'] = low                              # display only
                    rec('few')
                else:
                    high = guess
                    st['high'] = high                            # display only
                    rec('many')

    assert Solution().kthSmallestPrimeFraction(list(arr), k) == by_sorting(arr, k)
    return events


def short(x, digits):
    return f'{x:.{digits}f}'.rstrip('0').rstrip('.') or '0'


def words(e, arr, k, digits, note):
    kind, r = e['kind'], e['r']
    if kind == 'start':
        return f"Each row is a top, and each column is a bottom. We're looking for fraction number {k} by size.", note, KEY
    g = short(e['guess'], digits)
    if kind == 'guess':
        return f"Guess number {r} is {g}, the middle of the range. How many fractions are at most that large?", note, KEY if note or r == 1 else STEP + .3
    if kind == 'column':
        i, bottom = e['i'], arr[e['j']]
        if i == 0:
            return f"Bottom {bottom}: even 1/{bottom} is larger than {g}. Nothing counts here.", note, KEY if note else STEP
        size = f"{arr[i - 1]}/{bottom}"
        return (f"Bottom {bottom}: {'only ' + size + ' counts' if i == 1 else f'{i} fractions count, down to ' + size}. That makes {e['count']} so far.",
                note, KEY if note else STEP)
    n = e['count']
    if kind == 'few':
        return f"We've counted {n}, and we need {k}. That's too few, so we look above {g}.", note, KEY if note or r == 1 else STEP + .3
    if kind == 'many':
        return f"We've counted {n}, and we need {k}. That's too many, so we look below {g}.", note, KEY if note or r == 1 else STEP + .3
    a, b = e['best']
    return f"We've counted exactly {k}. The largest of them is {a}/{b}, so that's the answer.", note or "Exactly k fractions are up to here, so the largest of them is number k.", END


def build(case, subtitle, notes=None, digits=4):
    arr, k = case
    n = len(arr)
    sc = Scene('#786 K-th Smallest Prime Fraction: guess and count', subtitle, height=600)
    notes = notes or {}
    legend = [(ACTIVE, 'this column'), (style('window')[1], 'at most the guess'), (style('good')[1], 'largest one counted')]
    shown = 2 if digits == 4 else 4
    values = [[f'{arr[i] / arr[j]:.{shown}f}' if i < j else None for j in range(1, n)] for i in range(n - 1)]
    for e in trace(arr, k):
        kind = e['kind']
        note = notes.get(kind) or notes.get((kind, e['r'], e.get('j'))) or notes.get((kind, e['r']), '')
        styles, rings = {}, []
        for j in range(1, n):
            for i in range(j):
                styles[i, j - 1] = 'plain'
                if i < e['ends'].get(j, 0):
                    styles[i, j - 1] = 'good' if (arr[i], arr[j]) == e['best'] else 'window'
        for j in range(1, n):
            for i in range(j, n - 1):
                styles[i, j - 1] = 'muted'
        if kind == 'column':
            rings = [((min(e['i'], e['j'] - 1), e['j'] - 1), ACTIVE)] if e['i'] < e['j'] else [((e['i'] - 1, e['j'] - 1), ACTIVE)]
        lo, hi = e['low'], e['high']
        table = DPTableView(values, row_labels=[str(x) for x in arr[:-1]], col_labels=[f'/{x}' for x in arr[1:]], styles=styles, rings=rings,
                            max_cell=66, font=17, gap=8)
        text = f'Still possible: between {short(lo, digits)} and {short(hi, digits)}'
        bar = IntervalView([(lo, hi, '', 'window')], lo=0, hi=1, title=text, marker=e['guess'] if kind in ('guess', 'column', 'done') else None)
        cap, sub, hold = words(e, arr, k, digits, note)
        sc.frame([table, bar], cap, sub, hold, legend=legend,
                 counters={'k': k, 'guess': short(e['guess'], digits) if e['guess'] else '-', 'count': e['count']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_sorting(*case) == first_attempt(*case, last=True) == first_attempt(*case, stop=0.001) == want
    assert by_sorting(*HARD_LAST) == [3, 13] and first_attempt(*HARD_LAST, last=True) == [3, 31]
    assert by_sorting(*HARD_CLOSE) == [1, 83] and first_attempt(*HARD_CLOSE, stop=0.001) == [1, 79]
    return [
        (build(HARD_LAST, 'Hard example: arr = [1,3,13,31], k = 4. The largest one is in the middle column. Answer: [3,13].', NOTES_LAST),
         "Remember the last fraction you've counted, and take it for the largest. That passes both of LeetCode's examples. Here, the largest one is a column "
         "earlier. You'd return [3,31]. The right answer is [3,13]."),
        (build(HARD_CLOSE, 'Hard example: arr = [1,79,83,151], k = 2. Two fractions are nearly equal. Answer: [1,83].', NOTES_CLOSE, digits=5),
         "Stop as soon as the range is shorter than 0.001, because that should be exact enough. That passes both examples, too. Here, two fractions are only 0.0006 "
         "apart. You'd return [1,79]. The right answer is [1,83]."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: arr = [1,2,3,5], k = 3', NOTES_MAIN)
    finish(sc, 786, "Watch the count after each guess: too many means lower, too few means higher, and exactly k means we've got it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
