#!/usr/bin/env python3
"""#426 Convert BST to Sorted Doubly Linked List: walk in order, and link each node with the one before.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

EX1 = [4, 2, 5, 1, 3]
EX2 = [2, 1, 3]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, value of the node), or by the kind, and hold the frame.
# 1) After a node comes its right child.
HARD_RIGHT = [3, 1, 9, None, 2, 6, None, None, None, 4, 7]
NOTES_RIGHT = {
    'start': "The 9 is the right child of the 3. But is it the next larger value?",
    ('down', 9): "The 9 is larger than all of these, so it has to wait. Even the 6 isn't next.",
    ('link', 4): "The value after 3 is 4. That's the leftmost node on the right side of the 3.",
    ('link', 9): "Only now does the 9 have its turn.",
    'done': "Go straight on to the right child, and you'd skip 4, 6 and 7. The list would be 1, 2, 3, 9.",
}
# 2) The value before a node is one step left, then one step right.
HARD_LEFT = [8, 2, 9, 1, 4, None, None, None, None, 3, 6, None, None, 5, 7]
NOTES_LEFT = {
    'start': "Which value comes just before the 8? Find it, and don't stop too early.",
    ('link', 4): "The 4 is one step left and one step right from the 8. But it isn't the one before it.",
    ('link', 8): "The value before 8 is 7. It's one step left, and then three steps to the right.",
    'done': "Go left once and right once, and you'd link the 8 with the 4. The 7 would lead nowhere, and 8 and 9 would get lost.",
}


class Node:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right


def make(level):
    """(root, {index in the level-order list: node})"""
    nodes = {i: Node(level[i]) for i in TreeView.structure(level)}
    for i, (a, b) in TreeView.structure(level).items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return nodes[0], nodes


def walk_right(first):
    out, x = [first.val], first.right
    while x is not first and x is not None and len(out) < 50:
        out.append(x.val)
        x = x.right
    return out


def right_child_next(level):
    """First attempt 1: down to the left only once; after that, the right child is simply next."""
    cur, stack, out = make(level)[0], [], []
    while cur:
        stack.append(cur)
        cur = cur.left
    while stack:
        node = stack.pop()
        out.append(node.val)
        if node.right:
            stack.append(node.right)
    return out


def one_step(level):
    """First attempt 2: the neighbours are one step to one side, and at most one step back."""
    nodes = make(level)[1].values()
    pairs = [((x.left.right or x.left), x) for x in nodes if x.left] + [(x, (x.right.left or x.right)) for x in nodes if x.right]
    first = min(nodes, key=lambda x: x.val)
    for a, b in pairs:
        a.next = b
    out, x = [], first
    while x is not None:
        out.append(x.val)
        x = getattr(x, 'next', None)
    return out


def trace(level):
    root, nodes = make(level)
    events = []
    st = dict(stack=[], line=[], closed=False)

    def rec(kind, node=None, **kw):
        events.append(dict(kind=kind, node=node.val if node else None, stack=[n.val for n in st['stack']],
                           line=list(st['line']), closed=st['closed'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def treeToDoublyList(self, root):
            if not root:
                return None

            stack = []
            cur = root
            first = last = None
            st['stack'] = stack                                  # display only
            rec('start')

            while cur or stack:
                path = []                                        # display only
                while cur:
                    stack.append(cur)
                    path.append(cur.val)                         # display only
                    cur = cur.left
                if path:                                         # display only
                    rec('down', stack[-len(path)], path=path)
                node = stack.pop()
                cur = node.right

                if last:
                    last.right = node
                    node.left = last
                    st['line'].append(node.val)                  # display only
                    rec('link', node, before=last.val, right=cur.val if cur else None)
                else:
                    first = node
                    st['line'].append(node.val)                  # display only
                    rec('first', node, right=cur.val if cur else None)
                last = node

            first.left = last
            last.right = first
            st['closed'] = True                                  # display only
            rec('close', first, before=last.val)
            try:                                                 # so the last step is tied to the return line
                return first
            finally:
                rec('done')

    first = Solution().treeToDoublyList(root)
    assert walk_right(first) == st['line'] == sorted(v for v in level if v is not None)
    assert first.left.right is first and all(n.left.right is n and n.right.left is n for n in nodes.values())
    return events


def words(e, notes, seen):
    k, v = e['kind'], e['node']
    note = notes.get((k, v), notes.get(k, ''))
    fresh = k not in seen
    seen.add(k)
    if k == 'done':
        return f"Return the {e['line'][0]}. The list is {', '.join(map(str, e['line']))}, and then it starts again.", note or "No new nodes. Each one only had its two pointers turned.", END
    if k == 'start':
        return "Turn this tree into a sorted circle. Each node keeps its two pointers, but they'll lead somewhere else.", note or "Left will mean \"the one before me\", and right \"the one after me\".", KEY
    if k == 'down':
        path = e['path']
        if len(path) == 1:
            return f"Go to the {v}. There's nothing on its left, so its turn comes right away.", note, KEY if note else STEP
        wait = ' and '.join(map(str, path[:-1])) if len(path) < 4 else ', '.join(map(str, path[:-2])) + f' and {path[-2]}'
        return (f"From the {v}, go left as far as you can, to the {path[-1]}. The {wait} must wait on the stack.",
                note or ("Everything on the left is smaller, so it has its turn first." if fresh else ''), KEY if note or fresh else STEP)
    then = f"On its right is the {e['right']}, so that side is next." if e.get('right') is not None else ''
    if k == 'first':
        return f"The {v} is the smallest. It's the first in the list, and nobody comes before it.", note or then or "It has nothing on its right, so the top one on the stack is next.", KEY
    if k == 'close':
        return f"The tree is used up. Link the last one, {e['before']}, with the first one, {v}.", note or "That closes the circle.", KEY
    return f"Next is the {v}. Link it with the {e['before']}, in both directions.", note or then, KEY


def build(level, subtitle, notes=None):
    sc = Scene('#426 BST to Sorted Doubly Linked List', subtitle, width=900, height=590, side_width=190)
    legend = [(ACTIVE, 'has its turn'), (style('gold')[1], 'waits on the stack'), (style('good')[1], 'in the list'), (ListView.EXTRA, 'way back (left)')]
    total, seen = sum(v is not None for v in level), set()
    for e in trace(level):
        k, line = e['kind'], e['line']
        styles = {}
        for i, v in enumerate(level):
            if v is not None:
                styles[i] = 'good' if v in line else 'gold' if v in e['stack'] else 'plain'
        now = e['node'] if k in ('first', 'link') else e['path'][-1] if k == 'down' else None
        if now is not None:
            styles[level.index(now)] = 'active'
        n = len(line)
        nxt = [i + 1 for i in range(n - 1)] + [0 if e['closed'] else None]
        back = [(i + 1, i) for i in range(n - 1)] + ([(0, n - 1)] if e['closed'] else [])
        row = ListView(line, nxt=nxt, null=False, extra=back, room=52,
                       styles={i: 'active' if v == now else 'good' for i, v in enumerate(line)})
        cap, sub, hold = words(e, notes or {}, seen)
        sc.frame([row if line else ListView([], null=False, title='The list is still empty.', room=52),
                  TreeView(level, styles=styles)],
                 cap, sub, hold, legend=legend, side=StackView([str(v) for v in e['stack']], 'Waiting'), counters={'in the list': f'{n} of {total}'})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for ex in (EX1, EX2):
        assert right_child_next(ex) == one_step(ex) == trace(ex)[-1]['line']
    assert right_child_next(HARD_RIGHT) == [1, 2, 3, 9]
    assert one_step(HARD_LEFT) == [1, 2, 3, 4, 5, 6, 7]
    return [
        (build(HARD_RIGHT, "Hard example: 4 is the next one after 3, but it's far away from it. Answer: [1,2,3,4,6,7,9].", NOTES_RIGHT),
         "Go down to the left at the start, and after each node, go straight on to its right child. In LeetCode's two examples, every right child is a leaf, so that passes. "
         "Here, the right child of 3 is 9, and you'd return [1,2,3,9]. The right answer is [1,2,3,4,6,7,9]."),
        (build(HARD_LEFT, 'Hard example: the 7 comes just before the 8, and it sits four rows below. Answer: [1,2,3,4,5,6,7,8,9].', NOTES_LEFT),
         "Skip the walk, and look for the neighbours nearby: the one before is one step left, then one step right. That's enough for LeetCode's two examples. "
         "Here, it links the 8 with the 4 instead of the 7. So nothing comes after the 7, and you'd return [1,2,3,4,5,6,7]."),
    ]


def main():
    args = cli()
    sc = build(EX1, "LeetCode's example 1: root = [4,2,5,1,3]")
    finish(sc, 426, "Watch the nodes light up in ascending order. Each one is linked only with the one before it, and at the end the circle closes.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
