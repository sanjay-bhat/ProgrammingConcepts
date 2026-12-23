#!/usr/bin/env python3
"""#173 Binary Search Tree Iterator: an inorder walk that stops after every value.

The trace comes from running the notebook's Python class with a recorder
added; the algorithm lines are unchanged. LeetCode's sample calls drive it.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

LEVEL = [7, 3, 15, None, None, 9, 20]                 # LeetCode's example
CALLS = ['next', 'next', 'hasNext', 'next', 'hasNext', 'next', 'hasNext', 'next', 'hasNext']

# Hard example (interactive page only): after 8, the next value is three left steps down.
# Taking one left step instead of looping passes LeetCode's sample and loses 10 and 12 here.
# Notes are keyed by (kind, node value) and replace the second caption line (held as a KEY moment).
HARD = [8, 3, 20, 1, 6, 15, None, None, None, 4, None, 12, 17, None, 5, 10]
HARD_NOTES = {
    ('push', 4): "One left step was enough this time. So a version that only ever takes one would still look right.",
    ('push', 5): "4 has something on its right. Those values come after 4 but before 6, so it goes on top.",
    ('push', 15): "This is where a single left step stops. It would give out 15 next, straight after 8.",
    ('push', 10): "Three left steps down. This is the real next value after 8.",
    ('take', 10): "With one left step, 10 and 12 would never get on the stack, so nobody would ever see them.",
    'done': "Take only one left step after going right, and you'd get 9 values: 10 and 12 are missing.",
}


class TreeNode:
    def __init__(self, val, idx):
        self.val, self.idx, self.left, self.right = val, idx, None, None


def make(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (l, r) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(l), nodes.get(r)
    return nodes[0]


def one_left_step(level):
    """First attempt: after going right, take a single left step instead of going all the way."""
    stack, node, out = [], make(level), []
    while node:
        stack.append(node)
        node = node.left
    while stack:
        node = stack.pop()
        out.append(node.val)
        if node.right:
            stack.append(node.right)
            if node.right.left:
                stack.append(node.right.left)
    return out


def trace(level, calls):
    """Run the calls (None: next() until nothing is left, then one hasNext())."""
    events, out, st = [], [], {'call': 'BSTIterator(root)', 'stack': []}

    def rec(kind, node=None, **kw):
        events.append(dict(kind=kind, node=node.idx if node else None, call=st['call'],
                           stack=[n.idx for n in st['stack']], out=list(out), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class BSTIterator:
        def __init__(self, root: 'TreeNode'):
            self.stack = []
            st['stack'] = self.stack
            rec('start')
            self._push_left(root)

        def _push_left(self, node):
            while node:
                self.stack.append(node)
                rec('push', node)
                node = node.left

        def next(self) -> int:
            node = self.stack.pop()
            out.append(node.idx)
            rec('take', node)
            self._push_left(node.right)
            if not node.right:
                rec('leaf', node)
            return node.val

        def hasNext(self) -> bool:
            try:
                return bool(self.stack)
            finally:
                rec('ask', yes=bool(self.stack))

    it = BSTIterator(make(level))
    got = []
    if calls is None:
        while it.stack:
            st['call'] = 'next()'
            got.append(it.next())
        calls = ['hasNext']
    for c in calls:
        st['call'] = c + '()'
        v = getattr(it, c)()
        if c == 'next':
            got.append(v)
    events[-1]['kind'] = 'done'
    assert got == sorted(v for v in level if v is not None)
    return events


def words(e, level, notes):
    k = e['kind']
    v = level[e['node']] if e['node'] is not None else None
    note = (notes or {}).get('done' if k == 'done' else (k, v), '')
    left = {i: l for i, (l, r) in TreeView.structure(level).items()}
    right = {i: r for i, (l, r) in TreeView.structure(level).items()}
    creating = e['call'].startswith('BST')
    if k == 'start':
        return ("Give out the values from smallest to largest, one each time somebody asks.",
                "First, slide down the left edge and remember every node we pass.", STEP)
    if k == 'push':
        more = left[e['node']] is not None
        cap = f"Put {v} on the stack, and go left." if more else f"Put {v} on the stack. There's nothing on its left, so stop."
        if not note and not creating and notes is None and not more:
            note = f"{v} is on top now, so it's the next value. 15 has to wait." if v == 9 else ''
            return cap, note, KEY if note else STEP
        if creating and not more and notes is None:
            note = f"The top of the stack, {v}, is the smallest value. We haven't looked at the rest of the tree."
            return cap, note, KEY
        return cap, note, KEY if note else STEP
    if k == 'take':
        to = right[e['node']]
        cap = f"next() takes the top of the stack: {v}."
        if to is not None:
            cap += f" Then it steps right, to {level[to]}."
        return cap, note, KEY if note else STEP
    if k == 'leaf':
        waiting = f"The next value is already on top: {level[e['stack'][-1]]}." if e['stack'] else "The stack is empty."
        return f"{v} has nothing on its right. {waiting}", '', QUICK * 2.5
    if k == 'ask':
        return "hasNext(): is there anything on the stack? Yes, so the answer is true.", '', QUICK * 2.5
    return ("hasNext(): the stack is empty, so the answer is false. Every value has been given out.",
            note or "Each node went on the stack once and came off once: about two steps per value.", END)


def build(level, calls, subtitle, notes=None):
    sc = Scene('#173 BST Iterator: a walk that stops after every value', subtitle, side_width=250)
    legend = [(ACTIVE, 'now'), (style('window')[1], 'on the stack'), (style('good')[1], 'given out')]
    size = len([v for v in level if v is not None])
    for e in trace(level, calls):
        styles = {i: 'window' for i in e['stack']}
        styles.update({i: 'good' for i in e['out']})
        rings = [(e['node'], ACTIVE)] if e['node'] is not None else []
        cap, sub, hold = words(e, level, notes)
        given = [level[i] for i in e['out']]
        sc.frame([TextView([(f"call: {e['call']}", 'active')], size=18),
                  ArrayView(given + [None] * (size - len(given)), {i: 'good' for i in range(len(given))}, indices=False,
                            title='given out', cell=min(40, 440 // size - 4)),
                  TreeView(level, styles=styles, rings=rings)],
                 cap, sub, hold,
                 side=StackView([(str(level[i]), 'window') for i in e['stack']], 'Stack', note='top = the next value', empty='(empty)'),
                 legend=legend)
    return sc


def hard():
    """Harder input for the interactive page (scripts/motion_build.py)."""
    trace(LEVEL, None)
    assert one_left_step(LEVEL) == [3, 7, 9, 15, 20]                     # passes LeetCode's sample
    assert [HARD[i] for i in trace(HARD, None)[-1]['out']] == [1, 3, 4, 5, 6, 8, 10, 12, 15, 17, 20]
    assert one_left_step(HARD) == [1, 3, 4, 5, 6, 8, 15, 17, 20]
    return (build(HARD, None, 'Hard example: after 8, the next value is three left steps down on the right side. Answer: 1, 3, 4, 5, 6, 8, 10, 12, 15, 17, 20.',
                  HARD_NOTES),
            "The left edge on the right side is three steps deep. Take one left step instead of a loop and LeetCode's sample "
            "passes, but here 10 and 12 are never given out.")


def main():
    args = cli()
    sc = build(LEVEL, CALLS, 'root = [7,3,15,null,null,9,20], with the calls from LeetCode\'s example')
    finish(sc, 173, "Watch what happens after 7 is given out: the walk steps right to 15, slides left to 9, and stops there until the next call.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
