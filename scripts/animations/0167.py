#!/usr/bin/env python3
"""#167 Two Sum II: two pointers at the ends of a sorted array. Too small: move
left. Too big: move right. Each move rules one number out for good.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

NUMBERS, TARGET = [2, 7, 11, 15], 9        # LeetCode example 1: answer [1, 2]

# Hard examples (interactive page only), each breaking a plausible first attempt.
# 1) For each number, look its partner up with numbers.index(). The partner of 4 is 4,
#    and index() finds the same 4 again: [4, 4]. Answer [4, 5].
HARD_TWIN, TWIN_TARGET = [1, 2, 3, 4, 4, 9, 56, 90], 8
# 2) Two loops: move right down until the sum isn't too big, then move left up until
#    it isn't too small. After that the sum is too big again, 0 + 11, and nothing moves
#    right any more: no answer. Answer [3, 5].
HARD_AGAIN, AGAIN_TARGET = [-9, -4, 0, 3, 8, 11, 20, 25], 8


class Solution:
    """The notebook's solution (comments dropped), to cross-check the traced run."""
    def twoSum(self, numbers: list[int], target: int) -> list[int]:
        left, right = 0, len(numbers) - 1
        while left < right:
            s = numbers[left] + numbers[right]
            if s == target:
                return [left + 1, right + 1]
            elif s < target:
                left += 1
            else:
                right -= 1
        return []


def look_up(numbers, target):
    """First attempt: find each number's partner with index()."""
    for i, x in enumerate(numbers):
        if target - x in numbers:
            return [i + 1, numbers.index(target - x) + 1]
    return []


def one_side_then_the_other(numbers, target):
    """First attempt: first drop what's too big, then move left, and that's it."""
    left, right = 0, len(numbers) - 1
    while left < right and numbers[left] + numbers[right] > target:
        right -= 1
    while left < right and numbers[left] + numbers[right] < target:
        left += 1
    return [left + 1, right + 1] if left < right and numbers[left] + numbers[right] == target else []


