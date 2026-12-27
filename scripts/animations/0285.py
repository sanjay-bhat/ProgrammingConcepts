#!/usr/bin/env python3
"""#285 Inorder Successor in BST: one walk from the root, remembering the last node that was larger than p.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = [20, 8, 22, 4, 12, None, None, None, None, 10, 14]        # LeetCode's two examples end after two or three steps
SAMPLES = [([2, 1, 3], 1, 2), ([5, 3, 6, 2, 4, None, None, 1], 6, None)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, value of the node), or by the kind alone, and hold the frame.
# 1) If there's nothing on the right of p, take its parent (or null, if the parent is smaller).
HARD_UP = [50, 10, 70, 5, 20, 60, 80, None, None, 15, 30, None, None, None, None, None, None, 25, 40]
NOTES_UP = {
    'start': "The 40 has no children, and its parent is the 30. That's smaller. So where's the answer?",
    ('cand', 50): "Remember this one well. It's the only time that we'll meet a larger value.",
    ('right', 30): "The parent of the 40 is too small as well. The candidate doesn't change.",
    'done': "It's four levels above the 40. Look only at the parent, and you'd say that there's no answer.",
}
# 2) Stop as soon as p is found.
HARD_DOWN = [50, 20, 70, 10, 45, 60, 80, None, None, 30, 48, None, None, None, None, 25, 35, None, None, None, 28]
NOTES_DOWN = {
    'start': "The 20 is only one step below the root. But its answer is much further down.",
    ('right', 20): "Stop here, and you'd return the 50. But everything on the right of the 20 is larger than 20, too.",
    ('cand', 45): "This is the right child of p. It's larger than 20, but there's still something on its left.",
    'done': "It's three levels below the 20. Stopping at p would have given 50, and the right child of p is 45.",
}


class TreeNode:
    def __init__(self, val, place):
        self.val, self.place, self.left, self.right = val, place, None, None


def grow(level):
    """LeetCode's list -> {place: node}, linked."""
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (a, b) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return nodes


def by_sorting(level, p):
    """The slow, certain answer: sort all the values, and take the one behind p."""
    vals = sorted(v for v in level if v is not None)
    return next((v for v in vals if v > p), None)


def right_side_or_parent(level, p):
    """First attempt 1: the smallest value on the right of p. If there's no right side, the parent, if it's larger."""
    kids, at = TreeView.structure(level), level.index(p)
    node = kids[at][1]
    if node is None:
        up = next((i for i, pair in kids.items() if at in pair), None)
        return level[up] if up is not None and level[up] > p else None
    while kids[node][0] is not None:
        node = kids[node][0]
    return level[node]


def stop_at_p(level, p):
    """First attempt 2: the same walk, but it ends when p is found."""
    kids, node, candidate = TreeView.structure(level), 0, None
    while level[node] != p:
        if p < level[node]:
            candidate, node = level[node], kids[node][0]
        else:
            node = kids[node][1]
    return candidate


def trace(level, target):
    events = []
    st = dict(low=target, high=None, best=None)                  # display only: the answer lies between low and high

    def rec(kind, node, at):
        """node: the one we decide about. at: the one we're standing on now."""
        events.append(dict(kind=kind, val=node and node.val, at=at and at.place, to=at and at.val, best=st['best'], low=st['low'], high=st['high']))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def inorderSuccessor(self, root, p):
            candidate = None
            node = root
            rec('start', node, node)

            while node:
                old = node                                       # display only
                if p.val < node.val:
                    candidate = node
                    st['best'] = st['high'] = node.val           # display only
                    rec('cand', old, node)
                    node = node.left
                    rec('left', old, node)
                else:
                    st['low'] = max(st['low'], node.val)         # display only
                    node = node.right
                    rec('right', old, node)
            try:                                                 # so the last step is tied to the return line
                return candidate
            finally:
                rec('done', None, None)

    nodes = grow(level)
    got = Solution().inorderSuccessor(nodes[0], nodes[level.index(target)])
    assert (got and got.val) == by_sorting(level, target)
    return events


