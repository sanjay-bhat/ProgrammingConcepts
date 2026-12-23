#!/usr/bin/env python3
"""#685 Redundant Connection II: find the two suspects, leave one out, and watch for a loop.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

EDGES = ([[1, 2], [1, 3], [2, 3]], {1: (0.5, 0.0), 2: (0.15, 1.0), 3: (0.85, 1.0)})        # LeetCode example 1
SAMPLES = [(EDGES[0], [2, 3]), ([[1, 2], [2, 3], [3, 4], [4, 1], [1, 5]], [4, 1])]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, edge) or by kind, replace the second caption line and hold the frame.
# 1) The solution of #684, which ignores the directions.
HARD_ARROWS = ([[2, 4], [5, 4], [1, 2], [1, 3], [3, 5], [4, 6]],
               {1: (0.5, 0.0), 2: (0.15, 0.4), 3: (0.85, 0.4), 4: (0.3, 0.95), 5: (0.7, 0.95), 6: (0.0, 0.95)})
NOTES_ARROWS = {
    ('double', (5, 4)): "Whatever else we find, one of these two edges has to go.",
    ('join', (3, 5)): "Without the directions, and with 5 to 4 still in, this is the edge that would close a loop.",
    'done': "Ignore the arrows as in problem 684, and you'd remove 3 to 5. Then 4 would still have two parents.",
}
# 2) Always taking the second edge into the node with two parents.
HARD_LOOP = ([[3, 4], [5, 2], [1, 2], [2, 3], [4, 5], [4, 6]],
             {1: (0.0, 0.45), 2: (0.28, 0.45), 3: (0.55, 0.0), 4: (0.8, 0.45), 5: (0.55, 0.95), 6: (1.0, 0.95)})
NOTES_LOOP = {
    ('skip', (1, 2)): "We're only trying this out. If there's no loop without it, it was the extra edge.",
    ('loop', (4, 5)): "The loop is there without suspect 2. So suspect 2 wasn't the problem.",
    'done': "Always take the second suspect, and you'd cut off node 1, and the loop would stay.",
}


def try_all(edges):
    """The definition: the last edge whose removal leaves a rooted tree."""
    n = len(edges)
    for i in reversed(range(n)):
        rest = edges[:i] + edges[i + 1:]
        roots = set(range(1, n + 1)) - {v for _, v in rest}
        if len(roots) != 1 or len({v for _, v in rest}) != n - 1:
            continue
        seen, todo = set(roots), list(roots)
        while todo:
            u = todo.pop()
            for a, b in rest:
                if a == u and b not in seen:
                    seen.add(b), todo.append(b)
        if len(seen) == n:
            return edges[i]


def ignore_arrows(edges):
    """The first attempt that reuses the solution of #684."""
    group = {v: v for e in edges for v in e}
    for u, v in edges:
        if group[u] == group[v]:
            return [u, v]
        old, new = group[v], group[u]
        group = {x: new if g == old else g for x, g in group.items()}


def always_second(edges):
    """The first attempt that blames the second edge into a node, every time."""
    seen = set()
    for u, v in edges:
        if v in seen:
            return [u, v]
        seen.add(v)
    return ignore_arrows(edges)


