#!/usr/bin/env python3
"""#462 Minimum Moves to Equal Array Elements II: sort, then pair up the two ends and add up the distances.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. Each pair is a bar on the number line. The orange line is a
place where the two could meet.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 10, 2, 9]                                    # LeetCode example 2
SAMPLES = [([1, 2, 3], 2), (MAIN, 16)]

# Notes are keyed by the kind, or by (kind, number of the pair), and hold the frame.
NOTES_MAIN = {
    'start': "Think of four people on a street who want to meet, with as few steps as possible.",
    ('meet', 1): "One of them walks less and the other one more. Together, it's always 9.",
    ('pair', 2): "Every place between 2 and 9 is also between 1 and 10. So the first pair doesn't mind.",
    'gap': "That's why we never have to choose one. The number in the middle of a sorted list is called the median.",
}
# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
HARD_MEAN = [4, 2, 60, 3, 5]                            # 1) meet at the average
NOTES_MEAN = {
    'try': "The 60 pulls the average up, and now all the others have to walk.",
    ('pair', 1): "The 60 costs the same wherever it meets the 2 in between. So it can't pull the target toward itself.",
    'done': "The average costs 88, and the median costs 60.",
}
HARD_ORDER = [9, 8, 1, 10, 7]                           # 2) take the middle of the unsorted list
NOTES_ORDER = {
    'try': "Four of the five numbers are far away from it. In an unsorted list, the middle position means nothing.",
    'sort': "Now the middle position belongs to 8, and it has two numbers on each side.",
    'done': "That's 11 instead of 30, because we sorted first.",
}


def cost(nums, target):
    return sum(abs(x - target) for x in nums)


def average(nums):
    """First attempt: everybody meets at the average."""
    return sum(nums) // len(nums)


def middle_position(nums):
    """First attempt: the middle of the list, without sorting."""
    return nums[len(nums) // 2]


def fewest(nums):
    """Every target, straight from the statement."""
    return min(cost(nums, t) for t in range(min(nums), max(nums) + 1))


def trace(numbers, guess):
    events, bars = [], []

    def rec(kind, **kw):
        events.append(dict(dict(kind=kind, nums=nums[:], bars=bars[:], lo=None, hi=None, moves=0, spot=None), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minMoves2(self, nums: list[int]) -> int:
            nums.sort()
            rec('sort', lo=0, hi=len(nums) - 1)
            lo, hi = 0, len(nums) - 1
            moves = 0
            while lo < hi:
                moves += nums[hi] - nums[lo]
                bars.append((nums[lo], nums[hi]))
                rec('pair', lo=lo, hi=hi, moves=moves)
                a, b = nums[lo], nums[hi]                                       # display only
                if len(bars) == 1:
                    for spot in (a + (b - a) // 4, b - (b - a) // 4):
                        rec('meet', lo=lo, hi=hi, moves=moves, spot=spot)
                lo += 1
                hi -= 1
            if lo == hi:                                                        # display only
                rec('left', lo=lo, hi=hi, moves=moves)
            else:
                rec('gap', lo=lo, hi=hi, moves=moves)
            rec('done', lo=lo, hi=hi, moves=moves)
            return moves

    nums = numbers[:]
    rec('start')
    if guess is not None:
        rec('try', spot=guess)
    assert Solution().minMoves2(nums) == fewest(numbers)
    return events


def words(e, notes, start, name, met):
    k, a, n = e['kind'], e['nums'], len(e['bars'])
    note = notes.get((k, n), notes.get(k, ''))
    hold = KEY if note else STEP + .4
    if k == 'start':
        return start, note, KEY
    if k == 'try':
        way = ' + '.join(str(abs(x - e['spot'])) for x in a)
        return f"{name} is {e['spot']}. Meeting there takes {way} = {cost(a, e['spot'])} moves.", note, KEY
    if k == 'sort':
        return "Sort the numbers first, so the two ends are easy to find.", note, hold
    if k == 'left':
        return f"The {a[e['lo']]} is left over in the middle. It's the target, so it doesn't move at all.", note, KEY
    if k == 'gap':
        return f"The pointers have passed each other. Any target from {a[e['hi']]} to {a[e['lo']]} suits all the pairs.", note, KEY
    if k == 'done':
        return f"The answer is {e['moves']} moves.", note, END
    x, y = a[e['lo']], a[e['hi']]
    if k == 'pair':
        end = f"so that's {y - x} moves" if n == 1 else f"so {e['moves'] - (y - x)} + {y - x} = {e['moves']} moves so far"
        return f"{x} and {y} are a pair. They're {y - x} apart, {end}.", note, KEY if note or n == 1 else hold
    s = e['spot']
    if note:
        note = '' if 'meet' not in met else note
    lead = "Say they meet" if 'meet' not in met else "Or they meet"
    met.add('meet')
    return f"{lead} at {s}. Then {x} needs {s - x} moves, and {y} needs {y - s}. That's {y - x}.", note, KEY if note else STEP + .8


def build(numbers, subtitle, notes, start, guess=None, name=''):
    sc = Scene('#462 Minimum Moves II: pair up the ends', subtitle, side_width=210, height=640)
    legend = [(ACTIVE, 'this pair, and where it could meet'), (style('window')[1], 'earlier pairs'), (style('good')[1], 'best targets')]
    met, low, high = set(), min(numbers), max(numbers)
    for e in trace(numbers, guess):
        k, a, lo, hi = e['kind'], e['nums'], e['lo'], e['hi']
        cap, sub, hold = words(e, notes, start, name, met)
        n = len(e['bars'])
        looks = {i: 'window' for i in range(len(a)) if n and (i < n or i >= len(a) - n)}
        if k in ('pair', 'meet'):
            looks |= {lo: 'active', hi: 'active'}
        if k in ('left', 'gap', 'done'):
            looks |= {lo: 'good', hi: 'good'}
        if k == 'try' and name.startswith('The middle'):
            looks[len(a) // 2] = 'bad'
        bars = [(x, y, str(y - x), 'active' if i == n - 1 and k in ('pair', 'meet') else 'window') for i, (x, y) in enumerate(e['bars'])]
        if k in ('left', 'gap', 'done') and n:
            t = sorted(a)
            bars.append((t[(len(t) - 1) // 2], t[len(t) // 2], '', 'good'))
        rows = [('pairs', n), ('moves', e['moves'], 'good')]
        sc.frame([ArrayView(a, styles=looks, pointers={} if lo is None else {'lo': lo, 'hi': hi}, title='nums', cell=52),
                  IntervalView(bars, lo=low, hi=high, title='On the number line', marker=e['spot'])],
                 cap, sub, hold, side=MapView(rows, 'Count', ('', '')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for a, want in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert cost(a, average(a)) == cost(a, middle_position(a)) == want == fewest(a)
    assert cost(HARD_MEAN, average(HARD_MEAN)) == 88 and fewest(HARD_MEAN) == 60
    assert cost(HARD_ORDER, middle_position(HARD_ORDER)) == 30 and fewest(HARD_ORDER) == 11
    return [
        (build(HARD_MEAN, 'Hard example: one number is far away. nums = [4,2,60,3,5]. Answer: 60.', NOTES_MEAN,
               "Four numbers are close together, and one is far away.", average(HARD_MEAN), 'The average, rounded down,'),
         "Meeting at the average gives the right answer for both of LeetCode's examples. Here, the 60 pulls the average up to 14, and you'd return 88. The right answer is 60."),
        (build(HARD_ORDER, 'Hard example: the wrong middle. nums = [9,8,1,10,7]. Answer: 11.', NOTES_ORDER,
               "The numbers aren't sorted, and a 1 sits in the middle.", middle_position(HARD_ORDER), 'The middle of the unsorted list'),
         "Somebody remembers that the target is the median and takes the element in the middle, but forgets to sort. Both of LeetCode's examples pass. Here, you'd return 30 instead of 11."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'nums = [1,10,2,9]. One move changes one number by 1.', NOTES_MAIN, "We want to make all four numbers equal, but we don't know at which value.")
    finish(sc, 462, "Watch the pair 1 and 10: wherever they meet, they need 9 moves together. The pair 2 and 9 lies inside, so one place suits both.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
