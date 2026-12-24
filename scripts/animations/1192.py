#!/usr/bin/env python3
"""#1192 Critical Connections in a Network: number the servers as you walk, and see how far back each branch gets.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import defaultdict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (4, [[0, 1], [1, 2], [2, 0], [1, 3]])                    # LeetCode example 1
AT = {0: (0.02, 0.0), 1: (0.45, 0.5), 2: (0.02, 1.0), 3: (0.98, 0.5)}
SAMPLES = [MAIN, (2, [[0, 1]])]

# Hard examples (interactive page only). The first attempts pass both of LeetCode's examples.
# Notes are keyed by the kind of step, or by (kind, server), and hold the frame.
# 1) Only a server with a single connection can be cut off.
HARD_TWO = (6, [[0, 4], [4, 2], [2, 0], [2, 5], [5, 1], [1, 3], [3, 5]])
AT_TWO = {0: (0.02, 0.0), 4: (0.02, 1.0), 2: (0.33, 0.5), 5: (0.67, 0.5), 1: (0.98, 0.0), 3: (0.98, 1.0)}
NOTES_TWO = {
    'start': "Every server has at least two connections here. Does that make the network safe?",
    ('ring', 3): "This ring only gets back to server 5. It doesn't reach the other side.",
    ('bridge', 5): "2 and 5 have three connections each. And still, three servers are cut off if this one breaks.",
    'done': "Look for servers with a single connection, and you'd find nothing here.",
}
# 2) Comparing with low[u] instead of disc[u].
HARD_EIGHT = (5, [[0, 3], [3, 4], [4, 0], [3, 1], [1, 2], [2, 3]])
AT_EIGHT = {0: (0.02, 0.0), 4: (0.02, 1.0), 3: (0.5, 0.5), 1: (0.98, 0.0), 2: (0.98, 1.0)}
NOTES_EIGHT = {
    'start': "Two rings that share server 3. In a ring, there's always a second way round.",
    ('up', 4): "3 owes its low of 0 to the first ring. The second ring doesn't know anything about that.",
    ('safe', 1): "Compare with the low of 3, which is 0, and you'd report this one by mistake. 1 only has to get back to 3 itself.",
    'done': "Compare low with low, and you'd return [3,1], although 1 can still go through 2.",
}


def by_cutting(n, connections):
    """The slow, certain answer: cut each connection once, and see whether everything can still be reached."""
    found = []
    for cut in connections:
        near = defaultdict(list)
        for c in connections:
            if c is not cut:
                near[c[0]].append(c[1])
                near[c[1]].append(c[0])
        seen, todo = {0}, [0]
        while todo:
            for v in near[todo.pop()]:
                if v not in seen:
                    seen.add(v)
                    todo.append(v)
        if len(seen) < n:
            found.append(cut)
    return tidy(found)


def tidy(edges):
    return sorted(sorted(e) for e in edges)


def lonely(n, connections):
    """First attempt: a connection is critical if one of its ends has no other connection."""
    ends = [v for c in connections for v in c]
    return tidy([c for c in connections if 1 in (ends.count(c[0]), ends.count(c[1]))])


def low_with_low(n, connections):
    """First attempt: the right walk, but low[v] > low[u] in the comparison."""
    adj, disc, low, found = defaultdict(list), {}, {}, []
    for u, v in connections:
        adj[u].append(v)
        adj[v].append(u)

    def dfs(u, parent):
        disc[u] = low[u] = len(disc)
        for v in adj[u]:
            if v not in disc:
                dfs(v, u)
                low[u] = min(low[u], low[v])
                if low[v] > low[u]:
                    found.append([u, v])
            elif v != parent:
                low[u] = min(low[u], disc[v])
    dfs(0, -1)
    return tidy(found)


def trace(n, connections):
    events = []
    want = by_cutting(n, connections)
    path = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, path=tuple(path), disc=list(disc), low=list(low), bridges=[tuple(b) for b in bridges], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def criticalConnections(self, n, connections):
            nonlocal disc, low, bridges
            adj = defaultdict(list)
            for u, v in connections:
                adj[u].append(v)
                adj[v].append(u)

            disc = [-1] * n
            low = [0] * n
            bridges = []
            timer = [0]
            rec('start')

            def dfs(u, parent):
                path.append(u)                                  # display only
                disc[u] = low[u] = timer[0]
                rec('enter', u=u, parent=parent)
                timer[0] += 1
                for v in adj[u]:
                    if disc[v] == -1:
                        dfs(v, u)
                        path.pop()                              # display only
                        was = low[u]                            # display only
                        low[u] = min(low[u], low[v])
                        rec('up', u=u, v=v, was=was)
                        if low[v] > disc[u]:
                            bridges.append([u, v])
                            rec('bridge', u=u, v=v)
                        else:                                   # display only
                            rec('safe', u=u, v=v)
                    elif v != parent:
                        was = low[u]                            # display only
                        low[u] = min(low[u], disc[v])
                        rec('ring' if disc[v] < disc[u] else 'known', u=u, v=v, was=was)

            for i in range(n):
                if disc[i] == -1:
                    dfs(i, -1)
            path.clear()                                        # display only
            rec('done')
            return bridges

    disc, low, bridges = [], [], []
    assert tidy(Solution().criticalConnections(n, connections)) == want
    return events


def words(e, first):
    kind, disc, low = e['kind'], e['disc'], e['low']
    u, v = e.get('u'), e.get('v')
    if kind == 'start':
        return "Which connection could cut off some servers if it broke?", "We walk through the network once, and give each server a number when we get there.", KEY
    if kind == 'enter':
        if e['parent'] == -1:
            return f"Start at server {u}. It gets the number 0.", "Its low is 0 as well: the smallest number that we can get back to from here.", KEY
        return f"Go on to server {u}. It gets the number {disc[u]}, and its low is {disc[u]} for now.", f"We came from {e['parent']}, so that connection doesn't count as a way back." if first else '', 1.7
    if kind == 'ring':
        return (f"Server {u} also has a connection to {v}, and we've been there: number {disc[v]}. That's a ring.",
                f"So {u} has a second way back, and its low goes from {e['was']} down to {low[u]}." if low[u] < e['was'] else f"The low of {u} is {low[u]} already.", KEY)
    if kind == 'known':
        return f"Server {u} also has a connection to {v}, but {v} is finished. That's the same ring, seen from the other end.", '', 1.7
    if kind == 'up':
        if low[u] < e['was']:
            return f"Back at {u}. From {v}, you can get back to number {low[v]}. So you can from {u} as well: its low is now {low[u]}.", '', STEP
        return f"Back at {u}. From {v}, you get back to number {low[v]}{' at best' if low[v] > low[u] else ''}. The low of {u} stays {low[u]}.", '', STEP
    if kind == 'bridge':
        return (f"The low of {v} is {low[v]}, and {u} has the number {disc[u]}. Larger, so there's no way back to {u}.", f"Nothing else connects {v} to the rest. {u} to {v} is critical.", KEY)
    if kind == 'safe':
        return (f"The low of {v} is {low[v]}, and {u} has the number {disc[u]}. Not larger, so {v} gets back to {u} without this connection.", f"{u} to {v} isn't critical.", KEY if first else STEP)
    k = len(e['bridges'])
    if not k:
        return "Everything is visited, and there's no critical connection. The answer is an empty list.", '', END
    return f"Everything is visited. There {'is 1 critical connection' if k == 1 else f'are {k} critical connections'}: {', '.join(f'[{a},{b}]' for a, b in e['bridges'])}.", '', END


def build(run, at, subtitle, notes=None):
    n, connections = run
    sc = Scene('#1192 Critical Connections in a Network', subtitle, side_width=210)
    legend = [(style('active')[1], 'we are here'), (style('window')[1], 'the path to it'), (style('good')[1], 'safe'), (style('bad')[1], 'critical')]
    edge_looks, met = {}, set()
    for e in trace(n, connections):
        kind, path = e['kind'], e['path']
        u, v = e.get('u'), e.get('v')
        if kind in ('ring', 'safe', 'bridge'):
            edge_looks[(u, v)] = edge_looks[(v, u)] = 'bad' if kind == 'bridge' else 'good'
        looks = {x: 'muted' for x in range(n) if e['disc'][x] >= 0}
        looks |= {x: 'window' for x in path}
        if path:
            looks[path[-1]] = 'active'
        edges = dict(edge_looks)
        for a, b in zip(path, path[1:]):
            edges.setdefault((a, b), 'window')
            edges.setdefault((b, a), 'window')
        if kind == 'up':
            edges[(u, v)] = edges[(v, u)] = 'active'
        rows = [[e[key][x] if e['disc'][x] >= 0 else '' for x in range(n)] for key in ('disc', 'low')]
        cells = {(r, path[-1]): 'active' for r in (0, 1)} if path else {}
        if kind in ('bridge', 'safe'):
            cells = {(1, v): 'bad' if kind == 'bridge' else 'good', (0, u): 'active'}       # the two numbers we compare
        elif kind in ('ring', 'known'):
            cells = {(0, v): 'window', (1, u): 'active'}
        elif kind == 'up':
            cells = {(1, v): 'window', (1, u): 'active'}
        cap, sub, hold = words(e, kind not in met and not (kind == 'enter' and u == 0))
        if not (kind == 'enter' and u == 0):
            met.add(kind)
        note = (notes or {}).get((kind, v if v is not None and kind != 'ring' else u)) or (notes or {}).get(kind)
        if note:
            sub, hold = note, max(hold, KEY)
        sc.frame([GraphView(at, [tuple(c) for c in connections], styles=looks, edge_styles=edges, height=205),
                  DPTableView(rows, row_labels=['number', 'low'], col_labels=[str(x) for x in range(n)], styles=cells, max_cell=40)], cap, sub, hold, legend=legend,
                 side=StackView([(f'dfs({x})', 'active' if x == path[-1] else 'window') for x in path], 'Call stack', 'newest on top'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for x in SAMPLES:                                           # the first attempts pass LeetCode's examples
        assert by_cutting(*x) == lonely(*x) == low_with_low(*x)
    assert by_cutting(*HARD_TWO) == [[2, 5]] and lonely(*HARD_TWO) == []
    assert by_cutting(*HARD_EIGHT) == [] and low_with_low(*HARD_EIGHT) == [[1, 3]]
    return [
        (build(HARD_TWO, AT_TWO, 'Hard example: two rings, joined by one connection. Answer: [[2,5]].', NOTES_TWO),
         "A connection is critical if one of its servers has no other connection. That passes both of LeetCode's examples. Here, every server has at least two, "
         "so you'd return an empty list. But if the connection from 2 to 5 breaks, the network falls into two halves."),
        (build(HARD_EIGHT, AT_EIGHT, 'Hard example: two rings that share a server. Answer: [].', NOTES_EIGHT),
         "The right walk, but you compare the two low values: low[v] > low[u]. That passes both examples too. Here, the first ring has pulled the low of server 3 down to 0, "
         "and server 1 only gets back to server 3, number 1. So you'd report [3,1], although you can still reach 1 through 2. The right answer is an empty list."),
    ]


def main():
    args = cli()
    sc = build(MAIN, AT, 'LeetCode example 1: n = 4, connections = [[0,1],[1,2],[2,0],[1,3]]')
    finish(sc, 1192, "The table has the number and the low of each server. Watch the moment when 3 can't get back to anything.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
