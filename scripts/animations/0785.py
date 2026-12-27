#!/usr/bin/env python3
"""#785 Is Graph Bipartite: one node chooses its side, and all the others are forced.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
from itertools import combinations, product
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403


def lists(n, lines):
    graph = [[] for _ in range(n)]
    for a, b in lines:
        graph[a].append(b)
        graph[b].append(a)
    return [sorted(x) for x in graph]


MAIN = [[1, 3], [0, 2], [1, 3], [0, 2]]                          # LeetCode example 2
SAMPLES = [([[1, 2, 3], [0, 2], [0, 1, 3], [0, 2]], False), (MAIN, True)]
SPOT_MAIN = [(0.15, 0.1), (0.85, 0.1), (0.85, 0.9), (0.15, 0.9)]

# Hard examples (interactive page only). The first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, node) or (kind, node, neighbour), or by the kind alone, and hold the frame.
# 1) A separate part with a ring of 5: a search from node 0 never gets there, and there's no triangle in it.
HARD_RING = lists(7, [(0, 1), (2, 3), (3, 4), (4, 5), (5, 6), (6, 2)])
SPOT_RING = [(0.02, 0.1), (0.02, 0.9), (0.6, 0.0), (0.95, 0.38), (0.82, 0.95), (0.38, 0.95), (0.25, 0.38)]
NOTES_RING = {
    'start': "The graph has two separate parts, and there isn't a single triangle in it.",
    ('seed', 2): "The search from node 0 is over, and it never got here. If we stopped now, we'd say true.",
    ('paint', 3, 4): "Two waves run round the ring, one on each side. They'll meet at the bottom.",
    ('clash', 4, 5): "A ring with 5 nodes can't be split, because 5 is an odd number. Looking for triangles wouldn't have found that.",
}
# 2) Handing out the sides in the order of the numbers.
HARD_ORDER = lists(6, [(0, 4), (4, 5), (5, 1), (1, 2), (2, 3), (3, 0)])
SPOT_ORDER = [(0.05, 0.5), (0.95, 0.5), (0.7, 0.95), (0.3, 0.95), (0.3, 0.05), (0.7, 0.05)]
NOTES_ORDER = {
    'start': "A ring of six nodes, but the numbers are mixed up. Nodes 0 and 1 are on opposite ends.",
    ('paint', 2, 1): "Node 1 is forced onto the other side. If you'd gone by the numbers, you'd have put it on the same side as 0 long ago.",
    'done': "Put every node without a side on the left, in the order of the numbers, and 0 and 1 end up together. You'd say false.",
}


def by_trying(graph):
    """The slow, certain answer: try every split."""
    n = len(graph)
    return any(all(s[a] != s[b] for a in range(n) for b in graph[a]) for s in product((0, 1), repeat=n))


def only_from_zero(graph):
    """First attempt 1a: a correct search, but only from node 0."""
    side, queue = {0: 1}, [0]
    while queue:
        a = queue.pop()
        for b in graph[a]:
            if b not in side:
                side[b] = -side[a]
                queue.append(b)
            elif side[b] == side[a]:
                return False
    return True


def no_triangle(graph):
    """First attempt 1b: it can be split if no three nodes are all connected to each other."""
    return not any(b in graph[a] and c in graph[b] and c in graph[a] for a, b, c in combinations(range(len(graph)), 3))


def by_number(graph):
    """First attempt 2: go through the nodes by number. No side yet? Take the first one."""
    side = {}
    for a in range(len(graph)):
        side.setdefault(a, 1)
        for b in graph[a]:
            if side.setdefault(b, -side[a]) == side[a]:
                return False
    return True


def trace(graph):
    events = []
    st = dict(side=[0] * len(graph), queue=(), done=set())

    def rec(kind, **kw):
        events.append(dict(kind=kind, side=list(st['side']), queue=list(st['queue']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def isBipartite(self, graph: list[list[int]]) -> bool:
            n = len(graph)
            side = [0] * n
            st['side'] = side                                    # display only
            rec('start')

            for start in range(n):
                if side[start] != 0:
                    continue
                side[start] = 1
                queue = deque([start])
                st['queue'] = queue                              # display only
                rec('seed', node=start)
                while queue:
                    node = queue.popleft()
                    rec('take', node=node)
                    for neighbor in graph[node]:
                        if side[neighbor] == 0:
                            side[neighbor] = -side[node]
                            queue.append(neighbor)
                            rec('paint', node=node, nb=neighbor)
                        elif side[neighbor] == side[node]:
                            try:                                 # so the last step is tied to the return line
                                return False
                            finally:
                                rec('clash', node=node, nb=neighbor)
                        else:
                            if side[neighbor] == -side[node]:    # display only
                                rec('fine', node=node, nb=neighbor)
            try:                                                 # so the last step is tied to the return line
                return True
            finally:
                rec('done')

    assert Solution().isBipartite(graph) == by_trying(graph)
    return events


SIDE = {1: 'left', -1: 'right'}


def words(e, graph, note, seen):
    kind, a, b, side = e['kind'], e.get('node'), e.get('nb'), e['side']
    if kind == 'start':
        return (f"Can the {len(graph)} nodes go on two sides, so that no line stays within one side?",
                note or "Nobody has a side yet.", KEY)
    if kind == 'seed':
        return (f"Node {a} has no side yet, so it may choose. Put it on the left.",
                note or ("Starting on the right would give the same picture with the sides swapped." if a == 0 else ''), KEY)
    if kind == 'take':
        return f"Take node {a} from the queue. It's on the {SIDE[side[a]]}, so all its neighbours belong on the {SIDE[-side[a]]}.", note, KEY if note else STEP
    if kind == 'paint':
        return (f"Node {b} has no side yet. It has to go on the {SIDE[side[b]]}, because {a} is on the {SIDE[side[a]]}.",
                note or ("That isn't a choice. The line forces it." if 'paint' not in seen else ''), KEY if note or 'paint' not in seen else STEP)
    if kind == 'fine':
        return (f"Node {b} is on the {SIDE[side[b]]} already, and {a} is on the {SIDE[side[a]]}. This line is fine.",
                note or ("It's no problem that we've been there. Only the same side would be one." if 'fine' not in seen else ''),
                KEY if note or 'fine' not in seen else 0.9)
    if kind == 'clash':
        return f"Node {b} is on the {SIDE[side[b]]}, and so is {a}. But there's a line between them. The answer is false.", note, END
    return "Every part has been checked, and no line has both ends on the same side. The answer is true.", note or "The colours show the two sides.", END


def build(graph, spots, subtitle, notes=None, height=290):
    n = len(graph)
    sc = Scene('#785 Is Graph Bipartite: left or right?', subtitle, height=310 + height, side_width=230)
    notes, seen = notes or {}, set()
    f = lambda x: f'n{x}'
    lines = [(f(a), f(b)) for a in range(n) for b in graph[a] if a < b]
    legend = [(ACTIVE, 'node from the queue'), (style('region1')[1], 'left'), (style('region3')[1], 'right')]
    paint = {1: 'region1', -1: 'region3', 0: 'plain'}
    for e in trace(graph):
        kind, a, b, side = e['kind'], e.get('node'), e.get('nb'), e['side']
        note = notes.get(kind) or notes.get((kind, a)) or notes.get((kind, a, b), '')
        hot = {}
        if b is not None:
            hot[(f(a), f(b))] = 'bad' if kind == 'clash' else 'active'
        rings = [(f(a), ACTIVE)] if a is not None else []
        if kind == 'clash':
            rings = [(f(a), REJECT), (f(b), REJECT)]
        rows = [(f'node {x}', SIDE.get(side[x], '-'), paint[side[x]] if side[x] else None) for x in range(n)]
        cap, sub, hold = words(e, graph, note, seen)
        seen.add(kind)
        sc.frame([GraphView({f(x): p for x, p in enumerate(spots)}, lines, styles={f(x): paint[side[x]] for x in range(n)}, edge_styles=hot,
                            text={f(x): x for x in range(n)}, rings=rings, height=height - 100),
                  QueueView([(str(x), paint[side[x]]) for x in e['queue']], 'Queue')],
                 cap, sub, hold, legend=legend, side=MapView(rows, 'Sides', headers=('node', 'side')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for graph, want in SAMPLES:                                  # the first attempts pass LeetCode's examples
        assert by_trying(graph) == only_from_zero(graph) == no_triangle(graph) == by_number(graph) == want
    assert by_trying(HARD_RING) is False and only_from_zero(HARD_RING) is True and no_triangle(HARD_RING) is True
    assert by_trying(HARD_ORDER) is True and by_number(HARD_ORDER) is False
    return [
        (build(HARD_RING, SPOT_RING, 'Hard example: a pair, and a separate ring of five nodes. Answer: false.', NOTES_RING, 350),
         "Two first attempts pass both of LeetCode's examples and say true here: a search that only starts at node 0, and a check for triangles. "
         "The trouble is in a separate part, and it's a ring of five. The answer is false."),
        (build(HARD_ORDER, SPOT_ORDER, 'Hard example: a ring of six nodes with mixed-up numbers. Answer: true.', NOTES_ORDER, 320),
         "Go through the nodes by number, put each one that has no side yet on the left, and its neighbours on the right. That passes both of LeetCode's "
         "examples. Here, node 1 gets its side too early, and you'd say false. The answer is true."),
    ]


def main():
    args = cli()
    sc = build(MAIN, SPOT_MAIN, 'LeetCode example 2: graph = [[1,3],[0,2],[1,3],[0,2]]')
    finish(sc, 785, "Watch how only node 0 gets to choose its side. All the others are forced by a line, so there's nothing to try out.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
