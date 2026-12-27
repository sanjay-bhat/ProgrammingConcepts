#!/usr/bin/env python3
"""#919 Complete Binary Tree Inserter: a queue of all the nodes that still have a free place.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The tree on the picture is read from the live nodes.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 2], [3, 4])                                          # LeetCode's only example
MAIN_ANSWER = [1, 2]

# Hard examples (interactive page only). Both first attempts pass LeetCode's example.
# Notes are keyed by (kind of step, value), or by the kind alone, and hold the frame.
# 1) Forgetting to put the new node into the queue.
HARD_FORGET = ([1, 2, 3], [4, 5, 6, 7, 8, 9])
NOTES_FORGET = {
    ('ready', None): "Two nodes with four free places. But we'll insert six values.",
    ('right', 7): "If the new nodes weren't in the queue, it'd be empty now, and the next insert would crash.",
    ('look', 8): "The next parent is a node that we've added ourselves.",
    ('done', None): "The queue never gets empty. Each insert fills one place, and brings a node with two new ones.",
}
# 2) Choosing the side of the tree that has fewer nodes.
HARD_SIDE = ([10, 20, 30, 40], [50, 60, 70, 80])
NOTES_SIDE = {
    ('kid', None): "The 20 stays in front, since its right place is free.",
    ('look', 50): "On the right of the root, there's only one node, and on the left there are two. But the row goes on under the 20.",
    ('right', 50): "On the smaller side, the 50 would go under the 30. That leaves a gap in the row.",
    ('done', None): "The order in the row decides, and not which side has fewer nodes.",
}


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right


def grow(level):
    """LeetCode's list -> linked nodes."""
    nodes = [TreeNode(v) for v in level]
    for i, node in enumerate(nodes):
        node.left, node.right = (nodes[c] if c < len(nodes) else None for c in (2 * i + 1, 2 * i + 2))
    return nodes[0]


def by_levels(root):
    out, row = [], [root]
    while row:
        out += [n.val for n in row]
        row = [c for n in row for c in (n.left, n.right) if c]
    return out


