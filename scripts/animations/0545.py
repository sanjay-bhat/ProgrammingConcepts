#!/usr/bin/env python3
"""#545 Boundary of Binary Tree: three small walks, one for each part of the outline.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLE = [1, 2, 3, 4, 5, 6, None, None, None, 7, 8, 9, 10]      # LeetCode example 2
SAMPLE1 = [1, None, 2, 3, 4]                                    # LeetCode example 1
# Notes are keyed by (kind, value) or 'done', and hold the frame.
SAMPLE_NOTES = {
    ('stop', 4): "It's on the left edge and it's a leaf. The next walk adds the leaves, so it would come twice.",
    ('pass', 5): "The 5 is inside the tree. It isn't on an edge, and it has children.",
    ('back', 6): "The value is added after the call comes back, so the lowest node goes first.",
}

# Hard examples (interactive page only), each breaking a first attempt.
# 1) "The left boundary is all the left children." It passes LeetCode's first example.
HARD_TURN = [1, 2, 3, None, 4, 5, None, 6, 7, 8, 9]
NOTES_TURN = {
    ('left', 2): "It has no left child. The edge doesn't end here, it goes on through the right one.",
    ('left', 4): "Only going left would have stopped at the 2, and the 4 would be missing.",
    ('wait', 3): "The mirror image: there's no right child, so the edge goes on through the left one.",
    ('back', 5): "Only going right would have lost the 5 as well.",
    'done': "With only left children on the left and only right children on the right, the 4 and the 5 would be missing.",
}
# 2) "The boundary is the first and the last node of each level." It passes both of LeetCode's examples.
HARD_INSIDE = [1, 2, 3, 4, 5, 6, 7, None, None, 8, None, None, 9, None, None, 10, None, None, 11]
NOTES_INSIDE = {
    ('stop', 4): "The left edge ends at this leaf. It doesn't jump over to the 8, although the 8 is the first node on its level.",
    ('pass', 8): "You could see the 8 from the left. It still isn't on the boundary, because the edge ended at the 4.",
    ('stop', 7): "The right edge ends here. The 9 is the last node on its level, but it isn't part of the edge.",
    'done': "Taking the first and last node of each level would have added the 8 and the 9.",
}
PART = {'root': 'region3', 'left': 'region1', 'leaf': 'region0', 'right': 'region2'}


class TreeNode:
    def __init__(self, val, idx):
        self.val, self.idx, self.left, self.right = val, idx, None, None


def make(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (a, b) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return nodes[0]


def is_leaf(node):
    return not node.left and not node.right


def leaf_values(node):
    if node is None:
        return []
    return [node.val] if is_leaf(node) else leaf_values(node.left) + leaf_values(node.right)


def with_edges(level, edge):
    """root + left edge + leaves + right edge, where edge(child, near, far) says which nodes an edge has."""
    root = make(level)
    left = [n.val for n in edge(root.left, 'left', 'right') if not is_leaf(n)]
    right = [n.val for n in edge(root.right, 'right', 'left') if not is_leaf(n)]
    return [root.val] + left + ([] if is_leaf(root) else leaf_values(root)) + right[::-1]


def by_definition(node, near, far):
    while node:
        yield node
        node = getattr(node, near) or getattr(node, far)


def never_turning(node, near, far):
    """First attempt 1: only left children on the left, only right children on the right."""
    while node:
        yield node
        node = getattr(node, near)


def outermost_per_level(node, near, far):
    """First attempt 2: the first (or the last) node of each level."""
    row = [node] if node else []
    while row:
        yield row[0]
        row = [c for n in row for c in (getattr(n, near), getattr(n, far)) if c]


def trace(level):
    events, calls, out = [], [], []

    def rec(kind, node=None):
        events.append(dict(kind=kind, node=node.idx if node else None, calls=list(calls), out=list(out)))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def boundaryOfBinaryTree(self, root):
            if not root:
                return []
            res = [root.val]
            out.append((root.idx, 'root'))
            rec('root', root)

            def left_bound(node):
                if not node or (not node.left and not node.right):
                    if node:
                        rec('stop', node)
                    return
                calls.append((f'left_bound({node.val})', PART['left']))
                res.append(node.val)
                out.append((node.idx, 'left'))
                rec('left', node)
                left_bound(node.left if node.left else node.right)
                calls.pop()

            def leaves(node):
                if not node:
                    return
                calls.append((f'leaves({node.val})', PART['leaf']))
                if not node.left and not node.right:
                    res.append(node.val)
                    out.append((node.idx, 'leaf'))
                    rec('leaf', node)
                    calls.pop()
                    return
                rec('pass', node)
                leaves(node.left)
                leaves(node.right)
                calls.pop()

            def right_bound(node):
                if not node or (not node.left and not node.right):
                    if node:
                        rec('stop', node)
                    return
                calls.append((f'right_bound({node.val})', PART['right']))
                rec('wait', node)
                right_bound(node.right if node.right else node.left)
                res.append(node.val)
                out.append((node.idx, 'right'))
                rec('back', node)
                calls.pop()

            left_bound(root.left)
            leaves(root.left)
            leaves(root.right)
            right_bound(root.right)
            try:                                                # so the step is tied to the return line
                return res
            finally:
                rec('done')

    assert Solution().boundaryOfBinaryTree(make(level)) == with_edges(level, by_definition)
    return events


def words(e, level, notes, seen, part):
    k = e['kind']
    v = level[e['node']] if e['node'] is not None else None
    note = notes.get(k if v is None else (k, v))
    first = k not in seen
    seen.add(k)
    hold = KEY if note else STEP if first else 1.1
    if k == 'root':
        return f"The root, {v}, always comes first.", "Then we go round the tree: down the left, along the leaves, up the right.", STEP
    if k == 'left':
        return f"Walk 1, the left edge going down. Add {v}.", note or '', hold
    if k == 'stop':
        side = 'left' if part == 'left' else 'right'
        return f"{v} is a leaf, so the {side} edge ends here. Don't add it now.", note or (
            "It has been added already, together with the other leaves." if side == 'right' else ''), hold if side == 'left' else max(hold, 1.6)
    if k == 'pass':
        return f"Walk 2, the leaves. {v} has children, so go on, left before right.", note or '', KEY if note else STEP if first else 0.8
    if k == 'leaf':
        return f"{v} has no children. Add it.", note or '', hold
    if k == 'wait':
        return f"Walk 3, the right edge. {v} belongs to it, but it has to wait.", note or ("Everything further down goes first." if first else ''), hold
    if k == 'back':
        return f"Everything below {v} is done. Now add {v}.", note or '', hold
    return ("That's once around the tree.", notes.get('done') or "Every node on the outside is in the list once.", END)


def build(level, subtitle, notes):
    sc = Scene('#545 Boundary of Binary Tree: three walks', subtitle, side_width=250)
    legend = [(style(PART['left'])[1], 'left edge'), (style(PART['leaf'])[1], 'leaves'), (style(PART['right'])[1], 'right edge'), (ACTIVE, 'we are here')]
    seen, part = set(), 'left'
    for e in trace(level):
        part = {'left': 'left', 'pass': 'leaf', 'leaf': 'leaf', 'wait': 'right', 'back': 'right'}.get(e['kind'], part)
        styles = {i: PART[p] for i, p in e['out']}
        if e['kind'] == 'done':
            styles.update({i: 'muted' for i in TreeView.structure(level) if i not in styles})
        cap, sub, hold = words(e, level, notes, seen, part)
        rings = [(e['node'], ACTIVE)] if e['node'] is not None else ()
        sc.frame([TreeView(level, styles=styles, rings=rings),
                  ArrayView([level[i] for i, _ in e['out']], styles={j: PART[p] for j, (_, p) in enumerate(e['out'])}, title='answer', indices=False, cell=38)],
                 cap, sub, hold, side=StackView(e['calls'], 'Open calls', note='newest on top', empty='(none)'),
                 legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    good = lambda lv: with_edges(lv, by_definition)
    assert with_edges(SAMPLE1, never_turning) == good(SAMPLE1) == [1, 3, 4, 2]
    assert good(HARD_TURN) == [1, 2, 4, 6, 7, 8, 9, 5, 3] and with_edges(HARD_TURN, never_turning) == [1, 2, 6, 7, 8, 9, 3]
    for lv in (SAMPLE1, SAMPLE):
        assert with_edges(lv, outermost_per_level) == good(lv)
    assert good(HARD_INSIDE) == [1, 2, 4, 10, 11, 7, 3] and with_edges(HARD_INSIDE, outermost_per_level) == [1, 2, 8, 4, 10, 11, 7, 9, 3]
    return [(build(HARD_TURN, 'Hard example: both edges have to turn.', NOTES_TURN),
             "\"The left edge is all the left children\" passes LeetCode's first example. Here the left edge has to turn right at the 2, and the right edge "
             "has to turn left at the 3. If you don't turn, the 4 and the 5 are missing."),
            (build(HARD_INSIDE, 'Hard example: both edges end early, and the tree goes on inside.', NOTES_INSIDE),
             "Taking the first and the last node of each level passes both of LeetCode's examples. Here it adds the 8 and the 9, which are inside the tree. "
             "The edges ended further up, at the 4 and at the 7.")]


def main():
    args = cli()
    sc = build(SAMPLE, 'Counterclockwise: root, left edge, leaves, right edge.', SAMPLE_NOTES)
    finish(sc, 545, "Watch the right edge: 3 and 6 wait until the walk has reached the bottom, and they're added on the way back up.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
