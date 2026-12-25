#!/usr/bin/env python3
"""#1300 Sum of Mutated Array Closest to Target: cut all towers at one height, and search for that height.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([4, 9, 3], 10)                                           # LeetCode example 1
SAMPLES = [(MAIN, 3), (([2, 3, 5], 10), 5), (([60864, 25176, 27249, 21296, 20204], 56803), 11361)]

# Hard examples (interactive page only). The first attempts below pass all three of LeetCode's examples.
# 1) Dividing the target evenly.
HARD_AVERAGE = ([1, 1, 1, 9], 10)
NOTES_AVERAGE = {
    'start': "10 divided by 4 is 2.5. But three of the towers are only 1 high, so they can't take 2.5.",
    'done': "Share the target evenly, and you'd return 2. That gives a sum of 5, far away from 10.",
}
# 2) Taking for granted that the answer is at least 1.
HARD_ZERO = ([4, 7, 6, 8, 5], 2)
NOTES_ZERO = {
    'start': "The target is smaller than the number of towers. What's the lowest height that you'd allow?",
    'compare': "A height of 0 is allowed too, and here it's better.",
    'done': "Start the search at 1, and you'd return 1. That's 3 away from the target, not 2.",
}


def by_every_value(arr, target):
    """The slow, certain answer: try every height."""
    return min(range(max(arr) + 1), key=lambda v: (abs(sum(min(x, v) for x in arr) - target), v))


def even_share(arr, target):
    """First attempt 1: if the sum is too large, everybody gets the same share. Half a unit is rounded down."""
    n = len(arr)
    if sum(arr) <= target:
        return max(arr)
    low = target // n
    return low if target - n * low <= n * (low + 1) - target else low + 1


def from_one(arr, target):
    """First attempt 2: the right search, but it starts at 1."""
    return min(range(1, max(arr) + 1), key=lambda v: (abs(sum(min(x, v) for x in arr) - target), v))


def trace(arr, target):
    events, sums = [], {}

    def rec(kind, lo, hi, mid=None, **kw):
        events.append(dict(kind=kind, lo=lo, hi=hi, mid=mid, sums=dict(sums), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findBestValue(self, arr: list[int], target: int) -> int:
            lo, hi = 0, max(arr)
            rec('start', lo, hi)

            def mutated_sum(v: int) -> int:
                sums[v] = sum(min(x, v) for x in arr)            # display only
                return sum(min(x, v) for x in arr)

            while lo < hi:
                mid = lo + (hi - lo + 1) // 2
                rec('mid', lo, hi, mid)
                if mutated_sum(mid) <= target:
                    lo = mid
                    rec('low', lo, hi, mid)
                else:
                    hi = mid - 1
                    rec('high', lo, hi, mid)

            rec('found', lo, hi)
            s1, s2 = mutated_sum(lo), mutated_sum(lo + 1)
            rec('compare', lo, hi, s1=s1, s2=s2)
            try:                                                 # so the step is tied to the return line
                return lo if abs(s1 - target) <= abs(s2 - target) else lo + 1
            finally:
                rec('done', lo, hi, s1=s1, s2=s2)

    assert Solution().findBestValue(arr, target) == by_every_value(arr, target)
    return events


def words(e, arr, target, notes, seen):
    k, lo, hi, v = e['kind'], e['lo'], e['hi'], e['mid']
    note = (notes or {}).get(k, '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return (f"Cut all the towers at the same height, so that about {target} blocks are left. How high?",
                note or f"The lowest height is 0. The highest is {hi}, the tallest tower, because nothing changes above it.", KEY)
    if k == 'mid':
        return (f"Try the middle of what's left: cut at {v}.", note or ("A lower cut never leaves more blocks. So one try rules out half of the heights." if first else ''), 2.2 if first else 1.3)
    if k in ('low', 'high'):
        s = e['sums'][v]
        if k == 'low':
            return (f"{s} blocks are left. That's {'exactly the target' if s == target else f'not more than {target}'}, so {v} may be the answer.", note or ("The search doesn't stop here. It just never lets go of it again." if s == target else f"Everything below {v} leaves fewer blocks, so it can't be better." if first else ''), KEY if first else 1.7)
        return (f"{s} blocks are left. That's more than {target}, so {v} is too high.", note or (f"And so is everything above it." if first else ''), KEY if first else 1.7)
    if k == 'found':
        return f"Only {lo} is left. It's the highest cut that doesn't go over {target}.", note or "But the target may be closer to the next height, which goes over it. So check both.", KEY
    a, b = abs(e['s1'] - target), abs(e['s2'] - target)
    if k == 'compare':
        return (f"Cut at {lo} and it's {a} away from the target. Cut at {lo + 1} and it's {b} away.",
                note or ("It's a tie, and then the smaller height wins." if a == b else ''), KEY)
    ans = lo if a <= b else lo + 1
    return f"The answer is {ans}.", note or f"The sum is {e['sums'][ans]}, and nothing gets closer to {target}.", END


def build(case, subtitle, notes=None):
    arr, target = case
    top = max(arr)
    sc = Scene('#1300 Sum of Mutated Array: one cut for all towers', subtitle, side_width=300)
    legend = [(style('window')[1], 'block stays'), (REJECT, 'block is cut off'), (style('muted')[1], 'height is ruled out')]
    seen = set()
    for e in trace(arr, target):
        k, lo, hi = e['kind'], e['lo'], e['hi']
        ans = None
        if k in ('compare', 'done'):
            ans = lo if abs(e['s1'] - target) <= abs(e['s2'] - target) else lo + 1
        cut = {'start': top, 'found': lo, 'compare': lo, 'done': ans}.get(k, e['mid'])
        cells = [[({'style': ('good' if k == 'done' else 'window') if top - r <= cut else 'bad'} if top - r <= x else {'style': 'muted'}) for x in arr] for r in range(top)]
        styles = {v: 'plain' if lo <= v <= hi else 'muted' for v in range(top + 1)}
        ptrs = {'lo': lo, 'hi': hi}
        if e['mid'] is not None:
            styles[e['mid']] = 'active' if k == 'mid' else 'good' if k == 'low' else 'bad'
            ptrs['mid'] = e['mid']
        if k == 'compare':
            styles[lo] = styles[lo + 1] = 'active'
        if k == 'done':
            styles[ans] = 'good'
        if k in ('compare', 'done'):
            ptrs = {}
        now = [f'min({x}, {cut}) = {min(x, cut)}' for x in arr] + [f'sum = {sum(min(x, cut) for x in arr)}   target = {target}']
        if k == 'start':
            now = [f'arr = {arr}', f'sum = {sum(arr)}   target = {target}']
        cap, sub, hold = words(e, arr, target, notes, seen)
        sc.frame([ArrayView(list(range(top + 1)), styles, pointers=ptrs, subs={v: f'sum {s}' for v, s in e['sums'].items() if v <= top}, cell=int(540 / (top + 1)) - 5, indices=False),
                  TextView(now, title='Which heights are possible?' if k == 'start' else f'Cut at height {cut}')],
                 cap, sub, hold, side=GridView(cells, bridges=False, indices=False), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # the first attempts pass LeetCode's examples
        assert by_every_value(*case) == even_share(*case) == from_one(*case) == want
    assert by_every_value(*HARD_AVERAGE) == 7 and even_share(*HARD_AVERAGE) == 2
    assert by_every_value(*HARD_ZERO) == 0 and from_one(*HARD_ZERO) == 1
    return [
        (build(HARD_AVERAGE, 'Hard example: arr = [1,1,1,9], target = 10. Answer: 7.', NOTES_AVERAGE),
         "If the sum is too large, divide the target by the number of towers and round. That passes all three of LeetCode's examples, because no tower there is "
         "lower than the share. Here, the share is 2.5, but three towers only have one block. You'd return 2, and the right answer is 7."),
        (build(HARD_ZERO, 'Hard example: arr = [4,7,6,8,5], target = 2. Answer: 0.', NOTES_ZERO),
         "All the numbers are at least 1, so why not start the search at 1? That passes all three examples. But here, a cut at 1 leaves 5 blocks, which is 3 too many. "
         "A cut at 0 leaves nothing, and that's only 2 too few."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: arr = [4,9,3], target = 10')
    finish(sc, 1300, "Watch the end. The search stops at the highest cut that doesn't go over the target, and then the next one still has to be checked.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
