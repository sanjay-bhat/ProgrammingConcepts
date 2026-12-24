#!/usr/bin/env python3
"""#1140 Stone Game II: what the other player doesn't get is yours, so fill the table from the back.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [2, 7, 9, 4, 4]                                           # LeetCode example 1
SAMPLES = [(MAIN, 10), ([1, 2, 3, 4, 5, 100], 104)]

# Hard example (interactive page only). The first attempt passes both of LeetCode's examples.
# Notes are keyed by (pile, M) or by the kind of step, and hold the frame.
# M becomes X, instead of the larger one of the two.
HARD = [1, 8, 1, 1, 9, 1, 9, 9]
DETAIL = (2, 2)                                                  # the pile and M where M's rule decides: show every move
NOTES = {
    'start': "The question that matters here: after a small move, does M go down again? It doesn't.",
    ('try', 2, 2, 1): "One pile is a small move, but M doesn't go down to 1. If it did, the other player would get only 11 here, and not 20.",
    (2, 2): "With M going down, 1 pile would look like the better move here, for 19 stones. And everything after that would be wrong.",
    (0, 1): "After her move, M is 2. Bob takes four piles, and Alice gets the last two.",
    'done': "If M simply became X, you'd return 20.",
}


def by_playing(piles, i=0, m=1, new_m=max):
    """The slow, certain answer: play every game. Returns (stones of the player to move, stones of the other one)."""
    if i >= len(piles):
        return 0, 0
    best = None
    for x in range(1, min(2 * m, len(piles) - i) + 1):
        other, mine = by_playing(piles, i + x, new_m(m, x), new_m)
        mine += sum(piles[i:i + x])
        if best is None or mine > best[0]:
            best = mine, other
    return best


def m_is_x(m, x):
    """The first attempt: M is set to the number of piles taken, and can go down."""
    return x


def best_game(piles, dp, suffix):
    """The moves of a best game, read from the finished table."""
    i, m, moves = 0, 1, []
    while i < len(piles):
        if i + 2 * m >= len(piles):
            x = len(piles) - i
        else:
            x = next(x for x in range(1, 2 * m + 1) if suffix[i] - dp[i + x][max(m, x)] == dp[i][m])
        moves.append((i, x))
        i, m = i + x, max(m, x)
    return moves


def trace(piles):
    events = []
    want = by_playing(piles)[0]
    st = dict(dp=[], suffix=[], known=set())

    def rec(kind, **kw):
        events.append(dict(kind=kind, dp=[r[:] for r in st['dp']], suffix=list(st['suffix']), known=set(st['known']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def stoneGameII(self, piles):
            n = len(piles)
            suffix = [0] * (n + 1)
            for i in range(n - 1, -1, -1):
                suffix[i] = suffix[i + 1] + piles[i]
            dp = [[0] * (n + 1) for _ in range(n)]
            st.update(dp=dp, suffix=suffix)                     # display only
            rec('start')
            for i in range(n - 1, -1, -1):
                for m in range(1, n + 1):
                    if i + 2 * m >= n:
                        dp[i][m] = suffix[i]
                        st['known'].add((i, m))                 # display only
                        if m == n:                              # display only: once per row
                            rec('all', i=i, m=m, first=next(k for k in range(1, n + 1) if i + 2 * k >= n))
                        continue
                    options = []                                # display only
                    for x in range(1, 2 * m + 1):
                        dp[i][m] = max(dp[i][m], suffix[i] - dp[i + x][max(m, x)])
                        options.append((x, dp[i + x][max(m, x)]))   # display only
                        rec('try', i=i, m=m, x=x, options=list(options))
                    st['known'].add((i, m))                     # display only
                    rec('best', i=i, m=m, options=list(options))
            rec('done', moves=best_game(piles, dp, suffix))
            return dp[0][1]

    assert Solution().stoneGameII(piles) == want
    return events


def plural(x, what='pile'):
    return f'{x} {what}' + ('' if x == 1 else 's')


def words(e, piles, note):
    k = e['kind']
    if k == 'start':
        return ("You take 1 to 2M piles from the front. What you don't get, the other player gets.",
                note or "Start at the back, where there's little left to decide. Bob and Alice follow the same rules, so one table is enough.", KEY)
    if k == 'done':
        told = [f"{'Alice' if t % 2 == 0 else 'Bob'} takes {', '.join(str(p) for p in piles[i:i + x])}" for t, (i, x) in enumerate(e['moves'])]
        return f"Alice gets {e['dp'][0][1]} stones. {'. '.join(told)}.", note or "Taking as much as possible in the first move would've been worse.", END
    i, rest = e['i'], e['suffix'][e['i']]
    if k == 'all':
        f = e['first']
        left = len(piles) - i
        cap = (f"{'Only' if left == 1 else 'From here on,'} {plural(left)} left, with {plural(rest, 'stone')}. "
               f"{'With any M' if f == 1 else f'With M at least {f}'}, you can take everything.")
        if i == 0:
            return ('The rest of this row gets filled as well.', "But the game starts with M = 1, so nobody ever needs these numbers.", 1.8)
        return cap, 'So these entries are simply all the stones that are left.' if i >= len(piles) - 2 else '', STEP if i < len(piles) - 1 else KEY
    m = e['m']
    if k == 'try':
        x, other = e['options'][-1]
        return (f"M is {m}, and {rest} stones are left. Take {plural(x)}, and the other player gets {other}. So you get {rest - other}.",
                note or f"The next turn starts at pile {i + x}, with M = {max(m, x)}." + (" M doesn't go down." if x < m else ''), KEY if note else 1.7)
    x, other = max(e['options'], key=lambda o: rest - o[1])
    ties = [o[0] for o in e['options'] if o[1] == other]
    return (f"With pile {i} in front and M = {m}, the best move is {plural(x)}, for {rest - other} stones.",
            note or ('The larger grab is the better one here.' if x == 2 * m else
                     f'Taking {2 * m} piles would leave the other player with more.' if len(ties) == 1 and i == 0 else ''), KEY if note or i == 0 and m == 1 else STEP)


def build(piles, subtitle, notes=None, every_move=True):
    n = len(piles)
    sc = Scene('#1140 Stone Game II: the rest is mine, minus what you get', subtitle, side_width=250)
    legend = [(ACTIVE, 'working on'), (style('window')[1], 'what the other player gets'), (style('good')[1], 'best')]
    for e in trace(piles):
        k = e['kind']
        i, m = e.get('i'), e.get('m')
        note = (notes or {}).get({'best': (i, m), 'try': (k, i, m, e.get('x'))}.get(k, k), '')
        if k in ('try', 'best') and (i == 0 and m > 1 or k == 'try' and not every_move and (i, m) != DETAIL):
            continue                                            # rows nobody needs, and moves that only repeat the idea
        cells = {x: 'muted' for x in range(i or 0)}
        looks, rows = {}, []
        if k == 'all':
            cells.update({x: 'good' for x in range(i, n)})
            looks = {(i, c): 'good' for c in range(e['first'] - 1, n)}
        if k in ('try', 'best'):
            rest = e['suffix'][i]
            top = max(rest - o for _, o in e['options'])
            x, other = e['options'][-1] if k == 'try' else max(e['options'], key=lambda o: rest - o[1])
            cells.update({c: 'active' if k == 'try' else 'good' for c in range(i, i + x)})
            looks = {(i, m - 1): 'active' if k == 'try' else 'good', (i + x, max(m, x) - 1): 'window'}
            for y, o in e['options']:
                rows.append((f'take {y}', f'{rest} - {o} = {rest - o}', *(['good'] if k == 'best' and rest - o == top else ['active'] if k == 'try' and y == x else [])))
        if k == 'done':
            looks = {(0, 0): 'good'}
            cells = {c: 'region0' if t % 2 == 0 else 'region1' for t, (a, x) in enumerate(e['moves']) for c in range(a, a + x)}
        shown = [[e['dp'][r][c] if (r, c) in e['known'] else ('?' if (r, c) == (i, m) else None) for c in range(1, n + 1)] for r in range(n)]
        if k == 'try':
            shown[i][m - 1] = '?'
        if k == 'done':
            rows = [(f"{'Alice' if t % 2 == 0 else 'Bob'}", ' + '.join(map(str, piles[a:a + x])), f'region{t % 2}') for t, (a, x) in enumerate(e['moves'])]
        cap, sub, hold = words(e, piles, note)
        table = TableView(shown, row_labels=[f'pile {r}' for r in range(n)], col_labels=[f'M={c}' for c in range(1, n + 1)], styles=looks)
        sc.frame([ArrayView(piles, cells, title='piles', cell=46 if n < 7 else 40), table], cap, sub, hold,
                 side=MapView(rows, 'The game' if k == 'done' else 'The moves', headers=('who', 'takes') if k == 'done' else ('move', 'what I get'),
                              empty='(nothing to choose)'), legend=legend)
    return sc


def hard():
    """A harder input for the interactive page (scripts/motion_build.py)."""
    for p, want in SAMPLES:                                     # the first attempt passes LeetCode's examples
        assert by_playing(p)[0] == by_playing(p, new_m=m_is_x)[0] == want
    assert by_playing(HARD, 3, 2)[0] == 20 and by_playing(HARD, 3, 1, m_is_x)[0] == 11      # the numbers in the notes
    assert by_playing(HARD)[0] == 27 and by_playing(HARD, new_m=m_is_x)[0] == 20
    return (build(HARD, 'Hard example: piles = [1,8,1,1,9,1,9,9]. M never goes down. Answer: 27.', NOTES, every_move=False),
            "Set M to X after each move, instead of the larger one of the two. That passes both of LeetCode's examples. Here a player who takes only one "
            "pile would shrink the other one's reach, and you'd get 20. By the real rules, M stays as it is after a small move, and Alice gets 27.")


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: piles = [2,7,9,4,4]')
    finish(sc, 1140, "Watch the very last choice: two piles would give Alice more right away, but then M is 2, and Bob takes everything that's left.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
