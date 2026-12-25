#!/usr/bin/env python3
"""#1388 Pizza With 3n Slices: pick n slices that don't touch, and cut the circle open twice.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import math
import os
import sys
from functools import lru_cache
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [8, 9, 8, 6, 1, 1]                                        # LeetCode example 2
SAMPLES = [([1, 2, 3, 4, 5, 6], 10), (MAIN, 16)]

# Hard examples (interactive page only). Notes are keyed by (kind, run) or by 'start' / 'done', and hold the frame.
# 1) Treating the pizza as a straight line. This passes both of LeetCode's examples.
HARD_CIRCLE = [9, 2, 1, 2, 2, 9]
NOTES_CIRCLE = {
    'start': "The two 9s are at the two ends of the list. On the pizza, are they neighbors?",
    ('run', 1): "The first and the last slice touch. So at most one of them can be yours, and we leave out the last one first.",
    ('run', 2): "Now the other way round: the last 9 may be used, and the first one is out.",
    'done': "In a straight line, you'd take both 9s and return 18. On the pizza, they're neighbors.",
}
# 2) Always taking the largest slice that's left.
HARD_GREEDY = [2, 1, 1, 8, 9, 8, 1, 7, 6]
NOTES_GREEDY = {
    'start': "The 9 is the largest slice. Should you take it?",
    'done': "If you always take the largest slice, both 8s are gone after the first turn, and you'd get less.",
}


@lru_cache(None)
def by_playing(slices):
    """The slow, certain answer: play the game in every possible way."""
    if not slices:
        return 0
    k = len(slices)
    return max(slices[i] + by_playing(tuple(slices[(i + 2 + j) % k] for j in range(k - 3))) for i in range(k))


def straight(slices):
    """First attempt 1: n slices that don't touch, but in a straight line."""
    k = len(slices)
    best = 0
    for bits in range(1 << k):
        if bin(bits).count('1') == k // 3 and not bits & bits >> 1:
            best = max(best, sum(s for i, s in enumerate(slices) if bits >> i & 1))
    return best


def largest_first(slices):
    """First attempt 2: always take the largest slice. With equal ones, assume the lucky choice."""
    if not slices:
        return 0
    k, top = len(slices), max(slices)
    return top + max(largest_first(tuple(slices[(i + 2 + j) % k] for j in range(k - 3))) for i in range(k) if slices[i] == top)


def trace(slices):
    events, st = [], dict(run=0, dp=[], lo=0, hi=0, pick={}, results=[])

    def rec(kind, i=None, j=None, skip=None, take=None):
        events.append(dict(kind=kind, i=i, j=j, skip=skip, take=take, run=st['run'], dp=[r[:] for r in st['dp']], lo=st['lo'], hi=st['hi'],
                           results=list(st['results']), pick=dict(st['pick'])))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxSizeSlices(self, slices: list[int]) -> int:
            n = len(slices) // 3
            rec('start')

            def rob(lo: int, hi: int) -> int:
                length = hi - lo + 1
                dp = [[0] * (n + 1) for _ in range(length + 1)]
                st.update(run=st['run'] + 1, dp=dp, lo=lo, hi=hi, pick={})      # display only
                rec('run')
                for i in range(1, length + 1):
                    for j in range(1, min(i, n) + 1):
                        take = (dp[i - 2][j - 1] if i >= 2 else 0) + slices[lo + i - 1]
                        dp[i][j] = max(dp[i - 1][j], take)
                        before = st['pick'].get((i - 1, j), ()), st['pick'].get((i - 2, j - 1), ())     # display only
                        st['pick'][i, j] = before[1] + (lo + i - 1,) if take > dp[i - 1][j] else before[0]
                        rec('cell', i, j, dp[i - 1][j], take)
                st['results'].append((dp[length][n], st['pick'][length, n]))    # display only
                try:                                            # so the step is tied to the return line
                    return dp[length][n]
                finally:
                    rec('end', length, n)

            try:                                                # so the step is tied to the return line
                return max(rob(0, len(slices) - 2), rob(1, len(slices) - 1))
            finally:
                rec('done')

    assert Solution().maxSizeSlices(list(slices)) == by_playing(tuple(slices))
    return events


listing = lambda x: str(x[0]) if len(x) == 1 else ', '.join(map(str, x[:-1])) + f' and {x[-1]}'
upto = lambda j: 'one pick' if j == 1 else f'up to {j} picks'


