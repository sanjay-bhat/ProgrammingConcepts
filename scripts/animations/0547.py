#!/usr/bin/env python3
"""#547 Number of Provinces: one walk visits exactly one province, so count the walks.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[1, 1, 0], [1, 1, 0], [0, 0, 1]]                         # LeetCode example 1
SAMPLES = [(MAIN, 2), ([[1, 0, 0], [0, 1, 0], [0, 0, 1]], 3)]
SPOT_MAIN = [(0.1, 0.1), (0.55, 0.1), (0.9, 0.9)]


def table(n, roads):
    return [[int(i == j or (i, j) in roads or (j, i) in roads) for j in range(n)] for i in range(n)]


# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, city), or by the kind alone, and hold the frame.
# 1) Flooding the table as if it were a map with islands.
HARD_MAP = table(5, {(0, 2), (2, 4), (1, 3)})
SPOT_MAP = [(0.1, 0.1), (0.1, 0.9), (0.5, 0.1), (0.5, 0.9), (0.9, 0.1)]
NOTES_MAP = {
    'start': "Look at the 1s in the table: none of them touch. On a map, those would be 11 separate islands.",
    ('arrive', 2): "In the table, the 1 for city 2 has a 0 on both sides. That doesn't matter: a 1 in column 2 means city 2.",
    'done': "Flood the table like a map, and you'd say 11. The rows and columns are names, not places.",
}
# 2) Counting every city that has no direct connection to an earlier one.
HARD_LATE = table(6, {(0, 5), (1, 5), (2, 4), (3, 4)})
SPOT_LATE = [(0.05, 0.1), (0.05, 0.9), (0.95, 0.1), (0.95, 0.9), (0.68, 0.5), (0.32, 0.5)]
NOTES_LATE = {
    'start': "Cities 0, 1, 2 and 3 have no direct connection among themselves.",
    ('arrive', 5): "City 5 is the one in the middle. Its row leads back to 0, and on to 1.",
    ('skip', 1): "City 1 has no connection to an earlier city, so it looks like a new province. But the walk has been here, by way of 5.",
    ('skip', 3): "The same again: 2 and 3 only meet in city 4, which comes later in the list.",
    'done': "Count each city without a direct connection to an earlier one, and you'd get 4.",
}


def by_names(m):
    """The slow, certain answer: pass the smallest name along until nothing changes."""
    name = list(range(len(m)))
    for _ in m:
        for i, row in enumerate(m):
            for j, v in enumerate(row):
                if v:
                    name[i] = name[j] = min(name[i], name[j])
    return len(set(name))


def as_map(m):
    """First attempt 1: count the islands in the table."""
    land = {(i, j) for i, row in enumerate(m) for j, v in enumerate(row) if v}
    count = 0
    while land:
        count += 1
        todo = [land.pop()]
        while todo:
            i, j = todo.pop()
            for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if q in land:
                    land.remove(q)
                    todo.append(q)
    return count


def direct_only(m):
    """First attempt 2: count the cities that aren't connected to an earlier city."""
    return sum(not any(m[i][:i]) for i in range(len(m)))


