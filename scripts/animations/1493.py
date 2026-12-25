#!/usr/bin/env python3
"""#1493 Longest Subarray of 1's After Deleting One Element: a window that forgives one zero.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [0, 1, 1, 1, 0, 1, 1, 0, 1]                               # LeetCode example 2
NOTES_MAIN = {('best', 6): "Delete the zero in the middle, and three ones and two ones become a single group."}
SAMPLES = [([1, 1, 0, 1], 3), (MAIN, 5), ([1, 1, 1], 2)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind, right) or by 'start' / 'done', and hold the frame.
# 1) Add up neighbouring groups of 1s, without looking at the gap between them.
HARD_GAP = [1, 1, 0, 0, 1, 1, 1]
NOTES_GAP = {
    'start': "Two groups of ones: two and three. Can a single deletion join them?",
    ('zero', 3): "The zeros stand side by side. If you delete one of them, the other one still separates the two groups.",
    ('best', 6): "The group on the left never comes back. Between the two groups there's one zero too many.",
    'done': "Add up the two groups, and you'd return 5. You'd have to delete two zeros for that.",
}
# 2) "Only one group of 1s, so one of them has to go."
HARD_SPARE = [0, 0, 1, 1, 1, 1, 0]
NOTES_SPARE = {
    'start': "There's only one group of ones. Does it have to lose one of them?",
    ('best', 5): "The deleted element can be the zero at the edge of the window. So all four ones stay.",
    'done': "Always take one off a single group, and you'd return 3. That's only right if there's no zero anywhere.",
}


def by_deleting(nums):
    """The slow, certain answer: delete each element and look for the longest group of 1s."""
    return max(max(len(g) for g in ''.join(map(str, nums[:i] + nums[i + 1:])).split('0')) for i in range(len(nums)))


def join_groups(nums):
    """First attempt 1: the largest sum of two neighbouring groups, whatever is between them."""
    if 0 not in nums:
        return len(nums) - 1
    groups = [len(g) for g in ''.join(map(str, nums)).split('0') if g]
    return max([0] + groups + [a + b for a, b in zip(groups, groups[1:])])


def single_group(nums):
    """First attempt 2: the gaps are right, but a single group always loses a 1."""
    groups = [len(g) for g in ''.join(map(str, nums)).split('0')]
    if len([g for g in groups if g]) == 1:
        return max(groups) - 1
    return max([0] + [a + b for a, b in zip(groups, groups[1:])])


def trace(nums):
    events = []

    def rec(kind, left, right, zeros, best, **kw):
        events.append(dict(kind=kind, left=left, right=right, zeros=zeros, best=best, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def longestSubarray(self, nums: list[int]) -> int:
            left = zeros = best = 0
            rec('start', 0, -1, 0, 0)
            for right, v in enumerate(nums):
                if v == 0:
                    zeros += 1
                    rec('zero', left, right, zeros, best)
                while zeros > 1:
                    if nums[left] == 0:
                        zeros -= 1
                    left += 1
                    rec('drop', left, right, zeros, best)
                old = best                                      # display only
                best = max(best, right - left)
                rec('best', left, right, zeros, best, old=old)
            try:                                                # so the step is tied to the return line
                return best
            finally:
                rec('done', left, right, zeros, best)

    assert Solution().longestSubarray(nums) == by_deleting(nums)
    return events


def words(e, nums, note):
    k, a, b, z, best = e['kind'], e['left'], e['right'], e['zeros'], e['best']
    if k == 'start':
        return ("We look for the longest piece with at most one zero in it. That zero is the one we delete.",
                note or "One element always gets deleted, so a piece gives one less than its length.", KEY)
    if k == 'zero':
        if z == 1:
            return "A zero comes in. It's the only one in the window, so it may stay.", note or "It's the one that we'd delete.", KEY if note else 1.8
        return "A second zero comes in. We can only delete one, so the left edge has to move.", note, KEY
    if k == 'drop':
        gone = nums[a - 1]
        if gone == 0:
            return "The old zero drops out. Now there's only one left, and the window is fine again.", note, KEY if note else 1.8
        return "A 1 drops out. There are still two zeros, so go on.", note, KEY if note else 0.9
    if k == 'done':
        said = "The longest piece has {} elements. Delete one of them, and {} ones are left.".format(best + 1, best)
        return said, note or "Both edges only moved forward, and each of them walked through the list once.", END
    size = b - a + 1
    has = 'the zero' if z else 'a 1'
    head = (f"The window has {size} element{'s' if size > 1 else ''}. Without {has}, that makes {size - 1}"
            + (", and that's the best so far." if best > e['old'] else '.'))
    if best > e['old'] and z == 0:
        note = note or "There's no zero in it, so we'd have to delete a 1."
    return head, note, KEY if note and (e['right'], best) != (1, 1) and z else 1.1 if b < 4 else 1.4


def build(nums, subtitle, notes=None):
    sc = Scene("#1493 Longest Subarray of 1's After Deleting One Element", subtitle)
    legend = [(style('good')[1], '1 in the window'), (style('gold')[1], 'the zero we would delete'), (REJECT, 'one zero too many')]
    top = None
    for e in trace(nums):
        k, a, b = e['kind'], e['left'], e['right']
        cells = {i: 'muted' for i in range(a)}
        cells.update({i: 'good' if nums[i] else 'bad' if e['zeros'] > 1 else 'gold' for i in range(a, b + 1)})
        if k == 'best' and e['best'] > e['old']:
            top = (a, b)
        if k == 'done':
            cells = {i: 'plain' for i in range(len(nums))}
            if top:
                cells.update({i: 'good' if nums[i] else 'gold' for i in range(top[0], top[1] + 1)})
            a, b = top or (0, -1)
        cap, sub, hold = words(e, nums, (notes or {}).get(k if k in ('start', 'done') else (k, b), ''))
        sc.frame([ArrayView(nums, cells, window=(a, b) if b >= 0 else None, cell=76, pointers={'left': a, 'right': b} if b >= 0 else None),
                  ArrayView([e['zeros'], max(b - a + 1, 0), e['best']], {2: 'good'} if k == 'done' or k == 'best' and e['best'] > e['old'] else {},
                            indices=False, cell=76, subs={0: 'zeros', 1: 'length', 2: 'best'})],
                 cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_deleting(nums) == join_groups(nums) == single_group(nums) == want
    assert by_deleting(HARD_GAP) == 3 and join_groups(HARD_GAP) == 5
    assert by_deleting(HARD_SPARE) == 4 and single_group(HARD_SPARE) == 3
    return [
        (build(HARD_GAP, 'Hard example: nums = [1,1,0,0,1,1,1]. Answer: 3.', NOTES_GAP),
         "Write down the lengths of all groups of ones, and add up two neighbours. That passes all three of LeetCode's examples, because their groups are "
         "always one zero apart. Here there are two zeros in between. You'd say 5, but one deletion can't join these groups. The answer is 3."),
        (build(HARD_SPARE, 'Hard example: nums = [0,0,1,1,1,1,0]. Answer: 4.', NOTES_SPARE),
         "LeetCode's third example has a single group of three ones, and the answer is 2. So you could think that a single group always loses a 1. "
         "That passes all three examples. But here there are zeros that you can delete instead, and all four ones stay."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: nums = [0,1,1,1,0,1,1,0,1]', NOTES_MAIN)
    finish(sc, 1493, "Watch the left edge each time a second zero comes in. It moves until only one zero is left, however many ones have to go first.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
