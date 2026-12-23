#!/usr/bin/env python3
"""#163 Missing Ranges: always know which number you're waiting for.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. Short ranges are drawn as one cell
per number; the 0 to 99 of the standard example is drawn on a number line.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

CASE = ([0, 1, 3, 50, 75], 0, 99)                     # LeetCode example 1
SAMPLES = [(CASE, [[2, 2], [4, 49], [51, 74], [76, 99]]), (([-1], -1, -1), [])]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, num), replace the second caption line and hold the frame.
# 1) Comparing neighbours, with lower standing in as the number before the first, loses the 1.
HARD_FRONT = ([4, 5, 8, 12], 1, 12)
NOTES_FRONT = {
    ('gap', 4): "The gap starts at 1 itself, because 1 isn't in the list. Treat it as if it were, and you'd report 2 to 3.",
    ('here', 12): "13 is past the end of the range, so there's nothing left to wait for.",
    'done': "Pretend that lower is in the list, and the first range comes out as 2 to 3. The 1 would never be reported.",
}
# 2) Writing nxt < upper in the last check loses the 2 at the end.
HARD_END = ([-5, -3, -2, 1], -5, 2)
NOTES_END = {
    ('gap', 1): "The same subtraction works across zero: the gap runs from -1 to 0.",
    ('tail', None): "nxt and upper are both 2 here, so the check has to be less than or equal. With less than, this range is lost.",
    'done': "Only upper itself was missing at the end. Write nxt < upper, and you'd return the first two ranges only.",
}


def plain_solution(nums, lower, upper):
    """The notebook's solution, to cross-check the traced run."""
    result = []
    nxt = lower
    for num in nums:
        if num > nxt:
            result.append([nxt, num - 1])
        nxt = num + 1
    if nxt <= upper:
        result.append([nxt, upper])
    return result


def lower_is_there(nums, lower, upper):
    """First attempt 1: compare neighbours, with lower as the number before the first."""
    out, prev = [], lower
    for num in nums:
        if num - prev > 1:
            out.append([prev + 1, num - 1])
        prev = num
    return out + ([[prev + 1, upper]] if prev < upper else [])


def strictly_below(nums, lower, upper):
    """First attempt 2: nxt < upper in the last check."""
    out, nxt = [], lower
    for num in nums:
        if num > nxt:
            out.append([nxt, num - 1])
        nxt = num + 1
    return out + ([[nxt, upper]] if nxt < upper else [])


def trace(nums, lower, upper):
    events = []

    def rec(kind, result, nxt, i=None, num=None):
        events.append(dict(kind=kind, num=num, i=i, nxt=nxt, result=[r[:] for r in result]))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findMissingRanges(self, nums: list[int], lower: int, upper: int) -> list[list[int]]:
            result = []
            nxt = lower
            i = -1                                             # display only
            rec('start', result, nxt)
            for num in nums:
                i += 1                                         # display only
                if num > nxt:
                    result.append([nxt, num - 1])
                    rec('gap', result, nxt, i, num)
                nxt = num + 1
                rec('here', result, nxt, i, num)
            if nxt <= upper:
                result.append([nxt, upper])
                rec('tail', result, nxt)
            try:                                               # so the step is tied to the return line
                return result
            finally:
                rec('done', result, nxt)

    assert Solution().findMissingRanges(nums, lower, upper) == plain_solution(nums, lower, upper)
    return events


def spoken(r):
    return f"{r[0]} is" if r[0] == r[1] else f"{r[0]} to {r[1]} are"


