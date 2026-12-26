#!/usr/bin/env python3
"""#1448 Count Good Nodes in Binary Tree: carry the largest number down each branch.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [3, 1, 4, 3, None, 1, 5]                                  # LeetCode example 1
SAMPLES = [(MAIN, 4), ([3, 3, None, 4, 2], 3), ([1], 1)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind of step, place in the list), or by the kind alone, and hold the frame.
# 1) Comparing a node with its parent only.
HARD_PARENT = [6, 2, 7, 4, 6, 5, None, None, 5, 3]
NOTES_PARENT = {
    'start': "Look at the 2 on the left. The nodes below it are all larger than 2. Are they good?",
    ('bad', 3): "Its parent is only a 2, so compared with that, it looks good. But the 6 is still above it.",
    ('bad', 8): "It's larger than its parent once more. What counts is the number we've carried down, and that's still 6.",
    ('good', 4): "It's as large as the root, and that's enough.",
    'done': "Compare each node with its parent only, and you'd count 5.",
}
# 2) Starting with 0 as the largest number so far.
HARD_NEGATIVE = [-4, -7, -2, -4, -9, -5, 0]
NOTES_NEGATIVE = {
    'start': "Nearly all the numbers are negative. The root starts with its own number, and not with 0.",
    ('good', 0): "Nothing is above it, so it has to be good. With a start value of 0, it wouldn't be.",
    ('good', 3): "It's equal to the root, and there's only a smaller number in between.",
    ('good', 6): "With a start value of 0, this would be the only good node in the whole tree.",
    'done': "Start with 0, and you'd count 1.",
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


def by_whole_way(node, above=()):
    """The slow, certain answer: compare each node with every number above it."""
    if node is None:
        return 0
    way = above + (node.val,)
    return all(v <= node.val for v in above) + by_whole_way(node.left, way) + by_whole_way(node.right, way)


def parent_only(node, parent=None):
    """First attempt 1: a node is good if it's at least as large as its parent."""
    if node is None:
        return 0
    return (parent is None or node.val >= parent) + parent_only(node.left, node.val) + parent_only(node.right, node.val)


def from_zero(node, largest=0):
    """First attempt 2: the right idea, but the largest number starts at 0."""
    if node is None:
        return 0
    largest_now = max(largest, node.val)
    return (node.val >= largest) + from_zero(node.left, largest_now) + from_zero(node.right, largest_now)


def trace(level):
    events = []
    st = dict(good=0, stack=[], seen={})

    def rec(kind, node=None, **kw):
        events.append(dict(kind=kind, at=None if node is None else node.place, val=None if node is None else node.val,
                           stack=[(n.place, n.val, m) for n, m in st['stack']], seen=dict(st['seen']), good=st['good'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def goodNodes(self, root) -> int:
            good = 0
            stack = [(root, root.val)]
            st['stack'] = stack                                  # display only
            rec('start', root)

            while stack:
                node, largest = stack.pop()
                if node.val >= largest:
                    good += 1
                    st['good'] = good                            # display only
                    st['seen'][node.place] = True                # display only
                    rec('good', node, carried=largest)
                    largest = node.val
                else:                                            # display only
                    st['seen'][node.place] = False
                    rec('bad', node, carried=largest)
                for child in (node.right, node.left):
                    if child:
                        stack.append((child, largest))
                        rec('push', child, carried=largest, by=node.place)
            try:                                                 # so the last step is tied to the return line
                return good
            finally:
                rec('done')

    root = grow(level)
    assert Solution().goodNodes(root) == by_whole_way(root)
    return events


def words(e, level, note, first):
    k, v, m = e['kind'], e['val'], e.get('carried')
    if k == 'start':
        return f"Start with the root. The largest number so far is its own, {v}.", note or "Each waiting node carries the largest number on the way to it.", KEY
    if k == 'push':
        return (f"{v} has to wait. It carries the number {m} with it.",
                "That's its own copy. What happens in the other branch can't change it." if first else '', STEP if first else QUICK)
    if k == 'good':
        if e['at'] == 0:
            return f"{v} is the root. There's nothing above it, so it's good.", note, KEY if note else STEP
        return (f"{v} is {'as large as' if v == m else 'larger than'} {m}, the largest number above it. It's good.",
                note or ("The same number is fine. Only a larger one would spoil it." if v == m else f"From here on down, the largest number is {v}."), KEY if note or v == m else STEP)
    if k == 'bad':
        return (f"{v} is smaller than {m}, the largest number above it. It isn't good.",
                note or (f"It doesn't change the number, so everything below it still has to reach {m}." if first else ''), KEY if note or first else STEP)
    return f"Nobody is waiting any more. There are {e['good']} good nodes.", note or "Each node was visited once, and needed one comparison.", END


def build(level, subtitle, notes=None):
    sc = Scene('#1448 Good Nodes: is anything above it larger?', subtitle, side_width=250)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'this step'), (style('window')[1], 'waiting'), (style('good')[1], 'good'), (style('bad')[1], 'not good')]
    for e in trace(level):
        k, at = e['kind'], e['at']
        note = notes.get((k, at), notes.get(k, ''))
        looks = {i: 'good' if ok else 'bad' for i, ok in e['seen'].items()}
        looks.update({i: 'window' for i, _, _ in e['stack']})
        carry = {i: f'carries {m}' for i, _, m in e['stack']}
        rows = [(f'node {v}, carries {m}', 'active' if i == at else 'window') for i, v, m in e['stack']]
        cap, sub, hold = words(e, level, note, k not in seen)
        seen.add(k)
        sc.frame(TreeView(level, styles=looks, labels=carry, rings=[] if at is None else [(at, ACTIVE)],
                          edges={(e['by'], at): 'active'} if k == 'push' else {}),
                 cap, sub, hold, legend=legend, counters={'good': e['good']}, side=StackView(rows, 'Waiting', empty='(nobody)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        root = grow(level)
        assert by_whole_way(root) == parent_only(root) == from_zero(root) == want
    assert by_whole_way(grow(HARD_PARENT)) == 3 and parent_only(grow(HARD_PARENT)) == 5
    assert by_whole_way(grow(HARD_NEGATIVE)) == 4 and from_zero(grow(HARD_NEGATIVE)) == 1
    return [
        (build(HARD_PARENT, 'Hard example: root = [6,2,7,4,6,5,null,null,5,3]. Answer: 3.', NOTES_PARENT),
         "Compare each node with its parent, and count it if it isn't smaller. That passes all three of LeetCode's examples. But here, a small 2 sits "
         "between the 6 and the nodes below, and hides it. You'd count 5. The right answer is 3."),
        (build(HARD_NEGATIVE, 'Hard example: root = [-4,-7,-2,-4,-9,-5,0]. Answer: 4.', NOTES_NEGATIVE),
         "Carry the largest number down, but start with 0. That passes all three of LeetCode's examples too, because there are no negative numbers in them. "
         "Here, not even the root would count, and you'd return 1. The right answer is 4."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: root = [3,1,4,3,null,1,5]')
    finish(sc, 1448, "Watch the 3 at the bottom left. Its parent is a 1, but what counts is the number that was carried down to it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
