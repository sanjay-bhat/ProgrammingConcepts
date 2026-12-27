#!/usr/bin/env python3
"""#669 Trim a Binary Search Tree: move the root into the limits, then walk along the two borders.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The links are read from the live tree at every step.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([3, 0, 4, None, 2, None, None, 1], 1, 3)                 # LeetCode example 2
SAMPLES = [([1, 0, 2], 1, 2), MAIN]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, value), or by the kind alone, and hold the frame.
# 1) Returning the old root without looking at it.
HARD_ROOT = ([2, 1, 20, None, None, 10, 25, 5, 15, None, None, 3, 7, 12, 18, None, 4], 4, 12)
NOTES_ROOT = {
    'start': "The 2 is at the top. But it isn't between 4 and 12, so it can't be the root of the answer.",
    ('root', 2): "Go on with the old root, and the 2 would still be in the tree at the end.",
    ('root', 20): "Two nodes had to go before we got to one that fits.",
    'done': "The old root and the one after it are gone. Five nodes stay, and their order from top to bottom hasn't changed.",
}
# 2) Replacing a child that's outside only once.
HARD_AGAIN = ([50, 1, 90, None, 5, 80, 95, 3, 10, 70, None, None, None, None, None, None, 30, 55, None, 25, 40], 20, 60)
NOTES_AGAIN = {
    'start': "On both sides, several nodes in a row are outside.",
    ('cut', 1): "But the 5 is too small as well. So we don't step down yet. We ask again.",
    ('cut', 5): "And the 10 is still too small. With an if and not a while, we'd have stopped looking after the 1.",
    ('cut', 10): "Third time. Now there's a node that fits.",
    ('cut', 80): "Again, one replacement isn't enough. The 70 is too large, too.",
    'done': "Replace each child only once, and the 5, the 10, the 80 and the 70 would still be in the tree.",
}


class TreeNode:
    def __init__(self, val):
        self.val, self.left, self.right = val, None, None


def grow(level):
    """LeetCode's list -> linked nodes."""
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i]) for i in kids}
    for i, (a, b) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return nodes[0]


def values(node):
    return [] if node is None else values(node.left) + [node.val] + values(node.right)


def links(node):
    if node is None:
        return []
    return [(node.val, c.val) for c in (node.left, node.right) if c] + links(node.left) + links(node.right)


def shape(node):
    return node and (node.val, shape(node.left), shape(node.right))


def by_rebuilding(node, low, high):
    """The slow, certain answer: trim both sides of every single node, and build a new tree from what's left."""
    if node is None:
        return None
    left, right = by_rebuilding(node.left, low, high), by_rebuilding(node.right, low, high)
    if not low <= node.val <= high:
        return left or right                                     # one of them is always empty
    new = TreeNode(node.val)
    new.left, new.right = left, right
    return new


def first_attempt(root, low, high, move_root=True, again=True):
    """The same walks, but the old root stays (move_root=False), or each child is replaced only once (again=False)."""
    while move_root and root and not low <= root.val <= high:
        root = root.right if root.val < low else root.left
    node = root
    while node:
        while node.left and node.left.val < low:
            node.left = node.left.right
            if not again:
                break
        node = node.left
    node = root
    while node:
        while node.right and node.right.val > high:
            node.right = node.right.left
            if not again:
                break
        node = node.right
    return root


def trace(level, low, high):
    events = []
    st = dict(root=None)

    def rec(kind, val=None, at=None, to=None, side=None):
        events.append(dict(kind=kind, val=val, at=at and at.val, to=to and to.val, side=side, live=values(st['root']), links=links(st['root'])))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def trimBST(self, root, low: int, high: int):
            st['root'] = root                                    # display only
            rec('start', root.val, at=root)
            while root and (root.val < low or root.val > high):
                old = root.val                                   # display only
                root = root.right if root.val < low else root.left
                st['root'] = root                                # display only
                rec('root', old, at=root, to=root, side='left' if old < low else 'right')

            node = root
            if root:                                             # display only
                rec('walk', root.val, at=node, side='left')
            while node:
                while node.left and node.left.val < low:
                    old = node.left.val                          # display only
                    node.left = node.left.right
                    rec('cut', old, at=node, to=node.left, side='left')
                here = node.val                                  # display only
                node = node.left
                rec('step', here, at=node, side='left')

            node = root
            if root:                                             # display only
                rec('walk', root.val, at=node, side='right')
            while node:
                while node.right and node.right.val > high:
                    old = node.right.val                         # display only
                    node.right = node.right.left
                    rec('cut', old, at=node, to=node.right, side='right')
                here = node.val                                  # display only
                node = node.right
                rec('step', here, at=node, side='right')
            try:                                                 # so the last step is tied to the return line
                return root
            finally:
                rec('done')

    got = Solution().trimBST(grow(level), low, high)
    assert shape(got) == shape(by_rebuilding(grow(level), low, high))
    return events


