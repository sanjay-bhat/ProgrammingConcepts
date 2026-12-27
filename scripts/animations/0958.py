#!/usr/bin/env python3
"""#958 Check Completeness of a Binary Tree: read the empty places too, and nothing may follow the first one.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 2, 3, 4, 5, None, 7]                                  # LeetCode example 2
SAMPLES = [([1, 2, 3, 4, 5, 6], True), (MAIN, False)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, place in the list), or by the kind alone, and hold the frame.
# 1) Checking each node by itself: a right child needs a left one.
HARD_NODES = [1, 2, 3, 4, 5, 6, 7, 8, 9, None, None, None, None, 10, 11]
NOTES_NODES = {
    'start': "Every node here has two children or none. So each one looks fine by itself.",
    ('take', 4): "The 5 has no children. That alone isn't wrong, as long as nothing comes after them.",
    ('take', 6): "The 7 has both of its children. By itself, it's fine. But look at the row of places so far.",
    'gap': "It's a missing child of the 5. No single node shows you that there's more to come after it.",
    'fail': "The 10 has its parent, and its neighbour 11 is there too. But four places before it are empty.",
}
# 2) Checking each level by itself: the flag starts at false again on every level.
HARD_LEVELS = [1, 2, 3, 4, 5, 6, None, 8, 9]
NOTES_LEVELS = {
    'start': "On each level, the nodes sit on the left, without a gap between them. So each level looks fine.",
    'gap': "It's at the end of its level. That would be allowed, but only on the last level.",
    'fail': "The 8 is the first one on its own level. Reset the flag for every level, and you'd let it pass.",
}


class TreeNode:
    def __init__(self, val, place):
        self.val, self.place, self.left, self.right = val, place, None, None


def grow(level):
    """LeetCode's list -> linked nodes that remember their place in the list."""
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (a, b) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return nodes[0]


def levels(root):
    row, out = [(root, 0)], []
    while row:
        out.append([p for _, p in row])
        row = [(c, 2 * p + s) for n, p in row for s, c in enumerate((n.left, n.right)) if c]
    return out


def by_definition(root):
    """The rule from the question: every level is full except the last, and that one is filled from the left."""
    rows = levels(root)
    return all(len(r) == 2 ** d for d, r in enumerate(rows[:-1])) and rows[-1] == list(range(len(rows[-1])))


def node_by_node(node):
    """First attempt 1: no node may have a right child without a left one."""
    return node is None or (not (node.right and not node.left) and node_by_node(node.left) and node_by_node(node.right))


def level_by_level(root):
    """First attempt 2: no node after a gap, but the flag is reset on every level."""
    row = [root]
    while row:
        gap = False
        for node in row:
            if node is None:
                gap = True
            elif gap:
                return False
        row = [c for n in row if n for c in (n.left, n.right)]
    return True


