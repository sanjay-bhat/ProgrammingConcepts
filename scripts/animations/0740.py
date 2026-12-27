#!/usr/bin/env python3
"""#740 Delete and Earn: one pile per number, and never two piles side by side.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The piles taken at the end are read back from the recorded totals.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [2, 2, 3, 3, 3, 4]                                        # LeetCode example 2
SAMPLES = [([3, 4, 2], 6), (MAIN, 9)]

# Notes are keyed by (kind of step, position or number), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    ('add', 3): "One 3 removes the 2s and the 4. After that, nothing stands in the way of the other 3s.",
    ('weigh', 3): "Taking the 3s means giving up the 2s. That's 9 instead of 4.",
    ('weigh', 4): "The 4 may be added to the total from before the 3s. But 8 isn't enough.",
    'done': "Two short walks: one over the list, and one over the numbers.",
}
# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# 1) Taking the most valuable pile first, then the next one that's still there.
HARD_RICH = [2, 2, 2, 2, 3, 3, 3, 4, 4, 6]
NOTES_RICH = {
    'row': "The 3s are the most valuable pile. Watch what happens to them.",
    ('weigh', 3): "So far, the 3s are the better choice, by one point.",
    ('weigh', 4): "The 2s and the 4s together are worth 16. The 3s are out again, and we didn't have to undo anything.",
    'done': "Take the most valuable pile first, and the 9 costs you both piles of 8. You'd get 15.",
}
# 2) Sorting the different numbers, and never taking two in a row, even across a gap.
HARD_GAPS = [2, 2, 3, 6, 6, 7, 7, 7, 10]
NOTES_GAPS = {
    'row': "The numbers 4, 5, 8 and 9 don't appear. Their piles are worth 0.",
    ('weigh', 5): "An empty pile adds nothing. But both totals are 4 now, so the next pile may build on it.",
    ('weigh', 7): "The 6s are given up, but the 4 from the 2s is still in.",
    ('weigh', 10): "7 and 10 are next to each other in the list of different numbers. But they aren't neighbours, so both count.",
    'done': "Treat 7 and 10 as neighbours, just because one follows the other in the sorted list, and you'd get 26.",
}


def by_the_rules(nums, seen=None):
    """The slow, certain answer: play it exactly as the question says, in every order."""
    seen = {} if seen is None else seen
    key = tuple(sorted(nums))
    if key not in seen:
        best = 0
        for v in set(key):
            rest = list(key)
            rest.remove(v)
            best = max(best, v + by_the_rules([x for x in rest if abs(x - v) != 1], seen))
        seen[key] = best
    return seen[key]


def richest_first(nums):
    """First attempt 1: always take the most valuable pile that's still there."""
    piles, made = {v: v * nums.count(v) for v in nums}, 0
    while piles:
        v = max(piles, key=piles.get)
        made += piles[v]
        piles = {x: p for x, p in piles.items() if abs(x - v) > 1}
    return made


def no_two_in_a_row(nums):
    """First attempt 2: the two running totals, but over the sorted different numbers, without looking at gaps."""
    best = two_back = 0
    for v in sorted(set(nums)):
        best, two_back = max(best, two_back + v * nums.count(v)), best
    return best


