#!/usr/bin/env python3
"""#480 Sliding Window Median: the window slides, and a second row keeps its numbers sorted.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from bisect import bisect_left, insort
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403


class SortedList(list):
    """The two methods of sortedcontainers.SortedList the solution uses, so this script needs no package."""

    def add(self, x):
        insort(self, x)

    def remove(self, x):
        i = bisect_left(self, x)
        assert self[i] == x
        del self[i]


SAMPLES = [(([1, 3, -1, -3, 5, 3, 6, 7], 3), [1, -1, -1, 3, 5, 6]),                 # LeetCode's examples
           (([1, 2, 3, 4, 2, 3, 1, 4, 2], 3), [2, 3, 3, 3, 2, 3, 2])]
SAMPLE = SAMPLES[0][0]

# Hard examples (interactive page only), each breaking first attempts that pass both samples.
# Notes are keyed by (index of the newest number, kind) or by kind, replace the second caption line and hold the frame.
# 1) The same number several times in one window.
REPEATS = ([9, 9, 2, 9, 1, 8, 1, 5, 1], 5)
NOTES_REPEATS = {
    (3, 'add'): "That's the third 9. Keep all three. In a set there would be only one.",
    (4, 'median'): "Without the copies it would be 1, 2, 9, and the median would come out as 2.",
    (5, 'drop'): "Take out one 9, not all of them. The other two are still in the window.",
    'done': "Keep each number only once and you get 2, 5, 5, 6.5, 5. Every one of them is wrong.",
}
# 2) An even window, so there are two numbers in the middle.
EVEN = ([9, -3, -9, 8, 2, -7, -5, -2], 4)
NOTES_EVEN = {
    (3, 'median'): "With an even size there's no single number in the middle. Take only the right one and you get 8.",
    (5, 'median'): "Half of -5 is -2.5. Whole-number division makes it -3, because it rounds down.",
    'done': "In both of LeetCode's examples the window has three numbers, so none of this shows up there.",
}


def sort_each_window(nums, k):
    """The definition: sort every window, and look at the middle."""
    out = []
    for i in range(len(nums) - k + 1):
        w = sorted(nums[i:i + k])
        out.append((w[(k - 1) // 2] + w[k // 2]) / 2)
    return out


def without_copies(nums, k):
    """First attempt: keep the window in a set."""
    out = []
    for i in range(len(nums) - k + 1):
        w = sorted(set(nums[i:i + k]))
        out.append((w[(len(w) - 1) // 2] + w[len(w) // 2]) / 2)
    return out


def right_middle(nums, k):
    """First attempt: always take the number at place k // 2."""
    return [sorted(nums[i:i + k])[k // 2] for i in range(len(nums) - k + 1)]


def whole_numbers(nums, k):
    """First attempt: the right two numbers, but a whole-number division."""
    out = []
    for i in range(len(nums) - k + 1):
        w = sorted(nums[i:i + k])
        out.append((w[(k - 1) // 2] + w[k // 2]) // 2)
    return out


def trace(nums, k):
    events = []

    def rec(kind, i=None, **kw):
        events.append(dict(kind=kind, i=i, sl=list(sl), result=list(result), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def medianSlidingWindow(self, nums: list[int], k: int) -> list[float]:
            nonlocal sl, result                                      # display only
            sl = SortedList()
            result = []
            rec('start')
            for i, v in enumerate(nums):
                sl.add(v)
                rec('add', i, at=bisect_left(sl, v))
                if len(sl) > k:
                    at = bisect_left(sl, nums[i - k])                # display only
                    rec('leave', i, at=at)
                    sl.remove(nums[i - k])
                    rec('drop', i, gone=nums[i - k])
                if len(sl) == k:
                    if k % 2 == 1:
                        result.append(float(sl[k // 2]))
                        rec('median', i, mid=[k // 2])
                    else:
                        result.append((sl[k // 2 - 1] + sl[k // 2]) / 2.0)
                        rec('median', i, mid=[k // 2 - 1, k // 2])
            try:                                                     # so the step is tied to the return line
                return result
            finally:
                rec('done')

    sl, result = [], []
    assert Solution().medianSlidingWindow(nums, k) == sort_each_window(nums, k)
    return [e for e in events if e['kind'] != 'leave']


num = lambda x: str(int(x)) if x == int(x) else str(x)


def words(e, nums, k, notes):
    kind, i = e['kind'], e['i']
    note = (notes or {}).get((i, kind)) or (notes or {}).get(kind)
    if kind == 'start':
        return (f"A window of {k} numbers slides over the list. We want the median of each one.",
                "The median is the middle number, once they're sorted. So we keep a second list that's always sorted.", STEP)
    if kind == 'add':
        cap = f"{nums[i]} comes in. It goes to its place in the sorted list."
        if i < k - 1:
            left = k - 1 - i
            return cap, note or f"The window isn't full yet. {left} more to go.", KEY if note else 1.2
        return cap, note or ("Now the window is full." if i == k - 1 else "Nothing has to be sorted again. The others only make room."), KEY if note else STEP
    if kind == 'drop':
        return (f"{e['gone']} is out of the window, so take it out of the sorted list.",
                note or ("It isn't the smallest or the largest that goes. It's the oldest." if notes is None and i == 3 else
                         "The oldest one goes, whatever its size."), KEY if note or (notes is None and i == 3) else STEP)
    if kind == 'median':
        got = num(e['result'][-1])
        if len(e['mid']) == 1:
            return f"The middle one is {got}. That's the median.", note or f"There are {k // 2} numbers on each side of it.", KEY if note else STEP
        a, b = (e['sl'][m] for m in e['mid'])
        return f"The two in the middle are {a} and {b}. The median is halfway between them: {got}.", note or "", KEY if note else STEP
    return f"The medians are {', '.join(map(num, e['result']))}.", note or "Each window needed one number in and one number out, and never a new sort.", END


def build(problem, subtitle, notes=None):
    nums, k = problem
    sc = Scene('#480 Sliding Window Median', subtitle, side_width=210)
    legend = [(ACTIVE, 'just came in'), (style('window')[1], 'in the window'), (style('good')[1], 'median')]
    for e in trace(nums, k):
        kind, i = e['kind'], e['i']
        top, low, window = {}, {p: 'window' for p in range(len(e['sl']))}, None
        if i is not None:
            first = max(0, i - k + 1)
            window = (first, i)
            if kind == 'add' and i >= k:
                window = (i - k, i)                                  # the old one hasn't left yet
            top = {p: 'window' if window[0] <= p <= i else 'muted' if p < window[0] else 'plain' for p in range(len(nums))}
            if kind == 'add':
                top[i] = low[e['at']] = 'active'
            if kind == 'median':
                low.update({m: 'good' for m in e['mid']})
        size = 52
        main = [ArrayView(nums, styles=top, window=window, title='nums\u00a0\u00a0', indices=False, cell=size),
                ArrayView(e['sl'] or [''], styles=low if e['sl'] else {0: 'muted'}, title='sorted', indices=False, cell=size)]
        rows = [(f'{p} to {p + k - 1}', num(e['result'][p]) if p < len(e['result']) else '?',
                 'active' if kind == 'median' and p == len(e['result']) - 1 else None if p < len(e['result']) else 'muted')
                for p in range(len(nums) - k + 1)]
        cap, sub, hold = words(e, nums, k, notes)
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Medians', headers=('places', 'median')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    slips = (without_copies, right_middle, whole_numbers)
    for problem, want in SAMPLES:                               # all three slips pass both samples
        assert all(f(*problem) == want for f in (sort_each_window, *slips))
    assert sort_each_window(*REPEATS) == [9, 8, 2, 5, 1] and without_copies(*REPEATS) == [2, 5, 5, 6.5, 5]
    assert sort_each_window(*EVEN) == [2.5, -0.5, -2.5, -1.5, -3.5]
    assert right_middle(*EVEN) == [8, 2, 2, 2, -2] and whole_numbers(*EVEN) == [2, -1, -3, -2, -4]
    return [
        (build(REPEATS, 'k = 5. Hard example: the same number several times in one window.', NOTES_REPEATS),
         "Every window holds some numbers more than once, and each copy counts. Keep them in a set and the copies are lost. "
         "LeetCode's two examples have no repeats inside a window. The medians are 9, 8, 2, 5 and 1."),
        (build(EVEN, 'k = 4. Hard example: an even window, and negative numbers.', NOTES_EVEN),
         "With four numbers in the window, the median lies between the two in the middle. Taking only one of them is wrong, and so is "
         "dividing in whole numbers. The medians are 2.5, -0.5, -2.5, -1.5 and -3.5."),
    ]


def main():
    args = cli()
    sc = build(SAMPLE, 'k = 3. Find the middle number of every window of three.')
    finish(sc, 480, "Watch the 1 leave: it isn't the smallest or the largest in the sorted list. It goes because it's the oldest.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
