#!/usr/bin/env python3
"""#1319 Number of Operations to Make Network Connected: count the networks, and don't rewire anything.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (6, [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3]])             # LeetCode example 2
SAMPLES = [(4, [[0, 1], [0, 2], [1, 2]], 1), (*MAIN, 2), (6, [[0, 1], [0, 2], [0, 3], [1, 2]], -1)]
SPOT = {0: (0.3, 0.05), 1: (0.3, 0.95), 2: (0.05, 0.5), 3: (0.55, 0.5), 4: (0.9, 0.05), 5: (0.9, 0.95)}

# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# Notes are keyed by (kind of step, cable), or by the kind alone, and hold the frame.
# 1) Counting the computers without a cable.
HARD_LONELY = (7, [[0, 1], [1, 2], [0, 2], [3, 4], [4, 5], [3, 5]])
SPOT_LONELY = {0: (0.18, 0.05), 1: (0.05, 0.95), 2: (0.31, 0.95), 3: (0.6, 0.05), 4: (0.47, 0.95), 5: (0.73, 0.95), 6: (0.95, 0.5)}
NOTES_LONELY = {
    ('spare', (0, 2)): "The first circle is closed. It could give away any one of its three cables.",
    ('join', (4, 5)): "Everybody here has a cable now. Still, nobody can reach the first three computers.",
    'done': "Only computer 6 has no cable. Count computers like that, and you'd return 1.",
}
# 2) Looking for spare cables in triangles.
HARD_RING = (8, [[0, 1], [1, 2], [2, 3], [3, 4], [4, 0], [5, 6], [6, 7]])
SPOT_RING = {0: (0.27, 0.05), 1: (0.5, 0.42), 2: (0.41, 0.98), 3: (0.13, 0.98), 4: (0.04, 0.42), 5: (0.7, 0.2), 6: (0.95, 0.5), 7: (0.7, 0.85)}
NOTES_RING = {
    'enough': "7 cables are exactly enough for 8 computers. So there has to be a spare one somewhere.",
    ('spare', (4, 0)): "This closes a circle of five. There's no triangle in it, and still one cable is spare.",
    'done': "Look for triangles, and you'd find none. You'd return -1, although one move is enough.",
}


def count_by_walking(n, cables):
    """The certain answer for the check: walk through each network and count them."""
    left, networks = set(range(n)), 0
    while left:
        networks += 1
        todo = [left.pop()]
        for x in todo:
            for cable in cables:
                if x in cable:
                    y = sum(cable) - x
                    if y in left:
                        left.discard(y)
                        todo.append(y)
    return -1 if len(cables) < n - 1 else networks - 1


def lonely_computers(n, cables):
    """First attempt 1: every computer without a cable needs one move."""
    return -1 if len(cables) < n - 1 else sum(all(i not in cable for cable in cables) for i in range(n))


def triangles_only(n, cables):
    """First attempt 2: the networks are counted correctly, but only triangles count as spare cables."""
    have = {frozenset(cable) for cable in cables}
    spare = sum({frozenset(p) for p in combinations(three, 2)} <= have for three in combinations(range(n), 3))
    group = [{i} for i in range(n)]
    for a, b in cables:
        both = group[a] | group[b]
        for i in both:
            group[i] = both
    moves = len({min(g) for g in group}) - 1
    return moves if spare >= moves else -1


def trace(n, connections):
    events = []
    st = dict(parent=list(range(n)), networks=n)

    def leader(x):                                               # display only: find() without its shortcut
        while st['parent'][x] != x:
            x = st['parent'][x]
        return x

    def rec(kind, k=None):
        events.append(dict(kind=kind, k=k, head=[leader(i) for i in range(n)], networks=st['networks']))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def makeConnected(self, n: int, connections: list[list[int]]) -> int:
            if len(connections) < n - 1:
                return -1
            rec('enough')

            parent = list(range(n))
            size = [1] * n
            st['parent'] = parent                                # display only

            def find(x):
                while parent[x] != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                return x

            networks = n
            rec('start')
            k = -1                                               # display only
            for a, b in connections:
                k += 1                                           # display only
                a, b = find(a), find(b)
                if a != b:
                    if size[a] < size[b]:
                        a, b = b, a
                    parent[b] = a
                    size[a] += size[b]
                    networks -= 1
                    st['networks'] = networks                    # display only
                    rec('join', k)
                else:                                            # display only
                    rec('spare', k)
            try:                                                 # so the last step is tied to the return line
                return networks - 1
            finally:
                rec('done')

    assert Solution().makeConnected(n, connections) == count_by_walking(n, connections)
    return events


def words(e, n, cables, note, seen):
    kind, first, left = e['kind'], e['kind'] not in seen, e['networks']
    if kind == 'enough':
        return (f"{n} computers need at least {n - 1} cables. We have {len(cables)}, so it's possible.",
                note or "With fewer, we'd return -1 without looking at any of them.", KEY)
    if kind == 'start':
        return f"Before we read any cable, every computer is on its own. That's {left} networks.", note or "From here on, we only count.", KEY
    if kind == 'join':
        a, b = cables[e['k']]
        return f"The cable {a}-{b} joins two networks. That's one less, so {left}.", note, KEY if note else STEP
    if kind == 'spare':
        a, b = cables[e['k']]
        return (f"The cable {a}-{b} is a spare one: {a} and {b} are in the same network already. Still {left}.",
                note or ("It closes a circle. Unplug it, and everybody can still reach everybody in there." if first else ''), KEY if note or first else STEP)
    return f"{left} networks are left. Each move joins two of them, so the answer is {left - 1}.", note or "Two spare cables, two moves. We never had to say which cable goes where.", END


def build(n, cables, spots, subtitle, notes=None):
    sc = Scene('#1319 Make Network Connected: count, don\'t rewire', subtitle, height=590)
    notes, seen, spare = notes or {}, set(), set()
    spots = {str(i): p for i, p in spots.items()}
    legend = [(ACTIVE, 'this cable'), (REJECT, 'spare cable'), (style('region1')[1], 'same colour = same network')]
    for e in trace(n, cables):
        kind, k = e['kind'], e['k']
        note = notes.get(kind) or notes.get((kind, tuple(cables[k])) if k is not None else None, '')
        if kind == 'spare':
            spare.add(k)
        upto = len(cables) if kind == 'done' else -1 if k is None else k
        chips = [(f'{a}-{b}', 'active' if j == k else 'bad' if j in spare else 'good' if j < upto else 'plain') for j, (a, b) in enumerate(cables)]
        hot = {(str(a), str(b)): 'active' if j == k else 'bad' if j in spare else f"region{e['head'][a]}" for j, (a, b) in enumerate(cables) if j <= upto}
        rings = [(str(x), ACTIVE) for x in cables[k]] if k is not None else []
        cap, sub, hold = words(e, n, cables, note, seen)
        seen.add(kind)
        sc.frame([ChipsView(chips, 'cables'),
                  GraphView(spots, [(str(a), str(b)) for a, b in cables], styles={str(i): f"region{e['head'][i]}" for i in range(n)}, edge_styles=hot, rings=rings, height=240)],
                 cap, sub, hold, legend=legend, counters={'networks': e['networks']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for n, cables, want in SAMPLES:                              # both first attempts pass LeetCode's examples
        assert count_by_walking(n, cables) == lonely_computers(n, cables) == triangles_only(n, cables) == want
    assert count_by_walking(*HARD_LONELY) == 2 and lonely_computers(*HARD_LONELY) == 1
    assert count_by_walking(*HARD_RING) == 1 and triangles_only(*HARD_RING) == -1
    return [
        (build(*HARD_LONELY, SPOT_LONELY, 'Hard example: 7 computers, and only one of them has no cable. Answer: 2.', NOTES_LONELY),
         "Count the computers that have no cable at all, since each of them needs one. That passes all of LeetCode's examples. Here, two circles of three computers can't reach "
         "each other, though everybody in them has a cable. You'd return 1. The answer is 2."),
        (build(*HARD_RING, SPOT_RING, 'Hard example: 8 computers, and a circle of five. Answer: 1.', NOTES_RING),
         "Look for triangles to find out how many cables are spare. That passes all of LeetCode's examples, too. Here, the spare cable is in a circle of five, "
         "and there's no triangle anywhere. You'd return -1. The answer is 1."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, SPOT, 'LeetCode example 2: 6 computers, connections = [[0,1],[0,2],[0,3],[1,2],[1,3]]')
    finish(sc, 1319, "Watch the counter. It goes down only if a cable joins two networks, and the last two cables don't change it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
