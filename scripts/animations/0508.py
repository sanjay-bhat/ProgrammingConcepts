#!/usr/bin/env python3
"""#508 Most Frequent Subtree Sum: read the nodes from the back, count each finished sum, hand it up.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [5, 2, -3]                                                # LeetCode example 1
SAMPLES = [(MAIN, [-3, 2, 4]), ([5, 2, -5], [2])]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, place in the list), or by the kind alone, and hold the frame.
# 1) Adding the children's own values, not their sums.
HARD_LEVELS = [-4, 3, -6, -3, 5, 2, 8, -1]
NOTES_LEVELS = {
    'start': "This tree has four levels. Watch what happens to the -1 at the very bottom.",
    ('up', 7): "The -1 is now part of the total of the -3. From here on, it travels up inside that total.",
    ('up', 3): "What goes up is -4, the finished sum. The node's own -3 would leave out the -1 below it.",
    ('count', 1): "With the children's own values, it'd be 3 - 3 + 5 = 5, because the -1 is missing.",
    'done': "Add only the children's own values, and you'd count 5 twice and 4 only once, and return 5.",
}
# 2) A map from the node's value to its sum.
HARD_NAMES = [-4, -1, 4, -1, 6, 4, 4]
NOTES_NAMES = {
    'start': "Three of these nodes hold a 4, and two hold a -1. So a value doesn't say which node we mean.",
    ('count', 5): "That's another node with a 4, and also the same sum. Both have to be counted.",
    ('count', 2): "This node holds a 4 as well, but its sum is 12. In a map from value to sum, it'd overwrite the other two.",
    'done': "Keep the sums in a map under the node's value, and the 4s at the bottom would be gone. You'd return 12.",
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


def winners(sums):
    sums = list(sums)
    top = max(map(sums.count, sums))
    return sorted({s for s in sums if sums.count(s) == top})


def by_scratch(level):
    """The slow, certain answer: collect the whole subtree of every node anew."""
    kids = TreeView.structure(level)

    def below(i):
        return [] if i is None else [level[i]] + below(kids[i][0]) + below(kids[i][1])
    return winners(sum(below(i)) for i in kids)


def childrens_values(level):
    """First attempt 1: a node's value plus the values of its two children."""
    return winners(level[i] + sum(level[c] for c in pair if c is not None) for i, pair in TreeView.structure(level).items())


def under_the_value(level):
    """First attempt 2: the right sums, but stored under the node's value."""
    sums = {}

    def go(node):
        if node is None:
            return 0
        sums[node.val] = node.val + go(node.left) + go(node.right)
        return sums[node.val]
    go(grow(level))
    return winners(sums.values())


