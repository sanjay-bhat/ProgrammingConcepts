#!/usr/bin/env python3
"""#120 Triangle: every box learns the cheapest way down from the two boxes below it,
starting from the bottom row, so the top never has to guess.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The orange tags in the picture are the
values dp[j] took while row i was being filled.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

TRIANGLE = [[2], [3, 4], [6, 5, 7], [4, 1, 8, 3]]          # LeetCode example 1: answer 11

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# 1) Always step to the smaller number: 3, 2, 7, 6, 4 = 22. The answer is 5, through the 6 and the -9.
HARD_GREEDY = [[3], [2, 6], [7, 8, 4], [6, 9, 5, -9], [4, 7, 8, 1, 9]]
# 2) Add up each row's smallest number: 1 + 2 + 2 + 1 + 1 = 7. Those boxes don't touch, so no
#    route visits them all. The answer is 16.
HARD_ROWS = [[1], [7, 2], [2, 8, 7], [9, 7, 6, 1], [1, 8, 9, 5, 6]]

NOTES_GREEDY = {
    ('look', 3, 3): "The -9 sits on the right-hand edge. Somebody has to tell the top about it.",
    ('fill', 2, 2): "Here's the -9 on its way up: this 4 is now worth -4, the best box in its row by far.",
    ('look', 0, 0): "The numbers below say 2 and 6, so a walker steps left. The totals say 16 and 2.",
    'done': "Down the right side: 3 + 6 + 4 - 9 + 1. Stepping to the smaller number each time gives 22.",
}
NOTES_ROWS = {
    ('fill', 3, 0): "This box starts with 9, so the cheap 1 below it can only be reached by paying 9 first.",
    ('fill', 2, 0): "2 is the smallest number in its row, but it leads down to 9 or 7, so the real cost is 12.",
    ('look', 1, 1): "From the 2 you can step to the 8 or the 7. The cheap 2 on the left edge isn't within reach.",
    'done': "Adding up each row's smallest number says 7, but those boxes don't touch, so no route visits them all.",
}


class Solution:
    """The notebook's solution, to cross-check the traced run."""
    def minimumTotal(self, triangle):
        dp = triangle[-1][:]
        for i in range(len(triangle) - 2, -1, -1):
            for j in range(len(triangle[i])):
                dp[j] = triangle[i][j] + min(dp[j], dp[j+1])
        return dp[0]


def smaller_step(triangle):
    """First attempt: from each box, step to the smaller of the two below."""
    j, total = 0, triangle[0][0]
    for row in triangle[1:]:
        if row[j + 1] < row[j]:
            j += 1
        total += row[j]
    return total


def row_minimums(triangle):
    """First attempt: add up the smallest number of each row."""
    return sum(min(row) for row in triangle)


