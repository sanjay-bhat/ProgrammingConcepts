#!/usr/bin/env python3
"""#1080 Insufficient Nodes in Root to Leaf Paths: the leaves decide, everyone else asks their children.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. Nodes are identified by their position in the level-order list.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

NO = None
MAIN = ([1, 2, 3, 4, -99, -99, 7, 8, 9, -99, -99, 12, 13, -99, 14], 1)      # LeetCode example 1
SAMPLES = [(*MAIN, [1, 2, 3, 4, NO, NO, 7, 8, 9, NO, 14]),
           ([5, 4, 8, 11, NO, 17, 4, 7, 1, NO, NO, 5, 3], 22, [5, 4, 8, 11, NO, 17, 4, 7, NO, NO, NO, 5]),
           ([1, 2, -3, -5, NO, 4, NO], -1, [1, NO, -3, 4])]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (kind, node) or by kind alone, and hold the frame.
# 1) The children are cut, but the root is returned without looking at it.
HARD_ROOT = ([5, -3, 4, -2, -7, -9], 1)
NOTES_ROOT = {
    'start': "On the way down, every sum looks good: 5, then 2 on the left and 9 on the right. The trouble comes at the leaves.",
    ('open', 2): "5 plus 4 is 9, far more than 1. But this isn't a leaf, so 9 doesn't count for anything yet.",
    ('gone', 0): "The root is no exception. All the paths through it were too small, so it has to go, too.",
    'done': "Cut the children and then return the root without looking, and you'd return the 5 alone.",
}
# 2) The good nodes are remembered by their value.
HARD_TWIN = ([5, 2, 4, 1, NO, 2, -3], 10)
NOTES_TWIN = {
    'start': "There are two nodes with a 2. One of them will stay, and the other one won't.",
    ('gone', 1): "This 2 goes, although another 2 will stay. What counts is the node, not the number on it.",
    ('leaf_ok', 5): "This 2 is on a good path. A list of good values would now say that every 2 may stay.",
    'done': "Remember the good nodes by their value, and the 2 on the left would stay as well.",
}


class TreeNode:
    def __init__(self, val=0, at=None):
        self.val, self.at, self.left, self.right = val, at, None, None


def make(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (a, b) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return nodes[0]


def flat(root):
    out, q = [], [root]
    while q:
        x = q.pop(0)
        out.append(x.val if x else None)
        if x:
            q += [x.left, x.right]
    while out and out[-1] is None:
        out.pop()
    return out


def good_nodes(level, limit, key):
    """The slow, certain way: write down every path, and remember the nodes of the good ones."""
    good = set()

    def walk(x, path):
        path = path + [x]
        if not x.left and not x.right and sum(y.val for y in path) >= limit:
            good.update(key(y) for y in path)
        for c in (x.left, x.right):
            if c:
                walk(c, path)
    walk(make(level), [])

    def cut(x):
        if x is None or key(x) not in good:
            return None
        x.left, x.right = cut(x.left), cut(x.right)
        return x
    return flat(cut(make(level)))


def by_paths(level, limit):
    return good_nodes(level, limit, key=lambda x: x.at)


def by_value(level, limit):
    """First attempt 2: remember the good nodes by their value."""
    return good_nodes(level, limit, key=lambda x: x.val)


def root_unchecked(level, limit):
    """First attempt 1: a helper says true or false, the children are cut, and the root is returned as it is."""
    def helper(x, need):
        if x is None:
            return False
        need -= x.val
        if not x.left and not x.right:
            return need <= 0
        a, b = helper(x.left, need), helper(x.right, need)
        x.left, x.right = x.left if a else None, x.right if b else None
        return a or b
    root = make(level)
    helper(root, limit)
    return flat(root)


def trace(level, limit):
    events = []
    st = {'path': [], 'state': {}, 'goal': limit}

    def rec(kind, node=None, **kw):
        events.append(dict(kind=kind, node=node.at if node else None, path=[(x.at, x.val) for x in st['path']], state=dict(st['state']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def sufficientSubset(self, root, limit: int):
            if root is None:
                return None
            limit -= root.val
            st['path'].append(root)
            try:
                if root.left is None and root.right is None:
                    try:                                       # so the step is tied to the return line
                        return None if limit > 0 else root
                    finally:
                        st['state'][root.at] = 'cut' if limit > 0 else 'ok'
                        rec('leaf_bad' if limit > 0 else 'leaf_ok', root)
                rec('open', root)
                had = [bool(root.left), bool(root.right)]
                root.left  = self.sufficientSubset(root.left,  limit)
                root.right = self.sufficientSubset(root.right, limit)
                try:
                    return root if root.left or root.right else None
                finally:
                    st['state'][root.at] = 'ok' if root.left or root.right else 'cut'
                    rec('stays' if root.left or root.right else 'gone', root, had=sum(had), have=bool(root.left) + bool(root.right))
            finally:
                st['path'].pop()

    root = make(level)
    rec('start')
    got = flat(Solution().sufficientSubset(root, limit))
    rec('done', ans=got)
    assert got == by_paths(level, limit)
    return events


def say(vals):
    """1 plus 2 minus 99"""
    return str(vals[0]) + ''.join(f" plus {v}" if v >= 0 else f" minus {-v}" for v in vals[1:])


def words(e, level, limit, notes, seen):
    kind, at = e['kind'], e['node']
    note = (notes or {}).get(kind) or (notes or {}).get((kind, at), '')
    first = kind not in seen
    seen.add(kind)
    vals = [v for _, v in e['path']]
    if kind == 'start':
        return (f"Which nodes lie on a path from the root to a leaf that adds up to {limit} or more?",
                note or "All the others have to go. Only at a leaf do we know the whole sum.", KEY if note else 2.8)
    if kind == 'done':
        left = sum(v is not None for v in e['ans'])
        return (f"{left} of the {sum(v is not None for v in level)} nodes stay." if left else "Nothing is left. The answer is an empty tree.",
                note or "Each node was visited once, and only the leaves had to look at the sum.", END)
    v = level[at]
    total = sum(vals)
    if kind == 'open':
        why = "It has children, so nothing is decided yet. Ask them first." if first else ''
        return f"Go down to the {v}. The sum is {total} so far.", note or why, KEY if note else 2.4 if first else 0.9
    if kind in ('leaf_ok', 'leaf_bad'):
        s = f"{say(vals)} is {total}" if len(vals) > 1 else f"the sum is {total}"
        if kind == 'leaf_ok':
            return f"A leaf: {s}. That's enough, so it stays.", note, KEY if note or first else 1.6
        return f"A leaf: {s}. That's less than {limit}, so cut it.", note, KEY if note or first else 1.6
    if kind == 'stays':
        why = "It doesn't need to add anything up again. One good child is enough." if first else ''
        return f"Back at the {v}. {'One child is' if e['have'] == 1 else 'Both children are'} still there, so it stays.", note or why, KEY if note else 2.4 if first else 1.2
    gone = "Both children are gone" if e['had'] == 2 else "Its only child is gone"
    return f"Back at the {v}. {gone}, so it goes as well.", note or ("No path through it was good enough. Its own sum doesn't matter." if first else ''), KEY if note or first else 1.6


def build(case, subtitle, notes=None):
    level, limit = case
    sc = Scene('#1080 Insufficient Nodes: the leaves decide', subtitle, side_width=230)
    legend = [(ACTIVE, 'now'), (style('window')[1], 'on the way'), (style('good')[1], 'stays'), (style('bad')[1], 'cut')]
    kids, seen = TreeView.structure(level), set()
    up = {c: p for p, two in kids.items() for c in two if c is not None}
    sums = {}
    for e in trace(level, limit):
        kind, at = e['kind'], e['node']
        path = [i for i, _ in e['path']]
        st = {i: 'good' if s == 'ok' else 'bad' for i, s in e['state'].items()}
        st.update({i: 'window' for i in path if i not in e['state']})
        if kind in ('leaf_ok', 'leaf_bad'):
            sums[at] = str(sum(v for _, v in e['path']))
        if kind == 'open':
            st[at] = 'active'
        edges = {(up[i], i): 'window' for i in path[1:]}
        for i, s in e['state'].items():
            if i in up:
                edges[(up[i], i)] = 'good' if s == 'ok' else 'bad'
        rings = [(at, ACTIVE)] if at is not None else []
        calls = [f'node {v}: sum {sum(x for _, x in e["path"][:k + 1])}' for k, (_, v) in enumerate(e['path'])]
        main = [TreeView(level, styles=st, labels=dict(sums), edges=edges, rings=rings)]
        if kind == 'done':
            main.append(TextView([str(['null' if v is None else v for v in e['ans']]).replace("'", '') if e['ans'] else 'null'], title='The answer', size=18))
        cap, sub, hold = words(e, level, limit, notes, seen)
        sc.frame(main, cap, sub, hold, side=StackView(calls, 'Open calls', note='the sum on the way down', empty='(none)'),
                 counters={'limit': limit}, legend=legend if kind != 'start' else None)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, limit, want in SAMPLES:                          # both first attempts pass LeetCode's examples
        assert by_paths(level, limit) == by_value(level, limit) == root_unchecked(level, limit) == want
    assert by_paths(*HARD_ROOT) == [] and root_unchecked(*HARD_ROOT) == [5]
    assert by_paths(*HARD_TWIN) == [5, NO, 4, 2] and by_value(*HARD_TWIN) == [5, 2, 4, NO, NO, 2]
    return [
        (build(HARD_ROOT, 'Hard example: root = [5,-3,4,-2,-7,-9], limit = 1. No path is good enough. Answer: null.', NOTES_ROOT),
         "Many solutions cut the children in a helper, and then return the root. In all of LeetCode's examples, the root stays, so that passes. Here, "
         "none of the three paths reaches the limit. That version returns [5]. The answer is an empty tree."),
        (build(HARD_TWIN, 'Hard example: root = [5,2,4,1,null,2,-3], limit = 10. Two nodes have the same value. Answer: [5,null,4,2].', NOTES_TWIN),
         "Collecting the values on all good paths, and deleting the rest, passes LeetCode's examples. Here, a 2 lies on the good path, and another 2 doesn't. "
         "That version keeps both, and returns [5,2,4,null,null,2]. The answer is [5,null,4,2]."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'root = {str(MAIN[0]).replace(" ", "")}, limit = {MAIN[1]}')
    assert trace(*MAIN)[-1]['ans'] == SAMPLES[0][2]
    finish(sc, 1080, "Watch the -99 below the 2: both of its children are cut, so it goes as well, without looking at its own sum.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
