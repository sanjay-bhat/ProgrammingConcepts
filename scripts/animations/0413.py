#!/usr/bin/env python3
"""#413 Arithmetic Slices: count the pieces that end at each number, and add the counts up.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The pieces in the side panel are
built beside the counters by the same steps, and their number is checked
against the counters at every step.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = [1, 2, 3, 4, 8, 9, 10]                             # LeetCode's 1, 2, 3, 4, then a jump: 4

# Notes are keyed by (kind, position) or by a kind of step; they replace the second line and hold the frame.
MAIN_NOTES = {
    'start': "Every piece ends somewhere. So at each number, count the pieces that end exactly there.",
    ('same', 3): "1, 2, 3 grows to 1, 2, 3, 4, and 2, 3, 4 is new. That's always one more than at the number before.",
    ('break', 4): "Any piece that ends at the 8 would contain this jump, so there are none.",
    ('same', 6): "The count starts from 0 again, so it's 1 here. The first four numbers have nothing to do with it any more.",
    'done': "One walk along the list and two counters.",
}
# Hard examples (interactive page only), each breaking first attempts that pass both of LeetCode's examples.
# 1) Two stretches share the 7. Cutting the list into separate parts answers 4.
HARD1 = [1, 3, 5, 7, 4, 1, -2]
NOTES1 = {
    'start': "It goes up by 2 as far as the 7, and then down by 3. The 7 belongs to both stretches.",
    ('break', 4): "The step changed. But the step from 7 to 4 may be the first one of a new piece.",
    ('same', 5): "Here it is: 7, 4, 1. It starts with the last number of the stretch before. Cut the list after the 7, and it's lost.",
    ('same', 6): "Again one longer piece and one new one. The longer one starts at the 7 as well.",
    'done': "Cutting the list into separate stretches answers 4, because both pieces that start at the 7 are missing.",
}
# 2) Equal numbers, then a turn. Never setting the counter back answers 10. Ignoring the direction answers 9.
HARD2 = [7, 7, 7, 7, 9, 8, 7, 8, 9]
NOTES2 = {
    'start': "Four equal numbers, and later the path goes down and up again by the same amount.",
    ('same', 2): "A step of 0 is a step like any other. Equal numbers count.",
    ('break', 4): "Back to 0. Without this, the 2 would live on and spoil every count that follows.",
    ('same', 6): "This is 1, not 3. The equal numbers from the beginning are out of the picture.",
    ('break', 7): "Both steps have the size 1, but one goes down and one goes up. 8, 7, 8 isn't a piece.",
    'done': "Never setting the counter back answers 10. Comparing only the size of the steps answers 9.",
}


def separate_parts(nums):
    """First attempt 1: cut the list into stretches with equal steps and use the formula on each."""
    total = i = 0
    while i + 1 < len(nums):
        j = i + 1
        while j + 1 < len(nums) and nums[j + 1] - nums[j] == nums[i + 1] - nums[i]:
            j += 1
        k = j - i + 1
        total += (k - 1) * (k - 2) // 2
        i = j + 1                                  # the fault: the next stretch may start at j
    return total


def never_back_to_zero(nums):
    """First attempt 2: no else branch."""
    total = run = 0
    for i in range(2, len(nums)):
        if nums[i] - nums[i - 1] == nums[i - 1] - nums[i - 2]:
            run += 1
            total += run
    return total


def ignores_direction(nums):
    """First attempt 3: compare only how large the steps are."""
    total = run = 0
    for i in range(2, len(nums)):
        run = run + 1 if abs(nums[i] - nums[i - 1]) == abs(nums[i - 1] - nums[i - 2]) else 0
        total += run
    return total


def trace(nums):
    events, ends = [], [None] * len(nums)

    def rec(kind, **kw):
        events.append(dict(kind=kind, ends=ends[:], pieces=pieces[:], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numberOfArithmeticSlices(self, nums: list[int]) -> int:
            nonlocal pieces
            total = 0
            run = 0
            rec('start', i=None, run=run, total=total, here=[])
            here = []                                                  # display only: the pieces that end here
            for i in range(2, len(nums)):
                rec('look', i=i, run=run, total=total, here=[])
                if nums[i] - nums[i - 1] == nums[i - 1] - nums[i - 2]:
                    run += 1
                    here = [(a, i) for a, _ in here] + [(i - 2, i)]    # display only
                    ends[i] = run                                      # display only
                    pieces = pieces + here                             # display only
                    total += run
                    assert len(here) == run and len(pieces) == total   # the panel never disagrees with the counters
                    rec('same', i=i, run=run, total=total, here=here)
                else:
                    run = 0
                    here = []                                          # display only
                    ends[i] = 0                                        # display only
                    rec('break', i=i, run=run, total=total, here=[])
            rec('done', i=None, run=run, total=total, here=[])
            return total

    pieces = []
    events.append(Solution().numberOfArithmeticSlices(nums))
    return events


def signed(d):
    return f'+{d}' if d > 0 else str(d).replace('-', '−')


def words(e, nums, notes):
    k, i, run, total = e['kind'], e['i'], e['run'], e['total']
    if k == 'start':
        return "A piece needs three numbers, so the first one can end at the third number.", notes['start'], KEY
    if k == 'done':
        return f"All the counts add up to {total}.", notes['done'], END
    now, before = nums[i] - nums[i - 1], nums[i - 1] - nums[i - 2]
    if k == 'look':
        return f"At {nums[i]}: the step to it is {signed(now)}, and the step before that was {signed(before)}.", '', 1.0
    note = notes.get((k, i))
    if k == 'break':
        return "Different steps, so no piece ends here. The count goes back to 0.", note or '', KEY if note else STEP
    ends = '1 piece ends' if run == 1 else f'{run} pieces end'
    return f"The same step, so the count goes up by one: {ends} here. The total is {total}.", note or '', KEY if note else STEP


def build(nums, subtitle, notes):
    sc = Scene('#413 Arithmetic Slices: how many pieces end here?', subtitle, side_width=250, height=470)
    legend = [(ACTIVE, 'number we are at'), (style('window')[1], 'the last two steps'), (style('good')[1], 'same step, or a new piece')]
    n = len(nums)
    show = [str(v).replace('-', '−') for v in nums]
    *events, _ = trace(nums)
    for e in events:
        k, i = e['kind'], e['i']
        steps = [''] + [signed(nums[c] - nums[c - 1]) for c in range(1, n)]
        ends = ['' if v is None else v for v in e['ends']]
        st = {(r, c): 'plain' for r in range(3) for c in range(n)}
        for c in range(n):
            if steps[c] == '':
                st[(1, c)] = 'muted'
            if ends[c] == '':
                st[(2, c)] = 'muted'
        rings = []
        if i is not None:
            st[(0, i)] = 'active'
            rings = [((0, i), ACTIVE)]
            for c in (i - 1, i):
                st[(1, c)] = {'look': 'window', 'same': 'good', 'break': 'bad'}[k]
        if k in ('same', 'break'):
            st[(2, i)] = 'good' if k == 'same' else 'bad'
        if k == 'same':
            for c in range(i - e['run'] - 1, i):                       # the longest piece that ends here
                st[(0, c)] = 'good'
        if k == 'done':
            for c in range(2, n):
                st[(2, c)] = 'good' if ends[c] else 'plain'
        cap, sub, hold = words(e, nums, notes)
        table = DPTableView([show, steps, ends], row_labels=['number', 'step', 'end here'], styles=st, rings=rings,
                            max_cell=58, gap=8)
        old = len(e['pieces']) - len(e['here'])
        rows = [(', '.join(show[c] for c in range(a, b + 1)), 'good' if q >= old else None) for q, (a, b) in enumerate(e['pieces'])]
        size = max([14 - (len(t) > 14) * 2 for t, _ in rows] or [14])
        chips = ChipsView(rows, title='Pieces found', empty='none yet', size=size)
        sc.frame(table, cap, sub, hold, side=chips, counters={'end here': e['run'], 'total': e['total']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    solve = lambda a: trace(a)[-1]
    for wrong in (separate_parts, never_back_to_zero, ignores_direction):    # they all pass LeetCode's two examples
        assert wrong([1, 2, 3, 4]) == 3 == solve([1, 2, 3, 4]) and wrong([1]) == 0 == solve([1])
    assert solve(MAIN) == 4
    assert solve(HARD1) == 6 and separate_parts(HARD1) == 4
    assert solve(HARD2) == 5 and never_back_to_zero(HARD2) == 10 and ignores_direction(HARD2) == 9
    return [
        (build(HARD1, 'Hard example: [1, 3, 5, 7, 4, 1, −2]. One number belongs to two stretches. Answer 6.', NOTES1),
         "The 7 ends one stretch and starts the next. Cutting the list into separate parts passes both of LeetCode's "
         "examples, but it answers 4 here. The answer is 6."),
        (build(HARD2, 'Hard example: [7, 7, 7, 7, 9, 8, 7, 8, 9]. Equal numbers, a break and a turn. Answer 5.', NOTES2),
         "Equal numbers count, a break has to clear the counter, and a turn isn't an equal step. Never clearing the counter "
         "answers 10, and ignoring the direction answers 9. The answer is 5."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'Count the pieces with three or more numbers that always move by the same step.', MAIN_NOTES)
    finish(sc, 413, "Watch the 4: the piece that ended at the 3 grows by one number and a new short one joins it, so the count goes up by exactly one.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