def words(e, slices, notes, seen):
    k, i, j = e['kind'], e['i'], e['j']
    n = len(slices) // 3
    note = (notes or {}).get((k, e['run']) if k == 'run' else k, '')
    if k == 'start':
        return (f"{len(slices)} slices, and you get {n} of them. When you take one, its two neighbors are gone.",
                note or f"So you're looking for {n} slices that don't touch each other, and that are worth as much as possible.", KEY if note else 3.2)
    if k == 'run':
        out = slices[-1] if e['run'] == 1 else slices[0]
        return (f"Run {e['run']}: leave out the {'last' if e['run'] == 1 else 'first'} slice, the {out}. The rest is a straight line.",
                note or ("The first and the last slice touch, so you can't have both of them." if e['run'] == 1 else "Now the last slice may be used, and the first one is out."), KEY)
    if k == 'end':
        best, pick = e['results'][-1]
        return f"Run {e['run']} gives {best}, with the slices {listing([slices[p] for p in pick])}.", '', 2.0
    if k == 'done':
        a, b = e['results'][0][0], e['results'][1][0]
        return (f"The runs gave {a} and {b}. The better one counts, so the answer is {max(a, b)}.",
                note or "Taking the 9 first would cost you both 8s. The table has looked at both ways.", END)
    s, skip, take = slices[e['lo'] + i - 1], e['skip'], e['take']
    before = take - s
    if i < 2 * j - 1:
        return (f"Slice {s}, up to {j} picks. {j} picks don't fit into {i} slices yet.", f"So the {max(skip, take)} is only a start, with fewer picks. It's never too much, so it does no harm.", 1.6 if n == 2 else 1.0)
    first = 'cell' not in seen and before and take > skip
    if first:
        seen.add('cell')
    return (f"Slice {s}, {upto(j)}. Leave it: {skip}. Take it: {f'{before} plus {s} is {take}' if before else take}.",
            "The number before comes from two columns back, because the slice right next to it is gone." if first else
            "Taking it is better." if take > skip else "Leaving it is better." if take < skip else "Both are the same.",
            KEY if first else 1.3 if len(slices) < 7 else 1.1)


def build(slices, subtitle, notes=None):
    k, n = len(slices), len(slices) // 3
    sc = Scene('#1388 Pizza With 3n Slices: no two may touch', subtitle, side_width=270)
    spot = {p: (0.5 + 0.44 * math.sin(2 * math.pi * p / k), 0.5 - 0.44 * math.cos(2 * math.pi * p / k)) for p in range(k)}
    ring = [(p, (p + 1) % k) for p in range(k)]
    seen = set()
    for e in trace(slices):
        kind, i, j, lo, hi = e['kind'], e['i'], e['j'], e['lo'], e['hi']
        pst, est, rings = {}, {}, []
        if e['run']:
            pst = {p: 'plain' if lo <= p <= hi else 'muted' for p in range(k)}
        if kind == 'cell':
            pst.update({p: 'window' for p in range(lo, lo + i - 1)})
            pst.update({p: 'good' for p in e['pick'][i, j]})
            rings = [(lo + i - 1, ACTIVE)]
        if kind in ('end', 'done'):
            best = e['results'][-1] if kind == 'end' else max(e['results'], key=lambda r: r[0])
            pst = {p: 'good' if p in best[1] else 'muted' for p in range(k)}
        if kind == 'cell' and i < 2 * j - 1:
            pst.update({p: 'window' for p in range(lo, lo + i - 1)})
        if e['run']:
            columns = e['dp']
            st, links = {}, []
            if kind == 'cell':
                st[j, i] = 'active'
                st[j, i - 1] = 'window'
                if i >= 2:
                    st[j - 1, i - 2] = 'window'
            if kind in ('end', 'done'):
                st[n, len(columns) - 1] = 'good'
            done = lambda r, x: kind in ('end', 'done') or x < (i or 0) or x == i and r <= j
            shown = [[c[r] if r == 0 or (r, x) in st or r <= x and done(r, x) else None for x, c in enumerate(columns)] for r in range(n + 1)]
            main = [DPTableView(shown, row_labels=[f'up to {r}' if r else 'none' for r in range(n + 1)], col_labels=['-'] + [str(slices[p]) for p in range(lo, hi + 1)],
                                styles=st, title=f"run {e['run']}: best sum with so many picks", max_cell=62, gap=6)]
        else:
            main = [ArrayView(slices, title='slices', indices=False, cell=46)]
        cap, sub, hold = words(e, slices, notes, seen)
        sc.frame(main, cap, sub, hold, side=GraphView(spot, ring, styles=pst, rings=rings, text={p: str(s) for p, s in enumerate(slices)}, height=280),
                 counters={f'run {r + 1}': v for r, (v, _) in enumerate(e['results'])} or None,
                 legend=[(ACTIVE, 'this slice'), (style('good')[1], 'best picks'), (style('muted')[1], 'left out')])
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                     # attempt 1 passes LeetCode's examples, attempt 2 fails the second one
        assert by_playing(tuple(s)) == straight(s) == want
    assert [largest_first(tuple(s)) for s, _ in SAMPLES] == [10, 15]
    a, b = by_playing(tuple(HARD_CIRCLE)), straight(HARD_CIRCLE)
    c, d = by_playing(tuple(HARD_GREEDY)), largest_first(tuple(HARD_GREEDY))
    assert (a, b) == (11, 18) and c == straight(HARD_GREEDY) == 23 and d == 18
    return [
        (build(HARD_CIRCLE, 'Hard example: slices = [9,2,1,2,2,9]. Answer: 11.', NOTES_CIRCLE),
         "Treat the list as a straight line, and look for n slices that don't touch. Both of LeetCode's examples pass. Here you'd take the 9 at the front and the 9 at the "
         "back, and return 18. On a round pizza, they're neighbors, and the answer is 11."),
        (build(HARD_GREEDY, f'Hard example: slices = {str(HARD_GREEDY).replace(" ", "")}. Answer: {c}.', NOTES_GREEDY),
         f"Always take the largest slice that's left. That passes LeetCode's first example. Here you'd take the 9, lose both 8s, and end up with {d}. "
         f"The best result is {c}."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: slices = [8,9,8,6,1,1]')
    finish(sc, 1388, "Watch where a taken slice gets its number from: two columns back, because the slice next to it is gone.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