def trace(triangle):
    events, best, chosen = [], {}, {}

    def rec(kind, **kw):
        events.append(dict(kind=kind, dp=list(dp), best=dict(best), chosen=dict(chosen), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    dp = triangle[-1][:]
    best.update({(len(triangle) - 1, k): v for k, v in enumerate(dp)})
    rec('start')
    for i in range(len(triangle) - 2, -1, -1):
        for j in range(len(triangle[i])):
            below = (dp[j], dp[j + 1])                                 # display only
            rec('look', i=i, j=j, below=below)
            dp[j] = triangle[i][j] + min(dp[j], dp[j+1])
            best[(i, j)] = dp[j]
            chosen[(i, j)] = j if below[0] <= below[1] else j + 1
            rec('fill', i=i, j=j, below=below)
    path = [(0, 0)]                                                    # display only: follow the choices down
    while path[-1] in chosen:
        path.append((path[-1][0] + 1, chosen[path[-1]]))
    rec('done', ans=dp[0], path=path)
    assert dp[0] == Solution().minimumTotal(triangle) == sum(triangle[r][c] for r, c in path)
    return events


def signed(v):
    return f'({v})' if v < 0 else str(v)


def words(e, t, notes):
    k = e['kind']
    if k == 'start':
        return ("Start at the bottom. From the last row, the cheapest total is the number itself.",
                "So dp begins as a copy of that row. Now climb, one row at a time.", KEY)
    if k == 'done':
        route = ' + '.join(signed(t[r][c]) for r, c in e['path'])
        return (f"The top holds the answer: {e['ans']}. The route is {route}.",
                notes.get('done', "Each box was worked out once, so 200 rows would take about 20,000 steps."), END)
    i, j, (a, b) = e['i'], e['j'], e['below']
    own = t[i][j]
    note = notes.get((k, i, j))
    if k == 'look':
        cap = f"Row {i}, the {own}: the two boxes below it are worth {a} and {b}. Which way is cheaper?"
        if note:
            return cap, note, KEY
        if notes:
            return cap, '', QUICK * 2
        if (i, j) == (1, 1):
            return cap, "One of them is the 5 again. Its total is ready, so nothing below it is worked out twice.", KEY
        if (i, j) == (0, 0):
            return cap, "This is the choice you couldn't make at the start. Now both sides have a price.", KEY
        return cap, '', STEP
    cap = f"{own} + min({a}, {b}) = {e['dp'][j]}. Write it into dp[{j}]."
    if note:
        return cap, note, KEY
    if notes:
        return cap, '', QUICK * 2
    if (i, j) == (2, 0):
        return cap, "From this 6, the cheapest way down costs 7. That's all the row above will need to know.", KEY
    if (i, j) == (2, 1):
        return cap, f"dp[{j}] now belongs to this row. dp[{j + 1}] still belongs to the row below, which the next box needs.", STEP
    return cap, '', STEP


def build(t, subtitle, notes=None):
    notes = notes or {}
    n = len(t)
    sc = Scene('#120 Triangle: cheapest total, from the bottom up', subtitle, side_width=250)
    legend = [(ACTIVE, 'box being worked out'), (style('window')[1], 'the two boxes below it'),
              (style('good')[1], 'cheapest total known (orange tag)')]
    pos = {f'{r},{c}': (0.5 + (c - r / 2) / max(1, n - 1), r / max(1, n - 1)) for r in range(n) for c in range(r + 1)}
    edges = [(f'{r},{c}', f'{r + 1},{d}') for r in range(n - 1) for c in range(r + 1) for d in (c, c + 1)]
    names = {f'{r},{c}': t[r][c] for r in range(n) for c in range(r + 1)}
    for e in trace(t):
        k = e['kind']
        key = lambda rc: f'{rc[0]},{rc[1]}'
        styles = {key(b): 'good' for b in e['best']}
        labels = {key(b): v for b, v in e['best'].items()}
        estyles = {(key(b), f'{b[0] + 1},{c}'): 'good' for b, c in e['chosen'].items()}
        rings, dps, rows = [], {}, []
        if k == 'start':
            dps = {x: 'good' for x in range(n)}
            rows = [('bottom row', 'copied', 'good')]
        elif k == 'done':
            styles = {key(b): 'gold' if b in e['path'] else 'muted' for b in e['best']}
            estyles = {(key(a), key(b)): 'gold' for a, b in zip(e['path'], e['path'][1:])}
            dps = {x: 'good' if x == 0 else 'muted' for x in range(n)}
            rows = [('answer', f'dp[0] = {e["ans"]}', 'good')]
        else:
            i, j, (a, b) = e['i'], e['j'], e['below']
            styles[f'{i},{j}'] = 'active'
            rings = [(f'{i},{j}', ACTIVE)]
            for d in (j, j + 1):
                styles[f'{i + 1},{d}'] = 'window'
                if k == 'look':
                    estyles[(f'{i},{j}', f'{i + 1},{d}')] = 'window'
            dps = {x: 'good' if x < j else ('plain' if x <= i + 1 else 'muted') for x in range(n)}
            if k == 'look':
                dps[j] = dps[j + 1] = 'window'
            else:
                dps[j] = 'active'
            rows = [('its number', t[i][j], 'active'), ('below left', a, 'window'), ('below right', b, 'window')]
            rows.append(('cheapest', f'{t[i][j]} + {signed(min(a, b))}', None) if k == 'look'
                        else ('cheapest', e['dp'][j], 'good'))
        cap, sub, hold = words(e, t, notes)
        graph = GraphView(pos, edges, styles=styles, edge_styles=estyles, labels=labels, rings=rings,
                          text=names, height=270)
        ptr = {'j': e['j']} if 'j' in e else {}
        sc.frame([graph, ArrayView(e['dp'], styles=dps, pointers=ptr, title='dp', cell=42)], cap, sub, hold,
                 side=MapView(rows, 'This box', headers=('what', 'value')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for t, want in ((TRIANGLE, 11), ([[-10]], -10)):                   # both slips pass both samples
        assert Solution().minimumTotal(t) == smaller_step(t) == row_minimums(t) == want
    assert Solution().minimumTotal(HARD_GREEDY) == 5 and smaller_step(HARD_GREEDY) == 22
    assert Solution().minimumTotal(HARD_ROWS) == 16 and row_minimums(HARD_ROWS) == 7
    a = build(HARD_GREEDY, 'Hard example: a cheap first step, and a -9 that only the other side can reach. Answer 5.', NOTES_GREEDY)
    b = build(HARD_ROWS, "Hard example: each row's smallest number is on the wrong side. Answer 16.", NOTES_ROWS)
    return [
        (a, "Always stepping to the smaller number passes both LeetCode samples. Here it takes the 2 and pays 22 in "
            "total, while the 6 leads to a -9 and the answer is 5."),
        (b, "Adding up the smallest number in each row also passes both samples. Here it says 7, but those numbers "
            "don't touch each other. The cheapest real route costs 16."),
    ]


def main():
    args = cli()
    sc = build(TRIANGLE, 'Step down to one of the two boxes below. Orange tag = cheapest total from there to the bottom.')
    finish(sc, 120, "Watch the top at the end: by the time it has to choose, both sides already carry the exact price "
                    "of going that way, so there's nothing to guess.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
