#!/usr/bin/env python3
"""#684 Redundant Connection: the first edge whose two ends already share a root.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'          # the input isn't one of LeetCode's examples, or adds to one

EDGES = [[1, 2], [3, 4], [2, 3], [1, 4]]     # scenario 5: both ends of [2,3] are seen, in different groups
POS = {1: (0.1, 0.1), 2: (0.9, 0.1), 3: (0.9, 0.9), 4: (0.1, 0.9)}

# Hard examples (interactive page only). Notes are keyed by (kind, edge) or 'start' / 'done'
# and replace that frame's second caption line, or both lines if it's a pair (held as a
# KEY moment).
# 1) The loop 1-2-3 has a tail 3-4-5-6, and the edge joining them comes last. Returning the
#    last edge whose two ends both have another edge passes both LeetCode samples and gives
#    [3,4] here, which would cut the tail off. Answer: [1,3].
HARD1 = ([[5, 6], [4, 5], [1, 2], [2, 3], [1, 3], [3, 4]],
         {1: (0.1, 0.0), 2: (0.9, 0.0), 3: (0.5, 0.35), 4: (0.5, 0.65), 5: (0.15, 0.95), 6: (0.85, 0.95)})
HARD1_NOTES = {
    'start': "The loop is only part of this graph. A tail of three more nodes hangs off it.",
    ('union', (4, 5)): "The 5 and 6 group is the start of the tail. Nothing links it to the loop yet.",
    ('find', (1, 3)): "1 and 3 were already connected through 2, so this edge closes the loop.",
    'done': ("Answer: [1,3]. The last edge in the input, [3,4], isn't on the loop at all.",
             "Picking the last edge whose ends both have other edges would have removed [3,4] and cut the tail off."),
}
# 2) Two groups of four join up, so the last two nodes sit two and three steps below the
#    root. Comparing their direct parents passes both LeetCode samples and finds no extra
#    edge here. Answer: [4,8].
HARD2 = ([[1, 2], [3, 4], [1, 3], [5, 6], [7, 8], [5, 7], [1, 5], [4, 8]],
         {1: (0.28, 0.25), 2: (0.08, 0.0), 3: (0.0, 0.6), 4: (0.28, 0.95), 5: (0.72, 0.25), 6: (0.92, 0.0),
          7: (1.0, 0.6), 8: (0.72, 0.95)})
HARD2_NOTES = {
    'start': "Two groups of four will form separately, and then join. Watch how deep the pointers get.",
    ('union', (1, 3)): "4 still points at 3, not at 1. That's fine, as long as we always walk to the root.",
    ('union', (1, 5)): "One pointer moved and all four nodes came with it. 8 is now three steps from the root.",
    ('find', (4, 8)): "Their direct parents were 3 and 7, which look unrelated. Only the walk to the root shows they were connected.",
    'done': ("Answer: [4,8]. It closes the loop 4-3-1-5-7-8.",
             "Comparing direct parents would have found no extra edge at all."),
}


def trace(edges):
    events, seen = [], set()
    st = {'path': []}

    def rec(kind, parent, rank, **kw):
        events.append(dict(kind=kind, parent=list(parent), rank=list(rank), seen=set(seen), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    parent = list(range(len(edges) + 1))
    rank = [0] * (len(edges) + 1)
    rec('start', parent, rank)

    def find(x):
        st['path'].append(x)
        if parent[x] != x:
            parent[x] = find(parent[x])
        return parent[x]

    def union(x, y):
        before = list(parent)
        st['path'] = []
        px = find(x)
        path_x = st['path']; st['path'] = []
        py = find(y)
        path_y = st['path']
        rec('find', parent, rank, edge=(x, y), px=px, py=py, path_x=path_x, path_y=path_y,
            compressed=[v for v in range(1, len(parent)) if parent[v] != before[v]])
        if px == py:
            return False
        if rank[px] < rank[py]:
            px, py = py, px
        parent[py] = px
        after = list(rank)                      # the ranks once the next two lines have run
        after[px] += rank[px] == rank[py]
        rec('union', parent, after, edge=(x, y), child=py, root=px)
        if rank[px] == rank[py]:
            rank[px] += 1
        return True

    for u, v in edges:
        rec('edge', parent, rank, edge=(u, v))
        if not union(u, v):
            rec('done', parent, rank, edge=(u, v), answer=[u, v])
            return events
        seen.update((u, v))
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


def chain(path):
    return ' → '.join(map(str, path))


def words(e, groups, notes=None):
    k = e['kind']
    cap, sub, hold = _words(e)
    if notes is None:
        return cap, sub, hold
    if k == 'union':
        cap = f"Join the ROOTS: parent[{e['child']}] = {e['root']}. That leaves {groups} group{'s' if groups > 1 else ''}."
    if k in ('union', 'find') and not (k == 'find' and e['px'] == e['py']):
        sub, hold = "", STEP
    note = notes.get(k if k in ('start', 'done') else (k, e['edge']))
    if note:
        cap, sub = note if isinstance(note, tuple) else (cap, note)
        hold = END if k == 'done' else KEY
    return cap, sub, hold


def _words(e):
    k = e['kind']
    if k == 'start':
        return ("Every node starts as its own group: parent[x] = x, so each one is a root.",
                "Add the edges in order. Before each, ask: are the two ends already connected?", STEP)
    u, v = e['edge']
    if k == 'edge':
        return (f"Next edge [{u},{v}]. Find the root of each end.", "", QUICK * 1.6)
    if k == 'find':
        same = e['px'] == e['py']
        walk = f"find({u}): {chain(e['path_x'])}.   find({v}): {chain(e['path_y'])}."
        if same and e['compressed']:
            c = e['compressed'][0]
            return (f"{walk} Same root! (find also pointed {c} straight at {e['parent'][c]}.)",
                    f"{u} and {v} were already connected, so [{u},{v}] closes the loop.", KEY)
        if same:
            return (f"{walk} Same root!",
                    f"{u} and {v} were already connected, so [{u},{v}] closes the loop.", KEY)
        if u in e['seen'] and v in e['seen']:
            return (f"{walk} Different roots.",
                    f"Both {u} and {v} were seen before, but in separate groups: this edge is fine.", KEY)
        return (f"{walk} Different roots, so they aren't connected yet.", "", STEP)
    if k == 'union':
        return (f"Join the ROOTS: parent[{e['child']}] = {e['root']}. One group now.",
                "Moving the root moves its whole group along with it.", STEP)
    return (f"Answer: [{u},{v}]. It's the last edge of the loop 1-2-3-4-1 in the input.",
            "Every other loop edge had to be added first for the loop to close.", END)


def build(EDGES, POS, notes=None):
    events = trace(EDGES)
    n = len(EDGES)
    sc = Scene('#684 Redundant Connection: union-find',
               f'edges = {str(EDGES).replace(" ", "")}. Right: the input graph. Left: the parent pointers.')
    legend = [(ACTIVE, 'edge being checked'), (style('good')[1], 'edge added'), (CURSOR, 'root')]
    for e in events:
        k, parent = e['kind'], e['parent']
        roots = sorted({root(parent, v) for v in range(1, n + 1)})
        colour = {v: f'region{roots.index(root(parent, v))}' for v in range(1, n + 1)}
        # forest: roots on top, children below, grouped by root
        depth = {}
        for v in range(1, n + 1):
            d, x = 0, v
            while parent[x] != x:
                x, d = parent[x], d + 1
            depth[v] = d
        maxd = max(depth.values())
        order = sorted(range(1, n + 1), key=lambda v: (roots.index(root(parent, v)), depth[v], v))
        levels = {}
        for v in order:
            levels.setdefault(depth[v], []).append(v)
        fpos = {}
        for d, vs in levels.items():
            for i, v in enumerate(vs):
                fpos[('f', v)] = ((i + 0.5) / len(vs), d / max(2, maxd))
        fedges = [(('f', v), ('f', parent[v])) for v in range(1, n + 1) if parent[v] != v]
        fstyles = {('f', v): colour[v] for v in range(1, n + 1)}
        frings = [(('f', r), CURSOR) for r in roots]
        festyles = {}
        if k == 'union':
            festyles[(('f', e['child']), ('f', e['root']))] = 'active'
        if k == 'find':
            for v in e['compressed']:
                festyles[(('f', v), ('f', parent[v]))] = 'active'
        forest = GraphView(fpos, fedges, directed=True, styles=fstyles, edge_styles=festyles, rings=frings,
                           names={('f', v): v for v in range(1, n + 1)}, height=200)
        arr = ArrayView([parent[v] for v in range(1, n + 1)], title='parent',
                        styles={v - 1: colour[v] for v in range(1, n + 1)},
                        subs={v - 1: f'of {v}' for v in range(1, n + 1)}, cell=50, indices=False)
        rk = ArrayView([e['rank'][v] for v in range(1, n + 1)], title='rank  ',
                       styles={v - 1: ('plain' if v in roots else 'muted') for v in range(1, n + 1)},
                       subs={v - 1: f'of {v}' for v in range(1, n + 1)}, cell=50, indices=False)
        # input graph: edges added so far, the current one highlighted
        cur = tuple(e['edge']) if 'edge' in e else None
        done_idx = [i for i, ed in enumerate(EDGES) if ed[0] in e['seen'] and ed[1] in e['seen']]
        estyles = {}
        added = 0
        for ed in EDGES:
            if tuple(ed) == cur:
                break
            estyles[tuple(ed)] = 'good'
            added += 1
        if k == 'start':
            estyles = {}
        if cur:
            estyles[cur] = 'bad' if k == 'done' else 'active'
        graph = GraphView(POS, [tuple(ed) for ed in EDGES], styles=colour, edge_styles=estyles)
        cap, sub, hold = words(e, len(roots), notes)
        sc.frame([forest, arr, rk], cap, sub, hold,
                 side=Panel('Input graph', graph, 'colour = group (same root)'),
                 counters={'groups': len(roots)}, legend=legend)
    return sc


def busy_ends(edges):
    """First attempt: the last edge whose two ends both have another edge."""
    ends = [v for e in edges for v in e]
    return [e for e in edges if ends.count(e[0]) > 1 and ends.count(e[1]) > 1][-1]


def direct_parents(edges):
    """First attempt: join the roots correctly, but compare parent[u] with parent[v]."""
    parent = list(range(len(edges) + 1))
    for u, v in edges:
        if parent[u] == parent[v]:
            return [u, v]
        parent[root(parent, v)] = root(parent, u)
    return []


def prove():
    """The first attempts pass LeetCode's samples and get the hard examples wrong."""
    answer = lambda edges: trace(edges)[-1]['answer']
    for edges, ans in (([[1, 2], [1, 3], [2, 3]], [2, 3]), ([[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]], [1, 4])):
        assert answer(edges) == busy_ends(edges) == direct_parents(edges) == ans
    assert answer(HARD1[0]) == [1, 3] and busy_ends(HARD1[0]) == [3, 4]
    assert answer(HARD2[0]) == [4, 8] and direct_parents(HARD2[0]) == []


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(*HARD1, HARD1_NOTES),
             "A tail hangs off the loop, and the edge that attaches it comes last. Picking the last edge whose ends "
             "both have other edges passes both LeetCode samples, but here it says [3,4]. The answer is [1,3]."),
            (build(*HARD2, HARD2_NOTES),
             "Two groups of four join up, so the pointers run three deep. Compare direct parents instead of roots and "
             "both LeetCode samples pass, but here no extra edge is found. The answer is [4,8].")]


def main():
    args = cli()
    sc = build(EDGES, POS)
    finish(sc, 684, "Watch edge [2,3]: both nodes were seen before, but their roots differ, so the edge is kept; "
                    "only [1,4] finds the same root at both ends and closes the loop.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
