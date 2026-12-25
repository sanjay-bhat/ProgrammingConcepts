#!/usr/bin/env python3
"""#1330 Reverse Subarray To Maximize Array Value: find the widest gap between two pairs of neighbors.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [2, 3, 1, 5, 4]                                           # LeetCode example 1
SAMPLES = [(MAIN, 10), ([2, 4, 9, 24, 2, 1, 10], 68)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind, index of the pair) or by the kind of step, and hold the frame.
# 1) Only looking at parts in the middle.
HARD_END = [5, 1, 3, 2, 12]
NOTES_END = {
    'start': "The 12 stands at the end, far away from everything else. It'd be nice to have it next to the 1.",
    ('back', 1): "Only one pair changes here, because there's nothing behind the 12. And it's the best change of all.",
    'gap': "The stretches from 1 to 3 and from 2 to 12 overlap. So a part in the middle can't gain anything here.",
    'done': "Forget the parts that touch the end, and you'd say that 17 can't be improved.",
}
# 2) Starting the highest lower end at 0.
HARD_NEGATIVE = [-10, -2, -11, -12, -9]
NOTES_NEGATIVE = {
    'start': "All numbers are below 0. So a highest lower end that starts at 0 would never be replaced.",
    ('ends', 0): "Minus 10 is the highest lower end so far. It's below 0, but it's a real one.",
    'done': "Start the highest lower end at 0, and you'd get a gap of 11 that doesn't exist, and return 43.",
}


def value_of(a):
    return sum(abs(x - y) for x, y in zip(a, a[1:]))


def turned(a, left, right):
    return a[:left] + a[left:right + 1][::-1] + a[right + 1:]


def by_trying(a):
    """The slow, certain answer: (value, left, right) of the best reversal, trying all of them."""
    n = len(a)
    return max((value_of(turned(a, x, y)), -(y - x), x, y) for x in range(n) for y in range(x, n))


def best_part(a):
    """The part to turn around: between the two pairs with the widest gap if that's the best one, or by trying."""
    best, _, x, y = by_trying(a)
    pairs = list(zip(a, a[1:]))
    p, q = sorted((min(range(len(pairs)), key=lambda t: max(pairs[t])), max(range(len(pairs)), key=lambda t: min(pairs[t]))))
    if value_of(turned(a, p + 1, q)) == best:
        x, y = p + 1, q
    return best, x, y


def first_attempt(a, ends=True, start_low=float('-inf')):
    """The one-pass solution with one of two mistakes: no parts at the ends, or a wrong starting value."""
    pairs = list(zip(a, a[1:]))
    gain = max([0, 2 * (max([start_low] + [min(p) for p in pairs]) - min(max(p) for p in pairs))])
    if ends:
        gain = max([gain] + [abs(a[0] - y) - abs(x - y) for x, y in pairs] + [abs(x - a[-1]) - abs(x - y) for x, y in pairs])
    return value_of(a) + gain


def trace(nums):
    events = []
    st = dict(value=0, gain=0, low=None, high=None)

    def rec(kind, i=0, **kw):
        events.append(dict(kind=kind, i=i, **{**st, **kw}))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxValueAfterReverse(self, nums: list[int]) -> int:
            n = len(nums)
            value = 0
            gain = 0
            highest_low = float('-inf')
            lowest_high = float('inf')
            rec('start')

            for i in range(n - 1):
                a, b = nums[i], nums[i + 1]
                distance = abs(a - b)
                value += distance
                st.update(value=value)                          # display only
                rec('pair', i)

                old = gain                                      # display only
                gain = max(gain, abs(nums[0] - b) - distance)
                st.update(gain=gain)                            # display only
                if i > 0:                                       # display only: the first number alone changes nothing
                    rec('front', i, change=abs(nums[0] - b) - distance, better=gain > old)
                old = gain                                      # display only
                gain = max(gain, abs(a - nums[-1]) - distance)
                st.update(gain=gain)                            # display only
                if i < n - 2:                                   # display only: nor does the last one
                    rec('back', i, change=abs(a - nums[-1]) - distance, better=gain > old)

                was = highest_low, lowest_high                  # display only
                highest_low = max(highest_low, min(a, b))
                lowest_high = min(lowest_high, max(a, b))
                st.update(low=highest_low, high=lowest_high)    # display only
                rec('ends', i, new_low=highest_low > was[0], new_high=lowest_high < was[1])

            old = gain                                          # display only
            gain = max(gain, 2 * (highest_low - lowest_high))
            st.update(gain=gain)                                # display only
            rec('gap', better=gain > old)
            try:                                                # so the step is tied to the return line
                return value + gain
            finally:
                rec('done')

    assert Solution().maxValueAfterReverse(nums) == by_trying(nums)[0]
    return events


