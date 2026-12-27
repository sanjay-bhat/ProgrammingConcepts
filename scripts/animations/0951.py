#!/usr/bin/env python3
"""#951 Flip Equivalent Binary Trees: go down both trees at once, straight or crossed.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

N = None
MAIN = ([1, 2, 3, 4, 5, 6, N, N, N, 7, 8], [1, 3, 2, N, 6, 4, 5, N, N, N, N, 8, 7])    # LeetCode example 1
SAMPLES = [(MAIN, True), (([], []), True), (([], [1]), False)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's three examples.
# Notes are keyed by (kind of step, value in the first tree), and hold the frame.
# 1) Comparing which values are on each row.
HARD_ROWS = ([1, 2, 3, 4, 5, 6, N, N, N, 7], [1, 3, 2, 6, 5, 4, N, N, N, N, 7])
NOTES_ROWS = {
    ('equal', 1): "Every row holds the same values in both trees. But that isn't enough.",
    ('gap', 5): "In the first tree, the 5 is under the 2. In the second one, it's under the 3.",
    ('no', 2): "A flip only swaps left and right. It can't give the 5 another parent.",
    ('done', 1): "Row by row, the two trees look the same. The 5 has the wrong parent, and no flip can repair that.",
}
# 2) Flipping whenever the two left children don't match, also when both are missing.
HARD_GAPS = ([1, 2, 3, N, 4, 5, N, 6, 7], [1, 3, 2, N, 5, N, 4, N, N, 7, 6])
NOTES_GAPS = {
    ('equal', 2): "Both have an empty place on the left. Nothing with nothing is a match, too.",
    ('ok', 2): "No flip was needed at the 2. A flip would have put the 4 on the other side.",
    ('done', 1): "An empty place counts like any other child. Then no special rule is needed for it.",
}


class TreeNode:
    def __init__(self, val, place):
        self.val, self.place, self.left, self.right = val, place, None, None


def grow(level):
    """LeetCode's list -> linked nodes that remember their place in the list."""
    if not level:
        return None
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (a, b) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return nodes[0]


def parents(node, above=None):
    """{value: the value of its parent}. No flip changes this, and it's all that has to be equal."""
    if node is None:
        return {}
    return {node.val: above} | parents(node.left, node.val) | parents(node.right, node.val)


def by_rows(a, b):
    """First attempt 1: the same values on each row, in any order."""
    a, b = [a] if a else [], [b] if b else []
    while a or b:
        if {n.val for n in a} != {n.val for n in b}:
            return False
        a, b = ([c for n in row for c in (n.left, n.right) if c] for row in (a, b))
    return True


def by_left_child(a, b):
    """First attempt 2: straight if both have a left child with the same value, and a flip in all other cases."""
    if not a or not b:
        return a is b
    if a.val != b.val:
        return False
    if a.left and b.left and a.left.val == b.left.val:
        return by_left_child(a.left, b.left) and by_left_child(a.right, b.right)
    return by_left_child(a.left, b.right) and by_left_child(a.right, b.left)


def trace(first, second):
    events = []
    st = dict(crossing=[], crossed=set(), equal=[set(), set()], good=[set(), set()])

    def rec(kind, a, b, **kw):
        events.append(dict(kind=kind, a=a and a.val, b=b and b.val, at=(a and a.place, b and b.place),
                           equal=[set(s) for s in st['equal']], good=[set(s) for s in st['good']], **kw))

    def places(node):
        return set() if node is None else {node.place} | places(node.left) | places(node.right)

    def close(a, b):
        """Display only: the pair is decided."""
        ok = parents(a) == parents(b)
        if ok:
            st['good'][0] |= places(a)
            st['good'][1] |= places(b)
        else:
            st['equal'][0].discard(a.place)
            st['equal'][1].discard(b.place)
        rec('done' if a.place == 0 else 'ok' if ok else 'no', a, b, ok=ok, crossed=a.place in st['crossed'])

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def flipEquiv(self, root1, root2) -> bool:
            if st['crossing']:                                   # display only: the caller starts the crossed way
                rec('flip', *st['crossing'].pop())
            if not root1 and not root2:
                return True
            if not root1 or not root2:
                rec('gap', root1, root2)
                return False
            if root1.val != root2.val:
                rec('differ', root1, root2)
                return False

            leaf = not any((root1.left, root1.right, root2.left, root2.right))    # display only
            st['equal'][0].add(root1.place)                      # display only
            st['equal'][1].add(root2.place)                      # display only
            if leaf:                                             # display only
                st['good'][0].add(root1.place)
                st['good'][1].add(root2.place)
            rec('leaf' if leaf else 'equal', root1, root2)
            if self.flipEquiv(root1.left, root2.left) and self.flipEquiv(root1.right, root2.right):
                try:                                             # so the step is tied to the return line
                    return True
                finally:
                    if not leaf:
                        close(root1, root2)
            st['crossing'].append((root1, root2))                # display only
            st['crossed'].add(root1.place)                       # display only
            try:                                                 # so the step is tied to the return line
                return self.flipEquiv(root1.left, root2.right) and self.flipEquiv(root1.right, root2.left)
            finally:
                close(root1, root2)

    a, b = grow(first), grow(second)
    assert Solution().flipEquiv(a, b) == (parents(a) == parents(b)) == events[-1]['ok']
    return events


