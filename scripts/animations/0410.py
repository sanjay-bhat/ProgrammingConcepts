#!/usr/bin/env python3
"""#410 Split Array Largest Sum: guess the limit, count the parts, halve the range.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([7, 2, 5, 10, 8], 2)                                    # LeetCode example 1
SAMPLES = [(*MAIN, 18), ([1, 2, 3, 4, 5], 2, 9)]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (round, step) or 'start' / 'done', and hold the frame.
# 1) Starting the search at 0.
HARD_LOW = ([2, 1, 9, 1, 2], 3)
NOTES_LOW = {
    'start': "The 9 has to be in some part, so no limit below 9 can work. That's why the range doesn't start at 0.",
    (1, 'enough'): "Only two parts, and k is 3. That's fine too: cut one of them again, and no sum gets larger.",
    'done': "Start at 0, and the search goes on below 9. The loop puts the 9 on its own without checking it, and you'd get 3.",
}
# 2) Cutting where the running sum passes the average.
HARD_AVERAGE = ([2, 7, 1, 3, 2], 2)
NOTES_AVERAGE = {
    'start': "The average is 15 divided by 2, so 7.5. It's tempting to cut as soon as a part gets past that.",
    (3, 'many'): "A limit near the average isn't possible here. The search finds that out, and you don't have to guess.",
    'done': "Cut at the average, and you'd get 2 alone and 13 for the rest.",
}


def by_trying(nums, k):
    """The slow, certain answer: try every way to cut."""
    n = len(nums)
    return min(max(sum(nums[a:b]) for a, b in zip((0,) + cuts, cuts + (n,))) for cuts in combinations(range(1, n), k - 1))


def from_zero(nums, k):
    """First attempt 1: the same search, but it starts at 0."""
    lo, hi = 0, sum(nums)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        cur, parts = 0, 1
        for n in nums:
            if cur + n > mid:
                parts += 1
                cur = 0
            cur += n
        if parts <= k:
            hi = mid
        else:
            lo = mid + 1
    return lo


def at_average(nums, k):
    """First attempt 2: start a new part when the average would be passed."""
    target, sums = sum(nums) / k, [0]
    for n in nums:
        if sums[-1] and sums[-1] + n > target and len(sums) < k:
            sums.append(0)
        sums[-1] += n
    return max(sums)


def trace(nums, k):
    events = []
    st = {'round': 0, 'loads': [], 'tried': []}

    def rec(kind, lo, hi, mid=None, **kw):
        events.append(dict(kind=kind, lo=lo, hi=hi, mid=mid, round=st['round'],
                           loads=[ld[:] for ld in st['loads']], tried=list(st['tried']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def splitArray(self, nums, k):
            lo, hi = max(nums), sum(nums)
            rec('start', lo, hi)
            while lo < hi:
                mid = lo + (hi - lo) // 2
                st['round'] += 1
                st['loads'] = [[]]
                rec('try', lo, hi, mid)
                cur, parts = 0, 1
                for n in nums:
                    new = cur + n > mid
                    if cur + n > mid:
                        parts += 1
                        cur = 0
                        st['loads'].append([])
                        rec('new', lo, hi, mid, n=n, before=sum(st['loads'][-2]), parts=parts)
                    cur += n
                    st['loads'][-1].append(n)
                    rec('add', lo, hi, mid, n=n, cur=cur, new=new)
                if parts <= k:
                    hi = mid
                    st['tried'].append((mid, parts, True))
                    rec('enough', lo, hi, mid, parts=parts)
                else:
                    lo = mid + 1
                    st['tried'].append((mid, parts, False))
                    rec('many', lo, hi, mid, parts=parts)
            rec('done', lo, hi)
            return lo

    assert Solution().splitArray(nums, k) == by_trying(nums, k)
    return events


def words(e, k, note, seen):
    kind, m = e['kind'], e['mid']
    first = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return (f"The answer is between {e['lo']}, the largest value, and {e['hi']}, the sum of all.",
                note or "Don't look for the cuts. Look for the limit: the largest sum a part may have.", KEY if note else 2.6)
    if kind == 'try':
        return f"Try the middle: {m}. How many parts do we need if no sum may be above {m}?", '', 1.6 if first else 1.3
    if kind == 'add':
        return f"{e['n']} {'starts the new part' if e['new'] else 'fits'}: the sum is {e['cur']}.", '', QUICK * 1.4
    if kind == 'new':
        return (f"{e['before']} plus {e['n']} is more than {m}. Start part {e['parts']}.",
                "Filling a part up is always right. Stopping earlier only leaves more for the others." if first else '', 2.4 if first else 0.9)
    if kind == 'enough':
        return (f"{e['parts']} part{'s are' if e['parts'] > 1 else ' is'} enough, so {m} works. Everything above works too.",
                note or (f"{m} may be the answer itself, so it stays in the range." if first else f"Go on below, and keep {m}."), KEY if note or first else 1.7)
    if kind == 'many':
        return (f"{e['parts']} parts, and only {k} are allowed. {m} is too small.",
                note or (f"Then everything below {m} is too small as well." if first else ''), KEY if note or first else 1.7)
    return f"Only one limit is left. The answer is {e['lo']}.", note or f"{e['round']} rounds instead of trying every cut.", END


def build(data, subtitle, notes=None):
    nums, k = data
    sc = Scene('#410 Split Array Largest Sum: search for the limit', subtitle, side_width=270)
    legend = [(style('good')[1], 'enough'), (style('bad')[1], 'too small'), (style('window')[1], 'not known yet'), (ACTIVE, 'limit being tried')]
    low, high = max(nums), sum(nums)
    caps = list(range(low, high + 1))
    seen, last = set(), None
    for e in trace(nums, k):
        kind = e['kind']
        note = next(((notes or {})[x] for x in (kind, (e['round'], kind)) if x in (notes or {})), '')
        works = min((m for m, _, ok in e['tried'] if ok), default=high + 1)
        fails = max((m for m, _, ok in e['tried'] if not ok), default=low - 1)
        cs = {i: 'good' if c >= works else 'bad' if c <= fails else 'window' for i, c in enumerate(caps)}
        if kind in ('try', 'add', 'new'):
            cs[e['mid'] - low] = 'active'
        if kind == 'done':
            cs[e['lo'] - low] = 'good'
        cols = 12 if len(caps) > 12 else len(caps)
        grid = [caps[a:a + cols] for a in range(0, len(caps), cols)]
        grid[-1] = grid[-1] + [None] * (cols - len(grid[-1]))
        at = lambda i: divmod(i, cols)
        cells = {at(i): v for i, v in cs.items()} | {at(i): 'muted' for i in range(len(caps), len(grid) * cols)}
        rings = [(at(e['mid'] - low), ACTIVE)] if kind in ('try', 'add', 'new', 'enough', 'many') else []
        range_view = DPTableView(grid, styles=cells, rings=rings, max_cell=38, gap=7, font=15)
        # the parts of the round that's running, or of the last limit that worked
        loads = e['loads']
        if kind == 'enough':
            last = loads
        if kind == 'done' and last:
            loads = last
        ns, cuts, i = {}, [], 0
        for j, ld in enumerate(loads):
            if j:
                cuts.append(i)
            for _ in ld:
                ns[i] = f'region{j + 2}'
                i += 1
        if kind == 'new':
            ns[i] = 'active'
        lines = [f'part {j + 1}: ' + (' + '.join(map(str, ld)) + (f' = {sum(ld)}' if len(ld) > 1 else '') if ld else '') for j, ld in enumerate(loads)]
        main = [TextView([], title='Possible limits'), range_view, ArrayView(nums, styles=ns, title='nums', cell=58, cuts=cuts)]
        if lines:
            main.append(TextView([(s, f'region{j + 2}') for j, s in enumerate(lines)], size=17))
        rows = [(f'{m}', f'{p}, {"enough" if ok else "too many"}', 'good' if ok else 'bad') for m, p, ok in e['tried']]
        cap, sub, hold = words(e, k, note, seen)
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Limits tried', headers=('limit', 'parts needed'), empty='(none yet)'),
                 counters={'lo': e['lo'], 'hi': e['hi'], 'k': k}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, k, want in SAMPLES:                               # both first attempts pass LeetCode's examples
        assert from_zero(nums, k) == at_average(nums, k) == by_trying(nums, k) == want
    assert by_trying(*HARD_LOW) == 9 and from_zero(*HARD_LOW) == 3
    assert by_trying(*HARD_AVERAGE) == 9 and at_average(*HARD_AVERAGE) == 13
    return [
        (build(HARD_LOW, f'Hard example: nums = {HARD_LOW[0]}, k = 3. One value is larger than all the others together. Answer: 9.', NOTES_LOW),
         "The loop that fills the parts never checks a single value against the limit. So a search that starts at 0 believes that a limit of 3 "
         "is enough, although there's a 9. It passes LeetCode's examples and answers 3 here. The answer is 9."),
        (build(HARD_AVERAGE, f'Hard example: nums = {HARD_AVERAGE[0]}, k = 2. The best parts are 9 and 6. Answer: 9.', NOTES_AVERAGE),
         "Cutting at the average gives the right result for both of LeetCode's examples. Here it cuts right after the 2, because the 7 "
         "doesn't fit below 7.5 any more. The rest is 13. The best cut is after the 7, and the answer is 9."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'nums = {MAIN[0]}, k = {MAIN[1]}')
    finish(sc, 410, "Watch the possible limits: each round answers one question for half of what's left, until only 18 remains.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
