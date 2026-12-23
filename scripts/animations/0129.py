#!/usr/bin/env python3
"""#129 Sum Root to Leaf Numbers: carry the number down, add the finished ones on the way up.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged, except that the last line of dfs is
split in two so that what each side returns can be shown.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

LEVEL = [4, 9, 0, 5, 1]                               # LeetCode example 2: answer 1026
SAMPLES = [([1, 2, 3], 25), (LEVEL, 1026)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples:
# every node in the samples has two children or none.
# 1) Three nodes with a single child. Returning the number, not 0, at a missing child says 9203. Answer 8299.
HARD_MISSING = [7, 3, 5, 8, None, None, 6, None, None, 1]
# 2) A node with only a right child, and zeros at both ends. Calling "no left child" a leaf says 51. Answer 177.
HARD_LEAF = [0, 1, 5, None, 2, 0, None, 7]

# Notes replace the second caption line and hold the frame as a key moment. Keys: (kind, digits on the path).
NOTES_MISSING = {
    ('null', '73'): "The 3 already has a child, so its number isn't finished. Returning 73 here would add a number no leaf spells.",
    ('null', '75'): "Same again on the other side. A missing child isn't a path, so it's worth nothing.",
    ('null', '756'): "Three missing children in this tree, and each one is a chance to add something that isn't there.",
    'done': "Returning the number at a missing child would also add 73, 75 and 756, for a total of 9203.",
}
NOTES_LEAF = {
    ('enter', '0'): "A leading zero. Zero times ten is still zero, so it disappears by itself further down.",
    ('null', '01'): "No left child, but this isn't a leaf: there's still a 2 on the right. Code that checks only the left side stops here.",
    ('leaf', '050'): "The last 0 does count. It moves the 5 up one place, so this path is worth 50.",
    'done': "Treating a node with no left child as a leaf cuts 127 down to 1, and the total comes out as 51.",
}


class TreeNode:
    def __init__(self, val, idx):
        self.val, self.idx, self.left, self.right = val, idx, None, None


def make(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (a, b) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return nodes[0]


class Solution:
    """The notebook's solution, to cross-check the traced run."""
    def sumNumbers(self, root) -> int:
        def dfs(node, cur):
            if not node:
                return 0
            cur = cur * 10 + node.val
            if not node.left and not node.right:
                return cur
            return dfs(node.left, cur) + dfs(node.right, cur)
        return dfs(root, 0)


def number_at_missing(node, cur=0):
    """First attempt: a missing child returns the number so far, not 0."""
    if not node:
        return cur
    cur = cur * 10 + node.val
    if not node.left and not node.right:
        return cur
    return number_at_missing(node.left, cur) + number_at_missing(node.right, cur)


def left_only(node, cur=0):
    """First attempt: a node without a left child counts as a leaf."""
    if not node:
        return 0
    cur = cur * 10 + node.val
    if not node.left:
        return cur
    return left_only(node.left, cur) + left_only(node.right, cur)


