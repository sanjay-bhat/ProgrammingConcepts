#!/usr/bin/env python3
"""#280 Wiggle Sort: look at two neighbors, swap them if they go the wrong way, and never go back.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [3, 5, 2, 1, 6, 4]                                        # LeetCode example 1
SAMPLES = [MAIN, [6, 6, 5, 6, 3, 8]]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, position), or by the kind alone, and hold the frame.
# 1) Sorting, and weaving a lower and an upper half that are split the wrong way.
HARD_ODD = [7, 3, 5, 1, 6, 2, 4]
NOTES_ODD = {
    'start': "There are 7 numbers. The valleys are at 0, 2, 4 and 6, so there's one valley more than there are peaks.",
    ('swap', 4): "We never decide which numbers are the small ones. So an odd length is nothing special here.",
    'done': "Weave 1, 2, 3 with 4, 5, 6, 7, and the last valley asks for a fourth small number. It gets the 4 again, and the 7 is lost.",
}
# 2) A loop that ends one pair too early.
HARD_LAST = [5, 1, 9, 2, 8, 3]
NOTES_LAST = {
    ('swap', 1): "The 5 has just moved here, and it has to move on already.",
    ('swap', 3): "Every single pair has been wrong so far.",
    ('look', 4): "This is the last pair. A loop that ends one position earlier never gets to see it.",
    'done': "Without the last step, the list would end with 5 and 3, and they'd go down.",
}


def goes_up_and_down(before, after):
    """The rule itself, for the check. There are many right orders, so we don't compare with one of them."""
    right = all(after[i] <= after[i + 1] if i % 2 == 0 else after[i] >= after[i + 1] for i in range(len(after) - 1))
    return right and sorted(before) == sorted(after)


