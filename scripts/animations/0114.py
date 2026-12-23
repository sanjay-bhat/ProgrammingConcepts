#!/usr/bin/env python3
"""#114 Flatten Binary Tree: hang the right side on the end of the left side, then move the left side over.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. Nodes stay where they were in the
original tree, so what you see changing is only the pointers.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

LEVEL = [1, 2, 5, 3, 4, None, 6]          # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by (kind, value of
# cur, value of rightmost or None) and replace that frame's second caption line
# (held as a KEY moment).
# 1) A node with a left child and nothing on its right. "Only rewire when there
#    are two children, otherwise there's nothing to save" passes all three
#    samples and leaves 3 hanging on the left here.
HARD1 = [4, 1, 5, 6, None, 3, None, 2]
HARD1_NOTES = {
    ('look', 1, None): "1 started with only a left child, but it was just given 5 on its right. So this one is an ordinary case.",
    ('look', 5, None): "Nothing on the right of 5. It's tempting to say there's nothing to save, and skip it.",
    ('swing', 5, 3): "Hanging an empty right side did no harm, and 3 still had to move over. Same steps, no special case.",
    ('done', None, None): "Skipping nodes with no right child leaves 3 on the left of 5, so the list would stop at 5.",
}
# 2) The left side's right edge is two steps long, and its end still has a left
#    child. Stepping right once (an if, not a while) passes all three samples
#    and loses 9 and 2 here.
HARD2 = [8, 3, 6, 1, 7, None, None, None, None, 5, 9, None, None, 2]
HARD2_NOTES = {
    ('tail', 8, 7): "One step right. Stop here and 6 would replace 9 on the right of 7, and 9 and 2 would be lost.",
    ('hook', 8, 9): "2 should come before 6, and it's still on the left of 9. That's fine: it slides in when cur gets to 9.",
    ('swing', 9, 2): "And there it is. 2 went in between 9 and 6, exactly where it belongs.",
    ('done', None, None): "Taking only one step right gives 8 3 1 7 5 6. The search has to go all the way to the end.",
}


class TreeNode:
    def __init__(self, val):
        self.val, self.left, self.right = val, None, None


def make_tree(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i]) for i in kids}
    for i, (l, r) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(l), nodes.get(r)
    return list(nodes.values())


def read(root):
    """Follow the right pointers. None in the list marks a leftover left child."""
    out = []
    while root:
        out.append(root.val)
        if root.left:
            out.append(None)
        root = root.right
    return out


def only_two_children(root):
    """First attempt 1: rewire only when there's a right side to save."""
    cur = root
    while cur:
        if cur.left and cur.right:
            tail = cur.left
            while tail.right:
                tail = tail.right
            tail.right, cur.right, cur.left = cur.right, cur.left, None
        cur = cur.right


def one_step_right(root):
    """First attempt 2: look one step to the right for the end of the left side."""
    cur = root
    while cur:
        if cur.left:
            tail = cur.left
            if tail.right:
                tail = tail.right
            tail.right, cur.right, cur.left = cur.right, cur.left, None
        cur = cur.right


def trace(level):
    nodes = make_tree(level)
    events = []

    def rec(kind, cur=None, rightmost=None, **kw):
        val = lambda n: n.val if n else None
        events.append(dict(kind=kind, cur=val(cur), rm=val(rightmost), **kw,
                           links=[(n.val, val(n.left), val(n.right)) for n in nodes]))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def flatten(self, root) -> None:
            cur = root
            rec('start', cur)
            while cur:
                if cur.left:
                    rec('look', cur)
                    rightmost = cur.left
                    rec('tail', cur, rightmost, step=0)
                    while rightmost.right:
                        rightmost = rightmost.right
                        rec('tail', cur, rightmost, step=1)
                    rightmost.right = cur.right
                    rec('hook', cur, rightmost)
                    cur.right       = cur.left
                    cur.left        = None
                    rec('swing', cur, rightmost)
                else:
                    rec('look', cur)
                cur = cur.right
            rec('done')

    Solution().flatten(nodes[0])
    events[-1]['ans'] = read(nodes[0])
    return events


def chain(e, root):
    """Values reached so far by following right pointers from the root."""
    right = {v: r for v, _, r in e['links']}
    out, v = [], root
    while v is not None:
        out.append(v)
        v = right[v]
    return out


def words(e, seen, notes=None):
    cap, sub, hold = _words(e, seen)
    if notes is not None:
        key = (e['kind'], e['cur'], e['rm'])
        if key in notes:
            return cap, notes[key], (END if e['kind'] == 'done' else KEY)
        if hold == KEY:
            hold = STEP
    return cap, sub, hold


