#!/usr/bin/env python3
"""#238 Product of Array Except Self: everything to the left, times everything to the right.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 2, 3, 4]                                              # LeetCode example 1
SAMPLES = [(MAIN, [24, 12, 8, 6]), ([-1, 1, 0, -3, 3], [0, 0, 9, 0, 0])]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, index), or by the kind alone, and hold the frame.
# 1) Dividing the total, with a repair for a zero.
HARD_ZEROS = [2, 0, -3, 0, 5]
NOTES_ZEROS = {
    'start': "Two zeros. Whichever number you leave out, at least one zero stays.",
    ('left', 2): "From here on, there's a zero on the left, so all of these are 0.",
    ('use', 1): "Position 1 is a zero itself. But the other zero is to the right of it, so the answer is still 0.",
    'done': "Divide by hand and repair the zeros, and you'd return -30 at the two zeros.",
}
# 2) Leaving out by value, and not by position.
HARD_TWINS = [2, 3, 2, 4, 3]
NOTES_TWINS = {
    'start': "The 2 is there twice, and so is the 3. Leaving out one 2 doesn't mean leaving out both.",
    ('use', 2): "The other 2 is on the left side, so it's included. Only this one position is left out.",
    ('use', 0): "And here, the other 2 is on the right side. It's included as well.",
    'done': "Leave out every number that's equal, and you'd return 36, 16, 36, 36, 16.",
}


def by_multiplying(nums):
    """The slow, certain answer: multiply all the others, position by position."""
    return [math.prod(nums[:i] + nums[i + 1:]) for i in range(len(nums))]


def divide_and_repair(nums):
    """First attempt 1: divide the total. At a zero, use the product of the numbers that aren't zero."""
    total, rest = math.prod(nums), math.prod(x for x in nums if x)
    return [total // x if x else rest for x in nums]


def by_value(nums):
    """First attempt 2: multiply everything that isn't equal to this number."""
    return [math.prod(x for x in nums if x != y) for y in nums]


def trace(nums):
    events = []
    want = by_multiplying(nums)
    st = dict(result=[], suffix=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, result=list(st['result']), suffix=st['suffix'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def productExceptSelf(self, nums):
            n = len(nums)
            result = [1] * n
            st['result'] = result                                # display only
            rec('start')
            for i in range(1, n):
                result[i] = result[i - 1] * nums[i - 1]
                rec('left', i=i)
            suffix = 1
            st['suffix'] = suffix                                # display only
            rec('turn')
            for i in range(n - 1, -1, -1):
                before = result[i]                               # display only
                result[i] *= suffix
                rec('use', i=i, before=before)
                suffix *= nums[i]
                st['suffix'] = suffix                            # display only
                rec('grow', i=i)
            rec('done')
            return result

    assert Solution().productExceptSelf(nums) == want
    return events


def words(e, nums, note):
    k, i, r, n = e['kind'], e.get('i'), e['result'], len(nums)
    if k == 'start':
        return ("Each answer is everything to its left, times everything to its right.",
                note or "Start with 1 everywhere. Nothing is to the left of position 0, and 1 changes nothing.", KEY)
    if k == 'left':
        return (f"Left of position {i}: {r[i - 1]} times {nums[i - 1]} is {r[i]}.",
                note or ("Take the product from the position before, and multiply in one more number." if i <= 2 else ''), KEY if note or i == 2 else STEP)
    if k == 'turn':
        return "The left sides are done. Now walk back from the right.", "The right side only needs one number. It starts at 1, because nothing is to the right of the last position.", KEY
    if k == 'use':
        return (f"Position {i}: {e['before']} from the left, times {e['suffix']} from the right, is {r[i]}.",
                note or (f"The {nums[i]} itself isn't in either of them." if i in (n - 1, n - 2) else ''), KEY if note or i == n - 2 else STEP)
    if k == 'grow':
        if i == 0:
            return "The right product would cover the whole list now. Nobody needs it anymore.", '', 1.0
        return (f"Only now does the {nums[i]} join the right product: it's {e['suffix']}.",
                note or ("Do this one line earlier, and every answer would contain its own number." if i == n - 1 else ''), KEY if i == n - 1 else 1.1)
    return f"Finished: {', '.join(map(str, r))}.", note or "Two walks, no division, and one extra number.", END


def build(nums, subtitle, notes=None):
    n = len(nums)
    sc = Scene('#238 Product of Array Except Self: left side times right side', subtitle, side_width=230)
    notes = notes or {}
    legend = [(ACTIVE, 'this position'), (style('window')[1], 'left of it'), (style('gold')[1], 'right of it'), (style('good')[1], 'finished')]
    for e in trace(nums):
        k, i = e['kind'], e.get('i')
        note = notes.get((k, i), notes.get(k, ''))
        cells, res, rows = {}, {}, []
        if k in ('left', 'use'):
            cells = {x: 'window' for x in range(i)}
            cells[i] = 'active'
            res = {x: 'window' for x in range(1, i)}
            res[i] = 'active'
        if k == 'use':
            cells.update({x: 'gold' for x in range(i + 1, n)})
            res = {x: 'good' for x in range(i, n)}
            rows = [('left', str(e['before']), 'window'), ('right', str(e['suffix']), 'gold'), ('together', str(e['result'][i]), 'good')]
        if k == 'grow':
            cells = {x: 'gold' for x in range(i, n)}
            res = {x: 'good' for x in range(i, n)}
            rows = [('right', str(e['suffix']), 'gold')]
        if k == 'turn':
            rows = [('right', str(e['suffix']), 'gold')]
        if k == 'left':
            rows = [('left', str(e['result'][i]), 'window')]
        if k == 'done':
            res = {x: 'good' for x in range(n)}
        cap, sub, hold = words(e, nums, note)
        sc.frame([ArrayView(nums, cells, {'here': i} if i is not None else {}, title='nums  '),
                  ArrayView(e['result'], res, title='result', indices=False)], cap, sub, hold,
                 side=MapView(rows, 'Product', headers=('side', 'value'), empty='(finished)' if k == 'done' else '(nothing yet)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_multiplying(nums) == divide_and_repair(nums) == by_value(nums) == want
    assert by_multiplying(HARD_ZEROS) == [0] * 5 and divide_and_repair(HARD_ZEROS) == [0, -30, 0, -30, 0]
    assert by_multiplying(HARD_TWINS) == [72, 48, 72, 36, 48] and by_value(HARD_TWINS) == [36, 16, 36, 36, 16]
    return [
        (build(HARD_ZEROS, 'Hard example: nums = [2,0,-3,0,5]. Two zeros. Answer: five zeros.', NOTES_ZEROS),
         "Multiply everything, divide by each number, and at a zero, use the product of the others that aren't zero. That passes both of LeetCode's examples, "
         "even if division weren't forbidden. With two zeros, you'd return -30 at each of them. The right answer is 0 everywhere."),
        (build(HARD_TWINS, 'Hard example: nums = [2,3,2,4,3]. Two numbers appear twice. Answer: [72,48,72,36,48].', NOTES_TWINS),
         "Multiply everything that isn't equal to the current number. That passes both of LeetCode's examples, because all the numbers there are different. "
         "Here both 2s would be left out at once, and you'd return 36 where it should be 72. You leave out a position, not a value."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = [1,2,3,4]')
    finish(sc, 238, "Watch the order on the way back: first use the right product, and only then multiply this number into it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
