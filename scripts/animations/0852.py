#!/usr/bin/env python3
"""#852 Peak Index in a Mountain Array: one step to the right tells you on which side the peak is.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The mountain is a GraphView whose nodes sit at the height of
their value.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'          # the input isn't one of LeetCode's examples, or adds to one

MAIN = [1, 3, 4, 6, 7, 9, 10, 8, 2]
SAMPLES = [([0, 1, 0], 1), ([0, 2, 1, 0], 1), ([0, 10, 5, 2], 1)]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (kind, mid) or 'start' / 'done', and hold the frame.
# 1) Comparing the middle with the right end, the way a rotated sorted array is searched (#153).
HARD_RIGHT = [2, 4, 6, 8, 9, 3, 1]
NOTES_RIGHT = {
    'start': "The right end is very low. That says nothing about where the peak is.",
    ('look', 3): "Compare 8 with the 1 at the right end, and you'd think the way down has begun. You'd throw away the peak.",
    ('up', 3): "One step tells the truth: it's still going up.",
    'done': "Compare with the right end, and you'd stay on the left side and return 3. That's the 8, one step before the peak.",
}
# 2) Comparing the middle with the left end: "it's higher than where I started, so I'm still climbing".
HARD_LEFT = [1, 9, 8, 7, 6, 5, 3]
NOTES_LEFT = {
    'start': "The path starts very low, and nearly all of it goes down.",
    ('look', 3): "7 is a lot higher than the 1 at the start. But that doesn't mean we're still climbing.",
    ('down', 3): "The next one is lower, so we're on the way down already. The peak is behind us.",
    'done': "Compare with the left end, and you'd go to the right and return 3. The peak is at index 1.",
}


def by_walking(arr):
    """The slow, certain answer: walk until it goes down."""
    i = 0
    while arr[i] < arr[i + 1]:
        i += 1
    return i


def with_right_end(arr):
    """First attempt 1: lower than the right end means it's still going up."""
    lo, hi = 0, len(arr) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if arr[mid] < arr[hi]:
            lo = mid + 1
        else:
            hi = mid
    return lo


def with_left_end(arr):
    """First attempt 2: higher than the left end means it's still going up. The last three are compared directly."""
    lo, hi = 0, len(arr) - 1
    while hi - lo > 2:
        mid = (lo + hi) // 2
        if arr[mid] > arr[lo]:
            lo = mid
        else:
            hi = mid
    return max(range(lo, hi + 1), key=lambda i: arr[i])


def trace(arr):
    events = []

    def rec(kind, lo, hi, mid=None):
        events.append(dict(kind=kind, lo=lo, hi=hi, mid=mid))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def peakIndexInMountainArray(self, arr: list[int]) -> int:
            lo, hi = 0, len(arr) - 1
            rec('start', lo, hi)
            while lo < hi:
                mid = lo + (hi - lo) // 2
                rec('look', lo, hi, mid)
                if arr[mid] < arr[mid + 1]:
                    lo = mid + 1
                    rec('up', lo, hi, mid)
                else:
                    hi = mid
                    rec('down', lo, hi, mid)
            try:                                               # so the step is tied to the return line
                return lo
            finally:
                rec('done', lo, hi)

    assert Solution().peakIndexInMountainArray(arr) == by_walking(arr)
    return events


