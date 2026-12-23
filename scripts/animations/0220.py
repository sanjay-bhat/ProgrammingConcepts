#!/usr/bin/env python3
"""#220 Contains Duplicate III: one number per bucket, and only the two buckets next door need comparing.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 5, 9, 1, 5, 9], 2, 3)                     # LeetCode example 2: false
SAMPLES = [(([1, 2, 3, 1], 3, 0), True), (MAIN, False)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, position), replace the second caption line and hold the frame.
# 1) Looking only in the number's own bucket: 3 and 4 are close, but in different buckets.
HARD_NEXT = ([10, 3, 14, 4], 2, 1)
NOTES_NEXT = {
    ('store', 1): "This bucket ends at 3. A 4 would be right next to it, and still in another bucket.",
    ('match', 3): "4 has a bucket to itself. If that's the only place you look, you miss the 3 next door.",
    'done': "Look only in the same bucket, and you'd return false.",
}
# 2) Dividing negatives towards zero: -3 / 4 and 2 / 4 both give 0, so -3 and 2 look like a match.
HARD_NEGATIVE = ([-3, 9, 2, -8], 2, 3)
NOTES_NEGATIVE = {
    ('store', 0): "C#, Go and Rust round -3 / 4 to 0, which is the bucket for 0 to 3. It has to be rounded down.",
    ('far', 2): "If -3 had been rounded into this bucket, 2 would have met it there, and it would look like a match.",
    'done': "Round towards zero, and you'd return true for -3 and 2, which are 5 apart.",
}


def check(nums, k, t, bucket, neighbours=True):
    """The notebook's solution, with the bucket rule and the look next door as options."""
    held, w = {}, t + 1
    for i, x in enumerate(nums):
        b = bucket(x, w)
        if b in held or (neighbours and any(j in held and abs(x - held[j]) <= t for j in (b - 1, b + 1))):
            return True
        held[b] = x
        if i >= k:
            held.pop(bucket(nums[i - k], w), None)
    return False


