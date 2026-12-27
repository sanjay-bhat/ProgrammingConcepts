#!/usr/bin/env python3
"""#314 Binary Tree Vertical Order Traversal: read line by line, and each column comes out in the right order.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The nodes are drawn in their real columns.
"""
import os
import sys
from collections import defaultdict, deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [3, 9, 8, 4, 0, 1, 7]                                     # LeetCode example 2
SAMPLES = [([3, 9, 20, None, None, 15, 7], [[9], [3, 15], [20], [7]]),
           (MAIN, [[4], [9], [3, 0, 1], [8], [7]]),
           ([1, 2, 3, 4, 10, 9, 11, None, 5, None, None, None, None, None, None, None, 6], [[4], [2, 5], [1, 10, 9, 6], [3], [11]])]

# Hard examples (interactive page only). Notes are keyed by (kind of step, value), or by the kind alone, and hold the frame.
# 1) Going down one branch first. It passes LeetCode's examples 1 and 2.
HARD_DEEP = [1, 2, 3, 4, 9, 6, 7, None, None, None, 8, None, None, None, None, None, 5]
NOTES_DEEP = {
    'start': "Watch the 8 and the 5. They belong to the left side, but they swing over into columns 1 and 2.",
    ('take', 3): "Column 1 starts with the 3. Going down the left side first, we'd have put the 8 here before it.",
    ('take', 6): "The 9 stays in front of the 6, although it's larger. It's further left, and only that counts.",
    ('take', 8): "The 8 comes from the left side, but it's lower than the 3. So it's right that it comes second.",
    ('take', 5): "The 7 was here first, because its row is higher up.",
    'done': "Going down one branch first would have given 8, 3 in column 1, and 5, 7 in column 2.",
}
# 2) Following only left children to find the first column, and only right children for the last one. It passes all three.
HARD_WIDE = [1, 2, 3, None, 7, 4, None, None, 8, 5, None, None, 9, 6]
NOTES_WIDE = {
    'start': "The left child of the root has no left child. Do the columns stop at minus 1?",
    ('take', 5): "The right side has crossed the middle. This one comes from there, and it's in column minus 1.",
    ('take', 9): "And the left side has crossed over in the other direction, into column 2.",
    ('take', 6): "Column minus 2 is a new one. Going only left from the root, we'd have stopped at minus 1.",
    'done': "With the range from minus 1 to 1, the 6 and the 9 would be missing.",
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


def squares(level):
    """{place in the list: (column, row)}. The keys go line by line, from left to right."""
    out = {0: (0, 0)}
    kids = TreeView.structure(level)
    for i in sorted(kids):
        for c, step in zip(kids[i], (-1, 1)):
            if c is not None:
                out[c] = (out[i][0] + step, out[i][1] + 1)
    return out


def by_sorting(level):
    """The slow, certain answer: sort by column, then by row, then from left to right."""
    at = squares(level)
    return [[level[i] for i in sorted(at, key=lambda i: (at[i][1], i)) if at[i][0] == c] for c in sorted({c for c, _ in at.values()})]


def branch_first(level):
    """First attempt 1: the same column lists, but filled by a recursive walk."""
    cols = defaultdict(list)

    def go(node, c):
        if node:
            cols[c].append(node.val)
            go(node.left, c - 1)
            go(node.right, c + 1)
    go(grow(level), 0)
    return [cols[c] for c in sorted(cols)]


def outer_edges(level):
    """First attempt 2: the range is as wide as the walk along the left children and the one along the right children."""
    left, right, node = 0, 0, grow(level).left
    while node:
        left, node = left - 1, node.left
    node = grow(level).right
    while node:
        right, node = right + 1, node.right
    at = squares(level)
    return [[level[i] for i in sorted(at) if at[i][0] == c] for c in range(left, right + 1)]


def trace(level):
    events = []
    st = dict(queue=(), columns={}, read=[], left=0, right=0)

    def rec(kind, node=None, column=None, **kw):
        events.append(dict(kind=kind, at=None if node is None else node.place, val=None if node is None else node.val, column=column,
                           queue=[(n.place, n.val, c) for n, c in st['queue']], columns={c: list(v) for c, v in st['columns'].items()},
                           read=list(st['read']), left=st['left'], right=st['right'],
                           kids=None if node is None else [c and c.val for c in (node.left, node.right)], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def verticalOrder(self, root):
            if not root:
                return []

            columns = defaultdict(list)
            left = right = 0
            queue = deque([(root, 0)])
            st['columns'], st['queue'] = columns, queue          # display only
            rec('start')

            while queue:
                node, column = queue.popleft()
                columns[column].append(node.val)
                st['read'].append(node.place)                    # display only
                st['left'], st['right'] = min(left, column), max(right, column)   # display only
                rec('take', node, column)
                left = min(left, column)
                right = max(right, column)
                if node.left:
                    queue.append((node.left, column - 1))
                    if not node.right:                           # display only
                        rec('kids', node, column)
                if node.right:
                    queue.append((node.right, column + 1))
                    rec('kids', node, column)
            try:                                                 # so the last step is tied to the return line
                return [columns[c] for c in range(left, right + 1)]
            finally:
                rec('done')

    assert Solution().verticalOrder(grow(level)) == by_sorting(level)
    return events


def say(c):
    """A column number for the ear."""
    return f'minus {-c}' if c < 0 else str(c)


def words(e, note, seen):
    k, v, c = e['kind'], e['val'], e['column']
    if k == 'start':
        return "The root goes into the queue, together with its column, 0.", note or "We read line by line. So higher nodes always get to their column first.", KEY
    if k == 'take':
        col = e['columns'][c]
        if len(col) == 1:
            sub = note or ("Each value goes to the end of its column's list." if k not in seen else '')
            return f"The {v} comes out of the queue. It's the first one in column {say(c)}.", sub, KEY if note else STEP
        return f"The {v} comes out, and goes to the end of column {say(c)}, behind the {col[-2]}.", note, KEY if note or len(col) == 3 else STEP
    if k == 'kids':
        a, b = e['kids']
        if a is not None and b is not None:
            return f"The children of the {v} join the queue: the {a} for column {say(c - 1)}, the {b} for column {say(c + 1)}.", note or ("One less for the left child, one more for the right one." if k not in seen else ''), STEP
        return (f"The left child of the {v} is the {a}. It joins the queue for column {say(c - 1)}." if b is None else
                f"The right child of the {v} is the {b}. It joins the queue for column {say(c + 1)}."), note, STEP
    return f"The queue is empty. Return the columns from {say(e['left'])} to {say(e['right'])}.", note or "Nothing had to be sorted.", END


def build(level, subtitle, notes=None):
    sc = Scene('#314 Vertical Order: read line by line, fill the columns', subtitle, side_width=240, height=600 if level is MAIN else 720)
    notes, seen = notes or {}, set()
    at = squares(level)
    lo, hi, deep = min(c for c, _ in at.values()), max(c for c, _ in at.values()), max(r for _, r in at.values())
    look = lambda c: f'region{(0, 2, 3, 4, 6)[(c - lo) % 5]}'       # no blue, that's the queue
    pos = {}
    for i, (c, r) in at.items():
        same = [j for j in sorted(at) if at[j] == (c, r)]        # nodes on one square are drawn next to each other
        shift = (same.index(i) - (len(same) - 1) / 2) * 0.56
        pos[str(i)] = ((c - lo + shift + 0.3) / (hi - lo + 0.6), r / deep)
    edges = [(str(i), str(c)) for i, pair in TreeView.structure(level).items() for c in pair if c is not None]
    legend = [(ACTIVE, 'just read'), (style('window')[1], 'in the queue')]
    for e in trace(level):
        k = e['kind']
        cap, sub, hold = words(e, notes.get((k, e['val']), notes.get(k, '')), seen)
        seen.add(k)
        looks = {str(i): look(at[i][0]) for i in e['read']}
        looks.update({str(i): 'window' for i, _, _ in e['queue']})
        rows = [(str(c), ', '.join(map(str, e['columns'].get(c, []))), look(c) if c in e['columns'] else None) for c in range(lo, hi + 1)]
        graph = GraphView(pos, edges, styles=looks, rings=[] if e['at'] is None else [(str(e['at']), ACTIVE)], text={str(i): str(level[i]) for i in at},
                          labels={str(i): f'col {at[i][0]}' for i in e['read']} | {str(i): f'col {c}' for i, _, c in e['queue']}, height=75 + 72 * deep)
        sc.frame([graph, QueueView([f'{v} ({c})' for _, v, c in e['queue']], 'Queue: value (column)', empty='(empty)')],
                 cap, sub, hold, legend=legend, side=MapView(rows, 'Columns', headers=('column', 'values')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, want in SAMPLES:
        assert by_sorting(level) == outer_edges(level) == want
    assert [branch_first(level) == want for level, want in SAMPLES] == [True, True, False]
    assert by_sorting(HARD_DEEP) == [[4], [2], [1, 9, 6], [3, 8], [7, 5]] and branch_first(HARD_DEEP) == [[4], [2], [1, 9, 6], [8, 3], [5, 7]]
    assert by_sorting(HARD_WIDE) == [[6], [2, 5], [1, 7, 4], [3, 8], [9]] and outer_edges(HARD_WIDE) == [[2, 5], [1, 7, 4], [3, 8]]
    return [
        (build(HARD_DEEP, 'Hard example: a deep branch of the left side swings over to the right. Answer: [[4],[2],[1,9,6],[3,8],[7,5]].', NOTES_DEEP),
         "Walk down recursively, and add each value to its column. That passes LeetCode's first two examples. "
         "But the walk finishes the left side first. Here, the 8 would get into column 1 before the 3, and the 5 into column 2 before the 7."),
        (build(HARD_WIDE, 'Hard example: both sides cross the middle. Answer: [[6],[2,5],[1,7,4],[3,8],[9]].', NOTES_WIDE),
         "Go left from the root to find the first column, and right to find the last one. That passes all three of LeetCode's examples. "
         "Here, it gives only the columns from -1 to 1. The 6 and the 9 are outside, and they'd be lost."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: root = [3,9,8,4,0,1,7]')
    finish(sc, 314, "Watch column 0. The 3, the 0 and the 1 arrive in the right order, although nobody sorts them.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
