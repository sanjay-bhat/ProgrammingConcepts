#!/usr/bin/env python3
"""#117 Next Right Pointers II: hang every child you meet on the end of a new row.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

LEVEL = [1, 2, 3, 4, 5, None, 7]       # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by (kind, node value)
# and replace that frame's second caption line (held as a KEY moment).
# 1) A neighbour with no children. To link across parents, a first attempt looks
#    at the next parent's children, and gives up if there are none.
HARD1 = [1, 2, 3, 4, 5, None, 6, 7, None, None, None, None, 8]
HARD1_NOTES = {
    ('left', 4): "7 needs a neighbour. The next parent along is 5, so a first attempt looks only at 5's children.",
    ('none', 5): "No children here. Looking one parent along finds nothing and leaves 7 alone. We just keep walking.",
    ('right', 6): "tail never left 7, so 8 goes straight after it, however many empty parents were in between.",
    ('done', None): "Checking only the next parent's children gives 7 no neighbour. It still passes LeetCode's example.",
}
# 2) Recursion that finds the right neighbour, but goes down the left side
#    first. The links it needs in the row above aren't there yet.
HARD2 = [1, 2, 3, 4, 5, 6, 7, 8, None, None, None, None, None, None, 9]
HARD2_NOTES = {
    ('right', 3): "This link, 6 to 7, is the one to watch. Recursion that goes left first makes it too late.",
    ('left', 4): "To find 8's neighbour you have to cross 5, 6 and 7. Going down the left side first, 6 doesn't point at 7 yet.",
    ('right', 7): "The whole row above was linked before we started this one, so nothing stops the walk.",
    ('done', None): "Left-first recursion leaves 8 with no neighbour. Going right first would fix it, and so does working row by row.",
}


class Node:
    def __init__(self, val, idx=None):
        self.val, self.idx = val, idx
        self.left = self.right = self.next = None


def make_tree(level):
    nodes = {i: Node(v, i) for i, v in enumerate(level) if v is not None}
    for p, (a, b) in TreeView.structure(level).items():
        nodes[p].left, nodes[p].right = nodes.get(a), nodes.get(b)
    return nodes


def rows_of(nodes):
    """Values you read by following next from the true first node of every row."""
    out, row = [], [nodes[0]] if nodes else []
    while row:
        read, n = [], row[0]
        while n:
            read.append(n.val)
            n = n.next
        out.append(read)
        row = [c for n in row for c in (n.left, n.right) if c]
    return out


def true_rows(nodes):
    out, row = [], [nodes[0]] if nodes else []
    while row:
        out.append([n.val for n in row])
        row = [c for n in row for c in (n.left, n.right) if c]
    return out


def next_parent_only(nodes):
    """First attempt 1: across parents, look only at the very next parent's children."""
    first = nodes.get(0)
    while first:
        cur, below = first, None
        while cur:
            across = (cur.next.left or cur.next.right) if cur.next else None
            if cur.left:
                cur.left.next = cur.right or across
            if cur.right:
                cur.right.next = across
            below = below or cur.left or cur.right
            cur = cur.next
        first = below


def left_side_first(nodes):
    """First attempt 2: search along all the parents, but recurse left before right."""
    def find(p):
        while p:
            if p.left or p.right:
                return p.left or p.right
            p = p.next

    def link(node):
        if not node:
            return
        if node.left:
            node.left.next = node.right or find(node.next)
        if node.right:
            node.right.next = find(node.next)
        link(node.left)
        link(node.right)
    link(nodes.get(0))


def trace(level):
    nodes = make_tree(level)
    events = []

    def rec(kind, curr=None, dummy=None, tail=None):
        row, n = [], dummy.next if dummy else None
        while n:
            row.append(n.idx)
            n = n.next
        events.append(dict(kind=kind, cur=curr.idx if curr else None, tail=tail.idx if tail else None, row=row,
                           dummy=dummy is not None, next={i: n.next.idx for i, n in nodes.items() if n.next}))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def connect(self, root: 'Node') -> 'Node':
            curr = root
            while curr:
                dummy = Node(0)
                tail = dummy
                rec('row', curr, dummy, tail)
                while curr:
                    if curr.left:
                        tail.next = curr.left
                        tail = tail.next
                        rec('left', curr, dummy, tail)
                    if curr.right:
                        tail.next = curr.right
                        tail = tail.next
                        rec('right', curr, dummy, tail)
                    elif not curr.left:
                        rec('none', curr, dummy, tail)
                    curr = curr.next
                curr = dummy.next
            rec('done')
            return root

    Solution().connect(nodes[0])
    assert rows_of(nodes) == true_rows(nodes)
    events[-1]['rows'] = rows_of(nodes)
    return events


def words(e, level, kids, seen, notes=None):
    cap, sub, hold = _words(e, level, kids, seen)
    if notes is not None:
        key = (e['kind'], level[e['cur']] if e['cur'] is not None else None)
        if key in notes:
            return cap, notes[key], (END if e['kind'] == 'done' else KEY)
        if hold == KEY:
            hold = STEP
    return cap, sub, hold


