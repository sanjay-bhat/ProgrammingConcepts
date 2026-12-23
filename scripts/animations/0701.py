#!/usr/bin/env python3
"""#701 Insert into a Binary Search Tree: search for the value, and hang it where nobody is.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

N = None
TREE = ([40, 20, 60, 10, 30, 50, 70], 25)                     # LeetCode example 2
SAMPLES = [([4, 2, 7, 1, 3], 5), TREE]

# Hard examples (interactive page only), each breaking a first attempt that passes the samples.
# Notes are keyed by (kind, node) or by kind, replace the second caption line and hold the frame.
# 1) Comparing with the root and with the node it's hung on, but with nobody in between.
HARD_BETWEEN = ([50, 20, 80, 10, 30, 60, 90, N, 15, 25, 40], 12)
NOTES_BETWEEN = {
    ('compare', 20): "This is the turn you'd miss if you ran straight to the 40, the value right before 50.",
    ('empty', 15): "12 has been compared with every node above it, and with nobody else. That's all it takes.",
    'done': "Compare only with 50 and with 40, and the 12 would end up left of 40, on the wrong side of the 20.",
}
# 2) Hanging it to the left of the next larger value.
HARD_TAKEN = ([50, 30, 70, 20, 40, 60, 80, N, N, 35, 45], 47)
NOTES_TAKEN = {
    ('compare', 50): "50 is the next larger number after 47. But the spot on its left is taken.",
    ('empty', 45): "45 is the next smaller number, and its right side is free.",
    'done': "Hang it to the left of the 50, the next larger number, and you'd throw out the 30 and the four nodes below it.",
}


class TreeNode:
    def __init__(self, val=0):
        self.val, self.left, self.right = val, None, None


def make(level):
    nodes = {i: TreeNode(level[i]) for i in TreeView.structure(level)}
    for i, (a, b) in TreeView.structure(level).items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return nodes[0]


def level_order(root):
    out, queue = [], [root]
    for node in queue:
        out.append(node.val if node else None)
        queue += [node.left, node.right] if node else []
    while out[-1] is None:
        out.pop()
    return out


def in_order(node):
    return in_order(node.left) + [node.val] + in_order(node.right) if node else []


def fits(root, level, val):
    """A right answer: still sorted from left to right, with every old value and the new one."""
    return in_order(root) == sorted([x for x in level if x is not None] + [val])


def only_top_and_end(root, val):
    """The first attempt that compares with the root and then only with the node it's hung on."""
    side, other = ('left', 'right') if val < root.val else ('right', 'left')
    node = getattr(root, side)
    while getattr(node, other):
        node = getattr(node, other)
    setattr(node, 'left' if val < node.val else 'right', TreeNode(val))
    return root


def next_larger(root, val):
    """The first attempt that hangs it to the left of the next larger value."""
    best, todo = None, [root]
    while todo:
        node = todo.pop()
        if node:
            if node.val > val and (best is None or node.val < best.val):
                best = node
            todo += [node.left, node.right]
    best.left = TreeNode(val)
    return root


def trace(level, val):
    events, turns = [], []

    def rec(kind, node=None, side=''):
        other = node and (node.right if side == 'left' else node.left)
        events.append(dict(kind=kind, at=node.val if node else None, side=side, other=other is not None, turns=list(turns), tree=level_order(root)))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def insertIntoBST(self, root, val: int):
            node = TreeNode(val)
            if not root:
                return node
            curr = root
            rec('start')
            while True:
                if val < curr.val:
                    turns.append((curr.val, 'left'))            # display only
                    rec('compare', curr, 'left')
                    if curr.left is None:
                        rec('empty', curr, 'left')
                        curr.left = node
                        rec('hang', curr, 'left')
                        break
                    curr = curr.left
                    rec('go', curr, 'left')
                else:
                    turns.append((curr.val, 'right'))           # display only
                    rec('compare', curr, 'right')
                    if curr.right is None:
                        rec('empty', curr, 'right')
                        curr.right = node
                        rec('hang', curr, 'right')
                        break
                    curr = curr.right
                    rec('go', curr, 'right')
            try:                                                # so the step is tied to the return line
                return root
            finally:
                rec('done')

    root = make(level)
    assert fits(Solution().insertIntoBST(root, val), level, val)
    return events


def limits(turns):
    """What the turns so far say about the values down here: (larger than, smaller than)."""
    lo = [v for v, side in turns if side == 'right']
    hi = [v for v, side in turns if side == 'left']
    if lo and hi:
        return f"between {max(lo)} and {min(hi)}"
    return f"larger than {max(lo)}" if lo else f"smaller than {min(hi)}"


