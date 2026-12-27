#!/usr/bin/env python3
"""#324 Wiggle Sort II: count the values, then deal them out from large to small, peaks first.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The walk of the pointer over empty counters isn't a step of its own.
"""
import itertools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 5, 1, 1, 6, 4]                              # LeetCode example 1
SAMPLES = [[1, 5, 1, 1, 6, 4], [1, 3, 2, 2, 3, 1]]
# Notes are keyed by (kind of step, position) or by the kind, and hold the frame.
NOTES_MAIN = {
    'counted': "The table knows everything now. So we may overwrite the list.",
    ('round', 1): "The largest numbers belong on the peaks: positions 1, 3 and 5.",
    ('round', 0): "The numbers that are left are at most as large as every peak.",
    'done': "LeetCode accepts other orders, too, such as 1 4 1 5 1 6.",
}

# Hard examples (interactive page only). Both first attempts give a right order for both of LeetCode's examples.
# 1) Fill the peaks and the valleys from small to large.
HARD_TIES = [5, 7, 5, 2, 5, 3, 5, 9]
NOTES_TIES = {
    'counted': "There are four 5s, and only four peaks. Two of the 5s will be peaks, and two will be valleys.",
    ('place', 7): "The last peaks are 5s. They're as far to the right as possible.",
    ('place', 0): "The first valleys are 5s, too, as far to the left as possible. So they stay away from the other ones.",
    'done': "From small to large, it would be 2 5 3 5 5 7 5 9, with two 5s next to each other.",
}
# 2) Sort, then take one number from the middle and one from the end, with the middle at n // 2 - 1.
HARD_ODD = [3, 8, 1, 6, 2, 7, 4]
NOTES_ODD = {
    'counted': "Seven numbers: the line starts and ends with a valley. So there are three peaks, but four valleys.",
    ('place', 0): "The 4 is the middle number. It's a valley, and it's easily forgotten.",
    'done': "With the middle one position too low, you'd get 3 8 2 7 1 6 8. The 8 is there twice, and the 4 is gone.",
}


def wiggles(a):
    return all(a[i] < a[i + 1] if i % 2 == 0 else a[i] > a[i + 1] for i in range(len(a) - 1))


def every_answer(nums):
    """The slow, certain way: all orders that go up and down."""
    return {p for p in itertools.permutations(nums) if wiggles(p)}


def small_to_large(nums):
    """First attempt 1: the smaller half are the valleys, the larger half the peaks, both from small to large."""
    s, out = sorted(nums), list(nums)
    half = (len(s) + 1) // 2
    out[0::2], out[1::2] = s[:half], s[half:]
    return out


def middle_too_low(nums):
    """First attempt 2: walk down from the middle and from the end, and start the middle at n // 2 - 1."""
    s, n = sorted(nums), len(nums)
    low, high, out = n // 2 - 1, n - 1, []
    for i in range(n):
        if i % 2 == 0:
            out.append(s[low])                         # goes below 0 when n is odd, and Python reads from the end again
            low -= 1
        else:
            out.append(s[high])
            high -= 1
    return out


