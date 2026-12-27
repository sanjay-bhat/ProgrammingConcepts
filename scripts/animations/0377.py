#!/usr/bin/env python3
"""#377 Combination Sum IV: the ways to make a total, sorted by the number that comes last.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The sequences in the side panel are
built beside the counts by the same steps, and their number is checked against
the count at every step.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

NUMS, TARGET = [1, 2, 3], 4                               # LeetCode example 1: 7

# Notes are keyed by a kind of step or by (total, number); they replace the second line and hold the frame.
MAIN_NOTES = {
    'start': "Taking no number at all is the one way to make 0. Every other count grows out of this 1.",
    (2, 2): "The 2 on its own. Nothing comes before it, and that's what the 1 in the first box stands for.",
    (3, 1): "Every way to make 2 gets a 1 at the end. We don't have to build them, we only add the number.",
    (3, 2): "Here's 1+2, and 2+1 is already in the list. They end with different numbers, so both count.",
    (4, 3): "Four ways end with a 1, two end with a 2, and one ends with a 3.",
    'done': "Every total tried every number once. That's target times n small steps.",
}
# Hard examples (interactive page only), each breaking a plausible first attempt.
# 1) The loops the other way round, as in #518: numbers outside, totals inside. It counts every handful once: 3.
HARD1 = ([2, 3, 5], 8)
NOTES1 = {
    'start': "With the two loops swapped, this example answers 3. Watch the same numbers come back in another order.",
    (5, 2): "3+2: the 3 came first, and a 2 may still follow. With the numbers on the outside, the 2s would be finished by now.",
    (5, 3): "And 2+3 is a way of its own.",
    (8, 2): "Two ways to make 6, each with a 2 at the end.",
    (8, 3): "With 3+3+2 from before, all three orders of 2, 3 and 3 are in the list now.",
    'done': "With the loops swapped, the answer would be 3: one for 2+2+2+2, one for 2+3+3 and one for 3+5.",
}
# 2) Leaving the inner loop at the first number that's too large. The list isn't sorted, so it answers 1.
HARD2 = ([4, 1, 3], 5)
NOTES2 = {
    'start': "The 4 stands at the front of the list. Code that stops at the first number that's too large answers 1 here.",
    (1, 4): "Too large, but don't stop. The 1 is still to come, and it fits.",
    (3, 4): "The same again. Stopping here would lose both ways to make 3.",
    (5, 4): "Now the 4 fits. It leads back to the 1.",
    'done': "Stopping at the first number that's too large answers 1, because the boxes for 1, 2 and 3 would stay empty.",
}


def plain_solution(nums, target):
    """The notebook's solution, to cross-check the traced run."""
    ways = [0] * (target + 1)
    ways[0] = 1
    for total in range(1, target + 1):
        for num in nums:
            if num <= total:
                ways[total] += ways[total - num]
    return ways[target]


def loops_swapped(nums, target):
    """First attempt 1: every number walks along the totals once. Counts handfuls, not sequences."""
    ways = [1] + [0] * target
    for num in nums:
        for total in range(num, target + 1):
            ways[total] += ways[total - num]
    return ways[target]


def stops_early(nums, target):
    """First attempt 2: leave the inner loop at the first number that is too large."""
    ways = [1] + [0] * target
    for total in range(1, target + 1):
        for num in nums:
            if num > total:
                break
            ways[total] += ways[total - num]
    return ways[target]


def trace(nums, target):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def combinationSum4(self, nums: list[int], target: int) -> int:
            ways = [0] * (target + 1)
            ways[0] = 1
            seqs = [[()]] + [[] for _ in range(target)]                 # display only: the sequences themselves
            rec('start', ways=ways[:], total=0, num=None, seqs=[()], new=0)
            for total in range(1, target + 1):
                for num in nums:
                    was = ways[total]                                   # display only
                    if num <= total:
                        ways[total] += ways[total - num]
                        fresh = [s + (num,) for s in seqs[total - num]]   # display only
                        seqs[total] = seqs[total] + fresh               # display only
                        assert len(seqs[total]) == len(set(seqs[total])) == ways[total]
                        rec('add', ways=ways[:], total=total, num=num, was=was, seqs=seqs[total][:], new=len(fresh))
                    else:                                               # display only
                        rec('skip', ways=ways[:], total=total, num=num, was=was, seqs=seqs[total][:], new=0)
            rec('done', ways=ways[:], total=target, num=None, seqs=seqs[target][:], new=0)
            return ways[target]

    assert Solution().combinationSum4(nums, target) == plain_solution(nums, target)
    return events


