#!/usr/bin/env python3
"""#658 Find K Closest Elements: binary search for the start of the window.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 1, 2, 3, 4, 5], 4, -1)                               # LeetCode example 2
SAMPLES = [(([1, 2, 3, 4, 5], 4, 3), [1, 2, 3, 4]), (MAIN, [1, 1, 2, 3])]

# Notes are keyed by (kind of step, mid), or by 'start' / 'done', and hold the frame.
MAIN_NOTES = {
    ('stay', 1): "So start 2 is out as well: it's even further away from x.",
}
# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# 1) Absolute values in the comparison.
HARD_EQUAL = ([1, 1, 2, 2, 2, 2, 2, 3, 3], 3, 3)
NOTES_EQUAL = {
    'start': "There are five 2s in the middle, more than fit into the window. Remember that x is at the right end.",
    ('look', 3): "It's a 2 on both sides. Use absolute values, and that's 1 against 1. It looks like a tie, and you'd stay on the left.",
    ('move', 3): "The minus shows that x is further right than both of them. So the window has to follow.",
    'done': "With absolute values, the window would've stopped at 2, 2, 2.",
}
# 2) Putting the number closest to x into the middle of the window.
HARD_CENTRE = ([0, 8, 9, 10, 11, 20, 30], 4, 11)
NOTES_CENTRE = {
    'start': "11 is in there. Can we just take a window around it?",
    ('stay', 1): "A window around 11 would go from 9 to 20. But 20 is 9 away, and 8 is only 3 away.",
    'done': "All four are on the left, or right at x. A window with 11 in the middle would've been 9, 10, 11, 20.",
}


def by_distance(arr, k, x):
    """The slow, certain answer: sort everything by distance."""
    return sorted(sorted(arr, key=lambda v: (abs(v - x), v))[:k])


def with_abs(arr, k, x):
    """First attempt 1: the same search, with absolute values."""
    left, right = 0, len(arr) - k
    while left < right:
        mid = (left + right) // 2
        if abs(x - arr[mid]) > abs(arr[mid + k] - x):
            left = mid + 1
        else:
            right = mid
    return arr[left:left + k]


def centred(arr, k, x):
    """First attempt 2: find the closest number, and take half of the window on each side."""
    nearest = min(range(len(arr)), key=lambda i: (abs(arr[i] - x), i))
    start = max(0, min(nearest - k // 2, len(arr) - k))
    return arr[start:start + k]


def trace(arr, k, x):
    events = []

    def rec(kind, left, right, mid=None):
        events.append(dict(kind=kind, left=left, right=right, mid=mid))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findClosestElements(self, arr: List[int], k: int, x: int) -> List[int]:
            left = 0
            right = len(arr) - k
            rec('start', left, right)

            while left < right:
                mid = (left + right) // 2
                rec('try', left, right, mid)

                if x - arr[mid] > arr[mid + k] - x:
                    rec('look', left, right, mid)
                    left = mid + 1
                    rec('move', left, right, mid)
                else:
                    rec('look', left, right, mid)
                    right = mid
                    rec('stay', left, right, mid)
            try:                                                 # so the last step is tied to the return line
                return arr[left:left + k]
            finally:
                rec('done', left, right)

    assert Solution().findClosestElements(arr, k, x) == by_distance(arr, k, x)
    return events


def minus(a, b):
    """a - b, written so that it reads well."""
    return f'{a} - {b} = {a - b}' if b >= 0 else f'{a} + {-b} = {a - b}'


def say(v):
    return f'minus {-v}' if v < 0 else str(v)


def words(e, arr, k, x, note, seen):
    kind, mid = e['kind'], e['mid']
    first_time = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return (f"Find the {k} numbers closest to {say(x)}. They're always neighbours, so we only need to know where they begin.",
                note or f"With {len(arr)} numbers, the window can begin anywhere from position 0 to {e['right']}.", KEY)
    if kind == 'done':
        got = arr[e['left']:e['left'] + k]
        return f"Only one start is left, position {e['left']}. The answer is {', '.join(say(v) for v in got)}.", note, END
    a, b = arr[mid], arr[mid + k]
    if kind == 'try':
        return f"Try the start in the middle, position {mid}.", note or ("What would change if we pushed this window one place to the right?" if first_time else ''), KEY if note or first_time else 1.3
    if kind == 'look':
        return (f"We'd lose the first number, {say(a)}, and gain the one behind the window, {say(b)}.",
                note or f"x minus the first is {say(x - a)}, and the second minus x is {say(b - x)}.", KEY if note else 2.4)
    if kind == 'move':
        return (f"The one we'd lose is further away. So the window has to go right, past position {mid}.", note or ("The starts further left are out as well." if first_time else ''), KEY if note or first_time else STEP)
    tie = x - a == b - x
    text = "It's a tie, and the smaller number wins. So the window doesn't move right." if tie else "The one we'd gain isn't closer. So the window doesn't move right."
    return text, note or ("All the starts further right are out." if first_time else ''), KEY if note or first_time else STEP


def build(case, subtitle, notes=None):
    arr, k, x = case
    sc = Scene('#658 Find K Closest Elements: where does the window begin?', subtitle, height=500)
    legend = [(ACTIVE, 'would be lost'), (style('gold')[1], 'would be gained'), (style('window')[1], 'window'), (style('good')[1], 'answer')]
    seen = set()
    for e in trace(arr, k, x):
        kind, mid, left, right = e['kind'], e['mid'], e['left'], e['right']
        note = (notes or {}).get(kind if mid is None else (kind, mid), '')
        looks = {i: 'muted' for i in range(len(arr)) if i < left or i >= right + k}
        pointers, window, lines = {'left': left, 'right': right}, None, ['']
        if kind == 'done':
            window = (left, left + k - 1)
            looks.update({i: 'good' for i in range(left, left + k)})
            pointers = {'start': left}
        elif kind in ('try', 'look'):
            pointers['mid'] = mid
            window = (mid, mid + k - 1)
            looks.update({i: 'window' for i in range(mid, mid + k)})
        if kind in ('look', 'move', 'stay'):
            looks[mid], looks[mid + k] = 'active', 'gold'
            lines = [f'x - lost   =  {minus(x, arr[mid])}', f'gained - x =  {minus(arr[mid + k], x)}']
        cap, sub, hold = words(e, arr, k, x, note, seen)
        row = ArrayView(arr, styles=looks, pointers=pointers, window=window)
        sc.frame([row, TextView(lines)] if lines != [''] else row, cap, sub, hold, counters={'k': k, 'x': x}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_distance(*case) == with_abs(*case) == centred(*case) == want
    assert by_distance(*HARD_EQUAL) == [2, 3, 3] and with_abs(*HARD_EQUAL) == [2, 2, 2]
    assert by_distance(*HARD_CENTRE) == [8, 9, 10, 11] and centred(*HARD_CENTRE) == [9, 10, 11, 20]
    return [
        (build(HARD_EQUAL, 'Hard example: arr = [1,1,2,2,2,2,2,3,3], k = 3, x = 3. Equal numbers. Answer: [2,3,3].', NOTES_EQUAL),
         "Compare the two distances as absolute values. That passes both of LeetCode's examples. Here, the number we'd lose and the one we'd gain "
         "are both 2, so it looks like a tie. You'd return 2, 2, 2. The right answer is 2, 3, 3."),
        (build(HARD_CENTRE, 'Hard example: arr = [0,8,9,10,11,20,30], k = 4, x = 11. Uneven gaps. Answer: [8,9,10,11].', NOTES_CENTRE),
         "Find x, and take half of the numbers on each side. That passes both of LeetCode's examples. Here, the gap to the right of x is much "
         "wider, and you'd return 9, 10, 11, 20. The right answer is 8, 9, 10, 11."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: arr = [1,1,2,3,4,5], k = 4, x = -1', MAIN_NOTES)
    finish(sc, 658, "Watch the two coloured numbers at the edges. They're the only ones that change when the window moves, so comparing them is enough.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
