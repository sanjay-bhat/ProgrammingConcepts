#!/usr/bin/env python3
"""#366 Find Leaves of Binary Tree: a node's height is the round in which it falls.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 2, 3, 4, 5]                                           # LeetCode example 1
SAMPLES = [(MAIN, [[4, 5, 3], [2], [1]]), ([1], [[1]])]

# Hard examples (interactive page only). Notes are keyed by (kind of step, place in the list), or by the kind alone, and hold the frame.
# 1) Taking the levels from the bottom up.
HARD_LEVELS = [1, 2, 3, 4, 7, None, 8, None, 5, None, None, None, None, 6]
NOTES_LEVELS = {
    'start': "The 4, the 7 and the 8 are on the same level. Do they fall in the same round?",
    ('file', 3): "It has to wait for the 5, and the 5 for the 6. So it isn't its turn before round 3.",
    ('file', 4): "It's next to the 4, but it falls two rounds earlier.",
    ('file', 2): "Its neighbour, the 2, has height 3. They're on the same level, and two rounds apart.",
    'done': "Taken level by level from the bottom, the 7 and the 8 would be in the third list, together with the 4.",
}
# 2) Taking the leaves off by their value.
HARD_TWINS = [7, 5, 3, None, None, 5, 6, 8, 9]
NOTES_TWINS = {
    'start': "There are two nodes with a 5. One is a leaf, and the other one has two children.",
    ('file', 1): "This 5 falls in round 1. But the other one must not fall with it.",
    ('file', 5): "The second 5 is in another list. We never searched for a value, so they can't get mixed up.",
    'done': "Remove everything that's equal to a leaf, and the second 5 would be gone after round 1, in no list at all.",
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


def by_removing(level, by_value=False):
    """The slow, certain answer: really take the leaves off, round by round.
    First attempt 2 (by_value): take off every node with the value of a leaf."""
    root, rounds = grow(level), []

    def leaves(node):
        if not node:
            return []
        return [node] if not node.left and not node.right else leaves(node.left) + leaves(node.right)

    def without(node, gone):
        if not node or (node.val in {g.val for g in gone} if by_value else node in gone):
            return None
        node.left, node.right = without(node.left, gone), without(node.right, gone)
        return node
    while root:
        gone = leaves(root)
        rounds.append([g.val for g in gone])
        root = without(root, gone)
    return rounds


def levels_from_below(level):
    """First attempt 1: the lowest level first, then the one above it, and so on."""
    row, out = [grow(level)], []
    while row:
        out.append([n.val for n in row])
        row = [c for n in row for c in (n.left, n.right) if c]
    return out[::-1]


def same(a, b):
    """Inside a round, the order doesn't matter."""
    return [sorted(x) for x in a] == [sorted(x) for x in b]


def trace(level):
    events, calls, asking, heights, kids = [], [], [], {}, TreeView.structure(level)
    st = dict(rounds=[])

    def rec(kind, node=None, h=None):
        events.append(dict(kind=kind, at=node and node.place, val=node and node.val, h=h, calls=list(calls), heights=dict(heights),
                           rounds=[list(r) for r in st['rounds']], sides=node and [None if c is None else (level[c], heights.get(c)) for c in kids[node.place]]))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findLeaves(self, root):
            rounds = []
            st['rounds'] = rounds                                # display only
            rec('start')

            def height(node) -> int:
                if asking:                                       # display only: the parent's line is running now
                    rec('ask', asking.pop())
                if not node:
                    return -1
                calls.append(node.place)                         # display only
                if node.left or node.right:                      # display only
                    asking.append(node)
                h = 1 + max(height(node.left), height(node.right))
                if h == len(rounds):
                    rounds.append([])
                rounds[h].append(node.val)
                calls.pop()                                      # display only
                heights[node.place] = h                          # display only
                rec('file', node, h)
                return h

            height(root)
            try:                                                 # so the last step is tied to the return line
                return rounds
            finally:
                rec('done')

    assert same(Solution().findLeaves(grow(level)), by_removing(level))
    return events


