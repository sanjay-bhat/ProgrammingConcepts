#!/usr/bin/env python3
"""#102 Level Order Traversal: count the queue at the start of each round; that's one whole level.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

LEVEL = [3, 9, 20, None, None, 15, 7]          # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by (kind, round) for
# 'count' and 'row', (kind, node index) for 'pop', and replace that frame's
# second caption line (held as a KEY moment).
# 1) Rows with holes in them. "Row k holds 2^k nodes, so take 2^k" passes every
#    LeetCode sample, then swallows row 3 into row 2 here.
HARD1 = [1, 2, 3, 4, None, None, 5, 6, 7]
HARD1_NOTES = {
    ('count', 2): "Two nodes, as a full tree would have. 'Take 1, then 2, then 4' still looks right.",
    ('count', 3): "Only 2 here, not 4: 2 has no right child and 3 has no left child. Count the queue, don't guess.",
    ('pop', 3): "6 and 7 are in the queue now. 'Take 4 nodes for this row' would pull them in too.",
    ('row', 3): "Taking 4 would have saved [4, 5, 6, 7]: two rows glued together.",
    ('done', None): "Taking 1, 2, 4 nodes gives [[1], [2, 3], [4, 5, 6, 7]]. A tree with gaps has shorter rows.",
}
# 2) Repeated values. Keeping each node's row in a dict keyed by node.val passes
#    the samples (all values differ), then lets one 8 overwrite another 8's row.
HARD2 = [5, 8, 8, 8, None, 3, 6]
HARD2_NOTES = {
    ('count', 2): "Two different nodes, both holding 8. Only the queue tells them apart; their values can't.",
    ('pop', 1): "This child is a third 8. A dict of 'value to row' would now say 8 is in row 2, for all of them.",
    ('pop', 2): "It's still counted in this round, so it lands in row 1. The dict would have moved it to row 2.",
    ('done', None): "Rows stored by value give [[5], [8], [8, 8], [3, 6]]. Rows counted from the queue can't mix nodes up.",
}


def take_powers_of_two(root):
    """First attempt 1: assume row k is full, so it holds 2**k nodes."""
    result, queue, k = [], deque([root] if root else []), 0
    while queue:
        level = []
        while queue and len(level) < 2 ** k:
            node = queue.popleft()
            level.append(node.val)
            queue.extend(c for c in (node.left, node.right) if c)
        result.append(level)
        k += 1
    return result


def row_by_value(root):
    """First attempt 2: remember each node's row in a dict keyed by its value."""
    if not root:
        return []
    result, queue, row = [], deque([root]), {root.val: 0}
    while queue:
        node = queue.popleft()
        if row[node.val] == len(result):
            result.append([])
        result[row[node.val]].append(node.val)
        for c in (node.left, node.right):
            if c:
                row[c.val] = row[node.val] + 1
                queue.append(c)
    return result


ROW_COLOURS = [0, 2, 3, 4, 5]                  # skips region1, which is the queue's blue


class TreeNode:
    def __init__(self, val, idx):
        self.val, self.idx, self.left, self.right = val, idx, None, None


