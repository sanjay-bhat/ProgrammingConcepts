#!/usr/bin/env python3
"""#156 Binary Tree Upside Down: walk down the left edge, carrying the parent and its right child.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. Nodes stay where they were until the
last frame, which draws the same nodes and pointers the right way up.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

LEVEL = [1, 2, 3, 4, 5]          # LeetCode example 1: answer [4,5,2,null,null,3,1]
SAMPLES = [LEVEL, [1], []]

# Hard examples (interactive page only), each breaking a first attempt that passes the samples.
# Notes are keyed by (kind, value of curr), replace the second caption line and hold the frame.
# 1) Stopping at the first node with no right child, as if it were the bottom, loses 6, 7 and 8.
HARD_STOP = [1, 2, 3, 4, 5, None, None, 6, None, None, None, 7, 8]
NOTES_STOP = {
    ('save', 4): "Nothing on the right of 4, so it's tempting to call this the bottom and stop. But 6 is still below it.",
    ('turn', 6): "6 gets an empty left child, because 4 had no right child to pass on.",
    'done': "Stop at 4 and it would be the root, with 6, 7 and 8 lost. The walk ends when there's no left child, not no right one.",
}
# 2) Saving the right child only when there is one leaves an old parent_right behind.
HARD_STALE = [1, 2, 3, 4, None, None, None, 5, 6]
NOTES_STALE = {
    ('save', 2): "The empty right child has to be saved too. If it isn't, parent_right will still be 3 on the next step.",
    ('turn', 4): "Nothing goes on its left. With an old parent_right, 3 would hang here and under 2 at the same time.",
    'done': "Every node appears exactly once. Skip the empty save, and 3 would have two parents.",
}


class TreeNode:
    def __init__(self, val):
        self.val, self.left, self.right = val, None, None


def make_tree(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i]) for i in kids}
    for i, (l, r) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(l), nodes.get(r)
    return list(nodes.values())


def to_level(root):
    """LeetCode's level-order list."""
    out, q = [], [root]
    while q and len(out) < 60:
        n = q.pop(0)
        out.append(n.val if n else None)
        if n:
            q += [n.left, n.right]
    while out and out[-1] is None:
        out.pop()
    return out


def stop_without_right(root):
    """First attempt 1: treat the first node with no right child as the bottom."""
    curr, parent, parent_right = root, None, None
    while curr:
        next_left, saved_right = curr.left, curr.right
        curr.left, curr.right = parent_right, parent
        parent, parent_right, curr = curr, saved_right, next_left if saved_right else None
    return parent


def save_only_real(root):
    """First attempt 2: save the right child only when there is one."""
    curr, parent, parent_right = root, None, None
    while curr:
        next_left, saved_right = curr.left, curr.right
        curr.left, curr.right = parent_right, parent
        if saved_right:
            parent_right = saved_right
        parent, curr = curr, next_left
    return parent


def trace(level):
    nodes = make_tree(level)
    events = []
    val = lambda n: n.val if n else None

    def rec(kind, **kw):
        events.append(dict(kind=kind, links=[(n.val, val(n.left), val(n.right)) for n in nodes],
                           **{k: val(v) for k, v in kw.items()}))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def upsideDownBinaryTree(self, root: TreeNode) -> TreeNode:
            curr = root
            parent = None
            parent_right = None
            rec('start', curr=curr, parent=parent, parent_right=parent_right)
            while curr:
                next_left = curr.left
                saved_right = curr.right
                rec('save', curr=curr, parent=parent, parent_right=parent_right, next_left=next_left, saved_right=saved_right)
                curr.left = parent_right
                curr.right = parent
                rec('turn', curr=curr, parent=parent, parent_right=parent_right, next_left=next_left, saved_right=saved_right)
                parent = curr
                parent_right = saved_right
                curr = next_left
                if curr:                                       # display only: the last step is the 'done' frame
                    rec('carry', curr=curr, parent=parent, parent_right=parent_right)
            rec('done', curr=curr, parent=parent, parent_right=parent_right)
            return parent

    ans = Solution().upsideDownBinaryTree(nodes[0])
    events[-1]['ans'] = to_level(ans)
    return events


def layout(root, links):
    """{value: (x, y)}: in-order from left to right, depth from top to bottom."""
    left, right = {v: l for v, l, _ in links}, {v: r for v, _, r in links}
    order, depth = [], {}

    def walk(v, d):
        if v is None:
            return
        depth[v] = d
        walk(left[v], d + 1)
        order.append(v)
        walk(right[v], d + 1)
    walk(root, 0)
    n, deep = max(1, len(order) - 1), max(1, max(depth.values()))
    return {v: (0.08 + 0.84 * k / n, depth[v] / deep) for k, v in enumerate(order)}


