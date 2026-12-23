#!/usr/bin/env python3
"""#510 Inorder Successor in BST II: right once and then left, or up until we come from the left.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. Each scene asks for the successor of
two or three nodes of the same tree, one after the other.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [5, 3, 6, 2, 4, None, None, 1]                          # LeetCode example 2
MAIN_ASKS = [6, 3, 4]                                          # 6 is LeetCode's question
SAMPLES = [([2, 1, 3], 1), (MAIN, 6)]
# Notes are keyed by (node asked for, step, node we're on) and hold the frame.
NOTES_MAIN = {
    (6, 'answer', 5): "6 is the largest value, so nothing comes after it. The empty parent of the root says exactly that.",
    (4, 'climb', 3): "We came up from the right, so 3 is smaller than 4. It can't be the answer.",
    (4, 'answer', 3): "This time we come up from the left, so 5 is larger. It's the first larger one on the way up.",
}

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# 1) Returning the right child itself.
HARD_DOWN = [5, 2, 14, None, None, 8, 18, 6, 11, 16, None, None, 7]
DOWN_ASKS = [5, 14]
NOTES_DOWN = {
    (5, 'right', 14): "14 is larger than 5. But is it the next one? There's something on its left, and all of that is smaller than 14.",
    (5, 'answer', 6): "If you had stopped at the right child, you'd have said 14. In the sorted row, that's five places further on.",
    (14, 'answer', 16): "The same again: the right child is 18, but 16 is hiding on its left.",
}
# 2) Looking only one or two steps up.
HARD_UP = [20, 8, 24, 4, 12, None, None, None, None, 10, 16, None, None, 14, 18]
UP_ASKS = [18, 24]
NOTES_UP = {
    (18, 'climb', 16): "18 is a right child. Somebody who only looks two steps up would now answer 12, and 12 is smaller than 18.",
    (18, 'climb', 12): "Still coming from the right, so 12 was passed long ago in the sorted row.",
    (18, 'answer', 8): "8 is the first one on this path that's a left child. All the others were right children, so all of them are smaller.",
    (24, 'answer', 20): "No parent is left, and 24 is the largest value. The same line of code returns nothing here.",
}


class Node:
    def __init__(self, val, idx):
        self.val, self.idx, self.left, self.right, self.parent = val, idx, None, None, None


def make(level):
    """{value: node} for a level-order list, with parent pointers."""
    kids = TreeView.structure(level)
    nodes = {i: Node(level[i], i) for i in kids}
    for i, (a, b) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
        for c in (a, b):
            if c is not None:
                nodes[c].parent = nodes[i]
    return {n.val: n for n in nodes.values()}


def by_sorting(level, val):
    """The slow, certain answer."""
    return min((x for x in level if x is not None and x > val), default=None)


def right_child(node):
    """First attempt 1: if there's a right child, that's the answer."""
    if node.right:
        return node.right
    while node.parent and node is node.parent.right:
        node = node.parent
    return node.parent


def two_up(node):
    """First attempt 2: the parent if we're a left child, otherwise the parent's parent."""
    if node.right:
        node = node.right
        while node.left:
            node = node.left
        return node
    if not node.parent:
        return None
    return node.parent if node is node.parent.left else node.parent.parent


def trace(level, val):
    events = []

    def rec(kind, at, **kw):
        events.append(dict(kind=kind, at=at, ask=val, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def inorderSuccessor(self, node):
            if node.right:
                rec('start', node, right=True)
                curr = node.right
                rec('right', curr)
                while curr.left:
                    curr = curr.left
                    rec('left', curr)
                try:                                           # so the step is tied to the return line
                    return curr
                finally:
                    rec('answer', curr, found=curr, case='down')
            rec('start', node, right=False)
            n = node
            while n.parent and n == n.parent.right:
                n = n.parent
                rec('climb', n)
            try:
                return n.parent
            finally:
                rec('answer', n, found=n.parent, case='up')

    got = Solution().inorderSuccessor(make(level)[val])
    assert (got.val if got else None) == by_sorting(level, val)
    return events


def words(e, notes, last):
    k, ask, v = e['kind'], e['ask'], e['at'].val
    note = notes.get((ask, k, v), '')
    if k == 'start':
        if e['right']:
            return (f"What comes after {ask}? It has a right child, so the answer is below it.",
                    f"Everything down there on the right is larger than {ask}. We want the smallest of those.", 2.2)
        return (f"What comes after {ask}? It has no right child, so the answer must be above it.",
                "Climb as long as we come up from the right.", 2.2)
    if k == 'right':
        return f"Go right once, to {v}.", note, KEY if note else 1.4
    if k == 'left':
        return f"There's a left child, so go left, to {v}.", note, KEY if note else 1.2
    if k == 'climb':
        return f"We're a right child, so climb to {v}.", note, KEY if note else 1.2
    f = e['found']
    hold = END if last else KEY if note else 1.8
    if e['case'] == 'down':
        return f"{v} has no left child, so it's the smallest one here. The answer is {v}.", note, hold
    if f is None:
        return f"{v} is the root. It has no parent, so {ask} has no successor. The answer is null.", note, hold
    return f"{v} is a left child, so its parent is the next larger node. The answer is {f.val}.", note, hold


def build(level, asks, subtitle, notes):
    sc = Scene('#510 Inorder Successor in BST II: down on the right, or up', subtitle)
    legend = [(style('window')[1], 'the node we were given'), (ACTIVE, 'where we are now'), (style('good')[1], 'the answer')]
    order = sorted(x for x in level if x is not None)
    runs = [trace(level, v) for v in asks]
    kids = TreeView.structure(level)
    side_of = {c: (p, s) for p, pair in kids.items() for s, c in enumerate(pair) if c is not None}
    for run in runs:
        path = []
        for e in run:
            k, at, ask = e['kind'], e['at'], make(level)[e['ask']]
            if at.idx not in path:
                path.append(at.idx)
            styles, edges = {}, {}
            for a, b in zip(path, path[1:]):
                p = (a, b) if side_of.get(b, (None,))[0] == a else (b, a)
                edges[p] = 'active'
            for i in path:
                styles[i] = 'muted'
            styles[ask.idx] = 'window'
            row = {order.index(ask.val): 'window'}
            rings = [(at.idx, ACTIVE)]
            if k == 'answer' and e['found']:
                styles[e['found'].idx] = 'good'
                row[order.index(e['found'].val)] = 'good'
                if e['case'] == 'up':
                    edges[(e['found'].idx, at.idx)] = 'good'
            cap, sub, hold = words(e, notes, run is runs[-1] and e is run[-1])
            answer = '?' if k != 'answer' else e['found'].val if e['found'] else 'null'
            sc.frame([ArrayView(order, styles=row, title='in order', indices=False, cell=44),
                      TreeView(level, styles=styles, edges=edges, rings=rings)],
                     cap, sub, hold, counters={'node': e['ask'], 'answer': answer}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, v in SAMPLES:                                   # both first attempts pass LeetCode's examples
        for first in (right_child, two_up):
            got = first(make(level)[v])
            assert (got.val if got else None) == by_sorting(level, v)
    assert (by_sorting(HARD_DOWN, 5), right_child(make(HARD_DOWN)[5]).val) == (6, 14)
    assert (by_sorting(HARD_UP, 18), two_up(make(HARD_UP)[18]).val) == (20, 12)
    return [
        (build(HARD_DOWN, DOWN_ASKS, 'Hard example: what comes after 5, and after 14? The right child is not always the next one.', NOTES_DOWN),
         "In LeetCode's examples, the node never has a right child. So returning the right child passes, and it's wrong as soon as something "
         "hangs on its left. For node 5 you'd answer 14. The answer is 6."),
        (build(HARD_UP, UP_ASKS, 'Hard example: what comes after 18, and after 24? The climb can be long.', NOTES_UP),
         "Looking at the parent and the parent's parent is enough for LeetCode's examples. Here, 18 sits at the end of a chain of right "
         "children, and you have to climb past 16, 12 and 8. Two steps up you'd find 12. The answer is 20."),
    ]


def main():
    args = cli()
    sc = build(MAIN, MAIN_ASKS, "LeetCode's second example asks for 6. Then the same tree again for 3 and for 4.", NOTES_MAIN)
    finish(sc, 510, "Watch the last question, the 4: coming up from the right means the parent is smaller, and coming up from the left means it's the answer.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
