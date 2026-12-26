#!/usr/bin/env python3
"""#416 Partition Equal Subset Sum: which sums can we reach, using each number once?

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

NUMS = [1, 5, 11, 5]                                      # LeetCode example 1: true

# Notes are keyed by ('num', index) or (index, sum), replace the second caption line and hold the frame.
MAIN_NOTES = {
    'start': "The four numbers add up to 22, so one pile has to make 11. The rest makes the other 11 by itself.",
    (1, 10): "This 5 is about to fill box 5 itself. We've already walked past 10 by then, so it can't be added to itself.",
    (2, 11): "One pile is just the 11. The other three numbers must make the other half.",
    'done': "We never looked at the second pile. If one makes half, so does the other.",
}
# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# 1) Walking up instead of down: a number gets used again and again.
HARD1 = [2, 2, 5, 7]
NOTES1 = {
    'start': "The total is 16, so half is 8. Two 2s make only 4, and that's what a careless version gets wrong.",
    (0, 4): "Walking up, box 2 would have been filled a moment ago by this very 2. Then one 2 would count as 4, as 6 and as 8.",
    (1, 4): "Now it's allowed. Box 2 came from the first 2, and this is the second one.",
    (3, 8): "The 7 needs a 1 beside it, and there isn't one. That was the last chance.",
    'done': "Walking up instead of down says true, because it pays 8 with four 2s, and there are only two.",
}
# 2) Biggest number first, always onto the lighter pile.
HARD2 = [3, 3, 3, 4, 5]
NOTES2 = {
    'start': "The total is 18, so half is 9. Biggest number onto the lighter pile starts with 5 and 4 on different sides.",
    (2, 9): "Three 3s make 9. So the 4 and the 5 belong together, and the balancing idea has already split them up.",
    (4, 9): "Here's the same answer from the other side. The 5 joins the 4.",
    'done': "Putting the biggest number on the lighter pile ends with 8 and 10, and says false.",
}


def plain_solution(nums):
    """The notebook's solution, to cross-check the traced run."""
    total = sum(nums)
    if total % 2 == 1:
        return False
    half = total // 2
    reachable = [False] * (half + 1)
    reachable[0] = True
    for num in nums:
        for s in range(half, num - 1, -1):
            if reachable[s - num]:
                reachable[s] = True
    return reachable[half]


def walk_up(nums):
    """First attempt 1: the same loop from the bottom up, so a number can be used more than once."""
    if sum(nums) % 2:
        return False
    half = sum(nums) // 2
    reachable = [True] + [False] * half
    for num in nums:
        for s in range(num, half + 1):
            if reachable[s - num]:
                reachable[s] = True
    return reachable[half]


def balance_piles(nums):
    """First attempt 2: biggest number first, always onto the lighter pile."""
    left = right = 0
    for num in sorted(nums, reverse=True):
        if left <= right:
            left += num
        else:
            right += num
    return left == right


def trace(nums):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def canPartition(self, nums: List[int]) -> bool:
            total = sum(nums)
            if total % 2 == 1:
                return False
            half = total // 2
            reachable = [False] * (half + 1)
            reachable[0] = True
            rec('start', reach=reachable[:], i=None, num=None, s=None)
            i = -1                                            # display only
            for num in nums:
                i += 1                                        # display only
                rec('num', reach=reachable[:], i=i, num=num, s=None)
                for s in range(half, num - 1, -1):
                    had = reachable[s]                        # display only
                    if reachable[s - num]:
                        reachable[s] = True
                    rec('try', reach=reachable[:], i=i, num=num, s=s, had=had, hit=reachable[s - num])
            rec('done', reach=reachable[:], i=None, num=None, s=None)
            return reachable[half]

    assert Solution().canPartition(nums) == plain_solution(nums)
    return events


