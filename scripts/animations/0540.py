#!/usr/bin/env python3
"""#540 Single Element in a Sorted Array: boxes of two are fine up to the single number, and broken from there on.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLE = [1, 1, 2, 3, 3, 4, 4, 8, 8]                            # LeetCode example 1
SAMPLE2 = [3, 3, 7, 7, 10, 11, 11]                              # LeetCode example 2
# Notes are keyed by (kind, round) or 'done', and hold the frame.
SAMPLE_NOTES = {
    ('differ', 1): "A 3 and a 4 share a box. Somebody without a partner has already pushed them over.",
    ('even', 3): "Position 1 is the second half of a box. A box always starts at an even position.",
    ('same', 3): "This box is fine, so nobody is alone up to here.",
}

# Hard examples (interactive page only), each breaking a first attempt.
# 1) Comparing at the middle without making it even. It passes LeetCode's first example.
HARD_ODD = [5, 5, 7, 8, 8, 12, 12, 20, 20, 21, 21, 30, 30]
NOTES_ODD = {
    ('even', 2): "Stay on position 3, and you'd find two 8s there. They look like a fine pair, and you'd turn right.",
    ('differ', 2): "The 8s are partners, but they sit across two boxes. So the single number is here or further left.",
    ('same', 3): "The last fine box. Whatever comes right after it is alone.",
    'done': "Without the step back to an even position, you'd end up on the right side and answer 20.",
}
# 2) Asking whether the middle differs from both of its neighbors. It passes both of LeetCode's examples.
HARD_LAST = [2, 2, 4, 4, 6, 6, 9, 9, 13, 13, 15, 15, 16]
NOTES_LAST = {
    ('same', 1): "The first half is fine. If a number is alone, it's on the right.",
    ('same', 2): "The last full box is fine as well. What's left is one number, and it has no neighbor on its right.",
    'done': "We never had to look to the right of the 16. A check on both neighbors does, and it crashes there.",
}


def by_counting(nums):
    return next(v for v in nums if nums.count(v) == 1)


def without_rounding(nums):
    """First attempt 1: the same search, but the middle stays where it is."""
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if nums[mid] == nums[mid + 1]:
            lo = mid + 2
        else:
            hi = mid
    return nums[lo]


def both_neighbors(nums):
    """First attempt 2: is the middle different from the number before it and the number after it?"""
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = lo + (hi - lo) // 2
        if nums[mid] != nums[mid - 1] and nums[mid] != nums[mid + 1]:
            return nums[mid]
        if (nums[mid] == nums[mid + 1]) == (mid % 2 == 0):
            lo = mid + 1
        else:
            hi = mid - 1


def crashes(nums):
    try:
        both_neighbors(nums)
    except IndexError:
        return True
    return False


def trace(nums):
    events = []
    st = {'round': 0}

    def rec(kind, lo, hi, mid=None, **kw):
        events.append(dict(kind=kind, lo=lo, hi=hi, mid=mid, **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def singleNonDuplicate(self, nums: list[int]) -> int:
            lo, hi = 0, len(nums) - 1
            rec('start', lo, hi)
            while lo < hi:
                mid = lo + (hi - lo) // 2
                st['round'] += 1
                rec('middle', lo, hi, mid)
                if mid % 2 == 1:
                    mid -= 1
                    rec('even', lo, hi, mid)
                if nums[mid] == nums[mid + 1]:
                    rec('same', lo, hi, mid)
                    lo = mid + 2
                    rec('right', lo, hi)
                else:
                    rec('differ', lo, hi, mid)
                    hi = mid
                    rec('left', lo, hi)
            try:                                                # so the step is tied to the return line
                return nums[lo]
            finally:
                rec('done', lo, hi)

    assert Solution().singleNonDuplicate(list(nums)) == by_counting(nums)
    return events


def words(e, nums, notes, seen):
    k, m = e['kind'], e['mid']
    note = notes.get(k if k == 'done' else (k, e['round']))
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return ("Put the numbers into boxes of two. The single one is somewhere between lo and hi.",
                "Boxes before it hold two equal numbers. From the single number on, they don't.", 2.2)
    if k == 'middle':
        return (f"Round {e['round']}. The middle is position {m}.",
                "That's an even position, so a box starts here." if m % 2 == 0 and first else '', 1.3)
    if k == 'even':
        return f"{m + 1} is odd, so go back one, to position {m}.", note or "Now we're at the start of a box.", KEY if note else 1.8
    if k == 'same':
        return f"Two {nums[m]}s. This box is fine.", note or "Then every box before it is fine too. Nothing has shifted yet.", KEY if note else STEP
    if k == 'differ':
        return f"{nums[m]} and {nums[m + 1]} are different. This box is broken.", note or "Then every box after it is broken too. The shift has already happened.", KEY if note else STEP
    if k == 'right':
        return f"Look further right. lo jumps past the box, to position {e['lo']}.", '', 1.5
    if k == 'left':
        return (f"The answer is at position {e['hi']} or further left, so hi moves to {e['hi']}.",
                "We keep the left number of the box, because it could be the single one." if first else '', 1.8 if first else 1.4)
    return (f"lo and hi have met. The single number is {nums[e['lo']]}.",
            note or f"{e['round']} rounds for {len(nums)} numbers. For 99,999 numbers it's never more than 16.", END)


def build(nums, subtitle, notes):
    sc = Scene('#540 Single Element in a Sorted Array: find the first broken box', subtitle, side_width=250)
    legend = [(ACTIVE, 'the box we open'), (style('window')[1], 'still possible'), (style('muted')[1], 'ruled out')]
    seen, boxes = set(), []
    row = {}                                                    # box number -> 'same' or 'diff', also for boxes we can conclude
    for e in trace(nums):
        k, m = e['kind'], e['mid']
        st = {i: 'window' if e['lo'] <= i <= e['hi'] else 'muted' for i in range(len(nums))}
        if k in ('middle', 'even'):
            st[m] = 'active'
            if m % 2 == 0:
                st[m + 1] = 'active'
        if k in ('same', 'differ'):
            st[m] = st[m + 1] = 'good' if k == 'same' else 'bad'
            boxes.append((f'{m} and {m + 1}', f'{nums[m]} {"=" if k == "same" else "≠"} {nums[m + 1]}', 'good' if k == 'same' else 'bad'))
            for b in range(m // 2 + 1) if k == 'same' else range(m // 2, len(nums) // 2):
                row[b] = 'same' if k == 'same' else 'diff'
        if k == 'done':
            st[e['lo']] = 'good'
        last = len(nums) // 2                                   # the last box holds only one number
        look = {b: 'good' if v == 'same' else 'bad' for b, v in row.items()}
        look[last] = 'muted'
        cap, sub, hold = words(e, nums, notes, seen)
        rows = [r if j == len(boxes) - 1 and k in ('same', 'differ') else (r[0], r[1]) for j, r in enumerate(boxes)]
        sc.frame([ArrayView(nums, styles=st, pointers={'lo': e['lo'], 'hi': e['hi'], 'mid': m}, window=(e['lo'], e['hi'])),
                  TextView(['What we know about the boxes, from left to right:']),
                  ArrayView([row.get(b, '?') for b in range(last)] + ['one'], styles=look, indices=False, cell=58)],
                 cap, sub, hold, side=MapView(rows, 'Boxes we opened', headers=('positions', 'numbers'), empty='(none yet)'),
                 counters={'round': e['round']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert without_rounding(SAMPLE) == by_counting(SAMPLE) == 2 and without_rounding(SAMPLE2) == 7
    assert both_neighbors(SAMPLE) == 2 and both_neighbors(SAMPLE2) == 10
    assert by_counting(HARD_ODD) == 7 and without_rounding(HARD_ODD) == 20
    assert by_counting(HARD_LAST) == 16 and crashes(HARD_LAST) and crashes([1])
    return [(build(HARD_ODD, 'Hard example: 13 numbers, and the middle lands on an odd position.', NOTES_ODD),
             "It's easy to forget that the middle has to be even. LeetCode's first example still works without it. Here you'd compare the two 8s, turn "
             "right, and answer 20. The answer is 7."),
            (build(HARD_LAST, 'Hard example: the single number is the very last one.', NOTES_LAST),
             "Asking if the middle differs from both neighbors sounds natural, and it passes both of LeetCode's examples. Here the answer is the 16 at "
             "the end. It has no neighbor on its right, so that version crashes.")]


def main():
    args = cli()
    sc = build(SAMPLE, 'Positions 0 and 1 are a box, 2 and 3 are the next one, and so on.', SAMPLE_NOTES)
    finish(sc, 540, "Watch the box with the 3 and the 4: they aren't partners, so somebody further left has pushed the whole row over by one.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
