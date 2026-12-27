#!/usr/bin/env python3
"""#1372 Longest ZigZag Path: every step either turns, or starts a new zigzag with length 1.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, None, 1, 1, 1, None, None, 1, 1, None, 1, None, None, None, 1]      # LeetCode example 1
SAMPLES = [(MAIN, 3), ([1, 1, 1, None, 1, None, None, 1, 1, None, 1], 4), ([1], 0)]

# Hard examples (interactive page only).
# Notes are keyed by (kind of step, place in the list), or by the kind alone, and hold the frame.
# 1) Starting over with 0 when a step doesn't turn.
HARD_ZERO = [1, 2, 3, 4, None, 5, 6, None, 7, None, 8, None, 9, 10, None, None, None, None, 11, None, 12]
NOTES_ZERO = {
    'start': "Watch the left side. Its first two steps go the same way.",
    ('straight', 3): "The step from 2 to 4 is already the first one of the new zigzag. That's why it's 1 and not 0.",
    ('visit', 20): "Left, right, left, right, counted from the 2. Start over with 0 at the 4, and you'd only get 3 here.",
    ('visit', 10): "The right side has a zigzag of 3 as well. It begins at the root, so starting over plays no part in it.",
    'done': "Start over with 0, and both sides give 3.",
}
# 2) Recursion, in a tree that's one zigzag of 50,000 nodes. The drawing leaves the middle out.
STEPS = 49999
NOTES_DEEP = {
    'start': "The whole tree is one zigzag of 50,000 nodes. That's as many as the limits allow.",
    'skip': "There's never more than one node waiting. A recursive function would have one open call per level here.",
    'done': "Plain recursion stops at about 1,000 levels in Python, with a RecursionError.",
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


def one_zigzag():
    """(root, the shortened drawing): the first five nodes and the last two are drawn, and '…' stands for the rest."""
    drawing, spots = [1], [0]
    for i in range(1, 8):
        spots.append(len(drawing) + (i % 2 == 0))
        drawing += [1, None] if i % 2 else [None, 1]
    drawing[spots[5]] = '…'
    root = node = TreeNode(1, 0)
    for i in range(1, STEPS + 1):
        k = i if i <= 4 else i - STEPS + 7 if i >= STEPS - 1 else 5
        child = TreeNode(1, spots[k])
        if i % 2:
            node.left = child
        else:
            node.right = child
        node = child
    return root, drawing


def from_every_start(root):
    """The slow, certain answer: walk a zigzag from each node, once for each first direction."""
    best, todo = 0, [root]
    while todo:
        start = todo.pop()
        todo += [c for c in (start.left, start.right) if c]
        for left in (True, False):
            node, steps, go_left = start, 0, left
            while node.left if go_left else node.right:
                node = node.left if go_left else node.right
                steps, go_left = steps + 1, not go_left
            best = max(best, steps)
    return best


def over_with_zero(root):
    """First attempt 1: the same walk, but a step that doesn't turn sets the length to 0."""
    best, stack = 0, [(root.left, True, 1), (root.right, False, 1)]
    while stack:
        node, went_left, length = stack.pop()
        if node:
            best = max(best, length)
            stack += [(node.left, True, 0 if went_left else length + 1), (node.right, False, length + 1 if went_left else 0)]
    return best


def with_recursion(node):
    """First attempt 2: (longest that starts here with left, with right), worked out by a function that calls itself."""
    if node is None:
        return -1, -1, 0
    a, b = with_recursion(node.left), with_recursion(node.right)
    left, right = a[1] + 1, b[0] + 1
    return left, right, max(left, right, a[2], b[2])


def crashes(root):
    try:
        with_recursion(root)
    except RecursionError:
        return True
    return False


