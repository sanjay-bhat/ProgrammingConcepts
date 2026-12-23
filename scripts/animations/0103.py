#!/usr/bin/env python3
"""#103 Zigzag Level Order: the queue never changes direction, only where each value goes in its row.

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
# for 'place' and 'kids', (kind, round) for the rest, and replace that frame's
# second caption line (held as a KEY moment).
# 1) Both nodes of row 1 have children. Zigzagging the QUEUE (children join
#    right first, then left first) passes every sample, because only one node of
#    that row has children there. Here the last row comes out as 6 7 4 5.
HARD1 = [1, 2, 3, 4, 5, 6, 7]
HARD1_NOTES = {
    ('kids', 0): "Tempting: let 3 join before 2, so the next row comes out reversed by itself. Watch what that would break.",
    ('place', 2): "Only the row is built backwards. The queue still handed the nodes out left to right.",
    ('count', 3): "The queue reads 4 5 6 7, because 2 was taken out before 3. With 3 first it would read 6 7 4 5.",
    ('done', None): "Changing the order children join gives [6, 7, 4, 5] for the last row. The queue must stay left to right.",
}
# 2) A row fed by two different parents. Swapping each parent's two children
#    turns pairs around, not the row: 7 6 9 8 instead of 9 8 7 6.
HARD2 = [1, 2, 3, None, 4, 5, None, 6, 7, 8, 9]
HARD2_NOTES = {
    ('count', 4): "Two parents fed this row: 4 gave 6 and 7, 5 gave 8 and 9. The whole row has to be turned around.",
    ('place', 8): "7 goes in front of 6. So far, swapping each parent's two children would look exactly the same.",
    ('place', 9): "8 goes in front of 7, a node from another parent. Swapping within each pair would put it after 6.",
    ('done', None): "Swapping left and right under each parent gives [7, 6, 9, 8]: each pair is reversed, the row isn't.",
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


def zigzag_the_queue(root):
    """First attempt 1: alternate which child joins the queue first."""
    result, queue, left_to_right = [], deque([root]), True
    while queue:
        level = []
        for _ in range(len(queue)):
            node = queue.popleft()
            level.append(node.val)
            pair = (node.right, node.left) if left_to_right else (node.left, node.right)
            queue.extend(c for c in pair if c)
        result.append(level)
        left_to_right = not left_to_right
    return result


def swap_each_pair(root):
    """First attempt 2: on every other row, list each parent's right child before its left."""
    result, pairs, flip = [], [[root]], False
    while pairs:
        result.append([n.val for pair in pairs for n in (pair[::-1] if flip else pair)])
        row = [n for pair in pairs for n in pair]
        pairs = [[c for c in (n.left, n.right) if c] for n in row if n.left or n.right]
        flip = not flip
    return result


