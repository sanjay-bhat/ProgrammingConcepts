#!/usr/bin/env python3
"""#449 Serialize and Deserialize BST: write only the values, and find each one's place again with a stack.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. While the text is read back, only the nodes that exist so far are drawn.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = [6, 2, 8, 1, 4, 7, 9]                                     # LeetCode's examples are [2,1,3] and the empty tree
SAMPLES = [[2, 1, 3], []]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, value), or by the kind alone, and hold the frame.
# 1) Writing the values in sorted order, and rebuilding the tree from the middle.
HARD_SHAPE = [9, 1, None, None, 7, 3, 8, None, 5]
NOTES_SHAPE = {
    'start': "This tree is far from balanced. The text has to keep that shape, and not only the values.",
    'sent': "Sorted, the text would be 1 3 5 7 8 9, for this tree and for every other one with these values.",
    ('right', 7): "Only the order of the text tells us this. A sorted list wouldn't.",
    ('right', 8): "The 5 and the 7 came off. The 3 was gone already, because the 5 had passed it.",
    'done': "Rebuilt from the middle of the sorted values, the root would be the 7 or the 5, and not the 9.",
}
# 2) Writing the values without anything between them.
HARD_DIGITS = [30, 20, 100, 10, 25, None, 1000, 5]
NOTES_DIGITS = {
    'start': "Now the values have different lengths, from one digit to four.",
    'sent': "Without the spaces, this would be 3020105251001000. Where does one value end?",
    ('right', 25): "Three nodes are smaller. The 20 comes off last, so it's the parent.",
    ('right', 1000): "Without the spaces, the text would end with 1001000. Nobody could tell that these are two values.",
    'done': "Read digit by digit, the text would give 16 nodes, and the largest value would be a 5.",
}


class TreeNode:
    def __init__(self, x):
        self.val = x
        self.left = None
        self.right = None


def grow(level):
    """LeetCode's list -> linked nodes."""
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i]) for i in kids}
    for i, (a, b) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return nodes.get(0)


def shape(node):
    """The whole tree as nested tuples, to compare two of them."""
    return node and (node.val, shape(node.left), shape(node.right))


def in_order(node):
    return [] if node is None else in_order(node.left) + [node.val] + in_order(node.right)


def from_sorted(level):
    """First attempt 1: write the values in sorted order, and rebuild from the middle."""
    def middle(vals):
        if not vals:
            return None
        m = len(vals) // 2
        node = TreeNode(vals[m])
        node.left, node.right = middle(vals[:m]), middle(vals[m + 1:])
        return node
    return middle(in_order(grow(level)))


def insert_all(vals):
    """The slow, certain way to read: put one value after the other into a search tree, always starting at the root."""
    root = None
    for v in vals:
        new = TreeNode(v)
        if root is None:
            root = new
            continue
        node = root
        while True:
            side = 'left' if v < node.val else 'right'
            if getattr(node, side) is None:
                setattr(node, side, new)
                break
            node = getattr(node, side)
    return root


def without_spaces(level):
    """First attempt 2: the values in the right order, but with nothing between them. So each digit is read as a value."""
    text = ''.join(plain_text(grow(level)))
    return insert_all([int(ch) for ch in text])


def plain_text(node):
    return [] if node is None else [str(node.val)] + plain_text(node.left) + plain_text(node.right)