def plain_solution(nums, k, t):
    return check(nums, k, t, lambda x, w: x // w)


def same_bucket_only(nums, k, t):
    """First attempt 1: never look next door."""
    return check(nums, k, t, lambda x, w: x // w, neighbours=False)


def towards_zero(nums, k, t):
    """First attempt 2: divide like C#, Go or Rust do, without fixing negatives."""
    return check(nums, k, t, lambda x, w: abs(x) // w * (1 if x >= 0 else -1))


def brute(nums, k, t):
    return any(abs(nums[i] - nums[j]) <= t for i in range(len(nums)) for j in range(max(0, i - k), i))


def trace(nums, indexDiff, valueDiff):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, held=dict(buckets), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def containsNearbyAlmostDuplicate(self, nums: list[int], indexDiff: int, valueDiff: int) -> bool:
            nonlocal buckets
            if valueDiff < 0:
                return False
            buckets = {}
            w = valueDiff + 1
            rec('start')

            def get_id(x: int) -> int:
                return x // w

            for i, num in enumerate(nums):
                bid = get_id(num)
                rec('place', i=i, num=num, bid=bid)
                if bid in buckets:
                    rec('same', i=i, num=num, bid=bid, other=buckets[bid], at=bid)
                    try:                                       # so the step is tied to the return line
                        return True
                    finally:
                        rec('yes', i=i, num=num, bid=bid, other=buckets[bid], at=bid)
                if bid - 1 in buckets and abs(num - buckets[bid - 1]) <= valueDiff:
                    rec('match', i=i, num=num, bid=bid, other=buckets[bid - 1], at=bid - 1)
                    try:                                       # so the step is tied to the return line
                        return True
                    finally:
                        rec('yes', i=i, num=num, bid=bid, other=buckets[bid - 1], at=bid - 1)
                if bid - 1 in buckets:                         # display only
                    rec('far', i=i, num=num, bid=bid, other=buckets[bid - 1], at=bid - 1)
                if bid + 1 in buckets and abs(num - buckets[bid + 1]) <= valueDiff:
                    rec('match', i=i, num=num, bid=bid, other=buckets[bid + 1], at=bid + 1)
                    try:                                       # so the step is tied to the return line
                        return True
                    finally:
                        rec('yes', i=i, num=num, bid=bid, other=buckets[bid + 1], at=bid + 1)
                if bid + 1 in buckets:                         # display only
                    rec('far', i=i, num=num, bid=bid, other=buckets[bid + 1], at=bid + 1)
                buckets[bid] = num
                rec('store', i=i, num=num, bid=bid)
                if i >= indexDiff:
                    gone = nums[i - indexDiff]                 # display only
                    del buckets[get_id(nums[i - indexDiff])]
                    rec('drop', i=i, num=num, bid=bid, gone=gone, at=gone // w)
            try:                                               # so the step is tied to the return line
                return False
            finally:
                rec('no', i=len(nums))

    buckets = {}
    got = Solution().containsNearbyAlmostDuplicate(nums, indexDiff, valueDiff)
    assert got == plain_solution(nums, indexDiff, valueDiff) == brute(nums, indexDiff, valueDiff)
    return events


def span(b, w):
    return f'{b * w}' if w == 1 else f'{b * w} to {b * w + w - 1}'


def words(e, k, t, notes, seen):
    kd, w = e['kind'], t + 1
    i, own = e.get('i'), notes is None
    note = (notes or {}).get('done' if kd in ('yes', 'no') else (kd, i))
    hold = KEY if note else STEP
    if kd == 'start':
        return (f"Cut the number line into buckets that are {w} numbers wide, one more than the difference we allow.",
                "Two numbers in the same bucket are always close enough. Two or more buckets apart, they never are.", KEY)
    if kd == 'place':
        near = [b for b in (e['bid'] - 1, e['bid'] + 1) if b in e['held']]
        cap = f"{e['num']} belongs in the bucket for {span(e['bid'], w)}."
        if e['bid'] in e['held']:
            return cap, note or '', hold
        if not e['held']:
            return cap + " No bucket holds anything yet.", note or '', hold
        rest = " It's empty, so look next door." if near else " It's empty, and so are the two next door."
        if own and i == 3:
            return cap + rest, "The first 1 was in here, but it's three places back, so it has been removed. That's what we want.", KEY
        return cap + rest, note or '', hold
    if kd == 'far':
        d = abs(e['num'] - e['other'])
        first = own and 'far' not in seen
        seen.add('far')
        return (f"Next door is {e['other']}. It's {d} away from {e['num']}, and only {t} is allowed. No match.",
                note or ("Being neighbours isn't enough. The numbers themselves have to be compared." if first else ''), KEY if note or first else STEP)
    if kd == 'same':
        return f"This bucket already holds {e['other']}, so the two are close enough.", note or '', KEY
    if kd == 'match':
        return f"Next door is {e['other']}. It's only {abs(e['num'] - e['other'])} away from {e['num']}. That's a match!", note or '', KEY
    if kd == 'store':
        return f"Put {e['num']} in its bucket.", note or '', KEY if note else 0.9
    if kd == 'drop':
        first = own and 'drop' not in seen
        seen.add('drop')
        return (f"Take out {e['gone']}. It's too far back for the next number.",
                note or (f"The next number may only look {k} places back." if first else ''), STEP)
    if kd == 'yes':
        return "Close in position and close in value, so return true.", note or "Three lookups for each number: O(n) time.", END
    return "No number found a partner, so return false.", note or "Three lookups for each number, however wide the window is: O(n) time.", END


def build(nums, k, t, subtitle, notes=None):
    sc = Scene('#220 Contains Duplicate III: look in three buckets', subtitle)
    legend = [(ACTIVE, 'this number'), (style('window')[1], 'near enough in position'), (style('gold')[1], 'compared with'), (style('good')[1], 'a match')]
    w, seen = t + 1, set()
    lo, hi = min(nums) // w, max(nums) // w
    for e in trace(nums, k, t):
        kd, i, held = e['kind'], e.get('i'), e['held']
        hit = kd in ('match', 'same', 'yes')
        st = {}
        for j in range(len(nums)):
            if i is None:
                continue
            first = i - k + (1 if kd == 'drop' else 0)             # the oldest one still held
            st[j] = 'plain' if j > i else 'active' if j == i else 'window' if j >= first else 'muted'
        if hit:
            st[i] = 'good'
            st[max(j for j in range(i) if nums[j] == e['other'])] = 'good'
        bs = {(0, b - lo): 'window' if b in held else 'muted' for b in range(lo, hi + 1)}
        vals = [held.get(b) for b in range(lo, hi + 1)]
        if kd in ('place', 'far', 'store', 'match', 'same', 'yes'):
            c = e['bid'] - lo
            bs[(0, c)] = 'good' if hit else 'active'
            vals[c] = e['num']
        if kd in ('far', 'match', 'same', 'yes'):
            bs[(0, e['at'] - lo)] = 'good' if hit else 'gold'
        cols = hi - lo + 1
        views = [ArrayView(nums, st, pointers={'i': i} if i is not None and i < len(nums) else {}, title='nums', cell=54),
                 DPTableView([vals], col_labels=[span(b, w) for b in range(lo, hi + 1)], styles=bs, title='Buckets', max_cell=84, gap=10 if cols > 7 else 16)]
        cap, sub, hold = words(e, k, t, notes, seen)
        sc.frame(views, cap, sub, hold, legend=legend, counters={'in buckets': len(held)})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for args, want in SAMPLES:                                 # both shortcuts pass both samples
        assert plain_solution(*args) == same_bucket_only(*args) == towards_zero(*args) == want
    assert plain_solution(*HARD_NEXT) is True and same_bucket_only(*HARD_NEXT) is False
    assert plain_solution(*HARD_NEGATIVE) is False and towards_zero(*HARD_NEGATIVE) is True
    return [
        (build(*HARD_NEXT, 'Hard example: nums = [10,3,14,4], indexDiff = 2, valueDiff = 1. Answer true.', NOTES_NEXT),
         "3 and 4 are as close as can be, but they fall in different buckets. Looking only in a number's own bucket passes both "
         "samples and returns false here. The answer is true."),
        (build(*HARD_NEGATIVE, 'Hard example: nums = [-3,9,2,-8], indexDiff = 2, valueDiff = 3. Answer false.', NOTES_NEGATIVE),
         "This one has negative numbers. If the division rounds towards zero, minus 3 and 2 land in the same bucket. Both samples pass "
         "that way, but here it returns true. They're 5 apart, so the answer is false."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'nums = [1,5,9,1,5,9]: two numbers at most 2 places apart that differ by at most 3?')
    finish(sc, 220, "Watch the second 1 arrive: its bucket is empty, because the first 1 was three places back and has already been "
                    "taken out.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