def trace(level):
    events = []
    st = dict(order=[], total=None, count={}, done=set())

    def rec(kind, i=None, **kw):
        at = None if i is None else st['order'][i][0]
        totals = {} if st['total'] is None else {n.place: t for (n, _), t in zip(st['order'], st['total'])}
        events.append(dict(kind=kind, at=at and at.place, val=at and at.val, totals=totals, count=dict(st['count']),
                           done=set(st['done']), size=len(st['order']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findFrequentTreeSum(self, root):
            order = [(root, -1)]
            for i, (node, _) in enumerate(order):
                for child in (node.left, node.right):
                    if child:
                        order.append((child, i))
            st['order'] = order                                  # display only
            rec('start')

            total = [node.val for node, _ in order]
            st['total'] = total                                  # display only
            rec('own')

            count = Counter()
            st['count'] = count                                  # display only
            for i in range(len(order) - 1, -1, -1):
                count[total[i]] += 1
                st['done'].add(order[i][0].place)                # display only
                rec('count', i, sum=total[i], times=count[total[i]])
                up = order[i][1]
                if up >= 0:
                    before = total[up]                           # display only
                    total[up] += total[i]
                    rec('up', i, sum=total[i], up=order[up][0].place, over=order[up][0].val, before=before, after=total[up])

            most = max(count.values())
            rec('most', most=most)
            try:                                                 # so the last step is tied to the return line
                return [s for s, times in count.items() if times == most]
            finally:
                rec('done', most=most)

    out = Solution().findFrequentTreeSum(grow(level))
    assert sorted(out) == by_scratch(level)
    return events


def listed(xs):
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def times(n):
    return {1: 'once', 2: 'twice', 3: 'three times'}.get(n, f'{n} times')


def words(e, note, seen):
    k, v = e['kind'], e['val']
    if k == 'start':
        return "We list all the nodes, parents before their children, and read the list from the back.", note or "That way, every node comes after everything below it.", KEY
    if k == 'own':
        return "Each total starts with the node's own value.", "It'll collect everything that's below the node.", STEP
    if k == 'count':
        s, n = e['sum'], e['times']
        leaf = s == v and k not in seen
        cap = f"It's the turn of this {v}. Its sum is finished: {s}. "
        cap += "We count it." if n == 1 else f"That's the {'second' if n == 2 else 'third' if n == 3 else f'{n}th'} time we see {s}."
        return cap, note or ("There's nothing below this node, so its sum is just its value." if leaf else ''), KEY if note or k not in seen or n > 1 else STEP
    if k == 'up':
        return (f"Now it hands its whole sum up. The total of the {e['over']} goes from {e['before']} to {e['after']}.",
                note or ("The parent doesn't have to look any deeper." if k not in seen else ''), KEY if note or k not in seen else STEP)
    win = [s for s, t in e['count'].items() if t == e['most']]
    if k == 'most':
        return (f"Every node has had its turn. The highest count is {e['most']}.",
                "Now we go through the tally sheet and look at each count.", STEP)
    if len(win) > 1:
        return f"{listed(win)} each came up {times(e['most'])}. It's a tie, so all of them are the answer.", note or "The order doesn't matter.", END
    return f"{win[0]} came up {times(e['most'])}, more often than any other sum. That's the answer.", note, END


def build(level, subtitle, notes=None):
    notes, seen = notes or {}, set()
    sc = Scene('#508 Most Frequent Subtree Sum: finish the bottom first', subtitle, height=520 if level is MAIN else 620, side_width=250)
    kids = TreeView.structure(level)
    parent = {c: i for i, pair in kids.items() for c in pair if c is not None}
    legend = [(ACTIVE, 'its turn'), (style('window')[1], 'its parent'), (style('muted')[1], 'finished'), (style('good')[1], 'has the winning sum')]
    for e in trace(level):
        k, at = e['kind'], e['at']
        cap, sub, hold = words(e, notes.get((k, at), notes.get(k, '')), seen)
        seen.add(k)
        looks, edges = {i: 'muted' for i in e['done']}, {}
        if at is not None:
            looks[at] = 'active'
        if k == 'up':
            looks[e['up']] = 'window'
            edges = {(parent[at], at): 'active'}
        rows = [(str(s), times(t), 'active' if s == e.get('sum') and k == 'count' else None) for s, t in e['count'].items()]
        if k == 'done':
            looks = {i: 'good' if e['count'][t] == e['most'] else 'muted' for i, t in e['totals'].items()}
            rows = [(str(s), times(t), 'good' if t == e['most'] else None) for s, t in e['count'].items()]
        sc.frame(TreeView(level, styles=looks, labels={i: f'total {t}' for i, t in e['totals'].items()}, edges=edges),
                 cap, sub, hold, legend=legend, side=MapView(rows, 'Tally sheet', headers=('sum', 'came up'), empty='(nothing yet)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_scratch(level) == childrens_values(level) == under_the_value(level) == want
    assert (by_scratch(HARD_LEVELS), childrens_values(HARD_LEVELS)) == ([4], [5])
    assert (by_scratch(HARD_NAMES), under_the_value(HARD_NAMES)) == ([4], [12])
    return [
        (build(HARD_LEVELS, 'Hard example: four levels, and a -1 at the very bottom. Answer: 4.', NOTES_LEVELS),
         "Add each node's value and the values of its two children. That passes both of LeetCode's examples, because their trees have only two levels. "
         "Here, the -1 at the bottom gets lost, and you'd return 5."),
        (build(HARD_NAMES, 'Hard example: several nodes with the same value. Answer: 4.', NOTES_NAMES),
         "Store each sum in a map, under the value of its node. That passes both of LeetCode's examples too, because all values there are different. "
         "Here, three nodes hold a 4. They overwrite each other, and you'd return 12."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: root = [5,2,-3]')
    finish(sc, 508, "Watch the root. It never looks at the tree below it. It only takes in the finished sums that its children hand up.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
