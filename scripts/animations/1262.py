#!/usr/bin/env python3
"""#1262 Greatest Sum Divisible by Three: remember the best sum for each of the three remainders.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import combinations
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [3, 6, 5, 1, 8]                                           # LeetCode example 1
SAMPLES = [(MAIN, 18), ([4], 0), ([1, 2, 3, 4, 4], 12)]

# Hard examples (interactive page only).
# Notes are keyed by the kind of step, or by (index of the number, remainder it is added to), and hold the frame.
# 1) Starting with three zeros. (This notebook did that once.)
HARD_ZEROS = [5, 3, 5]
NOTES_ZEROS = {
    'start': "Why not three zeros? Because a 0 for remainder 1 would claim that there's a selection with sum 0 and remainder 1.",
    (0, 1): "With a 0 in this place, 0 plus 5 would count as a sum with remainder 0. That's already wrong.",
    (2, 1): "The same again. With three zeros, there'd be an 8 here, and 8 plus 5 is 13. But 13 can't be divided by 3.",
    'done': "Start with three zeros, and you'd return 13.",
}
# 2) Take everything, and remove the smallest number with the same remainder as the total.
HARD_DROP = [10, 2, 2, 2]
NOTES_DROP = {
    'start': "The total is 16, with remainder 1. Only the 10 has remainder 1, too. Is it the one that has to go?",
    (1, 1): "The 10 and one 2 make 12. The two other 2s will have to stay out, but that's only 4.",
    'done': "Remove the smallest number with remainder 1, and you'd be left with 6.",
}


def by_trying(nums):
    """The slow, certain answer: every selection."""
    return max(sum(c) for k in range(len(nums) + 1) for c in combinations(nums, k) if sum(c) % 3 == 0)


def three_zeros(nums):
    """First attempt 1: remainders 1 and 2 start at 0, as if they were possible already."""
    dp = [0, 0, 0]
    for num in nums:
        new = dp[:]
        for r in range(3):
            new[(r + num) % 3] = max(new[(r + num) % 3], dp[r] + num)
        dp = new
    return dp[0]


def remove_one(nums):
    """First attempt 2: take everything, and remove the smallest number that has the remainder of the total."""
    total = sum(nums)
    same = [x for x in nums if x % 3 == total % 3]
    return total if total % 3 == 0 else total - min(same) if same else 0


def trace(nums: List[int]):
    events = []
    st = dict(picks=[[], None, None])

    def rec(kind, **kw):
        events.append(dict(kind=kind, picks=list(st['picks']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxSumDivThree(self, nums: List[int]) -> int:
            dp = [0, float('-inf'), float('-inf')]
            rec('start', dp=dp[:], new=None, i=-1)

            for i, num in enumerate(nums):
                next_dp = dp[:]
                new_picks = list(st['picks'])                   # display only
                rec('number', dp=dp[:], new=next_dp[:], i=i)
                for r in range(3):
                    new_r = (r + num % 3) % 3
                    was = next_dp[new_r]                        # display only
                    next_dp[new_r] = max(next_dp[new_r], dp[r] + num)
                    if dp[r] + num > was:                       # display only
                        new_picks[new_r] = st['picks'][r] + [i]
                    rec('try', dp=dp[:], new=next_dp[:], i=i, r=r, to=new_r, was=was)
                dp = next_dp
                st['picks'] = new_picks                         # display only

            try:                                                # so the step is tied to the return line
                return dp[0]
            finally:
                rec('done', dp=dp[:], new=None, i=len(nums))

    assert Solution().maxSumDivThree(nums) == by_trying(nums)
    return events


NO = float('-inf')


def words(e, nums, note):
    k, i = e['kind'], e['i']
    if k == 'start':
        return ("Choose numbers so that their sum can be divided by 3. Make it as large as possible.",
                note or "Nothing is chosen yet: sum 0, remainder 0. The other two remainders aren't possible yet.", KEY)
    if k == 'done':
        got = [str(nums[j]) for j in e['picks'][0]]
        return f"The best sum without a remainder is {e['dp'][0]}{', from ' + ' + '.join(got) if got else ''}.", note or "Three sums were enough. We never had to try all the selections.", END
    num = nums[i]
    if k == 'number':
        return (f"The next number is {num}. Its remainder is {num % 3}.",
                ["So it doesn't change the remainder of any sum.", "So it moves every sum one remainder further.", "So it moves every sum two remainders further."][num % 3] if i < 3 else '', STEP)
    r, to, old, was = e['r'], e['to'], e['dp'][e['r']], e['was']
    if old == NO:
        return f"There's no sum with remainder {r} yet. So there's nothing to add the {num} to.", note, KEY if note else 1.2
    new = old + num
    head = f"Take the sum with remainder {r}: {old} + {num} = {new}. That has remainder {to}."
    if was == NO:
        return head, note or f"It's the first sum with remainder {to}, so we keep it.", KEY if note else 1.7
    if new > was:
        return head, note or f"That's better than the old {was}, so we keep the {new}.", KEY if note or to == 0 and i == len(nums) - 1 else 1.7
    return head, note or f"The old sum with remainder {to} is {was}. That's {'larger' if was > new else 'just as good'}, so it stays.", KEY if note else 1.7


def build(nums, subtitle, notes=None):
    sc = Scene('#1262 Greatest Sum Divisible by Three', subtitle, side_width=290)
    legend = [(style('window')[1], 'the sum that we extend'), (style('good')[1], 'better, so we keep it'), (style('gold')[1], 'the old sum stays')]
    show = lambda row: ['-' if x == NO else x for x in row]
    for e in trace(nums):
        k, i = e['kind'], e['i']
        note = (notes or {}).get((i, e['r']) if k == 'try' else k, '')
        looks, better = {}, False
        cells = {j: 'muted' for j in range(max(i, 0))}
        if 0 <= i < len(nums):
            cells[i] = 'active'
        if k == 'try':
            looks[0, e['r']] = 'window' if e['dp'][e['r']] != NO else 'muted'
            if e['dp'][e['r']] != NO:
                better = e['dp'][e['r']] + nums[i] > e['was']
                looks[1, e['to']] = 'good' if better else 'gold'
        if k == 'done':
            looks[0, 0] = 'good'
            cells = {j: 'good' if j in e['picks'][0] else 'muted' for j in range(len(nums))}
        rows = [show(e['dp']), show(e['new']) if e['new'] else [None] * 3][:1 if k == 'done' else 2]
        picks = [(f'remainder {r}', '-' if p is None else ' + '.join(str(nums[j]) for j in p) or 'nothing', 'good' if k == 'done' and r == 0 else 'window' if k == 'try' and r == e['r'] and p is not None else None)
                 for r, p in enumerate(e['picks'])]
        cap, sub, hold = words(e, nums, note)
        sc.frame([ArrayView(nums, cells, title='nums', subs={j: f'rem {x % 3}' for j, x in enumerate(nums)}, cell=62),
                  DPTableView(rows, row_labels=['at the end'] if k == 'done' else ['before', 'after'], col_labels=[f'rem {r}' for r in range(3)], styles=looks, max_cell=84, font=22, gap=16, title='The largest sum for each remainder')],
                 cap, sub, hold, side=MapView(picks, 'Made of', headers=('best sum' if k == 'done' else 'sum before', 'numbers')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for a, want in SAMPLES:                                     # removing one number passes LeetCode's examples
        assert by_trying(a) == remove_one(a) == want
    assert three_zeros([4]) == 4 and three_zeros(MAIN) == 23    # three zeros doesn't even pass those
    assert by_trying(HARD_ZEROS) == 3 and three_zeros(HARD_ZEROS) == 13
    assert by_trying(HARD_DROP) == 12 and remove_one(HARD_DROP) == 6
    return [
        (build(HARD_ZEROS, 'Hard example: nums = [5,3,5]. Remainders 1 and 2 are not possible at the start. Answer: 3.', NOTES_ZEROS),
         "Three sums, so start with three zeros? That's what an earlier version of this notebook did. Then a sum with remainder 1 seems to exist "
         "before you've picked anything, and you return 13, which can't even be divided by 3. The right answer is 3."),
        (build(HARD_DROP, 'Hard example: nums = [10,2,2,2]. Leave out two small numbers, not one large one. Answer: 12.', NOTES_DROP),
         "Add up everything, and remove the smallest number with the same remainder as the total. That passes all of LeetCode's examples. Here, the total is 16, "
         "and the only number with remainder 1 is the 10. You'd be left with 6. Two of the 2s have remainder 1 together, and without them, you keep 12."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = [3,6,5,1,8]')
    finish(sc, 1262, "Watch the last number. The 8 can't join the best sum, 15, but it fits the 10 with remainder 1, and that makes 18.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
