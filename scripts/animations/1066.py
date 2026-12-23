#!/usr/bin/env python3
"""#1066 Campus Bikes II: one table entry for each set of bikes that's gone.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([[0, 0], [1, 1], [2, 0]], [[1, 0], [2, 2], [2, 1]])     # LeetCode example 2
SAMPLES = [([[0, 0], [2, 1]], [[1, 2], [3, 3]], 6), (*MAIN, 4),
           ([[i, 0] for i in range(5)], [[i, 999] for i in range(5)], 4995)]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (kind, mask, bike) or by kind alone, and hold the frame.
# 1) Each worker takes the nearest free bike.
HARD_NEAREST = ([[4, 0], [2, 1], [0, 0]], [[1, 0], [3, 1], [5, 2]])
NOTES_NEAREST = {
    'start': "If each worker took the nearest free bike, W0 would take B1, W1 would take B0, and W2 would have to go all the way to B2.",
    ('new', 0, 2): "For W0, B2 is one step further away than B1. It looks like the worse choice.",
    ('better', 6, 0): "Here it pays off. W0 took the bike that nobody else is close to, and W2 is left with one right next door.",
    'done': "With the nearest bike for each, it's 2 plus 2 plus 7, so 11.",
}
# 2) The answer is the last entry of the table.
HARD_LAST = ([[1, 0], [2, 2]], [[0, 1], [2, 1], [4, 2]])
NOTES_LAST = {
    'start': "Two workers, but three bikes. One bike will be left over.",
    ('all', 3): "Everyone has a bike, and B2 is still there. So the answer can be in any entry with two bikes.",
    ('never', 7): "All three bikes gone? With two workers, that can't happen. The last entry never gets a value.",
    'done': "Return the last entry of the table, and you'd return infinity.",
}


def dist(p, q):
    return abs(p[0] - q[0]) + abs(p[1] - q[1])


def by_trying(workers, bikes):
    """The slow, certain answer: every assignment."""
    return min(sum(map(dist, workers, some)) for some in itertools.permutations(bikes, len(workers)))


def nearest_first(workers, bikes):
    """First attempt 1: each worker, in order, takes the nearest free bike."""
    free, total = list(bikes), 0
    for w in workers:
        b = min(free, key=lambda x: dist(w, x))
        total += dist(w, b)
        free.remove(b)
    return total


def last_entry(workers, bikes):
    """First attempt 2: the same table, but the answer is read from its last entry."""
    n, m = len(workers), len(bikes)
    dp = [0] + [float('inf')] * ((1 << m) - 1)
    for mask in range(1 << m):
        w = bin(mask).count('1')
        for b in range(m):
            if w < n and not mask >> b & 1:
                nxt = mask | (1 << b)
                dp[nxt] = min(dp[nxt], dp[mask] + dist(workers[w], bikes[b]))
    return dp[-1]


def trace(workers, bikes):
    events = []
    st = {'dp': None, 'who': {0: ()}, 'ans': None}

    def rec(kind, mask=None, w=None, b=None, nxt=None, d=None, old=None):
        events.append(dict(kind=kind, mask=mask, w=w, b=b, nxt=nxt, d=d, old=old, dp=list(st['dp']),
                           who=dict(st['who']), ans=st['ans']))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def assignBikes(self, workers: list[list[int]], bikes: list[list[int]]) -> int:
            n, m = len(workers), len(bikes)
            dp = [float('inf')] * (1 << m)
            dp[0] = 0
            st['dp'] = dp
            rec('start')
            ans = float('inf')
            for mask in range(1 << m):
                if dp[mask] == float('inf'):
                    rec('never', mask)
                    continue
                w = bin(mask).count('1')
                if w == n:
                    ans = min(ans, dp[mask])
                    st['ans'] = ans
                    rec('all', mask)
                    continue
                rec('set', mask, w)
                for b in range(m):
                    if mask >> b & 1:
                        continue
                    nxt = mask | (1 << b)
                    dist = abs(workers[w][0] - bikes[b][0]) + abs(workers[w][1] - bikes[b][1])
                    old = dp[nxt]
                    dp[nxt] = min(dp[nxt], dp[mask] + dist)
                    if dp[nxt] < old:
                        st['who'][nxt] = st['who'][mask] + (b,)
                    rec('new' if old == float('inf') else 'better' if dp[nxt] < old else 'worse', mask, w, b, nxt, dist, old)
            rec('done')
            return ans

    assert Solution().assignBikes(workers, bikes) == by_trying(workers, bikes)
    return events


def names(mask, m):
    got = [f'B{b}' for b in range(m) if mask >> b & 1]
    return ' and '.join([', '.join(got[:-1]), got[-1]] if len(got) > 1 else got) or 'no bikes'


def words(e, n, m, notes, seen):
    kind, mask, w, b, d, dp = e['kind'], e['mask'], e['w'], e['b'], e['d'], e['dp']
    note = (notes or {}).get(kind) or (notes or {}).get((kind, mask)) or (notes or {}).get((kind, mask, b), '')
    first = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return ("Everyone needs a bike of their own. How small can the total distance be?",
                note or "The table has one box for each set of bikes that can be gone.", KEY if note else 2.8)
    if kind == 'set':
        why = {0: "The set is empty, and that costs nothing.", 1: "Which worker took it doesn't matter any more. Only what's gone, and what it cost."}.get(w, '')
        why = why if (kind, w) not in seen else ''
        seen.add((kind, w))
        gone = "No bike is gone yet" if not mask else f"{names(mask, m)} {'is' if w == 1 else 'are'} gone, for {dp[mask]}"
        return f"{gone}. Worker {w} is next.", note or why, KEY if note or why and w else 2.2 if why else STEP
    if kind == 'never':
        return f"{names(mask, m)}: nobody ever got here, so skip it.", note, KEY if note else STEP
    if kind == 'all':
        return (f"{names(mask, m)} are gone, and everyone has a bike. That's a total of {dp[mask]}.",
                note or ("It's the smallest one so far." if e['ans'] == dp[mask] else f"The best is still {e['ans']}."), KEY if note else 2.2)
    if kind == 'done':
        return f"The smallest total is {e['ans']}.", note or "Several assignments shared the same boxes, and only the cheapest one stayed in each.", END
    total = dp[mask] + d
    head = f"W{w} takes B{b}, {d} step{'' if d == 1 else 's'} away. " + (f"{dp[mask]} plus {d} is {total}." if mask else f"That's {total}.")
    if kind == 'new':
        return head, note or ("It's the first way to get to this set, so write it down." if first else ''), KEY if note else 2.4 if first else 1.2
    if kind == 'better':
        return head + f" Better than {e['old']}!", note or "The same bikes are gone, only for less. So the old way can be forgotten.", KEY
    return head + f" The {dp[e['nxt']]} stays.", note or ("The same bikes would be gone, but it wouldn't be cheaper." if first else ''), KEY if note or first else 1.6


def build(case, subtitle, notes=None):
    workers, bikes = case
    n, m = len(workers), len(bikes)
    sc = Scene('#1066 Campus Bikes II: which bikes are gone?', subtitle, side_width=290)
    legend = [(style('window')[1], 'worker'), (style('gold')[1], 'bike'), (ACTIVE, 'being tried'), (style('good')[1], 'taken')]
    pts = workers + bikes
    x0, x1, y0, y1 = min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)
    place = lambda p: (0.05 + 0.9 * (p[0] - x0) / (x1 - x0), 0.05 + 0.85 * (p[1] - y0) / (y1 - y0))
    spots = {**{f'W{i}': place(p) for i, p in enumerate(workers)}, **{f'B{i}': place(p) for i, p in enumerate(bikes)}}
    cols = [''.join(str(b) for b in range(m) if k >> b & 1) or '-' for k in range(1 << m)]
    seen, tries, last = set(), [], None
    for e in trace(workers, bikes):
        kind, mask, w, b = e['kind'], e['mask'], e['w'], e['b']
        if kind == 'set':
            tries = []
        if b is not None:
            tries.append((f'B{b}', f"{e['dp'][mask]} + {e['d']} = {e['dp'][mask] + e['d']}", 'bad' if kind == 'worse' else 'good'))
        if kind == 'all':
            tries = []
            if last is None or e['dp'][mask] < e['dp'][last]:
                last = mask
        at = {'start': 0, 'done': last}.get(kind, mask)
        got = e['who'].get(at, ())
        edges = [(f'W{i}', f'B{x}', str(dist(workers[i], bikes[x]))) for i, x in enumerate(got)]
        est = {(u, v): 'good' for u, v, _ in edges}
        nst = {**{f'W{i}': 'window' for i in range(n)}, **{f'B{i}': 'gold' for i in range(m)}}
        nst.update({x: 'good' for u, v, _ in edges for x in (u, v)})
        if b is not None:
            edges.append((f'W{w}', f'B{b}', str(e['d'])))
            est[(f'W{w}', f'B{b}')] = 'active'
            nst[f'W{w}'] = nst[f'B{b}'] = 'active'
        elif w is not None:
            nst[f'W{w}'] = 'active'
        cst = {(0, k): 'good' if bin(k).count('1') == n and v < float('inf') else 'window' if v < float('inf') else 'plain' for k, v in enumerate(e['dp'])}
        if kind not in ('start', 'done'):
            cst.update({(0, k): 'muted' for k in range(mask) if cst[(0, k)] == 'window'})
            cst[(0, mask)] = 'active' if kind != 'never' else 'bad'
        rings = []
        if e['nxt'] is not None:
            rings = [((0, e['nxt']), REJECT if kind == 'worse' else style('good')[1])]
        if kind == 'done':
            cst = {k: 'good' if k[1] == last else 'muted' if e['dp'][k[1]] < float('inf') else 'plain' for k in cst}
        table = DPTableView([[v if v < float('inf') else '∞' for v in e['dp']]], col_labels=cols, styles=cst, rings=rings, max_cell=58, gap=6, font=18)
        cap, sub, hold = words(e, n, m, notes, seen)
        sc.frame([GraphView(spots, edges, styles=nst, edge_styles=est, height=200),
                  TextView([], title='Smallest total for each set of bikes (- means none, 01 means B0 and B1)'), table],
                 cap, sub, hold, side=MapView(tries, f'Worker {w} tries' if w is not None else 'Tries', headers=('bike', 'before + steps'), empty='(nothing yet)'),
                 counters={'best': e['ans']} if e['ans'] is not None and e['ans'] < float('inf') else None, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for w, b, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_trying(w, b) == nearest_first(w, b) == last_entry(w, b) == want
    assert by_trying(*HARD_NEAREST) == 5 and nearest_first(*HARD_NEAREST) == 11
    assert by_trying(*HARD_LAST) == 3 and last_entry(*HARD_LAST) == float('inf')
    return [
        (build(HARD_NEAREST, f'Hard example: workers = {HARD_NEAREST[0]}, bikes = {HARD_NEAREST[1]}. Answer: 5.', NOTES_NEAREST),
         "Giving each worker the nearest free bike passes all three of LeetCode's examples. Here, the first two take the bikes in the middle and on the left, and the last "
         "one has to cross the whole campus. That's 11. If the first one walks one step more, everything fits, and the answer is 5."),
        (build(HARD_LAST, f'Hard example: workers = {HARD_LAST[0]}, bikes = {HARD_LAST[1]}. One bike is left over. Answer: 3.', NOTES_LAST),
         "In all of LeetCode's examples, there are as many bikes as workers. So reading the answer from the last entry of the table, \"all bikes gone\", passes. "
         "With a bike left over, that entry is never filled, and that version returns infinity. The answer is 3, the smallest entry with exactly two bikes gone."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'workers = {MAIN[0]}, bikes = {MAIN[1]}')
    assert trace(*MAIN)[-1]['ans'] == 4
    finish(sc, 1066, "Watch what happens when two different ways end in the same box: the same bikes are gone, so only the cheaper way has to be kept.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
