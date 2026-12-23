#!/usr/bin/env python3
"""#1095 Find in Mountain Array: find the peak, then search the way up, then the way down.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. A number shows up only once the code has asked for it.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 2, 3, 4, 5, 3, 1], 3)                                # LeetCode example 1
SAMPLES = [(*MAIN, 2), ([0, 1, 2, 4, 2, 1], 3, -1)]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (phase, kind, mid) or by 'start' / 'peak' / 'down' / 'done', and hold the frame.
# 1) Searching the way down like a normal sorted array, or not looking for the peak at all.
HARD_DOWN = ([1, 3, 7, 9, 8, 6, 4, 2, 0], 6)
NOTES_DOWN = {
    'start': "The 6 is only on the way down. A search that expects rising numbers will walk away from it.",
    'down': "From here on, the large numbers are on the left. So everything we know about left and right turns around.",
    ('right', 'low', 6): "On the way up, too small would mean go right. Here, that leads to 2 and 0, away from the 6.",
    'done': "Go right whenever a number is too small, on this side as well, and you'd walk away from the 6. You'd return -1.",
}
# 2) Leaving the peak out of both searches.
HARD_PEAK = ([0, 3, 6, 9, 8, 5, 2], 9)
NOTES_PEAK = {
    'start': "The target is the peak itself. To which side does the peak belong?",
    'peak': "This code counts it as the last number of the way up. It has to belong to one of the two sides.",
    ('left', 'hit', 3): "Search only up to index 2 on this side, and from index 4 on the other, and nobody ever checks index 3.",
    'done': "Leave the peak out of both searches, and you'd return -1, although you had already found it.",
}


class MountainArray:
    """What LeetCode supplies, and a list of the indices that were asked for."""

    def __init__(self, arr):
        self._arr, self.asked = arr, []

    def get(self, index):
        assert 0 <= index < len(self._arr)
        self.asked.append(index)
        return self._arr[index]

    def length(self):
        return len(self._arr)


def search(arr, target, lo, hi, rising=True):
    while lo <= hi:
        mid = (lo + hi) // 2
        if arr[mid] == target:
            return mid
        if (arr[mid] < target) == rising:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


def one_direction(arr, target):
    """First attempt 1a: right peak, but both sides are searched as if they were rising."""
    p = arr.index(max(arr))
    left = search(arr, target, 0, p)
    return left if left >= 0 else search(arr, target, p + 1, len(arr) - 1)


def no_peak(arr, target):
    """First attempt 1b: one normal binary search over everything."""
    return search(arr, target, 0, len(arr) - 1)


def without_peak(arr, target):
    """First attempt 2: before the peak and after the peak, and never the peak itself."""
    p = arr.index(max(arr))
    left = search(arr, target, 0, p - 1)
    return left if left >= 0 else search(arr, target, p + 1, len(arr) - 1, False)


def trace(arr, target):
    events = []
    mountain = MountainArray(arr)

    def rec(kind, phase, lo, hi, mid=None, **kw):
        events.append(dict(kind=kind, phase=phase, lo=lo, hi=hi, mid=mid, asked=list(mountain.asked), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findInMountainArray(self, target: int, mountain_arr) -> int:
            n = mountain_arr.length()
            rec('start', 'peak', 0, n - 1)
            lo, hi = 0, n - 1
            while lo < hi:
                mid = lo + (hi - lo) // 2
                rec('look', 'peak', lo, hi, mid)
                if mountain_arr.get(mid) < mountain_arr.get(mid + 1):
                    lo = mid + 1
                    rec('up', 'peak', lo, hi, mid)
                else:
                    hi = mid
                    rec('down', 'peak', lo, hi, mid)
            peak = lo
            rec('found', 'peak', lo, hi, peak=peak)
            lo, hi = 0, peak
            while lo <= hi:
                mid = lo + (hi - lo) // 2
                a, b = lo, hi
                val = mountain_arr.get(mid)
                if val == target:
                    rec('hit', 'left', lo, hi, mid, peak=peak)
                    try:                                         # so the step is tied to the return line
                        return mid
                    finally:
                        rec('done', 'left', mid, mid, mid, peak=peak, ans=mid)
                if val < target:
                    lo = mid + 1
                    rec('low', 'left', lo, hi, mid, peak=peak, was=(a, b))
                else:
                    hi = mid - 1
                    rec('high', 'left', lo, hi, mid, peak=peak, was=(a, b))
            lo, hi = peak + 1, n - 1
            rec('turn', 'right', lo, hi, peak=peak)
            while lo <= hi:
                mid = lo + (hi - lo) // 2
                a, b = lo, hi
                val = mountain_arr.get(mid)
                if val == target:
                    rec('hit', 'right', lo, hi, mid, peak=peak)
                    try:
                        return mid
                    finally:
                        rec('done', 'right', mid, mid, mid, peak=peak, ans=mid)
                if val > target:
                    lo = mid + 1
                    rec('high', 'right', lo, hi, mid, peak=peak, was=(a, b))
                else:
                    hi = mid - 1
                    rec('low', 'right', lo, hi, mid, peak=peak, was=(a, b))
            try:
                return -1
            finally:
                rec('done', 'right', lo, hi, peak=peak, ans=-1)

    want = arr.index(target) if target in arr else -1
    assert Solution().findInMountainArray(target, mountain) == want and len(mountain.asked) <= 100
    return events


def words(e, arr, target, notes, seen):
    k, ph, lo, hi, m = e['kind'], e['phase'], e['lo'], e['hi'], e['mid']
    notes = notes or {}
    note = notes.get({'found': 'peak', 'turn': 'down'}.get(k, k)) or notes.get((ph, k, m), '')
    first = (ph, k) not in seen
    seen.add((ph, k))
    if k == 'start':
        return (f"Where is the first {target}? The numbers are hidden, and we may only ask for a few of them.",
                note or "They go up to a peak, and then down. First, find the peak.", KEY if note else 2.8)
    if k == 'look':
        return (f"The middle of {lo} to {hi} is index {m}. Ask for index {m} and index {m + 1}.",
                note or ("Will it go up or down from here?" if first else ''), KEY if first else STEP)
    if k in ('up', 'down') and ph == 'peak':
        a, b = arr[m], arr[m + 1]
        if k == 'up':
            return f"{a} and then {b}: it goes up. So the peak is further to the right.", note or (f"Index {m} is out, and the search goes on from index {m + 1}." if first else ''), 2.2 if first else STEP
        return f"{a} and then {b}: it goes down. So the peak is at index {m}, or before it.", note or (f"The {a} could be the peak itself, so it stays in." if first else ''), 2.4 if first else STEP
    if k == 'found':
        return (f"Only index {lo} is left, so that's the peak. Now search the way up, from 0 to {lo}.",
                note or "Here the numbers rise, so a normal binary search works. This side comes first, because it has the smaller indices.", KEY)
    if k == 'turn':
        return (f"There's no {target} on the way up. Now search the way down, from index {lo} to {hi}.",
                note or "The large numbers are on the left now. So left and right change places.", KEY)
    v = arr[m] if m is not None else None
    if k == 'hit':
        return f"Index {m} says {v}. That's the target!", note, KEY if note else STEP
    if k in ('low', 'high'):
        a, b = e['was']
        side = 'right' if lo > m else 'left'
        size = 'small' if k == 'low' else 'large'
        bigger = 'larger' if k == 'low' else 'smaller'
        head = f"The middle of {a} to {b} is index {m}, and it says {v}. Too {size}, so go {side}."
        return head, note or (f"On this side of the mountain, the {bigger} numbers are on the {side}." if first else ''), KEY if note or first and ph == 'right' else 2.0
    n_asked = len(e['asked'])
    if e['ans'] < 0:
        return f"Nothing is left. There's no {target}, so return -1.", note or f"We asked {n_asked} times.", END
    also = [i for i in range(len(arr)) if arr[i] == target and i != e['ans']]
    return (f"The answer is index {e['ans']}, after asking {n_asked} times.",
            note or (f"There's another {target} at index {also[0]}, but it comes later. That's why the way up is searched first." if also else ''), END)


def build(arr, target, subtitle, notes=None):
    n = len(arr)
    sc = Scene('#1095 Find in Mountain Array', subtitle, side_width=200)
    legend = [(style('window')[1], 'target or peak can be here'), (ACTIVE, 'asked now'), (style('land')[1], 'the peak')]
    top, low = max(arr), min(arr)
    spot = {i: (0.05 + 0.9 * i / (n - 1), 1 - (v - low) / (top - low)) for i, v in enumerate(arr)}
    seen = set()
    for e in trace(arr, target):
        k, lo, hi, m, peak = e['kind'], e['lo'], e['hi'], e['mid'], e.get('peak')
        st = {i: 'window' if lo <= i <= hi else 'muted' for i in range(n)}
        ptr = {'lo': lo, 'hi': hi} if lo <= hi else {}
        if peak is not None and peak != m:
            st[peak] = 'land' if not lo <= peak <= hi or k == 'found' else st[peak]
        if m is not None:
            st[m] = 'good' if k in ('hit', 'done') else 'active'
            ptr['mid'] = m
        if k in ('look', 'up', 'down') and e['phase'] == 'peak':
            st[m + 1] = 'active'
        if k == 'done':
            ptr = {'here': m} if e['ans'] >= 0 else {}
        shown = {i: v if i in e['asked'] else '?' for i, v in enumerate(arr)}
        hill = GraphView(spot, [(i, i + 1) for i in range(n - 1)], styles=st, text=shown, height=190)
        row = ArrayView([shown[i] for i in range(n)], st, pointers=ptr, cell=50)
        items = [(f'get({i}) = {arr[i]}', 'good' if k in ('hit', 'done') and i == m else None) for i in e['asked']]
        cap, sub, hold = words(e, arr, target, notes, seen)
        sc.frame([hill, row], cap, sub, hold, side=StackView(items, 'Asked', note='newest on top', empty='(nothing yet)'),
                 counters={'target': target, 'asked': len(e['asked'])}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for arr, t, want in SAMPLES:                                # all first attempts pass LeetCode's examples
        assert one_direction(arr, t) == no_peak(arr, t) == without_peak(arr, t) == want
    arr, t = HARD_DOWN
    assert arr.index(t) == 5 and one_direction(arr, t) == no_peak(arr, t) == -1
    arr, t = HARD_PEAK
    assert arr.index(t) == 3 and without_peak(arr, t) == -1
    return [
        (build(*HARD_DOWN, 'Hard example: [1,3,7,9,8,6,4,2,0], target = 6. It\'s only on the way down. Answer: 5.', NOTES_DOWN),
         "Search the way down like a normal sorted list, with \"too small, so go right\". That passes both of LeetCode's examples, and so does one single binary "
         "search without looking for the peak. Here, both walk away from the 6 and return -1. It's at index 5."),
        (build(*HARD_PEAK, 'Hard example: [0,3,6,9,8,5,2], target = 9. The target is the peak itself. Answer: 3.', NOTES_PEAK),
         "Search before the peak, then search after the peak. That sounds complete, and it passes both of LeetCode's examples. But then nobody checks the peak itself. "
         "Here, that version returns -1. The answer is index 3."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'LeetCode example 1: mountainArr = [1,2,3,4,5,3,1], target = 3')
    finish(sc, 1095, "Watch how few numbers show up. Once the peak is known, the way up is searched first, because the smaller index wins.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