def words(e, note, seen):
    k, a, b = e['kind'], e['a'], e['b']
    hold = KEY if note or k not in seen else STEP
    if k == 'equal':
        return f"{a} and {b} are equal. We compare their children straight: left with left, right with right.", note or ("No flip ever moves the node itself, so these two have to be equal." if k not in seen else ''), hold
    if k == 'leaf':
        return f"{a} and {b} are equal, and there's nothing below them. They match.", note, hold
    if k == 'differ':
        return f"{a} and {b} are different. This way doesn't work.", note or ("One look is enough. We don't have to go deeper." if k not in seen else ''), hold
    if k == 'gap':
        return f"The {b if a is None else a} meets an empty place in the {'first' if a is None else 'second'} tree. This way doesn't work.", note, hold
    if k == 'flip':
        return f"So we try the children of the {a} crossed: left with right, and right with left.", note, KEY
    if k == 'ok':
        return f"Everything below the {a} matches{', with a flip at the ' + str(a) if e['crossed'] else ' as it is'}.", note, KEY if note else STEP
    if k == 'no':
        return f"Neither way works at the {a}. These two parts can't be made equal.", note, KEY
    if e['ok']:
        return "Both sides of the root match. The answer is true.", note or "At each node, one look was enough to choose the way.", END
    return "Neither way works at the root. The answer is false.", note, END


class Row(View):
    """Views side by side, each with a small title above it."""

    def __init__(self, views, titles):
        self.views, self.titles = views, titles

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        gap = 30
        w = (x1 - x0 - gap * (len(self.views) - 1)) / len(self.views)
        used = 0
        for k, (v, t) in enumerate(zip(self.views, self.titles)):
            bx = x0 + k * (w + gap)
            p.text((bx + w / 2, y0 + 8), t, 'bold', 16, MUTED, 'mm')
            v.draw(p, (bx, y0 + 24, bx + w, y1))
            used = max(used, v.used + 24)
        self.used = used


def build(example, subtitle, notes=None):
    sc = Scene('#951 Flip Equivalent Binary Trees: straight or crossed', subtitle, height=610)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'compared now'), (style('window')[1], 'equal, still open'), (style('good')[1], 'matches completely'), (style('bad')[1], 'no match')]
    for e in trace(*example):
        k = e['kind']
        cap, sub, hold = words(e, notes.get((k, e['a']), ''), seen)
        seen.add(k)
        views = []
        for t in (0, 1):
            looks = {i: 'window' for i in e['equal'][t]} | {i: 'good' for i in e['good'][t]}
            at = e['at'][t]
            if at is not None and k not in ('ok', 'done'):
                looks[at] = 'bad' if k in ('differ', 'gap', 'no') else 'good' if k == 'leaf' else 'active'
            if k == 'done' and not e['ok']:
                looks[0] = 'bad'
            rings = [(at, ACTIVE)] if at is not None else []
            edges = {(at, c): 'active' for c in TreeView.structure(example[t])[at] if c is not None} if k in ('equal', 'flip') else {}
            views.append(TreeView(example[t], styles=looks, edges=edges, rings=rings))
        sc.frame(Row(views, ['first tree', 'second tree']), cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for (a, b), want in SAMPLES:                                 # both first attempts pass LeetCode's examples
        assert (parents(grow(a)) == parents(grow(b))) == by_rows(grow(a), grow(b)) == by_left_child(grow(a), grow(b)) == want
    a, b = HARD_ROWS
    assert parents(grow(a)) != parents(grow(b)) and by_rows(grow(a), grow(b))
    a, b = HARD_GAPS
    assert parents(grow(a)) == parents(grow(b)) and not by_left_child(grow(a), grow(b))
    return [
        (build(HARD_ROWS, 'Hard example: every row holds the same values. The answer is false.', NOTES_ROWS),
         "A flip keeps every value on its row, so compare the rows. That passes all three of LeetCode's examples. "
         "Here, the rows are the same as well, but the 5 has moved from the 2 to the 3. You'd say true, and it's false."),
        (build(HARD_GAPS, 'Hard example: nothing on the left, in both trees. The answer is true.', NOTES_GAPS),
         "If both nodes have the same left child, go straight, and otherwise flip. That passes all three of LeetCode's examples too. "
         "But at the 2, there's no left child in either tree. A flip there would be wrong, and you'd say false."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: [1,2,3,4,5,6,null,null,null,7,8] and [1,3,2,null,6,4,5,null,null,null,null,8,7]')
    finish(sc, 951, "Watch the pairs. At each node, the children match straight, or crossed, or not at all.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
