#!/usr/bin/env python3
"""#437 Path Sum III: a path is one running total minus an earlier one on the same way down.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [10, 5, -3, 3, 2, None, 11, 3, -2, None, 1]               # LeetCode example 1
SAMPLES = [(MAIN, 8, 3), ([5, 4, 8, 11, None, 13, 4, 7, 2, None, None, 5, 1], 22, 3)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, place in the list), or by the kind alone, and hold the frame.
# 1) Never taking a total out of the map again.
HARD_BRANCH = [2, 3, 4, 1, None, 4, 1, None, None, 1]
NOTES_BRANCH = {
    'start': "Watch what the left branch leaves behind. The right branch must not see any of it.",
    ('leave', 1): "Its 5 is about to be needed again on the other side. That's why it has to go.",
    ('look', 5): "The left branch had a total of 5. If it were still in the map, we'd count a path that jumps from one side to the other.",
    ('look', 9): "One 6 is on this way. The left branch had another one, but it's gone.",
    'done': "Leave the old totals in the map, and you'd count 5.",
}
# 2) Recording the node's own total before looking.
HARD_ZERO = [1, -1, 3, 0, None, None, -3, None, None, 0]
NOTES_ZERO = {
    'start': "The target is 0. So we need an earlier total that's the same as the total now.",
    ('look', 0): "The map has no 1 yet, and that's right. Put it in first, and the node would find itself.",
    ('look', 1): "The 1 and the -1 cancel out. That's the first path.",
    ('look', 3): "Two paths end here: the 0 alone, and 1, -1, 0. Finding one path was no reason to stop.",
    ('look', 9): "Two again: the 0 alone, and 3, -3, 0.",
    'done': "Record before you look, and each of the 6 nodes finds itself. You'd count 12.",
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


def by_every_start(node, target):
    """The slow, certain answer: try each node as the first one of a path."""
    def down(n, total):
        return 0 if n is None else (total + n.val == target) + down(n.left, total + n.val) + down(n.right, total + n.val)
    return 0 if node is None else down(node, 0) + by_every_start(node.left, target) + by_every_start(node.right, target)


def first_attempt(root, target, tidy=True, look_first=True):
    """The same walk, but the totals stay in the map (tidy=False), or are recorded too early (look_first=False)."""
    count, seen, stack = 0, {0: 1}, [(root, 0, False)]
    while stack:
        node, total, leaving = stack.pop()
        if leaving:
            seen[total] -= tidy
            continue
        if not node:
            continue
        total += node.val
        if not look_first:
            seen[total] = seen.get(total, 0) + 1
        count += seen.get(total - target, 0)
        if look_first:
            seen[total] = seen.get(total, 0) + 1
        stack += [(node, total, True), (node.right, total, False), (node.left, total, False)]
    return count


def trace(level, targetSum):
    events = []
    st = dict(count=0, seen={}, way=[])                          # way: (place, total) from the root to here

    def rec(kind, node=None, **kw):
        events.append(dict(kind=kind, at=None if node is None else node.place, val=None if node is None else node.val,
                           seen=dict(st['seen']), way=list(st['way']), count=st['count'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def pathSum(self, root, targetSum: int) -> int:
            count = 0
            seen = {0: 1}
            st['seen'] = seen                                    # display only
            rec('start', root)
            stack = [(root, 0, False)]

            while stack:
                node, total, leaving = stack.pop()
                if leaving:
                    seen[total] -= 1
                    rec('leave', node, total=total)
                    st['way'].pop()                              # display only
                    continue
                if not node:
                    continue
                total += node.val
                st['way'].append((node.place, total))            # display only
                count += seen.get(total - targetSum, 0)
                hits = count - st['count']                       # display only
                st['count'] = count                              # display only
                rec('look', node, total=total, need=total - targetSum, hits=hits)
                seen[total] = seen.get(total, 0) + 1
                rec('note', node, total=total)
                stack.append((node, total, True))
                stack.append((node.right, total, False))
                stack.append((node.left, total, False))
            try:                                                 # so the last step is tied to the return line
                return count
            finally:
                rec('done')

    root = grow(level)
    assert Solution().pathSum(root, targetSum) == by_every_start(root, targetSum)
    return events


def words(e, target, note, first):
    k, v = e['kind'], e['val']
    if k == 'start':
        return "The map starts with one total: 0, for nothing added yet.", note or "Walk down, keep a running total, and look for an earlier total that's exactly the target smaller.", KEY
    if k == 'look':
        t, need, hits = e['total'], e['need'], e['hits']
        start = f"At {v}, the total is {t}. We need an earlier {need}: "
        if hits:
            return start + f"it's there {'twice' if hits == 2 else 'once'}.", note or (
                f"So the whole way from the root adds up to {target}." if need == 0 else
                f"The total was {need} up there, and now it's {t}. So the piece in between adds up to {target}."), KEY
        return start + "there's none.", note or (f"A path that ends here adds up to {target} only if the total was {need} somewhere above." if first else ''), KEY if note or first else STEP
    if k == 'note':
        return f"Now put {e['total']} into the map, for the nodes below.", "Look first, then record. Otherwise, a node could find itself." if first else '', STEP if first else QUICK
    if k == 'leave':
        return (f"We leave the {v} and take its total, {e['total']}, out of the map.",
                note or ("Everything below it is done. The other branches aren't below it, so they mustn't see it." if first else ''), KEY if note or first else QUICK)
    return f"Every node is done. {e['count']} paths add up to {target}.", note or "Each node needed one look into the map, however many paths end there.", END


def build(level, target, subtitle, notes=None):
    sc = Scene('#437 Path Sum III: subtract two totals', subtitle, side_width=230)
    notes, seen_kinds = notes or {}, set()
    legend = [(ACTIVE, 'this node'), (style('window')[1], 'on the way here'), (style('good')[1], 'a path that fits')]
    for e in trace(level, target):
        k, at = e['kind'], e['at']
        note, tag = notes.get((k, at), notes.get(k, '')), (k, bool(e.get('hits')))
        way = e['way']
        looks, tags, edges = {i: 'window' for i, _ in way}, {i: f'total {t}' for i, t in way}, {}
        if e.get('hits'):                                        # colour the longest path that ends here
            totals = [0] + [t for _, t in way[:-1]]
            begin = totals.index(e['need'])
            piece = [i for i, _ in way[begin:]]
            looks.update({i: 'good' for i in piece})
            edges = {(a, b): 'good' for a, b in zip(piece, piece[1:])}
        rows = [(str(t), str(n), 'good' if k == 'look' and t == e['need'] else 'active' if k in ('note', 'leave') and t == e['total'] else None)
                for t, n in e['seen'].items() if n or (k == 'leave' and t == e['total'])]
        cap, sub, hold = words(e, target, note, tag not in seen_kinds)
        seen_kinds.add(tag)
        sc.frame(TreeView(level, styles=looks, labels=tags, edges=edges, rings=[] if at is None else [(at, ACTIVE)]),
                 cap, sub, hold, legend=legend, counters={'paths': e['count']},
                 side=MapView([r if r[2] else r[:2] for r in rows], 'Totals on this way', headers=('total', 'times')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, target, want in SAMPLES:                          # both first attempts pass LeetCode's examples
        root = grow(level)
        assert by_every_start(root, target) == first_attempt(root, target, tidy=False) == first_attempt(root, target, look_first=False) == want
    assert by_every_start(grow(HARD_BRANCH), 5) == 3 and first_attempt(grow(HARD_BRANCH), 5, tidy=False) == 5
    assert by_every_start(grow(HARD_ZERO), 0) == 6 and first_attempt(grow(HARD_ZERO), 0, look_first=False) == 12
    return [
        (build(HARD_BRANCH, 5, 'Hard example: root = [2,3,4,1,null,4,1,null,null,1], target 5. Answer: 3.', NOTES_BRANCH),
         "Keep every total in the map for good, and both of LeetCode's examples still pass. Here, the right branch would find totals from the left one, "
         "and you'd count paths that jump across the tree: 5 in all. The right answer is 3."),
        (build(HARD_ZERO, 0, 'Hard example: root = [1,-1,3,0,null,null,-3,null,null,0], target 0. Answer: 6.', NOTES_ZERO),
         "Put a node's total into the map before you look, and both of LeetCode's examples still pass. But with a target of 0, each node finds itself, "
         "and you'd count 12. The right answer is 6."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 8, 'LeetCode example 1: root = [10,5,-3,3,2,null,11,3,-2,null,1], target 8')
    finish(sc, 437, "Watch the total 18 come up three times. Each time, the 10 at the root is still on the way, so a path worth 8 lies in between.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
