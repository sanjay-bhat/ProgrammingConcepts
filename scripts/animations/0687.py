#!/usr/bin/env python3
"""#687 Longest Univalue Path: both arms count for the answer, but only one goes up to the parent.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 4, 5, 4, 4, None, 5]                                  # LeetCode example 2
SAMPLES = [([5, 4, 5, 1, 1, None, 5], 2), (MAIN, 2)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, place in the list), or by the kind alone, and hold the frame.
# 1) Reporting both arms to the parent.
HARD_FORK = [4, 4, 9, 4, 4, None, None, 4, None, None, 4]
NOTES_FORK = {
    'start': "The upper 4 on the left has two long sides, and there's another 4 above it.",
    ('join', 3): "The two arms make a path of 4 steps that turns here. That's a candidate for the answer.",
    ('join', 1): "Only one arm of 2 goes up, plus one step. With both arms, it'd be 5, but that path would fork.",
    'done': "Add both arms on the way up, and you'd get 5. But no path without a fork is that long.",
}
# 2) Keeping an arm across a node with another value.
HARD_BREAK = [5, 5, 3, 1, 5, None, 4, 5, None, None, None, None, None, 5, None, 5]
NOTES_BREAK = {
    'start': "There are six 5s in this tree. But a 1 sits between them.",
    ('skip', 7): "Below the 1, there's an arm of 2. It ends here. The 1 can't pass it on, because it isn't a 5.",
    ('skip', 3): "The arm of the 1 is 0, and even that isn't used. The way down to the lower 5s is closed.",
    'done': "If the 1 passed on the arm of 2 from below, the 5 above it would join it with another arm, and you'd get 3.",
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
    """The slow, certain answer: from each node, walk in all directions over equal values. Returns the longest path as a list."""
    near = {i: [] for i in TreeView.structure(level)}
    for i, pair in TreeView.structure(level).items():
        for c in pair:
            if c is not None and level[c] == level[i]:
                near[i].append(c)
                near[c].append(i)
    best, todo = [], [[i] for i in near]
    while todo:
        path = todo.pop()
        best = max(best, path, key=len)
        todo += [path + [j] for j in near[path[-1]] if j not in path]
    return best


def first_attempt(level, fork=False, through=False):
    """The recursive version, but both arms go up (fork=True), or an arm survives a node with another value (through=True)."""
    best = 0

    def arm(node):
        nonlocal best
        if node is None:
            return 0
        sides = []
        for child in (node.left, node.right):
            down = arm(child)
            same = child is not None and child.val == node.val
            sides.append(down + 1 if same else down if through else 0)
        best = max(best, sum(sides))
        return sum(sides) if fork else max(sides)
    arm(grow(level))
    return best


def trace(level):
    events = []
    st = dict(order=[], arm=None, best=0, done=set())

    def rec(kind, node=None, up=None, **kw):
        arms = {} if st['arm'] is None else {n.place: a for (n, _), a in zip(st['order'], st['arm'])}
        events.append(dict(kind=kind, at=node and node.place, val=node and node.val, up=up and up.place, over=up and up.val,
                           arms=arms, best=st['best'], done=set(st['done']), size=len(st['order']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def longestUnivaluePath(self, root) -> int:
            if not root:
                return 0

            order = [(root, -1)]
            for i, (node, _) in enumerate(order):
                for child in (node.left, node.right):
                    if child:
                        order.append((child, i))
            st['order'] = order                                  # display only
            rec('start')

            arm = [0] * len(order)
            best = 0
            st['arm'] = arm                                      # display only
            rec('zero')

            for i in range(len(order) - 1, 0, -1):
                node, up = order[i]
                st['done'].add(node.place)                       # display only
                if node.val != order[up][0].val:
                    rec('skip', node, order[up][0], own=arm[i])
                    continue
                length = arm[i] + 1
                there, before = arm[up], best                    # display only
                best = max(best, arm[up] + length)
                st['best'] = best                                # display only
                rec('join', node, order[up][0], length=length, there=there, better=best > before)
                arm[up] = max(arm[up], length)
                if there:                                        # display only: the parent had to choose
                    rec('keep', node, order[up][0], length=length, there=there)
            try:                                                 # so the last step is tied to the return line
                return best
            finally:
                rec('done')

    assert Solution().longestUnivaluePath(grow(level)) == len(from_every_node(level)) - 1
    return events


def steps(n):
    return '1 step' if n == 1 else f'{n} steps'


def words(e, note, seen):
    k, v, over = e['kind'], e['val'], e['over']
    if k == 'start':
        return "We list all the nodes, parents before their children, and read the list from the back.", note or "That way, every node comes after everything below it.", KEY
    if k == 'zero':
        return "Every node starts with an arm of 0.", "An arm is the longest way down over nodes with the same value.", STEP
    if k == 'skip':
        return f"This {v} hangs under a {over}. That's another value, so it can't make an arm longer.", note, KEY if note or k not in seen else STEP
    if k == 'join':
        if e['there']:
            cap = f"This {v} brings {steps(e['length'])}, and its parent has {steps(e['there'])} already. Together, that's {e['length'] + e['there']}."
            return cap, note or "The path comes up on one side, turns at the parent, and goes down on the other.", KEY
        cap = f"This {v} has the same value as its parent. Its arm is {e['length'] - 1}, and one step more makes {e['length']}."
        return cap, note or ("It's the parent's first arm. So far, the path goes straight down." if k not in seen else ''), KEY if note or k not in seen else STEP
    if k == 'keep':
        big = max(e['length'], e['there'])
        return f"But for the way up, the parent keeps only one arm: {steps(big)}.", note or "A path that comes from above can't go down on both sides.", KEY
    return f"All the nodes have reported. The longest path has {steps(e['best'])}.", note, END


def build(level, subtitle, notes=None):
    sc = Scene('#687 Longest Univalue Path: one arm for the parent', subtitle, height=570 if level is MAIN else 730 if len(level) > 14 else 650)
    notes, seen = notes or {}, set()
    path = from_every_node(level)
    legend = [(ACTIVE, 'reports'), (style('window')[1], 'its parent'), (style('muted')[1], 'has reported'), (style('good')[1], 'longest path')]
    for e in trace(level):
        k, at, up = e['kind'], e['at'], e['up']
        cap, sub, hold = words(e, notes.get((k, at), notes.get(k, '')), seen)
        seen.add(k)
        looks = {i: 'muted' for i in e['done']}
        edges = {}
        if at is not None:
            looks[at], looks[up] = 'active', 'window'
            edges = {(up, at): 'bad' if k == 'skip' else 'active'}
        if k == 'done':
            looks = {i: 'good' if i in path else 'muted' for i in e['arms']}
            edges = {(min(a, b), max(a, b)): 'good' for a, b in zip(path, path[1:])}
        sc.frame(TreeView(level, styles=looks, labels={i: f'arm {a}' for i, a in e['arms'].items()}, edges=edges),
                 cap, sub, hold, legend=legend, counters={'best': e['best']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert len(from_every_node(level)) - 1 == first_attempt(level) == first_attempt(level, fork=True) == first_attempt(level, through=True) == want
    assert (first_attempt(HARD_FORK), first_attempt(HARD_FORK, fork=True)) == (4, 5)
    assert (first_attempt(HARD_BREAK), first_attempt(HARD_BREAK, through=True)) == (2, 3)
    return [
        (build(HARD_FORK, 'Hard example: a node with two long arms, and one more 4 above it. Answer: 4.', NOTES_FORK),
         "Add both arms, and report the sum to the parent. That passes both of LeetCode's examples. "
         "Here, the 4 below the root would report 4, and the root would make it 5. But that path would have to fork."),
        (build(HARD_BREAK, 'Hard example: a different value in the middle of the 5s. Answer: 2.', NOTES_BREAK),
         "Make the arm one step longer if the value is the same, and otherwise just pass it on. That passes both of LeetCode's examples too. "
         "Here, an arm of 2 would slip past the 1, and you'd get 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: root = [1,4,5,4,4,null,5]')
    finish(sc, 687, "Watch the upper 4. It joins its two arms for the answer, but only one of them may go further up.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