def words(e, lower, upper, notes, seen):
    k, num, nxt = e['kind'], e['num'], e['nxt']
    note = (notes or {}).get('done' if k == 'done' else (k, num))
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return (f"We want every number from {lower} to {upper}. The first one we're waiting for is {nxt}.",
                "The list is sorted, so once a bigger number turns up, the one we were waiting for can't come any more.", STEP)
    if k == 'gap':
        r = e['result'][-1]
        wide = notes is None and r[1] - r[0] > 20 and 'wide' not in seen
        if wide:
            seen.add('wide')
        plain = "46 numbers in a single step. We never walk through the gap." if wide else \
            f"The gap ends at {r[1]}, because {num} itself is here." if first and notes is None else ''
        return (f"We were waiting for {nxt}, but {num} came. So {spoken(r)} missing.", note or plain, KEY if note or plain else STEP)
    if k == 'here':
        return (f"{num} is here. Now we're waiting for {nxt}.", note or '', KEY if note else STEP)
    if k == 'tail':
        r = e['result'][-1]
        return (f"The list is over and we're still waiting for {nxt}. So {spoken(r)} missing too.",
                note or "The check after the loop catches whatever is left, right up to upper.", KEY)
    n = len(e['result'])
    return (f"That's everything: {n} missing range{'' if n == 1 else 's'}.",
            note or "One step per number in the list, however wide the gaps are: O(n) time.", END)


def build(case, subtitle, notes=None):
    nums, lower, upper = case
    small = upper - lower < 16
    sc = Scene('#163 Missing Ranges: know who you are waiting for', subtitle, side_width=250)
    legend = [(ACTIVE, 'just arrived'), (style('good')[1], 'present'), (style('bad')[1], 'missing')]
    seen = set()
    for e in trace(*case):
        k, i, nxt = e['kind'], e['i'], e['nxt']
        done = len(nums) if k in ('tail', 'done') else 0 if i is None else i
        st = {x: 'good' for x in range(done)}
        if i is not None:
            st[i] = 'active'
        views = [ArrayView(nums, st, pointers={'num': i} if i is not None else {}, title='nums', cell=50)]
        if small:
            every = list(range(lower, upper + 1))
            cs = {v - lower: 'good' for v in nums[:done]}
            for a, b in e['result']:
                cs.update({v - lower: 'bad' for v in range(a, b + 1)})
            if i is not None:
                cs[nums[i] - lower] = 'active'
            views += [TextView([], title=f'every number from {lower} to {upper}'),
                      ArrayView(every, cs, pointers={'nxt': nxt - lower} if nxt <= upper and k != 'done' else {}, indices=False,
                                cell=min(46, (570 - 5 * len(every)) // len(every)))]
        else:
            bars = [(a, b, '' if a == b else f'{a} to {b}', 'bad') for a, b in e['result']]
            views += [TextView([], title='missing so far, on the number line'),
                      IntervalView(bars, lo=lower, hi=upper, marker=nxt if nxt <= upper and k != 'done' else None)]
        rows = [('waiting for', nxt if k != 'done' and nxt <= upper else 'nobody', 'gold')]
        rows += [(f'range {j}', f'[{a}, {b}]', 'bad') for j, (a, b) in enumerate(e['result'], 1)]
        cap, sub, hold = words(e, lower, upper, notes, seen)
        sc.frame(views, cap, sub, hold, side=MapView(rows, 'The register', headers=('what', 'value')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    right = plain_solution
    for case, want in SAMPLES:                                 # both shortcuts pass both samples
        assert right(*case) == lower_is_there(*case) == strictly_below(*case) == want
    assert right(*HARD_FRONT) == [[1, 3], [6, 7], [9, 11]] and lower_is_there(*HARD_FRONT) == [[2, 3], [6, 7], [9, 11]]
    assert right(*HARD_END) == [[-4, -4], [-1, 0], [2, 2]] and strictly_below(*HARD_END) == [[-4, -4], [-1, 0]]
    return [
        (build(HARD_FRONT, 'Hard example: nums = [4, 5, 8, 12], lower = 1, upper = 12. The range starts before the list does.', NOTES_FRONT),
         "The list doesn't contain lower. Compare neighbours and treat lower as the number before the first, and both samples "
         "pass, but here you'd report 2 to 3 where the answer is 1 to 3."),
        (build(HARD_END, 'Hard example: nums = [-5, -3, -2, 1], lower = -5, upper = 2. Only upper is missing at the end.', NOTES_END),
         "The only number missing at the end is upper itself. Write nxt < upper in the last check and both samples pass, but here "
         "the range from 2 to 2 is lost."),
    ]


def main():
    args = cli()
    sc = build(CASE, 'nums = [0, 1, 3, 50, 75], lower = 0, upper = 99')
    finish(sc, 163, "Watch 50 arrive while we're waiting for 4: 46 missing numbers are written down in one step.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
