#!/usr/bin/env python3
"""#1144 Decrease Elements To Make Array Zigzag: two patterns, and only the valleys are cut.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 2, 3]                                                 # LeetCode example 1
SAMPLES = [(MAIN, 2), ([9, 6, 1, 6, 2], 4)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by the place, or by the kind of step, and hold the frame.
# 1) Adding up what each of the two neighbors asks for.
HARD_BOTH = [4, 7, 9, 8, 3]
NOTES_BOTH = {
    'start': "Keep an eye on the 9 in the middle. It's higher than both of its neighbors.",
    2: "To get below the 7, it has to lose 3. To get below the 8, 2 would do. One cut does both, so it's 3 and not 5.",
    'done': "Add up what both neighbors ask for, and you'd return 5.",
}
# 2) Trying only the pattern with the valleys at the even places.
HARD_ODD = [9, 2, 5, 6, 8, 9]
NOTES_ODD = {
    'start': "In both of LeetCode's examples, the even places are as good as the odd ones, or better. Not here.",
    0: "The very first number is expensive if it has to be a valley.",
    1: "At the odd places, the 2 costs nothing. It's a valley already.",
    'done': "Try only the even places, and you'd return 15.",
}


def by_values(nums):
    """The slow, certain answer: for every value a number could have, the lowest cost so far."""
    low, inf = min(nums) - len(nums) - 1, float('inf')
    span = range(low, max(nums) + 1)
    best = {(v, d): (nums[0] - v if v <= nums[0] else inf) for v in span for d in (0, 1)}
    for x in nums[1:]:                                           # d says whether the next step goes up (1) or down (0)
        best = {(v, d): (x - v if v <= x else inf) + min((best[u, 1 - d] for u in span if (u < v) == (1 - d == 1) and u != v), default=inf)
                for v in span for d in (0, 1)}
    return min(best.values())


def first_attempt(nums, add_both=False, even_only=False):
    """The notebook's loop with one common slip switched on."""
    ops = [0, 0]
    for i, x in enumerate(nums):
        costs = [max(0, x - nums[j] + 1) for j in (i - 1, i + 1) if 0 <= j < len(nums)] or [0]
        ops[i % 2] += sum(costs) if add_both else max(costs)
    return ops[0] if even_only else min(ops)


