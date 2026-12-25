#!/usr/bin/env python3
"""#1420 Build Array Where You Can Find The Maximum Exactly K Comparisons: two facts are enough.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. In LeetCode's examples, the answer is either about a single
change of the maximum, or it's 0 or 1. So the main input is a small one with two changes.
"""
import itertools
import os
import sys
from math import comb
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = (3, 3, 2)
SAMPLES = [((2, 3, 1), 6), ((5, 2, 3), 0), ((9, 1, 1), 1)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind, numbers so far, maximum, changes), or by 'start' / 'done', and hold the frame.
# 1) Pick the numbers that become the maximum, and fill the other places with anything up to the largest one.
HARD_LIMIT = (4, 3, 2)
NOTES_LIMIT = {
    'start': "Pick the two maximums, and then fill the other places. What may go there?",
    ('stay', 2, 1, 1): "The maximum is still 1, so only another 1 fits. A 2 or a 3 here would be a change of its own.",
    ('stay', 2, 3, 2): "Behind the 3, everything fits. In front of it, only the smaller maximum does.",
    'done': "Allow every other place to be anything up to the largest number, and you'd return 66.",
}
# 2) The changes don't have to come at the start.
HARD_LATE = (4, 2, 2)
NOTES_LATE = {
    'start': "The two maximums must be 1 and then 2. But when does the 2 come?",
    ('climb', 2, 1, 1): "The array was 1 1, and now comes the 2. The change can wait.",
    ('climb', 3, 1, 1): "Here the 2 comes last. If you only allow changes at the start, you'd miss this one.",
    'done': "Put both changes at the start, and you'd return 4: only the arrays that begin with 1 2.",
}


def cost(arr):
    """How often LeetCode's search changes its maximum."""
    return sum(v > max(arr[:x], default=0) for x, v in enumerate(arr))


def arrays(n, m, top, c):
    """The slow, certain answer: every array of n numbers up to m, with maximum `top` and c changes (top 0 = any)."""
    return [a for a in itertools.product(range(1, m + 1), repeat=n) if cost(a) == c and top in (0, max(a, default=0))]


def up_to_largest(n, m, k):
    """First attempt 1: choose the k maximums and their places. Fill the rest with anything up to the largest one."""
    return sum(comb(n - 1, k - 1) * tops[-1] ** (n - k) for tops in itertools.combinations(range(1, m + 1), k))


def climb_first(n, m, k):
    """First attempt 2: the k maximums come first, and behind them anything up to the largest one."""
    return sum(tops[-1] ** (n - k) for tops in itertools.combinations(range(1, m + 1), k))


def trace(n, m, k):
    events, st = [], dict(dp=[], done=set())

    def rec(kind, pos=0, j=0, c=0):
        new = {'stay': {(pos + 1, j, c)}, 'climb': {(pos + 1, v, c + 1) for v in range(j + 1, m + 1)}}.get(kind, set())
        events.append(dict(kind=kind, pos=pos, j=j, c=c, new=new, dp=[[row[:] for row in t] for t in st['dp']]))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numOfArrays(self, n: int, m: int, k: int) -> int:
            MOD = 10**9 + 7
            dp = [[[0] * (k + 1) for _ in range(m + 1)] for _ in range(n + 1)]
            st['dp'] = dp                                       # display only
            dp[0][0][0] = 1
            rec('start')

            for pos in range(n):
                for j in range(m + 1):
                    for c in range(k + 1):
                        if not dp[pos][j][c]:
                            continue
                        val = dp[pos][j][c]
                        for v in range(1, j + 1):
                            dp[pos + 1][j][c] = (dp[pos + 1][j][c] + val) % MOD
                        if j:                                   # display only
                            rec('stay', pos, j, c)
                        if c + 1 <= k:
                            for v in range(j + 1, m + 1):
                                dp[pos + 1][v][c + 1] = (dp[pos + 1][v][c + 1] + val) % MOD
                            if j < m:                           # display only
                                rec('climb', pos, j, c)

            try:                                                # so the step is tied to the return line
                return sum(dp[n][j][k] for j in range(1, m + 1)) % MOD
            finally:
                rec('done', n)

    assert Solution().numOfArrays(n, m, k) == len(arrays(n, m, 0, k))
    return events


def plural(x, what='array'):
    return f'{x} {what}' + ('' if x == 1 else 's')


def either(lo, hi):
    """'a 1', 'a 2 or a 3', 'a 1, 2 or 3'"""
    v = [str(x) for x in range(lo, hi + 1)]
    return f'a {v[0]}' if len(v) == 1 else f"a {', '.join(v[:-1])} or {v[-1]}"


