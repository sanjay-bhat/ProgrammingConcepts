#!/usr/bin/env python3
"""#1246 Palindrome Removal: equal ends go along for free, and everything else gets split.

The trace comes from running the notebook's Python solution with a recorder added; the algorithm lines are
unchanged. The moves at the end are read from the finished table, and checked.
"""
import os
import sys
from functools import lru_cache
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 3, 4, 1, 5]                                           # LeetCode example 2
SAMPLES = [([1, 2], 2), (MAIN, 3)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (i, j) for the result of a part, or by 'start' / 'done', and hold the frame.
# 1) If the two ends are equal, taking that and not looking at the splits any more.
HARD_EQUAL = [1, 2, 1, 1, 3, 1]
NOTES_EQUAL = {
    'start': 'The first number and the last one are equal. Is it always right to remove them together?',
    (0, 5): "Splitting in the middle is better here. The two 1s at the ends don't belong together at all.",
    'done': "If you don't look at the splits when the ends are equal, you'd return 3.",
}
# 2) Only splitting off the first number or the last one.
HARD_ENDS = [1, 2, 1, 3, 4, 3]
NOTES_ENDS = {
    'start': 'Is it enough to split off a single number, either the first one or the last one?',
    (0, 5): 'The best split is right in the middle, three numbers on each side. Neither the first nor the last number is alone.',
    'done': "Only split off a single number at one of the ends, and you'd return 4.",
}


def by_trying(arr):
    """The slow, certain answer: remove every possible palindrome, and go on with what's left."""
    @lru_cache(None)
    def go(t):
        return min([1 + go(t[:i] + t[j:]) for i in range(len(t)) for j in range(i + 1, len(t) + 1) if t[i:j] == t[i:j][::-1]], default=0)
    return go(tuple(arr))


def first_attempt(arr, equal_wins=False, ends_only=False):
    @lru_cache(None)
    def go(i, j):
        if i >= j:
            return 1
        best = go(i + 1, j - 1) if arr[i] == arr[j] else len(arr)
        if equal_wins and arr[i] == arr[j]:
            return best
        return min([best] + [go(i, k) + go(k + 1, j) for k in ((i, j - 1) if ends_only else range(i, j))])
    return go(0, len(arr) - 1)


def moves(arr, dp):
    """The moves behind the answer, each one as a list of indices."""
    def plan(i, j):
        if i == j:
            return [[i]]
        if arr[i] == arr[j] and dp[i][j] == (1 if j == i + 1 else dp[i + 1][j - 1]):
            inside = plan(i + 1, j - 1) if j > i + 1 else [[]]
            return inside[:-1] + [[i] + inside[-1] + [j]]        # the last move inside takes the two ends along
        k = next(k for k in range(i, j) if dp[i][k] + dp[k + 1][j] == dp[i][j])
        return plan(i, k) + plan(k + 1, j)

    out, left = plan(0, len(arr) - 1), list(range(len(arr)))
    for group in out:                                            # every move has to be a palindrome without gaps
        at = left.index(group[0])
        values = [arr[x] for x in group]
        assert left[at:at + len(group)] == group and values == values[::-1]
        left = left[:at] + left[at + len(group):]
    assert not left and len(out) == dp[0][-1]
    return out


def trace(arr):
    events, st = [], dict(dp=[], known=set())

    def rec(kind, **kw):
        events.append(dict(kind=kind, dp=[r[:] for r in st['dp']], known=set(st['known']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minimumMoves(self, arr: list[int]) -> int:
            n = len(arr)
            dp = [[0] * n for _ in range(n)]
            st['dp'] = dp                                        # display only
            rec('start')

            for i in range(n):
                dp[i][i] = 1
            st['known'].update((i, i) for i in range(n))         # display only
            rec('base')

            for length in range(2, n + 1):
                for i in range(n - length + 1):
                    j = i + length - 1
                    if arr[i] == arr[j]:
                        dp[i][j] = 1 if length == 2 else dp[i + 1][j - 1]
                        rec('equal', i=i, j=j)
                    else:
                        dp[i][j] = float('inf')

                    free = dp[i][j] if arr[i] == arr[j] else None    # display only
                    ways = []                                    # display only
                    for k in range(i, j):
                        dp[i][j] = min(dp[i][j], dp[i][k] + dp[k + 1][j])
                        ways.append((k, dp[i][k], dp[k + 1][j]))    # display only
                    st['known'].add((i, j))                      # display only
                    rec('best', i=i, j=j, free=free, ways=ways)

            try:
                return dp[0][n - 1]
            finally:                                             # display only: carry the moves out
                gone = []
                for group in moves(arr, dp):
                    rec('move', group=group, gone=list(gone))
                    gone += group
                rec('done', gone=gone)

    assert Solution().minimumMoves(arr) == by_trying(arr)
    return events


def spoken(xs):
    xs = [str(x) for x in xs]
    return ' and '.join([', '.join(xs[:-1]), xs[-1]] if len(xs) > 1 else xs)


def count(x):
    return f'{x} move' + ('' if x == 1 else 's')


def words(e, arr, notes, seen):
    k = e['kind']
    note = notes.get(k if k in ('start', 'done') else (e['i'], e['j']) if k == 'best' else '', '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return (f'Remove {spoken(arr)}. In each move, you may take out a palindrome: numbers that read the same both ways.',
                note or 'Afterwards, the gap closes. So numbers can become neighbors that were not neighbors before.', KEY)
    if k == 'base':
        return ('A single number is a palindrome. So removing it takes one move.', 'Now we go to longer and longer parts of the list, and use the shorter ones.', 2.2)
    if k == 'done':
        return (f"Everything is gone after {count(e['dp'][0][-1])}. That's the answer.", note or 'No other order can do it with fewer.', END)
    if k == 'move':
        values = [arr[x] for x in e['group']]
        what = f'the {values[0]}' if len(values) == 1 else spoken(values) + ' together'
        nth = len({x for x in seen if isinstance(x, tuple)}) + 1
        seen.add(('move', nth))
        wide = len(values) > 1 and e['group'][-1] - e['group'][0] >= len(values)
        return (f"Move {nth}: remove {what}.", 'They were not neighbors at the beginning, but now the gap between them has closed.' if wide else
                "This is what the table has found out. Let's do it." if nth == 1 else '', KEY if wide else 1.9)
    i, j = e['i'], e['j']
    part = spoken(arr[i:j + 1])
    if k == 'equal':
        x = e['dp'][i][j]
        if j == i + 1:
            return f'{part}: two equal numbers next to each other. They go in one move.', '', 1.9
        return (f"{part}: both ends are {arr[i]}. They go along for free, so it's {count(x)}, as for the inside alone.",
                'The last move on the inside takes out a palindrome. With the same number on both sides, it still is one.' if 'free' not in seen else '',
                KEY if 'free' not in seen and not seen.add('free') else 1.9)
    x, (at, a, b) = e['dp'][i][j], min(e['ways'], key=lambda w: w[1] + w[2])
    if e['free'] is not None and e['free'] <= a + b:
        return f"No split of {part} is better than {count(x)}.", note, KEY if note else 1.4
    left, right = spoken(arr[i:at + 1]), spoken(arr[at + 1:j + 1])
    if j == i + 1:
        return f'{part}: the ends are different. So they go one by one, in 2 moves.', note, 1.4
    if e['free'] is not None:
        return f"But split {part} after index {at}, and it's {a} plus {b}, so only {count(x)}.", note, KEY
    return (f"{part}: the best split is after index {at}. That's {a} plus {b}, so {count(x)}.",
            note or ('The ends are different, so they never go in the same move. There has to be a split somewhere.' if first or 'why' not in seen and not seen.add('why') else ''), KEY if note else 2.4 if 'long' not in seen and not seen.add('long') else 1.6)


def build(arr, subtitle, notes=None):
    n = len(arr)
    sc = Scene('#1246 Palindrome Removal', subtitle, side_width=265)
    legend = [(ACTIVE, 'this part'), (style('window')[1], 'used for it'), (style('good')[1], 'removed now, or the answer')]
    seen = set()
    for e in trace(arr):
        k, i, j = e['kind'], e.get('i'), e.get('j')
        cells, looks, rows, links, cuts = list(arr), {}, [], [], ()
        if k in ('equal', 'best'):
            cells_on = {x: 'window' for x in range(i, j + 1)}
            looks[i, j] = 'active'
            if k == 'equal' or e['free'] is not None and e['free'] <= min(a + b for _, a, b in e['ways']):
                cells_on[i] = cells_on[j] = 'active'
                if j > i + 1:
                    looks[i + 1, j - 1] = 'window'
            else:
                at, _, _ = min(e['ways'], key=lambda w: w[1] + w[2])
                looks[i, at] = looks[at + 1, j] = 'window'
                cuts = (at + 1,)
            best = e['dp'][i][j]
            free = best if k == 'equal' else e['free']
            if free is not None:
                rows.append(('equal ends', free, *(['good'] if free == best else [])))
            for at, a, b in e.get('ways', []):
                name = f"{' '.join(map(str, arr[i:at + 1]))} | {' '.join(map(str, arr[at + 1:j + 1]))}"
                rows.append((name, f'{a} + {b} = {a + b}', *(['good'] if a + b == best and (free is None or free > best) else [])))
        else:
            cells_on = {}
        if k in ('move', 'done'):
            cells = [None if x in e['gone'] else v for x, v in enumerate(arr)]
            cells_on = {x: 'muted' for x in e['gone']} | {x: 'good' for x in e.get('group', [])}
            looks[0, n - 1] = 'good'
        for a in range(n):
            for b in range(a):
                looks[a, b] = 'muted'
        shown = [[e['dp'][a][b] if (a, b) in e['known'] or (a, b) == (i, j) else None for b in range(n)] for a in range(n)]
        cap, sub, hold = words(e, arr, notes or {}, seen)
        table = DPTableView(shown, row_labels=[f'from {a}' for a in range(n)], col_labels=[f'to {b}' for b in range(n)], styles=looks, max_cell=44 if n < 6 else 40, font=17, title='Fewest moves')
        sc.frame([ArrayView(cells, cells_on, title='arr', cell=50, cuts=cuts), table], cap, sub, hold,
                 side=MapView(rows, 'Ways to do it', headers=('split', 'moves') if rows else ('', ''), empty='(nothing to choose)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for arr, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_trying(arr) == first_attempt(arr, equal_wins=True) == first_attempt(arr, ends_only=True) == want
    assert by_trying(HARD_EQUAL) == 2 and first_attempt(HARD_EQUAL, equal_wins=True) == 3
    assert by_trying(HARD_ENDS) == 2 and first_attempt(HARD_ENDS, ends_only=True) == 4
    return [
        (build(HARD_EQUAL, 'Hard example: arr = [1,2,1,1,3,1]. The ends are equal, and that is a trap. Answer: 2.', NOTES_EQUAL),
         "If the two ends are equal, take the number for the inside, and otherwise try the splits. That passes both of LeetCode's examples. Here, the inside takes 3 moves. "
         "But the list is just two palindromes next to each other, so 2 moves are enough. The splits have to be tried every time."),
        (build(HARD_ENDS, 'Hard example: arr = [1,2,1,3,4,3]. Two palindromes side by side. Answer: 2.', NOTES_ENDS),
         "Only split off the first number or the last one, because every split could be made of small steps. That passes both of LeetCode's examples. Here, it takes the palindromes apart, "
         "and you'd return 4. The split has to be tried at every place."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: arr = [1,3,4,1,5]')
    finish(sc, 1246, "Watch the part 1, 3, 4, 1: both ends are 1, and they don't cost an extra move. They go together with the last number between them.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
