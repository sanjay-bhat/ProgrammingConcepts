#!/usr/bin/env python3
"""#1334 Find the City With the Smallest Number of Neighbors at a Threshold Distance: open one stop after the other.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. Each trip exists in both directions; the steps show one of them.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (4, [[0, 1, 3], [1, 2, 1], [1, 3, 4], [2, 3, 1]], 4)      # LeetCode example 1
SAMPLES = [(MAIN, 3), ((5, [[0, 1, 2], [0, 4, 8], [1, 2, 3], [1, 4, 2], [2, 3, 1], [3, 4, 1]], 2), 0)]
SPOT_MAIN = {0: (0.04, 0.5), 1: (0.45, 0.04), 2: (0.96, 0.5), 3: (0.45, 0.96)}

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind, city or cities) or by 'start' / 'done', and hold the frame.
# 1) The stop in the innermost loop.
HARD_ORDER = (4, [[0, 2, 1], [2, 3, 1], [1, 3, 1]], 3)
SPOT_ORDER = {0: (0.04, 0.5), 2: (0.35, 0.5), 3: (0.65, 0.5), 1: (0.96, 0.5)}
NOTES_ORDER = {
    'start': "The four cities are in a row. From 0 to 1, you need two stops, 2 and 3.",
    ('shorter', 2, 0, 3): "Half of the way from 0 to 1 is ready now.",
    ('shorter', 3, 0, 1): "The first half was found when city 2 was opened. With the stop in the inner loop, 0 to 1 is checked before that, and never again.",
    ('count', 1): "With the wrong order of the loops, there'd be no way from 1 to 0, and city 1 would win with a count of 2.",
    'done': "All the cities get everywhere. Put the stop in the innermost loop, and you'd return 1.",
}
# 2) Walking from city to city, and ticking off each city at the first visit.
HARD_TICK = (4, [[0, 1, 2], [0, 3, 1], [1, 2, 3], [1, 3, 1]], 4)
SPOT_TICK = {3: (0.04, 0.5), 0: (0.4, 0.04), 1: (0.6, 0.96), 2: (0.98, 0.5)}
NOTES_TICK = {
    'start': "From city 3, there are two ways to city 1: straight, or through city 0.",
    ('shorter', 1, 2, 3): "3 plus 1 is 4, exactly the limit. But only if you go straight from 1 to 3. The way through 0 would be too long.",
    ('count', 2): "City 2 doesn't get to 0: it's 5 away.",
    ('count', 3): "Somebody who walks through 0 first ticks off city 1 with only 1 left, and never gets to 2.",
    'done': "Tick off cities at the first visit, and city 3 would seem to have only two others in reach. You'd return 3.",
}


def by_walking(n, edges, limit):
    """The slow, certain answer: try every path that doesn't visit a city twice."""
    best = {}

    def walk(s, u, seen, d):
        best[s, u] = min(best.get((s, u), d), d)
        for a, b, w in edges:
            for x, y in ((a, b), (b, a)):
                if x == u and y not in seen:
                    walk(s, y, seen | {y}, d + w)
    for s in range(n):
        walk(s, s, {s}, 0)
    counts = [sum(best.get((s, t), limit + 1) <= limit for t in range(n) if t != s) for s in range(n)]
    return max(c for c in range(n) if counts[c] == min(counts))


def stop_inside(n, edges, limit):
    """First attempt 1: for each pair, try all the stops."""
    far = 10 ** 9
    dist = [[0 if i == j else far for j in range(n)] for i in range(n)]
    for u, v, w in edges:
        dist[u][v] = dist[v][u] = w
    for i in range(n):
        for j in range(n):
            for k in range(n):
                dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])
    counts = [sum(d <= limit for d in row) for row in dist]
    return max(c for c in range(n) if counts[c] == min(counts))


def tick_off(n, edges, limit):
    """First attempt 2: walk on while there's distance left, and never visit a city again."""
    roads = {c: [] for c in range(n)}
    for u, v, w in edges:
        roads[u].append((v, w))
        roads[v].append((u, w))

    def walk(u, left, seen):
        for v, w in roads[u]:
            if v not in seen and w <= left:
                seen.add(v)
                walk(v, left - w, seen)
        return seen
    counts = [len(walk(c, limit, {c})) for c in range(n)]
    return max(c for c in range(n) if counts[c] == min(counts))