def trace(edges):
    events = []
    st = dict(phase=1, cand1=None, cand2=None, incoming={}, added=[], parent=list(range(len(edges) + 1)))

    def rec(kind, i=None, **kw):
        events.append(dict(kind=kind, i=i, phase=st['phase'], cand1=st['cand1'], cand2=st['cand2'],
                           incoming=dict(st['incoming']), added=list(st['added']), parent=list(st['parent']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findRedundantDirectedConnection(self, edges: list[list[int]]) -> list[int]:
            n = len(edges)
            incoming = [0] * (n + 1)
            cand1 = cand2 = -1
            rec('start')
            for i, (u, v) in enumerate(edges):
                if incoming[v] != 0:
                    cand1 = incoming[v] - 1
                    cand2 = i
                    st.update(cand1=cand1, cand2=cand2)         # display only
                    rec('double', i)
                    break
                incoming[v] = i + 1
                st['incoming'][v] = i                           # display only
                rec('single', i)
            st['phase'] = 2                                     # display only

            parent = list(range(n + 1))
            rnk = [0] * (n + 1)
            rec('second')

            def find(x):
                if parent[x] != x:
                    parent[x] = find(parent[x])
                return parent[x]

            def union(x, y):
                px, py = find(x), find(y)
                if px == py:
                    return False
                if rnk[px] < rnk[py]:
                    px, py = py, px
                parent[py] = px
                st['parent'] = parent                           # display only
                if rnk[px] == rnk[py]:
                    rnk[px] += 1
                return True

            for i, (u, v) in enumerate(edges):
                if i == cand2:
                    rec('skip', i)
                    continue
                if not union(u, v):
                    rec('loop', i)
                    try:                                        # so the step is tied to the return line
                        return edges[cand1] if cand1 >= 0 else edges[i]
                    finally:
                        rec('done', i, ans=cand1 if cand1 >= 0 else i, loop=True)
                st['added'].append(i)                           # display only
                rec('join', i)
            try:
                return edges[cand2]
            finally:
                rec('done', cand2, ans=cand2, loop=False)

    assert Solution().findRedundantDirectedConnection(edges) == try_all(edges)
    return events


def root(parent, x):
    while parent[x] != x:
        x = parent[x]
    return x


def words(e, edges, notes):
    kind, i = e['kind'], e['i']
    u, v = edges[i] if i is not None else (None, None)
    note = (notes or {}).get(kind if kind == 'done' else (kind, (u, v)))
    left = f"{edges[e['cand2']][0]} to {edges[e['cand2']][1]}" if e['cand2'] is not None else ''
    if kind == 'start':
        return ("One of these arrows is too many. In a tree, every node has one parent, and only the root has none.",
                "First we go through the arrows and look for a node with two parents.", STEP)
    if kind == 'single':
        return f"{u} to {v}. So the parent of {v} is {u}.", "That's its first one, so nothing is wrong yet.", 1.0
    if kind == 'double':
        a, b = edges[e['cand1']]
        return (f"{u} to {v}. But {v} already has a parent, {a}! These two arrows are our suspects.",
                note or "One of the two has to go. We don't know yet which one.", KEY)
    if kind == 'second':
        return (("No node has two parents. So nobody is the root, and there must be a loop." if not left else
                 f"Now we try it without suspect 2. Is there still a loop when {left} is gone?"),
                "Every node starts as its own group. The colours show which nodes are connected.", STEP)
    if kind == 'skip':
        return f"{u} to {v} is suspect 2, so we leave it out.", note or "We only want to know what the rest looks like without it.", KEY if note else STEP
    if kind == 'join':
        return f"{u} to {v}. They weren't connected yet, so now they are.", note or "No loop so far.", KEY if note else 1.0
    if kind == 'loop':
        return (f"{u} to {v}. But {u} and {v} are connected already, so this closes a loop!",
                note or ("The loop is there without suspect 2." if left else "All the other arrows of the loop came before this one."), KEY)
    a, b = edges[e['ans']]
    if not e['loop']:
        return (f"No loop without suspect 2, so the rest is a tree. The answer is {a} to {b}.",
                note or "Removing suspect 1 would work here too, but the question asks for the one that comes last.", END)
    return (f"So it has to be {'suspect 1' if left else 'this one'}. The answer is {a} to {b}.", note or "What's left is a tree.", END)


def build(problem, subtitle, notes=None):
    edges, pos = problem
    n = len(edges)
    sc = Scene('#685 Redundant Connection II', subtitle, side_width=250)
    legend = [(ACTIVE, 'arrow we look at'), (style('gold')[1], 'suspect'), (style('good')[1], 'connected'), (REJECT, 'the answer')]
    for e in trace(edges):
        kind, i = e['kind'], e['i']
        two = edges[e['cand1']][1] if e['cand1'] is not None else None
        es, rows = {}, []
        for j, (u, v) in enumerate(edges):
            suspect = 'suspect 1' if j == e['cand1'] else 'suspect 2' if j == e['cand2'] else ''
            if kind == 'done':
                s = 'bad' if j == e['ans'] else 'good'
            elif j == i:
                s = 'active' if kind != 'skip' else 'gold'
            elif suspect and e['phase'] == 1 or j == e['cand2']:
                s = 'gold'
            elif j in e['added']:
                s = 'good'
            else:
                s = None
            es[u, v] = s
            rows.append((f'{u} → {v}', 'the answer' if kind == 'done' and s == 'bad' else suspect, *([s] if s else [])))
        shown = [tuple(x) for j, x in enumerate(edges) if not (e['phase'] == 2 and j == e['cand2'] and kind not in ('skip', 'done'))]
        if e['phase'] == 1:
            styles = {two: 'gold'} if two else {}
        else:
            roots = sorted({root(e['parent'], x) for x in range(1, n + 1)})
            # region3 is gold, the colour of the suspects, so it's skipped
            styles = {x: 'plain' if kind == 'second' else f"region{[0, 1, 2, 4, 5, 6][roots.index(root(e['parent'], x))]}" for x in range(1, n + 1)}
        if kind == 'done':
            styles = {x: 'good' for x in range(1, n + 1)}
        cap, sub, hold = words(e, edges, notes)
        parents = [('' if v not in e['incoming'] else edges[e['incoming'][v]][0]) for v in range(1, n + 1)]
        row = [] if e['phase'] == 2 else [ArrayView(parents, title='parent', styles={v - 1: 'gold' if v == two else 'window' for v in e['incoming']},
                                                    subs={v - 1: f'of {v}' for v in range(1, n + 1)}, cell=48, indices=False)]
        sc.frame([GraphView(pos, shown, directed=True, styles=styles, edge_styles={k: s for k, s in es.items() if s},
                            height=230 if e['phase'] == 1 else 270)] + row, cap, sub, hold,
                 side=MapView(rows, 'The arrows, in order', headers=('from → to', '')),
                 counters={'pass': '1 of 2' if e['phase'] == 1 else '2 of 2'}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for edges, want in SAMPLES:                                # both first attempts pass both samples
        assert try_all(edges) == ignore_arrows(edges) == always_second(edges) == want
    assert try_all(HARD_ARROWS[0]) == [5, 4] and ignore_arrows(HARD_ARROWS[0]) == [3, 5]
    assert try_all(HARD_LOOP[0]) == [5, 2] and always_second(HARD_LOOP[0]) == [1, 2]
    return [
        (build(HARD_ARROWS, 'Hard example: the edge that closes the triangle on paper isn\'t the one that breaks the tree.', NOTES_ARROWS),
         "Node 4 has two parents, and there's no loop once you follow the arrows. The solution of problem 684 ignores the directions. It "
         "passes both samples, but here it removes 3 to 5. The answer is 5 to 4."),
        (build(HARD_LOOP, 'Hard example: a node with two parents, and a loop as well.', NOTES_LOOP),
         "One of the two arrows into node 2 comes from below and closes a loop. Always taking the second one passes both samples, but "
         "here it removes 1 to 2 and cuts off the root. The answer is 5 to 2."),
    ]


def main():
    args = cli()
    sc = build(EDGES, 'edges = [[1,2],[1,3],[2,3]]. Remove one edge, so that a tree is left. If several work, take the last.')
    finish(sc, 685, "Watch 2 to 3: node 3 already has a parent, so now there are two suspects, and we try the graph without the second.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