def words(e, p, note, before):
    k, v, to, best = e['kind'], e['val'], e['to'], e['best']
    hold = KEY if note else STEP
    if k == 'start':
        return f"Start at the root. We want the smallest value that's larger than {p}.", note or "Each node gets one question: are you larger than p?", KEY
    if k == 'cand':
        if before is None:
            return f"{v} is larger than {p}. So it could be the answer, and we remember it.", note or "Something better would be smaller than this one, so it can only be on the left.", KEY
        return f"{v} is larger than {p}. It replaces the {before} as the candidate.", note or f"We don't have to compare them. It's on the left of the {before}, so it's smaller.", KEY
    if k == 'left':
        if to is None:
            return f"Look on the left of the {v}. There's nothing, so nobody beats the {v}.", note, hold
        return f"Go left, to the {to}. Something better than the {v} can only be here.", note, hold
    if k == 'right':
        where = f"Go right, to the {to}." if to is not None else "On its right, there's nothing."
        if v == p:
            return f"{v} is p itself. That isn't larger than p. {where}", note or "We don't stop here. The next larger value may be further down.", KEY
        return f"{v} is too small, and so is everything on its left. {where}", note, hold
    if best is None:
        return "We've left the tree, and there was never a candidate. The answer is null.", note, END
    return f"We've left the tree. The last candidate is the answer: {best}.", note, END


def build(level, p, subtitle, notes=None):
    sc = Scene('#285 Inorder Successor in BST: remember the best one so far', subtitle, height=660 if level is MAIN else 780)
    notes = notes or {}
    vals = sorted(v for v in level if v is not None)
    place = {v: i for i, v in enumerate(level) if v is not None}
    legend = [(style('gold')[1], 'p'), (ACTIVE, 'we are here'), (style('good')[1], 'candidate'), (style('muted')[1], 'ruled out')]
    before = None
    for e in trace(level, p):
        looks = {}
        for v in vals:
            if v <= e['low'] or (e['high'] is not None and v > e['high']):
                looks[v] = 'muted'
        if e['kind'] == 'start':
            looks = {}
        looks[p] = 'gold'
        if e['best'] is not None:
            looks[e['best']] = 'good'
        cap, sub, hold = words(e, p, notes.get((e['kind'], e['val']), notes.get(e['kind'], '')), before)
        before = e['best']
        rings = [] if e['at'] is None else [(e['at'], ACTIVE)]
        sc.frame([TreeView(level, styles={place[v]: s for v, s in looks.items()}, rings=rings),
                  ArrayView(vals, styles={i: looks[v] for i, v in enumerate(vals) if v in looks}, title='in order', indices=False, cell=44 if len(vals) < 14 else None)],
                 cap, sub, hold, legend=legend, counters={'p': p, 'candidate': 'none' if e['best'] is None else e['best']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, p, want in SAMPLES:                               # both first attempts pass LeetCode's examples
        assert by_sorting(level, p) == right_side_or_parent(level, p) == stop_at_p(level, p) == want
    assert by_sorting(HARD_UP, 40) == 50 and right_side_or_parent(HARD_UP, 40) is None
    assert by_sorting(HARD_DOWN, 20) == 25 and stop_at_p(HARD_DOWN, 20) == 50
    return [
        (build(HARD_UP, 40, 'Hard example: p = 40 has no children, and its parent is smaller. Answer: 50.', NOTES_UP),
         "Take the smallest value on the right of p. If there's no right side, take the parent, if it's larger. That passes both of LeetCode's examples. "
         "Here, the parent of the 40 is the 30, so you'd return null. The answer is four levels up."),
        (build(HARD_DOWN, 20, 'Hard example: p = 20 is near the top, and its answer is far below it. Answer: 25.', NOTES_DOWN),
         "Do the same walk, but stop when you find p. That passes both of LeetCode's examples too, because p has no right side there. "
         "Here, you'd return the 50, and never see the 45, the 30 and the 25."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 8, 'root = [20,8,22,4,12,null,null,null,null,10,14], p = 8')
    finish(sc, 285, "Watch what happens at the 8 itself. We don't stop there, and the candidate gets better twice after that.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
