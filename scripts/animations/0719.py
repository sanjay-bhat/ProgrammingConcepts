#!/usr/bin/env python3
"""#719 Find K-th Smallest Pair Distance: guess a distance, then count pairs with two pointers.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

NUMS = ([1, 3, 1], 1)                                         # LeetCode example 1
SAMPLES = [(NUMS, 0), (([1, 1, 1], 2), 0), (([1, 6, 1], 3), 5)]

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# Notes are keyed by (kind, guess, right) or by kind, replace the second caption line and hold the frame.
# 1) Counting one pair for each step of the right pointer.
HARD_BULK = ([2, 9, 5, 4, 8], 6)
NOTES_BULK = {
    ('pairs', 3, 2): "Two pairs in one step. Adding only 1 here is the mistake that passes all of LeetCode's samples.",
    ('pairs', 5, 4): "Three pairs in one step: with the 4, with the 5 and with the 8.",
    ('enough', 4, None): "Two of them are exactly 4 apart: the 4 and the 8, and the 5 and the 9.",
    'done': "Add only 1 for each step, and you'd find too few pairs every time, and end up at 7.",
}
# 2) Throwing the guess away although it has enough pairs.
HARD_KEEP = ([3, 13, 9, 11, 12], 3)
NOTES_KEEP = {
    ('enough', 2, None): "Enough doesn't mean too many. The answer could be exactly 2, so keep the 2.",
    ('few', 1, None): "So it can't be 1. Good that we kept the 2.",
    'done': "Continue below each guess that has enough pairs, with mid minus 1, and you'd lose the 2 and end up at 1.",
}


def list_all(nums, k):
    """The definition: put all distances in order and take place k."""
    return sorted(abs(x - y) for i, x in enumerate(nums) for y in nums[i + 1:])[k - 1]


def guess_and_count(nums, k, per_step, keep):
    """The notebook's search with one part changed: what a step adds, and where hi goes."""
    nums = sorted(nums)
    lo, hi = 0, nums[-1] - nums[0]
    while lo < hi:
        mid = (lo + hi) // 2
        count = left = 0
        for right in range(len(nums)):
            while nums[right] - nums[left] > mid:
                left += 1
            count += per_step(right - left)
        lo, hi = (lo, mid if keep else mid - 1) if count >= k else (mid + 1, hi)
    return lo


def one_per_step(nums, k):
    """The first attempt that adds 1 when the window has a pair at all."""
    return guess_and_count(nums, k, lambda size: min(size, 1), True)


def drop_the_guess(nums, k):
    """The first attempt that goes on with mid - 1 when there are enough pairs."""
    return guess_and_count(nums, k, lambda size: size, False)


def trace(nums, k):
    events, tries = [], []

    def rec(kind, lo, hi, mid=None, count=0, left=None, right=None):
        events.append(dict(kind=kind, lo=lo, hi=hi, mid=mid, count=count, left=left, right=right, tries=list(tries)))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def smallestDistancePair(self, nums: list[int], k: int) -> int:
            nums.sort()
            rec('sort', 0, nums[-1] - nums[0])
            lo, hi = 0, nums[-1] - nums[0]
            rec('start', lo, hi)
            while lo < hi:
                mid = lo + (hi - lo) // 2
                rec('guess', lo, hi, mid)
                count = left = 0
                for right in range(len(nums)):
                    while nums[right] - nums[left] > mid:
                        left += 1
                        rec('pull', lo, hi, mid, count, left, right)
                    count += right - left
                    rec('pairs', lo, hi, mid, count, left, right)
                tries.append((mid, count))                      # display only
                if count >= k:
                    hi = mid
                    rec('enough', lo, hi, mid, count)
                else:
                    lo = mid + 1
                    rec('few', lo, hi, mid, count)
            try:                                                # so the step is tied to the return line
                return lo
            finally:
                rec('done', lo, hi)

    assert Solution().smallestDistancePair(list(nums), k) == list_all(nums, k)
    return events


def pairs(x):
    return f"{x} pair{'' if x == 1 else 's'}"