def words(e, val, notes):
    kind, at, side = e['kind'], e['at'], e['side']
    note = (notes or {}).get(kind if kind == 'done' else (kind, at))
    if kind == 'start':
        return (f"We want to put {val} into this tree. So let's search for it, as if it were in there.",
                "Everything on the left of a node is smaller than it, and everything on the right is larger.", STEP)
    if kind == 'compare':
        return (f"{val} is {'smaller' if side == 'left' else 'larger'} than {at}, so it has to be on the {side}.",
                note or (f"Everything on the other side of {at} is out." if e['other'] else "That takes one comparison per level."), KEY if note else STEP)
    if kind == 'go':
        return f"There's a {at} on the {side}, so go down to it.", f"All values from here down are {limits(e['turns'])}, and so is {val}.", 1.0
    if kind == 'empty':
        return (f"But there's nobody on the {side} of {at}! The search ends here.",
                note or f"If {val} were in the tree, it would be exactly in this spot.", KEY)
    if kind == 'hang':
        return f"So hang {val} on the {side} of {at}.", "No other node has to move.", STEP
    order = ', '.join(map(str, in_order(make(e['tree']))))
    return f"Done. From left to right the tree says {order}." if not note else f"Done. {val} is in, and the tree is still sorted.", note or "It's still sorted, so it's still a search tree.", END


def build(problem, subtitle, notes=None):
    level, val = problem
    sc = Scene('#701 Insert into a Binary Search Tree', subtitle, side_width=230)
    legend = [(ACTIVE, 'we are here'), (style('window')[1], 'the way down'), (style('good')[1], 'new node'), (style('muted')[1], 'ruled out')]
    for e in trace(level, val):
        kind, at, turns = e['kind'], e['at'], e['turns']
        shown = list(e['tree'])
        if kind == 'empty':                                     # draw the empty spot as a question mark
            root = make(shown)
            node, todo = None, [root]
            while node is None or node.val != at:
                node = todo.pop()
                todo += [x for x in (node.left, node.right) if x]
            setattr(node, e['side'], TreeNode('?'))
            shown = level_order(root)
        kids = TreeView.structure(shown)
        parent = {c: p for p, two in kids.items() for c in two if c is not None}
        idx = {v: i for i, v in enumerate(shown) if v is not None}
        way = [v for v, _ in turns]

        def ruled_out(i):
            while i in parent:
                up = parent[i]
                if (shown[up], 'right' if kids[up][0] == i else 'left') in turns:
                    return True
                i = up
            return False
        styles, edges = {}, {}
        for v, i in idx.items():
            if v == val:
                styles[i] = 'good'
            elif v == '?':
                styles[i] = 'gold'
            elif kind == 'done':
                styles[i] = 'window' if v in way else 'plain'
            elif v == at:
                styles[i] = 'active'
            elif v in way:
                styles[i] = 'window'
            elif ruled_out(i):
                styles[i] = 'muted'
            p = parent.get(i)
            if p is not None and shown[p] in way and not ruled_out(i) and (v in way or v in (at, val, '?')):
                edges[p, i] = 'good' if v == val else 'gold' if v == '?' else 'window'
        cap, sub, hold = words(e, val, notes)
        sc.frame([TreeView(shown, styles=styles, edges=edges)], cap, sub, hold,
                 side=MapView([(v, f'go {s}', 'window') for v, s in turns], 'The turns', headers=('at', f'{val} has to'), empty='(none yet)'),
                 counters={'insert': val}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, val in SAMPLES:                                 # both first attempts pass the samples
        assert fits(only_top_and_end(make(level), val), level, val) and fits(next_larger(make(level), val), level, val)
    level, val = HARD_BETWEEN
    assert not fits(only_top_and_end(make(level), val), level, val)
    level, val = HARD_TAKEN
    lost = next_larger(make(level), val)
    assert not fits(lost, level, val) and in_order(lost) == [47, 50, 60, 70, 80]
    return [
        (build(HARD_BETWEEN, 'Insert 12. Hard example: the value belongs far away from the one right before the root.', NOTES_BETWEEN),
         "12 is smaller than 50, but that isn't the only turn. Comparing only with the root and with the node you hang it on passes all "
         "samples, but here the 12 ends up on the wrong side of the 20."),
        (build(HARD_TAKEN, 'Insert 47. Hard example: the spot next to the next larger value is taken.', NOTES_TAKEN),
         "The next larger value is 50, and there's already something on its left. Hanging the new node there passes all samples, but "
         "here it throws five nodes out of the tree."),
    ]


def main():
    args = cli()
    sc = build(TREE, 'Insert 25 into [40,20,60,10,30,50,70].')
    finish(sc, 701, "Watch the empty spot to the left of 30: a search for 25 would end exactly there, so that's where it belongs.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
