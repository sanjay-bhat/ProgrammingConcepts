#!/usr/bin/env python3
"""#230 Kth Smallest in a BST: hand-written inorder walk with a stack, stopping at the k-th pop.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. LeetCode's example-1 tree with k = 3,
so the walk has to step into node 1's right subtree to find 2 before 3.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

LEVEL = [3, 1, 4, None, 2]          # LeetCode example 1's tree
K = 3

# The hard example (interactive page only): the smallest values after 2 hang to the left
# inside its right subtree. Stepping into a right child and counting it straight away,
# without sliding left again, passes both LeetCode samples and counts 1, 2, 6, 7 here.
# Answer: 4. Notes are keyed by (kind, node value) or 'start' / 'done' and replace that
# frame's second caption line (held as a KEY moment).
HARD, HARD_K = [8, 2, 9, 1, 6, None, 10, None, None, 4, 7, None, None, 3, 5], 4
HARD_NOTES = {
    'start': "Several values between 2 and 8 are tucked inside 2's right subtree.",
    ('right', 2): "Don't count 6 yet. It has smaller values on its left, so the slide starts again from here.",
    ('push', 3): "Two left steps down inside a right subtree. This is the next value after 2.",
    ('pop', 3): "Counting 6 as soon as we stepped onto it would have made 6 the third value.",
    ('pop', 4): "3, then 4. Both sit below 6, and both are counted before it.",
    'done': "Counting the right child without sliding left again gives 1, 2, 6, 7, so it would have answered 7.",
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


def trace(LEVEL, K):
    events, counted = [], []
    st = {'stack': [], 'k': K}

    def rec(kind, **kw):
        events.append(dict(kind=kind, stack=[n.idx for n in st['stack']], k=st['k'],
                           counted=list(counted), **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def kthSmallest(self, root, k: int) -> int:
            stack = []
            st['stack'] = stack
            curr = root
            while curr or stack:
                while curr:
                    stack.append(curr)
                    rec('push', node=curr.idx)
                    curr = curr.left
                curr = stack.pop()
                k -= 1
                st['k'] = k
                counted.append(curr.idx)
                rec('pop', node=curr.idx)
                if k == 0:
                    try:
                        return curr.val
                    finally:                               # recorder only
                        rec('done', ans=curr.val)
                rec('right', node=curr.idx, to=curr.right.idx if curr.right else None)
                curr = curr.right
            return -1

    rec('start')
    Solution().kthSmallest(make(LEVEL), K)
    return events


def words(e, LEVEL, seen, notes=None):
    k = e['kind']
    if notes is None:
        return _words(e, LEVEL)
    v = LEVEL[e['node']] if 'node' in e else None
    if k == 'start':
        cap, sub, hold = "Find the 4th smallest. In a BST, smaller values are always to the left.", "", KEY
    elif k == 'pop' and e['k']:
        cap, sub, hold = f"Pop {v}: value number {len(e['counted'])}. Count it: {e['k']} more to go.", "", STEP
    elif k == 'right' and e['to'] is not None:
        cap, sub, hold = f"Now step into {v}'s right child, {LEVEL[e['to']]}, before going back up.", "", STEP
    elif k == 'done':
        cap, sub, hold = f"Answer: {e['ans']}. The walk stopped there and never looked at the rest.", "", END
    else:
        cap, sub, hold = _words(e, LEVEL)
    if sub in seen:                                        # explained once is enough
        sub = ""
    seen.add(sub)
    note = notes.get(k if v is None else (k, v))
    if note:
        sub, hold = note, (END if k == 'done' else KEY)
    return cap, sub, hold


def _words(e, LEVEL):
    k = e['kind']
    v = LEVEL[e['node']] if 'node' in e else None
    if k == 'start':
        return (f"Find the {K}rd smallest. In a BST, smaller values are always to the left.",
                "Slide left pushing nodes; the top of the stack is then the smallest uncounted value.", STEP)
    if k == 'push':
        return (f"Push {v} and keep going left.", "It's owed a visit once everything on its left is counted.", STEP)
    if k == 'pop':
        n = len(e['counted'])
        if e['k'] == 0:
            return (f"Pop {v}: that's value number {n}. k reached 0, so {v} is the answer.",
                    "Everything smaller was counted first, in order.", KEY)
        if n == 1:
            return (f"Pop {v}: the smallest value. Count it: {e['k']} more to go.",
                    "", STEP)
        return (f"Pop {v}: value number {n}. Count it: {e['k']} more to go.",
                "2 comes before its grandparent 3, because it's in 1's right subtree.", KEY)
    if k == 'right':
        if e['to'] is None:
            return (f"{v} has no right child, so go back to the stack.", "", QUICK * 2)
        return (f"Now step into {v}'s right child, {LEVEL[e['to']]}, before going back up to 3.",
                "Counting up the left edge (1, then 3) would skip it. This line is the trap.", KEY)
    return (f"Answer: {e['ans']}. Node 4 was never touched.",
            "The walk stops after k values: O(H + k), not the whole tree.", END)


def build(LEVEL, K, notes=None):
    said = set()
    sc = Scene(f'#230 Kth Smallest in a BST: inorder walk, stop at k = {K}',
               'Under each node: the order it was counted in (1st, 2nd, ...).')
    legend = [(ACTIVE, 'current node'), (style('window')[1], 'on the stack'),
              (style('good')[1], 'counted')]
    ordinal = {1: '1st', 2: '2nd', 3: '3rd'}
    for e in trace(LEVEL, K):
        styles = {i: 'window' for i in e['stack']}
        styles.update({i: 'good' for i in e['counted']})
        if e['kind'] == 'done':
            styles.update({i: 'muted' for i in TreeView.structure(LEVEL) if i not in e['counted']})
        labels = {i: ordinal.get(n + 1, f'{n + 1}th') for n, i in enumerate(e['counted'])}
        rings = [(e['node'], ACTIVE)] if 'node' in e else []
        stack = [(f'node {LEVEL[i]}', 'window') for i in e['stack']]
        cap, sub, hold = words(e, LEVEL, said, notes)
        sc.frame([TreeView(LEVEL, styles=styles, labels=labels, rings=rings),
                  TextView([(f'counted so far: {[LEVEL[i] for i in e["counted"]]}', 'good')], size=17)],
                 cap, sub, hold, side=StackView(stack, 'Stack', note='top = smallest uncounted',
                                                empty='(empty)'),
                 counters={'k left': e['k'], 'answer': e.get('ans', '?')}, legend=legend)
    return sc


def no_second_slide(root, k):
    """First attempt: after a node, count its right child straight away instead of sliding left."""
    stack, curr = [], root
    while curr:
        stack.append(curr)
        curr = curr.left
    order = []
    while stack:
        node = stack.pop()
        order.append(node.val)
        if node.right:
            stack.append(node.right)
    return order[k - 1]


def prove():
    """The first attempt passes LeetCode's samples and gets the hard example wrong."""
    answer = lambda lv, k: trace(lv, k)[-1]['ans']
    for lv, k, ans in ((LEVEL, 1, 1), ([5, 3, 6, 2, 4, None, None, 1], 3, 3)):
        assert answer(lv, k) == no_second_slide(make(lv), k) == ans
    assert answer(HARD, HARD_K) == 4 and no_second_slide(make(HARD), HARD_K) == 7


def hard():
    """Harder input for the interactive page (scripts/motion_build.py)."""
    prove()
    return build(HARD, HARD_K, HARD_NOTES), (
        "The value after 2 is two left steps down inside its right subtree. Count the right child as soon as you "
        "step onto it and both LeetCode samples pass, but here you get 7. The 4th smallest is 4.")


def main():
    args = cli()
    sc = build(LEVEL, K)
    finish(sc, 230, "Watch what happens after 1 is counted: the walk steps into 1's right child and "
                    "counts 2 before going back up to 3. Counting up the left edge would skip it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
