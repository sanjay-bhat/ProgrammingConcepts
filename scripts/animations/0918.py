#!/usr/bin/env python3
"""#918 Maximum Sum Circular Subarray: the largest piece, and the smallest piece to leave out.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [5, -3, 5]                                                # LeetCode example 2
SAMPLES = [([1, -2, 3, -2], 3), (MAIN, 10), ([-3, -2, -3], -2)]

# Notes are keyed by (kind of step, position), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    ('high', 2): "Inside the list, that's the best there is: all three numbers.",
    ('low', 1): "The smallest piece is just as interesting. It's the part we'd like to leave out.",
    'done': "The last 5 and the first 5 are neighbours on the ring.",
}
# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# 1) Cutting the ring open behind its smallest number, then looking for the largest piece as usual.
HARD_CUT = [10, -4, -4, 10, -5, 10]
NOTES_CUT = {
    ('low', 2): "Two numbers of -4 together are worth less than the single -5 further on.",
    ('low', 4): "The -5 is the smallest number of all, but it doesn't belong to the smallest piece.",
    'done': "Cut the ring open at the -5, the smallest number, and you can't use the piece that goes across it. You'd get 22.",
}
# 2) Going over the end only if both the first and the last number are positive.
HARD_ENDS = [6, -9, 4, 3, -2]
NOTES_ENDS = {
    ('high', 3): "This is the best piece inside the list.",
    ('high', 4): "The -2 makes the piece worse. But behind it, the ring goes on with the 6.",
    'done': "It's worth taking the -2 along to get to the 6. Go over the end only if both ends are positive, and you'd get 7.",
}


def all_around(nums):
    """The slow, certain answer: every start and every length on the ring."""
    n = len(nums)
    return max(sum(nums[(i + k) % n] for k in range(m)) for i in range(n) for m in range(1, n + 1))


def largest_piece(nums):
    high = best = nums[0]
    for n in nums[1:]:
        high = max(high + n, n)
        best = max(best, high)
    return best


def cut_at_the_smallest(nums):
    """First attempt 1: turn the ring so that it ends with its smallest number, then search as in a normal list."""
    i = nums.index(min(nums)) + 1
    return largest_piece(nums[i:] + nums[:i])


def positive_ends_only(nums):
    """First attempt 2: 'a negative number at the end can't be part of the best piece'."""
    best = largest_piece(nums)
    if nums[0] > 0 and nums[-1] > 0:
        best = max(best, sum(nums) + largest_piece([-n for n in nums]))
    return best


def trace(nums):
    events = []
    st = dict(high_at=None, low_at=None, best_at=None, worst_at=None, total=0)

    def rec(kind, **kw):
        events.append({**st, 'kind': kind, **kw})

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxSubarraySumCircular(self, nums: list[int]) -> int:
            high = low = 0
            best = worst = nums[0]
            total = 0
            rec('start', i=None, high=high, low=low, best=best, worst=worst)
            i = -1                                               # display only
            for n in nums:
                i += 1                                           # display only
                old, was = high, best                            # display only
                high = max(high + n, n)
                st['high_at'] = (st['high_at'][0], i) if i and old > 0 else (i, i)  # display only
                if i == 0 or high > best:                        # display only
                    st['best_at'] = st['high_at']                # display only
                best = max(best, high)
                rec('high', i=i, old=old, high=high, low=low, best=best, worst=worst, better=i == 0 or best > was)
                old, was = low, worst                            # display only
                low = min(low + n, n)
                st['low_at'] = (st['low_at'][0], i) if i and old < 0 else (i, i)  # display only
                if i == 0 or low < worst:                        # display only
                    st['worst_at'] = st['low_at']                # display only
                worst = min(worst, low)
                total += n
                st['total'] = total                              # display only
                rec('low', i=i, old=old, high=high, low=low, best=best, worst=worst, better=i == 0 or worst < was)

            if best < 0:
                rec('negative', i=None, high=high, low=low, best=best, worst=worst)
                return best
            rec('compare', i=None, high=high, low=low, best=best, worst=worst)
            try:                                                 # so the last step is tied to the return line
                return max(best, total - worst)
            finally:
                rec('done', i=None, high=high, low=low, best=best, worst=worst)

    assert Solution().maxSubarraySumCircular(list(nums)) == all_around(nums)
    return events


def say(v):
    return f'minus {-v}' if v < 0 else str(v)


