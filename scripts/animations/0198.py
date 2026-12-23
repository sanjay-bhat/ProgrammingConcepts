#!/usr/bin/env python3
"""#198 House Robber: walk past (keep the last best) or rob (add to the best from two back).

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

NUMS = [2, 7, 9, 3, 1]                                # LeetCode example 2: 12
SAMPLES = [([1, 2, 3, 1], 4), (NUMS, 12)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, house), replace the second caption line and hold the frame.
# 1) Totalling the even houses and the odd houses: the best plan changes sides halfway.
HARD_SHIFT = [8, 2, 1, 9, 3, 7]
NOTES_SHIFT = {
    ('weigh', 3): "That 8 comes from house 0. So the plan jumps over two houses in a row, house 1 and house 2.",
    ('weigh', 5): "The 17 from house 3 is still there to build on.",
    'done': "Houses 0, 3 and 5. The plan starts on an even house and finishes on odd ones. Every other house gives only 18.",
}
# 2) Robbing the richest house first: the 10 blocks two 9s.
HARD_RICH = [6, 8, 7, 2, 9, 10, 9]
NOTES_RICH = {
    ('weigh', 5): "House 5 is the richest on the street, and for now robbing it looks right. It's ahead by 1.",
    ('weigh', 6): "This builds on the total from before the 10. The 10 is left out, and nothing had to be undone.",
    'done': "Start with the richest house and you take the 10, then the 8, then the 2. That's only 20.",
}


def plain_solution(nums):
    """The notebook's solution, to cross-check the traced run."""
    prev2 = prev1 = 0
    for num in nums:
        curr = max(prev1, prev2 + num)
        prev2 = prev1
        prev1 = curr
    return prev1


def every_other(nums):
    """First attempt 1: the bigger of the even houses and the odd houses."""
    return max(sum(nums[::2]), sum(nums[1::2]))


def richest_first(nums):
    """First attempt 2: keep taking the richest house that's still allowed."""
    taken = set()
    for i in sorted(range(len(nums)), key=lambda i: -nums[i]):
        if i - 1 not in taken and i + 1 not in taken:
            taken.add(i)
    return sum(nums[i] for i in taken)


def trace(nums):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def rob(self, nums: list[int]) -> int:
            prev2 = prev1 = 0
            at, best = -1, []                              # display only
            rec('start', prev2=prev2, prev1=prev1, best=best[:], at=None)
            for num in nums:
                at += 1                                    # display only
                curr = max(prev1, prev2 + num)
                rec('weigh', num=num, at=at, prev2=prev2, prev1=prev1, curr=curr, best=best + [curr])
                best.append(curr)                          # display only
                prev2 = prev1
                prev1 = curr
                rec('slide', num=num, at=at, prev2=prev2, prev1=prev1, best=best[:])
            try:                                           # so the step is tied to the return line
                return prev1
            finally:
                rec('done', prev2=prev2, prev1=prev1, best=best[:], at=None)

    assert Solution().rob(nums) == plain_solution(nums)
    return events


def robbed(nums, best):
    """Which houses make up the best total: a total equal to the one before it means 'walked past'."""
    out, i = [], len(nums) - 1
    while i >= 0:
        if best[i] == (best[i - 1] if i else 0):
            i -= 1
        else:
            out.append(i)
            i -= 2
    return out[::-1]


def words(e, nums, notes):
    k, i = e['kind'], e.get('at')
    note = (notes or {}).get('done' if k == 'done' else (k, i))
    if k == 'start':
        return ("Before the first house we have nothing, so both totals start at 0.",
                "We'll walk the street once and ask at each house: walk past it, or rob it?", STEP)
    if k == 'weigh':
        rob, walk = e['prev2'] + e['num'], e['prev1']
        cap = f"House {i}: walk past and keep {walk}, or rob it for {e['prev2']} plus {e['num']}, which is {rob}. "
        cap += (f"Rob it." if rob > walk else "It's a tie, so walk past." if rob == walk else "Walk past.")
        if note:
            return cap, note, KEY
        if notes is None and i == 2:
            return cap, "We skip the 7, because it's next door. The 2 from before it is safe to build on.", KEY
        if notes is None and i == 3:
            return cap, "Taking this 3 would mean giving up the 9. It isn't worth it.", KEY
        if i == 0:
            return cap, "There's no house two doors back, so that part is 0.", STEP
        return cap, "", STEP
    if k == 'slide':
        sub = ("The older total slides out of sight. Only the last two are ever needed." if i == 1 else "")
        return (f"Slide along: prev2 is now {e['prev2']} and prev1 is {e['prev1']}.", sub, 0.9)
    ids = robbed(nums, e['best'])
    return (f"The most we can take is {e['prev1']}: " + ' plus '.join(str(nums[x]) for x in ids) + ".",
            note or "One step per house and two numbers of memory.", END)


