#!/usr/bin/env python3
"""#360 Sort Transformed Array: in a valley the largest value is at an end, in a hill the smallest.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The curve is drawn from the real values.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([-4, -2, 2, 4], 1, 3, 5)                                 # LeetCode example 1
SAMPLES = [(MAIN, [3, 9, 15, 33]), (([-4, -2, 2, 4], -1, 3, 5), [-23, -5, 1, 7])]

# Hard examples (interactive page only). Both first attempts pass LeetCode's examples.
# Notes are keyed by (kind of step, number of the step), or by the kind alone, and hold the frame.
# 1) a = 0: "it's only a straight line, so the order stays the same".
HARD_LINE = ([-3, -1, 2, 5, 6], 0, -2, 1)
NOTES_LINE = {
    'start': "a is 0, so there's no curve at all. It's a straight line. And because b is negative, it goes down.",
    ('compare', 0): "There's no turning point here. But the largest value is still at one of the ends, and that's all we need.",
    ('put', 0): "a is not negative, so we fill from the back, as for a valley.",
    ('compare', 3): "It's the left end every time. That's how the order gets turned around.",
    'done': "If you think that a straight line keeps the order, you'd return 7, 3, -3, -9, -11.",
}
# 2) Starting at the turning point -b / 2a, rounded to a whole number.
HARD_ROUND = ([-2, 0, 1, 2, 3, 4], -2, 7, 4)
NOTES_ROUND = {
    'start': "The curve goes up and then down, because a is negative. It turns at 1.75, between two of our numbers.",
    ('compare', 0): "In a hill, the smallest value is at one of the ends. So this time, we want the smaller one.",
    ('put', 0): "a is negative, so the result is filled from the front.",
    ('compare', 1): "0 is smaller than 4. Which of them is closer to the turning point? We never have to ask.",
    ('compare', 4): "9 and 10, very close to the top. With the turning point rounded to 1, they'd end up in the wrong order.",
    'done': "Start at the rounded turning point, and you'd get 10 before 9.",
}


def by_sorting(nums, a, b, c):
    """The slow, certain answer."""
    return sorted(a * x * x + b * x + c for x in nums)


def line_keeps_order(nums, a, b, c):
    """First attempt 1: for a = 0, just return the values as they are."""
    values = [a * x * x + b * x + c for x in nums]
    return values if a == 0 else sorted(values)


def from_the_middle(nums, a, b, c):
    """First attempt 2: go outwards from the turning point, rounded down."""
    middle = -b // (2 * a)
    order = sorted(nums, key=lambda x: abs(x - middle), reverse=a < 0)
    return [a * x * x + b * x + c for x in order]


def trace(nums, a, b, c):
    events = []
    st = dict(left=0, right=len(nums) - 1, result=[None] * len(nums), step=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, **{**st, 'result': list(st['result'])}, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def sortTransformedArray(self, nums: list[int], a: int, b: int, c: int) -> list[int]:
            def f(x: int) -> int:
                return a * x * x + b * x + c

            n = len(nums)
            result = [0] * n
            left, right = 0, n - 1
            rec('start')

            for step in range(n):
                from_left, from_right = f(nums[left]), f(nums[right])
                st.update(left=left, right=right, step=step)     # display only
                rec('compare', l=from_left, r=from_right)
                if a >= 0:
                    result[n - 1 - step] = max(from_left, from_right)
                    used_left = from_left > from_right
                    place = n - 1 - step                         # display only
                else:
                    result[step] = min(from_left, from_right)
                    used_left = from_left < from_right
                    place = step                                 # display only
                st['result'][place] = result[place]              # display only
                used = left if used_left else right              # display only

                if used_left:
                    left += 1
                else:
                    right -= 1
                st.update(left=left, right=right)                # display only
                rec('put', place=place, used=used, value=result[place])
            try:                                                 # so the last step is tied to the return line
                return result
            finally:
                rec('done')

    assert Solution().sortTransformedArray(nums, a, b, c) == by_sorting(nums, a, b, c)
    return events


def words(e, nums, a, notes):
    kind, step = e['kind'], e['step']
    note = notes.get((kind, step)) or (notes.get(kind, '') if kind in ('start', 'done') else '')
    if kind == 'start':
        return ("Each number gets a new value. Drawn as a curve, the values are no longer in ascending order.", note or
                "a is positive, so the curve goes down and up again, like a valley. Its largest value can only be at one of the ends.", KEY)
    want = 'larger' if a >= 0 else 'smaller'
    if kind == 'compare':
        l, r = e['l'], e['r']
        if e['left'] == e['right']:
            return (f"Only one number is left. Its value is {l}.", note, STEP)
        x = max(l, r) if a >= 0 else min(l, r)
        side = 'left' if (l > r if a >= 0 else l < r) else 'right'
        return (f"Compare the two ends: {l} on the left, and {r} on the right. The {want} one is {x}, on the {side}.",
                note, KEY if note or step < 2 else STEP + .4)
    if kind == 'put':
        n, p = len(nums), e['place']
        where = 'the last free place' if a >= 0 else 'the first free place'
        rest = '' if step == n - 1 else f" What's left is still a {'valley' if a > 0 else 'hill' if a < 0 else 'straight line'}, only shorter."
        return (f"{e['value']} goes to {where}, and that end moves inwards.", note or (rest.strip() if step == 0 else ''), KEY if note or step == 0 else STEP)
    return (f"All places are filled: {', '.join(map(str, e['result']))}.", note or "One pass, and no sorting. The bottom of the valley came last, and we never had to look for it.", END)


def build(case, subtitle, notes=None):
    nums, a, b, c = case
    sc = Scene('#360 Sort Transformed Array: compare the ends', subtitle, side_width=210)
    value = [a * x * x + b * x + c for x in nums]
    lo, hi = min(value), max(value)
    spot = {str(i): (.04 + .92 * (x - nums[0]) / (nums[-1] - nums[0]), (hi - v) / (hi - lo)) for i, (x, v) in enumerate(zip(nums, value))}
    legend = [(ACTIVE, 'we compare these'), (style('good')[1], 'just written'), (style('muted')[1], 'used')]
    for e in trace(*case):
        kind, l, r = e['kind'], e['left'], e['right']
        looks = {str(i): 'window' if l <= i <= r else 'muted' for i in range(len(nums))}
        if kind == 'compare':
            looks[str(l)] = looks[str(r)] = 'active'
        if kind == 'put':
            looks[str(e['used'])] = 'good'
        if kind == 'done':
            looks = {k: 'good' for k in looks}
        done = {i: 'good' if kind == 'done' or (kind == 'put' and i == e['place']) else 'window' for i, x in enumerate(e['result']) if x is not None}
        rows = [(str(x), str(v), looks[str(i)]) for i, (x, v) in enumerate(zip(nums, value))]
        cap, sub, hold = words(e, nums, a, notes or {})
        sc.frame([GraphView(spot, [(str(i), str(i + 1)) for i in range(len(nums) - 1)], styles=looks, text={str(i): str(v) for i, v in enumerate(value)}, height=235),
                  ArrayView(['' if x is None else x for x in e['result']], {i: done.get(i, 'plain') for i in range(len(nums))}, title='result', cell=52)],
                 cap, sub, hold, legend=legend, side=MapView(rows, 'The list', headers=('number', 'value')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_sorting(*case) == line_keeps_order(*case) == from_the_middle(*case) == want
    assert by_sorting(*HARD_LINE) == [-11, -9, -3, 3, 7] and line_keeps_order(*HARD_LINE) == [7, 3, -3, -9, -11]
    assert by_sorting(*HARD_ROUND) == [-18, 0, 4, 7, 9, 10] and from_the_middle(*HARD_ROUND) == [-18, 0, 7, 4, 10, 9], from_the_middle(*HARD_ROUND)
    return [
        (build(HARD_LINE, 'Hard example: a = 0, b = -2, c = 1. A straight line that goes down.', NOTES_LINE),
         "Treat a = 0 as the easy case: no curve, so the order stays the same. LeetCode's examples have no a = 0, so you pass them. But with a negative b, the "
         "line goes down, and the values come out in exactly the wrong order. The right answer is -11, -9, -3, 3, 7."),
        (build(HARD_ROUND, 'Hard example: a = -2, b = 7, c = 4. A hill that turns between two numbers.', NOTES_ROUND),
         "Calculate the turning point with whole numbers, and work outwards from there. LeetCode's examples let that through. Here, the hill turns at 1.75. "
         "Rounded to 1, the order is wrong in two places. If you work inwards from the ends, you never need the turning point."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = -4, -2, 2, 4 with a = 1, b = 3, c = 5. The curve shows the new values.')
    finish(sc, 360, "Watch the two ends of the curve. In a valley, the largest value is always at one of them, so the result fills up from the back.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