def words(e, half, notes):
    k, num, s = e['kind'], e['num'], e['s']
    if k == 'start':
        return "Before we pick anything, the only sum we can reach is 0.", notes['start'], STEP
    if k == 'num':
        return f"Next number: {num}. Walk from {half} down to {num}.", notes.get(('num', e['i']), ''), 1.0
    if k == 'done':
        ok = e['reach'][half]
        return (f"{half} is reachable, so the answer is true." if ok else f"{half} was never reached, so the answer is false."), notes['done'], END
    left = s - num
    if not e['hit']:
        cap, hold = f"Sum {s}: without this {num} we'd need {left}, and {left} isn't reachable.", QUICK
    elif e['had']:
        cap, hold = f"Sum {s}: {left} plus {num} works too, but we could already make {s}.", QUICK * 2
    else:
        cap, hold = f"Sum {s}: we could already make {left}, so {left} plus {num} makes {s}.", STEP
    note = notes.get((e['i'], s))
    return cap, note or '', KEY if note else hold


def build(nums, subtitle, notes):
    half = sum(nums) // 2
    sc = Scene('#416 Partition Equal Subset Sum: can we make half?', subtitle, height=540)
    legend = [(ACTIVE, 'sum being checked'), (style('window')[1], 'the sum it needs'), (style('good')[1], 'newly reachable'), (REJECT, "can't be made")]
    for e in trace(nums):
        k, i, s = e['kind'], e['i'], e['s']
        st = {(0, c): 'plain' if v else 'muted' for c, v in enumerate(e['reach'])}
        links, rings = [], []
        if k == 'start':
            st[(0, 0)] = 'good'
        elif k == 'try':
            left = s - e['num']
            st[(0, left)] = 'window' if e['hit'] else 'bad'
            st[(0, s)] = 'good' if e['hit'] and not e['had'] else 'active'
            rings = [((0, s), ACTIVE)]
            links = [dict(src=(0, left), dst=(0, s), lift=-48, label=f"+{e['num']}", cross=not e['hit'], color=style('good')[1])]
        elif k == 'done':
            st[(0, half)] = 'good' if e['reach'][half] else 'bad'
        cap, sub, hold = words(e, half, notes)
        arr = ArrayView(nums, styles={x: 'active' if x == i else 'muted' if k == 'done' or (i is not None and x < i) else 'plain' for x in range(len(nums))},
                        title='nums', indices=False, cell=50)
        table = DPTableView([['T' if v else 'F' for v in e['reach']]], row_labels=['sum'], col_labels=[str(c) for c in range(half + 1)],
                            styles=st, links=links, rings=rings, max_cell=60, gap=6)
        sc.frame([arr, table], cap, sub, hold, counters={'half': half}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in ((NUMS, True), ([1, 2, 3, 5], False)):       # both shortcuts pass both samples
        assert plain_solution(nums) == walk_up(nums) == balance_piles(nums) == want
    assert plain_solution(HARD1) is False and walk_up(HARD1) is True
    assert plain_solution(HARD2) is True and balance_piles(HARD2) is False
    return [
        (build(HARD1, f'Hard example: nums = {HARD1}. An even total that still can\'t be split. Answer false.', NOTES1),
         "Each number can be used once, so the walk has to go down. Walking up passes both samples, but here it uses a 2 four "
         "times and says true. The answer is false."),
        (build(HARD2, f'Hard example: nums = {HARD2}. The two biggest numbers belong in the same pile. Answer true.', NOTES2),
         "Putting the biggest number on the lighter pile passes both samples, but here it separates the 5 and the 4, ends with "
         "8 and 10, and says false. The answer is true."),
    ]


def main():
    args = cli()
    sc = build(NUMS, 'nums = [1, 5, 11, 5]. T = we can make this sum with the numbers so far, F = we can\'t.', MAIN_NOTES)
    finish(sc, 416, "Watch the walk go from the high sums down: the box it reads hasn't been touched yet, so no number is ever used twice.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
