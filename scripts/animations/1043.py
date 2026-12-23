#!/usr/bin/env python3
"""#1043 Partition Array for Maximum Sum: how long should the last piece be?

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import product
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 15, 7, 9, 2, 5, 10], 3)                              # LeetCode example 1
SAMPLES = [(*MAIN, 84), ([1, 4, 1, 5, 7, 3, 6, 1, 9, 9, 3], 4, 83), ([1], 1, 1)]

# Hard example (interactive page only): the first attempt passes all three of LeetCode's examples.
# Notes are keyed by (i, j) or 'start' / 'done', and hold the frame.
HARD = ([9, 8, 1, 6, 7], 2)
NOTES = {
    'start': "The 9 is the largest. If it's served first, it takes the 8, and gains only 1. Is that a good idea?",
    (2, 2): "Taken on its own, that's the best for the first two numbers: 18 instead of 17. It won't last.",
    (3, 2): "The 8 lifts the 1, and that gains 7. But the 8 is only free if the 9 stays alone.",
    (5, 2): "At the end, the 7 lifts the 6. The 9 has lifted nobody, and that's best for everybody.",
    'done': "Serve the largest number first, and you'd get 9, 9, 1, 7, 7. That's only 33.",
}


def by_cutting(arr, k):
    """The slow, certain answer: every way to set the dividers."""
    best = 0
    for cuts in product((0, 1), repeat=len(arr) - 1):
        pieces = [[arr[0]]]
        for v, cut in zip(arr[1:], cuts):
            if cut:
                pieces.append([v])
            else:
                pieces[-1].append(v)
        if max(map(len, pieces)) <= k:
            best = max(best, sum(max(p) * len(p) for p in pieces))
    return best


def largest_first(arr, k):
    """First attempt: the largest free number takes the neighbours where it gains most, and so on."""
    n = len(arr)
    out = [None] * n
    for i in sorted(range(n), key=lambda i: -arr[i]):
        if out[i] is not None:
            continue
        ways = [(sum(arr[i] - arr[x] for x in range(a, a + w)), w, -a) for w in range(1, k + 1)
                for a in range(max(0, i - w + 1), min(i, n - w) + 1) if all(out[x] is None for x in range(a, a + w))]
        _, w, a = max(ways)
        out[-a:-a + w] = [arr[i]] * w
    return sum(out)


def trace(arr, k):
    events = []
    best = {0: []}                                               # recorder only: the best pieces for each beginning

    def rec(kind, dp, **kw):
        events.append(dict(kind=kind, dp=list(dp), best=dict(best), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxSumAfterPartitioning(self, arr, k):
            n = len(arr)
            dp = [0] * (n + 1)
            rec('start', dp, i=0)
            for i in range(1, n + 1):
                max_val = 0
                tries = []
                for j in range(1, min(k, i) + 1):
                    max_val = max(max_val, arr[i - j])
                    before = dp[i]
                    dp[i] = max(dp[i], dp[i - j] + max_val * j)
                    tries.append((j, dp[i - j] + max_val * j))
                    if dp[i] > before or i not in best:
                        best[i] = best[i - j] + [(i - j, i, max_val)]
                    rec('try', dp, i=i, j=j, top=max_val, before=before, tries=list(tries), last=j == min(k, i))
            try:                                               # so the step is tied to the return line
                return dp[n]
            finally:
                rec('done', dp, i=n)

    assert Solution().maxSumAfterPartitioning(list(arr), k) == by_cutting(arr, k)
    return events


def words(e, arr, k, note, seen):
    kind, dp, i = e['kind'], e['dp'], e['i']
    if kind == 'start':
        return (f"Go from left to right. For each beginning, ask: how long is its last piece? At most {k}.",
                note or "With no numbers, the total is 0. That's where we start.", KEY)
    if kind == 'done':
        pieces = e['best'][i]
        return (f"All {i} numbers together give {dp[i]}. That's the answer.",
                note or ' plus '.join(f'{(b - a)} times {v}' if b - a > 1 else f'{v}' for a, b, v in pieces) + '. The dividers show the pieces.', END)
    j, top = e['j'], e['top']
    front, total = dp[i - j], dp[i - j] + top * j
    piece = f"The {arr[i - 1]} alone" if j == 1 else f"The last {j} numbers, all lifted to {top}"
    worth = f"count {top * j}" if j > 1 else f"counts {top}"
    cap = f"{piece}, {worth}. With {front} for the ones before, that's {total}."
    if i == j:
        cap = f"{piece}, {worth}. Nothing comes before."
    first = 'try' not in seen
    seen.add('try')
    why, key = '', False
    if j > 1 and total > e['before']:
        why = f"Better than {e['before']}, so we keep it."
    elif e['last'] and j > 1:
        why, key = f"That doesn't beat {dp[i]}. The best for the first {i} numbers is {dp[i]}.", 'lost' not in seen
        seen.add('lost')
    elif first:
        why = "The total for the ones before is in the list already."
    if j == 2 and 'grow' not in seen:
        seen.add('grow')
        why, key = "The piece grows to the left. The larger of the two numbers counts for both.", True
    return cap, note or why, KEY if note or key else 1.9 if why else 1.4


def build(arr, k, subtitle, notes=None):
    n = len(arr)
    sc = Scene('#1043 Partition Array: how long is the last piece?', subtitle, side_width=250)
    legend = [(ACTIVE, 'last piece'), (style('window')[1], 'before it'), (style('good')[1], 'best so far')]
    seen = set()
    for e in trace(arr, k):
        kind, dp, i = e['kind'], e['dp'], e['i']
        note = (notes or {}).get((i, e['j']) if kind == 'try' else kind, '')
        styles, dst = {}, {}
        if kind == 'try':
            j = e['j']
            styles = {x: 'active' if i - j <= x < i else 'window' if x < i - j else 'muted' for x in range(n)}
            dst = {i - j: 'window', i: 'active'}
        elif kind == 'done':
            dst = {n: 'good'}
        lifted, cuts = [None] * n, []
        for a, b, v in e['best'].get(i, []):
            lifted[a:b] = [v] * (b - a)
            cuts.append(b)
        looks = {x: 'good' if v is not None else 'muted' for x, v in enumerate(lifted)}
        title = f'dp: best total for the first 0, 1, 2, ... numbers'
        main = [ArrayView(arr, styles, title='arr ', cell=50),
                TextView([], title=f'Best way for the first {i}' if i else 'Best way so far'),
                ArrayView(lifted, looks, title='    ', cell=50, indices=False, cuts=[c for c in cuts if c < i]),
                TextView([], title=title),
                ArrayView([v if x <= i else None for x, v in enumerate(dp)], dst, cell=50)]
        rows = []
        if kind == 'try':
            rows = [(f'{j}', str(t), 'good' if t == dp[i] else None) for j, t in e['tries']]
        cap, sub, hold = words(e, arr, k, note, seen)
        sc.frame(main, cap, sub, hold, side=MapView(rows, f'First {i} numbers', headers=('last piece', 'total'), empty='(done)' if kind == 'done' else '(none yet)'),
                 counters={'k': k}, legend=legend)
    return sc


def hard():
    """A harder input for the interactive page (scripts/motion_build.py)."""
    for arr, k, want in SAMPLES:                                # the first attempt passes LeetCode's examples
        assert by_cutting(arr, k) == largest_first(arr, k) == want
    assert by_cutting(*HARD) == 39 and largest_first(*HARD) == 33
    return build(*HARD, 'Hard example: arr = [9,8,1,6,7], k = 2. The largest number should stay alone. Answer: 39.', NOTES), \
        ("Let the largest number take the neighbors where it gains the most, then the next largest, and so on. That passes all three of LeetCode's "
         "examples. Here the 9 takes the 8 and gains only 1, and then nobody can lift the 1. You'd get 33 instead of 39.")


def main():
    args = cli()
    sc = build(*MAIN, 'LeetCode example 1: arr = [1,15,7,9,2,5,10], k = 3')
    finish(sc, 1043, "Watch the 9: a longer last piece isn't always better, so every length is tried, and the 9 stays alone.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