def words(e, nums, note):
    k, i = e['kind'], e['i']
    if k == 'start':
        return ("The best piece either lies inside the list, or it runs over the end.",
                note or "If it runs over the end, one piece in the middle is left out. So we look for the largest piece and the smallest one.", KEY)
    if k == 'compare':
        return (f"The whole list adds up to {say(e['total'])}. Without the smallest piece, {say(e['worst'])}, that leaves {say(e['total'] - e['worst'])}.",
                note or "What's left runs over the end of the list, and goes on at the front.", KEY)
    if k == 'done':
        over = e['total'] - e['worst']
        return (f"Inside the list, the best is {e['best']}. Over the end, it's {over}. The answer is {max(over, e['best'])}.", note, END)
    n, old = nums[i], e['old']
    now, goal = (e['high'], e['best']) if k == 'high' else (e['low'], e['worst'])
    name, word = ('largest', 'high') if k == 'high' else ('smallest', 'low')
    if i == 0:
        cap = f"The first number is {say(n)}. The {name} piece starts with it."
    elif now == n and old != 0:
        why = 'pull it down' if k == 'high' else 'make it larger'
        cap = f"The {name} piece starts again at {say(n)}. The old one, {say(old)}, would only {why}."
    else:
        cap = f"The {name} piece goes on: {say(old)} plus {say(n)} is {say(now)}."
    if i:
        cap += f" That's the {name} so far." if e['better'] else f" The {name} so far is still {say(goal)}."
    return cap, note, KEY if note else STEP


def build(nums, subtitle, notes):
    sc = Scene('#918 Maximum Sum Circular Subarray: what do we leave out?', subtitle, side_width=250, height=560)
    legend = [(ACTIVE, 'current number'), (style('good')[1], 'largest piece'), (style('gold')[1], 'smallest piece'), (style('window')[1], 'bracket: the piece that ends here')]
    n = len(nums)
    size = 64 if n < 5 else 54
    for e in trace(nums):
        k, i = e['kind'], e['i']
        note = notes.get(k) or notes.get((k, i), '')
        span = lambda at: range(at[0], at[1] + 1) if at else ()
        up, down = {x: 'good' for x in span(e['best_at'])}, {x: 'gold' for x in span(e['worst_at'])}
        if k == 'high':
            up[i] = 'active'
        if k == 'low':
            down[i] = 'active'
        over = k == 'done' and e['total'] - e['worst'] > e['best']
        if k in ('compare', 'done') and (k == 'compare' or over):
            up = {x: 'muted' if x in span(e['worst_at']) else 'good' for x in range(n)}
        first = ArrayView(nums, up, window=e['high_at'] if k in ('high', 'low') else None,
                          title='over end' if k == 'compare' or over else 'largest ', cell=size)
        second = ArrayView(nums, down, window=e['low_at'] if k == 'low' else e['low_at'] if k == 'high' and i else None, title='smallest', cell=size)
        rows = [('high', e['high'], 'active' if k == 'high' else None), ('best', e['best'], 'good'),
                ('low', e['low'], 'active' if k == 'low' else None), ('worst', e['worst'], 'gold'), ('total', e['total'], 'active' if k == 'low' else None)]
        if k in ('compare', 'done'):
            rows = [('best', e['best'], None if over or k == 'compare' else 'good'), ('total', e['total']), ('worst', e['worst'], 'gold'),
                    ('total - worst', e['total'] - e['worst'], 'good' if over or k == 'compare' else None)]
        cap, sub, hold = words(e, nums, note)
        sc.frame([first, second], cap, sub, hold, legend=legend, side=MapView(rows, 'Five numbers' if k not in ('compare', 'done') else 'Inside or over?', headers=('name', 'value')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert all_around(nums) == cut_at_the_smallest(nums) == positive_ends_only(nums) == want
    assert all_around(HARD_CUT) == 25 and cut_at_the_smallest(HARD_CUT) == 22
    assert all_around(HARD_ENDS) == 11 and positive_ends_only(HARD_ENDS) == 7
    return [
        (build(HARD_CUT, 'Hard example: nums = [10,-4,-4,10,-5,10]. The smallest number isn\'t the smallest piece. Answer: 25.', NOTES_CUT),
         "Cut the ring open behind its smallest number, and look for the largest piece as usual. That passes all three of LeetCode's examples. Here, the best "
         "piece goes right across the smallest number, and you'd get 22. The right answer is 25."),
        (build(HARD_ENDS, 'Hard example: nums = [6,-9,4,3,-2]. The last number is negative. Answer: 11.', NOTES_ENDS),
         "Go over the end only if the first and the last number are positive. That passes all three of LeetCode's examples, too. Here, the -2 at the end is worth "
         "taking along, and you'd get 7. The right answer is 11."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: nums = [5,-3,5], written on a ring. After the last number, the first one comes again.', NOTES_MAIN)
    finish(sc, 918, "Watch the second row: it looks for the smallest piece, the part that a piece over the end leaves out.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