def trace(level):
    events, calls, nums, leaves = [], [], {}, []
    st = {'side': None}                                       # display only: which side we're asking about
    root = make(level)

    def rec(kind, **kw):
        events.append(dict(kind=kind, calls=[tuple(c) for c in calls], nums=dict(nums), leaves=list(leaves), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    def dfs(node, cur):
        if not node:
            rec('null', parent=calls[-1][0], cur=cur, side=st['side'])
            return 0
        above = cur                                            # display only
        cur = cur * 10 + node.val
        calls.append((node.idx, cur))
        nums[node.idx] = cur
        rec('enter', node=node.idx, above=above, cur=cur)
        if not node.left and not node.right:
            leaves.append((node.idx, cur))
            rec('leaf', node=node.idx, cur=cur)
            calls.pop()
            return cur
        st['side'] = 'left'
        left = dfs(node.left, cur)
        rec('between', node=node.idx, cur=cur, left=left)
        st['side'] = 'right'
        right = dfs(node.right, cur)
        rec('sum', node=node.idx, cur=cur, left=left, right=right)
        calls.pop()
        return left + right
    rec('start')
    ans = dfs(root, 0)
    rec('done', ans=ans)
    assert ans == Solution().sumNumbers(make(level)) == sum(v for _, v in leaves)
    return events


def words(e, level, notes):
    k = e['kind']
    if k == 'start':
        return ("Each path from the root to a leaf spells a number. Walk down, carrying the number built so far.",
                "One step down multiplies it by 10 and adds the new digit.", STEP)
    if k == 'done':
        nums = [str(v) for _, v in e['leaves']]
        return (f"{' + '.join(nums)} = {e['ans']}.",
                notes.get('done', "Every node was visited once, and nothing was stored except the path we were standing on."), END)
    path = ''.join(str(level[i]) for i, _ in e['calls'])
    note = notes.get((k, path))
    v = level[e['node']] if 'node' in e else level[e['parent']]
    if k == 'enter':
        cap = f"Step on the {v}: {e['above']} × 10 + {v} = {e['cur']}."
        if note:
            return cap, note, KEY
        if not notes and path == '49':
            return cap, "The 4 moves up one place to make room for the 9. That's all it takes to read the path as a number.", KEY
        return cap, '', STEP
    if k == 'leaf':
        cap = f"The {v} has no children, so {e['cur']} is a finished number. Return it."
        if note:
            return cap, note, KEY
        if not notes and path == '40':
            return cap, "The 0 is a digit like any other. It turns the 4 into 40.", KEY
        return cap, '', STEP
    if k == 'null':
        return (f"The {v} has no {e['side']} child. Return 0.", note or "Nothing is there, so there's nothing to add.",
                KEY if note else STEP)
    if k == 'between':
        cap = f"Back at the {v}: its left side came to {e['left']}. Now go right, starting from {e['cur']}."
        if note:
            return cap, note, KEY
        if not notes and path == '49':
            return cap, "Its own number is still 49. The 5 was added to a copy, so there's nothing to undo.", KEY
        return cap, '', STEP
    cap = f"The {v} has both sides: {e['left']} + {e['right']} = {e['left'] + e['right']}. Pass that up."
    return cap, note or '', KEY if note else STEP


def build(level, subtitle, notes=None):
    notes = notes or {}
    sc = Scene('#129 Sum Root to Leaf Numbers: carry the number down', subtitle, side_width=270)
    legend = [(ACTIVE, 'standing here'), (style('window')[1], 'path above it'), (style('good')[1], 'finished number')]
    kids = TreeView.structure(level)
    parent = {c: i for i, ab in kids.items() for c in ab if c is not None}
    for e in trace(level):
        k = e['kind']
        on_path = [i for i, _ in e['calls']]
        finished = {i for i, _ in e['leaves']}
        styles = {i: 'muted' for i in e['nums']}
        styles.update({i: 'window' for i in on_path})
        styles.update({i: 'good' for i in finished})
        edges = {(parent[i], i): 'window' for i in on_path if i in parent}
        rings = []
        if on_path:
            here = on_path[-1]
            if here not in finished:
                styles[here] = 'active'
            rings = [(here, REJECT if k == 'null' else ACTIVE)]
        tree = TreeView(level, styles=styles, labels=dict(e['nums']), edges=edges, rings=rings)
        chips = ChipsView([(str(v), 'good') for _, v in e['leaves']], 'Finished numbers', empty='(none yet)')
        stack = [(f'dfs({level[i]})  number {c}', 'good' if k == 'leaf' and i == on_path[-1] else None)
                 for i, c in e['calls']]
        cap, sub, hold = words(e, level, notes)
        sc.frame([tree, chips], cap, sub, hold, side=StackView(stack, 'Calls waiting', empty='(none running)'),
                 counters={'total': sum(v for _, v in e['leaves'])}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, want in SAMPLES:                       # both slips pass both samples
        r = make(level)
        assert Solution().sumNumbers(r) == number_at_missing(r) == left_only(r) == want
    a, b = make(HARD_MISSING), make(HARD_LEAF)
    assert Solution().sumNumbers(a) == 8299 and number_at_missing(a) == 9203
    assert Solution().sumNumbers(b) == 177 and left_only(b) == 51
    return [
        (build(HARD_MISSING, 'Hard example: three of the nodes have only one child. Answer 8299.', NOTES_MISSING),
         "In both LeetCode samples every node has two children or none. Here three nodes have just one. A version that "
         "returns the number so far at a missing child counts paths that don't exist and says 9203; the answer is 8299."),
        (build(HARD_LEAF, 'Hard example: zeros at both ends, and a node with only a right child. Answer 177.', NOTES_LEAF),
         "The 1 has a right child but no left child. Code that calls it a leaf because the left side is missing passes "
         "both samples and says 51 here. The answer is 177, and the zeros need no special care."),
    ]


def main():
    args = cli()
    sc = build(LEVEL, 'root = [4, 9, 0, 5, 1]. Orange tag = the number built from the root down to that node.')
    finish(sc, 129, "Watch the 9 after its left side is done: its own number is still 49, ready for the second child, "
                    "because each call keeps its own copy.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
