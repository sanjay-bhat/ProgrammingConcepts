#!/usr/bin/env python3
"""#1011 Capacity To Ship Packages Within D Days: pick a ship, count its days, halve the range.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([3, 2, 2, 4, 1, 4], 3)                                  # LeetCode example 2
SAMPLES = [([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5, 15), (*MAIN, 6), ([1, 2, 3, 1, 1], 4, 3)]

# Hard examples (interactive page only), each breaking a first attempt.
# Notes are keyed by (round, step) or 'start' / 'done', and hold the frame.
# 1) Filling a gap with a later, lighter package. It passes all three of LeetCode's examples.
HARD_GAPS = ([4, 8, 3, 1], 2)
NOTES_GAPS = {
    'start': "Two days, and 16 to carry. A ship for 8 looks perfect: 4, 3 and 1 on one day, and the 8 on the other.",
    (2, 'small'): "The 4 leaves alone, because the 8 is next on the belt. The 3 and the 1 are behind it and can't go first.",
    'done': "Fill the gaps with later packages, and you'd answer 8. In the order of the belt, it takes 12.",
}
# 2) Starting the search at the average load per day.
HARD_AVERAGE = ([2, 1, 8, 1, 1], 3)
NOTES_AVERAGE = {
    'start': "The average is 13 divided by 3, so at least 5 a day. That's true, but the 8 has to fit on a ship too.",
    (1, 'enough'): "Two days are fewer than three, and that's fine. Nobody has to use every day.",
    'done': "Start at the average, and you'd answer 5. The loading loop puts the 8 on an empty ship without checking it.",
}


def by_trying(weights, days):
    """The slow, certain answer: try every way to cut the belt into at most `days` days."""
    n = len(weights)
    return min(max(sum(weights[a:b]) for a, b in zip((0,) + cuts, cuts + (n,)))
               for k in range(days) for cuts in combinations(range(1, n), k))


def filling_gaps(weights, days):
    """First attempt 1: a package goes on the first ship that still has room, also an earlier one."""
    lo, hi = max(weights), sum(weights)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        ships = []
        for w in weights:
            i = next((i for i, load in enumerate(ships) if load + w <= mid), None)
            if i is None:
                ships.append(w)
            else:
                ships[i] += w
        if len(ships) <= days:
            hi = mid
        else:
            lo = mid + 1
    return lo


def from_average(weights, days):
    """First attempt 2: the same search, but it starts at the average load per day."""
    lo, hi = (sum(weights) + days - 1) // days, sum(weights)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        d, cur = 1, 0
        for w in weights:
            if cur + w > mid:
                d += 1
                cur = 0
            cur += w
        if d <= days:
            hi = mid
        else:
            lo = mid + 1
    return lo


def trace(weights, days):
    events = []
    st = {'round': 0, 'loads': [], 'tried': []}

    def rec(kind, lo, hi, mid=None, **kw):
        events.append(dict(kind=kind, lo=lo, hi=hi, mid=mid, round=st['round'],
                           loads=[ld[:] for ld in st['loads']], tried=list(st['tried']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def shipWithinDays(self, weights, days):
            lo, hi = max(weights), sum(weights)
            rec('start', lo, hi)
            while lo < hi:
                mid = lo + (hi - lo) // 2
                st['round'] += 1
                st['loads'] = [[]]
                rec('try', lo, hi, mid)
                d, cur = 1, 0
                for w in weights:
                    new = cur + w > mid
                    if cur + w > mid:
                        d += 1
                        cur = 0
                        st['loads'].append([])
                        rec('new', lo, hi, mid, w=w, before=sum(st['loads'][-2]), d=d)
                    cur += w
                    st['loads'][-1].append(w)
                    rec('add', lo, hi, mid, w=w, cur=cur, new=new)
                if d <= days:
                    hi = mid
                    st['tried'].append((mid, d, True))
                    rec('enough', lo, hi, mid, d=d)
                else:
                    lo = mid + 1
                    st['tried'].append((mid, d, False))
                    rec('small', lo, hi, mid, d=d)
            rec('done', lo, hi)
            return lo

    assert Solution().shipWithinDays(weights, days) == by_trying(weights, days)
    return events


def words(e, days, note, seen):
    kind, m = e['kind'], e['mid']
    first = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return (f"The ship has to carry between {e['lo']}, the heaviest package, and {e['hi']}, all of them.",
                note or "Don't plan the days. Pick a ship and check whether it's big enough.", KEY)
    if kind == 'try':
        return f"Try a ship for {m}, the middle of the range. How many days does it need?", '', 1.6 if first else 1.3
    if kind == 'add':
        if e['new']:
            return f"The {e['w']} is the first package on the new ship.", '', QUICK * 1.4
        return f"Load the {e['w']}. The ship carries {e['cur']} now.", '', QUICK * 1.4
    if kind == 'new':
        return (f"{e['before']} plus {e['w']} is more than {m}, so the {e['w']} waits. Day {e['d']} begins.",
                "Loading as much as possible is always right. Leaving early only makes tomorrow harder." if first else '', 2.4 if first else 1.0)
    n = f"{e['d']} day{'s' if e['d'] > 1 else ''}" if 'd' in e else ''
    if kind == 'enough':
        return (f"{n}, and {days} are allowed. A ship for {m} is enough, and so is every larger one.",
                note or (f"{m} may be the answer itself, so it stays in the range." if first else f"Keep {m}, and look at the smaller ones."),
                KEY if note or first else 1.7)
    if kind == 'small':
        return (f"{n}, and only {days} are allowed. A ship for {m} is too small.",
                note or (f"Then every ship below {m} is too small as well." if first else ''), KEY if note or first else 1.7)
    return f"Only one size is left. The answer is {e['lo']}.", note or f"It took {e['round']} rounds, and each one read the belt once.", END


def build(data, subtitle, notes=None):
    weights, days = data
    sc = Scene('#1011 Capacity To Ship Packages: search for the ship', subtitle, side_width=270)
    legend = [(style('good')[1], 'enough'), (style('bad')[1], 'too small'), (style('window')[1], 'not known yet'), (ACTIVE, 'ship being tried')]
    low, high = max(weights), sum(weights)
    sizes = list(range(low, high + 1))
    seen, last = set(), None
    for e in trace(weights, days):
        kind = e['kind']
        note = next(((notes or {})[x] for x in (kind, (e['round'], kind)) if x in (notes or {})), '')
        works = min((m for m, _, ok in e['tried'] if ok), default=high + 1)
        fails = max((m for m, _, ok in e['tried'] if not ok), default=low - 1)
        cells = {(0, i): 'good' if c >= works else 'bad' if c <= fails else 'window' for i, c in enumerate(sizes)}
        if kind in ('try', 'add', 'new'):
            cells[(0, e['mid'] - low)] = 'active'
        if kind == 'done':
            cells[(0, e['lo'] - low)] = 'good'
        rings = [((0, e['mid'] - low), ACTIVE)] if e['mid'] else []
        range_view = DPTableView([sizes], styles=cells, rings=rings, max_cell=44, gap=6, font=16)
        # the days of the round that's running, or of the last ship that was enough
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
                ns[i] = f'region{j + 1}'
                i += 1
        if kind == 'new':
            ns[i] = 'active'
        lines = [f'day {j + 1}: ' + ' + '.join(map(str, ld)) + (f' = {sum(ld)}' if len(ld) > 1 else '') for j, ld in enumerate(loads)]
        main = [TextView([], title='Possible ships (how much they carry)'), range_view, ArrayView(weights, styles=ns, title='belt', cell=54, indices=False, cuts=cuts)]
        if lines:
            main.append(TextView([(s, f'region{j + 1}') for j, s in enumerate(lines)], size=17))
        rows = [(f'{m}', f'{d}, {"enough" if ok else "too many"}', 'good' if ok else 'bad') for m, d, ok in e['tried']]
        cap, sub, hold = words(e, days, note, seen)
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Ships tried', headers=('carries', 'days needed'), empty='(none yet)'),
                 counters={'lo': e['lo'], 'hi': e['hi'], 'days': days}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for weights, days, want in SAMPLES:
        assert filling_gaps(weights, days) == by_trying(weights, days) == want
    assert [from_average(w, d) == want for w, d, want in SAMPLES] == [True, True, False]
    assert by_trying(*HARD_GAPS) == 12 and filling_gaps(*HARD_GAPS) == 8
    assert by_trying(*HARD_AVERAGE) == 8 and from_average(*HARD_AVERAGE) == 5
    return [
        (build(HARD_GAPS, f'Hard example: weights = {HARD_GAPS[0]}, days = 2. The light packages are behind the heavy one. Answer: 12.', NOTES_GAPS),
         "Put later packages into the gaps of earlier ships, and all three of LeetCode's examples still come out right. Here, that answers 8. "
         "But the 3 and the 1 are behind the 8 on the belt, so they can't leave before it. The answer is 12."),
        (build(HARD_AVERAGE, f'Hard example: weights = {HARD_AVERAGE[0]}, days = 3. One package is far heavier than the average load. Answer: 8.', NOTES_AVERAGE),
         "The ship must carry at least the average per day, so it seems smart to start the search there. It works for the first two of LeetCode's "
         "examples. Here it answers 5, and then nobody can take the 8. The search has to start at the heaviest package."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'weights = {MAIN[0]}, days = {MAIN[1]}. Packages leave in the order of the belt.')
    finish(sc, 1011, "Watch the row of possible ships: every check settles the ship that was tried and everything on one side of it, until only 6 is left.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
