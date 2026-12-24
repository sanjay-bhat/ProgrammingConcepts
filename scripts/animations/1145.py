#!/usr/bin/env python3
"""#1145 Binary Tree Coloring Game: the first node cuts the tree into three parts, and you take the largest.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (list(range(1, 12)), 11, 3)                               # LeetCode example 1
SAMPLES = [(MAIN, True), (([1, 2, 3], 3, 1), False)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by the kind of step, and hold the frame.
# 1) Always cutting player 1 off from above.
HARD_BELOW = ([1, 2, 3, 4, 5, None, None, 6, 7, None, None, 8, 9], 9, 2)
NOTES_BELOW = {
    'start': "In LeetCode's first example, you win with the parent of x. Is the parent always the best choice?",
    'up': "The part above is small this time. Only nodes 1 and 3 are there.",
    'done': "Look only at the part above, and you'd say false, because 2 nodes aren't enough.",
}
# 2) The largest part only has to beat the other two parts, one by one.
HARD_SUM = ([1, 2, 3, 4, 5, 6, 7, 8, 9], 9, 2)
NOTES_SUM = {
    'start': "Is it enough to have the largest of the three parts?",
    'up': "4 is larger than 3, and larger than 1. So the part above is the largest. Do you win with it?",
    'done': "You'd hold the largest part, and still lose with 4 against 5. The other parts all go to player 1, and so does x.",
}


def by_playing(level, n, x):
    """The slow, certain answer: try each y, and play the whole game with best moves on both sides."""
    from functools import lru_cache
    near = {v: set() for v in level if v is not None}
    for i, kids in TreeView.structure(level).items():
        for c in kids:
            if c is not None:
                near[level[i]].add(level[c])
                near[level[c]].add(level[i])

    @lru_cache(None)
    def lead(mine, theirs, passed):                              # my nodes minus theirs, from here to the end
        free = {w for v in mine for w in near[v]} - mine - theirs
        if not free:
            return 0 if passed else -lead(theirs, mine, True)
        return max(1 - lead(theirs, mine | {w}, False) for w in free)

    return any(lead(frozenset([x]), frozenset([y]), False) < 0 for y in near if y != x)


def three_parts(level, x):
    """(left, right, above), counted with sets and without the notebook's method."""
    kids = TreeView.structure(level)
    below = lambda i: set() if i is None else {i} | below(kids[i][0]) | below(kids[i][1])
    at = level.index(x)
    left, right = below(kids[at][0]), below(kids[at][1])
    return left, right, set(kids) - left - right - {at}


def only_above(level, n, x):
    """First attempt 1: always take the parent of x."""
    return len(three_parts(level, x)[2]) > n // 2


def largest_part(level, n, x):
    """First attempt 2: win if one part is larger than each of the other two."""
    a, b = sorted(map(len, three_parts(level, x)))[-2:]
    return b > a


class Node:
    def __init__(self, at, val):
        self.at, self.val, self.left, self.right = at, val, None, None


def tree(level):
    kids = TreeView.structure(level)
    nodes = {i: Node(i, level[i]) for i in kids}
    for i, (a, b) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return nodes[0]


