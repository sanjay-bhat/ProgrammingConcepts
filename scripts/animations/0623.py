#!/usr/bin/env python3
"""#623 Add One Row to Tree: stop one row early, and hang two new nodes under each node there.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. Every node keeps its place from left to right, so all
that moves in the picture is what the code moves: subtrees sink by one row.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLE1 = ([4, 2, 6, 3, 1, 5], 1, 2)                            # LeetCode example 1
SAMPLE = ([4, 2, None, 3, 1], 1, 3)                             # LeetCode example 2
# Notes are keyed by (kind, value of the node) or 'done', and hold the frame.
SAMPLE_NOTES = {
    ('left', 2): "The 3 was on the left, and it stays on the left. It just sinks by one row.",
    ('right', 2): "The old 1 was on the right, so it goes on the right side of the new node.",
}

# Hard examples (interactive page only), each breaking a first attempt that passes both of LeetCode's examples.
# 1) Adding a new node only where there's an old child to push down.
HARD_EMPTY = ([7, 3, None, 1, 5, None, 2], 0, 4)
NOTES_EMPTY = {
    ('left', 1): "There's no left child to push down, but the rule says two new nodes for every node in the row.",
    ('left', 5): "The 5 has no children at all. It gets its two new nodes as well.",
    'done': "Adding new nodes only where there was a child puts in a single 0. The answer has four.",
}
# 2) Taking one node out of the queue per round, instead of the whole row.
HARD_ROWS = ([6, 2, 8, None, 4, 7, None, 3], 9, 4)
NOTES_ROWS = {
    ('take', 8): "This row has two nodes, so one round has to take out both. If it stopped after the 2, the 8 would still be in the queue.",
    ('row', 3): "Only nodes from row 3 are left. If one node per round was taken, it would hold the 8 and the 4, from two different rows.",
    'done': "Taking one node per round puts new nodes below the 8 as well, one row too high, and none below the 7.",
}


class TreeNode:
    made = 0

    def __init__(self, val=0, left=None, right=None):
        TreeNode.made += 1
        self.id, self.val, self.left, self.right = f'n{TreeNode.made}', val, left, right


def make(level):
    """The tree, with ids that are the same each time."""
    TreeNode.made = 0
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i]) for i in kids}
    for i, (a, b) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return nodes[0]


def as_list(root):
    """LeetCode's level-order list."""
    out, q = [], deque([root])
    while q:
        n = q.popleft()
        out.append(n.val if n else None)
        if n:
            q += [n.left, n.right]
    while out and out[-1] is None:
        out.pop()
    return out


def picture(root):
    """{id: (value, row, left id, right id)} from left to right."""
    out = {}

    def go(n, row):
        if n:
            go(n.left, row + 1)
            out[n.id] = (n.val, row, n.left and n.left.id, n.right and n.right.id)
            go(n.right, row + 1)
    go(root, 1)
    return out


def rebuilt(n, val, depth, row=1):
    """The statement, word by word: build the new tree from scratch (depth is at least 2)."""
    if n is None:
        return None
    if row == depth - 1:
        return TreeNode(n.val, TreeNode(val, rebuilt(n.left, val, depth, row + 2)), TreeNode(val, None, rebuilt(n.right, val, depth, row + 2)))
    return TreeNode(n.val, rebuilt(n.left, val, depth, row + 1), rebuilt(n.right, val, depth, row + 1))


def first_attempt(level, val, depth, only_where_a_child_is=False, one_per_round=False):
    root = make(level)
    queue = deque([root])
    for _ in range(depth - 2):
        for _ in range(1 if one_per_round else len(queue)):
            node = queue.popleft()
            queue += [c for c in (node.left, node.right) if c]
    for node in queue:
        if node.left or not only_where_a_child_is:
            node.left = TreeNode(val, node.left)
        if node.right or not only_where_a_child_is:
            node.right = TreeNode(val, None, node.right)
    return as_list(root)


