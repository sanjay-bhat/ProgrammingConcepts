#!/usr/bin/env python3
"""#162 Find Peak Element: compare the middle with its right neighbour, and keep the uphill side.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The mountain is a GraphView whose
nodes sit at the height of their value.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

NUMS = [1, 2, 1, 3, 5, 6, 4]                          # LeetCode example 2: 5 (or 1)
SAMPLES = [([1, 2, 3, 1], 2), (NUMS, 5)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, mid), replace the second caption line and hold the frame.
# 1) Checking both neighbours with no test for the ends: at index 0 Python's nums[-1] is the
#    last element, 10, so 9 isn't seen as a peak and the search returns -1.
HARD_WRAP = [9, 7, 6, 4, 2, 1, 3, 5, 10]
NOTES_WRAP = {
    ('down', 4): "There's a higher peak at the far right, 10. It doesn't matter: a peak on this side is certain, and any one will do.",
    ('look', 0): "Nobody has to look at the left neighbour. In Python, nums[-1] would be the last element, 10, and not an edge.",
    'done': "Check both neighbours without testing for the ends, and 9 loses to the 10 at the other end. That version finds no peak.",
}
# 2) The textbook loop, lo <= hi with hi = mid - 1, reaches mid = 6 and reads nums[7].
HARD_LAST = [2, 9, 4, 1, 3, 5, 8]
NOTES_LAST = {
    ('up', 3): "This throws away the 9, the highest of all. That's allowed, because the question asks for any peak.",
    ('up', 5): "One position is left, so stop. A loop that runs while lo <= hi would go round again and read past the end.",
    'done': "The end of the array counts as a drop, so 8 is a peak. The loop with lo <= hi would have crashed here.",
}


class Solution:
    """The notebook's solution, to cross-check the traced run."""
    def findPeakElement(self, nums):
        lo, hi = 0, len(nums) - 1
        while lo < hi:
            mid = lo + (hi - lo) // 2
            if nums[mid] < nums[mid + 1]:
                lo = mid + 1
            else:
                hi = mid
        return lo


def is_peak(nums, i):
    return (i == 0 or nums[i - 1] < nums[i]) and (i == len(nums) - 1 or nums[i] > nums[i + 1])


def both_neighbours(nums):
    """First attempt 1: stop when the middle beats both neighbours, with no test for the ends."""
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid - 1] < nums[mid] > nums[mid + 1]:
            return mid
        if nums[mid] < nums[mid + 1]:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


def textbook_loop(nums):
    """First attempt 2: the usual binary search loop."""
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] < nums[mid + 1]:
            lo = mid + 1
        else:
            hi = mid - 1
    return lo


def trace(nums):
    events = []

    def rec(kind, mid=None):
        events.append(dict(kind=kind, lo=lo, hi=hi, mid=mid))

    # ---- the notebook's solution, with rec() calls added ----
    lo, hi = 0, len(nums) - 1
    rec('start')
    while lo < hi:
        mid = lo + (hi - lo) // 2
        rec('look', mid)
        if nums[mid] < nums[mid + 1]:
            lo = mid + 1
            rec('up', mid)
        else:
            hi = mid
            rec('down', mid)
    rec('done')
    assert lo == Solution().findPeakElement(nums) and is_peak(nums, lo)
    return events


def words(e, nums, notes, seen):
    k, lo, hi, m = e['kind'], e['lo'], e['hi'], e['mid']
    note = (notes or {}).get('done' if k == 'done' else (k, m))
    first = k not in seen
    seen.add(k)
    plain = lambda text: text if first and notes is None else ''
    if k == 'start':
        return ("Read the numbers as heights. We want any spot that's higher than both of its neighbours.",
                "Just past each end there's a cliff, so whatever we do, the path has to come down in the end.", STEP)
    if k == 'look':
        why = plain("Does the path go up or down from here? That's all we need to know.")
        return (f"The middle of {lo} to {hi} is index {m}, height {nums[m]}. Next to it is {nums[m + 1]}.", note or why, KEY if note else STEP)
    if k == 'up':
        why = plain("Follow the climb. It either turns down somewhere, or runs into the cliff at the end. Both make a peak.")
        return (f"{nums[m]} is less than {nums[m + 1]}, so it goes up. There must be a peak on the right: lo moves to {lo}.",
                note or why, KEY if note or why else STEP)
    if k == 'down':
        why = plain(f"{nums[m]} could be the peak itself, so it stays in. That's why hi is mid, and not mid minus 1.")
        return (f"{nums[m]} is more than {nums[m + 1]}, so it goes down. There's a peak here or on the left: hi moves to {hi}.",
                note or why, KEY if note or why else STEP)
    return (f"Only one position is left: index {lo}, height {nums[lo]}. That's a peak, so return {lo}.",
            note or "There's another peak at index 1, and we never looked at it. Any peak will do.", END)


