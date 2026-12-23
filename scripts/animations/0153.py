#!/usr/bin/env python3
"""#153 Find Minimum in Rotated Sorted Array: compare the middle with the right end.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

NUMS = [4, 5, 6, 7, 0, 1, 2]          # LeetCode example 2

# The hard example (interactive page only): the very first middle IS the minimum. Moving hi
# to mid - 1 passes all three of LeetCode's samples, then steps past the 2 here and returns
# 23. Answer: 2. Notes are keyed by event number or 'done' and replace that frame's second
# caption line, or both lines if it's a pair (held as a KEY moment).
HARD = [23, 29, 31, 37, 41, 2, 3, 5, 7, 11, 13]
HARD_NOTES = {
    0: ("Two sorted runs: 23 to 41 (high), then 2 to 13 (low).",
        "The high run has 5 numbers and the low run has 6. Watch where the first middle lands."),
    2: ("2 ≤ 13: the middle is in the low run, and it happens to be the minimum already.",
        "The code can't know that yet, so it keeps mid. Writing hi = mid - 1 would throw the 2 away for good."),
    4: "Now the right end is the 2 itself. Everything left in the high run is bigger, so the search walks back to it.",
    'done': ("lo and hi meet at index 5. The minimum is 2.",
             "With hi = mid - 1, only 23 to 41 would have been left after the first step, and the answer would have been 23."),
}


def trace(nums):
    events, log = [], []

    def rec(kind, **kw):
        events.append(dict(kind=kind, log=list(log), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    lo, hi = 0, len(nums) - 1
    rec('start', lo=lo, hi=hi, mid=None)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        rec('compare', lo=lo, hi=hi, mid=mid)
        if nums[mid] > nums[hi]:
            log.append((mid, hi, True))
            lo = mid + 1
            rec('right', lo=lo, hi=hi, mid=mid, was=log[-1])
        else:
            log.append((mid, hi, False))
            hi = mid
            rec('left', lo=lo, hi=hi, mid=mid, was=log[-1])
    rec('done', lo=lo, hi=hi, mid=None)
    return events


def words(e, n, idx=None, notes=None):
    cap, sub, hold = _words(e, n)
    if notes is None:
        return cap, sub, hold
    note = notes.get('done' if e['kind'] == 'done' else idx)
    if note:
        cap, sub = note if isinstance(note, tuple) else (cap, note)
        return cap, sub, (END if e['kind'] == 'done' else KEY)
    if e['kind'] == 'compare' and idx > 1:
        sub = ""
    return cap, sub, STEP


def _words(e, n):
    k = e['kind']
    if k == 'start':
        return ("Two sorted runs: 4 5 6 7 (high), then 0 1 2 (low).",
                "The minimum is where the low run starts. Every step asks: which run is the middle in?", KEY)
    if k == 'compare':
        m, h = e['mid'], e['hi']
        return (f"Middle is index {m} ({n[m]}). Compare it with the right end, index {h} ({n[h]}).",
                "The right end is always in the low run, so it's the reference point.", STEP)
    if k == 'right':
        m, h = e['was'][0], e['was'][1]
        return (f"{n[m]} > {n[h]}: the middle is in the high run, so the drop is to its right.",
                f"{n[m]} can't be the minimum, so step past it: lo = {e['lo']}.", KEY)
    if k == 'left':
        m, h = e['was'][0], e['was'][1]
        if n[m] == min(n):
            return (f"{n[m]} ≤ {n[h]}: low run again, and this time the middle IS the minimum.",
                    f"That's why it's hi = mid, not mid - 1: mid - 1 would throw the {n[m]} away.", KEY)
        return (f"{n[m]} ≤ {n[h]}: the middle is in the low run.",
                f"The minimum is {n[m]} or something left of it. Keep mid: hi = {e['hi']}.", KEY)
    return (f"lo and hi meet at index {e['lo']}. The minimum is {n[e['lo']]}.",
            "Three comparisons for seven elements; 5,000 elements would take about 13.", END)


def build(nums, notes=None):
    low_start = nums.index(min(nums))
    sc = Scene('#153 Find Minimum in Rotated Sorted Array',
               f'nums = {nums}. Binary search: compare nums[mid] with nums[hi].')
    legend = [(style('gold')[1], 'high run'), (style('window')[1], 'low run, still in range'),
              (style('muted')[1], 'ruled out'), (ACTIVE, 'mid')]
    for idx, e in enumerate(trace(nums)):
        lo, hi, mid = e['lo'], e['hi'], e['mid']
        styles = {}
        for i in range(len(nums)):
            if not (lo <= i <= hi):
                styles[i] = 'muted'
            else:
                styles[i] = 'gold' if i < low_start else 'window'
        if e['kind'] == 'compare':
            styles[mid] = 'active'
            styles[hi] = 'land' if hi != mid else 'active'
        if e['kind'] == 'done':
            styles[lo] = 'good'
        ptrs = {'lo': lo, 'hi': hi} if e['kind'] != 'done' else {'min': lo}
        if e['kind'] == 'compare':
            ptrs = {'lo': lo, 'mid': mid, 'hi': hi}
        view = ArrayView(nums, styles, pointers=ptrs, window=(lo, hi), title='nums', cell=62 if len(nums) <= 7 else 38)
        rows = [(f'nums[{m}] vs nums[{h}]', f'{nums[m]} {">" if r else "≤"} {nums[h]}  ' +
                 ('go right' if r else 'keep mid'), 'gold' if r else 'window')
                for m, h, r in e['log']]
        cap, sub, hold = words(e, nums, idx, notes)
        sc.frame(view, cap, sub, hold,
                 side=MapView(rows, 'Comparisons', headers=('test', 'result'), empty='(none yet)'),
                 counters={'range': f'{lo}..{hi}'}, legend=legend)
    return sc


def skip_mid(nums):
    """First attempt: hi = mid - 1 in the low-run branch."""
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if nums[mid] > nums[hi]:
            lo = mid + 1
        else:
            hi = mid - 1
    return nums[lo]


def prove():
    """hi = mid - 1 passes LeetCode's samples and gets the hard example wrong."""
    answer = lambda nums: nums[trace(nums)[-1]['lo']]
    for nums in ([3, 4, 5, 1, 2], NUMS, [11, 13, 15, 17]):
        assert answer(nums) == skip_mid(nums) == min(nums)
    assert answer(HARD) == 2 and skip_mid(HARD) == 23


def hard():
    """Harder input for the interactive page (scripts/motion_build.py)."""
    prove()
    return build(HARD, HARD_NOTES), (
        "The very first middle lands on the minimum. Write hi = mid - 1 and all three LeetCode samples pass, "
        "but here the search steps past the 2 and returns 23.")


def main():
    args = cli()
    sc = build(NUMS)
    finish(sc, 153, "Watch the last comparison: the middle lands on the 0 itself, and hi = mid "
                    "(not mid - 1) is what keeps it in range.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
