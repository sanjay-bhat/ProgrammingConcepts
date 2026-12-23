#!/usr/bin/env python3
"""#272 Closest BST Value II: read the tree in sorted order and slide a window of k values along it.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
from typing import Optional
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

LEVEL, TARGET, K = [4, 2, 5, 1, 3], 3.714286, 2       # LeetCode example 1
SAMPLES = [(LEVEL, TARGET, K, [3, 4]), ([1], 0.0, 1, [1])]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, value), replace the second caption line and hold the frame.
# 1) Walking down toward the target, as in #270, and picking from the values on that path.
HARD_PATH = ([17, 8, 26, 5, 11, 20, 29, 2, None, None, 14, None, 23, None, 32], 17.4, 3)
NOTES_PATH = {
    ('slide', 14): "Remember this one. A walk from the root toward 17.4 goes 17, 26, 20, and never gets near 14.",
    ('stop', 23): "The 14 stays. It sits at the bottom of the other side of the tree, and it's still one of the closest.",
    'done': "Picking from the walk toward the target gives 17, 20 and 26, and 26 is much farther away than 14.",
}
# 2) Comparing a new value with the last one kept, when the one to beat is the first.
HARD_FRONT = ([21, 12, 34, 7, 18, 30, 41, 3, None, None, None, None, None, None, 50], 20.0, 4)
NOTES_FRONT = {
    ('slide', 30): "It's farther than 21, the newest value we kept. That doesn't matter. The one it has to beat is the 7, at the front.",
    'done': "Compare with the newest value and you'd stop at 30, keeping the 7. That's 13 away, and 30 is only 10 away.",
}


class TreeNode:
    def __init__(self, val, idx):
        self.val, self.idx, self.left, self.right = val, idx, None, None


def make_tree(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (a, b) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return nodes[0]


def in_order(node):
    return in_order(node.left) + [node.val] + in_order(node.right) if node else []


def plain_solution(root, target, k):
    """The notebook's solution, to cross-check the traced run."""
    dq = deque()

    def inorder(node):
        if not node:
            return False
        if inorder(node.left):
            return True
        if len(dq) == k:
            if abs(node.val - target) >= abs(dq[0] - target):
                return True
            dq.popleft()
        dq.append(node.val)
        return inorder(node.right)
    inorder(root)
    return list(dq)


def path_only(root, target, k):
    """First attempt 1: the k closest among the values met while walking down toward the target."""
    seen = []
    while root:
        seen.append(root.val)
        root = root.left if target < root.val else root.right
    return sorted(sorted(seen, key=lambda v: abs(v - target))[:k])


def beats_the_last(root, target, k):
    """First attempt 2: stop as soon as a value is farther away than the newest one kept."""
    kept = []
    for v in in_order(root):
        if len(kept) == k:
            if abs(v - target) >= abs(kept[-1] - target):
                break
            kept.pop(0)
        kept.append(v)
    return kept