def make_tree(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (l, r) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(l), nodes.get(r)
    return nodes[0]


def trace(level):
    events = []
    st = {'row_of': {}, 'queue': [], 'result': [], 'level': [], 'round': 0}

    def rec(kind, **kw):
        events.append(dict(kind=kind, row_of=dict(st['row_of']), queue=list(st['queue']),
                           result=[list(r) for r in st['result']], level=list(st['level']),
                           round=st['round'], **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def levelOrder(self, root) -> list[list[int]]:
            if not root:
                return []
            result, queue = [], deque([root])
            st['queue'], st['result'] = queue, result
            while queue:
                level = []
                st['level'] = level
                st['round'] += 1
                rec('count', size=len(queue))
                for _ in range(len(queue)):
                    node = queue.popleft()
                    level.append(node.val)
                    st['row_of'][node.idx] = st['round'] - 1
                    added = [c.idx for c in (node.left, node.right) if c]
                    if node.left:  queue.append(node.left)
                    if node.right: queue.append(node.right)
                    rec('pop', node=node.idx, added=added)
                result.append(level)
                rec('row', row=list(level))
            return result

    rec('start')
    ans = Solution().levelOrder(make_tree(level))
    rec('done', ans=ans)
    return events


def words(e, LEVEL, notes=None):
    cap, sub, hold = _words(e, LEVEL)
    if notes is not None:
        key = (e['kind'], {'pop': e.get('node'), 'done': None}.get(e['kind'], e['round']))
        if key in notes:
            return cap, notes[key], (END if e['kind'] == 'done' else KEY)
        if hold == KEY:
            hold = STEP                    # pause only where a note says why
    return cap, sub, hold


def _words(e, LEVEL):
    k = e['kind']
    v = lambda i: LEVEL[i]
    if k == 'start':
        return ("Put the root in the queue. Join at the back, leave from the front.",
                "Each round of the loop will produce one row of the answer.", STEP)
    if k == 'count':
        names = ', '.join(str(n.val) for n in e['queue'])
        hold = KEY if e['round'] == 2 else STEP
        return (f"Round {e['round']}: the queue holds {e['size']} node{'s' if e['size'] > 1 else ''} ({names}). That's this whole row.",
                f"Take out exactly {e['size']}. Children added from now on wait for the next round.", hold)
    if k == 'pop':
        kids = ' and '.join(str(LEVEL[c]) for c in e['added'])
        tail = f" {kids} join{'s' if len(e['added']) == 1 else ''} the back of the queue." if e['added'] else " It has no children."
        return (f"Take out {v(e['node'])} and add it to the current row.{tail}",
                "" if not e['added'] or e['round'] != 2 else
                "They're behind everything from this row, so they can't sneak into it." if len(e['added']) == 2 else
                "It's behind everything from this row, so it can't sneak into it.",
                KEY if e['added'] and e['round'] == 2 else STEP)
    if k == 'row':
        return (f"Took out {len(e['row'])}, as counted. Save row {e['round'] - 1}: {e['row']}.", "", STEP)
    return (f"The queue is empty. Answer: {e['ans']}.",
            "Every node went in once and came out once: O(n).", END)


def build(LEVEL, notes=None):
    sc = Scene('#102 Level Order: one queue, one row per round',
               'Each colour is a finished row. Blue outline = waiting in the queue.')
    legend = [(ACTIVE, 'just taken out'), (style('window')[1], 'in the queue')]
    for e in trace(LEVEL):
        styles = {i: f'region{ROW_COLOURS[r % len(ROW_COLOURS)]}' for i, r in e['row_of'].items()}
        styles.update({n.idx: 'window' for n in e['queue']})
        rings = []
        if e['kind'] == 'pop':
            rings = [(e['node'], ACTIVE)]
        q = [(str(n.val), 'window') for n in e['queue']]
        lines = [f'answer so far: {e["result"]}']
        if e['kind'] in ('count', 'pop'):
            lines.append((f'current row:   {e["level"]}', 'active'))
        cap, sub, hold = words(e, LEVEL, notes)
        sc.frame([QueueView(q, 'Queue', empty='(empty)'), TextView(lines, size=16),
                  TreeView(LEVEL, styles=styles, rings=rings)],
                 cap, sub, hold, counters={'round': e['round'] or '-'}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, wrong, right, bad in (
            (HARD1, take_powers_of_two, [[1], [2, 3], [4, 5], [6, 7]], [[1], [2, 3], [4, 5, 6, 7]]),
            (HARD2, row_by_value, [[5], [8, 8], [8, 3, 6]], [[5], [8], [8, 8], [3, 6]])):
        assert trace(level)[-1]['ans'] == right and wrong(make_tree(level)) == bad
        assert wrong(make_tree([3, 9, 20, None, None, 15, 7])) == [[3], [9, 20], [15, 7]]   # sample passes
    return [(build(HARD1, HARD1_NOTES),
             "A tree with gaps: rows of 1, 2, 2 and 2 nodes. Assume row k holds 2^k nodes and the samples pass, "
             "but here round 3 would take four and glue two rows together."),
            (build(HARD2, HARD2_NOTES),
             "Three nodes hold the same value, 8. Remember each node's row by its value and the deepest 8 "
             "overwrites the others; counting the queue never has to look at values.")]


def main():
    args = cli()
    sc = build(LEVEL)
    finish(sc, 102, "Watch round 2 start: the queue holds 9 and 20, so exactly two come out, "
                    "and 15 and 7 join behind them for round 3 instead of sneaking into row 1.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
