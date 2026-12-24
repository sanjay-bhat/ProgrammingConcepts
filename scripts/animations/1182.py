#!/usr/bin/env python3
"""#1182 Shortest Distance to Target Color: walk once from each side, and keep the smaller distance.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = dict(colors=[1, 1, 2, 1, 3, 2, 2, 3, 3], queries=[[1, 3], [2, 2], [6, 1]])            # LeetCode example 1
SAMPLES = [(MAIN, [3, 0, 3]), (dict(colors=[1, 2], queries=[[0, 3]]), [-1])]
MAIN_SLOW = {('left', 3), ('right', 3)}                          # the walks that are shown cell by cell

# Hard examples (interactive page only). The first attempts pass both of LeetCode's examples.
# Notes are keyed by (way, color, index), by the number of the query, or by the kind of step, and hold the frame.
# 1) The walk back overwrites what the first walk found.
HARD_BOTH = dict(colors=[2, 1, 3, 1, 1, 1, 2], queries=[[1, 2], [2, 2], [5, 2]])
SLOW_BOTH = {('left', 2), ('right', 2)}
NOTES_BOTH = {
    ('left', 2, 5): "From the left, the nearest 2 is 5 steps away. We don't know yet that there's one right next door.",
    ('right', 2, 5): "Here the walk back is a real improvement: 1 and not 5.",
    ('right', 2, 2): "4 steps to the right, but only 2 to the left. Keep the smaller one. Just writing down the new number would lose it.",
    0: "If the walk back had overwritten the first one, you'd return 5 here.",
}
# 2) Index 0 taken for 'not seen yet'.
HARD_ZERO = dict(colors=[3, 1, 2, 2, 1], queries=[[3, 3], [0, 3], [4, 2]])
SLOW_ZERO = {('left', 3), ('right', 3)}
NOTES_ZERO = {
    ('left', 3, 0): "last is 0 now. That's a real place in the list. In Python, 'if last' would treat it as 'nothing seen'.",
    ('left', 3, 3): "All of these distances are counted from index 0. So minus 1 has to be the sign for 'nothing yet', and not 0.",
    0: "With 'if last', the only 3 would never be noticed, and you'd return minus 1.",
}


def by_looking(colors, queries):
    """The slow, certain answer: look at every cell for every query."""
    return [min([abs(i - j) for j, x in enumerate(colors) if x == c], default=-1) for i, c in queries]


def first_attempt(colors, queries, overwrite=False, falsy=False):
    """Two walks, with one mistake: no min() on the way back, or 'if last' instead of a check for -1."""
    n, out = len(colors), []
    for i, c in queries:
        dist = [None] * n
        for way in (1, -1):
            last = None
            for j in range(n)[::way]:
                if colors[j] == c:
                    last = j
                if last if falsy else last is not None:
                    d = abs(j - last)
                    dist[j] = d if overwrite or dist[j] is None else min(dist[j], d)
        out.append(-1 if dist[i] is None else dist[i])
    return out


def trace(colors, queries):
    events = []
    want = by_looking(colors, queries)
    st = dict(dist=[], out=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, dist=[r[:] for r in st['dist']], out=list(st['out']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def shortestDistanceColor(self, colors, queries):
            n = len(colors)
            INF = float('inf')
            dist = [[INF] * n for _ in range(3)]
            st['dist'] = dist                                   # display only
            rec('start')
            for c in range(3):
                last = -1
                for i in range(n):
                    if colors[i] == c + 1:
                        last = i
                    if last != -1:
                        dist[c][i] = i - last
                    rec('left', c=c + 1, i=i, last=last, old=INF)
            for c in range(3):
                last = -1
                for i in range(n - 1, -1, -1):
                    old = dist[c][i]                            # display only
                    if colors[i] == c + 1:
                        last = i
                    if last != -1:
                        dist[c][i] = min(dist[c][i], last - i)
                    rec('right', c=c + 1, i=i, last=last, old=old)
            answers = [-1 if dist[q[1] - 1][q[0]] == INF else dist[q[1] - 1][q[0]] for q in queries]
            for k, x in enumerate(answers):                     # display only
                st['out'].append(x)
                rec('query', k=k)
            return answers

    assert Solution().shortestDistanceColor(colors, queries) == want
    return events


INF = float('inf')


def steps(x):
    return f'{x} step' + ('' if x == 1 else 's')


def words(e, colors, queries, slow):
    k = e['kind']
    if k == 'start':
        return ("Before any query, we fill a table: from every index, how far is it to each color?",
                "No distance is known yet. First we walk from left to right, once per color.", KEY)
    if k == 'query':
        i, c = queries[e['k']]
        d = e['out'][-1]
        return (f"Query: from index {i} to color {c}. The table says {d}." if d >= 0 else f"Query: from index {i} to color {c}. There's no such color, so it's minus 1.",
                f"That's {'one look' if e['k'] else 'just one look'} into the table, and no searching." if e['k'] < 2 else '', END if e['k'] == len(queries) - 1 else KEY if not e['k'] else STEP)
    c, i, last, way = e['c'], e['i'], e['last'], e['kind']
    d = abs(i - last)
    if (way, c) not in slow:                                    # one frame for the whole walk
        if last < 0:
            return f"Walk from the {'left' if way == 'left' else 'right'} for color {c}: there isn't one, so nothing changes.", '', STEP
        return (f"Walk from the {way} for color {c}. " + ("Each index gets the distance to the last one we passed." if way == 'left' else "A number only changes if the new one is smaller."),
                "Before the first one, we don't know anything yet." if way == 'left' and colors[0] != c else '', 1.9)
    side = 'to the left' if way == 'left' else 'to the right'
    if last < 0:
        return f"Index {i}, color {c}, from the {way}. We haven't passed one yet, so there's nothing to write down.", '', 0.9
    if d == 0:
        return f"Index {i} has color {c} itself. The distance is 0, and we remember: last is {i}.", '', 1.5
    if way == 'left':
        return f"Index {i}. The last {c} we passed was at index {last}, {steps(d)} {side}.", '', 1.2
    if e['old'] == INF:
        return f"Index {i}. The next {c} is at index {last}, {steps(d)} {side}. From the left, there was none at all.", "Now this index has an answer, too.", KEY if d == 1 else STEP
    if d < e['old']:
        return f"Index {i}. The next {c} is {steps(d)} {side}. That beats {e['old']}, so we keep {d}.", '', STEP
    return f"Index {i}. The next {c} is {steps(d)} {side}. We already have {e['old']}, so it stays.", '', STEP


def build(run, subtitle, notes=None, slow=MAIN_SLOW):
    colors, queries = run['colors'], run['queries']
    n = len(colors)
    sc = Scene('#1182 Shortest Distance to Target Color', subtitle, side_width=230)
    legend = [(ACTIVE, 'here now'), (style('gold')[1], 'nearest one passed'), (style('good')[1], 'distance written')]
    for e in trace(**run):
        k = e['kind']
        walk = k in ('left', 'right')
        whole = walk and (k, e['c']) not in slow
        if whole and e['i'] != (n - 1 if k == 'left' else 0):
            continue                                            # the walk is shown in one frame, at its end
        looks, cells, pointers = {}, {}, {}
        if walk and whole:
            cells = {i: 'gold' for i in range(n) if colors[i] == e['c']}
            looks = {(e['c'] - 1, i): 'good' for i in range(n) if e['dist'][e['c'] - 1][i] != INF}
        elif walk:
            if e['last'] >= 0:
                cells[e['last']] = 'gold'
                pointers['last'] = e['last']
                looks[e['c'] - 1, e['i']] = 'good' if e['dist'][e['c'] - 1][e['i']] != e['old'] else 'window'
            else:
                looks[e['c'] - 1, e['i']] = 'active'
            cells[e['i']] = 'active'
            pointers['i'] = e['i']
        if k == 'query':
            i, c = queries[e['k']]
            looks[c - 1, i] = 'good'
            cells = {j: 'gold' for j in range(n) if colors[j] == c and abs(i - j) == e['out'][-1]}
            pointers = {'from': i}
        cap, sub, hold = words(e, colors, queries, slow)
        note = (notes or {}).get((k, e['c'], e['i']) if walk else e['k'] if k == 'query' else k)
        if note:
            sub, hold = note, max(hold, KEY)
        rows = [(f'from {i} to {c}', str(e['out'][j]) if j < len(e['out']) else '?', *(['good'] if j < len(e['out']) else [])) for j, (i, c) in enumerate(queries)]
        table = TableView([['?' if x == INF else x for x in r] for r in e['dist']], row_labels=[f'to {c}' for c in (1, 2, 3)],
                          col_labels=[str(i) for i in range(n)], styles=looks, title='Distance from each index')
        sc.frame([ArrayView(colors, cells, pointers, title='colors', cell=46), table], cap, sub, hold, legend=legend,
                 side=MapView(rows, 'Queries', headers=('question', 'answer')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for x, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert by_looking(**x) == first_attempt(**x, overwrite=True) == first_attempt(**x, falsy=True) == want
    assert by_looking(**HARD_BOTH) == [1, 2, 1] and first_attempt(**HARD_BOTH, overwrite=True) == [5, 4, 1]
    assert by_looking(**HARD_ZERO) == [3, 0, 1] and first_attempt(**HARD_ZERO, falsy=True) == [-1, -1, 1]
    return [
        (build(HARD_BOTH, 'Hard example: the color is on both sides, and the left one is nearer. Answer: [1, 2, 1].', NOTES_BOTH, SLOW_BOTH),
         "Walk back from the right and simply write down the new distance. That passes both of LeetCode's examples, because the color is only ever on one side there, or right at the index. "
         "Here the left one is nearer, and its distance gets overwritten: you'd return 5, 4, 1. Keep the smaller of the two, and it's 1, 2, 1."),
        (build(HARD_ZERO, 'Hard example: the only 3 is at index 0. Answer: [3, 0, 1].', NOTES_ZERO, SLOW_ZERO),
         "Write 'if last' to ask whether you've passed the color yet. That passes both examples. But if it's at index 0, last is 0, and Python takes that for 'no'. "
         "You'd return minus 1, minus 1 and 1, although the 3 is there. Compare with a value that can't be an index."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: colors = [1,1,2,1,3,2,2,3,3], queries = [[1,3],[2,2],[6,1]]')
    finish(sc, 1182, "Watch the walk back for color 3: indices that had no answer from the left get one from the right.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