def trace(level, n, x):
    events, sizes = [], {}

    def rec(kind, **kw):
        events.append(dict(kind=kind, sizes=dict(sizes), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def btreeGameWinningMove(self, root, n: int, x: int) -> bool:
            left_count = right_count = 0
            rec('start')

            def count(node) -> int:
                nonlocal left_count, right_count
                if not node: return 0
                left = count(node.left)
                right = count(node.right)
                if node.val == x:
                    left_count = left
                    right_count = right
                    rec('found', at=node.at, left=left, right=right)
                try:                                             # so the step is tied to the return line
                    return left + right + 1
                finally:
                    sizes[node.at] = left + right + 1            # display only
                    rec('count', at=node.at, left=left, right=right)

            count(root)
            parent = n - left_count - right_count - 1
            rec('up', left=left_count, right=right_count, up=parent)
            try:                                                 # so the steps are tied to the return line
                return max(left_count, right_count, parent) > n // 2
            finally:
                rec('compare', left=left_count, right=right_count, up=parent)
                rec('done', left=left_count, right=right_count, up=parent)

    got = Solution().btreeGameWinningMove(tree(level), n, x)
    assert got == by_playing(level, n, x)
    assert [events[-1][k] for k in ('left', 'right', 'up')] == [len(p) for p in three_parts(level, x)]
    return events, got


nodes_ = lambda k: f"{k} node{'' if k == 1 else 's'}"


def words(e, level, n, x, note, seen, pick, wins):
    k = e['kind']
    if k == 'start':
        return f"Player 1 has colored node {x}. You choose the next node, and then you both spread out in turns.", note or "Can you choose so well that you get more nodes than player 1?", KEY
    if k == 'count':
        v, l, r = level[e['at']], e['left'], e['right']
        if v == x:
            return f"With x itself, that's {l + r + 1} in total. This number goes up to the parent.", '', 1.1
        if l + r == 0:
            return f"Node {v} has nothing below it. It counts 1.", "We count from the bottom up. Each node waits for its children." if 'leaf' not in seen else '', KEY if 'leaf' not in seen else 0.9
        return f"Node {v} has {l} on the left and {r} on the right. With itself, that's {l + r + 1}.", '', STEP
    if k == 'found':
        return (f"Here is x. Below it, there {'is' if e['left'] == 1 else 'are'} {nodes_(e['left'])} on the left and {e['right']} on the right. We write both down.",
                note or "A colored node can't be crossed. So whoever holds one of these parts keeps it for good.", KEY)
    if k == 'up':
        return f"The part above x is everything else: {n} minus {e['left']} minus {e['right']} minus 1 for x. That's {e['up']}.", note or "No second count is needed. And here, 'above' includes everything on the other side of the parent.", KEY
    size = max(e['left'], e['right'], e['up'])
    if k == 'compare':
        return (f"The largest part has {nodes_(size)}. To win, you need more than half of {n}, so at least {n // 2 + 1}.",
                f"Choose node {level[pick]}, right next to x. That locks player 1 out of this part.", KEY)
    if wins:
        return f"You take node {level[pick]} and get {nodes_(size)}. Player 1 gets at most {n - size}. The answer is true.", note, END
    return f"Even with node {level[pick]}, you get {size} and player 1 gets {n - size}. The answer is false.", note or "And no other choice gives you more.", END


def build(setup, subtitle, notes=None):
    level, n, x = setup
    sc = Scene('#1145 Binary Tree Coloring Game: x cuts the tree into three parts', subtitle, side_width=230)
    notes, seen = notes or {}, set()
    events, wins = trace(*setup)
    left, right, up = three_parts(level, x)
    at, kids = level.index(x), TreeView.structure(level)
    boss = next((i for i, c in kids.items() if at in c), None)
    size, pick = max((len(p), c) for p, c in ((left, kids[at][0]), (right, kids[at][1]), (up, boss)) if p)
    mine = next(p for p in (left, right, up) if pick in p)
    tints = {'left': 'region1', 'right': 'region4', 'above': 'gold'}
    for e in events:
        k = e['kind']
        styles, rings, labels = {i: 'good' for i in e['sizes']}, [], {}
        legend = [(REJECT, 'player 1: x'), (style('good')[1], 'counted'), (ACTIVE, 'now')]
        rows = []
        if k in ('count', 'found'):
            rings = [(e['at'], ACTIVE)]
            labels = {i: str(s) for i, s in e['sizes'].items()}
        if k == 'found':
            seen.add('found')
        if 'found' in seen:
            styles.update({i: tints['left'] for i in left})
            styles.update({i: tints['right'] for i in right})
            rows = [('left', str(len(left)), tints['left']), ('right', str(len(right)), tints['right'])]
        if k in ('up', 'compare', 'done'):
            styles.update({i: tints['above'] for i in up})
            rows.append(('above', str(len(up)), tints['above']))
            legend = [(REJECT, 'player 1: x'), (style(tints['left'])[1], 'left'), (style(tints['right'])[1], 'right'), (style(tints['above'])[1], 'above')]
        if k == 'compare':
            rows.append(('to win', f'{n // 2 + 1}', 'active'))
            rings = [(pick, ACTIVE)]
        if k == 'done':
            styles = {i: 'window' if i in mine else 'bad' for i in kids}
            rows = [('you', str(size), 'window'), ('player 1', str(n - size), 'bad')]
            legend = [(style('window')[1], 'you'), (REJECT, 'player 1')]
        styles[at] = 'bad'
        cap, sub, hold = words(e, level, n, x, notes.get(k, ''), seen, pick, wins)
        if k == 'count':
            seen.add('leaf')
        sc.frame(TreeView(level, styles, labels=labels, rings=rings), cap, sub, hold,
                 side=MapView(rows, 'The end' if k == 'done' else 'Three parts', headers=('part', 'nodes') if k != 'done' else ('player', 'nodes'), empty='(not known yet)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for setup, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_playing(*setup) == only_above(*setup) == largest_part(*setup) == want
    assert by_playing(*HARD_BELOW) is True and only_above(*HARD_BELOW) is False
    assert by_playing(*HARD_SUM) is False and largest_part(*HARD_SUM) is True
    return [
        (build(HARD_BELOW, 'Hard example: 9 nodes, x = 2. The large part is below x. Answer: true.', NOTES_BELOW),
         "Always take the parent of x. That passes both of LeetCode's examples, because the parent is the winning choice in the first one. Here only 2 nodes are "
         "above x, so you'd say false. But below x on the left there are 5 of the 9 nodes, so you choose the left child and win."),
        (build(HARD_SUM, 'Hard example: 9 nodes, x = 2. The largest part has 4 nodes. Answer: false.', NOTES_SUM),
         "Take the largest part, and compare it with the other two parts, one by one. That passes both of LeetCode's examples. Here the parts have 4, 3 and 1 nodes, "
         "so you'd say true. But player 1 gets both of the other parts, and also x: 5 nodes against your 4. The answer is false."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: root = [1,2,3,4,5,6,7,8,9,10,11], n = 11, x = 3')
    finish(sc, 1145, "Watch what happens at x: the counts of its two sides are written down there, and the part above follows from a subtraction.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
