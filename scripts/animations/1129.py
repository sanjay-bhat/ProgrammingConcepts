#!/usr/bin/env python3
"""#1129 Shortest Path with Alternating Colors: a node counts twice, once for each color you can arrive by.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. In both of LeetCode's examples, every node can only be reached
by one color, so they don't show the idea. The main input is a small one that does.
"""
import os
import sys
from collections import defaultdict, deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = (4, [[0, 1], [0, 2], [1, 3]], [[2, 1]])
SAMPLES = [(3, [[0, 1], [1, 2]], [], [0, 1, -1]), (3, [[0, 1]], [[2, 1]], [0, 1, -1])]
SPOT_MAIN = {0: (0.04, 0.08), 1: (0.6, 0.08), 2: (0.3, 0.92), 3: (0.96, 0.08)}

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (kind, node, color) or by 'start' / 'done', and hold the frame.
# 1) "A shortest path never passes the same node twice."
HARD_LOOP = (5, [[0, 1], [2, 3], [1, 4]], [[1, 2], [3, 1]])
SPOT_LOOP = {0: (0.04, 0.12), 1: (0.5, 0.12), 4: (0.96, 0.12), 2: (0.28, 0.92), 3: (0.72, 0.92)}
NOTES_LOOP = {
    'start': "Node 4 is right behind node 1. But the way there is red, then red again.",
    ('again', 1, 1): "We've walked in a circle, and it was worth it. We left node 1 with one color and came back with the other.",
    'done': "The shortest path to node 4 passes node 1 twice. If you forbid that, there'd be no path at all.",
}
# 2) Starting with one color only.
HARD_START = (4, [[0, 1], [2, 3]], [[0, 2], [1, 2]])
SPOT_START = {0: (0.04, 0.5), 1: (0.34, 0.08), 2: (0.64, 0.5), 3: (0.96, 0.5)}
NOTES_START = {
    'start': "There's a red and a blue edge out of node 0. The first edge may have either color.",
    ('first', 2, 1): "Blue first, and it's a single step. If you only start with red, you'd need two.",
    ('seen', 2, 1): "Going by red first takes two steps to get here. But we've been here by blue already, after one.",
    'done': "Start with red only, and every node still gets a number. But nodes 2 and 3 would be one step too long.",
}


def by_layers(n, red, blue):
    """The slow, certain answer: all places where a legal walk of k steps can end, for k = 1, 2, 3, ..."""
    dist, now = [0] + [-1] * (n - 1), {(0, 0), (0, 1)}
    for k in range(1, 2 * n + 1):
        now = {(b, c) for u, last in now for c, edges in ((0, red), (1, blue)) if c != last for a, b in edges if a == u}
        for v, _ in now:
            dist[v] = k if dist[v] < 0 else dist[v]
    return dist


def no_node_twice(n, red, blue):
    """First attempt 1: try all paths, but never step on a node that's on the path already."""
    best = [-1] * n

    def walk(u, last, seen):
        if best[u] < 0 or len(seen) - 1 < best[u]:
            best[u] = len(seen) - 1
        for c, edges in ((0, red), (1, blue)):
            for a, b in edges:
                if a == u and c != last and b not in seen:
                    walk(b, c, seen | {b})

    walk(0, None, {0})
    return best


def one_search(n, red, blue, starts=(0, 1), per_node=False):
    """BFS with one of two mistakes: starting with fewer colors, or ticking off nodes instead of (node, color)."""
    dist, seen, queue = [0] + [-1] * (n - 1), {(0, c) for c in starts}, deque((0, c, 0) for c in starts)
    while queue:
        u, last, d = queue.popleft()
        for c, edges in ((0, red), (1, blue)):
            for a, b in edges:
                if a == u and c != last and (b, c) not in seen and not (per_node and dist[b] >= 0):
                    seen.add((b, c))
                    dist[b] = d + 1 if dist[b] < 0 else dist[b]
                    queue.append((b, c, d + 1))
    return dist


