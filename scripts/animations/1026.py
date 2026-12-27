#!/usr/bin/env python3
"""#1026 Maximum Difference Between Node and Ancestor: carry the smallest and the largest number down.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [8, 3, 10, 1, 6, None, 14, None, None, 4, 7, 13]          # LeetCode example 1
SAMPLES = [(MAIN, 7), ([1, None, 2, None, 0, 3], 3)]

# The hard example (interactive page only). Comparing only at the bottom of each way passes both of LeetCode's examples.
# Notes are keyed by (kind of step, place in the list), or by the kind alone, and hold the frame.
HARD = [50, 90, 40, 15, 70, 5, 60, 60, None, None, None, 45]
NOTES = {
    'start': "On the left, 90 and 15 lie in the middle of the way. Neither of them is at the bottom.",
    ('visit', 3): "90 and 15 are 75 apart. The way isn't over yet, but this pair counts already.",
    ('visit', 7): "The 60 is only 45 away from the 15, and 30 from the 90. Compare at the bottom only, and you'd miss the 75.",
    ('visit', 2): "The 90 and the 15 are gone. This side starts again with the root's numbers.",
    ('visit', 5): "The whole tree has a 90 and a 5, which are 85 apart. But the 90 isn't above the 5.",
    'done': "Compare the bottom nodes only, and you'd get 45. Take the whole tree, and you'd get 85.",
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


def by_every_pair(node, above=()):
    """The slow, certain answer: compare each node with every number above it."""
    if node is None:
        return 0
    here = max((abs(v - node.val) for v in above), default=0)
    way = above + (node.val,)
    return max(here, by_every_pair(node.left, way), by_every_pair(node.right, way))


def only_at_the_bottom(node, above=()):
    """First attempt: compare the last node of each way with everything above it."""
    if node is None:
        return 0
    if not node.left and not node.right:
        return max((abs(v - node.val) for v in above), default=0)
    way = above + (node.val,)
    return max(only_at_the_bottom(node.left, way), only_at_the_bottom(node.right, way))


def trace(level):
    events = []
    st = dict(best=0, stack=[], pair=None)

    def rec(kind, node=None, **kw):
        events.append(dict(kind=kind, at=None if node is None else node.place, val=None if node is None else node.val,
                           stack=[(n.place, n.val, a, b) for n, a, b in st['stack']], best=st['best'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxAncestorDiff(self, root) -> int:
            best = 0
            stack = [(root, root.val, root.val)]
            st['stack'] = stack                                  # display only
            rec('start', root)

            while stack:
                node, low, high = stack.pop()
                before = (low, high)                             # display only
                low = min(low, node.val)
                high = max(high, node.val)
                best = max(best, high - low)
                new, st['best'] = best > st['best'], best        # display only
                rec('visit', node, low=low, high=high, new=new, before=before)
                for child in (node.right, node.left):
                    if child:
                        stack.append((child, low, high))
                        rec('push', child, low=low, high=high, by=node.place)
            try:                                                 # so the last step is tied to the return line
                return best
            finally:
                rec('done')

    root = grow(level)
    assert Solution().maxAncestorDiff(root) == by_every_pair(root)
    return events


def words(e, note, seen):
    k, v = e['kind'], e['val']
    if k == 'start':
        return f"Start with the root. The smallest and the largest number so far are both {v}.", note or "Every waiting node carries these two numbers for the way above it.", KEY
    if k == 'push':
        return (f"{v} has to wait. It carries the numbers {e['low']} and {e['high']} with it.",
                "They're its own copy. What happens in the other branch can't change them." if 'push' not in seen else '', STEP if 'push' not in seen else QUICK)
    if k == 'visit':
        a, b = e['low'], e['high']
        what = (f"{v} is the smallest number on this way now." if a < e['before'][0] else f"{v} is the largest number on this way now." if b > e['before'][1] else
                f"{v} is the only number so far." if e['at'] == 0 else f"{v} lies between {a} and {b}, so nothing changes." if a < v < b else f"{v} is on this way already, so nothing changes.")
        gap = f" The difference is {b - a}." if e['at'] else ''
        return what + gap, note or (f"That's the best so far. One of the two is above the other, so it's a valid pair." if e['new'] else
                                    f"The best is still {e['best']}." if e['at'] else ''), KEY if note or e['new'] else STEP
    return f"Nobody is waiting any more. The largest difference is {e['best']}.", note or "Each node was visited once, and two numbers were enough to stand for the whole way above it.", END


def build(level, subtitle, notes=None):
    sc = Scene('#1026 Node and Ancestor: carry the smallest and the largest', subtitle, side_width=230)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'this node'), (style('window')[1], 'waiting'), (style('gold')[1], 'the way here'), (style('good')[1], 'its smallest and largest')]
    up = {c: p for p, pair in TreeView.structure(level).items() for c in pair if c is not None}
    for e in trace(level):
        k, at = e['kind'], e['at']
        note = notes.get((k, at), notes.get(k, ''))
        looks = {i: 'window' for i, *_ in e['stack']}
        tags = {i: f'{a} to {b}' for i, _, a, b in e['stack']}
        edges = {(e['by'], at): 'active'} if k == 'push' else {}
        if k == 'visit':
            way = [at]
            while way[-1] in up:
                way.append(up[way[-1]])
            looks.update({i: 'gold' for i in way})
            for n in (e['low'], e['high']):                      # the two nodes the numbers come from
                looks[next(i for i in way if level[i] == n)] = 'good'
            tags[at] = f"{e['low']} to {e['high']}"
            edges = {(up[i], i): 'gold' for i in way[:-1]}
        rows = [(f'node {v}: {a} to {b}', 'active' if i == at else 'window') for i, v, a, b in e['stack']]
        cap, sub, hold = words(e, note, seen)
        seen.add(k)
        sc.frame(TreeView(level, styles=looks, labels=tags, edges=edges, rings=[] if at is None else [(at, ACTIVE)]),
                 cap, sub, hold, legend=legend, counters={'best': e['best']}, side=StackView(rows, 'Waiting', empty='(nobody)'))
    return sc


def hard():
    """Harder input for the interactive page (scripts/motion_build.py)."""
    for level, want in SAMPLES:                                  # the first attempt passes LeetCode's examples
        assert by_every_pair(grow(level)) == only_at_the_bottom(grow(level)) == want
    assert by_every_pair(grow(HARD)) == 75 and only_at_the_bottom(grow(HARD)) == 45
    return (build(HARD, 'Hard example: root = [50,90,40,15,70,5,60,60,null,null,null,45]. Answer: 75.', NOTES),
            "Compare each node at the bottom with the smallest and the largest number above it. That passes both of LeetCode's examples. "
            "But here, both nodes of the best pair lie in the middle of the way, and you'd get 45. The right answer is 75.")


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: root = [8,3,10,1,6,null,14,null,null,4,7,13]')
    finish(sc, 1026, "Watch the two numbers under each node. Each branch gets its own pair, so the 1 on the left never meets the 14 on the right.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