def words(e, nums, k, notes):
    kind, lo, hi, mid, count, left, right = (e[x] for x in ('kind', 'lo', 'hi', 'mid', 'count', 'left', 'right'))
    note = (notes or {}).get(kind if kind == 'done' else (kind, mid, right))
    if kind == 'sort':
        return "First, sort the numbers.", "Now the distance of a pair is simply the right number minus the left one.", STEP
    if kind == 'start':
        return (f"The largest distance is {hi}, from {nums[0]} to {nums[-1]}. So the answer is between 0 and {hi}.",
                f"We guess a distance and count the pairs that are at most that far apart. We need {k}.", STEP)
    if kind == 'guess':
        return f"Halfway between {lo} and {hi} is {mid}. How many pairs are at most {mid} apart?", "Both pointers start on the left.", 1.3
    if kind == 'pull':
        return (f"From {nums[left - 1]} to {nums[right]} is {nums[right] - nums[left - 1]}, which is more than {mid}. So move left up.",
                "It never has to come back, because the numbers on the right only get larger.", 0.8)
    if kind == 'pairs':
        got = right - left
        if got == 0:
            return f"Right is on the {nums[right]}. There's nobody close enough on its left.", f"Still {pairs(count)}.", 0.8
        who = [str(x) for x in nums[left:right]]
        who = ' and the '.join([', the '.join(who[:-1]), who[-1]] if got > 1 else who)
        first = f"Right is on the {nums[right]}. The {who} {'is' if got == 1 else 'are'} close enough, so that's {pairs(got)}."
        return first, note or f"Right minus left is {right} minus {left}. That makes {pairs(count)} so far.", KEY if note else 1.2
    if kind == 'few':
        return (f"Only {pairs(count)}, and we need {k}. So the answer is larger than {mid}.",
                note or (f"Now we look from {lo} to {hi}." if lo < hi else f"That leaves only {lo}."), KEY if note else STEP)
    if kind == 'enough':
        first = f"{pairs(count).capitalize()} {'is' if count == 1 else 'are'} enough, so the distance {mid} stays possible."
        real = any(y - x == mid for i, x in enumerate(nums) for y in nums[i + 1:])
        if note:
            return first, note, KEY
        if notes is None and not real:
            return first, f"But no two numbers are exactly {mid} apart. So don't stop, look for something smaller.", KEY
        return first, f"Now we look from {lo} to {hi}." if lo < hi else f"That leaves only {lo}.", STEP
    return f"Only {lo} is left, so the answer is {lo}.", note or f"It's the smallest distance with at least {pairs(k)}.", END


def build(problem, subtitle, notes=None):
    given, k = problem
    nums, n = sorted(given), len(given)
    top = nums[-1] - nums[0]
    sc = Scene('#719 Find K-th Smallest Pair Distance', subtitle, side_width=230)
    legend = [(ACTIVE, 'right end'), (style('good')[1], 'close enough'), (style('window')[1], 'distances still possible')]
    for e in trace(given, k):
        kind, lo, hi, mid, left, right = (e[x] for x in ('kind', 'lo', 'hi', 'mid', 'left', 'right'))
        st, ptr = {}, {}
        if kind in ('pull', 'pairs'):
            st = {i: 'muted' if i < left else 'good' if i < right else 'active' if i == right else 'plain' for i in range(n)}
            ptr = {'left': left, 'right': right}
        elif kind == 'guess':
            ptr = {'left': 0, 'right': 0}
        cap, sub, hold = words(e, nums, k, notes)
        rows = [(str(g), c, 'good' if c >= k else 'bad') for g, c in e['tries']]
        span = IntervalView([(lo, hi, '', 'good' if kind == 'done' else 'window')], lo=0, hi=top, marker=mid,
                            title=f'The answer is between {lo} and {hi}' if lo < hi else f'The answer is {lo}')
        sc.frame(([span] if kind != 'sort' else []) + [ArrayView(nums, styles=st, pointers=ptr, cell=62)], cap, sub, hold,
                 side=MapView(rows, f'We need {pairs(k)}', headers=('guess', 'pairs'), empty='(no guesses yet)'),
                 counters={'answer': lo} if kind == 'done' else {'pairs': e['count']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for args, want in SAMPLES:                                 # both first attempts pass all three samples
        assert list_all(*args) == one_per_step(*args) == drop_the_guess(*args) == want
    assert list_all(*HARD_BULK) == 4 and one_per_step(*HARD_BULK) == 7
    assert list_all(*HARD_KEEP) == 2 and drop_the_guess(*HARD_KEEP) == 1
    return [
        (build(HARD_BULK, 'nums = [2,9,5,4,8], k = 6. Hard example: one step of the right pointer can bring several pairs.', NOTES_BULK),
         "The number at the right end makes a pair with each number in the window. Adding only 1 per step passes all three samples, but "
         "here it gives 7. The answer is 4."),
        (build(HARD_KEEP, 'nums = [3,13,9,11,12], k = 3. Hard example: a guess has more pairs than we need, and it\'s the answer.', NOTES_KEEP),
         "The guess 2 has four pairs, one more than needed, and it's still the answer. Going on with mid minus 1 passes all three samples, "
         "but here it gives 1. The answer is 2."),
    ]


def main():
    args = cli()
    sc = build(NUMS, 'nums = [1,3,1], k = 1. Find the smallest distance between any two of them.')
    finish(sc, 719, "Watch the guess 1: it already has the one pair we need, but no two numbers are 1 apart, so the search goes on below.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
