#!/usr/bin/env python3
"""#109 Sorted List to BST: a fast pointer and a slow pointer find the middle, the middle becomes the root.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The tree underneath is the finished
tree drawn faintly from the start (it comes from running the solution first);
nodes light up as the recursion actually creates them.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

VALUES = [-10, -3, 0, 5, 9]          # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by (kind, first index
# of this piece, last index) and replace that frame's second caption line (held
# as a KEY moment).
# 1) Seven or more nodes. Using the middle as the root once and then inserting
#    the other values in order passes both samples (two values a side are too
#    few to go wrong), and leaves two long chains here.
HARD1 = [2, 3, 5, 7, 11, 13, 17, 19]
HARD1_NOTES = {
    ('middle', 0, 7): "Eight nodes have two middles. fast falls off the end, and slow lands on the second one. Either would do.",
    ('middle', 0, 3): "The left piece needs its own middle. Insert 2, 3, 5, 7 one by one instead, and they'd form a chain.",
    ('done', None, None): "Choosing a middle only once gives a left side 4 rows deep, all in a line. That isn't balanced.",
}
# 2) One value far from the others. Taking the middle VALUE (the first one at or
#    above the average of the two ends) passes both samples; here it picks 100.
HARD2 = [1, 2, 3, 4, 5, 6, 100]
HARD2_NOTES = {
    ('start', 0, 6): "The average of 1 and 100 is about 50, so 'the value nearest the middle' would be 6 or 100. Watch the pointers.",
    ('middle', 0, 6): "The pointers never look at a value. They count nodes, and there are three on each side of 4.",
    ('done', None, None): "Splitting by the middle value makes 100 the root with everything on its left. Balance is about how many, not how big.",
}


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right


class ListNode:
    def __init__(self, val, idx):
        self.val, self.idx, self.next = val, idx, None


def make_list(values):
    nodes = [ListNode(v, i) for i, v in enumerate(values)]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    return nodes


def middle_once(values):
    """First attempt 1: the middle is the root, then insert everything else in order."""
    if not values:
        return None
    m = len(values) // 2
    root = TreeNode(values[m])
    for v in values[:m] + values[m + 1:]:
        node = root
        while True:
            side = 'left' if v < node.val else 'right'
            if getattr(node, side) is None:
                setattr(node, side, TreeNode(v))
                break
            node = getattr(node, side)
    return root


def middle_value(values):
    """First attempt 2: split at the first value at or above the average of the two ends."""
    if not values:
        return None
    average = (values[0] + values[-1]) / 2
    m = next(i for i, v in enumerate(values) if v >= average)
    return TreeNode(values[m], middle_value(values[:m]), middle_value(values[m + 1:]))


def balanced(root):
    def height(n):
        if n is None:
            return 0
        a, b = height(n.left), height(n.right)
        return -1 if a < 0 or b < 0 or abs(a - b) > 1 else 1 + max(a, b)
    return height(root) >= 0


def as_list(root):
    """The tree in LeetCode's level-order form."""
    out, q = [], [root]
    while q:
        n = q.pop(0)
        out.append(n.val if n else None)
        if n:
            q += [n.left, n.right]
    while out and out[-1] is None:
        out.pop()
    return out


def trace(values):
    nodes = make_list(values)
    events, calls, made, cuts = [], [], [], set()

    def rec(kind, head=None, **ptrs):
        last = head
        while last and last.next:
            last = last.next
        rng = (head.idx, last.idx) if head else (None, None)
        events.append(dict(kind=kind, rng=rng, calls=list(calls), made=list(made), cuts=set(cuts),
                           ptrs={n: (p.idx if p else None) for n, p in ptrs.items()}))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def sortedListToBST(self, head):
            if not head:
                return None
            if not head.next:
                made.append(head.idx)
                rec('leaf', head)
                return TreeNode(head.val)

            prev, slow, fast = None, head, head
            calls.append(rec.piece(head))
            rec('start', head, prev=prev, slow=slow, fast=fast)
            while fast and fast.next:
                prev = slow
                slow = slow.next
                fast = fast.next.next
                rec('step', head, prev=prev, slow=slow, fast=fast)
            rec('middle', head, prev=prev, slow=slow, fast=fast)
            prev.next = None
            cuts.add(prev.idx)
            rec('cut', head, prev=prev, slow=slow)

            node       = TreeNode(slow.val)
            made.append(slow.idx)
            rec('root', head, slow=slow)
            events[-1]['right'] = slow.next.idx if slow.next else None
            node.left  = self.sortedListToBST(head)
            node.right = self.sortedListToBST(slow.next)
            calls.pop()
            return node

    def piece(head):
        out = []
        while head:
            out.append(str(head.val))
            head = head.next
        return ' '.join(out)
    rec.piece = piece
    root = Solution().sortedListToBST(nodes[0])
    out = as_list(root)
    rec('done')
    events[-1]['ans'] = out
    return events, root


def words(e, values, seen, notes=None):
    cap, sub, hold = _words(e, values, seen)
    if notes is not None:
        key = (e['kind'], *e['rng'])
        if key in notes:
            return cap, notes[key], (END if e['kind'] == 'done' else KEY)
        if hold == KEY:
            hold = STEP
    return cap, sub, hold


