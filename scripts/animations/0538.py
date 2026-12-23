#!/usr/bin/env python3
"""#538 Convert BST to Greater Tree: walk from the biggest value to the smallest, with one running total.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLE = [4, 1, 6, 0, 2, 5, 7, None, None, None, 3, None, None, None, 8]        # LeetCode example 1
SAMPLE_NOTES = {
    8: "Nothing is bigger than 8, so it keeps its value.",
    5: "The 6, 7 and 8 aren't below the 5. They got into the total before we came here.",
    4: "The whole right side is in the total now. Everything else is smaller than 4.",
    0: "Adding 0 changes nothing, so two nodes end up with the same value.",
}

# The hard example (interactive page only). The values just above the root's sit deep on the left of its
# right side, and some values are negative. Taking the total from the right child's new value misses them.
# Notes are keyed by the old value of the node, or 'done', and hold the frame.
HARD = [-2, -6, 9, -9, None, 3, 12, None, None, 1, 7]
HARD_NOTES = {
    7: "The 7 has nothing on its right. If you only add up the right side, it stays 7.",
    1: "This is the last value above the root's. The total has just reached its highest point.",
    -2: "Its right child holds 21 now. Carry on from that number, and you'd write 19 here. The 7, the 3 and the 1 would be missing.",
    -6: "Negative values are no different. The total just goes down.",
    'done': "One total for the whole walk. That's how the 7, the 3 and the 1 got into the sum for the root.",
}


class TreeNode:
    def __init__(self, val, idx):
        self.val, self.idx, self.left, self.right = val, idx, None, None


def make(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (a, b) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return nodes[0]


def values(node):
    return {} if node is None else {node.idx: node.val, **values(node.left), **values(node.right)}


def by_searching(level):
    """The slow, certain answer: add up everything that isn't smaller."""
    return {i: sum(w for w in level if w is not None and w >= v) for i, v in enumerate(level) if v is not None}


def from_right_child(level):
    """First attempt: carry on from the right child's new value."""
    root = make(level)

    def go(node, bigger):
        if node is None:
            return bigger
        node.val += go(node.right, bigger)
        go(node.left, node.val)
        return node.val
    go(root, 0)
    return values(root)


def right_side_only(level):
    """First attempt: a node plus everything in its right subtree."""
    out = {}

    def total(node):
        return 0 if node is None else node.val + total(node.left) + total(node.right)

    def go(node):
        if node:
            out[node.idx] = node.val + total(node.right)
            go(node.left)
            go(node.right)
    go(make(level))
    return out


def trace(level):
    events, open_calls, done = [], [], []
    st = {'total': 0}
    tree = make(level)

    def rec(kind, **kw):
        events.append(dict(kind=kind, calls=list(open_calls), done=list(done), now=values(tree), total=st['total'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def convertBST(self, root):
            suffix = 0
            rec('start')

            def traverse(node):
                nonlocal suffix
                if not node:
                    return
                open_calls.append(node.idx)
                rec('enter', node=node.idx, right=node.right is not None)
                traverse(node.right)
                before = suffix
                suffix += node.val
                node.val = suffix
                st['total'] = suffix
                done.append(node.idx)
                rec('add', node=node.idx, before=before)
                traverse(node.left)
                open_calls.pop()

            traverse(root)
            try:                                                # so the step is tied to the return line
                return root
            finally:
                rec('done')

    assert values(Solution().convertBST(tree)) == by_searching(level)
    return events


def words(e, level, notes, seen):
    k = e['kind']
    if k == 'start':
        return ("The total starts at 0. We visit the biggest value first, and the smallest one last.",
                "In a search tree, bigger values are always on the right.", STEP)
    if k == 'enter':
        v = level[e['node']]
        first = 'enter' not in seen
        seen.add('enter')
        if not e['right']:
            return f"We're at {v}. There's nothing on its right.", '', 0.9
        return (f"We're at {v}. The values on its right are bigger, so they go first.",
                "It has to wait until they're all in the total." if first else '', STEP if first else 0.9)
    if k == 'add':
        v, note = level[e['node']], notes.get(level[e['node']])
        return (f"Add {v} to the total: {e['before']} {'+' if v >= 0 else '-'} {abs(v)} = {e['total']}. The node becomes {e['total']}.",
                note or '', KEY if note else 1.5)
    return ("Every node has its new value.", notes.get('done') or "We went through the tree once, and added one number at each node.", END)


def build(level, subtitle, notes):
    sc = Scene('#538 Convert BST to Greater Tree: one running total', subtitle, side_width=270)
    legend = [(ACTIVE, 'we are here'), (style('window')[1], 'waiting for its right side'), (style('good')[1], 'finished')]
    seen = set()
    for e in trace(level):
        styles = {i: 'window' for i in e['calls']}
        styles.update({i: 'good' for i in e['done']})
        cur = e.get('node')
        if cur is not None:
            styles[cur] = 'active' if e['kind'] == 'enter' else 'good'
        tree = TreeView([e['now'].get(i) if v is not None else None for i, v in enumerate(level)], styles=styles,
                        labels={i: f'was {level[i]}' for i in e['done']}, rings=[(cur, ACTIVE)] if cur is not None else ())
        rows, run = [], 0
        for i in e['done']:
            run += level[i]
            rows.append((str(level[i]), str(run), 'good' if i == cur and e['kind'] == 'add' else None))
        cap, sub, hold = words(e, level, notes, seen)
        sc.frame(tree, cap, sub, hold, side=MapView(rows[-7:], 'Biggest first', headers=('value', 'total so far'), empty='(nothing added yet)'),
                 counters={'total': e['total']}, legend=legend)
    return sc


def hard():
    """A harder input for the interactive page (scripts/motion_build.py)."""
    small = [0, None, 1]                                        # LeetCode example 2: both first attempts pass it
    assert from_right_child(small) == right_side_only(small) == by_searching(small)
    right = by_searching(HARD)
    assert right[0] == 30 and from_right_child(HARD)[0] == 19
    assert right[10] == 28 and right_side_only(HARD)[10] == 7
    return [(build(HARD, 'Hard example: a deep left side inside the right side, and negative values.', HARD_NOTES),
             "It's tempting to look only at the right child, and to carry on from its new value. That passes LeetCode's second example. Here the "
             "root would become 19. The answer is 30, because the 7, the 3 and the 1 are bigger than -2 as well.")]


def main():
    args = cli()
    sc = build(SAMPLE, 'Each value becomes itself plus every bigger value in the tree.', SAMPLE_NOTES)
    finish(sc, 538, "Watch the 5: nothing hangs on its right, and it still gets the 6, 7 and 8, because the total has already collected them.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