def trace(nums):
    events, filled = [], []

    def rec(kind, count, **kw):
        events.append(dict(kind=kind, nums=list(nums), filled=list(filled), count={v: c for v, c in enumerate(count) if c}, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def wiggleSort(self, nums: list[int]) -> None:
            count = [0] * 5001
            for at, number in enumerate(nums):
                count[number] += 1
                rec('count', count, i=at, value=number)
            rec('counted', count, i=None, value=None)

            value = 5000
            for start in (1, 0):
                rec('round', count, i=start, value=None)
                for i in range(start, len(nums), 2):
                    while count[value] == 0:
                        value -= 1
                    nums[i] = value
                    count[value] -= 1
                    filled.append(i)                                      # display only
                    rec('place', count, i=i, value=value)
            rec('done', count, i=None, value=None)

    want = every_answer(nums)
    Solution().wiggleSort(nums)
    assert tuple(nums) in want
    return events


def words(e, note):
    kind, i, v = e['kind'], e['i'], e['value']
    if kind == 'count':
        c = e['count'][v]
        return f"Count the {v}. " + (f"It's the first {v}." if c == 1 else f"That makes {c} of them."), note, QUICK + .3
    if kind == 'counted':
        return "All numbers are counted.", note, KEY
    if kind == 'round':
        return ("First round: fill the peaks from left to right, from the largest number down." if i else "Second round: fill the valleys from left to right, and go on from there."), note, KEY if note else STEP + .4
    if kind == 'place':
        left = e['count'].get(v, 0)
        return f"The largest number left is {v}. Put it on position {i}, as a {'peak' if i % 2 else 'valley'}.", note or (f"There {'is' if left == 1 else 'are'} still {left} more of it." if left else ''), KEY if note else STEP
    return f"All numbers are placed: {' '.join(map(str, e['nums']))}. Each peak is higher than both of its neighbors.", note, END


def build(nums, subtitle, notes=None):
    sc = Scene('#324 Wiggle Sort II: from large to small, peaks first', subtitle, height=600, side_width=250)
    notes, nums = notes or {}, list(nums)
    n, low, high = len(nums), min(nums), max(nums)
    values = sorted(set(nums), reverse=True)
    legend = [(style('gold')[1], 'peak'), (style('window')[1], 'valley'), (ACTIVE, 'now'), (style('muted')[1], 'old number')]
    for e in trace(nums):
        kind, i, filled = e['kind'], e['i'], e['filled']
        look = {t: ('gold' if t % 2 else 'window') if t in filled else 'muted' if kind in ('round', 'place') else 'plain' for t in range(n)}
        if i is not None and kind in ('count', 'place'):
            look[i] = 'active'
        views = [ArrayView(e['nums'], look, title='nums', cell=52)]
        if kind != 'count':
            nodes = {str(t): (.04 + .92 * t / (n - 1), .86 - .76 * (e['nums'][t] - low) / (high - low)) if t in filled else (.04 + .92 * t / (n - 1), .98) for t in range(n)}
            styles = {str(t): look[t] if t in filled else 'muted' for t in range(n)}
            edges = [(str(t), str(t + 1)) for t in range(n - 1) if t in filled and t + 1 in filled]
            views.append(GraphView(nodes, edges, styles=styles, text={str(t): str(e['nums'][t]) if t in filled else '' for t in range(n)},
                                   edge_styles={x: 'good' for x in edges}, height=230))
        rows = [(str(v), f"{e['count'].get(v, 0)} left" if kind != 'count' else str(e['count'].get(v, 0)), 'active' if v == e['value'] else 'muted' if not e['count'].get(v) else None) for v in values]
        cap, sub, hold = words(e, notes.get((kind, i) if kind in ('round', 'place') else kind, ''))
        sc.frame(views, cap, sub, hold, legend=legend, side=MapView(rows, 'Table of values', ('value', 'how many')), counters={'placed': f'{len(filled)} of {n}'})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums in SAMPLES:                                         # both first attempts are right for LeetCode's examples
        assert tuple(small_to_large(nums)) in every_answer(nums) and tuple(middle_too_low(nums)) in every_answer(nums)
    assert small_to_large(HARD_TIES) == [2, 5, 3, 5, 5, 7, 5, 9] and not wiggles(small_to_large(HARD_TIES))
    assert middle_too_low(HARD_ODD) == [3, 8, 2, 7, 1, 6, 8]
    return [
        (build(HARD_TIES, 'Hard example: the middle number four times. nums = [5,7,5,2,5,3,5,9]. One right answer: [5,9,5,7,3,5,2,5].', NOTES_TIES),
         "Sort, put the smaller half into the valleys and the larger half on the peaks, both from small to large. That's right for both of LeetCode's examples. "
         "Here, two 5s end up next to each other: [2,5,3,5,5,7,5,9]."),
        (build(HARD_ODD, 'Hard example: an odd number of values. nums = [3,8,1,6,2,7,4]. One right answer: [4,8,3,7,2,6,1].', NOTES_ODD),
         "Sort, and take turns: one number from the middle down, one from the end down, with the middle at n // 2 - 1. That's right for both of LeetCode's examples, "
         "which have six numbers. With seven, the largest one is used twice: [3,8,2,7,1,6,8]."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'nums = [1,5,1,1,6,4]', NOTES_MAIN)
    finish(sc, 324, "Watch the order: all peaks are filled before the first valley. That's what keeps equal numbers apart.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