def words(e, notes):
    k, c, p, pr = e['kind'], e['curr'], e['parent'], e['parent_right']
    if k == 'start':
        return (f"Start at the root, {c}. Nothing is above it, so parent and parent_right are both empty.",
                "Right nodes never have children, so only the left edge matters.", STEP)
    note = notes.get('done' if k == 'done' else (k, c))
    if k == 'save':
        nl, sr = e['next_left'], e['saved_right']
        if nl is None and sr is None:
            cap = f"{c} has no children, so there's nothing to save. This is the last node."
        elif sr is None:
            cap = f"Save the children of {c}: {nl} on the left, and nothing on the right."
        else:
            cap = f"Save both children of {c} before touching it: {nl} on the left, {sr} on the right."
        plain = "The next step overwrites both pointers, and without the left one we couldn't go on." if p is None else ''
        return cap, note or plain, KEY if note else STEP
    if k == 'turn':
        if p is None:
            return (f"Give {c} its new children: both empty.", "It was the root, and now it will be a leaf at the bottom.", STEP)
        cap = f"New children for {c}: " + (f"{pr} on the left" if pr is not None else "nothing on the left") + f", and its parent {p} on the right."
        plain = f"{pr} was the right child of {p}. That's the whole rule, and it's the same on every row." if not notes and p == 1 else ''
        return cap, note or plain, KEY if note or plain else STEP
    if k == 'carry':
        got = f"{p} and its old right child {pr}" if pr is not None else f"{p} and an empty right child"
        return (f"Step down to {c}, carrying {got}.", '', STEP)
    return (f"There's no next node, so the last one turned over, {p}, is the new root. Here it is the right way up.",
            note or "One trip down the left edge and five pointers: O(n) time, O(1) extra space.", END)


def build(level, subtitle, notes=None):
    notes = notes or {}
    sc = Scene('#156 Binary Tree Upside Down: carry two things down the left edge', subtitle, side_width=270)
    legend = [(ACTIVE, 'curr'), (style('gold')[1], 'parent'), (style('window')[1], 'parent_right'), (style('good')[1], 'new pointers')]
    events = trace(level)
    place = layout(level[0], events[0]['links'])
    turned = set()
    for e in events:
        k, c, p, pr = e['kind'], e['curr'], e['parent'], e['parent_right']
        if k == 'turn':
            turned.add(c)
        edges, est = [], {}
        for v, l, r in e['links']:
            for w in (l, r):
                if w is not None:
                    edges.append((v, w))
                    if v in turned:
                        est[(v, w)] = 'good'
        styles = {v: 'good' for v in turned}
        if k == 'done':
            place = layout(p, e['links'])
            styles = {v: 'good' for v in place}
        else:
            for v, s in ((pr, 'window'), (p, 'gold'), (c, 'active')):
                if v is not None:
                    styles[v] = s
        show = lambda v: 'empty' if v is None else str(v)
        rows = [('curr', show(c), 'active' if c is not None else None), ('parent', show(p), 'gold' if p is not None else None),
                ('parent_right', show(pr), 'window' if pr is not None else None)]
        if 'next_left' in e:
            rows += [('next_left', show(e['next_left']), None), ('saved_right', show(e['saved_right']), None)]
        cap, sub, hold = words(e, notes)
        ring = c if c is not None else p
        sc.frame(GraphView(place, edges, directed=True, styles=styles, edge_styles=est,
                           rings=[(ring, ACTIVE if c is not None else style('good')[1])], height=350),
                 cap, sub, hold, side=MapView(rows, 'Pointers', headers=('name', 'on')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    first = lambda level: (make_tree(level) or [None])[0]
    for wrong in (stop_without_right, save_only_real):                     # both pass the samples
        for level, want in zip(SAMPLES, ([4, 5, 2, None, None, 3, 1], [1], [])):
            assert to_level(wrong(first(level))) == want
    assert trace(HARD_STOP)[-1]['ans'] == [7, 8, 6, None, None, None, 4, 5, 2, None, None, 3, 1]
    assert to_level(stop_without_right(first(HARD_STOP))) == [4, 5, 2, None, None, 3, 1]
    assert trace(HARD_STALE)[-1]['ans'] == [5, 6, 4, None, None, None, 2, 3, 1]
    assert to_level(save_only_real(first(HARD_STALE))) == [5, 6, 4, None, None, 3, 2, None, None, 3, 1]
    return [
        (build(HARD_STOP, 'Hard example: 4 has a left child and no right one, and the tree goes on below it.', NOTES_STOP),
         "4 has nothing on its right, but the tree goes on below it. Stop at the first node with no right child and the samples "
         "pass, but here 4 becomes the root, and 6, 7 and 8 are lost. The real root is 7."),
        (build(HARD_STALE, 'Hard example: 2 has no right child to pass down to 4.', NOTES_STALE),
         "2 has no right child to pass down. Save the right child only when there is one and the samples pass, but here 4 "
         "is handed 3 again, and 3 ends up in the tree twice."),
    ]


def main():
    args = cli()
    assert trace(LEVEL)[-1]['ans'] == [4, 5, 2, None, None, 3, 1]
    sc = build(LEVEL, 'root = [1, 2, 3, 4, 5]. Grey = old pointers, green = new ones.')
    finish(sc, 156, "Watch 2 get its new children: 3 and 1 both come from the row above, which is why they had to be carried down.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
