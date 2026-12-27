#!/usr/bin/env python3
"""#450 Delete Node in a BST: with two children, the next larger value moves in.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The picture is read from the live tree at every step.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [5, 3, 6, 2, 4, None, 7]                                  # LeetCode example 1
SAMPLES = [(MAIN, 3), (MAIN, 0)]                                 # its third example is the empty tree

# Hard examples (interactive page only). Both first attempts pass LeetCode's examples.
# Notes are keyed by the kind of step, and hold the frame.
# 1) Cutting the heir off, together with what's below it.
HARD_HEIR = [50, 30, 80, 20, 40, 70, 90, None, None, None, None, 60, 75, None, None, None, 65, None, None, 62, 68]
NOTES_HEIR = {
    'start': "The root goes. It has two children, so another value has to take its place.",
    'child': "The heir never has a left child. But look to its right: 65, 62 and 68 hang there.",
    'link': "All three moved up together. Cut the 60 off without looking, and they'd be gone.",
    'done': "If 65, 62 and 68 were cut off with the 60, only 8 of the 11 values would be left.",
}
# 2) Forgetting that the root has no parent.
HARD_ROOT = [9, 4, None, 2, 6, 1, 3, 5, 7]
NOTES_ROOT = {
    'start': "The key is right at the top, and the root has only one child.",
    'found': "We found it without a single step. So there's no node above it.",
    'child': "One child, so this is an easy case. But who should get the 4?",
    'link': "Nobody points to the root. The only way to replace it is to return another node.",
    'done': "Return the old root as always, and the 9 would still be in the tree.",
}


class TreeNode:
    def __init__(self, val):
        self.val, self.left, self.right = val, None, None


def grow(level):
    """LeetCode's list -> linked nodes."""
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i]) for i in kids}
    for i, (a, b) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return nodes[0]


def flat(root):
    """Linked nodes -> (LeetCode's list, {node: place in the list})."""
    out, place, queue = [], {}, [root]
    while queue:
        node = queue.pop(0)
        out.append(None if node is None else node.val)
        if node:
            place[id(node)] = len(out) - 1
            queue += [node.left, node.right]
    while out and out[-1] is None:
        out.pop()
    return out, place


def in_order(node):
    return [] if node is None else in_order(node.left) + [node.val] + in_order(node.right)


def first_attempt(root, key, lift_child=True, new_root=True):
    """The same method, but the heir takes its subtree along (lift_child=False), or the old root is always returned (new_root=False)."""
    parent, node = None, root
    while node and node.val != key:
        parent, node = node, node.left if key < node.val else node.right
    if not node:
        return root
    moved = False
    if node.left and node.right:
        parent, heir, moved = node, node.right, True
        while heir.left:
            parent, heir = heir, heir.left
        node.val, node = heir.val, heir
    child = None if moved and not lift_child else node.left or node.right
    if not parent:
        return child if new_root else root
    if parent.left is node:
        parent.left = child
    else:
        parent.right = child
    return root


def trace(level, key):
    events = []
    st = dict(top=None)

    def rec(kind, **who):
        """who: names -> nodes, shown in the side panel."""
        shape, place = flat(st['top'])
        events.append(dict(kind=kind, level=shape, who={k: None if n is None else (place.get(id(n)), n.val) for k, n in who.items()}))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def deleteNode(self, root, key: int):
            parent, node = None, root
            st['top'] = root                                     # display only
            rec('start', parent=parent, node=node)
            while node and node.val != key:
                parent = node
                node = node.left if key < node.val else node.right
                rec('go', parent=parent, node=node)
            if not node:
                return root
            rec('found', parent=parent, node=node)

            if node.left and node.right:
                parent, heir = node, node.right
                rec('right', parent=parent, node=node, heir=heir)
                while heir.left:
                    parent, heir = heir, heir.left
                    rec('left', parent=parent, node=node, heir=heir)
                rec('heir', parent=parent, node=node, heir=heir)
                node.val = heir.val
                rec('copy', parent=parent, node=node, heir=heir)
                node = heir

            child = node.left or node.right
            rec('child', parent=parent, node=node, child=child)
            if not parent:
                st['top'] = child                                # display only
                rec('link', parent=parent, child=child)
                try:                                             # so the last step is tied to this return line
                    return child
                finally:
                    rec('done')
            if parent.left is node:
                parent.left = child
            else:
                parent.right = child
            rec('link', parent=parent, child=child)
            try:                                                 # so the last step is tied to the return line
                return root
            finally:
                rec('done')

    root = grow(level)
    want = sorted(v for v in level if v is not None and v != key)
    got = Solution().deleteNode(root, key)
    assert in_order(got) == want                                 # sorted, complete, and without the key
    return events


