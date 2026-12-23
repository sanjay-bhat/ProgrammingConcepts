#!/usr/bin/env python3
"""#222 Count Complete Tree Nodes: measure two left edges, and half the tree is counted without a visit.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

N = 6                                      # LeetCode example 1: [1,2,3,4,5,6]
SAMPLES = [6, 0, 1]

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# Notes are keyed by (kind, node value); they replace the second caption line and hold the frame.
# 1) Counting the half you skip as 2^left_h - 1, whichever half it is.
HARD_HALF = 10
NOTES_HALF = {
    ('measure', 1): "The left edge is longer, so the last row ends somewhere on the left. That makes the right half full, one level shorter.",
    ('right', 1): "The full half is 2 levels tall, not 3. Use the left height here and you'd add 7 for these 4 nodes.",
    ('measure', 2): "Equal this time, so it's the left half that's full. The end of the last row is on the right.",
    ('done', None): "Always use the left height, and you'd answer 13.",
}
# 2) Searching the last row for its first gap, when there is no gap.
HARD_FULL = 15
NOTES_FULL = {
    ('measure', 1): "Equal heights only promise that the left half is full. The code doesn't care that the right half is full too.",
    ('left', 1): "Eight nodes counted, and the only ones touched were 1 and the three on the left edge.",
    ('null', None): "The walk always ends below a leaf. There's no gap to find, so nothing to get wrong by one.",
    ('done', None): "Search the last row for the first gap instead. There isn't one, so you stop at the last place and answer 14.",
}


class TreeNode:
    def __init__(self, val):
        self.val, self.left, self.right = val, None, None


def make(n):
    """A complete tree with the values 1..n in reading order."""
    nodes = [None] + [TreeNode(v) for v in range(1, n + 1)] + [None] * (n + 2)
    for v in range(1, n + 1):
        nodes[v].left, nodes[v].right = nodes[2 * v], nodes[2 * v + 1]
    return nodes[1] if n else None


def left_height_only(node):
    """First attempt 1: the skipped half plus its parent is taken as 2^left_h (or one less) either way."""
    def height(node):
        h = 0
        while node:
            h, node = h + 1, node.left
        return h
    if not node:
        return 0
    left_h, right_h = height(node.left), height(node.right)
    if left_h == right_h:
        return (1 << left_h) + left_height_only(node.right)
    return (1 << left_h) - 1 + left_height_only(node.left)


def first_gap(root):
    """First attempt 2: binary search the last row for the first missing place."""
    if not root:
        return 0
    d, node = 0, root.left
    while node:
        d, node = d + 1, node.left
    if d == 0:
        return 1

    def there(k):
        node, lo, hi = root, 0, 2 ** d - 1
        while node and lo < hi:
            mid = (lo + hi) // 2
            node, lo, hi = (node.left, lo, mid) if k <= mid else (node.right, mid + 1, hi)
        return node is not None
    lo, hi = 0, 2 ** d - 1
    while lo < hi:
        mid = (lo + hi) // 2
        lo, hi = (mid + 1, hi) if there(mid) else (lo, mid)
    return 2 ** d - 1 + lo


def edge(node):
    out = []
    while node:
        out.append(node.val)
        node = node.left
    return out


def below(node):
    return [node.val] + below(node.left) + below(node.right) if node else []


def trace(n):
    events, counted, rows, waiting = [], [], [], []

    def rec(kind, node=None, **kw):
        events.append(dict(kind=kind, node=node.val if node else None, counted=list(counted), rows=list(rows), **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def countNodes(self, root) -> int:
            if waiting:                                    # the caller's return line, just before this call began
                kind, node, kw = waiting.pop()
                rec(kind, node, **kw)
            if not root:
                try:
                    return 0
                finally:
                    rec('null')

            def height(node):
                h = 0
                while node:
                    h += 1
                    node = node.left
                return h

            left_h = height(root.left)
            rec('walk', root, lh=left_h, ledge=edge(root.left))
            right_h = height(root.right)
            m = dict(lh=left_h, rh=right_h, ledge=edge(root.left), redge=edge(root.right))    # display only
            rec('measure', root, **m)
            if left_h == right_h:
                counted.extend([root.val] + below(root.left))
                rows.append((root.val, 1 << left_h))
                waiting.append(('left', root, dict(add=1 << left_h, **m)))
                return (1 << left_h) + self.countNodes(root.right)
            else:
                counted.extend([root.val] + below(root.right))
                rows.append((root.val, 1 << right_h))
                waiting.append(('right', root, dict(add=1 << right_h, **m)))
                return (1 << right_h) + self.countNodes(root.left)

    root = make(n)
    rec('start')
    got = Solution().countNodes(root)
    rec('done', answer=got)
    assert got == n == sum(a for _, a in rows) and sorted(counted) == list(range(1, n + 1))
    return events


def words(e, notes):
    k, v = e['kind'], e['node']
    note = (notes or {}).get((k, v))
    own = notes is None
    if k == 'start':
        return ("Count the nodes without visiting them all.",
                "Every row is full except maybe the last, and the last one fills from the left.", STEP)
    lv = lambda h: f"{h} level" + ('' if h == 1 else 's')
    if k == 'walk':
        path = e['ledge']
        if not path:
            return (f"At {v}, there's no left half. Its height is 0.", "", STEP * 0.8)
        return (f"At {v}, walk down the left edge of the left half: {', '.join(map(str, path))}. That's {lv(e['lh'])}.",
                "In a complete tree the left edge always reaches the last row, so this is the height." if own and v == 1 else '', STEP)
    if k == 'measure':
        same = e['lh'] == e['rh']
        cap = f"Do the same in the right half: {lv(e['rh'])}. The left had {e['lh']}."
        if not e['redge']:
            cap = f"There's no right half, so its height is 0. The left had {e['lh']}."
        sub = ("Same height. So the last row has reached the right half, and the left half must be full." if same else
               "The left is taller. So the last row ends in the left half, and the right half is full.")
        if e['lh'] == 0:
            sub = f"Nothing on either side, so {v} is a leaf."
        return cap, note or sub, KEY if note or (own and v == 1) else STEP * 1.2
    if k in ('left', 'right'):
        h = e['lh'] if k == 'left' else e['rh']
        go = 'right' if k == 'left' else 'left'
        if h == 0:
            cap = f"There's nothing in the {k} half, so {v} adds just itself: 1."
        else:
            cap = f"The {k} half has {2 ** h - 1} node{'s' if h > 1 else ''}. Add {v} itself: {e['add']}, all counted at once."
        sub = note or f"A full tree of height {h} has 2 to the power {h}, minus 1. With its parent, the minus 1 goes away. Now go {go}."
        if h == 0 and not note:
            sub = f"Now go {go}."
        return cap, sub, KEY if note or (own and v == 1) else STEP
    if k == 'null':
        return ("Nothing here, so this adds 0. The recursion is finished.", note or '', KEY if note else STEP)
    return (f"Add them up: {' + '.join(str(a) for _, a in e['rows'])} = {e['answer']}.",
            note or "One step down per level, and two short walks at each: O(log² n) time.", END)


def build(n, subtitle, notes=None):
    sc = Scene('#222 Count Complete Tree Nodes: skip the full half', subtitle, side_width=250)
    legend = [(ACTIVE, 'we are here'), (style('window')[1], 'left edges being measured'), (style('good')[1], 'counted')]
    level = list(range(1, n + 1))
    for e in trace(n):
        k, v = e['kind'], e['node']
        styles = {c - 1: 'good' for c in e['counted']}
        edges, lines = {}, ['']
        if k in ('walk', 'measure'):
            for path in (e['ledge'], e.get('redge', [])):
                for a, b in zip([v] + path, path):
                    edges[(a - 1, b - 1)] = 'window'
                    styles[b - 1] = 'window'
            styles[v - 1] = 'active'
        if k in ('walk', 'measure', 'left', 'right'):
            lines = [f"left_h = {e['lh']}" + (f"     right_h = {e['rh']}" if 'rh' in e else '')]
        if k in ('left', 'right'):
            h = e['lh'] if k == 'left' else e['rh']
            lines.append((f"{k} half + node {v}  =  2^{h}  =  {e['add']}", 'good'))
        rings = [(v - 1, ACTIVE)] if v else []
        rows = [(f'at {a}', f'+ {b}', 'good' if i == len(e['rows']) - 1 and k in ('left', 'right') else None)
                for i, (a, b) in enumerate(e['rows'])]
        rows = [r if r[2] else r[:2] for r in rows]
        total = sum(b for _, b in e['rows'])
        cap, sub, hold = words(e, notes)
        sc.frame([TreeView(level, styles=styles, edges=edges, rings=rings), TextView(lines, size=19)], cap, sub, hold,
                 side=MapView(rows, 'Counted so far', headers=('where', 'nodes'), empty='(nothing yet)'),
                 legend=legend, counters={'total': total})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for n in SAMPLES:                                          # both first attempts pass every sample
        assert left_height_only(make(n)) == first_gap(make(n)) == n
    assert left_height_only(make(HARD_HALF)) == 13 and first_gap(make(HARD_FULL)) == 14
    return [
        (build(HARD_HALF, 'Hard example: 10 nodes, and the last row stops in the left half. Answer 10.', NOTES_HALF),
         "The last row ends in the left half, so the half you skip is one level shorter. Always use the left height and all "
         "three samples pass, but here you'd say 13. The answer is 10."),
        (build(HARD_FULL, 'Hard example: 15 nodes, and every row is full. Answer 15.', NOTES_FULL),
         "The last row is full. Search it for the first gap and all three samples pass, but with no gap to find you'd say 14. "
         "The answer is 15."),
    ]


def main():
    args = cli()
    sc = build(N, 'root = [1,2,3,4,5,6]. A complete tree: the last row fills from the left.')
    finish(sc, 222, "Watch the root: both edges are 2 levels tall, so the left half has to be full, and four nodes are counted in one go.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
