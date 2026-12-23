#!/usr/bin/env python3
"""#513 Find Bottom Left Tree Value: row by row, noting the first value of each row over the last one.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 2, 3, 4, None, 5, 6, None, None, 7]                 # LeetCode example 2
SAMPLES = [[2, 1, 3], MAIN]
# Notes are keyed by (step, node value) or 'done' and hold the frame.
NOTES_MAIN = {
    ('note', 4): "It's the end of the path that always goes left. But we don't know yet whether this is the last row.",
    ('note', 7): "The 7 is further right than the 4, but its row is deeper. Bottom comes first, then left.",
}

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# 1) Looking for the deepest left child.
HARD_CHILD = [1, 2, 3, 4, None, None, 5, None, 6, 7]
NOTES_CHILD = {
    ('take', 4): "It only has a right child. That one joins first, so it will be at the front of the next row.",
    ('note', 6): "The 6 is a right child, and still the leftmost node of its row. Only the place in the row counts.",
    ('take', 7): "The 7 is a left child in the last row. Looking for the deepest left child, you'd answer 7.",
}
# 2) Choosing the deeper half once, at the root, and then going left.
HARD_ONCE = [1, 2, 3, 4, 5, None, None, None, None, 6, 7, None, None, 8]
NOTES_ONCE = {
    ('note', 2): "The left half is the deeper one. So far, choosing the deeper half at the root would be right.",
    ('take', 4): "Going left from the 2, you'd end here and answer 4. But it has no children, and there's more below the 5.",
    ('note', 8): "To get here, you have to go left, right, right and left. The rows find it without choosing anything.",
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


def height(node):
    return 1 + max(height(node.left), height(node.right)) if node else 0


def by_depth(root):
    """A second, independent way: the first node reached at the greatest depth."""
    best = [0, None]

    def go(node, depth):
        if node:
            if depth > best[0]:
                best[:] = [depth, node.val]
            go(node.left, depth + 1)
            go(node.right, depth + 1)
    go(root, 1)
    return best[1]


def deepest_left_child(root):
    """First attempt 1: 'bottom left' read as the deepest left child."""
    best = [1, root.val]

    def go(node, depth, is_left):
        if node:
            if is_left and depth > best[0]:
                best[:] = [depth, node.val]
            go(node.left, depth + 1, True)
            go(node.right, depth + 1, False)
    go(root, 1, False)
    return best[1]


def deeper_half_once(root):
    """First attempt 2: go into the deeper half of the root, then left for as long as possible."""
    node = root
    if node.left or node.right:
        node = node.left if height(node.left) >= height(node.right) else node.right
    while node.left or node.right:
        node = node.left or node.right
    return node.val


def trace(level):
    events = []
    st = {'queue': [], 'row': 0, 'noted': None, 'done': []}

    def rec(kind, **kw):
        events.append(dict(kind=kind, queue=[n.idx for n in st['queue']], row=st['row'], noted=st['noted'], done=list(st['done']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findBottomLeftValue(self, root):
            queue = deque([root])
            st['queue'] = queue
            rec('start')
            result = root.val
            while queue:
                result = queue[0].val
                before, st['noted'] = st['noted'], queue[0]
                st['row'] += 1
                rec('note', before=before)
                for _ in range(len(queue)):
                    node = queue.popleft()
                    st['done'].append(node.idx)
                    if node.left:  queue.append(node.left)
                    if node.right: queue.append(node.right)
                    rec('take', node=node)
            try:                                               # so the last step is tied to the return line
                return result
            finally:
                rec('done')

    got = Solution().findBottomLeftValue(make(level))
    assert got == by_depth(make(level))
    return events


def words(e, level, notes, first):
    k = e['kind']
    if k == 'start':
        return ("Put the root into the queue. It's the first row, all by itself.",
                "We go down row by row and always note the first value. The last note is the answer.", 2.4)
    if k == 'note':
        v = e['noted'].val
        names = ', '.join(str(level[i]) for i in e['queue'])
        size = len(e['queue'])
        cap = f"Row {e['row']} is {names}. " if size > 1 else f"Row {e['row']} is only {names}. "
        cap += f"Note its first value, {v}" + (f", over the {e['before'].val}." if e['before'] else ".")
        note = notes.get(('note', v), '')
        return cap, note, KEY if note else 1.8
    if k == 'take':
        n = e['node']
        kids = [c.val for c in (n.left, n.right) if c]
        cap = (f"Take out {n.val}. It has no children." if not kids else
               f"Take out {n.val}. Its child {kids[0]} joins at the back." if len(kids) == 1 else
               f"Take out {n.val}. Its children join at the back, left before right: {kids[0]}, then {kids[1]}.")
        note = notes.get(('take', n.val), '')
        if not note and first and e['row'] == 2 and n.val == 2:
            note = "The children wait for their own row. This one isn't finished yet."
        return cap, note, KEY if ('take', n.val) in notes else 1.8 if note else 1.0
    return f"The queue is empty, so that was the last row. The answer is {e['noted'].val}.", "Every node went in once and came out once.", END


def build(level, subtitle, notes, first=False):
    sc = Scene('#513 Bottom Left Value: note the first of every row', subtitle)
    legend = [(ACTIVE, 'just taken out'), (style('window')[1], 'in the queue'), (style('good')[1], 'noted')]
    for e in trace(level):
        k = e['kind']
        styles = {i: 'muted' for i in e['done']}
        styles.update({i: 'window' for i in e['queue']})
        if e['noted']:
            styles[e['noted'].idx] = 'good'
        rings = [(e['node'].idx, ACTIVE)] if k == 'take' else []
        q = [(str(level[i]), 'good' if e['noted'] and i == e['noted'].idx else 'window') for i in e['queue']]
        cap, sub, hold = words(e, level, notes, first)
        sc.frame([QueueView(q, 'Queue'), TreeView(level, styles=styles, rings=rings)], cap, sub, hold,
                 counters={'noted': e['noted'].val if e['noted'] else '-'}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert deepest_left_child(make(level)) == deeper_half_once(make(level)) == by_depth(make(level))
    assert (by_depth(make(HARD_CHILD)), deepest_left_child(make(HARD_CHILD))) == (6, 7)
    assert (by_depth(make(HARD_ONCE)), deeper_half_once(make(HARD_ONCE))) == (8, 4)
    return [
        (build(HARD_CHILD, 'Hard example: the leftmost node of the last row is a right child.', NOTES_CHILD),
         "'Bottom left' sounds like a left child, and in both of LeetCode's examples it is one. Here the last row starts with a right child. "
         "Looking for the deepest left child, you'd answer 7. The answer is 6."),
        (build(HARD_ONCE, 'Hard example: the deeper side changes on the way down.', NOTES_ONCE),
         "Choosing the deeper half at the root and then going left passes LeetCode's examples. Here the left half is deeper, but inside it "
         "the last row is on the right. You'd answer 4. The answer is 8."),
    ]


def main():
    args = cli()
    assert trace(MAIN)[-1]['noted'].val == 7
    sc = build(MAIN, 'root = [1,2,3,4,null,5,6,null,null,7]. Which value starts the last row?', NOTES_MAIN, first=True)
    finish(sc, 513, "Watch rows 3 and 4: the 4 is as far left as you can go, but the 7 is one row deeper and replaces it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
