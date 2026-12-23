#!/usr/bin/env python3
"""#164 Maximum Gap: buckets no wider than the average gap, lowest and highest only.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

NUMS = [3, 6, 9, 1]                                   # LeetCode example 1: 3
SAMPLES = [(NUMS, 3), ([10], 0)]
INF = float('inf')

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, bucket number), replace the second caption line and hold the frame.
# 1) Comparing each bucket only with the one right before it skips the gap across the empty ones.
HARD_EMPTY = [30, 2, 36, 8, 31, 5]
NOTES_EMPTY = {
    ('skip', 2): "It's tempting to forget the 8 here. But the gap that starts at 8 isn't over yet, so prev_max has to keep it.",
    ('gap', 4): "The two empty buckets are part of the gap. Look only at the bucket right before this one, and there's nothing to subtract.",
    'done': "Compare next-door buckets only, and the best you'd find is 5, from 31 to 36.",
}
# 2) Keeping a single number per bucket measures from the lowest one, not the highest.
HARD_BOTH = [36, 21, 5, 1, 8, 15]
NOTES_BOTH = {
    ('place', 2, 15): "Now two numbers share a bucket, so its lowest and highest are different. We need both.",
    ('gap', 2): "Going in, we use the lowest, 15. Coming out, we'll use the highest, 21.",
    ('gap', 5): "We measure from 21, the last mark before the empty stretch. Starting at 15, we'd jump right over the 21.",
    'done': "Keep only the lowest number of each bucket, and you'd get 36 minus 15, which is 21.",
}


def plain_solution(nums):
    """The notebook's solution, to cross-check the traced run."""
    n = len(nums)
    if n < 2:
        return 0
    min_v, max_v = min(nums), max(nums)
    if min_v == max_v:
        return 0
    bucket_size = max(1, (max_v - min_v) // (n - 1))
    bucket_count = (max_v - min_v) // bucket_size + 1
    buckets = [[INF, -INF] for _ in range(bucket_count)]
    for num in nums:
        idx = (num - min_v) // bucket_size
        buckets[idx][0] = min(buckets[idx][0], num)
        buckets[idx][1] = max(buckets[idx][1], num)
    gap, prev_max = 0, min_v
    for lo, hi in buckets:
        if lo == INF:
            continue
        gap = max(gap, lo - prev_max)
        prev_max = hi
    return gap


def by_sorting(nums):
    s = sorted(nums)
    return max((b - a for a, b in zip(s, s[1:])), default=0)


def split(nums):
    """The numbers of each bucket, for the two first attempts below."""
    low, size = min(nums), max(1, (max(nums) - min(nums)) // (len(nums) - 1))
    out = [[] for _ in range((max(nums) - low) // size + 1)]
    for x in nums:
        out[(x - low) // size].append(x)
    return out


def next_door_only(nums):
    """First attempt 1: compare each bucket with the one right before it."""
    if len(nums) < 2:
        return 0
    b = split(nums)
    return max((min(y) - max(x) for x, y in zip(b, b[1:]) if x and y), default=0)


def lowest_only(nums):
    """First attempt 2: remember one number per bucket."""
    if len(nums) < 2:
        return 0
    low = [min(x) for x in split(nums) if x]
    return max((b - a for a, b in zip(low, low[1:])), default=0)


def trace(nums):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maximumGap(self, nums: list[int]) -> int:
            n = len(nums)
            if n < 2:
                return 0
            min_v, max_v = min(nums), max(nums)
            rec('ends', min_v=min_v, max_v=max_v)
            if min_v == max_v:
                return 0
            bucket_size = max(1, (max_v - min_v) // (n - 1))
            rec('size', size=bucket_size, min_v=min_v, max_v=max_v)
            bucket_count = (max_v - min_v) // bucket_size + 1
            buckets = [[float('inf'), float('-inf')] for _ in range(bucket_count)]
            rec('make', size=bucket_size, min_v=min_v, max_v=max_v, buckets=[b[:] for b in buckets])
            at = -1                                            # display only
            for num in nums:
                at += 1                                        # display only
                idx = (num - min_v) // bucket_size
                buckets[idx][0] = min(buckets[idx][0], num)
                buckets[idx][1] = max(buckets[idx][1], num)
                rec('place', num=num, at=at, idx=idx, size=bucket_size, min_v=min_v, max_v=max_v, buckets=[b[:] for b in buckets])
            gap, prev_max = 0, min_v
            pair, b, last = None, -1, None                     # display only
            for lo, hi in buckets:
                b += 1                                         # display only
                if lo == float('inf'):
                    rec('skip', idx=b, gap=gap, prev_max=prev_max, pair=pair, last=last, size=bucket_size, min_v=min_v, max_v=max_v, buckets=buckets)
                    continue
                old = gap                                      # display only
                gap = max(gap, lo - prev_max)
                pair = (prev_max, lo) if gap > old else pair   # display only
                rec('gap', idx=b, lo=lo, hi=hi, old=old, gap=gap, prev_max=prev_max, pair=pair, last=last, size=bucket_size, min_v=min_v, max_v=max_v, buckets=buckets)
                prev_max = hi
                last = b                                       # display only
            try:                                               # so the step is tied to the return line
                return gap
            finally:
                rec('done', gap=gap, pair=pair, size=bucket_size, min_v=min_v, max_v=max_v, buckets=buckets)

    got = Solution().maximumGap(nums)
    assert got == plain_solution(nums) == by_sorting(nums)
    return events


def words(e, n, notes):
    k, idx = e['kind'], e.get('idx')
    own = notes is None
    note = (notes or {}).get('done' if k == 'done' else (k, idx, e['num']) if k == 'place' else (k, idx))
    hold = KEY if note else STEP
    lo_of = lambda b: e['min_v'] + b * e['size']
    if k == 'ends':
        return (f"The smallest number is {e['min_v']} and the largest is {e['max_v']}, so they're {e['max_v'] - e['min_v']} apart.",
                f"Once sorted, {n} numbers have {n - 1} gaps between them, and together those gaps cover that distance.", STEP)
    if k == 'size':
        d = e['max_v'] - e['min_v']
        avg = f"which is exactly {d // (n - 1)}" if d % (n - 1) == 0 else f"a bit more than {d // (n - 1)}"
        return (f"On average a gap is {d} divided by {n - 1}, {avg}. The biggest gap is at least that.",
                f"So make buckets {e['size']} wide. Two numbers in one bucket are too close to be the answer.", KEY)
    if k == 'make':
        return (f"That takes {len(e['buckets'])} buckets. Each will only remember its lowest and its highest number.",
                "We'll never need to know what's in between.", STEP)
    if k == 'place':
        b = f"{lo_of(idx)} to {lo_of(idx) + e['size'] - 1}"
        both = e['buckets'][idx][0] != e['buckets'][idx][1]
        return (f"{e['num']} belongs in bucket {idx}, which covers {b}." + (f" It now goes from {e['buckets'][idx][0]} to {e['buckets'][idx][1]}." if both else ''),
                note or ("A division finds the bucket. We don't compare it with any other number." if own and e['at'] == 0 else ''), hold)
    if k == 'skip':
        return (f"Bucket {idx} is empty, so skip it. The last number we saw is still {e['prev_max']}.",
                note or ("The next gap will be measured right across it." if own else ''), KEY if note or own else STEP)
    if k == 'gap':
        if e['last'] is None:
            return (f"Now go through the buckets. The first starts with {e['lo']}, the smallest number, so there's no gap before it.", note or '', hold)
        g = e['lo'] - e['prev_max']
        return (f"Bucket {idx}: from {e['prev_max']}, the last highest, to {e['lo']} is {g}. " + ("That's the biggest so far." if g > e['old'] else f"The biggest is still {e['gap']}."),
                note or '', hold)
    a, b = e['pair']
    return (f"The biggest gap is {e['gap']}, from {a} to {b}.",
            note or "Three trips through the numbers and buckets, and nothing was ever sorted: O(n) time.", END)


def build(nums, subtitle, notes=None):
    n = len(nums)
    sc = Scene('#164 Maximum Gap: the answer never hides inside a bucket', subtitle, side_width=250)
    legend = [(ACTIVE, 'being handled'), (style('window')[1], 'in a bucket'), (style('gold')[1], 'last highest'), (style('good')[1], 'biggest gap')]
    show = lambda v: None if v in (INF, -INF) else v
    for e in trace(nums):
        k, idx = e['kind'], e.get('idx')
        ast, ptr = {}, {}
        if k == 'place':
            ast = {x: 'window' for x in range(e['at'])}
            ast[e['at']], ptr = 'active', {'num': e['at']}
        elif k in ('gap', 'skip'):
            ast = {x: 'window' for x in range(n)}
        elif k == 'ends':
            ast = {nums.index(e['min_v']): 'active', nums.index(e['max_v']): 'active'}
        elif k == 'done':
            ast = {x: 'good' if v in e['pair'] else 'muted' for x, v in enumerate(nums)}
        views = [ArrayView(nums, ast, pointers=ptr, title='nums', cell=50)]
        if 'buckets' in e:
            bk = e['buckets']
            vals = [[show(b[0]) for b in bk], [show(b[1]) for b in bk]]
            st = {(r, c): 'window' if vals[r][c] is not None else 'muted' for r in (0, 1) for c in range(len(bk))}
            arrows = []
            if k == 'place':
                st[(0, idx)] = st[(1, idx)] = 'active'
            if k in ('gap', 'skip'):
                if e['last'] is not None:
                    st[(1, e['last'])] = 'gold'
                if k == 'gap':
                    st[(0, idx)] = 'active'
                    arrows = [((1, e['last']), (0, idx))] if e['last'] is not None else []
            if k == 'done':
                for c in range(len(bk)):
                    if vals[1][c] == e['pair'][0]:
                        a = c
                    if vals[0][c] == e['pair'][1]:
                        z = c
                st.update({(r, c): 'muted' for r in (0, 1) for c in range(len(bk))})
                st[(1, a)] = st[(0, z)] = 'good'
                arrows = [((1, a), (0, z))]
            rng = [f"{e['min_v'] + c * e['size']}-{e['min_v'] + (c + 1) * e['size'] - 1}" for c in range(len(bk))]
            views += [TextView([], title=f"buckets, each {e['size']} wide"),
                      TableView(vals, row_labels=['lowest', 'highest'], col_labels=rng, styles=st, arrows=arrows)]
        rows = []
        if 'size' in e:
            rows.append(('bucket size', e['size'], None))
        if k in ('gap', 'skip'):
            rows.append(('prev_max', e['prev_max'], 'gold'))
            if k == 'gap' and e['last'] is not None:
                rows.append((f'{e["lo"]} - {e["prev_max"]}', e['lo'] - e['prev_max'], 'active'))
        if 'gap' in e:
            rows.append(('gap', e['gap'], 'good'))
        if not rows:
            rows = [('smallest', e['min_v'], None), ('largest', e['max_v'], None)]
        cap, sub, hold = words(e, n, notes)
        sc.frame(views, cap, sub, hold, side=MapView(rows, 'What we remember', headers=('name', 'value')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                 # both shortcuts pass both samples
        assert plain_solution(nums) == next_door_only(nums) == lowest_only(nums) == want
    assert plain_solution(HARD_EMPTY) == 22 and next_door_only(HARD_EMPTY) == 5
    assert plain_solution(HARD_BOTH) == 15 and lowest_only(HARD_BOTH) == 21
    return [
        (build(HARD_EMPTY, f'Hard example: nums = {HARD_EMPTY}. The widest gap leaves two empty buckets behind. Answer 22.', NOTES_EMPTY),
         "The widest gap leaves two buckets empty. Compare each bucket only with the one right before it and both samples pass, "
         "but here you'd skip over the gap from 8 to 30 and return 5. The answer is 22."),
        (build(HARD_BOTH, f'Hard example: nums = {HARD_BOTH}. Two buckets hold two numbers each. Answer 15.', NOTES_BOTH),
         "Two of the buckets hold two numbers. Remember only one per bucket and both samples pass, but here you'd measure from 15 "
         "instead of 21 and return 21. The answer is 15."),
    ]


def main():
    args = cli()
    sc = build(NUMS, f'nums = {NUMS}')
    finish(sc, 164, "The key moment is the bucket size: the biggest gap is at least the average, so buckets that narrow can never "
                    "hide it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
