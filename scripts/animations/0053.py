#!/usr/bin/env python3
"""#53 Maximum Subarray: at each number, extend the run or start fresh.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [-2, 1, -3, 4, -1, 2, 1, -5, 4]                           # LeetCode example 1
SAMPLES = [(MAIN, 6), ([1], 1), ([5, 4, -1, 7, 8], 23)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind of step, index), or by the kind alone, and hold the frame.
# 1) Starting both numbers at 0.
HARD_NEGATIVE = [-5, -2, -7, -1, -6]
NOTES_NEGATIVE = {
    'start': "Every number here is negative. What should the answer be? You have to take at least one.",
    ('choose', 1): "Both options are below zero. We still have to take the larger one.",
    ('best', 3): "This is as good as it gets. A best that started at 0 would never have moved.",
    'done': "Start both numbers at 0, and you'd return 0. No run in this list adds up to that.",
}
# 2) Comparing the new number with the run, and not with the run plus the number.
HARD_COMPARE = [3, -2, 4, -1, 5, -12, 6]
NOTES_COMPARE = {
    'start': "Is it a good idea to start fresh whenever the new number beats the run so far?",
    ('choose', 2): "4 is larger than the run so far, which is 1. But 1 still helps: together they make 5.",
    ('choose', 4): "Same again. 5 beats the 4 we have, and yet adding them gives 9.",
    ('choose', 6): "Now the run is below zero, and only now does it hurt. This is the one real restart.",
    'done': "Start fresh whenever the number beats the run, and you'd return 6.",
}


def by_adding(nums):
    """The slow, certain answer: add up every run."""
    return max(sum(nums[a:b]) for a in range(len(nums)) for b in range(a + 1, len(nums) + 1))


def from_zero(nums):
    """First attempt 1: both numbers start at 0."""
    current = best = 0
    for num in nums:
        current = max(num, current + num)
        best = max(best, current)
    return best


def compare_with_run(nums):
    """First attempt 2: start fresh when the number is larger than the run so far."""
    current = best = nums[0]
    for num in nums[1:]:
        current = num if num > current else current + num
        best = max(best, current)
    return best


def trace(nums):
    events = []
    want = by_adding(nums)
    st = dict(i=0, ends=[nums[0]], start=0, best=(nums[0], 0, 0))

    def rec(kind, **kw):
        events.append(dict(kind=kind, i=st['i'], ends=list(st['ends']), start=st['start'], best=st['best'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxSubArray(self, nums):
            current_sum = nums[0]
            max_sum = nums[0]
            rec('start')
            for num in nums[1:]:
                st['i'] += 1                                     # display only
                before = current_sum                             # display only
                if before < 0:                                   # display only
                    st['start'] = st['i']
                current_sum = max(num, current_sum + num)
                st['ends'].append(current_sum)                   # display only
                rec('choose', before=before, num=num, now=current_sum)
                better = current_sum > max_sum                   # display only
                if better:
                    st['best'] = (current_sum, st['start'], st['i'])
                max_sum = max(max_sum, current_sum)
                rec('best', now=current_sum, better=better)
            rec('done')
            return max_sum

    assert Solution().maxSubArray(nums) == want
    return events


def words(e, nums, note, first_drop):
    k, i, (best, a, b) = e['kind'], e['i'], e['best']
    if k == 'start':
        return (f"Two numbers, and both start at {nums[0]}: the best run that ends here, and the best one so far.",
                note or "They don't start at 0, because a run needs at least one number.", KEY)
    if k == 'done':
        run = 'just the number at index %d' % a if a == b else f'the numbers from index {a} to {b}'
        return f"The largest sum is {best}. It's {run}.", note or "One walk through the list, and two numbers to remember.", END
    if k == 'choose':
        num, old, now = e['num'], e['before'], e['now']
        if old < 0:
            return (f"The run so far is {old}. That would only pull {num} down, so start fresh here.",
                    note or f"Alone it's {num}. With the old run, it would be {old + num}.", KEY if note or i <= 3 else STEP)
        return (f"The run so far is {old}. That isn't negative, so keep it: {old} plus {num} is {now}.",
                note or (f"Starting fresh would only give {num}." if num > 0 else "The run gets smaller, but it's still the best one that ends here."), KEY if note else STEP)
    if e['better']:
        return f"{e['now']} is the best so far.", note, KEY if note else STEP
    if first_drop and i == first_drop:
        return (f"The run is down to {e['now']}, but the best stays at {best}.", "That's why there are two numbers. The best run may already be over.", KEY)
    return f"{e['now']} doesn't beat {best}. The best stays as it is.", note, KEY if note else 1.0


def build(nums, subtitle, notes=None):
    sc = Scene('#53 Maximum Subarray: extend the run, or start fresh', subtitle, side_width=270)
    notes = notes or {}
    events = trace(nums)
    legend = [(ACTIVE, 'this number'), (style('window')[1], 'the run that ends here'), (style('good')[1], 'best run')]
    top = max(e['best'][0] for e in events)
    peak = next(e['i'] for e in events if e['best'][0] == top)
    first_drop = peak + 1 if top > 0 and peak + 1 < len(nums) else None
    for e in events:
        k, i, (best, a, b) = e['kind'], e['i'], e['best']
        note = notes.get((k, i), notes.get(k, ''))
        cells = {x: 'window' for x in range(e['start'], i + 1)}
        cells[i] = 'active'
        window = (e['start'], i)
        if k == 'done' or k == 'best' and (e['better'] or i == first_drop):
            cells = {x: 'good' for x in range(a, b + 1)}
            window = (a, b)
        ends = e['ends'] + [None] * (len(nums) - len(e['ends']))
        tint = {i: 'active'} if k == 'choose' else {b: 'good'} if k != 'start' else {0: 'active'}
        if k in ('start', 'done'):
            rows = []
        if k == 'choose':
            keep = e['before'] >= 0
            sign = f"{e['num']}" if e['num'] >= 0 else f"({e['num']})"
            rows = [('extend', f"{e['before']} + {sign} = {e['before'] + e['num']}", *(['good'] if keep else [])),
                    ('start fresh', f"{e['num']}", *([] if keep else ['good']))]
        cap, sub, hold = words(e, nums, note, first_drop)
        sc.frame([ArrayView(nums, cells, {'here': i} if k != 'done' else {}, window=window, title='nums'),
                  ArrayView(ends, tint, title='sum ', indices=False)], cap, sub, hold,
                 side=MapView(rows, 'The two options', headers=('option', 'sum'), empty='(nothing to choose)'), legend=legend,
                 counters={'best': best})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_adding(nums) == from_zero(nums) == compare_with_run(nums) == want
    assert by_adding(HARD_NEGATIVE) == -1 and from_zero(HARD_NEGATIVE) == 0
    assert by_adding(HARD_COMPARE) == 9 and compare_with_run(HARD_COMPARE) == 6
    return [
        (build(HARD_NEGATIVE, 'Hard example: nums = [-5,-2,-7,-1,-6]. Nothing but negative numbers. Answer: -1.', NOTES_NEGATIVE),
         "Start both numbers at 0, as you'd start any sum. That passes all of LeetCode's examples. Here you'd return 0, and there's no run that adds up "
         "to 0. You have to take at least one number, so the answer is -1. That's why both start at the first number."),
        (build(HARD_COMPARE, 'Hard example: nums = [3,-2,4,-1,5,-12,6]. A small run still helps. Answer: 9.', NOTES_COMPARE),
         "Start fresh whenever the new number is larger than the run so far. That sounds right, and it passes all of LeetCode's examples. But a small "
         "positive run still adds something. Here you'd throw it away twice and return 6. The run only hurts when it's below zero, so the answer is 9."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = [-2,1,-3,4,-1,2,1,-5,4]')
    finish(sc, 53, "Watch what happens at 4: the run so far is below zero, so it's thrown away, and the winning run starts right there.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
