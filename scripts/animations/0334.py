#!/usr/bin/env python3
"""#334 Increasing Triplet Subsequence: keep the first and the second step as low as possible.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [2, 1, 5, 0, 4, 6]                                        # LeetCode example 3
SAMPLES = [([1, 2, 3, 4, 5], True), ([5, 4, 3, 2, 1], False), (MAIN, True)]

# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# Notes are keyed by (kind of step, place in the list), or by the kind alone, and hold the frame.
# 1) `<` in place of `<=`: an equal number passes for a larger one.
HARD_EQUAL = [5, 5, 3, 3, 4, 4]
NOTES_EQUAL = {
    'start': "Every number is here twice. Does an equal number count as a step up?",
    ('first', 1): "Ask 'is it smaller than 5?', and the answer is no. Then this 5 would become second, without anything smaller before it.",
    ('first', 3): "The same trap again: two equal numbers aren't a rising pair.",
    ('second', 5): "4 is at most 4, so it's no third step. With a plain less than, we'd be at 'true' by now.",
    'no': "The longest rise is 3, 4. With less than in place of less or equal, you'd return true.",
}
# 2) Clearing `second` whenever `first` gets smaller.
HARD_RESET = [6, 9, 3, 1, 10]
NOTES_RESET = {
    'start': "The lowest numbers come late here. Do they spoil what we've found before?",
    ('first', 2): "The 9 stands before the 3, so 3 and 9 aren't a pair. But 6 and 9 are, and that's all the 9 promises.",
    ('first', 3): "Again, the 9 stays. Clear it here, and you've thrown away the only useful pair in this list.",
    ('found', 4): "first holds the 1, but the three numbers are 6, 9 and 10. The 6 is long gone, and we never needed it back.",
    'yes': "Clear second at every new first, and the 10 would only become a second step. You'd return false.",
}


def by_every_three(nums):
    """The slow, certain answer."""
    return any(a < b < c for a, b, c in itertools.combinations(nums, 3))


def plain_less(nums):
    """First attempt 1: < in place of <=."""
    first = second = float('inf')
    for num in nums:
        if num < first:
            first = num
        elif num < second:
            second = num
        else:
            return True
    return False


def with_reset(nums):
    """First attempt 2: a new first clears the old second, because it comes too late for it."""
    first = second = float('inf')
    for num in nums:
        if num <= first:
            if num < first:
                second = float('inf')
            first = num
        elif num <= second:
            second = num
        else:
            return True
    return False


def trace(nums):
    events = []
    at = dict(i=None, first=None, second=None, partner=None)     # display only: the places in the list

    def rec(kind, **kw):
        events.append(dict(kind=kind, **at, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def increasingTriplet(self, nums: list[int]) -> bool:
            first = second = float('inf')
            rec('start')

            for num in nums:
                at['i'] = 0 if at['i'] is None else at['i'] + 1  # display only
                rec('look')
                if num <= first:
                    old = at['first']                            # display only
                    first = num
                    at['first'] = at['i']                        # display only
                    rec('first', old=old)
                elif num <= second:
                    old = at['second']                           # display only
                    second = num
                    at.update(second=at['i'], partner=at['first'])               # display only
                    rec('second', old=old)
                else:
                    rec('found')
                    try:                                         # so the last step is tied to the return line
                        return True
                    finally:
                        rec('yes')
            try:
                return False
            finally:
                rec('no')

    assert Solution().increasingTriplet(nums) is by_every_three(nums)
    return events


def words(e, nums, note, seen):
    kind = e['kind']
    v = lambda key: nums[e[key]]
    if kind == 'start':
        return ("We remember two numbers: a first step, and a second step. Both should be as low as possible.",
                note or "The lower a step is, the easier it is to find a higher one after it.", KEY)
    if kind == 'yes':
        return ("The answer is true. We can stop here.", note or "Each number was looked at once, and two variables were enough.", END)
    if kind == 'no':
        return ("The list is over, and nothing was higher than second. The answer is false.", note, END)
    n = nums[e['i']]
    if kind == 'look':
        have = [f"{k} is {v(k)}" if e[k] is not None else f"{k} is still empty" for k in ('first', 'second')]
        return f"The next number is {n}. {have[0][0].upper() + have[0][1:]}, and {have[1]}.", '', 1.5
    if kind == 'first':
        if e['old'] is None:
            return f"{n} is the lowest number so far, so it becomes first.", note, STEP
        old = nums[e['old']]
        cap = f"{n} is lower than {old}, so it becomes first." if n < old else f"{n} is equal to first. That's no step up, so nothing changes."
        if e['second'] is not None and 'stays' not in seen and n < old:
            note = note or f"The {v('second')} stays second. It came after the {v('partner')}, and that's still true."
        return cap, note, KEY if note else STEP
    if kind == 'second':
        if e['old'] is None:
            return (f"{n} is higher than {v('first')}, so it becomes second.",
                    note or f"That's a rising pair: {v('first')}, then {n}. Now anything above {n} would complete it.", KEY)
        old = nums[e['old']]
        if n == old:
            return f"{n} is higher than first, but equal to second. That's no step up.", note, KEY
        return f"{n} is higher than {v('first')}, and lower than {old}. So it's a better second.", note or f"We've lowered the bar: from now on, anything above {n} is enough.", KEY
    return (f"{n} is higher than second, the {v('second')}. That's the third step.",
            note or f"The three are {v('partner')}, {v('second')} and {n}.", KEY)


def build(nums, subtitle, notes=None):
    sc = Scene('#334 Increasing Triplet Subsequence: three steps up', subtitle, side_width=270, height=500)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'this number'), (style('window')[1], 'first'), (style('gold')[1], 'second'), (style('good')[1], 'the three')]
    show = lambda i: '-' if i is None else nums[i]
    for e in trace(nums):
        kind, i = e['kind'], e['i']
        note = notes.get(kind) or notes.get((kind, i), '')
        cells = {j: 'muted' for j in range(0 if i is None else i)}
        if e['first'] is not None:
            cells[e['first']] = 'window'
        if e['second'] is not None:
            cells[e['second']] = 'gold'
        if i is not None and kind not in ('no', 'yes'):
            cells[i] = 'active'
        if kind in ('found', 'yes'):
            cells.update({j: 'good' for j in (e['partner'], e['second'], i)})
        kept = {0: 'window' if e['first'] is not None else 'muted', 1: 'gold' if e['second'] is not None else 'muted'}
        if kind in kept_place:
            kept[kept_place[kind]] = 'active'
        cap, sub, hold = words(e, nums, note, seen)
        if 'stays second' in sub:
            seen.add('stays')
        rows = [('it ends with', str(show(e['second'])), 'gold'), ('before it came', str(show(e['partner'])))] if e['second'] is not None else []
        sc.frame([ArrayView(nums, cells, {'now': i} if i is not None and kind not in ('no', 'yes') else {}, title='nums', cell=60),
                  ArrayView([show(e['first']), show(e['second'])], kept, title='kept', cell=60, indices=False, subs={0: 'first', 1: 'second'})],
                 cap, sub, hold, legend=legend, side=MapView(rows, 'The best rising pair', headers=('', ''), empty='(none yet)'))
    return sc


kept_place = {'first': 0, 'second': 1}


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_every_three(nums) is plain_less(nums) is with_reset(nums) is want
    assert by_every_three(HARD_EQUAL) is False and plain_less(HARD_EQUAL) is True
    assert by_every_three(HARD_RESET) is True and with_reset(HARD_RESET) is False
    return [
        (build(HARD_EQUAL, 'Hard example: nums = [5,5,3,3,4,4]. Equal numbers. Answer: false.', NOTES_EQUAL),
         "Write less than in place of less or equal, and all of LeetCode's examples still pass, because no number is in there twice. "
         "Here, equal numbers would pass for steps up, and you'd return true. The right answer is false."),
        (build(HARD_RESET, 'Hard example: nums = [6,9,3,1,10]. The lowest numbers come late. Answer: true.', NOTES_RESET),
         "When a lower first step arrives, it looks as if the second step no longer fits, so you clear it. That passes all of LeetCode's examples. "
         "Here, it throws away 6 and 9, the only pair that leads to three, and you'd return false. The right answer is true."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 3: nums = [2,1,5,0,4,6]')
    finish(sc, 334, "Watch the 0 arrive. It becomes first, and the 5 stays second, although the 5 comes before the 0. It still has the 1 in front of it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
