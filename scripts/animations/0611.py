#!/usr/bin/env python3
"""#611 Valid Triangle Number: fix the longest side, and count whole groups of short ones.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
from bisect import bisect_left
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [2, 2, 3, 4]                                              # LeetCode example 1
SAMPLES = [(MAIN, 3), ([4, 2, 3, 4], 4)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, i, j, k), or by 'start' / 'sorted' / 'done', and hold the frame.
# 1) The same two pointers, but nobody sorted the list.
HARD_ORDER = [6, 2, 3, 5, 4]
NOTES_ORDER = {
    'start': "The longest side comes first in this list. What happens if you don't sort?",
    'sorted': "Without this step, you'd test 6 + 2 against the 4, and call that a triangle. The 6 has to be the long side.",
    ('no', 0, 2, 4): "The two short sides lie flat on the long one, end to end. That's a line, and not a triangle.",
    ('no', 0, 1, 3): "Again exactly the same length, so it's only a line.",
    'done': "Leave out the sorting, and you'd count 10. That's every triple there is.",
}
# 2) Fix the two short sides, search the end of the good ones, and forget the zeros.
HARD_ZEROS = [0, 3, 4, 5, 6]
NOTES_ZEROS = {
    'start': "One side has length 0. That's allowed here. But can it be part of a triangle?",
    ('no', 0, 3, 4): "With a 0, the sum is only as long as the other side. That's never more than the longest one.",
    ('no', 0, 1, 2): "Here i skips the 0 every time. With a search instead, each pair with the 0 would count as minus 1.",
    'done': "The search finds the same 4, takes away 1 for each pair with the 0, and returns 0.",
}


def by_testing(nums):
    """The slow, certain answer: test all three pairs of sides for every triple."""
    return sum(a + b > c and a + c > b and b + c > a for a, b, c in itertools.combinations(nums, 3))


def unsorted(nums):
    """First attempt 1: the two pointers on the list as it is."""
    count = 0
    for k in range(len(nums) - 1, 1, -1):
        i, j = 0, k - 1
        while i < j:
            if nums[i] + nums[j] > nums[k]:
                count += j - i
                j -= 1
            else:
                i += 1
    return count


def by_search(nums):
    """First attempt 2: fix the two short sides, search the first side that's too long, and subtract."""
    a = sorted(nums)
    return sum(bisect_left(a, a[i] + a[j]) - j - 1 for i in range(len(a)) for j in range(i + 1, len(a)))