def words(e, low, high, note, seen):
    k, v, to, side = e['kind'], e['val'], e['to'], e['side']
    small = side == 'left'
    bad, other = ('too small', 'right') if small else ('too large', 'left')
    if k == 'start':
        return f"Keep the values from {low} to {high}. First, we look at the root, the {v}.", note or "The root can be outside as well, so we check it before anything else.", KEY
    if k == 'root':
        end = f"So its {other} child, the {to}, is the root now." if to is not None else "On the other side, there's nothing."
        return f"The {v} is {bad}, and so is everything on its {side}. {end}", note, KEY
    if k == 'walk':
        if small:
            return f"The {v} fits, so it's the root. Now we walk down the left border.", note or "Only there can something be too small. The right side of a node that fits is larger still.", KEY
        return "Back to the root, and down the right border. Only there can something be too large.", note, STEP
    if k == 'cut':
        end = f"Its {other} child, the {to}, takes its place." if to is not None else f"It has no {other} child, so the place stays empty."
        return (f"The {side} child of the {e['at']} is the {v}. That's {bad}. {end}",
                note or (f"Everything on the {side} of the {v} is out as well. But on its {other}, there may be something that fits." if k not in seen else ''), KEY)
    if k == 'step':
        if e['at'] is None:
            return f"The {v} has nothing on its {side}. This border is done.", note, STEP
        return f"The {e['at']} fits. Step down to it.", note or ("Whatever hangs on its other side fits, too. We never have to look there." if k not in seen else ''), STEP
    return f"Done. Every value is between {low} and {high}.", note or "We changed two links, and rebuilt nothing.", END


def build(example, subtitle, notes=None):
    level, low, high = example
    sc = Scene('#669 Trim a Binary Search Tree: two borders', subtitle, height=600 if example is MAIN else 720)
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
    pos = {str(level[i]): ((n + 0.5) / len(order), depth[i] / deep) for n, i in enumerate(order)}
    legend = [(style('good')[1], 'fits'), (style('window')[1], 'too small'), (style('bad')[1], 'too large'), (style('muted')[1], 'removed'), (ACTIVE, 'we are here')]
    for e in trace(level, low, high):
        k, v = e['kind'], e['val']
        cap, sub, hold = words(e, low, high, notes.get((k, v), notes.get(k, '') if k in ('start', 'done') else ''), seen)
        seen.add(k)
        looks = {str(x): 'window' if x < low else 'bad' if x > high else 'good' for x in e['live']}
        looks = {x: looks.get(x, 'muted') for x in pos}
        joined = {(e['at'], e['to']): 'active'} if k == 'cut' and e['to'] is not None else {}
        sc.frame(GraphView(pos, [(str(a), str(b)) for a, b in e['links']], styles=looks, edge_styles={(str(a), str(b)): s for (a, b), s in joined.items()},
                           rings=[] if e['at'] is None else [(str(e['at']), ACTIVE)], height=min(470, 62 + 78 * deep)),
                 cap, sub, hold, legend=legend, counters={'low': low, 'high': high})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, low, high in SAMPLES:                             # both first attempts pass LeetCode's examples
        want = shape(by_rebuilding(grow(level), low, high))
        assert shape(first_attempt(grow(level), low, high, move_root=False)) == shape(first_attempt(grow(level), low, high, again=False)) == want
    level, low, high = HARD_ROOT
    assert values(by_rebuilding(grow(level), low, high)) == [4, 5, 7, 10, 12] and 2 in values(first_attempt(grow(level), low, high, move_root=False))
    level, low, high = HARD_AGAIN
    assert values(by_rebuilding(grow(level), low, high)) == [25, 30, 40, 50, 55]
    assert set(values(first_attempt(grow(level), low, high, again=False))) - {25, 30, 40, 50, 55} == {5, 10, 70, 80}
    return [
        (build(HARD_ROOT, 'Hard example: the root is outside, and so is the next one. Limits 4 and 12.', NOTES_ROOT),
         "Repair the left and the right side, and return the root that you were given. That passes both of LeetCode's examples, because the root fits there. "
         "Here, it doesn't. The 2 would still be at the top of your answer."),
        (build(HARD_AGAIN, 'Hard example: several nodes in a row are outside. Limits 20 and 60.', NOTES_AGAIN),
         "If a child is outside, replace it, and go on with the new one. That passes both of LeetCode's examples too. "
         "But here, the new one is outside as well. The 5, the 10, the 80 and the 70 would stay in the tree."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: root = [3,0,4,null,2,null,null,1], low = 1, high = 3')
    finish(sc, 669, "Watch the 0. It has to go, but the 2 below it moves up into its place, and brings the 1 along.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