def words(e, a, note):
    k, i = e['kind'], e['i']
    if k == 'start':
        return ("Turn around one part of the row, so that the jumps between neighbors get as long as possible.",
                note or "Each pair of neighbors is a stretch on the number line. Only the pairs at the borders of the part change.", KEY)
    if k == 'gap':
        g = e['low'] - e['high']
        if g > 0:
            return (f"One stretch ends at {e['high']}, and another one starts at {e['low']}. That's a gap of {g}.",
                    note or f"Turn around the part between these two pairs, and both new pairs cross the gap. That gains 2 times {g}.", KEY)
        return ("There's no gap between any two stretches.", note or "So a part in the middle gains nothing.", KEY)
    if k == 'done':
        best, x, y = best_part(a)
        what = f"Turn around {', '.join(map(str, a[x:y + 1]))}" if y > x else 'Leave the row as it is'
        return f"{what}, and the value grows from {e['value']} to {best}.", note or f"That's the {e['value']} from the start, plus the best gain of {e['gain']}.", END
    x, y = a[i], a[i + 1]
    if k == 'pair':
        return (f"{x} and {y} are {abs(x - y)} apart. The value so far is {e['value']}.",
                note or ("It's the sum of the lengths of all stretches." if i == 0 else ''), KEY if note else STEP)
    if k in ('front', 'back'):
        c = e['change']
        told = f'That gains {c}.' if c > 0 else 'That changes nothing.' if c == 0 else f'That loses {-c}.'
        cap = (f"Turn around everything up to {x}, and {a[0]} stands next to {y}. {told}" if k == 'front' else
               f"Turn around everything from {y} on, and {x} stands next to {a[-1]}. {told}")
        return cap, note or ("It's the best change so far." if e['better'] else ''), KEY if note else 1.9
    lo, hi = min(x, y), max(x, y)
    news = [t for t, new in ((f'{lo} is the highest lower end so far', e['new_low']), (f'{hi} is the lowest upper end so far', e['new_high'])) if new]
    return (f"This stretch goes from {lo} to {hi}. " + (f"{' and '.join(news)}." if news else "Neither end sets a record."),
            note, KEY if note else 1.7 if news else 1.1)


def build(a, subtitle, notes=None):
    n = len(a)
    sc = Scene('#1330 Reverse Subarray To Maximize Array Value', subtitle, side_width=260)
    legend = [(ACTIVE, 'this pair'), (style('region1')[1], 'lowest upper end'), (style('region3')[1], 'highest lower end')]
    for e in trace(a):
        k, i = e['kind'], e['i']
        note = (notes or {}).get((k, i) if k not in ('start', 'gap', 'done') else k, '')
        pairs = [(min(p), max(p)) for p in zip(a, a[1:])]
        over = k in ('gap', 'done')
        count = n - 1 if over else -1 if k == 'start' else i
        bars = []
        for t, (lo, hi) in enumerate(pairs):
            st = 'active' if t == count and not over else 'plain' if t < count else 'muted'
            if t < count or t == count and k == 'ends' or over:
                if hi == e['high'] and t == next(q for q in range(n - 1) if pairs[q][1] == e['high']):
                    st = 'region1'
                elif lo == e['low'] and t == next(q for q in range(n - 1) if pairs[q][0] == e['low']):
                    st = 'region3'
            bars.append((lo, hi, f'{a[t]}, {a[t + 1]}', st))
        looks = {} if over or k == 'start' else {i: 'active', i + 1: 'active'}
        view = [ArrayView(a, looks, indices=False, cell=44, title='now  '), IntervalView(bars, lo=min(a), hi=max(a))]
        if k in ('front', 'back'):
            left, right = (0, i) if k == 'front' else (i + 1, n - 1)
            seam = {i, i + 1}                                   # the pair that is new
            view.append(ArrayView(turned(a, left, right), {t: 'active' if t in seam else 'window' if left <= t <= right else 'plain' for t in range(n)},
                                  indices=False, cell=44, title='after'))
        if k == 'done':
            _, left, right = best_part(a)
            view.append(ArrayView(turned(a, left, right), {t: 'good' if left <= t <= right and right > left else 'plain' for t in range(n)},
                                  indices=False, cell=44, title='after'))
        rows = [('value', str(e['value'])), ('gain', str(e['gain']), *(['good'] if e.get('better') or k == 'done' else []))]
        if e['low'] is not None:
            rows += [('lowest_high', str(e['high']), 'region1'), ('highest_low', str(e['low']), 'region3')]
        cap, sub, hold = words(e, a, note)
        sc.frame(view, cap, sub, hold, side=MapView(rows, 'Kept in mind', headers=('', '')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for a, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert by_trying(a)[0] == first_attempt(a, ends=False) == first_attempt(a, start_low=0) == want
    assert by_trying(HARD_END)[0] == 26 and first_attempt(HARD_END, ends=False) == 17
    assert by_trying(HARD_NEGATIVE)[0] == 23 and first_attempt(HARD_NEGATIVE, start_low=0) == 43
    return [
        (build(HARD_END, 'Hard example: nums = [5,1,3,2,12]. The best part touches the end. Answer: 26.', NOTES_END),
         "Only look for the widest gap between two pairs, and forget the parts that touch the start or the end. That passes both of LeetCode's examples. "
         "Here there's no gap at all, so you'd return 17. But if you turn around the last three numbers, the 12 stands next to the 1, and you get 26."),
        (build(HARD_NEGATIVE, 'Hard example: nums = [-10,-2,-11,-12,-9]. Nothing but negative numbers. Answer: 23.', NOTES_NEGATIVE),
         "Start the highest lower end at 0, because it's a maximum. That passes both examples, where all numbers are positive. Here the 0 is higher than "
         "every number in the row, and it's never replaced. You'd return 43. The answer is 23."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = [2,3,1,5,4]')
    finish(sc, 1330, "Watch the two colored stretches at the end. There's a gap between them, and after the reversal, both new pairs have to cross it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
