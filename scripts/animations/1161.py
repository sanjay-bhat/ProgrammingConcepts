#!/usr/bin/env python3
"""#1161 Maximum Level Sum of a Binary Tree: take the queue out one whole level at a time, and remember the best sum.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 7, 0, 7, -8]                                          # LeetCode example 1
SAMPLES = [(MAIN, 2), ([989, None, 10250, 98693, -89388, None, None, None, -32127], 2)]

# Hard examples (interactive page only). The first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind, level) and hold the frame.
# 1) The best sum starts at 0.
HARD_NEGATIVE = [-9, -4, -6, -3, None, None, -2, -8]
NOTES_NEGATIVE = {
    ('start', 0): "Every value here is below 0. So no level will ever get above 0.",
    ('better', 1): "The best sum started below every possible sum. If it had started at 0, minus 9 wouldn't count as better.",
    ('better', 3): "Minus 5 is a bad sum, but it's the best one there is. 'Largest' can still mean below 0.",
    ('done', 0): "Start the best sum at 0, and no level ever beats it. Then you'd return 1.",
}
# 2) Stopping when the sums go down, and taking the later one of two equal levels.
HARD_DIP = [8, 3, -2, 4, None, None, 5, 2, None, None, 7]
NOTES_DIP = {
    ('worse', 2): "The sum went down from 8 to 1. It's tempting to stop here. But the next level doesn't know about that.",
    ('better', 3): "It went up again, and past the first level. So you have to look at all of the levels.",
    ('worse', 4): "This level also has 9. Equal isn't better, so the higher level in the tree keeps its place.",
    ('done', 0): "Stop at the first drop, and you'd return 1. Accept equal sums as better, and you'd return 4.",
}


class TreeNode:
    def __init__(self, val, at):
        self.val, self.at, self.left, self.right = val, at, None, None


def make(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (a, b) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return nodes[0]


def sums(level):
    """Level sums found without a queue: walk down and note the depth."""
    out = {}

    def down(node, d):
        if node:
            out[d] = out.get(d, 0) + node.val
            down(node.left, d + 1)
            down(node.right, d + 1)
    down(make(level), 1)
    return [out[d] for d in sorted(out)]


def right(level):
    s = sums(level)
    return s.index(max(s)) + 1


def from_zero(level):
    best, at = 0, 1
    for d, s in enumerate(sums(level), 1):
        if s > best:
            best, at = s, d
    return at


def stop_early(level):
    s = sums(level)
    d = 1
    while d < len(s) and s[d] > s[d - 1]:
        d += 1
    return d


def last_of_equals(level):
    s = sums(level)
    return max(d for d, x in enumerate(s, 1) if x == max(s))


def trace(values):
    events = []
    want = right(values)
    st = dict(queue=[], done=[], sums=[], now=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, queue=[n.at for n in st['queue']], done=list(st['done']), sums=list(st['sums']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxLevelSum(self, root):
            queue = deque([root])
            max_sum, best_level, level = float('-inf'), 1, 0
            st['queue'] = queue                                 # display only
            rec('start', level=0, best=None)
            while queue:
                level += 1
                level_sum = 0
                st['now'] = len(queue)                          # display only
                rec('level', level=level, best=best_level, size=len(queue))
                for _ in range(len(queue)):
                    node = queue.popleft()
                    level_sum += node.val
                    if node.left:  queue.append(node.left)
                    if node.right: queue.append(node.right)
                    st['done'].append(node.at)                  # display only
                    st['now'] -= 1                              # display only
                    rec('take', level=level, best=best_level, node=node.at, sum=level_sum, left=st['now'],
                        kids=[k.val for k in (node.left, node.right) if k])
                st['sums'].append(level_sum)                    # display only
                if level_sum > max_sum:
                    before = max_sum                            # display only
                    max_sum = level_sum
                    best_level = level
                    rec('better', level=level, best=best_level, sum=level_sum, before=before)
                elif True:                                      # display only
                    rec('worse', level=level, best=best_level, sum=level_sum, before=max_sum)
            try:                                                # so the step is tied to the return line
                return best_level
            finally:
                rec('done', level=0, best=best_level)

    assert Solution().maxLevelSum(make(values)) == want
    return events


def words(e, values):
    k, d = e['kind'], e['level']
    if k == 'start':
        return ("Put the root into the queue. We want the level with the largest sum.",
                "The best sum so far is minus infinity, so the first level will beat it, whatever it is.", KEY)
    if k == 'done':
        return (f"The queue is empty, so we've seen every level. Level {e['best']} has the largest sum: {max(e['sums'])}.",
                "Return the number of the level, not the sum.", END)
    if k == 'level':
        n = e['size']
        return (f"Level {d} starts. The queue holds {n} node{'' if n == 1 else 's'}, and {'that is' if n == 1 else 'those are'} the whole level.",
                "Count now, and take out exactly that many. Whatever joins later belongs to the next level." if d == 2 else '', KEY if d == 2 else STEP)
    if k == 'take':
        v, kids = values[e['node']], e['kids']
        join = 'It has no children.' if not kids else f"Its child {kids[0]} joins the queue." if len(kids) == 1 else f'Its children {kids[0]} and {kids[1]} join the queue.'
        return f"Take out {v}. The sum of level {d} is {e['sum']}{' so far' if e['left'] else ''}. {join}", '', STEP
    if k == 'better':
        return (f"Level {d} is done, with a sum of {e['sum']}. " + ("It's the first one, so it's the best so far." if d == 1 else f"That's more than {e['before']}, so it's the new best."), '', 1.8)
    same = e['sum'] == e['before']
    return (f"Level {d} is done, with a sum of {e['sum']}. That's {'the same as' if same else 'less than'} the best one, {e['before']}. So level {e['best']} stays.", '', 1.8)


def build(values, subtitle, notes=None):
    sc = Scene('#1161 Maximum Level Sum of a Binary Tree', subtitle, side_width=230)
    legend = [(ACTIVE, 'just taken out'), (style('gold')[1], 'this level'), (style('window')[1], 'waiting for later'), (style('good')[1], 'best level')]
    depth, kids = {0: 1}, TreeView.structure(values)
    for i in sorted(kids):
        depth.update({c: depth[i] + 1 for c in kids[i] if c is not None})
    for e in trace(values):
        k = e['kind']
        looks = {i: 'muted' for i in e['done']}
        looks.update({i: 'window' for i in e['queue']})
        if k in ('better', 'worse', 'done') or e['best'] and k in ('level', 'take') and e['level'] > 1:
            looks.update({i: 'good' for i in e['done'] if depth[i] == e['best']})
        if k == 'take':
            looks.update({i: 'gold' for i in e['done'] if depth[i] == e['level']})
            looks[e['node']] = 'active'
        if k == 'worse':
            looks.update({i: 'bad' for i in e['done'] if depth[i] == e['level']})
        cap, sub, hold = words(e, values)
        note = (notes or {}).get((k, e['level']))
        if note:
            sub, hold = note, max(hold, KEY)
        rows = [(f'level {d}', str(s), *(['good'] if d == e['best'] else [])) for d, s in enumerate(e['sums'], 1)]
        if k == 'take':
            rows.append((f"level {e['level']}", str(e['sum']) + (' ...' if e['left'] else ''), 'gold'))
        left = e.get('left', e.get('size', 0)) if k in ('level', 'take') else 0
        queue = [(str(values[i]), 'gold' if j < left else 'window') for j, i in enumerate(e['queue'])]
        sc.frame([TreeView(values, looks), QueueView(queue, 'Queue')], cap, sub, hold, legend=legend,
                 side=MapView(rows, 'Level sums', headers=('level', 'sum'), empty='(none yet)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for t, want in SAMPLES:                                     # the first attempts pass LeetCode's examples
        assert right(t) == from_zero(t) == stop_early(t) == last_of_equals(t) == want
    assert right(HARD_NEGATIVE) == 3 and from_zero(HARD_NEGATIVE) == 1
    assert right(HARD_DIP) == 3 and stop_early(HARD_DIP) == 1 and last_of_equals(HARD_DIP) == 4
    return [
        (build(HARD_NEGATIVE, 'Hard example: every value is negative. Answer: 3.', NOTES_NEGATIVE),
         "Start the best sum at 0, as you would for most sums. That passes both of LeetCode's examples. Here every level is below 0, so nothing ever beats that 0. "
         "You'd return 1, the level you started with. The right answer is 3, because minus 5 is the largest of the sums."),
        (build(HARD_DIP, 'Hard example: the sums go down, then up again, and then there is a tie. Answer: 3.', NOTES_DIP),
         "Stop as soon as a level is worse than the one before. That passes both examples too, and here you'd return 1. Or look at all levels, but compare with "
         "'at least as large'. Then the second 9 wins, and you'd return 4. The question asks for the smallest level with the largest sum, and that's 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: root = [1,7,0,7,-8,null,null]')
    finish(sc, 1161, "Watch the start of level 2: at that moment the queue holds one whole level, and nothing else.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
