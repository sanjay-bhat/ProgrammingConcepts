#!/usr/bin/env python3
"""#236 Lowest Common Ancestor of a Binary Tree: each node sends up what it found.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

N = None
SAMPLE = ([3, 5, 1, 6, 2, 0, 8, N, N, 7, 4], 5, 4)     # LeetCode example 2: 5
SAMPLES = [((SAMPLE[0], 5, 1), 3), (SAMPLE, 5), (([1, 2], 1, 2), 1)]

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# Notes are keyed by (kind, value); they replace the second caption line and hold the frame.
# 1) A helper function that returns the root of the tree where it should return its own node.
HARD_INNER = ([8, 3, 12, 5, 9, 1, 14, N, N, 7, 4, 6, 2], 6, 14)
NOTES_INNER = {
    ('up', 3): "That whole side is done, and it found nothing. The answer has to be on the right.",
    ('split', 12): "This is the first node with something from both sides. Send up this node, 12, and not the root of the tree.",
    ('up', 8): "One side is empty, so pass on what the other one sent. The 12 goes up unchanged.",
    'end': "In the samples the two sides only ever meet at the root. So a helper that returns the root there passes all three, and here it says 8.",
}
# 2) Climbing from both nodes, after lifting only q to the same level.
HARD_LIFT = ([20, 9, 15, 30, 4, 11, N, N, N, 6, 13, N, N, 8], 8, 30)
NOTES_LIFT = {
    ('found', 30): "This is q, and it's two levels below the root. The other one, p, is two levels deeper still.",
    ('found', 8): "This is p. How deep it is makes no difference to us. We only pass it up.",
    ('split', 9): "One from each side, from different levels. We never had to compare depths.",
    'end': "If you climb up with parent links, you need both on the same level first. In the samples p is never the deeper one. "
           "Lift only q, and here they miss each other and you find nothing.",
}


class TreeNode:
    def __init__(self, x, idx=None):
        self.val, self.idx, self.left, self.right = x, idx, None, None


def make(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (a, b) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return nodes[0], {n.val: n for n in nodes.values()}


def returns_root(level, P, Q):
    """First attempt 1: a nested helper that returns root, not its own node, where the sides meet."""
    root, by = make(level)

    def find(node):
        if not node or node.val in (P, Q):
            return node
        left, right = find(node.left), find(node.right)
        return root if left and right else left or right
    return find(root).val


def lifts_only_q(level, P, Q):
    """First attempt 2: climb with parent links, after lifting q (but never p) to the other's level."""
    root, by = make(level)
    parent, depth, todo = {root: None}, {root: 0}, [root]
    for n in todo:
        for c in (n.left, n.right):
            if c:
                parent[c], depth[c] = n, depth[n] + 1
                todo.append(c)
    p, q = by[P], by[Q]
    while depth[q] > depth[p]:
        q = parent[q]
    while p is not q:
        p, q = parent.get(p), parent.get(q)
    return p.val if p else None


def by_paths(level, P, Q):
    """An independent check: write down both paths from the root and find the last node they share."""
    root, _ = make(level)

    def path(node, v):
        if not node:
            return None
        if node.val == v:
            return [v]
        below = path(node.left, v) or path(node.right, v)
        return below and [node.val] + below
    return [a for a, b in zip(path(root, P), path(root, Q)) if a == b][-1]