def trace(n, redEdges, blueEdges):
    events, steps = [], {(0, 0): 0, (0, 1): 0}

    def rec(kind, dist, queue, at=None, to=None):
        if kind in ('first', 'again'):
            steps[to] = at[2] + 1
        events.append(dict(kind=kind, dist=list(dist), queue=list(queue), at=at, to=to, steps=dict(steps)))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def shortestAlternatingPaths(self, n: int, redEdges: list[list[int]], blueEdges: list[list[int]]) -> list[int]:
            adj = defaultdict(list)
            for u, v in redEdges:
                adj[u].append((v, 0))
            for u, v in blueEdges:
                adj[u].append((v, 1))

            dist = [-1] * n
            dist[0] = 0

            visited = [[False, False] for _ in range(n)]
            queue = deque()
            for color in (0, 1):
                queue.append((0, color, 0))
                visited[0][color] = True
            rec('start', dist, queue)

            while queue:
                node, color, d = queue.popleft()
                next_color = 1 - color
                rec('take', dist, queue, (node, color, d))
                for nb, ec in adj[node]:
                    if ec != next_color or visited[nb][ec]:
                        rec('refused' if ec != next_color else 'seen', dist, queue, (node, color, d), (nb, ec))
                        continue
                    visited[nb][ec] = True
                    known = dist[nb] != -1
                    if dist[nb] == -1:
                        dist[nb] = d + 1
                        rec('first', dist, [*queue, (nb, ec, d + 1)], (node, color, d), (nb, ec))
                    queue.append((nb, ec, d + 1))
                    if known:
                        rec('again', dist, queue, (node, color, d), (nb, ec))

            try:                                                 # so the step is tied to the return line
                return dist
            finally:
                rec('done', dist, queue)

    assert Solution().shortestAlternatingPaths(n, redEdges, blueEdges) == by_layers(n, redEdges, blueEdges)
    return events


NAME = ('red', 'blue')
steps_word = lambda d: f"{d} step{'' if d == 1 else 's'}"


def words(e, out, notes, seen):
    k, at, to = e['kind'], e['at'], e['to']
    note = (notes or {}).get(k if at is None else (k, *to) if to else (k, at[0], at[1]), '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return ("Go from node 0 to every other node. After a red edge comes a blue one, and after a blue edge a red one.",
                note or "Node 0 is in the queue twice, because the first edge can have either color.", KEY if note else 3.0)
    if k == 'done':
        got = ', '.join(str(x) for x in e['dist'])
        return f"The queue is empty. The answer is {got}.", note or "Node 1 was visited twice, and node 3 needed the second visit.", END
    u, c, d = at
    if k == 'take':
        head = (f"Node 0, as if we'd come by {NAME[c]}. So the next edge has to be {NAME[1 - c]}." if d == 0 else
                f"Node {u}, reached by {NAME[c]} after {steps_word(d)}. Now it has to be {NAME[1 - c]}.")
        return head, note or ('' if out[u] else "But no edge leads out of here."), KEY if note else 1.7
    v, ec = to
    if k == 'refused':
        return f"The edge to node {v} is {NAME[ec]}, so we can't take it.", note, KEY if note else 1.5
    if k == 'seen':
        return f"The {NAME[ec]} edge to node {v}: we've arrived there by {NAME[ec]} before.", note or "The first time was at least as short, so skip it.", KEY if note else 1.8
    if k == 'first':
        return f"Take the {NAME[ec]} edge to node {v}. That's {steps_word(d + 1)}.", note or ("It's the first time we get there, so that's the shortest way." if first else ''), KEY if note else 2.4 if first else 1.6
    return (f"Take the {NAME[ec]} edge to node {v}. We've been there, but not by {NAME[ec]}.",
            note or f"The {e['dist'][v]} stays the answer for node {v}. But now, {NAME[1 - ec]} edges are open to us.", KEY)