def trace(n, edges, distanceThreshold):
    events = []
    way = {}                                                    # the cities of each known trip, only for the drawing
    st = dict(dist=[], counts={}, best=-1)

    def rec(kind, **kw):
        events.append(dict(kind=kind, dist=[r[:] for r in st['dist']], counts=dict(st['counts']), best=st['best'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findTheCity(self, n: int, edges: list[list[int]], distanceThreshold: int) -> int:
            INF = float('inf')
            dist = [[INF] * n for _ in range(n)]
            for i in range(n):
                dist[i][i] = 0
            for u, v, w in edges:
                dist[u][v] = dist[v][u] = w
                way[u, v], way[v, u] = [u, v], [v, u]           # display only
            st.update(dist=dist)                                # display only
            rec('start')

            for k in range(n):
                shorter = 0                                     # display only
                rec('open', k=k)
                for i in range(n):
                    for j in range(n):
                        old = dist[i][j]                        # display only
                        if dist[i][k] + dist[k][j] < dist[i][j]:
                            dist[i][j] = dist[i][k] + dist[k][j]
                            way[i, j] = way[i, k] + way[k, j][1:]   # display only
                            shorter += 1                        # display only
                            if i < j:                           # display only: the way back is the same
                                rec('shorter', k=k, i=i, j=j, old=old, way=way[i, j])
                if not shorter:                                 # display only
                    rec('nothing', k=k)

            result, min_reach = -1, n + 1
            for i in range(n):
                reachable = sum(1 for j in range(n) if i != j and dist[i][j] <= distanceThreshold)
                before = min_reach                              # display only
                if reachable <= min_reach:
                    min_reach, result = reachable, i
                st['counts'][i] = reachable                     # display only
                st['best'] = result                             # display only
                rec('count', i=i, before=before)
            try:                                                # so the step is tied to the return line
                return result
            finally:
                rec('done')

    assert Solution().findTheCity(n, edges, distanceThreshold) == by_walking(n, edges, distanceThreshold)
    return events


def listed(xs):
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def words(e, case, note):
    n, _, limit = case
    k = e['kind']
    if k == 'start':
        return ("The table starts with the direct roads. A dot means that no way is known yet.",
                note or "Now open the cities as stops, one after the other, and see which trips get shorter.", KEY)
    if k == 'open':
        return f"Open city {e['k']}. From now on, trips may go through it.", note, KEY if note else 1.2
    if k == 'nothing':
        return f"City {e['k']} doesn't make any trip shorter.", note, KEY if note else 1.2
    if k == 'shorter':
        i, j, v, d = e['i'], e['j'], e['k'], e['dist']
        was = 'There was no way before.' if e['old'] == float('inf') else f"Before, it was {e['old']}."
        return (f"From {i} to {j} through {v}: {d[i][v]} plus {d[v][j]} is {d[i][j]}. {was}",
                note or (f"The way is {', '.join(map(str, e['way']))}. Its two halves were already in the table." if len(e['way']) > 3 else ''),
                KEY if note or len(e['way']) > 3 else 1.9)
    if k == 'count':
        i = e['i']
        near = [j for j in range(n) if j != i and e['dist'][i][j] <= limit]
        cap = f"City {i} gets to {listed(near)}. That's {len(near)}." if near else f"City {i} doesn't get anywhere."
        tie = len(near) == e['before'] and i > 0
        return cap, note or ("The same count as the best one so far. The larger number wins, so this city takes over." if tie else
                             "That's the smallest count so far." if len(near) < e['before'] else ''), KEY if note or tie else 1.6
    return f"The answer is city {e['best']}, with {e['counts'][e['best']]} other cities in reach.", note or f"For equal counts, the city with the larger number wins.", END


def build(case, spots, subtitle, notes=None):
    n, edges, limit = case
    sc = Scene('#1334 The City With the Fewest Neighbors', subtitle, side_width=220)
    legend = [(ACTIVE, 'this trip'), (style('window')[1], 'open as a stop'), (style('good')[1], 'in reach')]
    for e in trace(*case):
        k, inf = e['kind'], float('inf')
        key = {'open': ('open', e.get('k')), 'nothing': ('nothing', e.get('k')), 'count': ('count', e.get('i')),
               'shorter': ('shorter', e.get('k'), e.get('i'), e.get('j'))}.get(k, k)
        note = (notes or {}).get(key, '')
        opened = 0 if k == 'start' else e['k'] + 1 if 'k' in e else n
        looks = {(c, c): 'muted' for c in range(n)}
        nodes = {c: 'window' if c < opened and k not in ('count', 'done') else 'plain' for c in range(n)}
        lines, rings, rows = {}, [], []
        if 'k' in e:
            rings = [(e['k'], style('window')[1])]
        if k == 'shorter':
            i, j, v = e['i'], e['j'], e['k']
            looks.update({(i, v): 'window', (v, j): 'window', (i, j): 'active'})
            nodes.update({c: 'active' for c in (i, j)})
            lines = {(a, b): 'active' for a, b in zip(e['way'], e['way'][1:])}
            rows = [(f'{i} to {v}', str(e['dist'][i][v]), 'window'), (f'{v} to {j}', str(e['dist'][v][j]), 'window'), (f'{i} to {j}', str(e['dist'][i][j]), 'active')]
        if k in ('count', 'done'):
            rows = [(f'city {c}', str(x), *(['good'] if c == e['best'] else [])) for c, x in e['counts'].items()]
            for c in ([e['i']] if k == 'count' else [e['best']]):
                nodes[c] = 'active' if k == 'count' else 'good'
                for j in range(n):
                    if j != c:
                        looks[c, j] = 'good' if e['dist'][c][j] <= limit else 'bad'
                        if k == 'count' and e['dist'][c][j] <= limit:
                            nodes[j] = 'good'
        shown = [['.' if x == inf else x for x in row] for row in e['dist']]
        cap, sub, hold = words(e, case, note)
        graph = GraphView(spots, [(u, v, str(w)) for u, v, w in edges], styles=nodes, edge_styles=lines, rings=rings, height=170)
        table = TableView(shown, row_labels=[f'from {c}' for c in range(n)], col_labels=[f'to {c}' for c in range(n)], styles=looks)
        sc.frame([graph, table], cap, sub, hold, legend=legend, counters={'limit': limit},
                 side=MapView(rows, 'In reach' if k in ('count', 'done') else 'The trip', headers=('', ''), empty='(nothing yet)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_walking(*case) == stop_inside(*case) == tick_off(*case) == want
    assert by_walking(*HARD_ORDER) == 3 and stop_inside(*HARD_ORDER) == 1
    assert by_walking(*HARD_TICK) == 2 and tick_off(*HARD_TICK) == 3
    return [
        (build(HARD_ORDER, SPOT_ORDER, 'Hard example: n = 4, edges = [[0,2,1],[2,3,1],[1,3,1]], limit 3. Answer: 3.', NOTES_ORDER),
         "For each pair of cities, try all the stops. That sounds natural, but it puts the stop in the innermost loop. It passes both of LeetCode's "
         "examples. Here, the pair 0 and 1 is finished too early, and you'd return 1. With the stop in the outer loop, the answer is 3."),
        (build(HARD_TICK, SPOT_TICK, 'Hard example: n = 4, edges = [[0,1,2],[0,3,1],[1,2,3],[1,3,1]], limit 4. Answer: 2.', NOTES_TICK),
         "Walk from city to city while there's distance left, and tick off every city you visit. That passes both examples too. But the first way to a city "
         "isn't always the shortest. Here, city 3 would miss city 2, and you'd return 3. The answer is 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, SPOT_MAIN, 'LeetCode example 1: n = 4, edges = [[0,1,3],[1,2,1],[1,3,4],[2,3,1]], distanceThreshold = 4')
    finish(sc, 1334, "Watch the trip from 0 to 3. It's 7 at first, and when city 2 is opened as a stop, it becomes 5.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
