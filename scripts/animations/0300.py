#!/usr/bin/env python3
"""#300 Longest Increasing Subsequence: for every chain length, keep the lowest ending.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The real chains in the side panel are
built beside `tails` and checked against it at every step.
"""
import os
import sys
from bisect import bisect_left
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

NUMS = [10, 9, 2, 5, 3, 7, 101, 18]                       # LeetCode example 1: 4
SAMPLES = [(NUMS, 4), ([0, 1, 0, 3, 2, 3], 4), ([7] * 7, 1)]

# Notes are keyed by (kind, index), replace the second caption line and hold the frame.
MAIN_NOTES = {
    ('place', 4): "Nothing got longer. But 2, 3 is a better start than 2, 5, because a 4 could follow it now.",
    ('place', 5): "The 7 goes after the 3. That low ending has just paid off.",
    ('place', 7): "Still four numbers. If a 50 came next, it could follow the 18 and not the 101.",
    'done': "The length of the list is the answer. One short search for each number.",
}
# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# 1) The table version, answering with its last box: the chain ending at the last number is short.
HARD1 = [2, 5, 3, 7, 11, 8, 10, 13, 6]
NOTES1 = {
    ('place', 5): "Swapping 11 for 8 changes no length today. It's what lets the 10 and the 13 in.",
    ('place', 7): "Six numbers: 2, 3, 7, 8, 10, 13. This is the longest chain, and it doesn't end at the last number.",
    ('find', 8): "The longest chain ending in this last 6 has only three numbers. Returning the last box of a table would answer 3.",
    'done': "The longest chain ended at the 13, one before the end. Answering with the last number's chain gives 3.",
}
# 2) Append if bigger, otherwise replace only the last ending.
HARD2 = [5, 8, 1, 2, 9, 3, 4]
NOTES2 = {
    ('find', 2): "Replacing only the last ending would turn 5, 8 into 5, 1. That isn't a chain, and every count after it would be off.",
    ('place', 2): "The 1 replaces the 5 and leaves the 8 alone. The chain 5, 8 is still the best one with two numbers.",
    ('place', 3): "Now 1, 2 takes over from 5, 8. The new start has caught up.",
    ('place', 6): "Four numbers, and none of them comes from the 5, 8 start.",
    'done': "Replacing only the last ending answers 5, because it counts the 5 and the 1 in the same chain.",
}


def plain_solution(nums):
    """The notebook's solution, to cross-check the traced run."""
    tails = []
    for num in nums:
        i = bisect_left(tails, num)
        if i == len(tails):
            tails.append(num)
        else:
            tails[i] = num
    return len(tails)


def table(nums):
    """The O(n^2) version: the longest chain ending at each number."""
    best = []
    for i, num in enumerate(nums):
        best.append(1 + max((best[j] for j in range(i) if nums[j] < num), default=0))
    return best


def last_box(nums):
    """First attempt 1: the table, but returning its last box and not its biggest."""
    return table(nums)[-1]


def only_the_last(nums):
    """First attempt 2: append if it's bigger than the last ending, otherwise replace the last ending."""
    tails = []
    for num in nums:
        if not tails or num > tails[-1]:
            tails.append(num)
        else:
            tails[-1] = num
    return len(tails)


def trace(nums):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def lengthOfLIS(self, nums: list[int]) -> int:
            tails = []
            chains, at = [], -1                               # display only: a real chain for every length
            rec('start', tails=[], chains=[], at=None, i=None, num=None)
            for num in nums:
                at += 1                                       # display only
                i = bisect_left(tails, num)
                rec('find', tails=tails[:], chains=chains[:], at=at, i=i, num=num)
                old = tails[i] if i < len(tails) else None    # display only
                chain = (chains[i - 1] if i else []) + [num]  # display only
                if i == len(tails):
                    tails.append(num)
                else:
                    tails[i] = num
                chains[i:i + 1] = [chain]                     # display only
                assert [c[-1] for c in chains] == tails and all(len(c) == k + 1 for k, c in enumerate(chains))
                rec('place', tails=tails[:], chains=chains[:], at=at, i=i, num=num, old=old)
            rec('done', tails=tails[:], chains=chains[:], at=None, i=None, num=None)
            return len(tails)

    assert Solution().lengthOfLIS(nums) == plain_solution(nums) == max(table(nums))
    return events


