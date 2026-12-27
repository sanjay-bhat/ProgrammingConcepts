#!/usr/bin/env python3
"""#333 Largest BST Subtree: each side reports its size, its smallest and its largest value.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [10, 5, 15, 1, 8, None, 7]                                # LeetCode example 1
SAMPLES = [(MAIN, 3), ([4, 2, 7, 2, 3, 5, None, 2, None, None, None, None, None, 1], 2)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, place in the list), or by the kind alone, and hold the frame.
# 1) Comparing a node only with its two children.
HARD_DEEP = [10, 5, 15, 3, 7, 13, 20, None, None, None, None, 9]
NOTES_DEEP = {
    'start': "Compare each node with its two children only, and everything fits. But one value is in the wrong place.",
    ('good', 2): "This side is fine by itself. But it says that a 9 is in there, and not only its own 15.",
    ('look', 0): "The 15 would be large enough. But the smallest value on the right is the 9, two levels further down.",
    'done': "If each node only looks at its children, the whole tree passes, and you'd get 8.",
}
# 2) Taking the first BST from the top.
HARD_HIGH = [5, 3, 8, 1, None, 12, 9, None, None, 10, 14, None, None, None, None, 13]
NOTES_HIGH = {
    'start': "From the top, the first BST is the 3 with the 1. Is it also the largest?",
    ('good', 5): "Four nodes, although it's further down than the 3.",
    ('bad', 2): "The 8 breaks here. But the BST below it still counts.",
    'done': "Go from the top, and stop at the first BST. Then you'd find the 3 with the 1, and get 2.",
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


def values(node):
    return values(node.left) + [node.val] + values(node.right) if node else []


def is_bst(node):
    return not node or (all(v < node.val for v in values(node.left)) and all(v > node.val for v in values(node.right))
                        and is_bst(node.left) and is_bst(node.right))


def from_the_top(level, first=False):
    """The slow, certain answer: test every subtree. First attempt 2 (first): stop at the first one that passes."""
    row, best = [grow(level)], 0
    for node in row:
        row += [c for c in (node.left, node.right) if c]
        if is_bst(node):
            best = max(best, len(values(node)))
            if first:
                return best
    return best


def only_children(level):
    """First attempt 1: compare each node with its two children, and with nothing else."""
    best = [0]

    def ask(node):
        if not node:
            return 0
        a, b = ask(node.left), ask(node.right)
        fits = (not node.left or node.left.val < node.val) and (not node.right or node.right.val > node.val)
        size = a + 1 + b if a >= 0 and b >= 0 and fits else -1
        best[0] = max(best[0], size)
        return size
    ask(grow(level))
    return best[0]


def trace(level):
    events, reports = [], {}
    st = dict(best=0, top=None)

    def rec(kind, node=None, **kw):
        events.append(dict(kind=kind, at=node and node.place, val=node and node.val, reports=dict(reports), **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def largestBSTSubtree(self, root):
            nodes = [None]
            left, right = [0], [0]
            if root:
                nodes.append(root)
            i = 1
            while i < len(nodes):
                node = nodes[i]
                left.append(len(nodes) if node.left else 0)
                if node.left:
                    nodes.append(node.left)
                right.append(len(nodes) if node.right else 0)
                if node.right:
                    nodes.append(node.right)
                i += 1
            rec('start', order=[n.place for n in nodes[1:]])

            size = [0] * len(nodes)
            low = [float('inf')] * len(nodes)
            high = [float('-inf')] * len(nodes)

            best = 0
            for i in range(len(nodes) - 1, 0, -1):
                v, l, r = nodes[i].val, left[i], right[i]
                sides = dict(left=l and nodes[l].val, right=r and nodes[r].val, has=(l > 0, r > 0), high=high[l], low=low[r])    # display only
                if l or r:                                       # display only: a leaf has nothing to compare with
                    rec('look', nodes[i], **sides)
                if high[l] < v < low[r]:
                    size[i] = size[l] + 1 + size[r]
                    low[i] = min(v, low[l])
                    high[i] = max(v, high[r])
                    best = max(best, size[i])
                    if best > st['best']:                        # display only
                        st.update(best=best, top=nodes[i].place)
                    reports[nodes[i].place] = (size[i], low[i], high[i])
                    rec('good', nodes[i], size=size[i], **sides)
                else:
                    low[i], high[i] = float('-inf'), float('inf')
                    reports[nodes[i].place] = (0, low[i], high[i])
                    rec('bad', nodes[i], **sides)

            try:                                                 # so the last step is tied to the return line
                return best
            finally:
                rec('done')

    assert Solution().largestBSTSubtree(grow(level)) == from_the_top(level)
    return events


INF = float('inf')


def words(e, note, seen):
    k, v = e['kind'], e['val']
    hold = KEY if note else STEP
    if k == 'start':
        return "We go from the bottom to the top. The small numbers show the order.", note or "So both children are always finished before their parent.", KEY
    if k == 'done':
        return f"The largest subtree that's a BST has {e['best']} node{'s' * (e['best'] != 1)}.", note or "Each node only compared itself with two numbers.", END
    broken = (e['has'][0] and e['high'] == INF, e['has'][1] and e['low'] == -INF)
    if k == 'look':
        parts = []
        if e['has'][0]:
            parts.append("the left side is broken" if broken[0] else f"the largest value on the left is {e['high']}")
        if e['has'][1]:
            parts.append("the right side is broken" if broken[1] else f"the smallest one on the right is {e['low']}")
        return (f"The {v}: {', and '.join(parts)}.",
                note or ("A side reports this by itself. We don't have to look any further down." if k not in seen and not any(broken) else ''), KEY if note or k not in seen else STEP)
    if k == 'good':
        n, low, high = e['reports'][e['at']]
        if not any(e['has']):
            return f"The {v} has no children. That's a BST with 1 node.", note or (f"It reports: size 1, from {v} to {v}." if k not in seen else ''), hold
        return (f"The {v} fits in between. That's a BST with {e['size']} nodes, from {low} to {high}.", note or ("These three numbers are all that the parent needs." if 'inner' not in seen else ''), KEY if note or 'inner' not in seen else STEP)
    if any(broken):
        return f"So the {v} can't be a BST either, whatever its own value is.", note or "A broken side breaks everything above it.", KEY
    why = f"{e['high']} isn't smaller than {v}" if e['has'][0] and not e['high'] < v else f"{e['low']} isn't larger than {v}"
    return (f"But {why}. So this isn't a BST.", note or ("It reports a range that nobody fits, so no node above it can be a BST." if k not in seen else ''), KEY)


def build(level, subtitle, notes=None):
    sc = Scene('#333 Largest BST Subtree: ask each side for its edge', subtitle, side_width=250, height=570 if level is MAIN else 690)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'we are here'), (style('window')[1], 'BST'), (style('good')[1], 'largest so far'), (REJECT, 'no BST')]
    kids = TreeView.structure(level)
    order = {}
    for e in trace(level):
        k, at = e['kind'], e['at']
        cap, sub, hold = words(e, notes.get((k, at), notes.get(k, '')), seen)
        seen.add(k)
        if k == 'good' and any(e['has']):
            seen.add('inner')
        if k == 'start':
            order = {p: str(n) for n, p in enumerate(reversed(e['order']), 1)}
        best, todo = set(), [e['top']]
        while todo:
            x = todo.pop()
            if x is not None:
                best.add(x)
                todo += kids[x]
        looks = {i: 'bad' if not r[0] else 'good' if i in best else 'window' for i, r in e['reports'].items()}
        if k == 'look':
            looks[at] = 'active'
        labels = order if k == 'start' else {i: 'no BST' if not r[0] else f'{r[1]} to {r[2]}' for i, r in e['reports'].items()}
        rows = [('largest left', ''), ('this node', ''), ('smallest right', ''), ('its size', '')]
        if at is not None:
            a = 'no child' if not e['has'][0] else 'broken' if e['high'] == INF else str(e['high'])
            b = 'no child' if not e['has'][1] else 'broken' if e['low'] == -INF else str(e['low'])
            bad = lambda has, ok: None if not has else 'good' if ok else 'bad'
            rows = [('largest left', a, bad(e['has'][0], e['high'] < e['val'])), ('this node', str(e['val']), 'active'),
                    ('smallest right', b, bad(e['has'][1], e['val'] < e['low'])),
                    ('its size', '...' if k == 'look' else 'no BST' if k == 'bad' else str(e['size']), None if k == 'look' else 'bad' if k == 'bad' else 'good')]
        sc.frame(TreeView(level, styles=looks, labels=labels, rings=[] if at is None else [(at, ACTIVE)]),
                 cap, sub, hold, legend=legend, counters={'best': e['best']}, side=MapView(rows, 'The test', headers=('small to large', '')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, want in SAMPLES:
        assert from_the_top(level) == only_children(level) == from_the_top(level, first=True) == want
    assert from_the_top(HARD_DEEP) == 4 and only_children(HARD_DEEP) == 8
    assert from_the_top(HARD_HIGH) == 4 and from_the_top(HARD_HIGH, first=True) == 2
    return [
        (build(HARD_DEEP, 'Hard example: a value in the wrong place, two levels further down. Answer: 4.', NOTES_DEEP),
         "Compare each node with its two children, and ask if both of them are BSTs. That passes both of LeetCode's examples. "
         "But here, the 9 fits under the 13, and it's still on the wrong side of the 10. You'd get 8. The answer is 4."),
        (build(HARD_HIGH, 'Hard example: a small BST high up, and a larger one further down. Answer: 4.', NOTES_HIGH),
         "Test the subtrees from the top, and stop at the first BST, because higher up means larger. That passes both of LeetCode's examples. "
         "But here, the first one has 2 nodes, and there's one with 4 further down. The answer is 4."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: root = [10,5,15,1,8,null,7]')
    finish(sc, 333, "Watch the 15. The 7 on its right is too small, so it's broken, and that breaks the 10 above it as well.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