def _words(e, values, seen):
    k, p = e['kind'], e['ptrs']
    first = k not in seen
    seen.add(k)
    val = lambda i: str(values[i])
    a, b = e['rng']
    if k == 'leaf':
        return (f"Only {val(a)} is left in this piece, so it's a leaf.", "", STEP)
    if k == 'start':
        n = b - a + 1
        return (f"This piece has {n} nodes, {val(a)} to {val(b)}. Start slow and fast on the first one.",
                "We need its middle node, and a linked list can't be asked for one directly." if first else "", STEP)
    if k == 'step':
        end = 'has run off the end' if p['fast'] is None else f"is on {val(p['fast'])}"
        return (f"slow moves one node, to {val(p['slow'])}. fast moves two, and {end}.",
                "prev stays one node behind slow." if first else "", STEP)
    if k == 'middle':
        return (f"fast can't move again, so slow is in the middle: {val(p['slow'])}.",
                "fast covers twice the distance, so slow is halfway. No counting needed." if first else "",
                KEY if first else STEP)
    if k == 'cut':
        left = f"{val(a)}" if a == b else f"{val(a)} to {val(b)}"
        return (f"Cut the list after {val(p['prev'])}. The left piece is now {left}.",
                "Without the cut, the left call would walk into the whole list again and never finish." if first else "",
                KEY if first else STEP)
    if k == 'root':
        s, r = p['slow'], e['right']
        rest = f"what follows it goes right." if r is not None else "nothing follows it."
        return (f"{val(s)} becomes a tree node. The left piece goes left, {rest}",
                "Everything before it is smaller and everything after it is bigger, so the order is right by itself." if first else "", STEP)
    return (f"Built: {e['ans']}.".replace('None', 'null'),
            "Every piece was split in half, so no side is more than one row deeper than the other.", END)


def build(values, notes=None):
    events, root = trace(values)
    final = as_list(root)
    idx = {values.index(v): i for i, v in enumerate(final) if v is not None}      # list index -> tree index
    kids = TreeView.structure(final)
    parent = {c: p for p, cs in kids.items() for c in cs if c is not None}
    sc = Scene('#109 Sorted List to BST: the middle node is the root',
               'fast moves two nodes for every one that slow moves. Blue = the piece being split.', height=700, side_width=280)
    legend = [(style('window')[1], 'this piece'), (style('active')[1], 'slow'), (style('good')[1], 'already in the tree')]
    seen = set()
    for e in events:
        k, (a, b), p = e['kind'], e['rng'], e['ptrs']
        styles = {i: 'good' for i in e['made']}
        if a is not None:
            styles.update({i: 'window' for i in range(a, b + 1) if i not in e['made']})
        if p.get('slow') is not None and k != 'root':
            styles[p['slow']] = 'active'
        # None as a pointer means 'null', which is only drawn after the last node
        ptrs = {n: i for n, i in p.items() if i is not None or (n == 'fast' and b == len(values) - 1)}
        nxt = [i + 1 if i + 1 < len(values) else None for i in range(len(values))]
        rings = [(idx[e['made'][-1]], ACTIVE)] if k in ('root', 'leaf') else []
        tstyle = {i: 'muted' for i in kids}
        tstyle.update({idx[i]: 'good' for i in e['made']})
        edges = {(parent[idx[i]], idx[i]): 'good' for i in e['made'] if idx[i] in parent}
        cap, sub, hold = words(e, values, seen, notes)
        sc.frame([ListView(values, nxt, styles, ptrs, cut=e['cuts'], room=14),
                  TreeView(final, styles=tstyle, edges=edges, rings=rings)],
                 cap, sub, hold, side=StackView(list(e['calls']), 'Pieces being split', note='newest on top', empty='(none)'),
                 counters={'nodes built': len(e['made'])}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for values, wrong in ((HARD1, middle_once), (HARD2, middle_value)):
        right = trace(values)[1]
        assert balanced(right) and not balanced(wrong(values))
        assert balanced(wrong(VALUES)) and wrong([]) is None               # LeetCode's samples pass
    assert as_list(trace(HARD1)[1]) == [11, 5, 17, 3, 7, 13, 19, 2]
    assert as_list(trace(HARD2)[1]) == [4, 2, 6, 1, 3, 5, 100]
    assert as_list(middle_value(HARD2)) == [100, 4, None, 2, 6, 1, 3, 5]
    return [(build(HARD1, HARD1_NOTES),
             "Eight values. Take the middle as the root once, insert the rest in order, and the sample passes. "
             "Here that leaves 2, 3, 5, 7 hanging in one long line. Every piece needs its own middle."),
            (build(HARD2, HARD2_NOTES),
             "One value is far bigger than the rest. Split at the middle value and the sample passes, but here 100 "
             "becomes the root and the whole tree leans left. The pointers count nodes and ignore the values.")]


def main():
    args = cli()
    sc = build(VALUES)
    finish(sc, 109, "Watch fast reach the end on the first walk: it covers two nodes for every one that slow does, so "
                    "slow stops exactly in the middle, and that node becomes the root.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