def trace(tree):
    events = []
    st = {'row_of': {}, 'queue': [], 'result': [], 'level': [], 'round': 0, 'dir': True}

    def rec(kind, **kw):
        events.append(dict(kind=kind, row_of=dict(st['row_of']), queue=[n.idx for n in st['queue']],
                           result=[list(r) for r in st['result']], level=list(st['level']),
                           round=st['round'], ltr=st['dir'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def zigzagLevelOrder(self, root) -> list[list[int]]:
            if not root:
                return []
            result, queue, left_to_right = [], deque([root]), True
            st['queue'], st['result'] = queue, result
            rec('start')
            while queue:
                level = deque()
                st['level'], st['round'], st['dir'] = level, st['round'] + 1, left_to_right
                rec('count', size=len(queue))
                for _ in range(len(queue)):
                    node = queue.popleft()
                    st['row_of'][node.idx] = st['round'] - 1
                    if left_to_right: level.append(node.val)
                    else:             level.appendleft(node.val)
                    rec('place', node=node.idx)
                    if node.left:  queue.append(node.left)
                    if node.right: queue.append(node.right)
                    if node.left or node.right:
                        rec('kids', node=node.idx, added=[c.idx for c in (node.left, node.right) if c])
                result.append(list(level))
                rec('row', row=list(level))
                left_to_right = not left_to_right
            rec('done')
            return result

    Solution().zigzagLevelOrder(make_tree(tree))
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
    k, ltr = e['kind'], e['ltr']
    if k == 'start':
        return ("Put the root in the queue. Nodes join at the back and leave from the front, always.",
                "Rows alternate: left to right, right to left, left to right...", STEP)
    if k == 'count':
        names = ', '.join(str(tree[i]) for i in e['queue'])
        way = 'left to right' if ltr else 'RIGHT TO LEFT'
        return (f"Row {e['round'] - 1} is waiting: {names}. This one should read {way}.",
                "Each value goes at the END of the row." if ltr else
                "The nodes still come out left first. Each value goes at the FRONT of the row instead.",
                STEP if ltr else KEY)
    if k == 'place':
        v, row = tree[e['node']], e['level']
        if len(row) == 1:
            return (f"Take out {v}. It's the first value in this row.", "", STEP)
        if ltr:
            return (f"Take out {v} and add it at the end of the row.", "", STEP)
        return (f"Take out {v} and put it in FRONT of {row[1]}.",
                "Adding at the front as we go leaves the row reversed, with nothing to turn around afterwards.",
                KEY if len(row) == 2 else STEP)
    if k == 'kids':
        names = ' then '.join(str(tree[c]) for c in e['added'])
        s = 's' if len(e['added']) == 1 else ''
        return (f"{names} join{s} the back of the queue: left child first, as always.",
                "The direction never touches the queue. If it did, the next row would be scrambled." if not ltr else "",
                KEY if not ltr else STEP)
    if k == 'row':
        return (f"Row {e['round'] - 1} is finished: {e['row']}. Flip the direction for the next one.", "", STEP)
    return (f"The queue is empty. Answer: {e['result']}.",
            "Every node went in once and came out once: O(n) time.", END)


def build(tree, notes=None):
    sc = Scene('#103 Zigzag Level Order: turn the row around, never the queue',
               'Each colour is a row. Blue = waiting in the queue.', height=700)
    legend = [(ACTIVE, 'just taken out'), (style('window')[1], 'in the queue')]
    for e in trace(tree):
        k = e['kind']
        styles = {i: f'region{ROW_COLOURS[r % len(ROW_COLOURS)]}' for i, r in e['row_of'].items()}
        styles.update({i: 'window' for i in e['queue']})
        rings = [(e['node'], ACTIVE)] if 'node' in e else []
        q = [(str(tree[i]), 'window') for i in e['queue']]
        mains = [QueueView(q, 'Queue', empty='(empty)')]
        busy = k in ('count', 'place', 'kids', 'row')
        colour = f'region{ROW_COLOURS[(e["round"] - 1) % len(ROW_COLOURS)]}'
        row = e['level'] if busy else []
        cell = {j: colour for j in range(len(row))}
        if k == 'place':
            cell[len(row) - 1 if e['ltr'] else 0] = 'active'
        arrow = '->' if e['ltr'] else '<-'
        mains.append(ArrayView(row or [None], cell, title=f"row {e['round'] - 1} {arrow}" if busy else 'row',
                               indices=False, cell=40))
        cap, sub, hold = words(e, tree, notes)
        mains += [TextView([f'answer so far: {e["result"]}'], size=16), TreeView(tree, styles=styles, rings=rings)]
        sc.frame(mains, cap, sub, hold,
                 counters={'direction': ('left to right' if e['ltr'] else 'right to left') if busy else '-'}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for tree, wrong, right, bad in ((HARD1, zigzag_the_queue, [4, 5, 6, 7], [6, 7, 4, 5]),
                                    (HARD2, swap_each_pair, [9, 8, 7, 6], [7, 6, 9, 8])):
        assert trace(tree)[-1]['result'][-1] == right and wrong(make_tree(tree))[-1] == bad
        assert wrong(make_tree([3, 9, 20, None, None, 15, 7])) == [[3], [20, 9], [15, 7]]      # sample passes
        assert wrong(make_tree([1])) == [[1]]
    return [(build(HARD1, HARD1_NOTES),
             "Both nodes of row 1 have children. If you zigzag the queue instead of the row, the sample still "
             "passes, but here the last row comes out as [6, 7, 4, 5] instead of [4, 5, 6, 7]."),
            (build(HARD2, HARD2_NOTES),
             "The last row has four nodes from two parents. Swapping each parent's left and right child passes the "
             "sample and gives [7, 6, 9, 8] here. The whole row has to turn around: [9, 8, 7, 6].")]


def main():
    args = cli()
    sc = build(LEVEL)
    finish(sc, 103, "Watch row 1: 9 still leaves the queue before 20, but 20 is put in front of it, "
                    "so the row reads right to left while the queue stays in its usual order.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