def words(e, arr, notes, seen):
    k, lo, hi, m = e['kind'], e['lo'], e['hi'], e['mid']
    note = (notes or {}).get(k) or (notes or {}).get((k, m), '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return ("The path goes up to the peak, and then down. At which index is the peak?",
                note or "We don't want to look at every number. The peak could still be anywhere.", KEY if note else 2.8)
    if k == 'look':
        why = "Does it go up or down from here? That's all we need to know." if first else ''
        return f"The middle of {lo} to {hi} is index {m}. Compare {arr[m]} with the next one, {arr[m + 1]}.", note or why, KEY if note or why else STEP
    if k == 'up':
        why = f"{arr[m]} can't be the peak, because the next one is higher. So lo is {m} plus 1." if first else ''
        return f"It goes up. The peak comes after index {m}, so go on from {lo}.", note or why, KEY if note or why else STEP
    if k == 'down':
        why = f"{arr[m]} could be the peak itself, so it has to stay in. That's why hi is {m}, and not {m} minus 1." if first else ''
        return f"It goes down. The peak is at index {m} or before it.", note or why, KEY if note or why else STEP
    return f"Only index {lo} is left. That's the peak, {arr[lo]}.", note or f"{len(arr)} numbers, and three comparisons were enough.", END


def build(arr, subtitle, notes=None):
    n = len(arr)
    sc = Scene('#852 Peak Index in a Mountain Array: up or down?', subtitle, side_width=230)
    legend = [(style('window')[1], 'the peak can be here'), (ACTIVE, 'mid'), (style('gold')[1], 'the next one')]
    top, low = max(arr), min(arr)
    spot = {i: (0.05 + 0.9 * i / (n - 1), 1 - (v - low) / (top - low)) for i, v in enumerate(arr)}
    events, seen, log = trace(arr), set(), []
    assert sum(e['kind'] == 'look' for e in events) == 3
    for e in events:
        k, lo, hi, m = e['kind'], e['lo'], e['hi'], e['mid']
        st = {i: 'window' if lo <= i <= hi else 'muted' for i in range(n)}
        est = {(i, i + 1): 'window' for i in range(lo, hi)}
        ptr = {'lo': lo, 'hi': hi}
        if k == 'look':
            st[m], st[m + 1], est[(m, m + 1)] = 'active', 'gold', 'active'
            ptr = {'lo': lo, 'mid': m, 'hi': hi}
        if k in ('up', 'down'):
            log.append((f'{arr[m]}, {arr[m + 1]}', 'up, go right' if k == 'up' else 'down, go left', 'gold' if k == 'up' else 'window'))
        if k == 'done':
            st[lo], ptr = 'good', {'peak': lo}
        hill = GraphView(spot, [(i, i + 1) for i in range(n - 1)], styles=st, edge_styles=est, text=dict(enumerate(arr)), height=190)
        row = ArrayView(arr, st, pointers=ptr, cell=min(46, (600 - 6 * n) // n))
        cap, sub, hold = words(e, arr, notes, seen)
        sc.frame([hill, row], cap, sub, hold, side=MapView(list(log), 'Comparisons', headers=('mid, next', 'so'), empty='(none yet)'),
                 counters={'left': hi - lo + 1}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for arr, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_walking(arr) == with_right_end(arr) == with_left_end(arr) == want
    assert by_walking(HARD_RIGHT) == 4 and with_right_end(HARD_RIGHT) == 3
    assert by_walking(HARD_LEFT) == 1 and with_left_end(HARD_LEFT) == 3
    return [
        (build(HARD_RIGHT, f'Hard example: arr = {HARD_RIGHT}. The right end is lower than the middle. Answer: 4.', NOTES_RIGHT),
         "Comparing the middle with the right end works for a rotated sorted array, and it passes all of LeetCode's examples here too. But on this path, "
         "the middle is higher than the right end although it's still going up. That version returns 3. The peak is at index 4."),
        (build(HARD_LEFT, f'Hard example: arr = {HARD_LEFT}. The left end is lower than the middle. Answer: 1.', NOTES_LEFT),
         "\"The middle is higher than the start, so we're still climbing\" passes all of LeetCode's examples as well. Here the middle is far behind the "
         "peak, and still higher than the start. That version returns 3. The peak is at index 1."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'arr = {MAIN}')
    assert trace(MAIN)[-1]['lo'] == 6
    finish(sc, 852, "Watch the second comparison: it goes down from 10, and 10 is the peak itself. That's why the middle has to stay in the range.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