def build(nums, subtitle, notes=None):
    n = len(nums)
    sc = Scene('#162 Find Peak Element: keep the side that goes uphill', subtitle, side_width=230)
    legend = [(style('window')[1], 'still possible'), (ACTIVE, 'mid'), (style('gold')[1], 'mid + 1'), (style('good')[1], 'peak')]
    top, low = max(nums), min(nums)
    spot = {i: (0.05 + 0.92 * i / (n - 1), 1 - (v - low) / (top - low)) for i, v in enumerate(nums)}
    seen, log = set(), []
    for e in trace(nums):
        k, lo, hi, m = e['kind'], e['lo'], e['hi'], e['mid']
        st = {i: 'window' if lo <= i <= hi else 'muted' for i in range(n)}
        est = {(i, i + 1): 'window' for i in range(lo, hi)}
        rings, ptr = [], {'lo': lo, 'hi': hi}
        if k == 'look':
            st[m], st[m + 1] = 'active', 'gold'
            est[(m, m + 1)] = 'active'
            rings, ptr = [(m, ACTIVE)], {'lo': lo, 'mid': m, 'hi': hi}
        if k in ('up', 'down'):
            log.append((f'{nums[m]} vs {nums[m + 1]}', 'up, go right' if k == 'up' else 'down, stay', 'gold' if k == 'up' else 'window'))
        if k == 'done':
            st[lo], rings, ptr = 'good', [(lo, style('good')[1])], {'peak': lo}
        hill = GraphView(spot, [(i, i + 1) for i in range(n - 1)], styles=st, edge_styles=est, rings=rings,
                         text={i: v for i, v in enumerate(nums)}, height=236)
        row = ArrayView(nums, st, pointers=ptr, cell=min(44, (610 - 6 * n) // n))
        cap, sub, hold = words(e, nums, notes, seen)
        sc.frame([hill, row], cap, sub, hold, side=MapView(list(log), 'Comparisons', headers=('heights', 'so'), empty='(none yet)'),
                 counters={'left to check': hi - lo + 1}, legend=legend)
    return sc


def crashes(fn, nums):
    try:
        fn(nums)
    except IndexError:
        return True
    return False


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    right = Solution().findPeakElement
    for nums, want in SAMPLES:                                 # both shortcuts pass both samples
        assert right(nums) == both_neighbours(nums) == textbook_loop(nums) == want
    assert right(HARD_WRAP) == 0 and both_neighbours(HARD_WRAP) == -1
    assert right(HARD_LAST) == 6 and crashes(textbook_loop, HARD_LAST)
    return [
        (build(HARD_WRAP, f'Hard example: nums = {HARD_WRAP}. The peak this finds is at the very start. Answer 0.', NOTES_WRAP),
         "The path goes down from the first step. Compare the middle with both neighbours, with no test for the ends, and both "
         "samples pass. Here Python reads nums[-1], the 10 at the other end, and that version finds no peak at all. The answer is 0."),
        (build(HARD_LAST, f'Hard example: nums = {HARD_LAST}. The peak this finds is at the very end. Answer 6.', NOTES_LAST),
         "The path climbs to the last position. The textbook loop, with lo <= hi and hi = mid - 1, passes both samples, but here it "
         "reads past the end of the array and crashes. The answer is 6."),
    ]


def main():
    args = cli()
    sc = build(NUMS, f'nums = {NUMS}')
    assert trace(NUMS)[-1]['lo'] == 5
    finish(sc, 162, "Watch the first comparison: 3 is less than 5, and that alone is enough to know there's a peak on the right.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