def trace(nums):
    events = []
    want = by_values(nums)

    def rec(kind, ops, **kw):
        events.append(dict(kind=kind, ops=list(ops), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def movesToMakeZigzag(self, nums):
            n = len(nums)
            ops = [0, 0]
            rec('start', ops)
            for i in range(n):
                left  = nums[i - 1] if i > 0 else float('inf')
                right = nums[i + 1] if i + 1 < n else float('inf')
                min_neighbor = min(left, right)
                rec('look', ops, i=i, low=min_neighbor)
                ops[i % 2] += max(0, nums[i] - min_neighbor + 1)
                rec('cut', ops, i=i, low=min_neighbor, cost=max(0, nums[i] - min_neighbor + 1))
            rec('done', ops)
            return min(ops)

    assert Solution().movesToMakeZigzag(nums) == want
    return events


def words(e, nums, note):
    k = e['kind']
    if k == 'start':
        return ('In a zigzag, every second number is a valley. So there are two ways to do it: even places, or odd places.',
                note or 'The peaks stay as they are. Cutting a peak would only make the valleys next to it cost more.', KEY)
    if k == 'done':
        a, b = e['ops']
        cap = f'Both patterns cost {a}, so the answer is {a}.' if a == b else f"Valleys at the even places cost {a}, at the odd places {b}. The answer is {min(a, b)}."
        return cap, note or 'Both rows go up and down now, with as few cuts as possible.', END
    i, low = e['i'], e['low']
    where = 'even' if i % 2 == 0 else 'odd'
    if k == 'look':
        there = [nums[j] for j in (i - 1, i + 1) if 0 <= j < len(nums)]
        around = f"Its only neighbor is {there[0]}." if len(there) == 1 else f"Its neighbors are {there[0]} and {there[1]}."
        end = '' if len(there) == 1 else f' The smaller one is {low}.' if there[0] != there[1] else ''
        return f'Place {i} is {where}, so in the {where} pattern, the {nums[i]} is a valley.', f'{around}{end}', 1.5
    cost = e['cost']
    if not cost:
        return f"The {nums[i]} is lower than {low} already, so it costs nothing.", note, KEY if note else STEP
    return (f"It has to get below {low}, so it goes down to {low - 1}. That's {cost} moves." if cost > 1 else
            f"It has to get below {low}, so it goes down to {low - 1}. That's 1 move.",
            note or ("Equal isn't low enough. That's why there's a plus 1 in the code." if i < 3 else ''), KEY)


def build(nums, subtitle, notes=None):
    n = len(nums)
    sc = Scene('#1144 Decrease Elements To Make Array Zigzag', subtitle, side_width=230)
    legend = [(ACTIVE, 'looking at'), (style('window')[1], 'its neighbors'), (style('good')[1], 'valley'), (style('gold')[1], 'valley that was cut')]
    shown = [[None] * n, [None] * n]                             # the two finished arrays, filled in as we go
    cut = set()
    for e in trace(nums):
        k, i = e['kind'], e.get('i')
        note = (notes or {}).get(i if k == 'cut' else k, '')
        if k == 'cut':
            shown[i % 2][i] = min(nums[i], e['low'] - 1)
            shown[1 - i % 2][i] = nums[i]
            if e['cost']:
                cut.add(i)
        looks = {}
        for r in (0, 1):
            for c in range(n):
                if shown[r][c] is not None and c % 2 == r:
                    looks[r + 1, c] = 'gold' if c in cut else 'good'
        if i is not None:
            for j in (i - 1, i + 1):
                if 0 <= j < n:
                    looks[0, j] = 'window'
            looks[0, i] = 'active'
        table = DPTableView([list(nums), *[list(r) for r in shown]], row_labels=['nums', 'even', 'odd'],
                            col_labels=[str(c) for c in range(n)], styles=looks,
                            rings=[((i % 2 + 1, i), ACTIVE)] if i is not None else (), max_cell=84, gap=8)
        if k == 'done':
            best = min(e['ops'])
        rows = [(name, str(v), *(['good'] if k == 'done' and v == best else ['active'] if k == 'cut' and i % 2 == r else []))
                for r, (name, v) in enumerate(zip(('even', 'odd'), e['ops']))]
        cap, sub, hold = words(e, nums, note)
        sc.frame([table], cap, sub, hold, side=MapView(rows, 'The two patterns', headers=('valleys at', 'moves')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for a, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert by_values(a) == first_attempt(a) == first_attempt(a, add_both=True) == first_attempt(a, even_only=True) == want
    assert by_values(HARD_BOTH) == 3 and first_attempt(HARD_BOTH, add_both=True) == 5
    assert by_values(HARD_ODD) == 4 and first_attempt(HARD_ODD, even_only=True) == 15
    return [
        (build(HARD_BOTH, 'Hard example: nums = [4,7,9,8,3]. One number is too high for both neighbors. Answer: 3.', NOTES_BOTH),
         "Work out what each neighbor asks for, and add it up. That passes both of LeetCode's examples. Here the 9 has to lose 3 to get below the 7, and "
         "2 to get below the 8. But one cut of 3 does both. You'd return 5, and the answer is 3."),
        (build(HARD_ODD, 'Hard example: nums = [9,2,5,6,8,9]. The odd places are the better valleys. Answer: 4.', NOTES_ODD),
         "Make the even places the valleys, and forget about the other pattern. That passes both examples too. Here it costs 15 moves, because the array "
         "starts with a 9. With the valleys at the odd places, it's only 4."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = [1,2,3]')
    finish(sc, 1144, "Watch the two rows below the array: each number is a valley in only one of them, and only there it may be cut.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