def _words(e, seen):
    k, cur, rm = e['kind'], e['cur'], e['rm']
    left = {v: l for v, l, _ in e['links']}
    right = {v: r for v, _, r in e['links']}
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return ("Turn the tree into one line using only right pointers, in root, left, right order.",
                "Orange arrows are right pointers, grey ones are left pointers. Every grey one has to go.", STEP)
    if k == 'look':
        if left[cur] is None:
            nxt = right[cur]
            return (f"{cur} has nothing on its left. " + (f"Move on to {nxt}." if nxt is not None else "It's the end of the line."), "", QUICK * 2.2)
        r = right[cur]
        if r is None:
            return (f"{cur} has {left[cur]} on its left and nothing on its right.", "", STEP)
        return (f"{cur} has {left[cur]} on its left and {r} on its right. The left side must come first.",
                f"Move {left[cur]} to the right straight away and we'd lose {r}. So {r} needs a new place first." if first else "", STEP)
    if k == 'tail':
        end = right[rm] is None
        if end:
            return (f"{rm} has nothing on its right, so this is where the left side ends.",
                    "Everything on the left comes before the right side. So the right side can hang here." if 'end' not in seen and not seen.add('end') else "",
                    KEY if e['step'] and 'endkey' not in seen and not seen.add('endkey') else STEP)
        return (f"Look for the end of the left side. Start at {rm}, and keep going right." if not e['step'] else f"Go right to {rm}. It isn't the end yet.", "", STEP)
    if k == 'hook':
        r = right[cur]
        if r is None:
            return (f"Hang {cur}'s right side under {rm}. It's empty, so nothing changes.", "", STEP)
        return (f"Point {rm}'s right at {r}. Now {r} is safe.",
                f"For a moment both {cur} and {rm} point at {r}." if first else "", STEP)
    if k == 'swing':
        return (f"Move {right[cur]} over to the right of {cur}, and empty the left.",
                f"{cur} is finished: its next node is right, and nothing is left behind." if first else "", STEP)
    return (f"Flat: {' '.join(map(str, e['ans']))}.",
            "No new nodes and no extra memory, just pointers moved. Each edge is walked at most twice: O(n) time.", END)


def layout(level, lower):
    """Fixed spot for every node: in-order from left to right, depth from top to bottom.
    `lower` = {value: row} draws a node further down, where a new pointer would cross another node."""
    kids = TreeView.structure(level)
    order, depth = [], {}

    def walk(i, d):
        if i is None:
            return
        depth[i] = d
        walk(kids[i][0], d + 1)
        order.append(i)
        walk(kids[i][1], d + 1)
    walk(0, 0)
    n, deep = max(1, len(order) - 1), max(1, max(depth.values()))
    return {level[i]: (k / n, lower.get(level[i], depth[i]) / deep) for k, i in enumerate(order)}


def build(level, notes=None, lower=()):
    sc = Scene('#114 Flatten Binary Tree: park the right side, then move the left side over',
               'Nodes keep their original places. Orange = right pointer, grey = left pointer.', height=720, side_width=270)
    legend = [(ACTIVE, 'cur'), (style('gold')[1], 'rightmost'), (style('good')[1], 'in the line')]
    pos, seen = layout(level, dict(lower)), set()
    for e in trace(level):
        k, cur, rm = e['kind'], e['cur'], e['rm']
        edges, est = [], {}
        for v, l, r in e['links']:
            if l is not None:
                edges.append((v, l))
            if r is not None and (v, r) not in edges:
                edges.append((v, r))
            if r is not None:
                est[(v, r)] = 'active'
        line = chain(e, level[0])
        done = line if k == 'done' else line[:line.index(cur) + (1 if k == 'swing' else 0)] if cur in line else []
        styles = {v: 'good' for v in done}
        if cur is not None:
            styles[cur] = 'active'
        if rm is not None:
            styles[rm] = 'gold'
        rings = [(cur, ACTIVE)] if cur is not None else []
        ptrs = [('cur', str(cur) if cur is not None else 'null', 'active')]
        if rm is not None:
            ptrs.append(('rightmost', str(rm), 'gold'))
        cap, sub, hold = words(e, seen, notes)
        row = ListView(line, styles={j: styles.get(v, 'plain') for j, v in enumerate(line)}, room=8)
        sc.frame([GraphView(pos, edges, directed=True, styles=styles, edge_styles=est, rings=rings, height=290),
                  TextView([], title='Following right pointers from the root'), row],
                 cap, sub, hold, side=MapView(ptrs, 'Pointers', headers=('name', 'on')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, wrong, right, bad in ((HARD1, only_two_children, [4, 1, 6, 2, 5, 3], [4, 1, 6, 2, 5, None]),
                                     (HARD2, one_step_right, [8, 3, 1, 7, 5, 9, 2, 6], [8, 3, 1, 7, 5, 6])):
        nodes = make_tree(level)
        wrong(nodes[0])
        assert trace(level)[-1]['ans'] == right and read(nodes[0]) == bad
        for lvl, want in ((LEVEL, [1, 2, 3, 4, 5, 6]), ([0], [0])):              # the samples pass
            nodes = make_tree(lvl)
            wrong(nodes[0])
            assert read(nodes[0]) == want
        wrong(None)
    return [(build(HARD1, HARD1_NOTES),
             "5 has a left child and nothing on its right. Rewire only the nodes with two children and every sample "
             "passes, but here 3 is left hanging on the left and never joins the line."),
            (build(HARD2, HARD2_NOTES, lower={6: 3}),
             "The end of the left side is two steps to the right, not one. Step right once and every sample passes, "
             "but here 9 and 2 are cut off and lost.")]


def main():
    args = cli()
    sc = build(LEVEL)
    finish(sc, 114, "Watch 5: before 2 can move over to the right of 1, the right side is hung under 4, the end of the "
                    "left side, so it isn't lost.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
