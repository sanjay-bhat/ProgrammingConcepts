#!/usr/bin/env python3
"""#1060 Missing Element in Sorted Array: a number's value tells you how many are missing before it.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([4, 7, 9, 10], 3)                                       # LeetCode example 2
SAMPLES = [([4, 7, 9, 10], 1, 5), (*MAIN, 8), ([1, 2, 4], 3, 6)]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (kind, mid) or by kind alone, and hold the frame.
# 1) "Exactly k are missing before this number, so the answer is right in front of it."
HARD_EXACT = ([2, 5, 6, 7, 8, 9, 10], 2)
NOTES_EXACT = {
    'start': "There's only one gap, right at the start. After that, nothing is missing until 11.",
    ('look', 3): "Exactly 2 are missing before the 7. So is the answer right in front of it? That would be 6, and 6 is in the array.",
    ('enough', 3): "Several numbers can have the same count. The gap is before the first of them, so keep going left.",
    'done': "Stop at the first exact match, and you'd return 6. That's in the array, so it can't be missing.",
}
# 2) "Take the first number plus k, and add one for each array number on the way", done only once.
HARD_ONCE = ([1, 2, 4, 5, 6, 8, 9, 12], 3)
NOTES_ONCE = {
    'start': "The first number plus 3 is 4. On the way there you pass 2 and 4, so add two, and that's 6. But 6 is in the array.",
    ('look', 3): "The count doesn't need any correction. It's the exact number of missing ones before the 5.",
    'done': "Add the numbers on the way only once, and you'd return 6. Each step you add can take you past new ones.",
}


def by_counting(nums, k):
    """The slow, certain answer: go up one by one."""
    x, have = nums[0], set(nums)
    while k:
        x += 1
        k -= x not in have
    return x


def stop_when_exact(nums, k):
    """First attempt 1: exactly k missing before nums[mid], so return the number right in front of it."""
    def missing(i):
        return nums[i] - nums[0] - i
    n = len(nums)
    if k > missing(n - 1):
        return nums[n - 1] + k - missing(n - 1)
    lo, hi = 0, n - 1
    while lo < hi - 1:
        mid = lo + (hi - lo) // 2
        if missing(mid) == k:
            return nums[mid] - 1
        if missing(mid) < k:
            lo = mid
        else:
            hi = mid
    return nums[lo] + k - missing(lo)


def add_once(nums, k):
    """First attempt 2: nums[0] + k, plus one for each array number passed on the way."""
    end = nums[0] + k
    return end + sum(nums[0] < v <= end for v in nums)


def trace(nums, k):
    events = []

    def rec(kind, lo=0, hi=None, mid=None, ans=None):
        events.append(dict(kind=kind, lo=lo, hi=len(nums) - 1 if hi is None else hi, mid=mid, ans=ans))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def missingElement(self, nums: list[int], k: int) -> int:
            n = len(nums)
            rec('start')
            def missing(i: int) -> int:
                return nums[i] - nums[0] - i
            if k > missing(n - 1):
                return nums[n - 1] + (k - missing(n - 1))
            rec('inside', mid=n - 1)
            lo, hi = 0, n - 1
            rec('range', lo, hi)
            while lo < hi - 1:
                mid = lo + (hi - lo) // 2
                rec('look', lo, hi, mid)
                if missing(mid) < k:
                    lo = mid
                    rec('few', lo, hi, mid)
                else:
                    hi = mid
                    rec('enough', lo, hi, mid)
            rec('meet', lo, hi)
            ans = nums[lo] + (k - missing(lo))
            rec('done', lo, hi, ans=ans)
            return ans

    assert Solution().missingElement(nums, k) == by_counting(nums, k)
    return events


def words(e, nums, k, notes, seen):
    kind, lo, hi, m = e['kind'], e['lo'], e['hi'], e['mid']
    note = (notes or {}).get(kind) or (notes or {}).get((kind, m), '')
    count = lambda i: nums[i] - nums[0] - i
    are = lambda c: f"{c} number{' is' if c == 1 else 's are'} missing"
    first = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return (f"The numbers in the yellow boxes are missing. Which one is number {k}?",
                note or f"The first number is {nums[0]}, and we count from there.", KEY if note else 2.8)
    if kind == 'inside':
        return (f"Look at the last number. Without gaps it would be {nums[0]} plus {m}, so {nums[0] + m}. It's {nums[m]}.",
                f"So {are(count(m))} before it. That's at least {k}, so the answer is inside the array.", KEY)
    if kind == 'range':
        return ("lo always has too few missing before it, and hi always has enough.",
                "Before the first number, nothing is missing. That's why lo can start there.", 2.6)
    if kind == 'look':
        return (f"The middle is index {m}. It should be {nums[0]} plus {m}, so {nums[0] + m}, and it's {nums[m]}.",
                note or f"So {are(count(m))} before it.", KEY if note or first else 2.0)
    if kind == 'few':
        return (f"{count(m)} is fewer than {k}. So the answer comes after the {nums[m]}, and lo moves there.",
                note or ("Not one further: this could be the last one with too few." if first else ''), KEY if note else 2.4 if first else STEP)
    if kind == 'enough':
        return (f"{count(m)} is enough. So the answer comes before the {nums[m]}, and hi moves there.", note, KEY if note else 2.0)
    if kind == 'meet':
        return (f"lo and hi are neighbours now. The answer is in the gap between {nums[lo]} and {nums[hi]}.",
                f"How many steps is it from the {nums[lo]}?", KEY)
    left = k - count(lo)
    return (f"{count(lo)} were counted up to the {nums[lo]}. {left} more step{'' if left == 1 else 's'}, and that's {e['ans']}.",
            note or "The gaps were never walked through, only looked at from the outside.", END)


def build(case, subtitle, notes=None):
    nums, k = case
    sc = Scene('#1060 Missing Element: how many are missing before it?', subtitle, side_width=250)
    legend = [(style('window')[1], 'in the array'), (style('gold')[1], 'missing'), (ACTIVE, 'the middle')]
    n, have = len(nums), set(nums)
    street = list(range(nums[0], nums[-1] + 1))
    known, log, seen = {0: 0}, [], set()
    for e in trace(nums, k):
        kind, lo, hi, m = e['kind'], e['lo'], e['hi'], e['mid']
        if m is not None:
            known[m] = nums[m] - nums[0] - m
        if kind == 'inside':
            log.append((f'{nums[m]}', f'{known[m]}, enough', 'good'))
        if kind in ('few', 'enough'):
            log.append((f'{nums[m]}', f"{known[m]}, {'too few' if kind == 'few' else 'enough'}", 'gold' if kind == 'few' else 'good'))
        searching = kind not in ('start', 'inside')
        out = lambda v: searching and not nums[lo] <= v <= nums[hi]
        st = {i: 'muted' if out(v) else 'window' if v in have else 'gold' for i, v in enumerate(street)}
        if m is not None:
            st[street.index(nums[m])] = 'active'
        ptr = {'lo': street.index(nums[lo]), 'hi': street.index(nums[hi])} if searching else {}
        if kind == 'done':
            st[street.index(e['ans'])], ptr = 'good', {'answer': street.index(e['ans'])}
        size = min(46, (570 - 6 * len(street)) // len(street))
        row = ArrayView(street, st, pointers=ptr, indices=False, cell=size)
        cst = {}
        for i in range(n):
            base = 'muted' if searching and not lo <= i <= hi else 'window'
            cst[(0, i)] = 'active' if i == m else base
            cst[(1, i)] = ('gold' if known[i] < k else 'good') if i in known else 'plain'
        table = DPTableView([nums, [known.get(i) for i in range(n)]], row_labels=['nums', 'missing'], col_labels=list(range(n)),
                            styles=cst, max_cell=54, gap=5, font=17)
        cap, sub, hold = words(e, nums, k, notes, seen)
        sc.frame([row, TextView([], title='The array, and how many are missing before each number'), table], cap, sub, hold,
                 side=MapView(list(log), 'Looked at', headers=('number', 'missing before it'), empty='(none yet)'), counters={'k': k}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, k, want in SAMPLES:                               # both first attempts pass LeetCode's examples
        assert by_counting(nums, k) == stop_when_exact(nums, k) == add_once(nums, k) == want
    assert by_counting(*HARD_EXACT) == 4 and stop_when_exact(*HARD_EXACT) == 6
    assert by_counting(*HARD_ONCE) == 10 and add_once(*HARD_ONCE) == 6
    return [
        (build(HARD_EXACT, f'Hard example: nums = {HARD_EXACT[0]}, k = {HARD_EXACT[1]}. Six numbers share the same count. Answer: 4.', NOTES_EXACT),
         "If exactly k numbers are missing before the middle, it's tempting to stop and return the number right in front of it. That passes all three of LeetCode's "
         "examples. Here, all numbers from the 5 on have exactly 2 missing before them, and the search meets the 7 first. That version returns 6, which is "
         "in the array. The answer is 4."),
        (build(HARD_ONCE, f'Hard example: nums = {HARD_ONCE[0]}, k = {HARD_ONCE[1]}. Answer: 10.', NOTES_ONCE),
         "\"The first number plus k, and one more for each array number on the way\" also passes LeetCode's examples. Here that's 4, plus one each for the 2 and "
         "the 4. It returns 6, and 6 is in the array. By adding, it went past new numbers and never looked again. The answer is 10."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'nums = {MAIN[0]}, k = {MAIN[1]}')
    assert trace(*MAIN)[-1]['ans'] == 8
    finish(sc, 1060, "Watch the 'missing' row: one subtraction tells you how many numbers are missing before an index, and that row is what the search runs on.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
