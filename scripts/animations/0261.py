#!/usr/bin/env python3
"""#261 Graph Valid Tree: the right number of edges, and no edge that closes a loop.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (5, [[0, 1], [0, 2], [0, 3], [1, 4]])                    # LeetCode example 1
MAIN_POS = {0: (0.5, 0.08), 1: (0.1, 0.5), 2: (0.5, 0.55), 3: (0.9, 0.5), 4: (0.1, 0.95)}
SAMPLES = [(MAIN, True), ((5, [[0, 1], [1, 2], [2, 3], [1, 3], [1, 4]]), False)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, edge) or 'count' / 'done' and hold the frame.
# 1) "Both ends have been seen before, so this edge closes a loop."
HARD_SEEN = (6, [[0, 1], [2, 3], [0, 2], [4, 5], [0, 4]])
SEEN_POS = {1: (0.1, 0.05), 0: (0.1, 0.5), 2: (0.5, 0.95), 3: (0.95, 0.95), 4: (0.6, 0.35), 5: (0.95, 0.05)}
NOTES_SEEN = {
    ('find', (0, 2)): "We've seen the 0 and the 2 before. But they're in different groups, so this edge joins them and closes nothing.",
    ('find', (0, 4)): "Both ends are old acquaintances again, and again they come from different groups.",
    'done': "Call it a loop whenever both ends have been seen, and you'd say false at the third edge.",
}
# 2) "n - 1 edges, so it's a tree."
HARD_COUNT = (7, [[0, 1], [2, 3], [0, 2], [4, 5], [5, 6], [1, 3]])
COUNT_POS = {0: (0.08, 0.05), 1: (0.62, 0.05), 2: (0.08, 0.5), 3: (0.62, 0.5), 4: (0.08, 0.95), 5: (0.5, 0.95), 6: (0.92, 0.95)}
NOTES_COUNT = {
    'count': "The number is right. That alone doesn't tell us where the edges are.",
    ('join', (5, 6)): "Two groups are left, and one edge. If it connects them, we have a tree.",
    ('find', (1, 3)): "It doesn't. 1 already reaches 3 through 0 and 2, so this edge closes a loop, and the two groups stay apart.",
    'done': "Only count the edges, and you'd say true: 7 nodes and 6 edges. But 4, 5 and 6 aren't connected to the rest.",
}


def is_tree(n, edges):
    """The slow, certain answer: right number of edges, and node 0 reaches everybody."""
    reached = {0}
    for _ in range(n):
        for a, b in edges:
            if a in reached or b in reached:
                reached |= {a, b}
    return len(edges) == n - 1 and len(reached) == n


def both_seen(n, edges):
    """First attempt 1: an edge between two nodes we've already seen closes a loop."""
    seen = set()
    for a, b in edges:
        if a in seen and b in seen:
            return False
        seen |= {a, b}
    return len(edges) == n - 1


def count_only(n, edges):
    """First attempt 2: a tree has n - 1 edges, so count them."""
    return len(edges) == n - 1