def trace(nums):
    events = []
    st = dict(count=0, got=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, nums=list(nums), count=st['count'], got=list(st['got']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def triangleNumber(self, nums: list[int]) -> int:
            rec('start')
            nums.sort()
            rec('sorted')
            count, n = 0, len(nums)
            for k in range(n - 1, 1, -1):
                i, j = 0, k - 1
                rec('side', i=i, j=j, k=k)
                while i < j:
                    if nums[i] + nums[j] > nums[k]:
                        count += j - i
                        st['count'] = count                     # display only
                        st['got'].append((nums[k], nums[j], nums[i:j]))     # display only
                        rec('yes', i=i, j=j, k=k)
                        j -= 1
                    else:
                        i += 1
                        rec('no', i=i - 1, j=j, k=k)
            try:                                                # so the step is tied to the return line
                return count
            finally:
                rec('done')

    nums = list(nums)
    want = by_testing(nums)
    assert Solution().triangleNumber(nums) == want
    return events


def words(e, note, seen):
    k, a = e['kind'], e['nums']
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return ("Which three of these sides can make a triangle? Count all the ways to pick them.",
                note or "Two short sides must reach further than the long one. Otherwise they can't meet.", KEY if note else 3.0)
    if k == 'sorted':
        return ("Sort the sides. Now the longest one of any three is always on the right.",
                note or "So one comparison is enough: is the sum of the two others larger?", KEY if note else 2.2)
    if k == 'done':
        n = e['count']
        return f"No longest side is left to try. There {'is 1 triangle' if n == 1 else f'are {n} triangles'}.", note, END
    i, j, top = e['i'], e['j'], a[e['k']]
    s = a[i] + a[j]
    if k == 'side':
        return (f"Take {top} as the longest side. The two pointers start at the ends of what's left of it.",
                note or ("i is the shortest side, and j is the longest one that's left." if first else ''), KEY if note else 2.0 if first else 1.3)
    if k == 'yes':
        g = j - i
        if g == 1:
            return f"{a[i]} + {a[j]} is {s}, more than {top}. There's nothing between them, so that's 1 more triangle.", note, KEY if note else 1.7
        return (f"{a[i]} + {a[j]} is {s}, more than {top}. So everything from i up to j works with {a[j]}: {g} more triangles.",
                note or ("The sides in between are at least as long as the one at i. No need to test them." if first else ''), KEY if note or first else 1.8)
    return (f"{a[i]} + {a[j]} is {s}, and that's {'exactly' if s == top else 'less than'} {top}. No triangle, so move i to the right.",
            note or ("j is the longest partner that's left. If that isn't enough, this side can't be saved." if first else ''), KEY if note or first else 1.5)


def build(nums, subtitle, notes=None):
    sc = Scene('#611 Valid Triangle Number: count whole groups at once', subtitle, side_width=250)
    legend = [(style('gold')[1], 'longest side'), (ACTIVE, 'i and j'), (style('good')[1], 'work with j')]
    far = 2 * max(nums)
    seen = set()
    for e in trace(nums):
        k, a = e['kind'], e['nums']
        note = (notes or {}).get((k, e['i'], e['j'], e['k']) if 'i' in e else k, '')
        looks, ptr, bars = {}, {}, []
        if 'i' in e:
            i, j, top = e['i'], e['j'], e['k']
            looks = {x: 'muted' for x in range(len(a)) if x > top}
            looks |= {top: 'gold', j: 'active'}
            looks |= {x: 'good' for x in range(i, j)} if k == 'yes' else {i: 'bad' if k == 'no' else 'active'}
            ptr = {'i': i, 'j': j, 'k': top}
            ok = {'yes': 'good', 'no': 'bad'}.get(k, 'active')
            bars = [(0, a[i], str(a[i]), ok), (a[i], a[i] + a[j], str(a[j]), 'active'), (0, a[top], str(a[top]), 'gold')]
        rows = [(f'{x} and {y}', f"with {', '.join(map(str, z))}", *(['good'] if q == len(e['got']) - 1 and k == 'yes' else [])) for q, (x, y, z) in enumerate(e['got'])]
        cap, sub, hold = words(e, note, seen)
        main = [ArrayView(a, looks, ptr, title='nums', indices=False, cell=52)]
        if bars:
            main.append(IntervalView(bars, 0, far, title='Do the two short ones reach further?'))
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Triangles', headers=('two sides', 'and one of'), empty='(none yet)'),
                 counters={'triangles': e['count']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_testing(nums) == unsorted(nums) == by_search(nums) == want
    assert by_testing(HARD_ORDER) == 7 and unsorted(HARD_ORDER) == 10, (by_testing(HARD_ORDER), unsorted(HARD_ORDER))
    assert by_testing(HARD_ZEROS) == 4 and by_search(HARD_ZEROS) == 0, (by_testing(HARD_ZEROS), by_search(HARD_ZEROS))
    return [
        (build(HARD_ORDER, 'Hard example: nums = [6,2,3,5,4]. Answer: 7.', NOTES_ORDER),
         "Use the two pointers on the list as it is. That passes both of LeetCode's examples, even the second one, which isn't sorted. "
         "But the test only looks at i plus j, so k has to be the longest side. Here you'd count 10 and not 7."),
        (build(HARD_ZEROS, 'Hard example: nums = [0,3,4,5,6]. Answer: 4.', NOTES_ZEROS),
         "Sort, pick the two short sides, search for the first side that's too long, and subtract the places. That passes both examples, because they don't have a 0. "
         "With a 0, the search ends up at or before the second side, and each such pair counts as minus 1. Here you'd return 0, and the right answer is 4."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = [2,2,3,4]')
    finish(sc, 611, "Watch the first comparison: 2 + 3 is enough for the 4, and that settles two triangles at once.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
