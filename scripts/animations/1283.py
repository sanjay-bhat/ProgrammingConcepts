#!/usr/bin/env python3
"""#1283 Find the Smallest Divisor Given a Threshold: binary search for the border between "too small" and "works".

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The numbers are shown as boards that are cut into pieces of
at most `mid`, because that's what rounding up counts.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 2, 5, 9], 6)                                         # LeetCode example 1
SAMPLES = [(MAIN, 5), (([44, 22, 33, 11, 1], 5), 44)]

# Hard examples (interactive page only). Each breaks first attempts that pass both of LeetCode's examples.
# Notes are keyed by the divisor that is tried, or by 'done'.
# 1) Try only the numbers that are in the array.
HARD_BETWEEN = ([13, 14, 11], 9)
NOTES_BETWEEN = {
    7: "7 isn't in the array, and it works anyway. So the answer can't be larger than 7.",
    'done': "Try only 11, 13 and 14, and you'd return 11. The best divisor is in none of the places where you looked.",
}
# 2) Everything divides evenly, and the sum hits the threshold exactly.
HARD_EXACT = ([4, 8, 12], 6)
NOTES_EXACT = {
    4: "Every number divides evenly here, so nothing's rounded. And 6 is exactly the threshold, and that's allowed.",
    'done': "Divide and always add 1, and you'd return 5. Ask for less than the threshold, and you'd return 6.",
}


def by_trying(nums, threshold, count=lambda x, d: math.ceil(x / d), fits=lambda total, limit: total <= limit):
    """Every divisor from 1 on. The slow, certain answer, or a first attempt if other arguments are given."""
    top = max(nums)
    return next((d for d in range(1, top) if fits(sum(count(x, d) for x in nums), threshold)), top)


def trace(nums, threshold):
    events, st = [], {}

    def rec(kind, **kw):
        events.append(dict(kind=kind, **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def smallestDivisor(self, nums: list[int], threshold: int) -> int:
            lo, hi = 1, max(nums)
            st.update(lo=lo, hi=hi)                             # display only
            rec('start')
            while lo < hi:
                mid = lo + (hi - lo) // 2
                rec('mid', mid=mid)
                total = sum(math.ceil(n / mid) for n in nums)
                rec('sum', mid=mid, total=total)
                if total <= threshold:
                    hi = mid
                    st.update(hi=hi)                            # display only
                    rec('works', mid=mid, total=total)
                else:
                    lo = mid + 1
                    st.update(lo=lo)                            # display only
                    rec('fails', mid=mid, total=total)
            try:                                                # so the step is tied to the return line
                return lo
            finally:
                rec('done')

    assert Solution().smallestDivisor(nums, threshold) == by_trying(nums, threshold)
    return events


def pieces(x, d):
    """13 with d = 5 -> [5, 5, 3]."""
    return [d] * (x // d) + ([x % d] if x % d else [])


def build(case, subtitle, notes=None):
    nums, threshold = case
    top, notes, tried = max(nums), notes or {}, []
    sc = Scene('#1283 Smallest Divisor: find the border', subtitle, side_width=250)
    legend = [(style('window')[1], 'the pieces'), (style('bad')[1], 'too small'), (style('good')[1], 'works'), (style('active')[1], 'tried now')]
    count = 0
    for e in trace(nums, threshold):
        k, lo, hi, mid, total = e['kind'], e['lo'], e['hi'], e.get('mid'), e.get('total')
        looks = {d - 1: 'bad' if d < lo else 'good' for d in range(1, top + 1) if d < lo or d >= hi}
        if k in ('mid', 'sum'):
            looks[mid - 1] = 'active'
        note, hold = '', 1.6
        rows = {x: '' for x in range(len(nums))}
        if k == 'start':
            cap = f"Divide {', '.join(map(str, nums[:-1]))} and {nums[-1]} by the same number, round up, and add. The sum may be {threshold} at most."
            note, hold = f"Which divisor is the smallest one? {top} always works, because then every number counts as 1.", 3.8
        elif k == 'mid':
            count += 1
            cap = f"Try the middle between {lo} and {hi}: the divisor {mid}."
            note = "Every number is cut into pieces that are at most this long." if count == 1 else ''
            hold = 2.4 if count == 1 else 1.3
        elif k == 'sum':
            each = [math.ceil(x / mid) for x in nums]
            cap = f"{' + '.join(map(str, each))} = {total}. " + (f"That's {'exactly' if total == threshold else 'within'} the threshold of {threshold}." if total <= threshold else f"That's more than {threshold}.")
            note = "A shorter piece at the end counts, too. That's the rounding up." if count == 1 else ''
            hold = 2.3 if count == 1 else 1.8
            tried.append((str(mid), str(total), 'good' if total <= threshold else 'bad'))
        elif k == 'works':
            cap = f"{mid} works, and so does everything larger. We keep it, because it could be the answer."
            note = notes.get(mid, f"What's left is {lo} to {hi}." if lo < hi else '')
            hold = KEY if mid in notes or count == 1 else 1.8
        elif k == 'fails':
            cap = f"{mid} is too small, and so is everything below it."
            note = notes.get(mid, f"What's left is {lo} to {hi}." if lo < hi else f"Only {lo} is left.")
            hold = KEY if mid in notes or lo == hi else 1.8
        else:
            cap = f"The smallest divisor that works is {lo}."
            note, hold = notes.get('done', f"With {count} tries, we found the border between the ones that are too small and the ones that work."), END
        d = mid or (lo if k == 'done' else None)
        show = d is not None and k != 'mid'
        line = ArrayView([str(x) for x in range(1, top + 1)], looks, pointers={'lo': lo - 1, 'hi': hi - 1, **({'mid': mid - 1} if k in ('mid', 'sum') else {})}, indices=False, cell=48 if top < 10 else 36 if top < 13 else 32)
        boards = []
        for x in nums:
            cut = pieces(x, d) if d else [x]
            boards.append(ArrayView(cut, {q: 'window' for q in range(len(cut))} if d else {}, indices=False, cell=36,
                                    title=f"{x:>2} gives {len(cut) if show else '?'}" if d else f'{x:>2}        '))
        side = MapView(tried, 'Tried so far', headers=('divisor', 'sum'), empty='(nothing yet)')
        sc.frame([line, *boards], cap, note, hold, side=side, legend=legend, counters={'threshold': threshold})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    only_given = lambda nums, limit: min(d for d in nums if sum(math.ceil(x / d) for x in nums) <= limit)
    add_one = lambda nums, limit: by_trying(nums, limit, count=lambda x, d: x // d + 1)
    below = lambda nums, limit: by_trying(nums, limit, fits=lambda total, most: total < most)
    for case, want in SAMPLES:
        assert by_trying(*case) == only_given(*case) == add_one(*case) == below(*case) == want
    assert by_trying(*HARD_BETWEEN) == 5 and only_given(*HARD_BETWEEN) == 11
    assert by_trying(*HARD_EXACT) == 4 and add_one(*HARD_EXACT) == 5 and below(*HARD_EXACT) == 6
    return [
        (build(HARD_BETWEEN, 'Hard example: nums = [13, 14, 11], threshold = 9. The answer is not one of the numbers. Answer: 5.', NOTES_BETWEEN),
         "In both of LeetCode's examples, the answer is a number from the array: 5 and 44. So why not try only those? "
         "Because here, the smallest one of them that works is 11, and the right answer is 5."),
        (build(HARD_EXACT, 'Hard example: nums = [4, 8, 12], threshold = 6. Everything divides evenly. Answer: 4.', NOTES_EXACT),
         "Two small mistakes pass both of LeetCode's examples: rounding up by always adding 1, and accepting only sums below the threshold. "
         "Here, every number divides evenly, and the sum is exactly the threshold. The first mistake returns 5, the second one returns 6, and the right answer is 4."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = [1, 2, 5, 9], threshold = 6')
    finish(sc, 1283, "Red is too small, green works. Each try colors half of what's left, until red and green touch.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