def build(nums, subtitle, notes=None):
    n = len(nums)
    sc = Scene('#198 House Robber: walk past, or rob?', subtitle, side_width=250)
    legend = [(ACTIVE, 'this house'), (style('gold')[1], 'prev2'), (style('window')[1], 'prev1'), (style('good')[1], 'robbed in the best plan')]
    for e in trace(nums):
        k, i = e['kind'], e['at']
        best = [0, 0] + e['best'] + [None] * (n - len(e['best']))      # two zeros stand before the street
        money = [None, None] + nums
        st = {(0, 0): 'muted', (0, 1): 'muted'}
        for c in range(n + 2):
            st[(1, c)] = 'muted'
        links = []
        if k == 'start':
            st[(1, 0)], st[(1, 1)] = 'gold', 'window'
        elif k == 'weigh':
            c = i + 2
            st[(0, c)] = st[(1, c)] = 'active'
            st[(1, c - 2)], st[(1, c - 1)] = 'gold', 'window'
            rob = e['prev2'] + e['num'] > e['prev1']
            links = [dict(src=(1, c - 2), dst=(1, c), lift=-64, label=f"+{e['num']}", color=ACTIVE if rob else '#a3abb8'),
                     dict(src=(1, c - 1), dst=(1, c), color='#a3abb8' if rob else ACTIVE)]
        elif k == 'slide':
            c = i + 2
            st[(1, c - 1)], st[(1, c)] = 'gold', 'window'
        else:
            for x in robbed(nums, e['best']):
                st[(0, x + 2)] = 'good'
            st[(1, n + 1)] = 'good'
        table = DPTableView([money, best], row_labels=['money', 'best so far'],
                            col_labels=['', ''] + [f'house {x}' if n < 6 else str(x) for x in range(n)],
                            styles=st, links=links, max_cell=66, gap=12)
        if k == 'weigh':
            rows = [('walk past', e['prev1'], 'window'), ('rob it', f"{e['prev2']} + {e['num']} = {e['prev2'] + e['num']}", 'gold'),
                    ('curr', e['curr'], 'active')]
        else:
            rows = [('prev2', e['prev2'], 'gold'), ('prev1', e['prev1'], 'window')]
        cap, sub, hold = words(e, nums, notes)
        sc.frame([table], cap, sub, hold, side=MapView(rows, 'Two choices' if k == 'weigh' else 'What we remember', headers=('name', 'value')),
                 counters={'best': e['best'][-1] if e['best'] else 0}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                 # both shortcuts pass both samples
        assert plain_solution(nums) == every_other(nums) == richest_first(nums) == want
    assert plain_solution(HARD_SHIFT) == 24 and every_other(HARD_SHIFT) == 18
    assert plain_solution(HARD_RICH) == 31 and richest_first(HARD_RICH) == 20
    return [
        (build(HARD_SHIFT, f'Hard example: nums = {HARD_SHIFT}. The best plan walks past two houses in a row. Answer 24.', NOTES_SHIFT),
         "The best plan walks past two houses in a row. Comparing the even houses with the odd houses passes both samples, "
         "but here it gives 18. The answer is 24."),
        (build(HARD_RICH, f'Hard example: nums = {HARD_RICH}. The richest house is a trap. Answer 31.', NOTES_RICH),
         "The richest house is a trap. Taking the richest allowed house each time passes both samples, but here the 10 blocks "
         "both 9s and you end up with 20. The answer is 31."),
    ]


def main():
    args = cli()
    sc = build(NUMS, f'nums = {NUMS}. Never rob two houses next door to each other.')
    finish(sc, 198, "Watch house 2: the 7 looked like the better start, but robbing the 9 builds on the 2 from before it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