def by_place(start, inserts):
    """The slow, certain answer: a plain list of the values. The parent of place i is at (i - 1) // 2."""
    values, out = list(start), []
    for v in inserts:
        values.append(v)
        out.append(values[(len(values) - 2) // 2])
    return out


def forgetful(start, inserts):
    """The notebook's queue, but the new node never gets into it."""
    values, out = list(start), []
    free = deque(i for i in range(len(start)) if 2 * i + 2 >= len(start))
    for v in inserts:
        if not free:
            return out + ['crash']
        out.append(values[free[0]])
        values.append(v)
        if len(values) == 2 * free[0] + 3:
            free.popleft()
    return out


def smaller_side(start, inserts):
    """From the root, always go to the side with fewer nodes."""
    def size(n):
        return 0 if n is None else 1 + size(n.left) + size(n.right)
    root, out = grow(start), []
    for v in inserts:
        node = root
        while node:
            up, side = node, 'left' if size(node.left) <= size(node.right) else 'right'
            node = getattr(node, side)
        setattr(up, side, TreeNode(v))
        out.append(up.val)
    return out


def trace(start, inserts):
    events = []
    st = dict(root=None, free=(), calls=[])

    def rec(kind, val=None, **kw):
        events.append(dict(kind=kind, val=val, tree=by_levels(st['root']), free=[n.val for n in st['free']], calls=list(st['calls']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class CBTInserter:
        def __init__(self, root):
            self.root = root
            self.free = deque([root])
            st['root'], st['free'] = root, self.free             # display only
            rec('start', up=root.val)
            while self.free[0].right:
                node = self.free.popleft()
                self.free.append(node.left)
                self.free.append(node.right)
                rec('full', up=node.val, kids=(node.left.val, node.right.val))
            if self.free[0].left:
                self.free.append(self.free[0].left)
                rec('kid', up=self.free[0].val, kids=(self.free[0].left.val,))
            else:                                                # display only
                rec('ready', up=self.free[0].val)

        def insert(self, val: int) -> int:
            parent = self.free[0]
            st['calls'].append((val, None))                      # display only
            rec('look', val, up=parent.val, has_left=parent.left and parent.left.val)
            node = TreeNode(val)
            self.free.append(node)
            st['calls'][-1] = (val, parent.val)                  # display only
            if not parent.left:
                parent.left = node
                rec('left', val, up=parent.val)
            else:
                parent.right = node
                self.free.popleft()
                rec('right', val, up=parent.val)
            return parent.val

        def get_root(self):
            try:                                                 # so the last step is tied to the return line
                return self.root
            finally:
                rec('done', up=None)

    tree = CBTInserter(grow(start))
    out = [tree.insert(v) for v in inserts]
    assert out == by_place(start, inserts) and by_levels(tree.get_root()) == start + inserts
    return events


def words(e, note, seen):
    k, v, up = e['kind'], e['val'], e['up']
    new = k not in seen
    if k == 'start':
        return f"The queue starts with the root, the {up}.", note or "It'll hold all the nodes that still have room for a child, in reading order.", KEY
    if k == 'full':
        a, b = e['kids']
        return f"The {up} has two children already, so it's full. It leaves the queue, and the {a} and the {b} join.", note, KEY
    if k == 'kid':
        return f"The {up} has a left child, but no right one. The {e['kids'][0]} joins the queue as well.", note or f"The {up} stays in front, since it still has room.", KEY
    if k == 'ready':
        return f"The {up} is in front, and it has no children. So the queue is ready.", note, KEY
    if k == 'look':
        room = f"It has a left child, the {e['has_left']}, but its right place is free." if e['has_left'] is not None else "Both of its places are free."
        return f"insert({v}): the {up} is at the front of the queue. {room}", note or ("There's nothing to search for. We only look at the front." if new else ''), KEY if note or new else STEP
    if k == 'left':
        return f"The {v} goes to the left of the {up}, and joins the queue at the back. We return {up}.", note or (f"The {up} stays in front. It can get one more child." if new else ''), KEY if note or new else STEP
    if k == 'right':
        return f"The {v} goes to the right of the {up}, and joins at the back. The {up} is full and leaves. We return {up}.", note, KEY if note or new else STEP
    return "get_root() returns the root of the tree. All the rows are filled from the left, without a gap.", note or "The queue is still there, ready for the next insert.", END


def build(example, subtitle, notes=None):
    start, inserts = example
    sc = Scene('#919 Complete Binary Tree Inserter: a queue', subtitle, height=655 if example is MAIN else 735)
    notes, seen = notes or {}, set()
    legend = [(style('window')[1], 'has a free place'), (style('muted')[1], 'full'), (ACTIVE, 'new'), (style('good')[1], 'the parent')]
    size = len(start) + len(inserts)
    order, depth = [], {}

    def walk(i, d):
        if i < size:
            depth[i] = d
            walk(2 * i + 1, d + 1)
            order.append(i)
            walk(2 * i + 2, d + 1)
    walk(0, 0)
    deep = max(depth.values())
    names = [str(v) for v in start + inserts]
    pos = {names[i]: ((n + 0.5) / size, depth[i] / deep) for n, i in enumerate(order)}
    for e in trace(start, inserts):
        k, v, up = e['kind'], e['val'], e['up']
        cap, sub, hold = words(e, notes.get((k, v), ''), seen)
        seen.add(k)
        here = [str(x) for x in e['tree']]
        free = [str(x) for x in e['free']]
        looks = {x: 'window' if x in free else 'muted' for x in here}
        if k in ('look', 'left', 'right'):
            looks[str(up)] = 'good'
        if k in ('left', 'right'):
            looks[str(v)] = 'active'
        links = [(here[(i - 1) // 2], here[i]) for i in range(1, len(here))]
        joined = {(str(up), str(v)): 'active'} if k in ('left', 'right') else {}
        calls = [(f'insert({a})' + ('' if b is None else f' → {b}'), 'active' if i == len(e['calls']) - 1 and k != 'done' else 'plain') for i, (a, b) in enumerate(e['calls'])]
        sc.frame([GraphView({x: pos[x] for x in here}, links, styles=looks, edge_styles=joined, height=62 + 72 * deep),
                  QueueView([(x, looks[x]) for x in free], 'Nodes with a free place'),
                  ChipsView(calls, 'Calls', empty='(none yet)')],
                 cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert by_place(*MAIN) == forgetful(*MAIN) == smaller_side(*MAIN) == MAIN_ANSWER   # both first attempts pass LeetCode's example
    assert by_place(*HARD_FORGET) == [2, 2, 3, 3, 4, 4] and forgetful(*HARD_FORGET) == [2, 2, 3, 3, 'crash']
    assert by_place(*HARD_SIDE) == [20, 30, 30, 40] and smaller_side(*HARD_SIDE)[0] == 30
    return [
        (build(HARD_FORGET, 'Hard example: more inserts than free places at the start. CBTInserter([1,2,3]), then 4 to 9', NOTES_FORGET),
         "Hang the new node under the front one, and that's it. If you forget to put the new node into the queue, LeetCode's example still passes. "
         "Here, the queue would be empty after four inserts, and the fifth would crash."),
        (build(HARD_SIDE, 'Hard example: the left side has more nodes already. CBTInserter([10,20,30,40]), then 50, 60, 70, 80', NOTES_SIDE),
         "Start at the root, and always go to the side with fewer nodes. That passes LeetCode's example too. "
         "But here, the 50 would go under the 30, and there'd be a gap in the last row."),
    ]


def main():
    args = cli()
    sc = build(MAIN, "LeetCode's example: CBTInserter([1,2]), insert(3), insert(4), get_root()")
    finish(sc, 919, "Watch the queue. The front is always the next parent, and each new node joins at the back.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
