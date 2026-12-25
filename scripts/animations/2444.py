#!/usr/bin/env python3
"""#2444 Count Subarrays With Fixed Bounds: stand at the end, look back, and count the starts.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 3, 5, 2, 7, 5], 1, 5)                                # LeetCode example 1
SAMPLES = [(MAIN, 2), (([1, 1, 1, 1], 1, 1), 10)]
# Notes are keyed by (kind, index) or by 'start' / 'done', and hold the frame.
NOTES_MAIN = {
    ('count', 3): "The 2 is neither the smallest nor the largest. But with it, the piece is a new one, so it counts.",
    ('count', 5): "The 5 is new, but the last 1 is in front of the wall. No piece can have both.",
}

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# 1) Only numbers that are too large are a wall.
HARD_SMALL = ([2, 5, 1, 3, 5, 2], 2, 5)
NOTES_SMALL = {
    'start': "In LeetCode's examples, the lower bound is 1, so nothing can be too small. Here there's a 1, and the bound is 2.",
    ('mark', 2): "It's easy to look only for numbers that are too large. But with the 1 in a piece, its smallest number isn't 2 any more.",
    ('count', 4): "The first 2 is on the other side of the wall. If you don't notice the wall, you'd count a piece that reaches back over the 1.",
    ('count', 5): "It can start at the 5, or at the 3 in front of it. Without the wall, you'd count 5 starts here.",
    'done': "If only large numbers are a wall, you'd return 9.",
}
# 2) "The minimum comes first, so count the starts up to there."
HARD_ORDER = ([4, 5, 3, 2, 4, 2], 2, 5)
NOTES_ORDER = {
    'start': "In LeetCode's first example, the lower bound comes first. Here it's the other way around: the 5 is in front of the 2.",
    ('count', 3): "It can start at the 4 or at the 5. Count up to the 2, and you'd get 4 starts, but two of them leave the 5 out.",
    ('count', 5): "A new 2 comes in, but that doesn't help. The only 5 is still further back.",
    'done': "Always count up to the last 2, and you'd return 14.",
}


def by_checking(nums, lo, hi):
    """The slow, certain answer: look at every piece."""
    n = len(nums)
    return sum(min(nums[a:b]) == lo and max(nums[a:b]) == hi for a in range(n) for b in range(a + 1, n + 1))


def three_positions(nums, lo, hi, small_is_bad=True, min_first=False):
    """The same idea with one of two mistakes."""
    bad = low = high = -1
    count = 0
    for i, v in enumerate(nums):
        bad = i if v > hi or small_is_bad and v < lo else bad
        low = i if v == lo else low
        high = i if v == hi else high
        if low > bad and high > bad:
            count += (low if min_first else min(low, high)) - bad
    return count


def trace(nums, minK, maxK):
    events = []
    st = dict(added=[])

    def rec(kind, i, bad, low, high, count, **kw):
        events.append(dict(kind=kind, i=i, bad=bad, low=low, high=high, count=count, added=list(st['added']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def countSubarrays(self, nums: list[int], minK: int, maxK: int) -> int:
            count = 0
            bad_idx = min_idx = max_idx = -1
            rec('start', -1, -1, -1, -1, 0)
            for i, v in enumerate(nums):
                if v < minK or v > maxK: bad_idx = i
                if bad_idx == i:                                # display only
                    rec('mark', i, bad_idx, min_idx, max_idx, count)
                if v == minK: min_idx = i
                if min_idx == i and minK != maxK:               # display only
                    rec('mark', i, bad_idx, min_idx, max_idx, count)
                if v == maxK: max_idx = i
                if max_idx == i:                                # display only
                    rec('mark', i, bad_idx, min_idx, max_idx, count)
                st['added'].append(max(0, min(min_idx, max_idx) - bad_idx))     # display only
                count += max(0, min(min_idx, max_idx) - bad_idx)
                rec('count', i, bad_idx, min_idx, max_idx, count)
            try:                                                # so the step is tied to the return line
                return count
            finally:
                rec('done', -1, bad_idx, min_idx, max_idx, count)

    assert Solution().countSubarrays(nums, minK, maxK) == by_checking(nums, minK, maxK)
    return events


def words(e, case, note):
    nums, lo, hi = case
    k, i, bad, low, high = e['kind'], e['i'], e['bad'], e['low'], e['high']
    if k == 'start':
        return (f"Count the pieces whose smallest number is {lo} and whose largest number is {hi}.",
                note or "At each position, we look back and ask: where may a piece start that ends here?", KEY)
    if k == 'done':
        return f"That's all. There are {e['count']} pieces.", note or "Each step was one subtraction, no matter how many pieces ended there.", END
    v = nums[i]
    if k == 'mark':
        if bad == i:
            return (f"The {v} is too {'large' if v > hi else 'small'}. It's a wall now, and no piece may cross it.",
                    note or (f"The last {lo} and the last {hi} are both in front of it." if min(low, high) >= 0 else ''), KEY)
        return f"Here's a {v}. Remember its place, because every piece needs a {v}.", note, KEY if note else 1.6
    got, first = e['added'][-1], min(low, high)
    if got:
        far = lo if low <= high else hi
        return (f"A piece that ends here needs the {far} at index {first}. That leaves {got} place{'' if got == 1 else 's'} where it can start.",
                note or ("Both numbers are in it, and nothing is out of bounds." if len([a for a in e['added'] if a]) == 1 else ''), KEY)
    if bad == i:
        return "No piece can end here, so add nothing.", note, KEY if note else 1.5
    missing = [x for x, at in ((lo, low), (hi, high)) if at <= bad]
    where = 'behind the wall' if bad >= 0 else 'so far'
    return f"There's no {' and no '.join(map(str, missing))} {where}. So no piece can end here yet.", note, KEY if note else 1.5


def build(case, subtitle, notes=None):
    nums, lo, hi = case
    n = len(nums)
    sc = Scene('#2444 Count Subarrays With Fixed Bounds', subtitle)
    legend = [(style('good')[1], 'a piece may start here'), (style('window')[1], 'no wall up to here'), (REJECT, 'wall')]
    for e in trace(*case):
        k, i, bad = e['kind'], e['i'], e['bad']
        cells, ptr, chips = {}, {}, {}
        if i >= 0:
            cells = {x: 'muted' for x in range(bad)}
            cells.update({x: 'window' for x in range(bad + 1, i + 1)})
            if bad >= 0:
                cells[bad] = 'bad'
            if k == 'count':
                first = min(e['low'], e['high'])
                cells.update({x: 'good' for x in range(bad + 1, first + 1)})
                chips[i] = 'good' if e['added'][-1] else 'muted'
            ptr = {'end': i, 'min': e['low'], 'max': e['high'], 'wall': bad}
            ptr = {name: x for name, x in ptr.items() if x >= 0}
        if k == 'done':
            chips = {x: 'good' for x in range(n) if e['added'][x]}
        key = k if k in ('start', 'done') else (k, i)
        cap, sub, hold = words(e, case, (notes or {}).get(key, ''))
        sc.frame([ArrayView(nums, cells, pointers=ptr, title='numbers', cell=74),
                  ArrayView(e['added'] + [None] * (n - len(e['added'])), chips, title='pieces\u00a0', indices=False, cell=74)],
                 cap, sub, hold, counters={'total': e['count']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_checking(*case) == three_positions(*case, small_is_bad=False) == three_positions(*case, min_first=True) == want
    assert by_checking(*HARD_SMALL) == 3 and three_positions(*HARD_SMALL, small_is_bad=False) == 9
    assert by_checking(*HARD_ORDER) == 6 and three_positions(*HARD_ORDER, min_first=True) == 14
    return [
        (build(HARD_SMALL, 'Hard example: nums = [2,5,1,3,5,2], minK = 2, maxK = 5. Answer: 3.', NOTES_SMALL),
         "Look for numbers that are too large, and forget the ones that are too small. That passes both of LeetCode's examples, because their lower bound is 1. "
         "Here the 1 is below the bound, and it splits the list. If you don't notice, you get 9. The answer is 3."),
        (build(HARD_ORDER, 'Hard example: nums = [4,5,3,2,4,2], minK = 2, maxK = 5. Answer: 6.', NOTES_ORDER),
         "Take for granted that the smallest number comes first, and count the starts up to there. That passes both of LeetCode's examples, too. "
         "Here the largest number comes first, and most of those starts leave it out. You'd get 14, and the answer is 6."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = [1,3,5,2,7,5], minK = 1, maxK = 5', NOTES_MAIN)
    finish(sc, 2444, "Watch the 7. It's too large, so it's a wall. After it, the old 1 can't be used any more, although we still remember where it is.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
