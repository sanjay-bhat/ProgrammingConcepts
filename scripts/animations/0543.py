#!/usr/bin/env python3
"""#543 Diameter of Binary Tree: each call records left + right, but returns 1 + max(left, right).

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

LEVEL = [1, 2, 3, 4, 5]          # LeetCode example 1

# The hard example (interactive page only): the longest path bends two levels below the
# root. Adding the root's two heights gives 5, and so does checking the root and its
# children only. Both pass LeetCode's samples. Answer: 6. Notes are keyed by (kind, node
# value) or 'start' / 'done' and replace that frame's second caption line (held as a KEY
# moment).
HARD = [1, 2, None, 3, 9, 4, 5, None, None, 6, None, None, 7, 8, None, None, 10]
HARD_NOTES = {
    'start': "The longest path here bends well below the root, so the root's own two heights won't show it.",
    ('return', 4): "One long arm and nothing on the other side. Going straight up is the best this node can do.",
    ('return', 3): "Two arms of 3 meet here. That's the longest path in the tree, and it's two levels below the root.",
    ('return', 2): "It got 4 from node 3, not 6. The bent path was recorded, but only one arm can be extended upwards.",
    ('return', 1): "The root's own path is 5, one short. Because 6 was recorded earlier, it isn't lost.",
    'done': "Checking only the root would have said 5. So would checking the root and its children.",
}


class TreeNode:
    def __init__(self, val, idx):
        self.val, self.idx, self.left, self.right = val, idx, None, None


def make(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (l, r) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(l), nodes.get(r)
    return nodes[0]


def trace(level):
    events, calls, done = [], [], {}
    best = {'d': 0, 'at': None}

    def rec(kind, **kw):
        events.append(dict(kind=kind, calls=[list(c) for c in calls], done=dict(done),
                           best=best['d'], best_at=best['at'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    def diameter_of_binary_tree(root) -> int:
        diameter = 0

        def depth(node) -> int:
            nonlocal diameter
            if calls:
                calls[-1][2] += 1
            if not node:
                rec('null', parent=calls[-1][0], side='left' if calls[-1][2] == 1 else 'right')
                return 0
            calls.append([node.idx, None, 0])
            rec('call', node=node.idx)
            l, r = depth(node.left), depth(node.right)
            old = diameter
            diameter = max(diameter, l + r)
            if diameter > old:
                best['d'], best['at'] = diameter, node.idx
            calls[-1][1] = max(l, r) + 1
            done[node.idx] = (max(l, r) + 1, l + r)
            rec('return', node=node.idx, l=l, r=r, ans=max(l, r) + 1, improved=diameter > old)
            calls.pop()
            return max(l, r) + 1

        depth(root)
        return diameter

    rec('start')
    answer = diameter_of_binary_tree(make(level))
    rec('done', ans=answer)
    return events


def longest(level, e):
    """The nodes of the best path, end to end: from the bend, follow the taller child each way."""
    kids, height = TreeView.structure(level), {i: h for i, (h, _) in e['done'].items()}

    def arm(i):
        out = []
        while i is not None:
            out.append(i)
            i = max((c for c in kids[i] if c is not None), key=lambda c: height[c], default=None)
        return out
    left, right = kids[e['best_at']]
    return arm(left)[::-1] + [e['best_at']] + arm(right)


def words(e, level, seen, notes=None):
    k = e['kind']
    if notes is None:
        return _words(e, level)
    v = level[e['node']] if 'node' in e else None
    if k == 'return' and (e['l'] or e['r']):
        l, r = e['l'], e['r']
        cap = f"Node {v}: heights {l} and {r}. Path bending here: {l} + {r} = {l + r}. It returns height {e['ans']}."
        sub, hold = "", STEP
    elif k == 'done':
        path = longest(level, e)
        cap = f"Done. Diameter = {e['ans']} edges: {' - '.join(str(level[i]) for i in path)}."
        sub, hold = "", END
    else:
        cap, sub, hold = _words(e, level)
        hold = min(hold, STEP)
    if sub in seen:                                        # explained once is enough
        sub = ""
    seen.add(sub)
    note = notes.get(k if v is None else (k, v))
    if note:
        sub, hold = note, (END if k == 'done' else KEY)
    return cap, sub, hold


def _words(e, level):
    k = e['kind']
    v = lambda i: level[i]
    if k == 'start':
        return ("At every node: record left + right as a path, return 1 + max(left, right) as a height.",
                "Children answer first, so each node has both heights when it decides.", KEY)
    if k == 'call':
        return (f"depth({v(e['node'])}): ask the left child, then the right.",
                "This call waits on the stack until both heights come back.", STEP)
    if k == 'null':
        return (f"{v(e['parent'])}'s {e['side']} child is empty: height 0.", "", QUICK)
    if k == 'return':
        n, l, r, a = v(e['node']), e['l'], e['r'], e['ans']
        if l == 0 and r == 0:
            return (f"Leaf {n}: path here is 0 + 0 = 0 edges, but it returns height 1.",
                    "Two different numbers: the path is recorded, the height goes up.",
                    KEY if e['node'] == 3 else QUICK * 2)
        if e['node'] == 0:
            return (f"Root {n}: heights {l} and {r}, so the path bending here is {l} + {r} = {l + r} edges.",
                    f"That beats the best so far. It returns height {a}, which nobody needs any more.", KEY)
        return (f"Node {n}: heights {l} and {r}. Path bending here: {l} + {r} = {l + r}. Best is now {e['best']}.",
                f"But it returns 1 + max({l}, {r}) = {a}: the parent can only extend one arm.", KEY)
    return (f"Done. Diameter = {e['ans']} edges: 4 - 2 - 1 - 3.",
            "Every node was a possible bend point, and each was checked once: O(n).", END)


def build(level, notes=None):
    said = set()
    sc = Scene('#543 Diameter: record left + right, return the taller arm',
               'Under each node: h = height it returns, path = left + right recorded there.' if notes is None else
               'Under each node: the height it returns / the path (left + right) recorded there.')
    legend = [(ACTIVE, 'current call'), (style('window')[1], 'waiting on the stack'),
              (style('good')[1], 'answered'), (style('gold')[1], 'best path so far bends here')]
    kids = TreeView.structure(level)
    parent = {c: p for p, cs in kids.items() for c in cs if c is not None}
    for e in trace(level):
        waiting = [c[0] for c in e['calls']]
        styles = {i: 'good' for i in e['done']}
        styles.update({i: 'window' for i in waiting})
        if e['best_at'] is not None:
            styles[e['best_at']] = 'gold'
        rings = []
        cur = e.get('node') if e['kind'] in ('call', 'return') else (e.get('parent') if e['kind'] == 'null' else None)
        if cur is not None:
            rings.append((cur, ACTIVE))
            if e['kind'] == 'call':
                styles[cur] = 'active'
        edges = {(parent[i], i): 'active' for i in waiting if i in parent}
        if e['kind'] == 'done':
            path = longest(level, e)
            edges = {(a, b) if parent.get(b) == a else (b, a): 'good' for a, b in zip(path, path[1:])}
        labels = {i: f'h {h}, path {p}' if notes is None else f'{h} / {p}' for i, (h, p) in e['done'].items()}
        stack = [(f'depth({level[i]})' + ('' if a is None else f'  returns {a}'),
                  'good' if a is not None else None) for i, a, _ in e['calls']]
        if e['kind'] == 'null':
            stack.append(('depth(empty)  returns 0', 'muted'))
        cap, sub, hold = words(e, level, said, notes)
        sc.frame(TreeView(level, styles=styles, labels=labels, edges=edges, rings=rings),
                 cap, sub, hold,
                 side=StackView(stack, 'Call stack', base='diameter_of_binary_tree', empty='(empty)'),
                 counters={'diameter': e['best']}, legend=legend)
    return sc


def height(node):
    return 1 + max(height(node.left), height(node.right)) if node else 0


def through(node):
    """First attempt: the path through one node, from its two heights."""
    return height(node.left) + height(node.right) if node else 0


def prove():
    """The first attempts pass LeetCode's samples and get the hard example wrong."""
    answer = lambda lv: trace(lv)[-1]['ans']
    near_root = lambda root: max(map(through, (root, root.left, root.right)))
    for lv, ans in ((LEVEL, 3), ([1, 2], 1)):
        assert answer(lv) == through(make(lv)) == near_root(make(lv)) == ans
    assert answer(HARD) == 6 and through(make(HARD)) == near_root(make(HARD)) == 5


def hard():
    """Harder input for the interactive page (scripts/motion_build.py)."""
    prove()
    return build(HARD, HARD_NOTES), (
        "The longest path bends two levels below the root. Adding the root's two heights passes both LeetCode "
        "samples and says 5 here, and checking the root's children as well still says 5. The answer is 6.")


def main():
    args = cli()
    sc = build(LEVEL)
    finish(sc, 543, "Watch node 2: it records a path of 1 + 1 = 2 but hands its parent only 2, "
                    "the height of its taller arm. Those two numbers are the whole problem.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
