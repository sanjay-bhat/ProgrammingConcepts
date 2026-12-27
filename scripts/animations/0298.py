#!/usr/bin/env python3
"""#298 Binary Tree Longest Consecutive Sequence: carry the length of the path down to each node.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, None, 3, 2, 4, None, None, None, 5]                   # LeetCode example 1
SAMPLES = [(MAIN, 3), ([2, None, 3, 2, None, 1], 2)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, place in the list), or by the kind alone, and hold the frame.
# 1) Keeping the old count after a gap, where it has to go back to 1.
HARD_GAP = [1, 2, 5, 3, 4, 4, 6, 7, None, None, None, None, None, None, None, None, 8, None, 9]
NOTES_GAP = {
    'start': "On the left, there's 1, 2, 3 and further down 7, 8, 9. Between them, there's a gap.",
    ('push', 7): "The path that ended at the 3 is over. Its count of 3 must not come along.",
    ('push', 18): "Two paths of three nodes, one below the other. They aren't one long path.",
    'done': "Keep the old count at the 7, and the 9 would get a count of 5.",
}
# 2) Asking the children first, and adding one to the longer side when only the other one fits.
HARD_SIDE = [4, 5, 9, 6, 2, 10, None, None, None, 3, None, None, 11, None, None, None, 12]
NOTES_SIDE = {
    'start': "The 5 fits below the 4, and the 9 doesn't. But the longer path hangs under the 9.",
    ('push', 2): "A path of four nodes starts here. The 4 above it isn't part of it.",
    ('push', 1): "This is the child that fits. The path through the 4 goes this way, and it's shorter.",
    'done': "Ask both children, take the longer side, and add one because a child fits: you'd get 5 at the root.",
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


def from_every_node(level):
    """The slow, certain answer: start at each node, and walk down as long as it fits."""
    kids = TreeView.structure(level)

    def down(i):
        return 1 + max([down(c) for c in kids[i] if c is not None and level[c] == level[i] + 1], default=0)
    return max(down(i) for i in kids)


def keeps_the_count(level):
    """First attempt 1: a child that doesn't fit gets the parent's count, not 1."""
    kids, todo, best = TreeView.structure(level), [(0, 1)], 0
    while todo:
        i, run = todo.pop()
        best = max(best, run)
        todo += [(c, run + (level[c] == level[i] + 1)) for c in kids[i] if c is not None]
    return best


def longer_side(level):
    """First attempt 2: if any child fits, add one to the longer side."""
    kids, best = TreeView.structure(level), [0]

    def ask(i):
        if i is None:
            return 0
        sides = max(ask(kids[i][0]), ask(kids[i][1]))
        fits = any(c is not None and level[c] == level[i] + 1 for c in kids[i])
        best[0] = max(best[0], sides + 1 if fits else 1)
        return sides + 1 if fits else 1
    ask(0)
    return best[0]


def trace(level):
    events, counts, links = [], {0: 1}, {}
    st = dict(best=0, end=None)

    def rec(kind, todo, node=None, up=None, run=None):
        events.append(dict(kind=kind, at=node and node.place, val=node and node.val, up=up and up.val, run=run, left=[(n.place, n.val, r) for n, r in todo],
                           counts=dict(counts), links=dict(links), **st))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def longestConsecutive(self, root):
            best = 0
            todo = [(root, 1)]
            rec('start', todo)

            while todo:
                node, run = todo.pop()
                best = max(best, run)
                new = best > st['best']                          # display only
                st.update(best=best, end=node.place if new else st['end'])
                rec('better' if new else 'visit', todo, node, run=run)

                for child in (node.left, node.right):
                    if child:
                        longer = run + 1 if child.val == node.val + 1 else 1
                        counts[child.place] = longer             # display only
                        links[(node.place, child.place)] = longer > 1
                        rec('push', todo + [(child, longer)], child, node, longer)
                        todo.append((child, longer))

            try:                                                 # so the last step is tied to the return line
                return best
            finally:
                rec('done', todo)

    assert Solution().longestConsecutive(grow(level)) == from_every_node(level)
    return events


def words(e, note, seen):
    k, v, run = e['kind'], e['val'], e['run']
    hold = KEY if note else STEP
    if k == 'start':
        return "The root has no parent, so a path starts here. Its count is 1.", note or "The count says how many nodes the path has that ends at this node.", KEY
    if k == 'push':
        if run > 1:
            return (f"The {v} is one more than the {e['up']}. The path goes on, so its count is {run}.",
                    note or ("We only need the parent's count. How the path got there doesn't matter." if 'fits' not in seen else ''), KEY if note or 'fits' not in seen else STEP)
        return (f"The {v} isn't one more than the {e['up']}. A new path starts here, so its count is 1.",
                note or ("What came before is worth nothing after a gap." if 'gap' not in seen else ''), KEY if note or 'gap' not in seen else STEP)
    if k == 'better':
        return f"Take the {v} out. Its count is {run}, and that's the best so far.", note, hold
    if k == 'visit':
        return f"Take the {v} out. Its count is {run}, so the best stays {e['best']}.", note, hold
    return f"Nobody is waiting any more. The longest path has {e['best']} nodes.", note or "Each node was visited once.", END


def build(level, subtitle, notes=None):
    sc = Scene('#298 Longest Consecutive Sequence: carry the count down', subtitle, side_width=230, height=580 if level is MAIN else 680)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'we are here'), (style('window')[1], 'waiting'), (style('good')[1], 'longest path so far')]
    for e in trace(level):
        k, at = e['kind'], e['at']
        cap, sub, hold = words(e, notes.get((k, at), notes.get(k, '')), seen)
        seen.add(k if k != 'push' else 'fits' if e['run'] > 1 else 'gap')
        up = {b: a for a, b in e['links']}
        path = [] if e['end'] is None else [e['end']]
        while path and e['counts'][path[-1]] > 1:
            path.append(up[path[-1]])
        looks = {i: 'muted' for i in e['counts']} | {i: 'window' for i, _, _ in e['left']} | {i: 'good' for i in path}
        if at is not None:
            looks[at] = 'active'
        edges = {ab: 'good' if fits else 'bad' for ab, fits in e['links'].items()}
        sc.frame(TreeView(level, styles=looks, labels={i: f'count {c}' for i, c in e['counts'].items()}, edges=edges, rings=[] if at is None else [(at, ACTIVE)]),
                 cap, sub, hold, legend=legend, counters={'best': e['best']},
                 side=StackView([(f'{v}, count {r}', 'window') for _, v, r in e['left']], title='To do', note='the top one is next', empty='(empty)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, want in SAMPLES:
        assert from_every_node(level) == keeps_the_count(level) == longer_side(level) == want
    assert from_every_node(HARD_GAP) == 3 and keeps_the_count(HARD_GAP) == 5
    assert from_every_node(HARD_SIDE) == 4 and longer_side(HARD_SIDE) == 5
    return [
        (build(HARD_GAP, 'Hard example: two paths, one below the other, with a gap between them. Answer: 3.', NOTES_GAP),
         "Leave the count as it is when a number doesn't fit. That passes both of LeetCode's examples. "
         "But here, 1, 2, 3 and 7, 8, 9 would be added up across the gap, and you'd get 5. The answer is 3."),
        (build(HARD_SIDE, 'Hard example: the child that fits has the shorter path. Answer: 4.', NOTES_SIDE),
         "Ask both children how long their paths are, take the longer one, and add 1 if a child fits. That passes both of LeetCode's examples. "
         "But here, the longer path hangs under the 9, and the child that fits is the 5. You'd get 5. The answer is 4."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: root = [1,null,3,2,4,null,null,null,5]')
    finish(sc, 298, "Watch the 3 at the beginning. It doesn't fit after the 1, so its count is 1, and the longest path starts there.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
