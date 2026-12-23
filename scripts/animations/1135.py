#!/usr/bin/env python3
"""#1135 Connecting Cities With Minimum Cost: cheapest first, and never pay for a link you have.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# (n, connections, where each city is drawn)
MAIN = (3, [[1, 2, 5], [1, 3, 6], [2, 3, 1]], {1: (0.5, 0.0), 2: (0.15, 1.0), 3: (0.85, 1.0)})     # LeetCode example 1
SAMPLES = [((3, [[1, 2, 5], [1, 3, 6], [2, 3, 1]]), 6), ((4, [[1, 2, 3], [3, 4, 4]]), -1)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by the two cities, or by the kind of step, and hold the frame.
# 1) The n - 1 cheapest connections, without looking for loops.
HARD_LOOP = (5, [[1, 2, 1], [3, 4, 8], [2, 3, 2], [3, 5, 9], [1, 3, 3], [4, 5, 4]],
             {1: (0.0, 0.0), 2: (0.0, 1.0), 3: (0.42, 0.5), 4: (1.0, 0.0), 5: (1.0, 1.0)})
NOTES_LOOP = {
    'start': "Five cities need four connections. The four cheapest cost 1, 2, 3 and 4. Can we simply take those?",
    (1, 3): "It's one of the four cheapest. But it only closes the triangle, and doesn't bring in a new city.",
    (3, 4): "This one is expensive, but without it, the two groups would never meet.",
    'done': "Take the four cheapest, and you'd pay 10. But cities 4 and 5 would be cut off from the rest.",
}
# 2) Every city picks its own cheapest connection, and that's it.
HARD_PAIRS = (6, [[2, 3, 10], [1, 2, 1], [1, 6, 20], [3, 4, 2], [4, 5, 12], [5, 6, 3]],
              {1: (0.0, 0.0), 2: (0.0, 1.0), 3: (0.38, 1.0), 4: (0.38, 0.0), 5: (1.0, 0.0), 6: (1.0, 1.0)})
NOTES_PAIRS = {
    'start': "What if each city simply picks its own cheapest connection? Keep an eye on the pairs.",
    (5, 6): "Now every city has the cheapest connection that it can get. But we have three separate pairs.",
    (2, 3): "Neither city 2 nor city 3 would have picked this one. For the group, it's the cheapest way out.",
    'done': "If each city only picked its own favorite, you'd have three connections and not five, and you'd return -1.",
}


def every_choice(n, connections):
    """The slow, certain answer: every selection of n - 1 connections that links all the cities."""
    best = -1
    for pick in combinations(connections, n - 1):
        if linked(n, pick):
            cost = sum(c[2] for c in pick)
            best = cost if best < 0 else min(best, cost)
    return best


def linked(n, pick):
    reach, more = {1}, True
    while more:
        new = {b for x, y, _ in pick for a, b in ((x, y), (y, x)) if a in reach} - reach
        more = bool(new)
        reach |= new
    return len(reach) == n


def cheapest_ones(n, connections):
    """First attempt 1: the n - 1 cheapest, whatever they link."""
    pick = sorted(connections, key=lambda c: c[2])[:n - 1]
    return sum(c[2] for c in pick) if len(pick) == n - 1 else -1


def own_favorite(n, connections):
    """First attempt 2: each city takes the cheapest connection that touches it."""
    pick = []
    for city in range(1, n + 1):
        mine = [c for c in connections if city in c[:2]]
        if not mine:
            return -1
        best = min(mine, key=lambda c: c[2])
        if best not in pick:
            pick.append(best)
    return sum(c[2] for c in pick) if len(pick) == n - 1 else -1


def trace(n, connections):
    events = []
    want = every_choice(n, connections)
    st = dict(parent=list(range(n + 1)), order=[], taken=[], skipped=[], total=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, parent=list(st['parent']), order=[tuple(c) for c in st['order']],
                           taken=list(st['taken']), skipped=list(st['skipped']), total=st['total'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minimumCost(self, n, connections):
            parent = list(range(n + 1))
            rank = [0] * (n + 1)
            st.update(parent=parent, order=connections)         # display only
            rec('start')

            def find(x):
                while parent[x] != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                return x

            def union(x, y):
                px, py = find(x), find(y)
                if px == py: return False
                if rank[px] < rank[py]: px, py = py, px
                parent[py] = px
                if rank[px] == rank[py]: rank[px] += 1
                return True

            connections.sort(key=lambda c: c[2])
            rec('sort')
            total, edges = 0, 0
            for c1, c2, cost in connections:
                rec('look', at=(c1, c2, cost))
                if union(c1, c2):
                    total += cost
                    edges += 1
                    st['taken'].append((c1, c2))                # display only
                    st['total'] = total                         # display only
                    rec('take', at=(c1, c2, cost))
                    if edges == n - 1:
                        rec('done')
                        return total
                else:
                    st['skipped'].append((c1, c2))              # display only
                    rec('skip', at=(c1, c2, cost))
            return -1

    assert Solution().minimumCost(n, [list(c) for c in connections]) == want
    return events


def root(parent, x):
    while parent[x] != x:
        x = parent[x]
    return x


def words(e, n, note):
    k, groups = e['kind'], len({root(e['parent'], x) for x in range(1, n + 1)})
    if k == 'start':
        return (f'Link all {n} cities, and pay as little as possible. At first, each city is a group of its own.',
                note or 'Every connection we build turns two groups into one.', KEY)
    if k == 'sort':
        return 'Sort the connections by cost, and go through them from the cheapest.', note or 'For each one, we ask a single question: are its two cities linked already?', STEP
    if k == 'done':
        got = len(e['taken'])
        return (f"That's {got} connections for {n} cities, so everything is linked. The total is {e['total']}.",
                note or "We don't need to look at the rest. It only gets more expensive.", END)
    a, b, cost = e['at']
    if k == 'look':
        return f'Next: {a} to {b}, for {cost}. Are these two linked already?', '', 1.4
    if k == 'skip':
        return f"Yes, there's a way from {a} to {b} already. So we don't build it.", note or "It would only close a loop. We'd pay for nothing.", KEY
    left = 'Now all the cities are in one group.' if groups == 1 else f'Now there are {groups} groups left.'
    return f"No, they aren't. So we build it. {left}", note or f"We've spent {e['total']} so far.", KEY if note or groups == 1 else STEP


def build(problem, subtitle, notes=None):
    n, connections, pos = problem
    sc = Scene('#1135 Connecting Cities With Minimum Cost', subtitle, side_width=270)
    legend = [(ACTIVE, 'looking at'), (style('good')[1], 'built'), (REJECT, 'skipped')]
    for e in trace(n, connections):
        k, at = e['kind'], e.get('at')
        note = (notes or {}).get(at[:2] if at else k, '')
        now = at[:2] if at else None
        looks, rows = {}, []
        for a, b, cost in e['order']:
            if (a, b) == now and k == 'look':
                s, what = 'active', '?'
            elif (a, b) in e['taken']:
                s, what = 'good', 'built'
            elif (a, b) in e['skipped']:
                s, what = 'bad', 'skipped'
            else:
                s, what = ('muted', 'not needed') if k == 'done' else (None, '')
            looks[a, b] = s
            rows.append((f'{a} – {b}   {cost}', what, *([s] if s else [])))
        roots = [root(e['parent'], x) for x in range(1, n + 1)]
        kinds = sorted(set(roots))
        styles = {x: 'good' if k == 'done' else f'region{[1, 2, 3, 4, 5, 9][kinds.index(roots[x - 1])]}' if roots.count(roots[x - 1]) > 1 else 'plain'
                  for x in range(1, n + 1)}
        cap, sub, hold = words(e, n, note)
        rings = [(c, ACTIVE) for c in now] if k == 'look' else []
        graph = GraphView(pos, [(a, b, str(cost)) for a, b, cost in connections], styles=styles, rings=rings,
                          edge_styles={p: s for p, s in looks.items() if s and s != 'muted'}, height=320)
        sc.frame([graph], cap, sub, hold, side=MapView(rows, 'The price list', headers=('cities, cost', '')),
                 counters={'total': e['total'], 'groups': len(kinds)}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for a, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert every_choice(*a) == cheapest_ones(*a) == own_favorite(*a) == want
    assert every_choice(*HARD_LOOP[:2]) == 15 and cheapest_ones(*HARD_LOOP[:2]) == 10
    assert every_choice(*HARD_PAIRS[:2]) == 28 and own_favorite(*HARD_PAIRS[:2]) == -1
    return [
        (build(HARD_LOOP, 'Hard example: 5 cities, and three of the cheap connections form a triangle. Answer: 15.', NOTES_LOOP),
         "Take the four cheapest connections, because you need four. That passes both of LeetCode's examples. Here it costs 10, but one of the four "
         "only closes a triangle, and cities 4 and 5 are cut off. The right total is 15."),
        (build(HARD_PAIRS, 'Hard example: 6 cities that pair up first. Answer: 28.', NOTES_PAIRS),
         "Let every city pick its own cheapest connection. That passes both examples too. Here the cities end up in three pairs that aren't "
         "linked to each other. The two connections between the pairs are nobody's favorite, but you can't do without them. The answer is 28."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: n = 3, connections = [[1,2,5],[1,3,6],[2,3,1]]')
    finish(sc, 1135, "Watch the number of groups: each connection we build turns two groups into one, and when only one is left, we can stop.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
