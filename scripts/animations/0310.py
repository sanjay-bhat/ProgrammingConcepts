#!/usr/bin/env python3
"""#310 Minimum Height Trees: peel off the leaves, round by round, until one or two nodes are left.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLES = [(4, [[1, 0], [1, 2], [1, 3]]), (6, [[3, 0], [3, 1], [3, 2], [3, 4], [5, 4]])]
MAIN = SAMPLES[1]
MAIN_POS = {0: (0.05, 0.05), 1: (0.0, 0.5), 2: (0.05, 0.95), 3: (0.38, 0.5), 4: (0.7, 0.5), 5: (1.0, 0.5)}

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (kind, round) or by 'start' / 'done' and hold the frame.
# 1) Peeling until at most two LEAVES are left, not two nodes.
HARD_LEAVES = (10, [[4, 0], [4, 7], [7, 2], [2, 9], [9, 5], [5, 1], [1, 8], [7, 3], [9, 6]])
POS_LEAVES = {0: (0.0, 0.5), 4: (0.14, 0.85), 7: (0.28, 0.5), 2: (0.43, 0.85), 9: (0.57, 0.5), 5: (0.71, 0.85), 1: (0.86, 0.5), 8: (1.0, 0.85),
              3: (0.36, 0.05), 6: (0.65, 0.05)}
NOTES_LEAVES = {
    ('round', 2): "Only two leaves now, 4 and 1. Stop here because it's two, and you'd return them. But 6 nodes are left, and these two are the outermost.",
    'done': "Now it really is two nodes. Stopping at two leaves would have returned [1, 4]. Their height is 6. From 2 or 9 it's 4.",
}
# 2) One search from node 0, then the middle of the longest path it finds.
HARD_SEARCH = (9, [[3, 0], [0, 5], [5, 7], [7, 2], [2, 8], [3, 1], [0, 4], [7, 6]])
POS_SEARCH = {1: (0.0, 0.5), 3: (0.17, 0.85), 0: (0.33, 0.5), 5: (0.5, 0.85), 7: (0.67, 0.5), 2: (0.83, 0.85), 8: (1.0, 0.5),
              4: (0.42, 0.05), 6: (0.76, 0.05)}
NOTES_SEARCH = {
    'start': "The longest path from node 0 goes 0, 5, 7, 2, 8, and its middle is 7. But 0 isn't at the end of this tree. There's more on its other side.",
    'done': "It's the middle of 1, 3, 0, 5, 7, 2, 8, the longest path in the whole tree. A single search from node 0 would have answered 7.",
}


def neighbours(n, edges):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    return adj


def distances(adj, s):
    d, q = {s: 0}, deque([s])
    while q:
        x = q.popleft()
        for y in adj[x]:
            if y not in d:
                d[y] = d[x] + 1
                q.append(y)
    return d


def heights(n, edges):
    """The slow, certain answer: how far is the farthest node from each root?"""
    adj = neighbours(n, edges)
    return [max(distances(adj, s).values()) for s in range(n)]


def best_roots(n, edges):
    h = heights(n, edges)
    return [v for v in range(n) if h[v] == min(h)]


def two_leaves(n, edges):
    """First attempt 1: peel until there are at most two leaves."""
    adj = [set(a) for a in neighbours(n, edges)]
    leaves = [v for v in range(n) if len(adj[v]) == 1]
    while len(leaves) > 2:
        new = []
        for leaf in leaves:
            for v in adj[leaf]:
                adj[v].remove(leaf)
                if len(adj[v]) == 1:
                    new.append(v)
        leaves = new
    return sorted(leaves)


def one_search(n, edges):
    """First attempt 2: the middle of the longest path that starts at node 0."""
    adj = neighbours(n, edges)
    d = distances(adj, 0)
    path = [max(d, key=d.get)]
    while path[-1] != 0:
        path.append(next(v for v in adj[path[-1]] if d[v] == d[path[-1]] - 1))
    return sorted({path[(len(path) - 1) // 2], path[len(path) // 2]})


def trace(n, edges):
    events = []
    st = {'gone': [], 'round': 0}

    def rec(kind, adj, leaves, remaining, **kw):
        events.append(dict(kind=kind, count=[len(a) for a in adj], queue=list(leaves), left=remaining,
                           gone=list(st['gone']), round=st['round'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findMinHeightTrees(self, n, edges):
            if n == 1:
                return [0]
            adj = [set() for _ in range(n)]
            for u, v in edges:
                adj[u].add(v)
                adj[v].add(u)
            rec('start', adj, [], n)

            leaves = deque(i for i in range(n) if len(adj[i]) == 1)
            rec('seed', adj, leaves, n)
            remaining = n
            while remaining > 2:
                size = len(leaves)
                remaining -= size
                st['round'] += 1
                rec('round', adj, leaves, remaining, size=size)
                for _ in range(size):
                    leaf = leaves.popleft()
                    st['gone'].append(leaf)
                    for nei in adj[leaf]:
                        adj[nei].remove(leaf)
                        if len(adj[nei]) == 1:
                            leaves.append(nei)
                        rec('cut', adj, leaves, remaining, leaf=leaf, nei=nei)
            try:                                               # so the last step is tied to the return line
                return list(leaves)
            finally:
                rec('done', adj, leaves, remaining)

    assert sorted(Solution().findMinHeightTrees(n, edges)) == best_roots(n, edges)
    return events


def names(vs):
    vs = [str(v) for v in vs]
    return vs[0] if len(vs) == 1 else ', '.join(vs[:-1]) + ' and ' + vs[-1]


def words(e, notes, n, height):
    k, own, notes = e['kind'], notes is None, notes or {}
    note = notes.get((k, e['round'])) or notes.get(k)
    if k == 'start':
        return ("Which node should be the root, so that the tree reaches down as little as possible?",
                note or "The number under each node says how many neighbours it has.", KEY if note else 2.2)
    if k == 'seed':
        return (f"Nodes {names(e['queue'])} have only one neighbour each. They're the leaves, and they go into the queue.",
                "A leaf is never the best root here: its neighbour is closer to everything else." if own else '', KEY if own else STEP)
    if k == 'round':
        q = e['queue'][:e['size']]
        what = f"take away {names(q)}, all at once"
        return (f"Round {e['round']}: {what}. That leaves {e['left']} nodes." if e['left'] != 1 else f"Round {e['round']}: {what}. That leaves 1 node.",
                note or ("Every way down gets one step shorter, for each node that stays. So the best one is still the best." if own else ''),
                KEY if note or own else STEP)
    if k == 'cut':
        c = e['count'][e['nei']]
        many = 'neighbour' if c == 1 else 'neighbours'
        if c == 1:
            return (f"Leaf {e['leaf']} goes. Node {e['nei']} has 1 neighbour left, so it's a leaf now and goes into the queue.",
                    '' if e['left'] <= 2 else "It has to wait for the next round.", STEP)
        return (f"Leaf {e['leaf']} goes. Node {e['nei']} still has {c} {many}." if c else
                f"Leaf {e['leaf']} goes. Node {e['nei']} has none left, but it's in the queue already.", '', 1.0)
    vs = sorted(e['queue'])
    tail = "is the best root" if len(vs) == 1 else "are the best roots"
    return (f"{'One node is' if len(vs) == 1 else 'Two nodes are'} left, so stop. {names(vs)} {tail}. The height is {height}.",
            note or "Every node was taken away at most once, so the whole thing takes about n steps.", END)


def build(n, edges, pos, subtitle, notes=None):
    sc = Scene('#310 Minimum Height Trees: peel from the outside', subtitle)
    legend = [(ACTIVE, 'leaves of this round'), (style('window')[1], 'waiting for the next round'), (style('good')[1], 'best root')]
    for e in trace(n, edges):
        k = e['kind']
        styles = {v: 'muted' for v in e['gone']}
        waiting = e['queue']
        if k in ('seed', 'round'):
            styles.update({v: 'active' for v in waiting})
            tiles = [(str(v), 'active') for v in waiting]
        elif k == 'cut':
            old = [v for v in now if v not in e['gone']]
            styles.update({v: 'active' if v in old else 'window' for v in waiting})
            tiles = [(str(v), styles[v]) for v in waiting]
        else:
            styles.update({v: 'good' for v in waiting})
            tiles = [(str(v), 'good') for v in waiting]
        if k == 'round':
            now = e['queue'][:e['size']]
        gone = set(e['gone'])
        es = {(u, v): 'muted' for u, v in edges if u in gone or v in gone}
        if k == 'cut':
            es.update({(u, v): 'active' for u, v in edges if {u, v} == {e['leaf'], e['nei']}})
        labels = {v: str(e['count'][v]) for v in range(n) if v not in gone}
        cap, sub, hold = words(e, notes, n, min(heights(n, edges)))
        graph = GraphView(pos, [tuple(x) for x in edges], styles=styles, edge_styles=es, labels=labels, height=280)
        sc.frame([graph, QueueView(tiles, title='leaves')], cap, sub, hold,
                 counters={'round': e['round'], 'nodes left': e['left']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for g in SAMPLES:                                          # both first attempts pass LeetCode's examples
        assert two_leaves(*g) == one_search(*g) == best_roots(*g)
    h = heights(*HARD_LEAVES)
    assert best_roots(*HARD_LEAVES) == [2, 9] and two_leaves(*HARD_LEAVES) == [1, 4] and (h[1], h[4], h[2], h[9]) == (6, 6, 4, 4)
    assert best_roots(*HARD_SEARCH) == [5] and one_search(*HARD_SEARCH) == [7]
    return [
        (build(*HARD_LEAVES, POS_LEAVES, 'Hard example: a long tree with short side branches. Best roots: 2 and 9.', NOTES_LEAVES),
         "Stopping when only two leaves are left passes both of LeetCode's examples. Here it happens after one round, with 6 nodes still "
         "there, and it returns 1 and 4. The answer is 2 and 9. Count the nodes, not the leaves."),
        (build(*HARD_SEARCH, POS_SEARCH, 'Hard example: node 0 is somewhere inside the tree. Best root: 5.', NOTES_SEARCH),
         "The middle of the longest path is the right idea, but one search from node 0 finds only the longest path that starts there. "
         "LeetCode's examples pass. Here it answers 7, and the answer is 5. You'd need a second search, from the far end."),
    ]


def main():
    args = cli()
    n, edges = MAIN
    sc = build(n, edges, MAIN_POS, f'n = {n}, edges = {str(edges).replace(" ", "")}. Number under a node: how many neighbours are left.')
    finish(sc, 310, "Watch the numbers under the nodes: when one drops to 1, that node has become a leaf and joins the queue. Two nodes are left, so both are answers.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
