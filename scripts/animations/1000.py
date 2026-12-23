#!/usr/bin/env python3
"""#1000 Minimum Cost to Merge Stones: cut each range into a left part that becomes one pile, and the rest.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from functools import lru_cache
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([3, 5, 1, 2, 6], 3)                                     # LeetCode example 3
SAMPLES = [([3, 2, 4, 1], 2, 20), ([3, 2, 4, 1], 3, -1), (*MAIN, 25)]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (kind, i, j, m) or 'start' / 'done', and hold the frame.
# 1) Always merging the cheapest neighbours first.
HARD_GREEDY = ([9, 7, 8, 9], 2)
NOTES_GREEDY = {
    'start': "The cheapest first move is 7 plus 8, for 15. Let's see whether that's part of the best way.",
    ('split', 0, 3, 1): "Here nobody touches the 7 and the 8 together. It's 9 with 7, and 8 with 9.",
    'done': "Always merge the cheapest two first, and it's 15, 24 and 33. That's 72. In pairs, it's 16, 17 and 33.",
}
# 2) Always cutting into parts that are as equal as possible.
HARD_EVEN = ([8, 1, 1, 9], 2)
NOTES_EVEN = {
    'start': "Cut in the middle, and both sides are about equally heavy, 9 and 10. That looks like a good last move.",
    ('split', 0, 3, 1): "That's the even cut. It separates the two small piles, so each of them is merged with a large one.",
    ('split', 0, 3, 2): "This cut is far from even, 10 against 9 with all the small ones on the left. But it's a lot cheaper.",
    'done': "With the even cut, you'd pay 38. The two small piles should go together first, for 2, then 10, then 19.",
}


@lru_cache(None)
def cheapest(piles, k):
    """The slow, certain answer: try every order."""
    if len(piles) == 1:
        return 0
    ways = []
    for i in range(len(piles) - k + 1):
        s = sum(piles[i:i + k])
        rest = cheapest(piles[:i] + (s,) + piles[i + k:], k)
        if rest >= 0:
            ways.append(s + rest)
    return min(ways, default=-1)


def cheapest_first(stones, k):
    """First attempt 1: always merge the cheapest k neighbours."""
    if (len(stones) - 1) % (k - 1):
        return -1
    piles, total = list(stones), 0
    while len(piles) > 1:
        i = min(range(len(piles) - k + 1), key=lambda i: sum(piles[i:i + k]))
        s = sum(piles[i:i + k])
        piles[i:i + k] = [s]
        total += s
    return total


def even_cut(stones, k):
    """First attempt 2: choose the last k piles as equal as possible, then do the same in each of them."""
    n = len(stones)
    if (n - 1) % (k - 1):
        return -1
    if n == 1:
        return 0
    best = None
    for cuts in combinations(range(1, n), k - 1):
        ends = (0, *cuts, n)
        parts = [stones[a:b] for a, b in zip(ends, ends[1:])]
        if any((len(p) - 1) % (k - 1) for p in parts):
            continue
        gap = max(map(sum, parts)) - min(map(sum, parts))
        if best is None or gap < best[0]:
            best = (gap, parts)
    return sum(stones) + sum(even_cut(p, k) for p in best[1])


def trace(stones, k):
    events = []
    st = {'dp': None, 'cuts': []}

    def rec(kind, **kw):
        events.append(dict(kind=kind, dp=[r[:] for r in st['dp']] if st['dp'] else None, cuts=list(st['cuts']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def mergeStones(self, stones: list[int], k: int) -> int:
            n = len(stones)
            if (n - 1) % (k - 1) != 0: return -1
            rec('start')
            pre = [0] * (n + 1)
            for i in range(n): pre[i + 1] = pre[i] + stones[i]
            dp = [[0] * n for _ in range(n)]
            st['dp'] = dp
            rec('table')
            for length in range(k, n + 1):
                for i in range(n - length + 1):
                    j = i + length - 1
                    dp[i][j] = float('inf')
                    st['cuts'] = []
                    for m in range(i, j, k - 1):
                        dp[i][j] = min(dp[i][j], dp[i][m] + dp[m + 1][j])
                        st['cuts'].append((m, dp[i][m] + dp[m + 1][j]))
                        rec('split', i=i, j=j, m=m)
                    if (j - i) % (k - 1) == 0:
                        dp[i][j] += pre[j + 1] - pre[i]
                        rec('merge', i=i, j=j, add=pre[j + 1] - pre[i])
                    else:
                        rec('keep', i=i, j=j)
            try:                                               # so the step is tied to the return line
                return dp[0][n - 1]
            finally:
                rec('done')

    assert Solution().mergeStones(stones, k) == cheapest(tuple(stones), k)
    return events


def left_over(length, k):
    return (length - 1) % (k - 1) + 1


def part(stones, a, b, cost, k):
    """what becomes of piles a to b"""
    if a == b:
        return f"The {stones[a]} stays as it is"
    n = left_over(b - a + 1, k)
    if b - a + 1 < k:
        return f"piles {a} and {b} stay as they are"
    return f"piles {a} to {b} become {'one pile' if n == 1 else f'{n} piles'} for {cost}"


def words(e, stones, k, notes, seen):
    kind = e['kind']
    note = (notes or {}).get(kind) or (notes or {}).get((kind, e.get('i'), e.get('j'), e.get('m')), '')
    n = len(stones)
    if kind == 'start':
        moves = (n - 1) // (k - 1)
        return (f"Each move turns {k} neighbours into one pile. So {n} piles need {moves} moves.",
                note or "A move costs as many stones as it touches. Which order is the cheapest?", KEY if note else 2.8)
    if kind == 'table':
        return ("One box for each range, from its first pile to its last.",
                f"With fewer than {k} piles there's nothing to merge, so those cost 0." if k > 2 else "A single pile costs 0. We go from short ranges to long ones.", KEY)
    if kind == 'done':
        return (f"The whole row costs {e['dp'][0][n - 1]}. That's the answer.",
                note or "First 5, 1 and 2 for 8. Then 3, 8 and 6 for 17.", END)
    i, j, dp = e['i'], e['j'], e['dp']
    if kind == 'split':
        m = e['m']
        a, b = part(stones, i, m, dp[i][m], k), part(stones, m + 1, j, dp[m + 1][j], k)
        b = b[0].lower() + b[1:]
        a = a[0].upper() + a[1:]
        total = dp[i][m] + dp[m + 1][j]
        key = 'split2' if len(e['cuts']) > 1 else 'split'
        why = ''
        if key not in seen:
            why = {'split': f"We're working on piles {i} to {j}. The left part has to become one pile, and the right part goes as far as it can.",
                   'split2': "Another place to cut. We try them all, and keep the cheapest."}[key]
        seen.add(key)
        both = f"The {stones[i]} and the {stones[j]} stay as they are" if j == i + 1 else f"{a}, and {b}"
        return f"{both}. That makes {total}.", note or why, KEY if note else 3.2 if why else 1.8
    low = min(c for _, c in e['cuts'])
    first = kind not in seen
    seen.add(kind)
    if kind == 'merge':
        why = "It doesn't matter how we got there. The last move always touches every stone in the range." if first else ''
        if j - i == n - 1 and notes is None:
            why = "Both cuts left exactly three piles, so one last move does it."
        return f"Now {k} piles are left. Merge them for {e['add']}: {low} plus {e['add']} is {dp[i][j]}.", note or why, KEY if note or why else 1.8
    return (f"Piles {i} to {j} can only become {left_over(j - i + 1, k)} piles. No last move, so it stays at {dp[i][j]}.",
            note or ("That takes three piles, and we have two. A longer range will use them." if first else ''), KEY if first else 1.8)


def build(stones, k, subtitle, notes=None):
    n = len(stones)
    sc = Scene('#1000 Merge Stones: the cheapest way for each range', subtitle, side_width=230)
    legend = [(style('gold')[1], 'left part'), (style('window')[1], 'right part'), (ACTIVE, 'this range')]
    seen = set()
    for e in trace(stones, k):
        kind, dp = e['kind'], e['dp']
        pst, tst = {}, {}
        if kind in ('split', 'merge', 'keep'):
            i, j = e['i'], e['j']
            pst = {p: 'active' if i <= p <= j else 'muted' for p in range(n)}
            tst[(i, j)] = 'active'
            if kind == 'split':
                m = e['m']
                pst.update({p: 'gold' if p <= m else 'window' for p in range(i, j + 1)})
                tst.update({(i, m): 'gold', (m + 1, j): 'window'})
        if kind == 'done':
            tst[(0, n - 1)] = 'good'
        main = [ArrayView(stones, pst, title='stones', cell=44)]
        if dp:
            for a in range(n):
                for b in range(a):
                    tst[(a, b)] = 'muted'
            shown = [[None if b < a or (b - a + 1 >= k and v == 0 and (a, b) != (e.get('i'), e.get('j'))) else v for b, v in enumerate(row)] for a, row in enumerate(dp)]
            main += [TextView([], title='dp: lowest cost from pile (row) to pile (column)'),
                     DPTableView(shown, row_labels=list(range(n)), col_labels=list(range(n)), styles=tst, max_cell=38 if n > 4 else 44, gap=4, font=15)]
        rows, title = [], 'Cuts'
        if kind in ('split', 'merge', 'keep'):
            title = f"Piles {e['i']} to {e['j']}"
            low = min(c for _, c in e['cuts'])
            rows = [(f'after {m}', str(c), 'good' if c == low else None) for m, c in e['cuts']]
            if kind == 'merge':
                rows.append(('merge', f"+ {e['add']}", 'active'))
        cap, sub, hold = words(e, stones, k, notes, seen)
        sc.frame(main, cap, sub, hold, side=MapView(rows, title, headers=('cut', 'cost'), empty='(done)' if kind == 'done' else '(none yet)'),
                 counters={'k': k}, legend=legend if kind == 'split' else None)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, k, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert cheapest(tuple(s), k) == cheapest_first(s, k) == even_cut(s, k) == want
    assert cheapest(tuple(HARD_GREEDY[0]), 2) == 66 and cheapest_first(*HARD_GREEDY) == 72
    assert cheapest(tuple(HARD_EVEN[0]), 2) == 31 and even_cut(*HARD_EVEN) == 38
    return [
        (build(*HARD_GREEDY, 'Hard example: stones = [9, 7, 8, 9], k = 2. The cheapest first move is a trap. Answer: 66.', NOTES_GREEDY),
         "Always merging the cheapest neighbours passes all of LeetCode's examples. Here it starts with 7 and 8, and then the new pile of 15 has to be "
         "moved two more times. That costs 72. Two pairs cost 66."),
        (build(*HARD_EVEN, 'Hard example: stones = [8, 1, 1, 9], k = 2. The most even cut is a trap. Answer: 31.', NOTES_EVEN),
         "Going the other way round, you could always choose the cut that makes both sides about equally heavy. That passes all of LeetCode's examples too. "
         "Here it separates the two small piles, and costs 38. Merging those two first costs 31."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'LeetCode example 3: stones = [3, 5, 1, 2, 6], k = 3')
    finish(sc, 1000, "Watch the ranges with four piles: they can only become two piles, so nothing is added, and the full row uses them as its right part.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
