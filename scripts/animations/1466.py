#!/usr/bin/env python3
"""#1466 Reorder Routes to Make All Paths Lead to the City Zero: walk outward, and turn around what points your way.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
from collections import defaultdict, deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (6, [[0, 1], [1, 3], [2, 3], [4, 0], [4, 5]])             # LeetCode example 1
SPOT_MAIN = {0: (0.04, 0.25), 1: (0.35, 0.25), 3: (0.66, 0.25), 2: (0.97, 0.25), 4: (0.04, 0.9), 5: (0.35, 0.9)}
SAMPLES = [(MAIN, 3), ((5, [[1, 0], [1, 2], [3, 2], [3, 4]]), 2), ((3, [[1, 0], [2, 0]]), 0)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind, city, neighbor) or by 'start' / 'done', and hold the frame.
# 1) Going through the list of roads only once.
HARD_ORDER = (6, [[2, 3], [1, 2], [0, 1], [4, 5], [4, 0]])
SPOT_ORDER = {0: (0.04, 0.25), 1: (0.35, 0.25), 2: (0.66, 0.25), 3: (0.97, 0.25), 4: (0.04, 0.9), 5: (0.35, 0.9)}
NOTES_ORDER = {
    'start': "The list starts with the road from 2 to 3. Nobody knows yet which of them is closer to city 0.",
    ('flip', 0, 1): "In the list, this road comes third. In our walk, it comes first.",
    ('flip', 2, 3): "The first road in the list can only be decided now, because now we know that 2 is closer to city 0.",
    'done': "Go through the list only once, and you'd count 1.",
}
# 2) Counting the cities that have no road out.
HARD_OUT = (6, [[1, 0], [1, 2], [2, 3], [3, 4], [5, 1]])
SPOT_OUT = {0: (0.04, 0.25), 1: (0.28, 0.25), 2: (0.52, 0.25), 3: (0.76, 0.25), 4: (0.97, 0.25), 5: (0.28, 0.9)}
NOTES_OUT = {
    'start': "Every city needs one road out. Only city 4 has none. Does that mean that one turn is enough?",
    ('flip', 1, 2): "City 2 has a road out, but it leads to 3, away from city 0. So the count of the roads out looks fine, and it isn't.",
    'done': "Count the cities without a road out, and you'd return 1.",
}


def by_trying(n, roads):
    """The slow, certain answer: turn around 0 roads, then every single one, then every two, and so on."""
    for k in range(n):
        for turned in itertools.combinations(range(n - 1), k):
            now = [(b, a) if x in turned else (a, b) for x, (a, b) in enumerate(roads)]
            there = {0}
            for _ in range(n):
                there |= {a for a, b in now if b in there}
            if len(there) == n:
                return k


def one_pass(n, roads):
    """First attempt 1: go through the list once, and decide each road that has a known end."""
    known, count = {0}, 0
    for a, b in roads:
        if b in known:
            known.add(a)
        elif a in known:
            known.add(b)
            count += 1
    return count


def no_way_out(n, roads):
    """First attempt 2: every city needs one road out. Count those without, and the roads out of city 0."""
    out = [sum(a == c for a, _ in roads) for c in range(n)]
    return out[0] + sum(x == 0 for x in out[1:])


def trace(n, connections):
    events = []
    st = dict(q=[], visited=set(), count=0, roads={})           # roads: (from, to) as listed -> 'flip' or 'fine'

    def rec(kind, **kw):
        events.append(dict(kind=kind, q=list(st['q']), visited=set(st['visited']), count=st['count'], roads=dict(st['roads']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minReorder(self, n: int, connections: list[list[int]]) -> int:
            adj = defaultdict(list)
            for u, v in connections:
                adj[u].append((v, True))
                adj[v].append((u, False))

            visited = {0}
            q = deque([0])
            reversals = 0
            st.update(q=q, visited=visited)                     # display only
            rec('start')

            while q:
                city = q.popleft()
                rec('city', city=city, ways=[x for x, _ in adj[city]])
                for neighbor, is_original in adj[city]:
                    if neighbor in visited:
                        rec('back', city=city, to=neighbor)
                        continue
                    visited.add(neighbor)
                    rec('walk', city=city, to=neighbor, along=is_original)
                    st['roads'][(city, neighbor) if is_original else (neighbor, city)] = 'flip' if is_original else 'fine'  # display only
                    if is_original:
                        reversals += 1
                        st['count'] = reversals                 # display only
                        rec('flip', city=city, to=neighbor)
                    else:                                       # display only
                        rec('fine', city=city, to=neighbor)
                    q.append(neighbor)

            try:                                                # so the step is tied to the return line
                return reversals
            finally:
                rec('done')

    assert Solution().minReorder(n, connections) == by_trying(n, connections)
    return events


def words(e, note, first):
    k = e['kind']
    if k == 'start':
        return ("Everybody wants to get to city 0. Some of these one-way roads point in the wrong direction.",
                note or "Start at city 0 and walk outward. Every step leads away from city 0.", KEY)
    if k == 'done':
        return f"All cities are visited. We have to turn {e['count']} road{'' if e['count'] == 1 else 's'} around.", note or "Now every road leads to city 0.", END
    c = e['city']
    if k == 'city':
        new = [x for x in e['ways'] if x not in e['visited']]
        rest = "Look at its roads." if new else "There's nothing new behind it."
        return f"City {c} is next in the queue. {rest}", note, KEY if note else 1.2 if new else 1
    t = e['to']
    if k == 'back':
        return f"City {t} is visited already. That's where we came from.", note, KEY if note else 0.9
    if k == 'walk':
        return f"Walk from {c} to {t}. The arrow points {'the same way' if e['along'] else 'against us'}.", note, KEY if note else 1.4
    if k == 'flip':
        return (f"So this road leads away from city 0. Turn it around: that's number {e['count']}.",
                note or ("There's only one way to city 0 from there, so we have no choice." if first else ''), KEY if note or first else 1.5)
    return ("So this road leads to city 0 already. Leave it.",
            note or ("We may walk against the arrow. The people in the cities will drive the other way." if first else ''), KEY if note or first else 1.5)


def build(case, spots, subtitle, notes=None):
    n, roads = case
    sc = Scene('#1466 Reorder Routes: all roads lead to city 0', subtitle, side_width=230)
    legend = [(ACTIVE, 'this road'), (REJECT, 'turned around'), (style('good')[1], 'was right')]
    seen = set()
    for e in trace(*case):
        k = e['kind']
        note = (notes or {}).get((k, e['city'], e['to']) if 'to' in e else k, '')
        cap, sub, hold = words(e, note, k not in seen)
        seen.add(k)
        arrows, looks = [], {}
        for a, b in roads:
            state = e['roads'].get((a, b))
            way = (b, a) if state == 'flip' else (a, b)
            arrows.append(way)
            if state:
                looks[way] = 'bad' if state == 'flip' else 'good'
            if k in ('walk', 'back') and {a, b} == {e['city'], e['to']}:
                looks[way] = 'active'
        nodes = {c: 'window' for c in e['visited']}
        nodes[0] = 'gold'
        rings = [(e['city'], ACTIVE)] if 'city' in e else []
        if 'to' in e and k != 'back':
            nodes[e['to']] = 'active'
        waiting = [str(c) for c in e['q']] + ([str(e['to'])] if k in ('walk', 'flip', 'fine') else [])
        sc.frame([GraphView(spots, arrows, directed=True, styles=nodes, edge_styles=looks, rings=rings, height=320)], cap, sub, hold,
                 side=QueueView(waiting, 'Cities waiting'), counters={'turned': e['count']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_trying(*case) == one_pass(*case) == no_way_out(*case) == want
    assert by_trying(*HARD_ORDER) == 4 and one_pass(*HARD_ORDER) == 1
    assert by_trying(*HARD_OUT) == 3 and no_way_out(*HARD_OUT) == 1
    return [
        (build(HARD_ORDER, SPOT_ORDER, 'Hard example: connections = [[2,3],[1,2],[0,1],[4,5],[4,0]]. Answer: 4.', NOTES_ORDER),
         "Go through the list once: if one end of a road is connected to city 0 already, you know its direction. That passes all three of LeetCode's examples, "
         "because their roads are listed from the inside to the outside. Here the list starts far away, and you'd count 1. The answer is 4."),
        (build(HARD_OUT, SPOT_OUT, 'Hard example: connections = [[1,0],[1,2],[2,3],[3,4],[5,1]]. Answer: 3.', NOTES_OUT),
         "Every city needs a road out, so count the cities that have none. That passes all three examples too. Here, only city 4 has none, and you'd return 1. "
         "But cities 2 and 3 have a road out that leads the wrong way. The answer is 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, SPOT_MAIN, 'LeetCode example 1: n = 6, connections = [[0,1],[1,3],[2,3],[4,0],[4,5]]')
    finish(sc, 1466, "Watch the first two roads: we walk along one with its arrow and along the other one against it, and only the first has to be turned.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