def trace(level):
    events = []
    st = dict(phase='write', text=[], stack=(), placed=[], used=0, parent={})

    def rec(kind, val=None, **kw):
        stack = [n and n.val for n in st['stack']]
        events.append(dict(kind=kind, val=val, phase=st['phase'], text=list(st['text']), stack=stack, placed=list(st['placed']), used=st['used'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Codec:
        def serialize(self, root) -> str:
            values = []
            stack = [root]
            st['text'], st['stack'] = values, stack              # display only
            rec('start')
            while stack:
                node = stack.pop()
                if not node:
                    continue
                values.append(str(node.val))
                stack.append(node.right)
                stack.append(node.left)
                rec('write', node.val, kids=[c and c.val for c in (node.left, node.right)])
            st['stack'] = ()                                     # display only
            try:                                                 # so the last step is tied to the return line
                return ' '.join(values)
            finally:
                st['phase'] = 'sent'
                rec('sent')

        def deserialize(self, data: str):
            root = None
            waiting = []
            st['phase'], st['stack'] = 'read', waiting           # display only
            for word in data.split():
                node = TreeNode(int(word))
                st['used'] += 1                                  # display only
                parent = None
                off = []                                         # display only
                while waiting and waiting[-1].val < node.val:
                    parent = waiting.pop()
                    off.append(parent.val)                       # display only
                    rec('off', node.val, off=list(off))
                if parent:
                    parent.right = node
                    st['placed'].append(node.val)                # display only
                    rec('right', node.val, up=parent.val, off=off)
                elif waiting:
                    waiting[-1].left = node
                    st['placed'].append(node.val)                # display only
                    rec('left', node.val, up=waiting[-1].val)
                else:
                    root = node
                    st['placed'].append(node.val)                # display only
                    rec('root', node.val)
                waiting.append(node)
            try:                                                 # so the last step is tied to the return line
                return root
            finally:
                rec('done')

    codec, tree = Codec(), grow(level)
    text = codec.serialize(tree)
    back = codec.deserialize(text)
    assert shape(back) == shape(tree) == shape(insert_all(map(int, text.split())))
    return events


def words(e, note, seen):
    k, v = e['kind'], e['val']
    hold = KEY if note else STEP
    if k == 'start':
        return "First, we write the tree down. Each node comes before its two sides.", note or "We write only the values. An empty place leaves no mark.", KEY
    if k == 'write':
        a, b = e['kids']
        if a is None and b is None:
            return f"Write the {v}. There's nothing below it.", note, hold
        nxt = f"Its left side is next, and the {b} has to wait." if a is not None and b is not None else f"Its left side is next, with the {a}." if b is None else f"There's nothing on its left, so the {b} is next."
        return f"Write the {v}. {nxt}", note, hold
    if k == 'sent':
        return "This text is all that we send. The picture of the tree is gone.", note or "Can we get the same tree back? Remember: smaller is on the left, larger is on the right.", KEY
    if k == 'root':
        return f"Read the {v}. It's the first value, so it's the root.", note or "It goes onto the stack, because it's still waiting for its right side.", KEY
    if k == 'left':
        return f"Read the {v}. It's smaller than the {e['up']}, so it goes to the left of it.", note or ("Nothing comes off the stack. Every node there can still get a right child." if k not in seen else ''), KEY if note or k not in seen else STEP
    if k == 'off':
        first = len(e['off']) == 1
        cap = f"Read the {v}. It's larger than the {e['off'][-1]}, so the {e['off'][-1]} comes off." if first else f"It's larger than the {e['off'][-1]} as well. That one comes off, too."
        return cap, note or ("Nothing can hang under it any more. We have to go further up." if k not in seen else ''), STEP
    if k == 'right':
        top = e['stack'][-1] if e['stack'] else None
        why = f"The {top} is larger, so we stop there." if top is not None else "The stack is empty now."
        return f"The last one we took off is the parent. So the {v} goes to the right of the {e['up']}.", note or why, KEY
    return "All the values are used up, and the tree is back.", note or "It has the same shape, although we never wrote down an empty place.", END


def build(level, subtitle, notes=None):
    sc = Scene('#449 Serialize and Deserialize BST: only the values', subtitle, side_width=210, height=620 if level is MAIN else 720)
    notes, seen = notes or {}, set()
    kids = TreeView.structure(level)
    order, depth = [], {}

    def walk(i, d):
        if i is not None:
            depth[i] = d
            walk(kids[i][0], d + 1)
            order.append(i)
            walk(kids[i][1], d + 1)
    walk(0, 0)
    deep = max(depth.values())
    pos = {str(level[i]): (n / (len(order) - 1), depth[i] / deep) for n, i in enumerate(order)}
    links = [(str(level[i]), str(level[c])) for i, pair in kids.items() for c in pair if c is not None]
    legend = [(ACTIVE, 'this value'), (style('good')[1], 'finished'), (style('window')[1], 'on the stack')]
    for e in trace(level):
        k, v = e['kind'], e['val']
        cap, sub, hold = words(e, notes.get((k, v), notes.get(k, '')), seen)
        seen.add(k)
        stack = [str(x) for x in e['stack'] if x is not None]
        if e['phase'] == 'read':
            here = {str(x) for x in e['placed']}
            looks = {x: 'window' if x in stack else 'good' for x in here}
            if k == 'done':
                looks = {x: 'good' for x in here}
            chips = [(t, 'active' if i == e['used'] - 1 and k != 'done' else 'muted' if i < e['used'] else 'plain') for i, t in enumerate(e['text'])]
            side = StackView(stack, 'Waiting', note='for a right child')
        else:
            here = set(pos)
            looks = {t: 'good' for t in e['text']} | {x: 'window' for x in stack}
            if e['phase'] == 'sent':
                looks = {x: 'muted' for x in here}
            chips = [(t, 'active' if i == len(e['text']) - 1 and k == 'write' else 'good') for i, t in enumerate(e['text'])]
            side = StackView(stack, 'Still to write', note='newest on top')
        if v is not None and str(v) in here:
            looks[str(v)] = 'active'
        sc.frame([GraphView({x: p for x, p in pos.items() if x in here}, [(a, b) for a, b in links if a in here and b in here], styles=looks, height=62 + 72 * deep),
                  ChipsView(chips, 'The text', empty='(empty)')],
                 cap, sub, hold, legend=legend, side=side, counters={'now': {'write': 'writing', 'sent': 'sending', 'read': 'reading'}[e['phase']]})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level in SAMPLES:                                        # both first attempts pass LeetCode's examples
        assert shape(from_sorted(level)) == shape(without_spaces(level)) == shape(grow(level))
    assert shape(from_sorted(HARD_SHAPE)) != shape(grow(HARD_SHAPE)) and from_sorted(HARD_SHAPE).val == 7
    digits = in_order(without_spaces(HARD_DIGITS))
    assert ''.join(plain_text(grow(HARD_DIGITS))) == '3020105251001000' and len(digits) == 16 and max(digits) == 5
    return [
        (build(HARD_SHAPE, 'Hard example: a crooked tree. root = [9,1,null,null,7,3,8,null,5]', NOTES_SHAPE),
         "Write the values in sorted order, and build a tree from the middle of the list. LeetCode's example [2,1,3] comes back correctly. "
         "But the shape isn't in the text. This tree would come back with the 7 at the top."),
        (build(HARD_DIGITS, 'Hard example: values with one to four digits. root = [30,20,100,10,25,null,1000,5]', NOTES_DIGITS),
         "Write the values one after the other, with nothing between them. LeetCode's example becomes 213, and that can be read back. "
         "Here, it'd be 3020105251001000. Read digit by digit, that's 16 nodes and not 8."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'root = [6,2,8,1,4,7,9]')
    finish(sc, 449, "Watch the 4 when the text is read back. It passes the 1 and the 2, and that alone tells us where it belongs.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