def trace(root, quiet=()):
    """quiet: places in the drawing whose steps aren't recorded one by one."""
    events = []
    st = dict(best=0, stack=[])

    def rec(kind, node=None, **kw):
        if node is not None and node.place in quiet:
            if events[-1]['kind'] != 'skip':
                events.append(dict(kind='skip', at=node.place, val=node.val, stack=[], best=st['best']))
            return
        events.append(dict(kind=kind, at=None if node is None else node.place, val=None if node is None else node.val,
                           stack=[(n.place, n.val, w, k) for n, w, k in st['stack']], best=st['best'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def longestZigZag(self, root) -> int:
            best = 0
            stack = [(root, True, 0)]
            st['stack'] = stack                                  # display only
            rec('start', root)

            while stack:
                node, went_left, length = stack.pop()
                best = max(best, length)
                new, st['best'] = best > st['best'], best        # display only
                rec('visit', node, length=length, new=new, leaf=not node.left and not node.right)
                if node.right:
                    stack.append((node.right, False, length + 1 if went_left else 1))
                    rec('first' if node is root else 'turn' if went_left else 'straight', node.right, side='right', by=node.place, length=stack[-1][2])
                if node.left:
                    stack.append((node.left, True, 1 if went_left else length + 1))
                    rec('first' if node is root else 'straight' if went_left else 'turn', node.left, side='left', by=node.place, length=stack[-1][2])
            try:                                                 # so the last step is tied to the return line
                return best
            finally:
                rec('done')

    return events, Solution().longestZigZag(root)


def words(e, note, seen):
    k, n = e['kind'], e.get('length')
    if k == 'start':
        return "Start at the root. No step leads to it, so the length is 0.", note or "At every other node, we'll know which way the last step went, and how long the zigzag is that ends there.", KEY
    if k == 'first':
        return f"The first step goes {e['side']}. The zigzag has length 1.", '', STEP
    if k == 'turn':
        return f"Going {e['side']} is a turn. The zigzag grows to {n:,}.", note or ("The last step went the other way." if k not in seen else ''), KEY if note else STEP if k not in seen else QUICK
    if k == 'straight':
        return (f"Going {e['side']} again is no turn. A new zigzag starts here, with length 1.",
                note or ("This step is its first one. That's why it's 1 and not 0." if k not in seen else ''), KEY if note or k not in seen else STEP)
    if k == 'visit':
        if e['new']:
            return f"Take out the top node. Its zigzag has length {n:,}, and that's the best so far.", note or ("It has no children, so it ends here." if e['leaf'] else ''), KEY if note else STEP
        return f"Take out the top node. Its zigzag has length {n:,}, so the best stays {e['best']:,}.", note or ("It has no children, so it ends here." if e['leaf'] else ''), KEY if note else QUICK
    if k == 'skip':
        return "It goes on like this for thousands of steps. We skip them.", note, KEY
    return f"Nobody is waiting any more. The longest zigzag has length {e['best']:,}.", note or f"That's {e['best']:,} steps, over {e['best'] + 1:,} nodes.", END


def build(root, drawing, subtitle, notes=None, quiet=()):
    sc = Scene('#1372 Longest ZigZag: turn, or start over with 1', subtitle, side_width=220, height=650 if drawing is MAIN else 750)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'this step'), (style('window')[1], 'waiting'), (style('good')[1], 'the zigzag that ends here')]
    up = {c: p for p, pair in TreeView.structure(drawing).items() for c in pair if c is not None}
    done = {}                                                    # place -> length, once a node was visited
    events, answer = trace(root, quiet)
    for e in events:
        k, at = e['kind'], e['at']
        note = notes.get((k, at), notes.get(k, ''))
        if k == 'visit':
            done[at] = e['length']
        looks = {i: 'muted' for i in done}
        looks.update({i: 'window' for i, *_ in e['stack']})
        tags = {**{i: f'{n:,}' for i, n in done.items()}, **{i: f'{n:,}' for i, _, _, n in e['stack']}}
        edges = {}
        if k in ('visit', 'first', 'turn', 'straight'):          # walk back up along this zigzag
            way = [at]
            for _ in range(e['length']):
                if way[-1] in up:
                    way.append(up[way[-1]])
            looks.update({i: 'good' for i in way})
            edges = {(b, a): 'good' for a, b in zip(way, way[1:])}
        if k == 'skip':
            looks[at] = 'active'
        rows = [(f"{'start' if n == 0 else 'left' if w else 'right'}, length {n:,}", 'active' if i == at else 'window') for i, _, w, n in e['stack']]
        cap, sub, hold = words(e, note, seen)
        seen.add(k)
        sc.frame(TreeView(drawing, styles=looks, labels=tags, edges=edges, rings=[] if at is None else [(at, ACTIVE)]),
                 cap, sub, hold, legend=legend, counters={'best': f"{e['best']:,}"}, side=StackView(rows, 'Waiting', empty='(nobody)'))
    return sc, answer


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, want in SAMPLES:
        assert from_every_start(grow(level)) == with_recursion(grow(level))[2] == trace(grow(level))[1] == want
    one, answer = build(grow(HARD_ZERO), HARD_ZERO, 'Hard example: 12 nodes, and the longest zigzag starts at the 2. Answer: 4.', NOTES_ZERO)
    assert answer == from_every_start(grow(HARD_ZERO)) == 4 and over_with_zero(grow(HARD_ZERO)) == 3
    root, drawing = one_zigzag()
    two, answer = build(root, drawing, 'Hard example: 50,000 nodes in one zigzag. The middle is left out.', NOTES_DEEP, quiet=(9,))
    assert drawing[9] == '…' and answer == STEPS and crashes(root)
    return [
        (one, "Start over with length 0 when a step doesn't turn. That loses the first step of the new zigzag: you'd get 3 here. The right answer is 4."),
        (two, "Write a function that calls itself for both children. That passes all three of LeetCode's examples. But this tree is 50,000 levels deep, "
              "and Python stops with a RecursionError at about 1,000. The list of waiting nodes never gets longer than one."),
    ]


def main():
    args = cli()
    sc, _ = build(grow(MAIN), MAIN, 'LeetCode example 1: root = [1,null,1,1,1,null,null,1,1,null,1,null,null,null,1]')
    finish(sc, 1372, "Watch what happens when a step goes right twice in a row. The length doesn't drop to 0, it starts again with 1.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