def trace(level, target, k):
    events, calls, read = [], [], []

    def rec(kind, **kw):
        events.append(dict(kind=kind, dq=list(dq), calls=list(calls), read=list(read), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    dq = deque()

    class Solution:
        def closestKValues(self, root: Optional[TreeNode], target: float, k: int) -> list[int]:
            nonlocal dq
            dq = deque()
            rec('start')

            def inorder(node):
                if not node:
                    return False
                calls.append(node.val)                              # display only
                rec('enter', node=node.idx, val=node.val, left=node.left is not None)
                if inorder(node.left):
                    calls.pop()                                     # display only
                    rec('up', node=node.idx, val=node.val)
                    return True
                read.append(node.val)                               # display only
                full = len(dq) == k                                 # display only
                if len(dq) == k:
                    if abs(node.val - target) >= abs(dq[0] - target):
                        rec('stop', node=node.idx, val=node.val, front=dq[0])
                        calls.pop()                                 # display only
                        return True
                    out = dq[0]                                     # display only
                    dq.popleft()
                dq.append(node.val)
                if full:                                            # display only
                    rec('slide', node=node.idx, val=node.val, front=out)
                else:                                               # display only
                    rec('add', node=node.idx, val=node.val)
                over = inorder(node.right)                          # display only: same call as the next line
                calls.pop()                                         # display only
                return over
            inorder(root)
            try:                                                    # so the step is tied to the return line
                return list(dq)
            finally:
                rec('done')

    ans = Solution().closestKValues(make_tree(level), target, k)
    assert ans == plain_solution(make_tree(level), target, k)
    return events


def far(v, target):
    d = abs(v - target)
    return f'{d:.0f}' if d == int(d) else f'{d:.1f}'


def listed(xs):
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def words(e, target, k, notes, firsts):
    kind, v = e['kind'], e.get('val')
    note = (notes or {}).get('done' if kind == 'done' else (kind, v))
    first = kind not in firsts
    firsts.add(kind)
    if kind == 'start':
        return ("Go left, then the node itself, then right. A search tree read that way comes out in sorted order.",
                f"We only ever keep {k} value{'s' if k > 1 else ''}, sitting side by side in that order.", STEP)
    if kind == 'enter':
        return (f"Arrive at {v}. " + ("Smaller values come first, so go left." if e['left'] else "There's nothing on its left, so read it now."), "", 0.7)
    if kind == 'add':
        n = len(e['dq'])
        return (f"Read {v}. There's still room, so keep it.", f"That's {n} of {k}." if n < k else "Now the window is full.", 1.0)
    if kind == 'slide':
        return (f"Read {v}. It's {far(v, target)} away, and {e['front']} at the front is {far(e['front'], target)} away. {v} is closer, so {e['front']} makes way.",
                note or ("The front is the smallest value we kept. If anything has to go, it's that one." if first else ""),
                KEY if note or first else STEP)
    if kind == 'stop':
        return (f"Read {v}. It's {far(v, target)} away, no closer than {e['front']} at the front, which is {far(e['front'], target)} away. Stop.",
                note or "Everything after this is bigger still, so it can only be farther away.", KEY)
    if kind == 'up':
        return (f"{v} hears that we've stopped, so it stops too. Neither {v} nor its right side gets read.", "", STEP)
    return (f"The {k} closest value{'s are' if k > 1 else ' is'} {listed(e['dq'])}.", note or "They were side by side in sorted order the whole time.", END)


def build(level, target, k, subtitle, notes=None):
    sc = Scene('#272 Closest BST Value II: slide a window along the sorted values', subtitle, side_width=230)
    legend = [(ACTIVE, 'this node'), (style('window')[1], 'kept'), (style('bad')[1], 'too far'), (style('good')[1], 'answer')]
    total = len([v for v in level if v is not None])
    where = {v: i for i, v in enumerate(level) if v is not None}
    firsts = set()
    for e in trace(level, target, k):
        kind = e['kind']
        kept = 'good' if kind == 'done' else 'window'
        st, cells = {}, {}
        for x, v in enumerate(e['read']):
            s = kept if v in e['dq'] else 'muted'
            st[where[v]] = cells[x] = s
        if kind == 'stop':
            st[e['node']] = cells[len(e['read']) - 1] = 'bad'
        rings = []
        if 'node' in e:
            rings = [(e['node'], REJECT if kind in ('stop', 'up') else ACTIVE)]
            if kind in ('add', 'slide'):
                cells[len(e['read']) - 1] = 'active'
        row = e['read'] + [None] * (total - len(e['read']))
        win = (e['read'].index(e['dq'][0]), e['read'].index(e['dq'][-1])) if e['dq'] else None
        line = ArrayView(row, styles=cells, window=win, subs={x: far(v, target) for x, v in enumerate(e['read'])},
                         indices=False, cell=min(50, 520 // total))
        cap, sub, hold = words(e, target, k, notes, firsts)
        sc.frame([TextView(['Read so far, with the distance to the target:'], size=13), line, TreeView(level, styles=st, rings=rings)],
                 cap, sub, hold, side=StackView([f'node {v}' for v in e['calls']], 'Waiting calls', empty='(none)'),
                 counters={'target': f'{target:g}', 'k': k}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, target, k, want in SAMPLES:                     # both wrong versions pass both samples
        t = make_tree(level)
        assert plain_solution(t, target, k) == path_only(t, target, k) == beats_the_last(t, target, k) == want
    t = make_tree(HARD_PATH[0])
    assert plain_solution(t, *HARD_PATH[1:]) == [14, 17, 20] and path_only(t, *HARD_PATH[1:]) == [17, 20, 26]
    t = make_tree(HARD_FRONT[0])
    assert plain_solution(t, *HARD_FRONT[1:]) == [12, 18, 21, 30] and beats_the_last(t, *HARD_FRONT[1:]) == [7, 12, 18, 21]
    return [
        (build(*HARD_PATH, 'Hard example: a close value far off the path. Answer 14, 17, 20.', NOTES_PATH),
         "One of the closest values sits on the far side of the tree. Walking down toward the target, as you would for a single "
         "closest value, passes both samples, but here it gives 17, 20 and 26. The answer is 14, 17 and 20."),
        (build(*HARD_FRONT, 'Hard example: which kept value does a new one have to beat? Answer 12, 18, 21, 30.', NOTES_FRONT),
         "Which kept value does a new one have to beat? Comparing with the newest one passes both samples, but here it stops "
         "too early and gives 7, 12, 18 and 21. The answer is 12, 18, 21 and 30."),
    ]


def main():
    args = cli()
    sc = build(LEVEL, TARGET, K, f'root = [4,2,5,1,3], target = {TARGET}, k = {K}. Find the {K} values closest to the target.')
    finish(sc, 272, "Watch the bracket under the sorted values: it slides toward the target, and stops the moment the next value would make it worse.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
