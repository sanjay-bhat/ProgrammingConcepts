#!/usr/bin/env python3
"""#442 Find All Duplicates in an Array: every number has its own place, and a minus sign is the tick.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [4, 3, 2, 7, 8, 2, 3, 1]                                  # LeetCode example 1
SAMPLES = [(MAIN, [2, 3]), ([1, 1, 2], [1]), ([1], [])]

# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# Notes are keyed by (kind of step, place that's being read), or by the kind alone, and hold the frame.
# 1) Forgetting abs when looking for the place: a ticked value sends you to the wrong one.
HARD_SIGN = [2, 1, 1, 2, 5]
NOTES_SIGN = {
    'start': "The first step already ticks the place that's read next. Watch what that does.",
    ('read', 1): "Without abs, we'd go to place -2. In Python, that's no error: it's the last place but one, and the wrong one.",
    ('again', 2): "It works because the 1 before it went to the right place. Without abs, there'd be no tick here.",
    ('again', 3): "This tick is from the very first step, when the other 2 came by. So both duplicates are found.",
    'done': "Leave out abs in the first line, and the ticks end up in the wrong places. You'd return an empty list.",
}
# 2) Using the remainder in place of `- 1`: the largest number ends up in place 0.
HARD_LAST = [5, 2, 5, 1, 3]
NOTES_LAST = {
    'start': "There are five numbers, and the 5 is there twice. Which place belongs to the largest number?",
    ('tick', 0): "The largest number gets the last place. Take the remainder of 5 divided by 5 in place of the minus 1, and it would be place 0.",
    ('again', 2): "Place 4 plus 1 gives the number 5. From place 0, you'd get the number 0, which isn't even in the list.",
    'done': "With the remainder, you'd return 0. None of LeetCode's examples has its largest number twice, so they don't show it.",
}


def by_every_pair(nums):
    """The slow, certain answer."""
    return sorted({x for i, x in enumerate(nums) if x in nums[i + 1:]})


def without_abs(given):
    """First attempt 1: the sign is taken off for the answer, but not for the place."""
    nums, answer = list(given), []
    for num in nums:
        i = num - 1
        if nums[i] < 0:
            answer.append(abs(num))
        else:
            nums[i] = -nums[i]
    return sorted(answer)


def add_n(given):
    """First attempt 2: add n at place `value % n`; more than 2n means twice."""
    nums, n = list(given), len(given)
    for k in range(n):
        nums[nums[k] % n] += n
    return [i for i in range(n) if nums[i] > 2 * n]


def trace(given):
    nums = list(given)
    events = []
    st = dict(k=-1, answer=[])

    def rec(kind, i=None):
        events.append(dict(kind=kind, i=i, k=st['k'], nums=list(nums), answer=list(st['answer'])))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findDuplicates(self, nums: List[int]) -> List[int]:
            answer = []
            st['answer'] = answer                                # display only
            rec('start')

            for num in nums:
                st['k'] += 1                                     # display only
                i = abs(num) - 1
                rec('read', i)

                if nums[i] < 0:
                    answer.append(i + 1)
                    rec('again', i)
                else:
                    nums[i] = -nums[i]
                    rec('tick', i)
            st['k'] = -1                                         # display only
            try:                                                 # so the last step is tied to the return line
                return answer
            finally:
                rec('done')

    assert sorted(Solution().findDuplicates(nums)) == by_every_pair(given)
    return events


def words(e, note, seen):
    kind, k, i, nums = e['kind'], e['k'], e['i'], e['nums']
    if kind == 'start':
        return (f"There are {len(nums)} numbers from 1 to {len(nums)}, and {len(nums)} places. So each number gets a place of its own.",
                note or "When a number comes by, we tick its place with a minus sign.", KEY)
    if kind == 'done':
        got = ' and '.join(map(str, e['answer'])) if e['answer'] else 'nothing'
        free = [j + 1 for j, v in enumerate(nums) if v > 0]
        rest = f"{' and '.join(map(str, free))} never came by, so {'their places have' if len(free) > 1 else 'its place has'} no tick." if free else ''
        return f"The list is done. The answer is {got}.", note or rest, END
    if kind == 'read':
        v = nums[k]
        if v < 0:
            return (f"Place {k} says {v}. Without the sign, that's the number {-v}, so go to place {i}.",
                    note or ("The minus is a tick for the number of this place. It says nothing about the value." if 'signed' not in seen else ''),
                    KEY if note or 'signed' not in seen else STEP)
        return (f"Place {k} holds the number {v}. Go to its place, number {i}.",
                note or ("Counting starts at 0, so each number is one more than its place." if 'read' not in seen else ''), KEY if note else STEP)
    if kind == 'tick':
        cap = f"No tick there yet. So turn the {-nums[i]} into {nums[i]}: the number {i + 1} has been seen."
        if i == k:
            cap = f"That's this very place, and it has no tick. So turn the {-nums[i]} into {nums[i]}."
        return cap, note or ("The value isn't lost. We can still read it without the sign." if 'tick' not in seen else ''), KEY if note or 'tick' not in seen else STEP
    return (f"There's a tick already. So {i + 1} has been here before, and it goes into the answer.", note, KEY)


def build(given, subtitle, notes=None):
    sc = Scene('#442 Find All Duplicates in an Array: a minus sign is the tick', subtitle, side_width=230, height=520)
    notes, seen = notes or {}, set()
    n = len(given)
    legend = [(ACTIVE, 'being read'), (style('good')[1], 'ticked'), (REJECT, 'ticked before')]
    for e in trace(given):
        kind, k, i = e['kind'], e['k'], e['i']
        note = notes.get(kind) or notes.get((kind, k), '')
        styles = {(0, c): 'good' for c, v in enumerate(e['nums']) if v < 0}
        rings, links = [], []
        if k >= 0:
            rings.append(((0, k), ACTIVE))
        if i is not None:
            if kind == 'again':
                styles[(0, i)] = 'bad'
            if i != k:
                links.append(dict(src=(0, k), dst=(0, i), color=REJECT if kind == 'again' else ACTIVE, lift=-52))
        table = DPTableView([e['nums']], row_labels=['list'], col_labels=[f'for {c + 1}' for c in range(n)], styles=styles, rings=rings,
                            links=links, max_cell=62, gap=10)
        cap, sub, hold = words(e, note, seen)
        seen.add(kind)
        if kind == 'read' and e['nums'][k] < 0:
            seen.add('signed')
        ticks = [(str(c + 1), 'good' if e['nums'][c] < 0 else 'muted') for c in range(n)]
        sc.frame([table, ChipsView(ticks, title='Numbers seen so far (green)', size=16)], cap, sub, hold, legend=legend,
                 side=StackView([(str(v), 'bad') for v in e['answer']], 'Answer', note='there twice', empty='(none yet)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_every_pair(nums) == without_abs(nums) == add_n(nums) == want
    assert by_every_pair(HARD_SIGN) == [1, 2] and without_abs(HARD_SIGN) == []
    assert by_every_pair(HARD_LAST) == [5] and add_n(HARD_LAST) == [0]
    return [
        (build(HARD_SIGN, 'Hard example: nums = [2,1,1,2,5]. Ticked places are read again. Answer: [1,2].', NOTES_SIGN),
         "Take off the sign for the answer, but not for the place, and in Python all of LeetCode's examples still pass, because a negative index just counts "
         "from the end. Here, it sends the ticks to the wrong places, and you'd return an empty list. The right answer is 1 and 2."),
        (build(HARD_LAST, 'Hard example: nums = [5,2,5,1,3]. The largest number is there twice. Answer: [5].', NOTES_LAST),
         "Some people use the remainder as the place: the value divided by the length. That passes all of LeetCode's examples. Here, "
         "the 5 is sent to place 0, and you'd return 0. The right answer is 5."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1. The label above a place says which number it stands for.')
    finish(sc, 442, "Watch the second 2 go to its place. There's a minus sign already, so somebody with a 2 was here before.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