def trace(numbers, target):
    events, log = [], []

    def rec(kind, **kw):
        events.append(dict(kind=kind, left=left, right=right, log=log[:], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    left, right = 0, len(numbers) - 1
    rec('start')
    while left < right:
        s = numbers[left] + numbers[right]
        log.append((left, right, s))                    # display only
        rec('sum', s=s)
        if s == target:
            ans = [left + 1, right + 1]
            rec('found', s=s, ans=ans)
            assert ans == Solution().twoSum(numbers, target)
            return events
        elif s < target:
            left += 1
            rec('left', s=s, gone=left - 1)
        else:
            right -= 1
            rec('right', s=s, gone=right + 1)
    raise AssertionError('LeetCode promises exactly one answer')


def build(numbers, target, subtitle, notes=None):
    notes = notes or {}
    sc = Scene('#167 Two Sum II: squeeze from both ends', subtitle)
    legend = [(ACTIVE, 'left / right'), (style('bad')[1], 'ruled out now'), (style('muted')[1], 'ruled out before'), (style('good')[1], 'the pair')]
    seen = set()
    n = len(numbers)
    for i, e in enumerate(trace(numbers, target)):
        k, L, R = e['kind'], e['left'], e['right']
        styles = {j: 'muted' for j in range(n) if not L <= j <= R}
        styles.update({L: 'good' if k == 'found' else 'active', R: 'good' if k == 'found' else 'active'})
        if k in ('left', 'right'):
            styles[e['gone']] = 'bad'
        a, b = numbers[L], numbers[R]
        if k in ('sum', 'found'):
            sign = '=' if e['s'] == target else ('<' if e['s'] < target else '>')
            line = f"{a} + {show(b)} = {e['s']}   {sign}   target {target}"
        elif k == 'start':
            line = f'target {target}'
        else:
            line = f"{numbers[e['gone']]} is ruled out"
        rows = [(f'{numbers[p]} + {show(numbers[q])}', f"{s}, {'found' if s == target else 'too small' if s < target else 'too big'}",
                 'good' if s == target and k == 'found' else ('active' if j == len(e['log']) - 1 and k == 'sum' else None))
                for j, (p, q, s) in enumerate(e['log'])]
        cap, sub, hold = words(e, numbers, target, k not in seen)
        seen.add(k)
        if (k, len(e['log'])) in notes:
            sub, hold = notes[(k, len(e['log']))], KEY
        elif k == 'found' and k in notes:
            sub = notes[k]
        sc.frame([ArrayView(numbers, styles, {'left': L, 'right': R}, cell=min(66, 462 // n - 6)), TextView([line], size=19)],
                 cap, sub, hold, side=MapView(rows, 'Sums tried', headers=('pair', 'sum'), empty='(none yet)'),
                 legend=legend)
    return sc


def show(x):
    return f'({x})' if x < 0 else str(x)


def words(e, a, target, first):
    k, L, R = e['kind'], e['left'], e['right']
    if k == 'start':
        return (f"Start with the smallest number, {a[L]}, and the largest, {a[R]}.",
                "The array is sorted, so moving left makes the sum bigger, and moving right makes it smaller.", KEY)
    if k == 'sum':
        s = e['s']
        head = f"{a[L]} + {show(a[R])} is {s}"
        if s == target:
            return (head + ", exactly the target.", "", STEP)
        if s < target:
            return (head + ", too small.", f"{a[R]} is the largest number left, so {a[L]} can't reach {target} with any of them.",
                    KEY if first else STEP)
        return (head + ", too big.", f"{a[L]} is the smallest number left, so {a[R]} is too big with any of them.",
                KEY if first else STEP)
    if k == 'left':
        return (f"Rule out {a[e['gone']]}, and move left to {a[L]}.", "One step throws away every pair with that number.",
                STEP)
    if k == 'right':
        return (f"Rule out {a[e['gone']]}, and move right to {a[R]}.", "One step throws away every pair with that number.",
                STEP)
    return (f"The answer is {e['ans']}: positions count from 1, not from 0.",
            f"{len(e['log'])} sums instead of up to {len(a) * (len(a) - 1) // 2}, and no hash map.", END)


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    good = Solution().twoSum
    for a, t, want in (([2, 7, 11, 15], 9, [1, 2]), ([2, 3, 4], 6, [1, 3]), ([-1, 0], -1, [1, 2])):
        assert good(a, t) == look_up(a, t) == one_side_then_the_other(a, t) == want     # they pass every sample
    assert good(HARD_TWIN, TWIN_TARGET) == [4, 5] and look_up(HARD_TWIN, TWIN_TARGET) == [4, 4]
    assert good(HARD_AGAIN, AGAIN_TARGET) == [3, 5] and one_side_then_the_other(HARD_AGAIN, AGAIN_TARGET) == []
    twin = build(HARD_TWIN, TWIN_TARGET, 'numbers = [1, 2, 3, 4, 4, 9, 56, 90], target = 8. The answer is [4, 5].', {
        'found': "Two pointers are never on the same number. Looking up the partner of 4 finds the same 4: [4, 4].",
    })
    again = build(HARD_AGAIN, AGAIN_TARGET, 'numbers = [-9, -4, 0, 3, 8, 11, 20, 25], target = 8. The answer is [3, 5].', {
        ('sum', 5): "Too big again, after two moves on the left. The right pointer needs another turn.",
        'found': "Right moved, then left, then right again. Moving each side only once finds nothing here.",
    })
    return [
        (twin, "The same number twice. Looking up each number's partner passes all the samples, but the partner of the first "
               "4 is 4, and the lookup finds that same 4 again: [4, 4]. The answer is [4, 5]."),
        (again, "The sum is too big, then too small, then too big again. Moving right as far as needed, and after that only "
                "left, passes all the samples and finds nothing here; the answer is [3, 5]."),
    ]


def main():
    args = cli()
    sc = build(NUMBERS, TARGET, 'numbers = [2, 7, 11, 15], target = 9. Exactly one pair adds up to it.')
    finish(sc, 167, "Watch the 15 go: even with the smallest number it's too big, so no pair can use it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