def weave_halves(numbers):
    """First attempt 1: sort, then take from the lower half and the upper half in turn. It splits at n // 2."""
    s, half = sorted(numbers), len(numbers) // 2
    return [s[i // 2] if i % 2 == 0 else s[half + i // 2] for i in range(len(s))]


def one_pair_short(numbers):
    """First attempt 2: range(n - 2) instead of range(n - 1)."""
    a = list(numbers)
    for i in range(len(a) - 2):
        if a[i] > a[i + 1] if i % 2 == 0 else a[i] < a[i + 1]:
            a[i], a[i + 1] = a[i + 1], a[i]
    return a


def trace(numbers):
    events = []
    names = [f'n{i}' for i in range(len(numbers))]               # so the picture knows which number moved
    nums = list(numbers)

    def rec(kind, i=None):
        events.append(dict(kind=kind, i=i, nums=list(nums), names=list(names)))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def wiggleSort(self, nums: list[int]) -> None:
            for i in range(len(nums) - 1):
                if i == 0:                                       # display only
                    rec('start')
                wrong = nums[i] > nums[i + 1] if i % 2 == 0 else nums[i] < nums[i + 1]
                rec('look', i)

                if wrong:
                    nums[i], nums[i + 1] = nums[i + 1], nums[i]
                    names[i], names[i + 1] = names[i + 1], names[i]        # display only
                    rec('swap', i)

    Solution().wiggleSort(nums)
    rec('done')
    assert goes_up_and_down(numbers, nums)
    return events


def words(e, note, first):
    kind, i, a = e['kind'], e['i'], e['nums']
    if kind == 'start':
        return "Up, down, up, down: that's how the line should go. Right now, some parts of it go the wrong way.", note or "We look at two neighbors at a time, from left to right.", KEY
    if kind == 'done':
        return "The line goes up and down all the way. Done, after one walk.", note or "It's one of many right orders. LeetCode accepts all of them.", END
    x, y, way = a[i], a[i + 1], 'up' if i % 2 == 0 else 'down'
    if kind == 'look':
        wrong = x > y if i % 2 == 0 else x < y
        goes = 'down' if x > y else 'up'
        if wrong:
            return f"From {x} to {y}, it should go {way}. It goes {goes}, so it's wrong.", note or "We swap the two.", KEY if note or first else STEP
        same = 'stays level, and that counts' if x == y else f'does'
        return f"From {x} to {y}, it should go {way}. It {same}. Nothing to do.", note, KEY if note else STEP
    if i == 0:
        return f"After the swap, it goes {way} from {x} to {y}.", note or "There's nothing before this pair, so nothing can break.", KEY if note else STEP
    what = f"The peak got higher, from {y} to {x}." if i % 2 else f"The valley got lower, from {y} to {x}."
    return f"Swapped. {what} So the pair before it is still right.", note or (f"From {a[i - 1]} to {x}, it still goes {'up' if i % 2 else 'down'}. We never have to go back." if first else ''), KEY if note or first else STEP


def build(numbers, subtitle, notes=None):
    sc = Scene('#280 Wiggle Sort: fix each pair once', subtitle, height=640)
    notes, seen = notes or {}, set()
    low, high, n = min(numbers), max(numbers), len(numbers)
    legend = [(ACTIVE, 'this pair'), (style('good')[1], 'right, and it stays right'), (style('bad')[1], 'goes the wrong way')]
    for e in trace(numbers):
        kind, i, a, names = e['kind'], e['i'], e['nums'], e['names']
        spot = {names[k]: (0.03 + 0.94 * k / (n - 1), (high - a[k]) / (high - low)) for k in range(n)}
        fixed = n - 1 if kind == 'done' else 0 if i is None else i + (kind == 'swap')
        lines = {}
        for k in range(n - 1):
            ok = a[k] <= a[k + 1] if k % 2 == 0 else a[k] >= a[k + 1]
            lines[names[k], names[k + 1]] = ('good' if k < fixed or (k == i and ok) else 'bad' if k == i or kind == 'start' and not ok else None)
        here = {i, i + 1} if i is not None else set()
        look = {k: 'good' if kind == 'done' else 'active' if k in here else 'good' if k < (i or 0) else 'plain' for k in range(n)}
        wrong = kind == 'look' and (a[i] > a[i + 1] if i % 2 == 0 else a[i] < a[i + 1])
        cap, sub, hold = words(e, notes.get((kind, i)) or notes.get(kind, ''), (kind, wrong, i == 0) not in seen)
        seen.add((kind, wrong, i == 0))
        sc.frame([ArrayView(a, look, cell=50),
                  GraphView(spot, list(lines), edge_styles={k: v for k, v in lines.items() if v}, styles={names[k]: s for k, s in look.items()},
                            text={names[k]: a[k] for k in range(n)}, height=255)],
                 cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for numbers in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert goes_up_and_down(numbers, weave_halves(numbers)) and goes_up_and_down(numbers, one_pair_short(numbers))
    assert weave_halves(HARD_ODD) == [1, 4, 2, 5, 3, 6, 4]
    assert one_pair_short(HARD_LAST) == [1, 9, 2, 8, 5, 3] and not goes_up_and_down(HARD_LAST, one_pair_short(HARD_LAST))
    return [
        (build(HARD_ODD, 'Hard example: nums = [7,3,5,1,6,2,4], an odd number of values.', NOTES_ODD),
         "Sort the numbers, split them in the middle, and take from the lower and the upper half in turn. LeetCode's examples have 6 numbers each, and it works. "
         "Here are 7. Split at 7 // 2, and you'd get [1,4,2,5,3,6,4]: the 4 is there twice, and the 7 is gone."),
        (build(HARD_LAST, 'Hard example: nums = [5,1,9,2,8,3]. Every pair is wrong.', NOTES_LAST),
         "End the loop at n - 2 instead of n - 1, and both of LeetCode's examples still come out right, because their last pair happens to be fine. "
         "Here, the 5 is carried all the way to the end. You'd return [1,9,2,8,5,3], and it goes down at the end, where it should go up."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = [3,5,2,1,6,4]')
    finish(sc, 280, "Watch the 6 move to the left. It makes the peak higher, so the pair before it stays right. That's why we never go back.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