def trace(isConnected):
    events, walk = [], []                                        # walk: the cities whose call is still open
    st = dict(owner={}, provinces=0, sweep=None)                 # owner: the province in which a city was visited

    def rec(kind, **kw):
        events.append(dict(kind=kind, owner=dict(st['owner']), provinces=st['provinces'], sweep=st['sweep'], walk=list(walk), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findCircleNum(self, isConnected: List[List[int]]) -> int:
            n = len(isConnected)
            visited = [False] * n
            rec('start')

            def visit(city):
                visited[city] = True
                st['owner'][city] = st['provinces']              # display only
                walk.append(city)                                # display only
                rec('arrive', city=city)
                for other in range(n):
                    if isConnected[city][other] == 1 and not visited[other]:
                        visit(other)
                rec('back', city=city)
                walk.pop()                                       # display only

            provinces = 0
            for city in range(n):
                st['sweep'] = city                               # display only
                if not visited[city]:
                    provinces += 1
                    st['provinces'] = provinces                  # display only
                    rec('new', city=city)
                    visit(city)
                else:
                    if visited[city]:                            # display only
                        rec('skip', city=city)
            st['sweep'] = None                                   # display only
            try:                                                 # so the last step is tied to the return line
                return provinces
            finally:
                rec('done')

    answer = Solution().findCircleNum(isConnected)
    assert answer == by_names(isConnected)
    return events


def listed(xs):
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def words(e, m, note, seen):
    kind, c = e['kind'], e.get('city')
    if kind == 'start':
        return (f"There are {len(m)} cities, and nobody has been visited yet.",
                note or "Row 0 of the table lists the connections of city 0, and so on. The 1s on the diagonal only mean: connected to itself.", KEY)
    if kind == 'new':
        return (f"City {c} has no tick yet. That's a new province, number {e['provinces']}.",
                note or "Now visit everything that we can reach from here, so that nobody in this province gets counted again." if 'new' not in seen else note, KEY)
    if kind == 'arrive':
        others = [x for x in range(len(m)) if m[c][x] and x != c]
        fresh = [x for x in others if x not in e['owner']]
        if not others:
            text = "Its row has no other city."
        elif fresh:
            text = f"Its row leads to {listed(others)}."
        else:
            text = f"Its row leads to {listed(others)}, but {'that one is' if len(others) == 1 else 'those are'} ticked off already."
        return f"Visit city {c}, and tick it off right away. {text}", note, KEY if note or len(seen) < 3 else STEP
    if kind == 'back':
        if len(e['walk']) == 1:
            return f"Nothing new can be reached from city {c}. This walk is over, and province {e['provinces']} is complete.", note, STEP
        return f"City {c} has nothing new to offer. Go back to city {e['walk'][-2]}.", note, 0.9
    if kind == 'skip':
        return (f"City {c} has a tick already, so skip it.",
                note or ("The walk came through here, so this city has been counted together with its province." if 'skip' not in seen else ''),
                KEY if note or 'skip' not in seen else STEP)
    return f"Every city has a tick. We needed {e['provinces']} walks, so the answer is {e['provinces']}.", note or "One walk per province, never more and never less.", END


def build(m, spots, subtitle, notes=None):
    n = len(m)
    sc = Scene('#547 Number of Provinces: count the walks', subtitle, height=560, side_width=max(200, 40 + 46 * n))
    notes, seen = notes or {}, set()
    f = lambda x: f'c{x}'
    roads = [(f(i), f(j)) for i in range(n) for j in range(i) if m[i][j]]
    legend = [(ACTIVE, 'we are here'), (CURSOR, 'next in the list'), (style('region0')[1], 'colour = province')]
    for e in trace(m):
        kind, c, owner = e['kind'], e.get('city'), e['owner']
        note = notes.get(kind) or notes.get((kind, c), '')
        colour = {x: f'region{k - 1}' for x, k in owner.items()}
        rings = [(f(e['sweep']), CURSOR)] if kind in ('new', 'skip') else [(f(c), ACTIVE)] if c is not None else []
        used = {(f(a), f(b)): 'active' for a, b in zip(e['walk'], e['walk'][1:])}
        cells = [[{'style': colour.get(i, 'plain') if v else 'muted', 'label': str(v)} for v in row] for i, row in enumerate(m)]
        marks = [((c, j), ACTIVE if kind != 'skip' else CURSOR, 3) for j in range(n)] if kind in ('arrive', 'back') else []
        cap, sub, hold = words(e, m, note, seen)
        seen.add(kind)
        sc.frame([GraphView({f(x): p for x, p in enumerate(spots)}, roads, styles={f(x): s for x, s in colour.items()}, edge_styles=used,
                            text={f(x): x for x in range(n)}, rings=rings, height=215),
                  ChipsView([(str(x), colour[x]) for x in e['walk']], 'The walk so far', empty='(no walk is running)')],
                 cap, sub, hold, legend=legend, counters={'provinces': e['provinces']},
                 side=GridView(cells, outlines=marks, bridges=False, cell=38))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for m, want in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert by_names(m) == as_map(m) == direct_only(m) == want
    assert by_names(HARD_MAP) == 2 and as_map(HARD_MAP) == 11
    assert by_names(HARD_LATE) == 2 and direct_only(HARD_LATE) == 4
    return [
        (build(HARD_MAP, SPOT_MAP, 'Hard example: 0-2, 2-4 and 1-3 are connected. Answer: 2.', NOTES_MAP),
         "The table looks like a map, so you could count its islands. That passes both of LeetCode's examples. Here, no two 1s touch, and you'd return 11. "
         "But rows and columns are only the numbers of the cities, and there are 2 provinces."),
        (build(HARD_LATE, SPOT_LATE, 'Hard example: 0 and 1 meet in city 5, and 2 and 3 meet in city 4. Answer: 2.', NOTES_LATE),
         "Count each city that isn't directly connected to an earlier one. That passes both of LeetCode's examples, too. Here, the cities only meet through a "
         "city that comes later, and you'd return 4. The right answer is 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, SPOT_MAIN, 'LeetCode example 1: isConnected = [[1,1,0],[1,1,0],[0,0,1]]')
    finish(sc, 547, "Watch city 1 when its turn comes in the list. It has a tick from the first walk, so it isn't counted again.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
