#!/usr/bin/env python3
"""#429 N-ary Tree Level Order Traversal: count the queue at the start of each round; that's one whole row.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# A tree is written as (value, [children]).
SAMPLE = (1, [(3, [(5, []), (6, [])]), (2, []), (4, [])])                                   # LeetCode example 1
SAMPLE2 = (1, [(2, []), (3, [(6, []), (7, [(11, [(14, [])])])]), (4, [(8, [(12, [])])]), (5, [(9, [(13, [])]), (10, [])])])

# The hard example (interactive page only). The values repeat. People who come from graphs add a set of
# "seen" values, which passes both samples and then throws away half of this tree.
# Notes are keyed by (kind, value taken out, round) or (kind, round), replace the second caption line and hold the frame.
HARD = (7, [(2, [(2, [])]), (5, []), (7, [(3, [(4, [])]), (2, []), (5, [])])])
NOTES = {
    ('pop', 7, 1): "One of its children is a 7 as well. A list of values you've already seen would throw that child away.",
    ('pop', 2, 2): "A 2 with a child that's also a 2. They're two different nodes, so both belong in the answer.",
    ('pop', 5, 2): "No children, and that's fine. The row goes on, because we counted three nodes.",
    ('count', 3): "The first of these came from the 2, the other three from the 7. A row can have several parents.",
    'done': "Skip values you've seen before and you'd get [[7], [2, 5]]. In a tree nothing is reached twice, so there's nothing to skip.",
}
ROW_COLOURS = [0, 2, 3, 4, 5]                   # skips region1, which is the queue's blue


class Node:
    def __init__(self, val=None, children=None):
        self.val = val
        self.children = children if children is not None else []


def make(spec):
    return Node(spec[0], [make(c) for c in spec[1]])


def by_depth(root):
    """The answer worked out another way: dive down the tree and remember the depth."""
    rows = []

    def dive(node, depth):
        if depth == len(rows):
            rows.append([])
        rows[depth].append(node.val)
        for child in node.children:
            dive(child, depth + 1)
    dive(root, 0)
    return rows


def skip_seen_values(root):
    """The first attempt with a graph habit: a set of values that have been seen."""
    rows, queue, seen = [], deque([root]), {root.val}
    while queue:
        row = []
        for _ in range(len(queue)):
            node = queue.popleft()
            row.append(node.val)
            for child in node.children:
                if child.val not in seen:
                    seen.add(child.val)
                    queue.append(child)
        rows.append(row)
    return rows


def layout(root):
    """{node: (x, y)}: leaves side by side, each parent above the middle of its children."""
    x, depth, leaves = {}, {}, [0]

    def place(node, d):
        depth[node] = d
        for child in node.children:
            place(child, d + 1)
        if node.children:
            x[node] = (x[node.children[0]] + x[node.children[-1]]) / 2
        else:
            x[node] = leaves[0]
            leaves[0] += 1
    place(root, 0)
    wide, tall = max(1, leaves[0] - 1), max(1, max(depth.values()))
    return {n: (x[n] / wide, depth[n] / tall) for n in x}


def trace(root):
    events = []
    st = {'round': 0, 'row_of': {}}

    def rec(kind, queue, level, result, **kw):
        events.append(dict(kind=kind, queue=list(queue), level=list(level), result=[list(r) for r in result],
                           round=st['round'], row_of=dict(st['row_of']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def levelOrder(self, root) -> list[list[int]]:
            if not root:
                return []
            result = []
            queue = deque([root])
            rec('start', queue, [], result)
            while queue:
                level_size = len(queue)
                st['round'] += 1                                # display only
                rec('count', queue, [], result, size=level_size)
                level = []
                for _ in range(level_size):
                    node = queue.popleft()
                    level.append(node.val)
                    st['row_of'][node] = st['round'] - 1        # display only
                    queue.extend(node.children)
                    rec('pop', queue, level, result, node=node)
                result.append(level)
                rec('row', queue, level, result)
            try:                                                # so the step is tied to the return line
                return result
            finally:
                rec('done', queue, [], result)

    assert Solution().levelOrder(root) == by_depth(root)
    return events


def words(e, notes):
    k, n = e['kind'], e['round']
    if k == 'start':
        return ("Put the root in the queue. Nodes join at the back and leave from the front.",
                "Every round of the loop will give us one row of the answer.", STEP)
    if k == 'count':
        size = e['size']
        note = (notes or {}).get((k, n))
        return (f"Round {n}. The queue holds {size} node{'s' if size > 1 else ''}, and that's this whole row.",
                note or (f"We take out exactly {size}. Children that join now have to wait for the next round." if size > 1 else
                         "We take out exactly one. Its children have to wait for the next round."),
                KEY if note or (notes is None and n == 2) else STEP)
    if k == 'pop':
        node = e['node']
        note = (notes or {}).get((k, node.val, n))
        kids = [str(c.val) for c in node.children]
        tail = (f" Its children {', '.join(kids[:-1])} and {kids[-1]} join the queue." if len(kids) > 1 else
                f" Its child {kids[0]} joins the queue." if kids else " It has no children.")
        sub = ''
        if notes is None and kids and n == 2:
            sub = "They stand behind the 2 and the 4, so they can't get into this row."
        return (f"Take out {node.val} and write it down.{tail}", note or sub, KEY if note or sub else 1.1)
    if k == 'row':
        return (f"That's all we counted. Row {n - 1} is {e['level']}.",
                "Whatever is in the queue now is the next row." if e['queue'] else "The queue is empty, so there's no next row.", 1.1)
    return ("The queue is empty, so every row is done.",
            (notes or {}).get('done') or "Every node went into the queue once and came out once.", END)


def build(spec, subtitle, notes=None):
    root = make(spec)
    pos = layout(root)
    names = {n: f'n{i}' for i, n in enumerate(pos)}
    edges = [(names[p], names[c]) for p in pos for c in p.children]
    tall = len(by_depth(root))
    sc = Scene('#429 N-ary Tree Level Order Traversal', subtitle, side_width=270)
    legend = [(ACTIVE, 'just taken out'), (style('window')[1], 'waiting in the queue')]
    for e in trace(root):
        styles = {names[n]: f'region{ROW_COLOURS[r % len(ROW_COLOURS)]}' for n, r in e['row_of'].items()}
        styles.update({names[n]: 'window' for n in e['queue']})
        tree = GraphView({names[n]: xy for n, xy in pos.items()}, edges, styles=styles, height=66 * tall + 34,
                         text={names[n]: str(n.val) for n in pos}, rings=[(names[e['node']], ACTIVE)] if e['kind'] == 'pop' else ())
        rows = [(f'row {i}', str(r), f'region{ROW_COLOURS[i % len(ROW_COLOURS)]}') for i, r in enumerate(e['result'])]
        if e['kind'] in ('count', 'pop'):
            rows.append((f'row {len(rows)}', str(e['level']), 'active'))
        cap, sub, hold = words(e, notes)
        sc.frame([QueueView([(str(n.val), 'window') for n in e['queue']], 'Queue'), tree], cap, sub, hold,
                 side=MapView(rows, 'The answer so far', headers=('row', 'values'), empty='(no rows yet)'),
                 counters={'round': e['round'] or '-'}, legend=legend)
    return sc


def hard():
    """A harder input for the interactive page (scripts/motion_build.py)."""
    for spec in (SAMPLE, SAMPLE2):                              # the shortcut passes both samples
        assert skip_seen_values(make(spec)) == by_depth(make(spec))
    assert by_depth(make(HARD)) == [[7], [2, 5, 7], [2, 3, 2, 5], [4]] and skip_seen_values(make(HARD)) == [[7], [2, 5]]
    return [(build(HARD, 'Hard example: different nodes that hold the same value.', NOTES),
             "Several nodes hold the same number. A set of values you've already seen passes both samples, but here it throws away "
             "six of the nine nodes, and gives [[7], [2, 5]].")]


def main():
    args = cli()
    sc = build(SAMPLE, 'Each colour is a finished row. Blue is waiting in the queue.')
    finish(sc, 429, "Watch round 2: the queue holds 3, 2 and 4, so exactly three nodes come out, and 5 and 6 wait behind them for round 3.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