def words(e, key, note, before):
    k, who = e['kind'], {name: n and n[1] for name, n in e['who'].items()}
    if k == 'start':
        return f"Find the {key}, starting at the root.", note or "Remember the parent on the way. We'll need it to change a link.", KEY
    if k == 'go':
        up = who['parent']
        return (f"{key} is {'smaller' if key < up else 'larger'} than {up}, so go {'left' if key < up else 'right'}.",
                f"{up} is the parent now. It always stays one step behind.", STEP)
    if k == 'found':
        return f"Here's the {key}.", note or ("Now count its children. It has two, and that's the hard case." if before else ''), KEY if note else STEP
    if k == 'right':
        return (f"Step to the right, to {who['heir']}, and look for the smallest value there.",
                "It has to be larger than everything on the left, and smaller than the rest on the right.", KEY)
    if k == 'left':
        return f"There's something smaller on the left: {who['heir']}.", "Keep going left as long as we can. The parent follows.", STEP
    if k == 'heir':
        return f"Nothing is to the left of {who['heir']}. So it's the next larger value after {key}.", "We call it the heir, because it takes over the place.", STEP
    if k == 'copy':
        return f"The {key} is overwritten with {who['heir']}.", "The order is right again. We didn't move any node, only a value.", KEY
    if k == 'child':
        v, c = who['node'], who['child']
        return (f"Now take out the {'lower ' if before else ''}{v}. " + (f"Its only child is {c}." if c is not None else "It has no children."),
                note or ("It's in the tree twice, and the lower one can't have a left child. So this is an easy case." if before else ''), KEY)
    if k == 'link':
        p, c = who['parent'], who['child']
        if p is None:
            return f"The {c} becomes the new root.", note or "The node had no parent.", KEY
        return (f"The parent, {p}, gets the {c} instead." if c is not None else f"The parent, {p}, lets go of it."), note or "That one link is all we have to change.", KEY
    return f"Done. The {key} is gone, and the tree is still in order.", note or "We only went down one way. The rest of the tree was never touched.", END


def build(level, key, subtitle, notes=None):
    sc = Scene('#450 Delete Node in a BST: the next larger value moves in', subtitle, side_width=210)
    notes = notes or {}
    looks = {'parent': 'window', 'heir': 'good', 'child': 'gold', 'node': 'active'}
    legend = [(style('window')[1], 'parent'), (style('active')[1], 'node to remove'), (style('good')[1], 'heir'), (style('gold')[1], 'child that moves up')]
    events = trace(level, key)
    two = any(e['kind'] == 'right' for e in events)              # did the node have two children?
    for e in events:
        colors, rows = {}, []
        for name in ('parent', 'heir', 'child', 'node'):
            if name in e['who']:
                n = e['who'][name]
                rows.append((name, 'none' if n is None else str(n[1]), looks[name]))
                if n and n[0] is not None:
                    colors[n[0]] = looks[name]
        cap, sub, hold = words(e, key, notes.get(e['kind'], ''), two)
        sc.frame(TreeView(e['level'], styles=colors), cap, sub, hold, legend=legend, counters={'key': key},
                 side=MapView(rows, 'Who is who', headers=('name', 'value'), empty='(finished)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, key in SAMPLES:                                   # both first attempts pass LeetCode's examples
        want = sorted(v for v in level if v is not None and v != key)
        assert in_order(first_attempt(grow(level), key, lift_child=False)) == in_order(first_attempt(grow(level), key, new_root=False)) == want
    left = in_order(first_attempt(grow(HARD_HEIR), 50, lift_child=False))
    assert len(in_order(grow(HARD_HEIR))) == 12 and len(left) == 8 and not {62, 65, 68} & set(left)
    assert 9 in in_order(first_attempt(grow(HARD_ROOT), 9, new_root=False))
    return [
        (build(HARD_HEIR, 50, 'Hard example: delete 50. The heir is three steps away, and it has a subtree of its own.', NOTES_HEIR),
         "Find the next larger value, copy it up, and cut its old node off. That passes all of LeetCode's examples. But here, three more values hang under that node, "
         "and they'd be lost: 8 values instead of 11."),
        (build(HARD_ROOT, 9, 'Hard example: root = [9,4,null,2,6,1,3,5,7], delete 9.', NOTES_ROOT),
         "Change the parent's link, and return the root you were given. That passes all of LeetCode's examples. But the root has no parent, so no link is changed, "
         "and the 9 would still be there."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 3, 'LeetCode example 1: root = [5,3,6,2,4,null,7], key 3')
    finish(sc, 450, "Watch the 3 turn into a 4. No node is moved for that. Only then does the lower 4 have to go, and that's easy.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
