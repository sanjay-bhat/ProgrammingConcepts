#!/usr/bin/env python3
"""#107 Level Order Traversal II: read the rows top-down as usual, then turn the list of rows over once.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

LEVEL = [3, 9, 20, None, None, 15, 7]          # LeetCode example 1
ROW_COLOURS = [0, 2, 3, 4, 5]                  # skips region1, which is the queue's blue

# Hard examples (interactive page only). Notes are keyed by (kind, node index)
# for 'take', (kind, round) for the rest, and replace that frame's second
# caption line (held as a KEY moment).
# 1) A deep left side and a shallower right side. Walking down the tree and
#    adding each value to the newest row passes every sample, because there the
#    newest row is always the right one. Here 2 and 7 land in the bottom row.
HARD1 = [5, 8, 2, 1, None, None, 7, 4]
HARD1_NOTES = {
    ('count', 2): "A walk that dives down the left side reaches 1 and 4 before it ever sees 2. The queue meets 2 right after 8.",
    ('take', 6): "7 is in the same row as 1, even though they're far apart. A diving walk comes back up to it much later.",
    ('done', None): "Adding each value to 'the newest row' while diving gives [[4, 2, 7], [1], [8], [5]].",
}
# 2) A row in the middle that isn't full. Cutting the values into groups of
#    1, 2, 4, 8 passes every sample, and gives the wrong rows here.
HARD2 = [6, 4, 9, None, 2, 8, None, 1, 3, 7, 5]
HARD2_NOTES = {
    ('count', 3): "A full tree would have four nodes here. This one has two, so the row has to be counted, not assumed.",
    ('count', 4): "Four this time. The queue's length is always right, whatever is missing higher up.",
    ('done', None): "Assuming rows of 1, 2, 4 and 8 gives [[7, 5], [2, 8, 1, 3], [4, 9], [6]].",
}


class TreeNode:
    def __init__(self, val, idx):
        self.val, self.idx, self.left, self.right = val, idx, None, None


def make_tree(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (l, r) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(l), nodes.get(r)
    return nodes[0]


def newest_row(root):
    """First attempt 1: dive down the tree; open a row on reaching a new depth, then add to the newest row."""
    rows = []

    def dive(node, depth):
        if not node:
            return
        if depth == len(rows):
            rows.insert(0, [])
        rows[0].append(node.val)
        dive(node.left, depth + 1)
        dive(node.right, depth + 1)
    dive(root, 0)
    return rows


def full_rows(root):
    """First attempt 2: list every value row by row, then cut it into groups of 1, 2, 4, 8..."""
    order, queue = [], deque([root])
    while queue:
        node = queue.popleft()
        order.append(node.val)
        queue.extend(c for c in (node.left, node.right) if c)
    rows, size = [], 1
    while order:
        rows.append(order[:size])
        order, size = order[size:], size * 2
    return rows[::-1]


def trace(tree):
    events = []
    st = {'row_of': {}, 'queue': [], 'result': [], 'level': [], 'round': 0}

    def rec(kind, **kw):
        events.append(dict(kind=kind, row_of=dict(st['row_of']), queue=[n.idx for n in st['queue']],
                           result=[list(r) for r in st['result']], level=list(st['level']), round=st['round'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def levelOrderBottom(self, root) -> list[list[int]]:
            if not root: return []
            result, queue = [], deque([root])
            st['queue'], st['result'] = queue, result
            rec('start')
            while queue:
                level = []
                st['level'], st['round'] = level, st['round'] + 1
                rec('count')
                for _ in range(len(queue)):
                    node = queue.popleft()
                    level.append(node.val)
                    st['row_of'][node.idx] = st['round'] - 1
                    rec('take', node=node.idx)
                    if node.left:  queue.append(node.left)
                    if node.right: queue.append(node.right)
                    if node.left or node.right:
                        rec('kids', node=node.idx, added=[c.idx for c in (node.left, node.right) if c])
                result.append(level)
                rec('row')
            rec('empty')
            rec('done', ans=result[::-1])
            return result[::-1]

    Solution().levelOrderBottom(make_tree(tree))
    return events


def words(e, tree, notes=None):
    cap, sub, hold = _words(e, tree)
    if notes is not None:
        key = (e['kind'], e['node'] if 'node' in e else None if e['kind'] == 'done' else e['round'])
        if key in notes:
            return cap, notes[key], (END if e['kind'] == 'done' else KEY)
        if hold == KEY:
            hold = STEP
    return cap, sub, hold


def _words(e, tree):
    k = e['kind']
    if k == 'start':
        return ("We want the bottom row first, but a tree can only be read from the top.",
                "So read it top-down with a queue, and sort out the order of the rows at the end.", STEP)
    if k == 'count':
        names, n = ', '.join(str(tree[i]) for i in e['queue']), len(e['queue'])
        return (f"The queue holds exactly one row: {names}. Take out {n} node{'' if n == 1 else 's'}.",
                "Count them now, because their children are about to join the same queue." if e['round'] == 2 else "", STEP)
    if k == 'take':
        return (f"Take out {tree[e['node']]} and add it to this row.", "", STEP)
    if k == 'kids':
        names = ' and '.join(str(tree[c]) for c in e['added'])
        return (f"{names} join{'s' if len(e['added']) == 1 else ''} the back of the queue, for the next row.", "", STEP)
    if k == 'row':
        return (f"Row {e['round'] - 1} is finished: {e['level']}. Add it to the end of the list.", "", STEP)
    if k == 'empty':
        return ("The queue is empty. The rows were collected from the top of the tree to the bottom.",
                "That's the ordinary level order, and it's upside down for this question. What's left to do?", KEY)
    return (f"Turn the list of rows over: {e['ans']}.",
            "Only the rows change places. Inside each row the values still read left to right.", END)


def build(tree, notes=None):
    sc = Scene('#107 Level Order II: read top-down, then turn the rows over',
               'Each colour is a row. Blue = waiting in the queue.', height=700)
    legend = [(ACTIVE, 'just taken out'), (style('window')[1], 'in the queue')]
    for e in trace(tree):
        k = e['kind']
        colour = lambda r: f'region{ROW_COLOURS[r % len(ROW_COLOURS)]}'
        styles = {i: colour(r) for i, r in e['row_of'].items()}
        styles.update({i: 'window' for i in e['queue']})
        rings = [(e['node'], ACTIVE)] if 'node' in e else []
        busy = k in ('count', 'take', 'kids', 'row')
        row = e['level'] if busy else []
        cell = {j: colour(e['round'] - 1) for j in range(len(row))}
        if k == 'take':
            cell[len(row) - 1] = 'active'
        mains = [QueueView([(str(tree[i]), 'window') for i in e['queue']], 'Queue', empty='(empty)'),
                 ArrayView(row or [None], cell, title=f"row {e['round'] - 1}" if busy else 'row  ', indices=False, cell=40),
                 TreeView(tree, styles=styles, rings=rings)]
        rows = [(f'row {j}', str(r), colour(j)) for j, r in enumerate(e['result'])]
        if k == 'done':
            rows = rows[::-1]
        side = MapView(rows, 'Answer, turned over' if k == 'done' else 'Rows collected so far',
                       headers=('', 'read from the top'), empty='(none yet)')
        cap, sub, hold = words(e, tree, notes)
        sc.frame(mains, cap, sub, hold, side=side, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for tree, wrong, right, bad in (
            (HARD1, newest_row, [[4], [1, 7], [8, 2], [5]], [[4, 2, 7], [1], [8], [5]]),
            (HARD2, full_rows, [[1, 3, 7, 5], [2, 8], [4, 9], [6]], [[7, 5], [2, 8, 1, 3], [4, 9], [6]])):
        assert trace(tree)[-1]['ans'] == right and wrong(make_tree(tree)) == bad
        assert wrong(make_tree(LEVEL)) == [[15, 7], [9, 20], [3]] and wrong(make_tree([1])) == [[1]]     # samples pass
    return [(build(HARD1, HARD1_NOTES),
             "The left side goes deeper than the right. Dive down the tree adding each value to the newest row and the "
             "sample passes, but here 2 and 7 end up in the bottom row with 4."),
            (build(HARD2, HARD2_NOTES),
             "The third row has only two nodes. Assume rows of 1, 2, 4 and 8 and the sample passes, but here two "
             "different rows get mixed together. Counting the queue is what keeps them apart.")]


def main():
    args = cli()
    sc = build(LEVEL)
    finish(sc, 107, "Watch the list of rows on the right: it fills up from the top of the tree down, and one flip at "
                    "the very end puts the bottom row first.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