def n_ways(k):
    return f"{k} way{'' if k == 1 else 's'}"


def words(e, notes):
    k, t, num = e['kind'], e['total'], e['num']
    if k == 'start':
        return "There is 1 way to make 0, so the first box starts at 1.", notes['start'], KEY
    if k == 'done':
        return f"There are {n_ways(e['ways'][t])} to make {t}.", notes['done'], END
    note = notes.get((t, num))
    if k == 'skip':
        return f"Total {t}: {num} is too large. Skip it.", note or '', KEY if note else QUICK * 2
    left, got = t - num, e['ways'][t] - e['was']
    if not got:
        cap = f"Total {t}, last number {num}: that leaves {left}, which can't be made. Nothing to add."
    else:
        cap = (f"Total {t}, last number {num}: that leaves {left}, which has {n_ways(got)}. "
               + (f"{e['was']} plus {got} is {e['ways'][t]}." if e['was'] else f"So {t} has {got} now."))
    return cap, note or '', KEY if note else STEP if got else 0.9


def build(nums, target, subtitle, notes):
    sc = Scene('#377 Combination Sum IV: which number comes last?', subtitle, side_width=300, height=600)
    legend = [(ACTIVE, 'total being counted'), (style('window')[1], 'what is left before it'), (style('good')[1], 'new ways, or the answer')]
    for e in trace(nums, target):
        k, t, num = e['kind'], e['total'], e['num']
        st = {(0, c): 'plain' if c < t or k in ('start', 'done') and c <= t else 'muted' for c in range(target + 1)}
        links, rings = [], []
        if k in ('start', 'done'):
            st[(0, t)] = 'good'
        else:
            st[(0, t)] = 'active'
            rings = [((0, t), ACTIVE)]
        if k == 'add':
            left, got = t - num, e['ways'][t] - e['was']
            st[(0, left)] = 'window' if got else 'bad'
            links = [dict(src=(0, left), dst=(0, t), lift=-44, label=f'+{got}', cross=not got, color=style('good')[1])]
        cap, sub, hold = words(e, notes)
        table = DPTableView([e['ways']], row_labels=['ways'], col_labels=[str(c) for c in range(target + 1)],
                            styles=st, links=links, rings=rings, max_cell=62, gap=6)
        chips = ChipsView([(str(c), ('bad' if k == 'skip' else 'active') if c == num else None) for c in nums],
                          title='which number is last?', size=17)
        old = len(e['seqs']) - e['new']
        rows = [('+'.join(map(str, s)) or 'nothing', 'new' if i >= old and k == 'add' else '',
                 'good' if (i >= old and k == 'add') or k == 'done' else None) for i, s in enumerate(e['seqs'])]
        sc.frame([chips, table], cap, sub, hold,
                 side=MapView(rows, f'Ways to make {t}', headers=('sequence', ''), empty='none yet'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert plain_solution(NUMS, TARGET) == 7 and plain_solution([9], 3) == 0
    assert loops_swapped(NUMS, TARGET) == 4 and loops_swapped([9], 3) == 0
    assert stops_early(NUMS, TARGET) == 7 and stops_early([9], 3) == 0       # it passes both of LeetCode's examples
    assert plain_solution(*HARD1) == 6 and loops_swapped(*HARD1) == 3
    assert plain_solution(*HARD2) == 6 and stops_early(*HARD2) == 1
    return [
        (build(*HARD1, 'Hard example: numbers 2, 3 and 5, target 8. The same numbers in another order count again. Answer 6.', NOTES1),
         "The two loops can't be swapped. With the numbers on the outside, as in Coin Change II, every handful is counted "
         "only once and this answers 3. The answer is 6."),
        (build(*HARD2, 'Hard example: numbers 4, 1 and 3, target 5. The largest number comes first. Answer 6.', NOTES2),
         "The list isn't sorted. Leaving the inner loop at the first number that's too large passes both of LeetCode's "
         "examples, but it answers 1 here. The answer is 6."),
    ]


def main():
    args = cli()
    sc = build(NUMS, TARGET, 'nums = [1, 2, 3], target = 4. A different order counts as a different way.', MAIN_NOTES)
    finish(sc, 377, "Watch total 3: the ways that end with a 1 are simply the ways to make 2, with a 1 added at the end.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
