#!/usr/bin/env python3
"""#456 132 Pattern: read from the right, and remember the largest middle number.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [-1, 3, 2, 0]                                             # LeetCode example 3
SAMPLES = [([1, 2, 3, 4], False), ([3, 1, 4, 2], True), (MAIN, True)]
# Notes are keyed by (kind of step, position, number taken off), (kind, position) or the kind alone, and hold the frame.
NOTES_MAIN = {
    ('out', 2, 0): "A pair of large and middle is complete. All that's missing is a number before it that's less than 0.",
    ('out', 1, 2): "Being less than 2 is easier than being less than 0. So we can forget the 0.",
}

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# 1) One smallest and one largest number, from the left. The largest may stand before the smallest.
HARD_ORDER = [5, 6, 1, 2, 4]
NOTES_ORDER = {
    'start': "The smallest number is 1, the largest is 6, and 2 and 4 lie in between. But look at the order.",
    ('out', 1, 4): "The 4 has a larger number before it now. So we need a number less than 4 in front of the 6.",
    'none': "Keep only the smallest and the largest number from the left, and you'd say yes at the 2. But the 6 comes before the 1.",
}
# 2) From the left, and starting again whenever there's a new smallest number.
HARD_AGAIN = [6, 8, 2, 3, 7]
NOTES_AGAIN = {
    ('keep', 2): "2 is the smallest number in the list. If you read from the left, you might drop the 6 and the 8 here.",
    ('out', 1, 7): "The 8 takes off three numbers, and the last one is the largest. That's the one we remember.",
    'found': "Start again from the left at the 2, and you'd forget the 6 and the 8 before the 7 comes. You'd say no.",
}


def by_every_three(nums):
    """The slow, certain answer: every choice of three numbers."""
    return any(x < z < y for x, y, z in combinations(nums, 3))


def smallest_and_largest(nums):
    """First attempt 1: is there a number between the smallest and the largest so far?"""
    low = high = nums[0]
    for x in nums:
        if low < x < high:
            return True
        low, high = min(low, x), max(high, x)
    return False


def start_again(nums):
    """First attempt 2: the same, but a new smallest number starts everything again."""
    low = high = nums[0]
    for x in nums:
        if low < x < high:
            return True
        if x < low:
            low = high = x
        high = max(high, x)
    return False


def trace(nums):
    events = []
    st = dict(i=None, middle=None, where=[], large=None, mid=None)

    def rec(kind, **kw):
        events.append({**st, 'where': list(st['where']), 'kind': kind, **kw})

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def find132pattern(self, nums: list[int]) -> bool:
            stack = []
            middle = float('-inf')
            rec('start')

            i = len(nums)                                        # display only
            for x in reversed(nums):
                i -= 1                                           # display only
                st['i'] = i                                      # display only
                rec('look')
                if x < middle:
                    try:                                         # so the last step is tied to the return line
                        return True
                    finally:
                        rec('found')

                while stack and stack[-1] < x:
                    middle = stack.pop()
                    st.update(middle=middle, mid=st['where'].pop(), large=i)  # display only
                    rec('out', gone=middle)
                stack.append(x)
                st['where'].append(i)                            # display only
                rec('keep')
            st['i'] = None                                       # display only
            try:
                return False
            finally:
                rec('none')

    assert Solution().find132pattern(list(nums)) == by_every_three(nums)
    return events


def words(e, nums, note):
    kind, i, where = e['kind'], e['i'], e['where']
    if kind == 'start':
        return "We're looking for small, large, middle, in this order from left to right.", note or "We read from the right. So we meet the middle number first, and the small one comes last.", KEY
    if kind == 'none':
        return "That's the whole list. No number was less than the middle one, so the answer is false.", note, END
    x = nums[i]
    if kind == 'look':
        if e['middle'] is None:
            return f"We read {x}. There's no middle number yet.", note, 1.1
        return f"We read {x}. The best middle number so far is {e['middle']}.", note, 1.3
    if kind == 'found':
        return (f"{x} is less than {e['middle']}. So we have small {x}, large {nums[e['large']]} and middle {e['middle']}. The answer is true.",
                note or "We didn't have to look for the large number again. It's how the middle one got its place.", END)
    if kind == 'out':
        return f"{x} is larger than {e['gone']}, and stands before it. So {e['gone']} is the best middle number now.", note, KEY if note else 1.8
    if len(where) == 1:
        return f"{x} goes on the stack. It could be a middle number, if a larger one comes before it.", note, KEY if note else STEP
    top = nums[where[-2]]
    return f"{x} isn't larger than the {top} on the stack. So both wait for a larger number.", note, KEY if note else STEP


def build(nums, subtitle, notes=None):
    n = len(nums)
    sc = Scene('#456 132 Pattern: small, large, middle', subtitle, height=540, side_width=230)
    notes = notes or {}
    legend = [(ACTIVE, 'we read this'), (style('window')[1], 'on the stack'), (style('gold')[1], 'best middle'), (style('good')[1], 'the pattern')]
    for e in trace(nums):
        kind, i = e['kind'], e['i']
        note = notes.get((kind, i, e['gone'])) if kind == 'out' else notes.get(kind) or notes.get((kind, i))
        cells = {j: 'muted' for j in range(n if i is None else i + 1, n)} if kind not in ('start', 'none') else {}
        if kind == 'none':
            cells = {j: 'muted' for j in range(n)}
        cells.update({j: 'window' for j in e['where']})
        subs = {}
        if e['mid'] is not None:
            cells[e['mid']], subs[e['mid']] = 'gold', 'middle'
        if i is not None:
            cells[i] = 'active'
        if kind == 'found':
            cells.update({i: 'good', e['large']: 'good', e['mid']: 'good'})
            subs = {i: 'small', e['large']: 'large', e['mid']: 'middle'}
        items = [(str(nums[j]), 'active' if kind == 'keep' and j == i else 'window') for j in e['where']]
        cap, sub, hold = words(e, nums, note or '')
        sc.frame([ArrayView(nums, cells, {'here': i} if i is not None else {}, title='nums', cell=78, subs=subs)], cap, sub, hold, legend=legend,
                 side=StackView(items, 'Stack', note='newest on top', empty='(empty)'),
                 counters={'middle': 'none' if e['middle'] is None else e['middle']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_every_three(nums) == smallest_and_largest(nums) == start_again(nums) == want
    assert by_every_three(HARD_ORDER) is False and smallest_and_largest(HARD_ORDER) is True
    assert by_every_three(HARD_AGAIN) is True and start_again(HARD_AGAIN) is False
    return [
        (build(HARD_ORDER, 'Hard example: nums = [5,6,1,2,4]. The largest number comes too early. Answer: false.', NOTES_ORDER),
         "Read from the left, keep the smallest and the largest number, and look for one in between. That passes all three of LeetCode's examples. Here, "
         "the largest stands before the smallest. You'd say true. The right answer is false."),
        (build(HARD_AGAIN, 'Hard example: nums = [6,8,2,3,7]. A new smallest number in between. Answer: true.', NOTES_AGAIN),
         "Read from the left, and start again whenever there's a new smallest number. That passes all three of LeetCode's examples. Here, you'd forget the 6 "
         "and the 8, and they're the ones that go with the 7. You'd say false. The right answer is true."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 3: nums = [-1,3,2,0]', NOTES_MAIN)
    finish(sc, 456, "Watch the middle number: it only ever goes up, until a number comes that's less.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