def words(e, case, note, seen):
    n, m, k = case
    kind, pos, j, c = e['kind'], e['pos'], e['j'], e['c']
    first = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return (f"Build arrays of {n} numbers from 1 to {m}. The maximum has to change exactly {plural(k, 'time')}.",
                note or "About each array, remember only two things: its largest number, and how often that has changed.", KEY if note else 2.6)
    if kind == 'done':
        got = [e['dp'][n][t][k] for t in range(1, m + 1)]
        return (f"{plural(n, 'number')} and {plural(k, 'change')}: {' plus '.join(str(g) for g in got)}. The answer is {sum(got)}.",
                note or "It doesn't matter which number is the largest in the end, so add up the whole row.", END)
    val = e['dp'][pos][j][c]
    if pos == 0:
        return (f"The first number always changes the maximum. So there's one array for each number from 1 to {m}.", note, KEY if note else 2.2)
    who = f"{plural(val)} with maximum {j} and {plural(c, 'change')}."
    who = who[0].upper() + who[1:]
    if kind == 'stay':
        return (f"{who} Add {either(1, j)}, and the maximum stays. That's {plural(j * val, 'new array')}.",
                note or ("The new number isn't larger than the maximum, so the search changes nothing." if first else ''), KEY if note or first else 1.8)
    return (f"{who} Now add {either(j + 1, m)}. That's a new maximum, and change number {c + 1}.",
            note or ("The new number is the maximum now. What comes later is compared with it." if pos == 1 and j == 1 else ''), KEY if note or (pos == 1 and j == 1) else 1.8)


def build(case, subtitle, notes=None):
    n, m, k = case
    sc = Scene('#1420 Build Array: how often does the maximum change?', subtitle, side_width=250)
    legend = [(ACTIVE, 'arrays we extend'), (style('good')[1], 'where they go')]
    seen = set()
    for e in trace(*case):
        kind, pos, j, c = e['kind'], e['pos'], e['j'], e['c']
        note = (notes or {}).get(kind if kind in ('start', 'done') else (kind, pos, j, c), '')
        shown = (1, 2) if kind == 'start' or pos == 0 else (n - 1, n) if kind == 'done' else (pos, pos + 1)
        tables = []
        for size in shown:
            looks = {(q - 1, t - 1): 'good' for p, t, q in e['new'] if p == size}
            if size == pos and j:
                looks[(c - 1, j - 1)] = 'active'
            if kind == 'done' and size == n:
                looks = {(k - 1, t - 1): 'good' for t in range(1, m + 1)}
            tables.append(DPTableView([[e['dp'][size][t][q] or None for t in range(1, m + 1)] for q in range(1, k + 1)], row_labels=[plural(q, 'change') for q in range(1, k + 1)],
                                      col_labels=[f'max {t}' for t in range(1, m + 1)], styles=looks, max_cell=40, gap=6, title=f'Arrays with {plural(size, "number")}'))
        have, more = ([], '') if kind == 'start' else (arrays(n, m, 0, k), '') if kind == 'done' else (arrays(pos, m, j, c), '+ ' + ', '.join(str(v) for v in (range(1, j + 1) if kind == 'stay' else range(j + 1, m + 1))))
        rows = [(' '.join(map(str, a)) or 'nothing', more, 'active' if kind != 'done' else 'good') for a in have[:5]]
        if kind == 'done':                                      # two columns, so that more of them fit
            flat = [' '.join(map(str, a)) for a in have]
            rows = [(flat[x], flat[x + 1] if x + 1 < len(flat) else '', 'good') for x in range(0, min(len(flat), 12), 2)]
        left = len(have) - (12 if kind == 'done' else 5)
        if left > 0:
            rows.append((f'{left} more', '' if kind == 'done' else more))
        cap, sub, hold = words(e, case, note, seen)
        sc.frame(tables, cap, sub, hold, side=MapView(rows, 'The arrays', headers=('', '') if kind == 'done' else ('so far', 'then'), empty='(none yet)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert len(arrays(case[0], case[1], 0, case[2])) == up_to_largest(*case) == climb_first(*case) == want
    assert len(arrays(4, 3, 0, 2)) == 39 and up_to_largest(*HARD_LIMIT) == 66
    assert len(arrays(4, 2, 0, 2)) == 7 and climb_first(*HARD_LATE) == 4
    return [
        (build(HARD_LIMIT, 'Hard example: n = 4, m = 3, k = 2. Answer: 39.', NOTES_LIMIT),
         "Choose the numbers that become the maximum and their places, and fill the other places with anything up to the largest number. That passes all three "
         "of LeetCode's examples. Here you'd return 66. But as long as the maximum is small, a larger number would be a change too. The answer is 39."),
        (build(HARD_LATE, 'Hard example: n = 4, m = 2, k = 2. Answer: 7.', NOTES_LATE),
         "Let the first k numbers climb, and put anything up to the maximum behind them. That passes all three examples too. Here you'd return 4. "
         "But the 2 can also come third or last, and that makes 7."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'A small example: n = 3, m = 3, k = 2')
    finish(sc, 1420, "Watch what a new number does: up to the maximum, it changes nothing. Above it, it moves the array to the next row.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