def trace(n, edges):
    events, walk = [], []
    st = {'edge': None, 'added': []}

    def rec(kind, parent, **kw):
        events.append(dict(kind=kind, parent=list(parent), edge=st['edge'], added=list(st['added']), **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def validTree(self, n: int, edges: list[list[int]]) -> bool:
            if len(edges) != n - 1:
                return False
            rec('count', range(n))
            parent = list(range(n))
            rec('start', parent)

            def find(x: int) -> int:
                walk.append(x)
                while parent[x] != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                    walk.append(x)
                return x

            for a, b in edges:
                st['edge'] = (a, b)
                before = list(parent)                          # display only
                walk.clear()
                ra, rb = find(a), find(b)
                rec('find', parent, ra=ra, rb=rb, moved=[v for v in range(n) if parent[v] != before[v]])
                if ra == rb:
                    try:                                       # so the step is tied to the return line
                        return False
                    finally:
                        rec('done', parent, answer=False)
                parent[ra] = rb
                st['added'].append((a, b))
                rec('join', parent, ra=ra, rb=rb)
            st['edge'] = None
            try:                                               # so the step is tied to the return line
                return True
            finally:
                rec('done', parent, answer=True)

    assert Solution().validTree(n, edges) == is_tree(n, edges)
    return events


def root(parent, x):
    while parent[x] != x:
        x = parent[x]
    return x


class Panel(View):
    """A titled panel around another view (the input graph in the side area)."""

    def __init__(self, title, inner, note=''):
        self.title, self.inner, self.note = title, inner, note

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        p.box(box, PANEL, PANEL_BORDER, 2, 12)
        p.text((x0 + 16, y0 + 14), self.title, 'bold', 18)
        if self.note:
            p.text((x0 + 16, y0 + 40), self.note, 'sans', 13, MUTED)
        self.inner.draw(p, (x0 + 24, y0 + 70, x1 - 24, y1 - 30))
        self.used = y1 - y0


def words(e, n, edges, groups, notes, seen):
    k, own = e['kind'], notes is None
    note = (notes or {}).get(k if k in ('count', 'done') else (k, e['edge']))
    hold = KEY if note else STEP
    if k == 'count':
        return (f"{n} nodes and {n - 1} edges. That's exactly one edge fewer than nodes, so it could be a tree.",
                note or "With more edges there must be a loop. With fewer, somebody is left out.", KEY)
    if k == 'start':
        return ("At first, every node is a group of its own, and its own root.",
                "Now add the edges one by one. Every edge has to join two different groups.", STEP)
    if k == 'find':
        a, b = e['edge']
        cap = f"Edge {a} to {b}. The root of {a} is {e['ra']}, and the root of {b} is {e['rb']}."
        if e['ra'] == e['rb']:
            return cap + " The same!", note or f"{a} and {b} were connected already, so this edge closes a loop.", KEY
        first = own and 'find' not in seen
        seen.add('find')
        moved = ''
        if e['moved']:
            v = e['moved'][0]
            moved = f"On the way, {v} was pointed straight at {e['parent'][v]}, so the next walk is shorter."
        return cap, note or ("Different roots mean that nothing connects them yet. So this edge can't close a loop." if first else moved), KEY if note or first else STEP
    if k == 'join':
        return (f"Point root {e['ra']} at root {e['rb']}. {'Now there is 1 group' if groups == 1 else f'Now there are {groups} groups'}.",
                note or '', hold if note else 1.4)
    if e['answer']:
        return (f"All {n - 1} edges joined two groups, so there's 1 group and no loop. The answer is true.",
                note or f"Each edge makes one group fewer: {n} groups minus {n - 1} edges is 1.", END)
    return "One edge closed a loop, so the answer is false.", note or '', END


def build(n, edges, pos, subtitle, notes=None):
    sc = Scene('#261 Graph Valid Tree: every edge must join two groups', subtitle, side_width=310)
    legend = [(ACTIVE, 'edge being checked'), (style('good')[1], 'edge added'), (CURSOR, 'root of a group')]
    seen, V = set(), range(n)
    for e in trace(n, edges):
        k, parent = e['kind'], e['parent']
        roots = sorted({root(parent, v) for v in V})
        colour = {v: f'region{root(parent, v)}' for v in V}
        depth = {}
        for v in V:
            d, x = 0, v
            while parent[x] != x:
                x, d = parent[x], d + 1
            depth[v] = d
        # every root gets a strip of its own, wide enough for its widest level
        fpos, x0 = {}, 0
        widths = {r: max(sum(root(parent, v) == r and depth[v] == d for v in V) for d in range(n)) for r in roots}
        total = sum(widths.values())
        for r in roots:
            for d in range(n):
                level = [v for v in V if root(parent, v) == r and depth[v] == d]
                for i, v in enumerate(level):
                    fpos[('f', v)] = ((x0 + widths[r] * (i + 0.5) / len(level)) / total, d / max(2, max(depth.values())))
            x0 += widths[r]
        fedges = [(('f', v), ('f', parent[v])) for v in V if parent[v] != v]
        fst = {}
        if k == 'join':
            fst[(('f', e['ra']), ('f', e['rb']))] = 'active'
        if k == 'find':
            for v in e['moved']:
                fst[(('f', v), ('f', parent[v]))] = 'active'
        forest = GraphView(fpos, fedges, directed=True, styles={('f', v): colour[v] for v in V}, edge_styles=fst,
                           rings=[(('f', r), CURSOR) for r in roots], names={('f', v): v for v in V}, height=265)
        arr = ArrayView([parent[v] for v in V], title='parent', styles={v: colour[v] for v in V},
                        subs={v: f'of {v}' for v in V}, cell=52, indices=False)
        es = {ed: 'good' for ed in e['added']}
        if e['edge'] and k != 'done':
            es[e['edge']] = 'active'
        if e['edge'] and k == 'find' and e['ra'] == e['rb'] or k == 'done' and not e['answer']:
            es[e['edge']] = 'bad'
        graph = GraphView(pos, [tuple(ed) for ed in edges], styles=colour, edge_styles=es)
        cap, sub, hold = words(e, n, edges, len(roots), notes, seen)
        sc.frame([forest, arr], cap, sub, hold, side=Panel('The graph', graph, 'same colour = same group'),
                 counters={'groups': len(roots)}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for (n, edges), want in SAMPLES:                           # both first attempts pass both samples
        assert is_tree(n, edges) == both_seen(n, edges) == count_only(n, edges) == want
    assert is_tree(*HARD_SEEN) is True and both_seen(*HARD_SEEN) is False
    assert is_tree(*HARD_COUNT) is False and count_only(*HARD_COUNT) is True
    return [
        (build(*HARD_SEEN, SEEN_POS, 'Hard example: three separate pairs that are joined later. Answer true.', NOTES_SEEN),
         "Three pairs form first, and later edges join them. Saying 'loop' whenever both ends have been seen before passes both "
         "samples, but here it answers false. The graph is a tree, so the answer is true."),
        (build(*HARD_COUNT, COUNT_POS, 'Hard example: 7 nodes, 6 edges, and still not a tree. Answer false.', NOTES_COUNT),
         "The number of edges is exactly right, but one of them closes a loop and three nodes are left out. Only counting the edges "
         "passes both samples, but here it answers true. The answer is false."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, MAIN_POS, 'n = 5, edges = [[0,1],[0,2],[0,3],[1,4]]. Left: who points at whom. Right: the graph.')
    finish(sc, 261, "Watch the number of groups: it starts at 5, and every edge has to bring it down by one. If an edge ever fails to do that, it has closed a loop.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