def words(e, note, seen):
    k, v, h = e['kind'], e['val'], e['h']
    hold = KEY if note else STEP
    if k == 'start':
        return "We don't take anything off. We only ask each node for its height.", note or "A leaf has height 0. That's round 1, and list 0 of the answer.", KEY
    if k == 'ask':
        names = [s[0] for s in e['sides'] if s]
        who = f"its children, {names[0]} and {names[1]}" if len(names) == 2 else f"its only child, the {names[0]}"
        return f"The {v} can't tell yet. First, it asks {who}.", note or ("It has to wait until everything below it is gone." if k not in seen else ''), hold
    if k == 'file':
        a, b = e['sides']
        if a is None and b is None:
            return (f"The {v} has no children, so its height is 0. It goes into list 0.",
                    note or ("Both sides are empty. They count as minus 1, and one more is 0." if 'leaf' not in seen else ''), KEY if note or 'leaf' not in seen else STEP)
        if a and b:
            if a[1] == b[1]:
                return f"Both children of the {v} have height {a[1]}. One more makes {h}, so it goes into list {h}.", note, KEY if note or 'both' not in seen else STEP
            return (f"The children of the {v} have heights {a[1]} and {b[1]}. One more than the larger one is {h}, so it goes into list {h}.",
                    note or "The slower side decides. As long as it's there, this isn't a leaf.", KEY)
        c = a or b
        return f"The child of the {v} has height {c[1]}. One more makes {h}, so it goes into list {h}.", note, hold
    return f"Every node has told us its height. There are {len(e['rounds'])} lists.", note or "Each node was asked once, and the tree is still complete.", END


def build(level, subtitle, notes=None):
    sc = Scene('#366 Find Leaves: the height is the round', subtitle, side_width=240, height=560 if level is MAIN else 700)
    notes, seen = notes or {}, set()
    look = lambda h: f'region{(0, 3, 4, 2, 5)[h % 5]}'
    legend = [(ACTIVE, 'we are here'), (style('window')[1], 'waiting for its children')]
    total = len(by_removing(level))
    for e in trace(level):
        k, at = e['kind'], e['at']
        cap, sub, hold = words(e, notes.get((k, at), notes.get(k, '')), seen)
        seen.add(k)
        if k == 'file' and e['sides'] == [None, None]:
            seen.add('leaf')
        if k == 'file' and None not in e['sides']:
            seen.add('both')
        looks = {i: look(h) for i, h in e['heights'].items()} | {i: 'window' for i in e['calls']}
        rows = [(f'list {h}', ', '.join(map(str, e['rounds'][h])) if h < len(e['rounds']) else '', look(h) if h < len(e['rounds']) else None) for h in range(total)]
        sc.frame(TreeView(level, styles=looks, labels={i: f'height {h}' for i, h in e['heights'].items()}, rings=[] if at is None else [(at, ACTIVE)]),
                 cap, sub, hold, legend=legend, side=MapView(rows, 'Rounds', headers=('list', 'values')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, want in SAMPLES:
        assert same(by_removing(level), want) and same(by_removing(level, by_value=True), want)
    assert not same(levels_from_below(MAIN), SAMPLES[0][1])      # this one fails on LeetCode's first example already
    assert by_removing(HARD_LEVELS) == [[6, 7, 8], [5, 3], [4], [2], [1]] and levels_from_below(HARD_LEVELS) == [[6], [5], [4, 7, 8], [2, 3], [1]]
    assert by_removing(HARD_TWINS) == [[5, 8, 9, 6], [5], [3], [7]] and by_removing(HARD_TWINS, by_value=True) == [[5, 8, 9, 6], [3], [7]]
    return [
        (build(HARD_LEVELS, 'Hard example: one side of the tree is much longer. Answer: [[6,7,8],[5,3],[4],[2],[1]].', NOTES_LEVELS),
         "Take the levels of the tree from the bottom up. That sounds right, but it already puts the 3 of LeetCode's example 1 into the wrong round. "
         "Here, you'd get [[6],[5],[4,7,8],[2,3],[1]], with the 7, the 8 and the 3 in the wrong lists."),
        (build(HARD_TWINS, 'Hard example: two nodes have the same value. Answer: [[5,8,9,6],[5],[3],[7]].', NOTES_TWINS),
         "Collect the leaves, then remove every node with one of these values. That passes both of LeetCode's examples. "
         "But here, a 5 with two children has the same value as a leaf. It'd be removed in round 1, without being in any list."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: root = [1,2,3,4,5]')
    finish(sc, 366, "Watch the 3. It's right below the root, but it goes into the same list as the 4 and the 5.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