def _words(e, level, kids, seen):
    k, c, row = e['kind'], e['cur'], e['row']
    v = lambda i: level[i]
    if k == 'row':
        if c == 0:
            return (f"Walk along a finished row and collect its children. The root's row, just {v(0)}, is finished already.",
                    "Start the new row with a dummy node, so the first child can be added like any other.", KEY)
        return (f"That row is linked. Walk along it from {v(c)}, with a fresh dummy for the row below.", "", STEP)
    if k == 'none':
        first = 'none' not in seen
        seen.add('none')
        return (f"{v(c)} has no children. Add nothing, and keep walking.", "", STEP if first else QUICK * 1.6)
    if k == 'done':
        return ("The last row had no children, so the new row is empty and we stop.",
                "Every node was visited once, with three pointers and no queue: O(n) time, O(1) extra space.", END)
    new, gap = v(row[-1]), k == 'right' and kids[c][0] is None
    if len(row) == 1:
        first = 'first' not in seen
        seen.add('first')
        return (f"{v(c)}'s {k} child, {new}, is the first one in the new row. It goes after the dummy.",
                "tail moves to it. tail is always the last node added." if first else "", STEP)
    prev = v(row[-2])
    if gap:
        first = 'gap' not in seen
        seen.add('gap')
        return (f"{v(c)} has no left child, only {new}. Point {prev} at {new}.",
                "The gap doesn't matter. We never ask who the neighbour should be, we add whoever comes next." if first else "",
                KEY if first else STEP)
    if row[-2] in kids[c]:
        return (f"{v(c)}'s {k} child is {new}. Point {prev} at {new}.", "", STEP)
    return (f"{v(c)}'s {k} child is {new}. {prev} was the last one added, so point {prev} at {new}.",
            "They have different parents, and the code can't even tell." if 'cross' not in seen and not seen.add('cross') else "", STEP)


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
    sc = Scene('#117 Next Right Pointers II: hang each child on the end of a new row',
               'Grey arrows = children. Green arrows = next pointers. Orange = the one just made.',
               height=690, side_width=230)
    legend = [(ACTIVE, 'curr'), (style('window')[1], 'the finished row we walk on'), (style('good')[1], 'next pointer'),
              (style('gold')[1], 'tail, the end of the new row')]
    kids, pos, seen, walked = TreeView.structure(level), layout(level), set(), []
    tree_edges = [(p, c) for p, cs in kids.items() for c in cs if c is not None]
    for e in trace(level):
        k, c, row, nxt = e['kind'], e['cur'], e['row'], e['next']
        if k == 'row':
            walked, i = [], c
            while i is not None:
                walked.append(i)
                i = nxt.get(i)
        est = {(a, b): 'good' for a, b in nxt.items()}
        if k in ('left', 'right') and len(row) > 1:
            est[(row[-2], row[-1])] = 'active'
        styles = {i: 'window' for i in walked}
        if e['tail'] is not None:
            styles[e['tail']] = 'gold'
        if c is not None:
            styles[c] = 'active'
        if k == 'done':
            styles = {i: 'good' for i in pos}
            text = 'dummy → null'
        else:
            text = ' → '.join(['dummy'] + [str(level[i]) for i in row])
        ptrs = [('curr', str(level[c]) if c is not None else 'null', 'active'),
                ('tail', str(level[e['tail']]) if e['tail'] is not None else 'dummy', 'gold')]
        cap, sub, hold = words(e, level, kids, seen, notes)
        sc.frame([GraphView(pos, tree_edges + list(nxt.items()), directed=True, styles=styles, edge_styles=est,
                            text={i: str(level[i]) for i in pos}, height=280),
                  TextView([text], title='The new row', size=16)],
                 cap, sub, hold, side=MapView(ptrs, 'Pointers', headers=('name', 'on')),
                 counters={'links': len(nxt)}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, wrong, right, bad in (
            (HARD1, next_parent_only, [[1], [2, 3], [4, 5, 6], [7, 8]], [[1], [2, 3], [4, 5, 6], [7]]),
            (HARD2, left_side_first, [[1], [2, 3], [4, 5, 6, 7], [8, 9]], [[1], [2, 3], [4, 5, 6, 7], [8]])):
        nodes = make_tree(level)
        wrong(nodes)
        assert trace(level)[-1]['rows'] == right and rows_of(nodes) == bad
        nodes = make_tree(LEVEL)                                        # the samples pass
        wrong(nodes)
        assert rows_of(nodes) == [[1], [2, 3], [4, 5, 7]]
        wrong({})
    return [(build(HARD1, HARD1_NOTES),
             "The parent in the middle has no children. Look only at the next parent's children and LeetCode's example "
             "passes, but here 7 never finds 8."),
            (build(HARD2, HARD2_NOTES),
             "A long way between two cousins. Recursion that goes down the left side first passes LeetCode's example, but "
             "here the path from 8 to 9 isn't finished when it's needed.")]


def main():
    args = cli()
    sc = build(LEVEL)
    finish(sc, 117, "Watch 5 point at 7: node 3 has no left child, and nothing special happens. Children are added in the "
                    "order they're met.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