def trace(level, val, depth):
    events = []
    st = {'row': 1, 'served': []}
    start = make(level)

    def rec(kind, node, queue, **kw):
        events.append(dict(kind=kind, node=node and (node.id, node.val), queue=[(n.id, n.val) for n in queue], tree=picture(start),
                           row=st['row'], served=list(st['served']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def addOneRow(self, root, val: int, depth: int):
            if depth == 1:
                nr = TreeNode(val)
                nr.left = root
                return nr
            queue = deque([root])
            rec('start', None, queue)
            for _ in range(depth - 2):
                for _ in range(len(queue)):
                    node = queue.popleft()
                    if node.left:  queue.append(node.left)
                    if node.right: queue.append(node.right)
                    rec('take', node, queue, kids=[c.val for c in (node.left, node.right) if c])
                st['row'] += 1
                rec('row', None, queue)
            for node in queue:
                l, r = TreeNode(val), TreeNode(val)
                l.left,  node.left  = node.left,  l
                rec('left', node, queue, new=l.id, old=l.left and l.left.val)
                r.right, node.right = node.right, r
                rec('right', node, queue, new=r.id, old=r.right and r.right.val)
                st['served'].append(node.id)
            try:                                                # so the step is tied to the return line
                return root
            finally:
                rec('done', None, [])

    got = as_list(Solution().addOneRow(start, val, depth))
    assert got == as_list(rebuilt(make(level), val, depth))
    return events, got


def words(e, val, depth, notes, seen):
    k = e['kind']
    v = e['node'][1] if e['node'] else e['row']
    note = notes.get(k if k == 'done' else (k, v))
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return f"The queue starts with row 1, which is just the root. We need row {depth - 1}.", f"That's the row above the new one. The new row goes in at depth {depth}.", STEP
    if k == 'take':
        kids = ' and '.join(map(str, e['kids']))
        put = f"put its {'child' if len(e['kids']) == 1 else 'children'} {kids} in at the back" if kids else "it has no children to put in"
        return f"Take the {v} out at the front, and {put}.", note or '', KEY if note else 1.6
    if k == 'row':
        many = len(e['queue'])
        now = f"The queue holds the whole of row {v} now, {'one node' if many == 1 else str(many) + ' nodes'}."
        return now, note or ("This is the row above the new one, so we stop here." if v == depth - 1 else "One more round."), KEY if note else 1.8
    if k in ('left', 'right'):
        if e['old'] is None:
            tail = "It has nothing below it."
        else:
            tail = f"The old {e['old']} hangs below it."
        return f"Put a new {val} on the {k} of the {v}. {tail}", note or '', KEY if note else 1.6
    return f"Finished. Row {depth} is new, and everything below it has moved down by one.", notes.get('done') or "The old nodes are the same as before. Only the pointers in one row have changed.", END


def build(case, subtitle, notes):
    level, val, depth = case
    sc = Scene('#623 Add One Row to Tree: work from the row above', subtitle, side_width=250)
    legend = [(ACTIVE, 'we are here'), (style('window')[1], 'in the queue'), (style('good')[1], 'new node')]
    events, _ = trace(level, val, depth)
    final = events[-1]['tree']
    rows = max(r for _, r, _, _ in final.values())
    x = {i: j / max(1, len(final) - 1) for j, i in enumerate(final)}
    old = set(events[0]['tree'])
    seen = set()
    for e in events:
        k, tree = e['kind'], e['tree']
        cur = e['node'][0] if e['node'] else None
        styles = {i: 'good' for i in tree if i not in old}
        styles.update({i: 'window' for i, _ in e['queue'] if i not in e['served']})
        if cur:
            styles[cur] = 'active'
        edges = [(i, c) for i, (_, _, a, b) in tree.items() for c in (a, b) if c]
        fresh = {(cur, e['new']): 'good'} if k in ('left', 'right') else {}
        pos = {i: (x[i], (r - 1) / (rows - 1)) for i, (_, r, _, _) in tree.items()}
        items = [(str(v), 'active' if i == cur else 'muted' if i in e['served'] else 'window') for i, v in e['queue']]
        cap, sub, hold = words(e, val, depth, notes, seen)
        g = GraphView(pos, edges, styles=styles, edge_styles=fresh, names={i: str(v) for i, (v, _, _, _) in tree.items()},
                      rings=[(cur, ACTIVE)] if cur else [], height=70 + 62 * (rows - 1))
        side = QueueView(items, title='Queue') if k != 'done' else MapView([('new row', str(depth), 'good'), ('new nodes', str(len(tree) - len(old)), 'good')], 'Finished', headers=('', ''))
        sc.frame(g, cap, sub, hold, side=side, counters={'val': val, 'depth': depth}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case in (SAMPLE1, SAMPLE):                              # both first attempts pass LeetCode's examples
        assert first_attempt(*case) == trace(*case)[1] == first_attempt(*case, only_where_a_child_is=True) == first_attempt(*case, one_per_round=True)
    n = None
    assert trace(*HARD_EMPTY)[1] == [7, 3, n, 1, 5, 0, 0, 0, 0, n, n, n, 2]
    assert first_attempt(*HARD_EMPTY, only_where_a_child_is=True) == [7, 3, n, 1, 5, n, 0, n, n, n, 2]
    assert trace(*HARD_ROWS)[1] == [6, 2, 8, n, 4, 7, n, 9, 9, 9, 9, 3]
    assert first_attempt(*HARD_ROWS, one_per_round=True) == [6, 2, 8, n, 4, 9, 9, 9, 9, 7, n, n, n, 3]
    return [(build(HARD_EMPTY, 'Hard example: some of the places below the row are empty.', NOTES_EMPTY),
             "It sounds right to add a new node only where there's a child to push down. That passes both of LeetCode's examples. Here it puts in one "
             "new node. The answer has four, because every node in the row above gets two."),
            (build(HARD_ROWS, 'Hard example: the rows on the way down have more than one node.', NOTES_ROWS),
             "If you take one node out of the queue per round, both of LeetCode's examples still pass, because their rows are so short. Here the queue ends "
             "up with a mix of two rows, and new nodes go below the 8 instead of the 7.")]


def main():
    args = cli()
    sc = build(SAMPLE, 'Stop one row early, and hang two new nodes under each node there.', SAMPLE_NOTES)
    finish(sc, 623, "Watch the 3 and the 1 at the bottom: each of them sinks by one row, and stays on its own side.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