def trace(nums):
    events = []
    st = dict(points=[], totals=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, points=list(st['points']), totals=list(st['totals']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def deleteAndEarn(self, nums: list[int]) -> int:
            points = [0] * (max(nums) + 1)
            st['points'] = points                                # display only
            rec('start', at=None)
            at = -1                                              # display only
            for n in nums:
                at += 1                                          # display only
                points[n] += n
                rec('add', at=at)

            best = 0
            two_back = 0
            at = -1                                              # display only
            rec('row', at=None)
            for p in points:
                at += 1                                          # display only
                now = max(best, two_back + p)
                st['totals'].append(now)                         # display only
                rec('weigh', at=at, p=p, best=best, two_back=two_back, now=now)
                two_back = best
                best = now
            try:                                                 # so the last step is tied to the return line
                return best
            finally:
                rec('done', at=None)

    assert Solution().deleteAndEarn(list(nums)) == by_the_rules(nums)
    return events


def taken(points, totals):
    """The numbers of one best choice: a total equal to the one before it means 'left'."""
    out, v = [], len(points) - 1
    while v >= 0:
        if totals[v] == (totals[v - 1] if v else 0):
            v -= 1
        else:
            out.append(v)
            v -= 2
    return out[::-1]


def words(e, nums, note):
    k, at = e['kind'], e['at']
    if k == 'start':
        return "First, we make one pile for each number, from 0 up to the largest.", note or "All the piles are still worth 0.", STEP
    if k == 'add':
        n = nums[at]
        return f"Position {at} is a {n}. The pile of number {n} is worth {e['points'][n]} now.", note, KEY if note else 0.9
    if k == 'row':
        return "Now it's a row of piles, and we never take two that are side by side.", note or "Taking a pile removes its neighbours. That's the same rule as with one number.", KEY
    if k == 'weigh':
        p, best, take = e['p'], e['best'], e['two_back'] + e['p']
        if not p:
            return f"Number {at} isn't in the list. The best total stays at {best}.", note, KEY if note else 1.0
        cap = f"Number {at}: leave it and keep {best}, or take it: {e['two_back']} plus {p} is {take}. "
        cap += "Taking it is better." if take > best else "Both are the same." if take == best else "Leaving it is better."
        return cap, note, KEY if note else STEP
    out = taken(e['points'], e['totals'])
    return (f"The most points are {e['totals'][-1]}. We take every {' and every '.join(map(str, out))}." if len(out) < 4 else
            f"The most points are {e['totals'][-1]}. We take the numbers {', '.join(map(str, out))}."), note, END


def build(nums, subtitle, notes):
    sc = Scene('#740 Delete and Earn: a row of piles', subtitle, side_width=250, height=575)
    legend = [(ACTIVE, 'now'), (style('gold')[1], 'total up to two back'), (style('window')[1], 'total up to one back'), (style('good')[1], 'taken')]
    for e in trace(nums):
        k, at, points, totals = e['kind'], e['at'], e['points'], e['totals']
        m = len(points)
        note = notes.get(k) or notes.get((k, at), '')
        cells = {i: 'muted' for i in range(len(nums))}
        st = {(0, c): 'plain' if points[c] else 'muted' for c in range(m)}
        st.update({(1, c): 'muted' for c in range(m)})
        links, rows = [], None
        if k in ('start', 'add'):
            cells = {i: 'muted' if at is not None and i < at else 'plain' for i in range(len(nums))}
            if at is not None:
                cells[at] = st[(0, nums[at])] = 'active'
        elif k == 'weigh':
            cells = {i: 'active' if n == at else 'muted' for i, n in enumerate(nums)}
            st[(0, at)] = st[(1, at)] = 'active'
            take = e['two_back'] + e['p'] > e['best']
            if at > 0:
                st[(1, at - 1)] = 'window'
                links.append(dict(src=(1, at - 1), dst=(1, at), color='#a3abb8' if take else ACTIVE))
            if at > 1:
                st[(1, at - 2)] = 'gold'
                links.append(dict(src=(1, at - 2), dst=(1, at), lift=-56, label=f"+{e['p']}", color=ACTIVE if take else '#a3abb8'))
            rows = [('leave it', e['best'], 'window'), ('take it', f"{e['two_back']} + {e['p']} = {e['two_back'] + e['p']}", 'gold'), ('best', e['now'], 'active')]
        elif k == 'done':
            out = taken(points, totals)
            cells = {i: 'good' if n in out else 'muted' for i, n in enumerate(nums)}
            st.update({(0, v): 'good' for v in out})
            st[(1, m - 1)] = 'good'
        cap, sub, hold = words(e, nums, note)
        views = [ArrayView(nums, cells, title='nums', cell=46),
                 DPTableView([points, totals + [None] * (m - len(totals))], row_labels=['pile', 'best'], col_labels=[str(c) for c in range(m)],
                             styles=st, links=links, max_cell=60, gap=12)]
        if rows is None:
            rows = [(f'number {v}', p, 'active' if at is not None and nums[at] == v else 'good' if k == 'done' and v in out else None) for v, p in enumerate(points) if p]
        sc.frame(views, cap, sub, hold, legend=legend, counters={'best': totals[-1]} if totals else None,
                 side=MapView(rows, f'Number {at}' if k == 'weigh' else 'Piles', headers=('choice', 'total') if k == 'weigh' else ('pile', 'worth')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_the_rules(nums) == richest_first(nums) == no_two_in_a_row(nums) == want
    assert by_the_rules(HARD_RICH) == 22 and richest_first(HARD_RICH) == 15
    assert by_the_rules(HARD_GAPS) == 35 and no_two_in_a_row(HARD_GAPS) == 26
    return [
        (build(HARD_RICH, 'Hard example: nums = [2,2,2,2,3,3,3,4,4,6]. The most valuable pile is a trap. Answer: 22.', NOTES_RICH),
         "Always take the most valuable pile that's left. That passes both of LeetCode's examples. Here, the pile of 9 stands between two piles of 8, "
         "and you'd get 15. The right answer is 22."),
        (build(HARD_GAPS, 'Hard example: nums = [2,2,3,6,6,7,7,7,10]. There are gaps between the numbers. Answer: 35.', NOTES_GAPS),
         "Sort the different numbers, and never take two in a row. That passes both of LeetCode's examples, because they have no gaps. Here, you'd "
         "get 26, because 7 and 10 would count as neighbours. The right answer is 35."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: nums = [2,2,3,3,3,4]. Taking a number removes those that are 1 below and 1 above.', NOTES_MAIN)
    finish(sc, 740, "Watch the list turn into a row of piles. After that, each pile is one simple choice: take it or leave it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