def trace(level):
    events = []
    st = dict(queue=(), gap=False, read=[])

    def rec(kind, node=None, **kw):
        events.append(dict(kind=kind, at=None if node is None else node.place, val=None if node is None else node.val, gap=st['gap'],
                           queue=[None if n is None else (n.place, n.val) for n in st['queue']], read=list(st['read']),
                           kids=None if node is None else [c and c.val for c in (node.left, node.right)], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def isCompleteTree(self, root) -> bool:
            gap = False
            queue = deque([root])
            st['queue'] = queue                                  # display only
            rec('start')

            while queue:
                node = queue.popleft()
                if not node:
                    gap = True
                    first, st['gap'] = not st['gap'], True       # display only
                    st['read'].append(None)                      # display only
                    rec('gap', first=first)
                    continue
                st['read'].append((node.place, node.val))        # display only
                if gap:
                    try:                                         # so the last step is tied to this return line
                        return False
                    finally:
                        rec('fail', node)
                queue.append(node.left)
                queue.append(node.right)
                rec('take', node)
            try:                                                 # so the last step is tied to the return line
                return True
            finally:
                rec('done')

    root = grow(level)
    assert Solution().isCompleteTree(root) == by_definition(root)
    return events


def words(e, note, seen):
    k, v = e['kind'], e['val']
    if k == 'start':
        return "Put the root into the queue. We haven't met an empty place yet.", note or "We read the tree line by line, and we'll read the empty places too.", KEY
    if k == 'take':
        a, b = e['kids']
        go = (f"Its children, {a} and {b}, join the queue." if a and b else "Two empty places join the queue." if not a and not b else
              f"An empty place and the {b} join the queue." if b else f"The {a} and an empty place join the queue.")
        return f"{v} is a node, and there was no gap before it. {go}", note or ("Missing children go in as well. That's how we'll notice a gap." if None in (a, b) and 'none' not in seen else ''), KEY if note else STEP
    if k == 'gap':
        if e['first']:
            return "An empty place. From here on, there must not be another node.", note or "The flag is set now, and it stays set until the end.", KEY
        return "Another empty place. That's fine.", '', QUICK
    if k == 'fail':
        return f"{v} is a node, and it comes after an empty place. The tree isn't complete.", note or "Filled from left to right, it would have gone into the gap.", END
    return "The queue is empty. No node came after a gap, so the tree is complete.", note, END


def build(level, subtitle, notes=None):
    sc = Scene('#958 Is the tree complete? Nothing after the first gap', subtitle, height=740)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'just read'), (style('good')[1], 'read, no gap before it'), (style('window')[1], 'in the queue'), (style('bad')[1], 'after a gap')]
    for e in trace(level):
        k, at = e['kind'], e['at']
        note = notes.get((k, at), notes.get(k, '') if k != 'gap' or e['first'] else '')
        looks = {r[0]: 'good' for r in e['read'] if r}
        looks.update({q[0]: 'window' for q in e['queue'] if q})
        if k == 'fail':
            looks[at] = 'bad'
        cap, sub, hold = words(e, note, seen)
        seen.add(k)
        if e['kids'] and None in e['kids']:
            seen.add('none')
        last = len(e['read']) - 1
        read = [(str(r[1]) if r else 'empty', 'bad' if r and k == 'fail' and i == last else 'good' if r else 'active' if i == last and k == 'gap' else 'muted') for i, r in enumerate(e['read'])]
        sc.frame([TreeView(level, styles=looks, rings=[] if at is None else [(at, REJECT if k == 'fail' else ACTIVE)]),
                  QueueView([(str(q[1]), 'window') if q else ('empty', 'muted') for q in e['queue']], 'Queue', empty='(nothing left)'),
                  ChipsView(read, 'Read so far', empty='(nothing yet)', max_rows=2)],
                 cap, sub, hold, legend=legend, counters={'gap seen': 'yes' if e['gap'] else 'no'})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        root = grow(level)
        assert by_definition(root) == node_by_node(root) == level_by_level(root) == want
    assert not by_definition(grow(HARD_NODES)) and node_by_node(grow(HARD_NODES))
    assert not by_definition(grow(HARD_LEVELS)) and level_by_level(grow(HARD_LEVELS))
    return [
        (build(HARD_NODES, 'Hard example: every node has two children or none. Answer: false.', NOTES_NODES),
         "Check each node by itself: if there's a right child, there must be a left one. That passes both of LeetCode's examples. "
         "Here, no node breaks that rule, and you'd return true. But there are four gaps in the middle of the last level."),
        (build(HARD_LEVELS, 'Hard example: root = [1,2,3,4,5,6,null,8,9]. Answer: false.', NOTES_LEVELS),
         "Look for a node after a gap, but start over on every level. That passes both of LeetCode's examples too. "
         "Here, each level is fine by itself, and you'd return true. But the third level isn't full, and there's a fourth one below it."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: root = [1,2,3,4,5,null,7]')
    finish(sc, 958, "Watch the empty place under the 3. It goes into the queue like a node, and it comes out before the 7.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