def trace(level, P, Q):
    root, by = make(level)
    events, calls, sent = [], [], {}       # calls: [idx, what the left sent, what the right sent] for each open call

    def rec(kind, node, **kw):
        events.append(dict(kind=kind, at=node.idx, v=node.val, calls=[c[:] for c in calls], sent=dict(sent), **kw))

    def send(node, what):                                      # display only: this node's call is over
        calls.pop()
        sent[node.idx] = what.val if what else None

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def lowestCommonAncestor(self, root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode:
            if root:
                calls.append([root.idx, '...', '...'])
            if not root or root == p or root == q:
                try:
                    return root
                finally:
                    if root:
                        send(root, root)
                        rec('found', root)
            rec('visit', root)

            left = self.lowestCommonAncestor(root.left, p, q)
            calls[-1][1] = left.val if left else 'nothing'
            right = self.lowestCommonAncestor(root.right, p, q)
            calls[-1][2] = right.val if right else 'nothing'

            if left and right:
                try:
                    return root
                finally:
                    send(root, root)
                    rec('split', root, left=left.val, right=right.val)
            try:
                return left or right
            finally:
                what = left or right
                send(root, what)
                rec('up', root, what=what.val if what else None, leaf=not root.left and not root.right, side='left' if left else 'right')

    got = Solution().lowestCommonAncestor(root, by[P], by[Q])
    assert got.val == by_paths(level, P, Q)
    events.append(dict(kind='end', at=got.idx, v=got.val, calls=[], sent=dict(sent)))
    return events


def words(e, P, Q, notes, first):
    k, v = e['kind'], e['v']
    note, own = (notes or {}).get((k, v)), notes is None
    if k == 'visit':
        if first:
            return (f"Start at {v}. It's not {P} or {Q}, so ask the left side first, and then the right.",
                    "Every node does the same: send up what you found, or nothing.", STEP * 1.2)
        return f"{v} isn't {P} or {Q}. Look below it.", '', QUICK * 1.8
    if k == 'found':
        name = 'p' if v == P else 'q'
        if own:
            return (f"{v} is p. Send it up, and don't look any further down here.",
                    f"The {Q} is somewhere below it. But we don't need to find it, as you'll see at the end.", KEY)
        return f"{v} is {name}. Send it up.", note or "No need to look below it.", KEY if note else STEP
    if k == 'split':
        return (f"{v} got {e['left']} from the left and {e['right']} from the right. They meet here, so send up {v}.", note or '', KEY)
    if k == 'up':
        if e['what'] is None:
            if e['leaf']:
                return f"There's nothing below {v}. Send up nothing.", '', QUICK * 1.8
            return f"{v} got nothing from below. Send up nothing.", note or '', KEY if note else STEP
        cap = f"Only the {e['side']} side of {v} found something. Pass the {e['what']} on up."
        if own:
            return cap, f"The question promises that {Q} is in the tree. It isn't anywhere else, so it must be below {e['what']}.", KEY
        return cap, note or '', KEY if note else STEP
    return (f"The answer is {v}.", (notes or {}).get('end') or
            "A node counts as its own ancestor. Each node is visited at most once: O(n) time, and O(h) memory for a tree of height h.", END)


def build(level, P, Q, subtitle, notes=None):
    sc = Scene('#236 LCA of a Binary Tree: send up what you found', subtitle)
    # the small arrow under a node is what it sent up
    legend = [(style('window')[1], 'p and q'), (ACTIVE, 'this node'), (style('gold')[1], 'waiting for an answer'),
              (style('muted')[1], 'found nothing'), (style('good')[1], 'the answer')]
    kids = TreeView.structure(level)
    parent = {c: a for a, cs in kids.items() for c in cs if c is not None}
    for n, e in enumerate(trace(level, P, Q)):
        k, at = e['kind'], e['at']
        styles = {i: 'muted' for i, w in e['sent'].items() if w is None}
        styles.update({i: 'good' for i, w in e['sent'].items() if w == level[i]})     # the meeting point, or p or q
        styles.update({c[0]: 'gold' for c in e['calls']})
        styles.update({i: 'window' for i in kids if level[i] in (P, Q)})
        if k == 'end':
            styles[at] = 'good'
        else:
            styles[at] = 'good' if k == 'split' else 'active'
        labels = {i: f'\u2191{w}' for i, w in e['sent'].items() if w is not None}
        edges = {(parent[i], i): 'good' if w is not None else None for i, w in e['sent'].items() if i in parent}
        edges = {a: b for a, b in edges.items() if b}
        rows = [(str(level[i]), f'{a} / {b}') for i, a, b in e['calls']]
        if rows and k == 'visit':
            rows[-1] += ('active',)
        cap, sub, hold = words(e, P, Q, notes, n == 0)
        sc.frame([TreeView(level, styles=styles, labels=labels, edges=edges)], cap, sub, hold,
                 side=MapView(rows, 'Waiting nodes', headers=('node', 'left / right sent'), empty='(none)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                 # both first attempts pass all three samples
        assert returns_root(*case) == lifts_only_q(*case) == trace(*case)[-1]['v'] == want
    assert trace(*HARD_INNER)[-1]['v'] == 12 and returns_root(*HARD_INNER) == 8
    assert trace(*HARD_LIFT)[-1]['v'] == 9 and lifts_only_q(*HARD_LIFT) is None
    return [
        (build(*HARD_INNER, 'Hard example: p = 6 and q = 14, which meet below the root. Answer 12.', NOTES_INNER),
         "The two nodes meet halfway down. A common slip is to write a helper function and return the root of the tree where it should "
         "return its own node. All three samples pass, but here you'd get 8. The answer is 12."),
        (build(*HARD_LIFT, 'Hard example: p = 8 is two levels deeper than q = 30. Answer 9.', NOTES_LIFT),
         "Here p is much deeper than q. Climb up from both with parent links, but lift only q to the same level first, and all three "
         "samples pass. Here the two would miss each other and you'd find nothing. The answer is 9."),
    ]


def main():
    args = cli()
    level, P, Q = SAMPLE
    sc = build(level, P, Q, f'p = {P}, q = {Q}, and the {Q} is below the {P}')
    finish(sc, 236, "Watch the 5: it's sent up straight away, and nobody ever looks for the 4 below it. The last step shows why that's safe.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