def numbers(k):
    return f"{k} number{'' if k == 1 else 's'}"


def words(e, notes):
    k, i, num = e['kind'], e['i'], e['num']
    note = notes.get(k if k == 'done' else (k, e['at']))
    if k == 'start':
        return "We haven't picked anything yet, so there are no endings to remember.", "For every chain length, we'll keep only the lowest number it can end with.", STEP
    if k == 'done':
        return f"The list has {len(e['tails'])} endings, so the longest chain has {numbers(len(e['tails']))}.", note, END
    if k == 'find':
        if i == len(e['tails']):
            cap = f"{num} is bigger than every ending we have." if e['tails'] else f"Take {num}. There's nothing to compare it with."
        else:
            cap = f"{num}: the first ending that's at least that big is {e['tails'][i]}."
        return cap, note or '', KEY if note else 0.9
    if e['old'] is None:
        cap = f"So {num} goes on the end: we have a chain of {numbers(i + 1)}."
    elif e['old'] == num:
        cap = "It's the same number, so nothing changes."
    else:
        cap = f"{num} replaces {e['old']}: a chain of {numbers(i + 1)} can now end in {num}."
    return cap, note or '', KEY if note else 1.1


def build(nums, subtitle, notes):
    longest = plain_solution(nums)
    sc = Scene('#300 Longest Increasing Subsequence: end as low as you can', subtitle, side_width=310, height=540)
    legend = [(ACTIVE, 'the new number'), (style('good')[1], 'chain got longer'), (style('gold')[1], 'ending being replaced')]
    for e in trace(nums):
        k, i, at = e['kind'], e['i'], e['at']
        st = {x: 'active' if x == at else 'muted' if at is None and k == 'done' or (at is not None and x < at) else 'plain' for x in range(len(nums))}
        tails = e['tails'] + [''] * (longest - len(e['tails']))
        ts = {(0, c): 'plain' if c < len(e['tails']) else 'muted' for c in range(longest)}
        rings = []
        if k == 'find':
            rings = [((0, i), ACTIVE)]
            if i < len(e['tails']):
                ts[(0, i)] = 'gold'
        elif k == 'place':
            ts[(0, i)] = 'good' if e['old'] is None else 'active'
            rings = [((0, i), ACTIVE)]
        elif k == 'done':
            ts = {c: 'good' for c in ts}
        cap, sub, hold = words(e, notes)
        arr = ArrayView(nums, styles=st, title='nums ', indices=False, cell=46)
        row = DPTableView([tails], row_labels=['tails'], col_labels=[f'len {c + 1}' for c in range(longest)],
                          styles=ts, rings=rings, max_cell=60, gap=6)
        rows = [(f'length {c + 1}', ' '.join(map(str, ch)), 'good' if k == 'done' and c == longest - 1 else 'active' if k == 'place' and c == i else None)
                for c, ch in enumerate(e['chains'])]
        sc.frame([arr, row], cap, sub, hold, side=MapView(rows, 'A real chain for each', headers=('', 'numbers'), empty='none yet'),
                 counters={'longest': len(e['tails'])}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                 # both shortcuts pass all three samples
        assert plain_solution(nums) == last_box(nums) == only_the_last(nums) == want
    assert plain_solution(HARD1) == 6 and last_box(HARD1) == 3
    assert plain_solution(HARD2) == 4 and only_the_last(HARD2) == 5
    return [
        (build(HARD1, f'Hard example: nums = {HARD1}. The longest chain doesn\'t end at the last number. Answer 6.', NOTES1),
         "The longest chain can end anywhere. A table that returns its last box passes all three samples, but here the last "
         "number is a 6, whose own chain has three numbers. The answer is 6 numbers, ending in 13."),
        (build(HARD2, f'Hard example: nums = {HARD2}. The best chain starts late. Answer 4.', NOTES2),
         "A new number has to replace the right ending, not always the last one. Replacing only the last one passes all three "
         "samples, but here it puts the 5 and the 1 in the same chain and answers 5. The answer is 4."),
    ]


def main():
    args = cli()
    sc = build(NUMS, 'nums = [10, 9, 2, 5, 3, 7, 101, 18]. A chain goes left to right, and always up.', MAIN_NOTES)
    finish(sc, 300, "Watch the 3 replace the 5: no chain gets longer, but the lower ending is what later numbers build on.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
