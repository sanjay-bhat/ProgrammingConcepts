#!/usr/bin/env python3
"""#116 Next Right Pointers: once a row is linked, walk along it to link the row below.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

LEVEL = [1, 2, 3, 4, 5, 6, 7]          # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by (kind, node index)
# and replace that frame's second caption line (held as a KEY moment).
# 1) Four rows. Linking a node's two children, and then its two inner
#    grandchildren, covers every gap in the sample. In the middle of the last
#    row, 11 and 12 only meet at the root, and nobody links them.
HARD1 = list(range(1, 16))
HARD1_NOTES = {
    ('cross', 1): "With three rows this is the only gap between cousins, so linking 'inner grandchildren' looks like a full answer.",
    ('cross', 4): "11 and 12 share only the root, three rows up. The next pointer from 5 to 6 makes it one step anyway.",
    ('done', None): "Linking only children and inner grandchildren leaves 11 pointing at nothing. This row needed the links above it.",
}
# 2) Values that repeat. Reading row by row with a queue, and ending the row at
#    the value of its last node, passes the sample. Here the row stops early.
HARD2 = [0, 5, 5, 3, 8, 3, 8]
HARD2_NOTES = {
    ('sib', 1): "The last node of this row also holds 8. If 8 means 'end of the row', we'd stop right here.",
    ('cross', 1): "The row goes on. The end is the node with no next above it, whatever the values say.",
    ('done', None): "Ending the row at the first 8 leaves 3 → 8 and drops the other two. Compare nodes or count them, not values.",
}


class Node:
    def __init__(self, val, idx):
        self.val, self.idx = val, idx
        self.left = self.right = self.next = None


def make_tree(level):
    nodes = [Node(v, i) for i, v in enumerate(level)]
    for i, n in enumerate(nodes):
        if 2 * i + 2 < len(nodes):
            n.left, n.right = nodes[2 * i + 1], nodes[2 * i + 2]
    return nodes


def rows_of(nodes):
    """Values you read by following next from the first node of every row."""
    out, first = [], nodes[0] if nodes else None
    while first:
        row, n = [], first
        while n:
            row.append(n.val)
            n = n.next
        out.append(row)
        first = first.left
    return out


def inner_grandchildren(nodes):
    """First attempt 1: link the two children, then left.right to right.left."""
    def link(node):
        if not node or not node.left:
            return
        node.left.next = node.right
        if node.left.right:
            node.left.right.next = node.right.left
        link(node.left)
        link(node.right)
    link(nodes[0] if nodes else None)


def ends_at_value(nodes):
    """First attempt 2: a queue; the row is over at the value of its last node."""
    queue = deque(nodes[:1])
    while queue:
        row, last = list(queue), queue[-1].val
        for a, b in zip(row, row[1:]):
            if a.val == last:
                break
            a.next = b
        queue = deque(c for n in row for c in (n.left, n.right) if c)


def trace(level):
    nodes = make_tree(level)
    events = []

    def rec(kind, leftmost=None, cur=None):
        events.append(dict(kind=kind, lm=leftmost.idx if leftmost else None, cur=cur.idx if cur else None,
                           next={n.idx: n.next.idx for n in nodes if n.next}))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def connect(self, root):
            if not root: return root
            leftmost = root
            rec('start', leftmost)
            while leftmost.left:
                cur = leftmost
                rec('row', leftmost, cur)
                while cur:
                    cur.left.next  = cur.right
                    rec('sib', leftmost, cur)
                    if cur.next:
                        cur.right.next = cur.next.left
                        rec('cross', leftmost, cur)
                    else:
                        rec('last', leftmost, cur)
                    cur = cur.next
                leftmost = leftmost.left
            rec('done')
            return root

    Solution().connect(nodes[0])
    events[-1]['rows'] = rows_of(nodes)
    return events


def words(e, level, seen, notes=None):
    cap, sub, hold = _words(e, level, seen)
    if notes is not None:
        key = (e['kind'], e['cur'])
        if key in notes:
            return cap, notes[key], (END if e['kind'] == 'done' else KEY)
        if hold == KEY:
            hold = STEP
    return cap, sub, hold


def _words(e, level, seen):
    k, c = e['kind'], e['cur']
    first = k not in seen
    seen.add(k)
    v = lambda i: level[i]
    if k == 'start':
        return ("Give every node a pointer to its neighbour on the right. The last one in each row points at nothing.",
                "The root is alone in its row, so its row is already finished.", STEP)
    if k == 'row':
        if c == 0:
            return (f"Stand on {v(0)}, in a finished row, and link the row below it.",
                    "Always one row behind: we walk on links that exist to make the ones that don't.", STEP)
        return (f"This row is linked now, so start at {v(c)} and walk along it like a list.",
                "The next pointers replace the queue. Nothing else has to be remembered." if 'walk' not in seen and not seen.add('walk') else "", STEP)
    if k == 'sib':
        return (f"{v(c)}'s own children: point {v(2 * c + 1)} at {v(2 * c + 2)}.", "The easy link. Both have the same parent." if first else "", STEP)
    if k == 'cross':
        n = e['next'][c]
        return (f"{v(2 * c + 2)} and {v(2 * n + 1)} have different parents. Go from {v(c)} across to {'the other ' if v(c) == v(n) else ''}{v(n)}, then to its left child.",
                f"That's the link you can't make from {v(c)} alone, and {v(c)}'s next pointer is the bridge." if first else "", KEY if first else STEP)
    if k == 'last':
        return (f"{v(c)} is the last one in its row, so {v(2 * c + 2)} has no neighbour. Leave its next empty.", "", STEP)
    return ("The next row down has no children, so every row is linked.",
            "Each node was visited once, with two pointers and no queue: O(n) time, O(1) extra space.", END)


def layout(level):
    kids = TreeView.structure(level)
    order, depth = [], {}

    def walk(i, d):
        if i is None:
            return
        depth[i] = d
        walk(kids[i][0], d + 1)
        order.append(i)
        walk(kids[i][1], d + 1)
    walk(0, 0)
    n, deep = max(1, len(order) - 1), max(1, max(depth.values()))
    return {i: (k / n, depth[i] / deep) for k, i in enumerate(order)}


def build(level, notes=None):
    big = len(level) > 7
    sc = Scene('#116 Next Right Pointers: walk one row to link the row below',
               'Grey arrows = children. Green arrows = next pointers. Orange = the one just made.',
               height=740, side_width=210 if big else 260)
    legend = [(ACTIVE, 'cur'), (style('window')[1], 'the finished row we walk on'), (style('good')[1], 'next pointer')]
    pos, seen = layout(level), set()
    tree_edges = [(p, c) for p, cs in TreeView.structure(level).items() for c in cs if c is not None]
    for e in trace(level):
        k, c, lm, nxt = e['kind'], e['cur'], e['lm'], e['next']
        est = {(a, b): 'good' for a, b in nxt.items()}
        if k == 'sib':
            est[(2 * c + 1, 2 * c + 2)] = 'active'
        if k == 'cross':
            est[(2 * c + 2, 2 * nxt[c] + 1)] = 'active'
            est[(c, nxt[c])] = est[(nxt[c], 2 * nxt[c] + 1)] = 'window'         # the way across
        styles = {}
        if lm is not None:
            i = lm
            while i is not None:
                styles[i] = 'window'
                i = nxt.get(i)
        if k == 'done':
            styles = {i: 'good' for i in range(len(level))}
        if c is not None:
            styles[c] = 'active'
        lines, start = [], 0
        while start < len(level):
            row, i = [], start
            while i is not None:
                row.append(str(level[i]))
                i = nxt.get(i)
            lines.append(' → '.join(row) + ' → null')
            start = 2 * start + 1
        ptrs = [('leftmost', str(level[lm]) if lm is not None else '-', 'window'),
                ('cur', str(level[c]) if c is not None else '-', 'active')]
        cap, sub, hold = words(e, level, seen, notes)
        sc.frame([GraphView(pos, tree_edges + list(nxt.items()), directed=True, styles=styles, edge_styles=est,
                            text={i: str(v) for i, v in enumerate(level)}, height=280),
                  TextView(lines, title='Following next from the start of each row', size=14)],
                 cap, sub, hold, side=MapView(ptrs, 'Pointers', headers=('name', 'on')),
                 counters={'links': len(nxt)}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    want1 = [[1], [2, 3], [4, 5, 6, 7], [8, 9, 10, 11, 12, 13, 14, 15]]
    for level, wrong, right, bad in ((HARD1, inner_grandchildren, want1, [[1], [2, 3], [4, 5, 6, 7], [8, 9, 10, 11]]),
                                     (HARD2, ends_at_value, [[0], [5, 5], [3, 8, 3, 8]], [[0], [5], [3, 8]])):
        nodes = make_tree(level)
        wrong(nodes)
        assert trace(level)[-1]['rows'] == right and rows_of(nodes) == bad
        nodes = make_tree(LEVEL)                                        # the samples pass
        wrong(nodes)
        assert rows_of(nodes) == [[1], [2, 3], [4, 5, 6, 7]]
        wrong([])
    return [(build(HARD1, HARD1_NOTES),
             "Four rows. Link each node's children and its two inner grandchildren and the sample passes, but here 11 never "
             "finds 12: their only shared ancestor is the root. Walking the row above reaches it in one step."),
            (build(HARD2, HARD2_NOTES),
             "Values repeat. If a row ends when you meet the value of its last node, the sample passes, but this row "
             "stops at the first 8 and leaves two nodes out.")]


def main():
    args = cli()
    sc = build(LEVEL)
    finish(sc, 116, "Watch 5 find 6: they have different parents, so the way across is the next pointer that was made one "
                    "row higher, from 2 to 3.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
