#!/usr/bin/env python3
"""#154 Find Minimum in Rotated Sorted Array II: compare the middle with the right end; on a tie, drop the right end.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. Neither LeetCode sample ever ties, so
the walkthrough uses the second one, [2,2,2,0,1], with one more 2 on the end.
That uses all three rules in three rounds.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

NUMS = [2, 2, 2, 0, 1, 2]                                            # LeetCode example 2 plus a final 2

# Hard examples (interactive page only). Notes are keyed by (kind, lo, hi) as they were at the
# start of the round, and replace that frame's second caption line (held as a KEY moment).
# 1) The minimum sits between equal values, to the right of the middle. The solution to #153 (no
#    duplicates) treats a tie as "go left"; it passes both LeetCode samples and answers 3 here.
HARD1 = ([3, 3, 3, 3, 3, 3, 3, -1, 3, 3], {
    ('tie', 0, 9): "The rule for lists without repeats would treat this as 'go left' and throw away the right half. The -1 is in there.",
    ('tie', 0, 8): "Another tie, another single step. Slow, but nothing that matters has been lost.",
    ('right', 0, 7): "Now the right end is the -1 itself, so the comparison means something again.",
    ('done', None, None): "Treating a tie as 'go left' answers 3, although it passes both LeetCode samples.",
})
# 2) Not rotated, with the minimum at the very front. Dropping the left end on a tie passes both
#    LeetCode samples and answers 3 here.
HARD2 = ([1, 3, 3, 3, 3, 3], {
    ('tie', 0, 5): "Dropping the left end instead would throw away the 1, which is the answer. Only the right end has a twin.",
    ('left', 0, 1): "The first round that isn't a tie. The middle is smaller, so the 1 is safe.",
    ('done', None, None): "Dropping the left end on a tie answers 3, although it passes both LeetCode samples.",
})


def trace(nums):
    events = []

    def rec(kind, lo, hi, mid=None, was=None):
        events.append(dict(kind=kind, lo=lo, hi=hi, mid=mid, was=was))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def findMin(self, nums: list[int]) -> int:
            lo, hi = 0, len(nums) - 1
            rec('start', lo, hi)
            while lo < hi:
                mid = lo + (hi - lo) // 2
                rec('look', lo, hi, mid)
                was = (lo, hi)                                   # recorder only
                if nums[mid] > nums[hi]:
                    lo = mid + 1
                    rec('right', lo, hi, mid, was)
                elif nums[mid] < nums[hi]:
                    hi = mid
                    rec('left', lo, hi, mid, was)
                else:
                    hi -= 1
                    rec('tie', lo, hi, mid, was)
            try:
                return nums[lo]
            finally:                                             # recorder only
                rec('done', lo, hi)

    answer = Solution().findMin(nums)
    assert nums[events[-1]['lo']] == answer
    return events


def answer(nums):
    return nums[trace(nums)[-1]['lo']]


def build(nums, notes=None):
    sc = Scene('#154 Rotated Minimum with repeats: on a tie, drop one', f'nums = {nums}')
    legend = [(style('active')[1], 'middle'), (style('window')[1], 'still in play'), (style('gold')[1], 'dropped on a tie'),
              (style('muted')[1], 'ruled out')]
    rounds = 0
    for e in trace(nums):
        k, lo, hi, mid = e['kind'], e['lo'], e['hi'], e['mid']
        sub, hold = '', STEP
        styles = {i: 'window' if lo <= i <= hi else 'muted' for i in range(len(nums))}
        ptrs = {'lo': lo, 'mid': mid, 'hi': hi}
        text = []
        if k == 'look':
            rounds += 1
            a, b = nums[mid], nums[hi]
            styles[mid] = 'active'
            sign, word = ('>', 'bigger than') if a > b else ('<', 'smaller than') if a < b else ('=', 'equal to')
            text = [f'nums[mid]  {sign}  nums[hi]', f'{str(a):>9}  {sign}  {b}']
            cap = f"The middle value is {a} and the right end is {b}. The middle is {word} the right end."
            if a > b:
                sub = "Values climb from left to right, so there must be a step down somewhere after the middle."
            elif a < b:
                sub = "It climbs from the middle to the right end, so nothing after the middle can be smaller."
            else:
                sub = "The smallest value could be on either side of the middle. This comparison can't say which."
        elif k == 'start':
            cap = f"The whole list is in play. The smallest value is somewhere between positions {lo} and {hi}."
            sub = "Each round compares the middle with the right end."
        elif k == 'right':
            cap = f"So the smallest value is after the middle. Move lo to {lo}."
            ptrs.pop('mid')
        elif k == 'left':
            cap = f"So the smallest value is the middle or something before it. Move hi to {hi}."
            sub = "The middle stays in play, because it could be the answer itself."
            ptrs.pop('mid')
        elif k == 'tie':
            cap = f"Drop just the right end. Move hi to {hi}."
            styles[e['was'][1]] = 'gold'
            styles[mid] = 'active'
            if notes is None:
                sub, hold = f"That's always safe: if {nums[mid]} is the smallest value, the middle still holds a copy.", KEY
        else:
            cap = f"One position is left, so the smallest value is {nums[lo]}."
            sub, hold = f"It took {rounds} rounds.", END
            styles[lo] = 'good'
        key = (k, *e['was']) if e['was'] else (k, None, None)
        if notes and key in notes:
            sub, hold = notes[key], (END if k == 'done' else KEY)
        elif notes and k in ('tie', 'look') and rounds > 2:
            hold = 1.2
        views = [ArrayView(nums, styles, {n: i for n, i in ptrs.items() if i is not None}, window=(lo, hi), title='nums')]
        if text:
            views.append(TextView(text, title='Compare', size=20))
        sc.frame(views, cap, sub, hold, counters={'rounds': rounds}, legend=legend)
    return sc


def tie_goes_left(nums):
    """First attempt: the solution to #153, which has no repeats, so a tie falls into the 'go left' branch."""
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if nums[mid] > nums[hi]:
            lo = mid + 1
        else:
            hi = mid
    return nums[lo]


def tie_drops_left_end(nums):
    """First attempt: on a tie, shrink from the wrong side."""
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if nums[mid] > nums[hi]:
            lo = mid + 1
        elif nums[mid] < nums[hi]:
            hi = mid
        else:
            lo += 1
    return nums[lo]


def prove():
    """The first attempts pass both LeetCode samples and go wrong on the hard examples."""
    for nums in ([1, 3, 5], [2, 2, 2, 0, 1]):
        assert answer(nums) == tie_goes_left(nums) == tie_drops_left_end(nums) == min(nums)
    assert answer(HARD1[0]) == -1 and tie_goes_left(HARD1[0]) == 3
    assert answer(HARD2[0]) == 1 and tie_drops_left_end(HARD2[0]) == 3


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(*HARD1),
             "A single -1 hidden among equal values. The solution to #153, where nothing repeats, passes both LeetCode "
             "samples but throws away the half with the -1 and answers 3."),
            (build(*HARD2),
             "Not rotated at all, so the answer is the first value. Dropping the left end on a tie passes both LeetCode "
             "samples, but here it throws the 1 away and answers 3.")]


def main():
    args = cli()
    sc = build(NUMS)
    finish(sc, 154, "Watch the first round: the middle and the right end are both 2, so only one value can safely be "
                    "dropped. (This is LeetCode's second example with one more 2 on the end, because the original never "
                    "ties.)",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
