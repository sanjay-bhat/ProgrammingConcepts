#!/usr/bin/env python3
"""#1498 Number of Subsequences That Satisfy the Given Sum Condition: fix the smallest, the rest is in or out.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import bisect
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([2, 3, 3, 4, 6, 7], 12)                                  # LeetCode example 3
SAMPLES = [(([3, 5, 6, 7], 9), 4), (([3, 3, 6, 8], 10), 6), (MAIN, 61)]
NOTES_MAIN = {
    ('count', 0): "Five numbers, and each can be in or out. That's 2 times 2 times 2 times 2 times 2, without building a single pick.",
    ('count', 2): "The other 3 isn't free any more. All the picks with both of them were counted in the last step.",
    ('count', 4): "No number is free, but the 6 alone is a pick, too.",
}

# Hard example (interactive page only). The first attempt passes all three of LeetCode's examples.
# Notes are keyed by (kind, lo) or by 'start' / 'sorted' / 'done', and hold the frame.
# The same code without the sorting, because "a subsequence keeps its order".
HARD = ([5, 2, 4, 1, 7], 7)
NOTES = {
    'start': "LeetCode's examples are all sorted already. This list isn't.",
    'sorted': "The picks stay the same. If you choose the same numbers, they have the same smallest and the same largest one.",
    ('hi', 0): "In the old order, the 5, the 2 and the 4 stand in front of the 1. We only look behind it, so we'd miss all three.",
    ('hi', 3): "The search ends in front of the 5. So the 5 is too large, even on its own.",
    'done': "Without the sorting, the same code returns 7.",
}


def by_building(nums, target):
    """The slow, certain answer: build every pick."""
    n = len(nums)
    picks = ([nums[i] for i in range(n) if mask >> i & 1] for mask in range(1, 1 << n))
    return sum(min(p) + max(p) <= target for p in picks)


def without_sorting(nums, target):
    """The first attempt: the same code, but the list stays as it is."""
    result = 0
    for lo in range(len(nums)):
        hi = bisect.bisect_right(nums, target - nums[lo]) - 1
        if hi >= lo:
            result += 2 ** (hi - lo)
    return result


def trace(nums, target):
    events = []
    want = by_building(nums, target)
    st = dict(pow2=[])

    def rec(kind, nums, **kw):
        events.append(dict(kind=kind, nums=list(nums), pow2=list(st['pow2']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numSubseq(self, nums: list[int], target: int) -> int:
            rec('start', nums, total=0)
            nums.sort()
            rec('sorted', nums, total=0)
            n, mod = len(nums), 10**9 + 7
            pow2 = [1] * n
            for i in range(1, n):
                pow2[i] = pow2[i-1] * 2 % mod
            st['pow2'] = pow2                                   # display only
            rec('powers', nums, total=0)
            result = 0
            for lo in range(n):
                hi = bisect.bisect_right(nums, target - nums[lo]) - 1
                rec('hi', nums, lo=lo, hi=hi, total=result)
                if hi >= lo:
                    result = (result + pow2[hi - lo]) % mod
                    rec('count', nums, lo=lo, hi=hi, total=result)
            try:                                                # so the step is tied to the return line
                return result
            finally:
                rec('done', nums, total=result)

    assert Solution().numSubseq(list(nums), target) == want
    return events


COUNT = ['No', 'One', 'Two', 'Three', 'Four', 'Five', 'Six']


def words(e, before, target, note):
    k, a = e['kind'], e['nums']
    if k == 'start':
        return (f"Pick any numbers. The smallest one plus the largest one may be at most {target}. How many picks are there?",
                note or "Trying them all would take far too long for a long list. So we count whole groups at once.", KEY)
    if k == 'sorted':
        if a == before:
            return "Sort the list. This one is sorted already.", note or "Now everything behind a number is at least as large as that number.", 2.2
        return "Sort the list. Now everything behind a number is at least as large as that number.", note, KEY
    if k == 'powers':
        return "Each number that's free doubles the count. So write down the powers of 2, once.", note, 2.0
    if k == 'done':
        return f"That's all. There are {e['total']} picks that count.", note or "Each number was the smallest one once, so no pick was counted twice.", END
    lo, hi = e['lo'], e['hi']
    v, room = a[lo], target - a[lo]
    twin = 'the second ' if lo and a[lo - 1] == v else 'the first ' if a.count(v) > 1 else ''
    if k == 'hi':
        head = f"Let {twin or ''}{v} be the smallest number. The others may be at most {target} minus {v}, so {room}."
        if hi < lo:
            return head, note or f"But {v} itself is larger than {room}. So it doesn't work, not even on its own.", KEY
        return head, note or (f"That's all of them, up to the {a[hi]}." if hi == len(a) - 1 and lo == 0 else ''), KEY if note else 1.9
    free = hi - lo
    ways = 2 ** free
    return (f"{COUNT[free]} number{' is' if free == 1 else 's are'} free, so that's {ways} pick{'s' if ways > 1 else ''}. Now we have {e['total']}.",
            note, KEY if note else 1.8)


def build(case, subtitle, notes=None):
    nums, target = case
    sc = Scene('#1498 Subsequences That Satisfy the Given Sum Condition', subtitle, side_width=270)
    legend = [(style('gold')[1], 'the smallest, always in'), (style('good')[1], 'free: in or out'), (style('muted')[1], 'not in this group')]
    for e in trace(nums, target):
        k, a, n = e['kind'], e['nums'], len(nums)
        lo, hi = e.get('lo'), e.get('hi')
        cells, power, rows, ptr = {}, {}, [], {}
        if lo is not None:
            cells = {i: 'muted' for i in range(n)}
            cells.update({i: 'good' for i in range(lo + 1, hi + 1)})
            cells[lo] = 'gold' if hi >= lo else 'bad'
            ptr = {'lo': lo, 'hi': hi if hi >= 0 else None}
            rows = [('smallest', a[lo], 'gold' if hi >= lo else 'bad'), ('others up to', target - a[lo])]
            rows.append(('free', hi - lo if hi >= lo else 'none'))
            if k == 'count':
                power = {hi - lo: 'active'}
                rows.append(('picks', 2 ** (hi - lo), 'active'))
        if k == 'done':
            cells = {i: 'plain' for i in range(n)}
        rows.append(('total', e['total'], *(['good'] if k in ('count', 'done') else [])))
        note = (notes or {}).get(k if lo is None else (k, lo), '')
        cap, sub, hold = words(e, nums, target, note)
        main = [ArrayView(a, cells, pointers=ptr, title='numbers', cell=66)]
        if e['pow2']:
            main.append(ArrayView(e['pow2'], power, title='powers', cell=66))
        sc.frame(main, cap, sub, hold, side=MapView(rows, f'Target {target}', headers=('', '')), legend=legend)
    return sc


def hard():
    """A harder input for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # the first attempt passes LeetCode's examples
        assert by_building(*case) == without_sorting(*case) == want
    assert by_building(*HARD) == 12 and without_sorting(*HARD) == 7
    return (build(HARD, 'Hard example: nums = [5,2,4,1,7], target = 7. Answer: 12.', NOTES),
            "A subsequence keeps the order of the list. So it's easy to think that you mustn't sort, or to forget that you have to. The same code without "
            "the sorting passes all three of LeetCode's examples, because their lists are sorted already. This one isn't. You'd get 7, and the answer is 12.")


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 3: nums = [2,3,3,4,6,7], target = 12', NOTES_MAIN)
    finish(sc, 1498, "Watch the first number: with the 2 as the smallest one, five numbers are free, and 32 picks are counted in a single step.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