def build(case, spots, subtitle, notes=None):
    n, red, blue = case
    sc = Scene('#1129 Shortest Path with Alternating Colors', subtitle, side_width=230)
    legend = [(ACTIVE, 'we are here'), (style('good')[1], 'new place in the queue'), (style('muted')[1], 'not allowed, or done before')]
    edges = [(a, b, 'red') for a, b in red] + [(a, b, 'blue') for a, b in blue]
    est = {(a, b): 'bad' if c == 'red' else 'region9' for a, b, c in edges}
    out, seen = {u: [e for e in edges if e[0] == u] for u in range(n)}, set()
    for e in trace(*case):
        k, at, to = e['kind'], e['at'], e['to']
        nst = {v: 'plain' if e['dist'][v] < 0 else 'good' if k == 'done' else 'window' for v in range(n)}
        rings = []
        cst = {(c, v): 'window' if (v, c) in e['steps'] else 'plain' for c in (0, 1) for v in range(n)}
        cst.update({(2, v): 'good' if e['dist'][v] >= 0 else 'plain' for v in range(n)})
        if at:
            nst[at[0]] = 'active'
            cst[(at[1], at[0])] = 'active'
        if to:
            new = k in ('first', 'again')
            rings = [(to[0], style('good')[1] if new else FAINT)]
            if new or k == 'seen':
                cst[(to[1], to[0])] = 'good' if new else 'muted'
        table = [[e['steps'].get((v, c)) for v in range(n)] for c in (0, 1)] + [e['dist']]
        cap, sub, hold = words(e, out, notes, seen)
        sc.frame([GraphView(spots, edges, directed=True, styles=nst, edge_styles=est, rings=rings, height=180),
                  DPTableView(table, row_labels=['by red', 'by blue', 'answer'], col_labels=[f'node {v}' for v in range(n)], styles=cst, max_cell=46, font=17, gap=6)],
                 cap, sub, hold, side=QueueView([f'{v} {NAME[c]}' for v, c, _ in e['queue']], 'Queue'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for *case, want in SAMPLES:                                 # the first attempts pass LeetCode's examples
        assert by_layers(*case) == no_node_twice(*case) == one_search(*case, starts=(1,)) == one_search(*case, per_node=True) == want
    assert by_layers(*MAIN) == [0, 1, 1, 3] and one_search(*MAIN, per_node=True) == [0, 1, 1, -1]
    assert by_layers(*HARD_LOOP) == [0, 1, 2, 3, 5] and no_node_twice(*HARD_LOOP) == one_search(*HARD_LOOP, per_node=True) == [0, 1, 2, 3, -1]
    assert by_layers(*HARD_START) == [0, 1, 1, 2] and one_search(*HARD_START, starts=(1,)) == [0, 1, 2, 3]
    return [
        (build(HARD_LOOP, SPOT_LOOP, 'Hard example: n = 5, redEdges = [[0,1],[2,3],[1,4]], blueEdges = [[1,2],[3,1]]. Answer: [0,1,2,3,5].', NOTES_LOOP),
         "Try all paths, but never step on the same node twice, because a detour can't be shorter. That passes both of LeetCode's examples. Here, it says -1 for "
         "node 4. The only way there goes through node 1, around a circle, and through node 1 again."),
        (build(HARD_START, SPOT_START, 'Hard example: n = 4, redEdges = [[0,1],[2,3]], blueEdges = [[0,2],[1,2]]. Answer: [0,1,1,2].', NOTES_START),
         "In both of LeetCode's examples, the only edge out of node 0 is red. Put node 0 into the queue for red only, and they pass. Here, you'd get [0,1,2,3], "
         "because the short way begins with blue."),
    ]


def main():
    args = cli()
    sc = build(MAIN, SPOT_MAIN, 'A small example: n = 4, redEdges = [[0,1],[0,2],[1,3]], blueEdges = [[2,1]]')
    finish(sc, 1129, "Watch node 1. The first visit can't go on to node 3, because both edges would be red. The second visit comes by blue, and it can.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
