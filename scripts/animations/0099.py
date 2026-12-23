#!/usr/bin/env python3
"""#99 Recover BST: read the tree in sorted order, find where the order breaks, swap two values.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

LEVEL = [1, 3, None, None, 2]          # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by (kind, node index)
# and replace that frame's second caption line (held as a KEY moment).
# 1) The two breaks are far apart: 1 6 3 4 5 2 7. In both samples the bad
#    values sit next to each other, so "stop once the order looks fine again"
#    passes them, then swaps 6 with 3 here and leaves the tree broken.
HARD1 = [4, 6, 2, 1, 3, 5, 7]
HARD1_NOTES = {
    ('break1', 4): "6 is out of place, but is 3 the other one? It might only look wrong because it follows the 6.",
    ('visit', 0): "The order looks fine again. Stopping here would swap 6 with 3, which isn't the mistake.",
    ('break2', 2): "Here's the real partner. second moves from 3 to 2; first stays on 6.",
    ('done', None): "Stopping at the first break gives 1 3 6 4 5 2 7, still broken. You have to read the whole tree.",
}
# 2) The misplaced value is 0. Keeping the previous VALUE and testing
#    `if prev and prev > value` treats 0 as "nothing before it": both samples
#    pass, and here the first break is missed and the wrong pair is swapped.
HARD2 = [2, -1, 5, 0, -4]
HARD2_NOTES = {
    ('first', 3): "The value before the next one will be 0. Written as 'if prev and ...', a 0 counts as 'nothing there'.",
    ('break1', 1): "'if prev and prev > value' skips this break, because prev is 0. first would never land on the 0.",
    ('break2', 4): "That version sees only this break, so it would swap -1 with -4.",
    ('done', None): "Testing the value's truthiness gives 0 -4 -1 2 5, still broken. Keep the node, or test 'is not None'.",
}


class TreeNode:
    def __init__(self, val, idx):
        self.val, self.idx, self.left, self.right = val, idx, None, None


def make_tree(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (l, r) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(l), nodes.get(r)
    return nodes[0]


def in_order(node):
    return in_order(node.left) + [node] + in_order(node.right) if node else []


def stops_early(level):
    """First attempt 1: look at the first break and the pair right after it, then stop."""
    root = make_tree(level)
    a = in_order(root)
    for i in range(1, len(a)):
        if a[i - 1].val > a[i].val:
            first, second = a[i - 1], a[i]
            if i + 1 < len(a) and a[i].val > a[i + 1].val:
                second = a[i + 1]
            first.val, second.val = second.val, first.val
            break
    return [n.val for n in in_order(root)]


def zero_is_nothing(level):
    """First attempt 2: remember the previous value and test it with `if prev and ...`."""
    root = make_tree(level)
    first = second = prev = before = None
    for n in in_order(root):
        if prev and prev > n.val:
            first = first or before
            second = n
        prev, before = n.val, n
    if first:
        first.val, second.val = second.val, first.val
    return [n.val for n in in_order(root)]


def trace(level):
    events, calls, seen, sol = [], [], [], None
    root = make_tree(level)
    every = {n.idx: n for n in in_order(root)}

    def rec(kind, **kw):
        ptr = {k: getattr(sol, k, None) for k in ('first', 'second', 'prev')}
        events.append(dict(kind=kind, calls=list(calls), seen=list(seen), vals={i: n.val for i, n in every.items()},
                           ptr={k: (n.idx if n else None) for k, n in ptr.items()}, **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def recoverTree(self, root) -> None:
            self.first = self.second = self.prev = None

            def inorder(node):
                if not node:
                    return
                calls.append(node.idx)
                rec('enter', node=node.idx, has_left=bool(node.left))
                inorder(node.left)
                before, broke = self.prev, False
                if self.prev and self.prev.val > node.val:
                    broke = True
                    if not self.first:
                        self.first = self.prev
                        broke = 'break1'
                    self.second = node
                seen.append(node.idx)
                rec(('break2' if broke is True else broke) if broke else 'visit' if before else 'first',
                    node=node.idx, before=before.idx if before else None)
                self.prev = node
                inorder(node.right)
                calls.pop()

            rec('start')
            inorder(root)
            rec('found')
            self.first.val, self.second.val = self.second.val, self.first.val
            rec('done')

    sol = Solution()
    sol.recoverTree(root)
    return events


def words(e, notes=None):
    cap, sub, hold = _words(e)
    if notes is not None:
        key = (e['kind'], e.get('node'))
        if key in notes:
            return cap, notes[key], (END if e['kind'] == 'done' else KEY)
        if hold == KEY and e['kind'] == 'start':
            hold = STEP
    return cap, sub, hold


def _words(e):
    k, v = e['kind'], e['vals']
    p = {n: v[i] if i is not None else None for n, i in e['ptr'].items()}
    x = v[e['node']] if 'node' in e else None
    b = v[e['before']] if e.get('before') is not None else None
    if k == 'start':
        return ("Read the tree left side first, then the node, then its right side.",
                "In a healthy search tree that gives the values in sorted order. Two swapped values break the order.", KEY)
    if k == 'enter':
        return (f"inorder({x}): " + ("its left side has to be read first." if e['has_left'] else
                                     "nothing on its left, so it's next to be read."), "", QUICK * 1.8)
    if k == 'first':
        return (f"Read {x}. It's the first value, so there's nothing to compare it with.", "", STEP)
    if k == 'visit':
        return (f"Read {x}. It's bigger than {b}, the one before it. Fine.", "", STEP)
    if k == 'break1':
        return (f"Read {x}, straight after {b}. The order goes DOWN: something's wrong here.",
                f"{b} is too big for its place, so first = {b}. For now, second = {x}.", KEY)
    if k == 'break2':
        return (f"Read {x}, straight after {b}. Down again: the second break.",
                f"The value that's too small is the one after the drop, so second moves to {x}. first stays {p['first']}.", KEY)
    if k == 'found':
        return (f"The whole tree has been read. The misplaced values are {p['first']} and {p['second']}.",
                "first came from the first break, second from the last one.", STEP)
    order = ' '.join(str(v[i]) for i in e['seen'])
    return (f"Swap the two values: the tree now reads {order}. Sorted.",
            "No node moved, only two values. Each node was read once: O(n) time.", END)


def build(level, notes=None):
    sc = Scene('#99 Recover BST: find where the sorted order breaks',
               f'root = {level}. Two values were swapped by mistake.'.replace('None', 'null'))
    legend = [(ACTIVE, 'being read'), (style('window')[1], 'waiting for its left side'), (style('bad')[1], 'misplaced'),
              (style('good')[1], 'fixed')]
    kids = TreeView.structure(level)
    parent = {c: p for p, cs in kids.items() for c in cs if c is not None}
    for e in trace(level):
        k, v, seen, ptr = e['kind'], e['vals'], e['seen'], e['ptr']
        now = [v.get(i) for i in range(len(level))]
        styles = {i: 'window' for i in e['calls'] if i not in seen}
        styles.update({i: 'muted' for i in seen})
        labels = {}
        for name in ('first', 'second'):
            if ptr[name] is not None:
                styles[ptr[name]] = 'good' if k == 'done' else 'bad'
                labels[ptr[name]] = name
        if k in ('visit', 'break1', 'break2') and e['before'] not in labels:
            labels[e['before']] = 'prev'
        rings = [(e['node'], ACTIVE)] if 'node' in e else []
        edges = {(parent[i], i): 'active' for i in e['calls'] if i in parent}
        strip_styles = {j: styles.get(i, 'plain') for j, i in enumerate(seen)}
        if 'node' in e and k != 'enter' and strip_styles[len(seen) - 1] == 'muted':
            strip_styles[len(seen) - 1] = 'active'
        if k == 'done':
            strip_styles = {j: 'good' for j in range(len(seen))}
        slots = [v[i] for i in seen] + [None] * (len(v) - len(seen))
        strip = ArrayView(slots, strip_styles, title='read so far', indices=False, cell=46,
                          cuts=[len(seen) - 1] if k in ('break1', 'break2') else [])
        show = lambda i: '-' if i is None else str(v[i])
        text = TextView([f"first = {show(ptr['first'])}    second = {show(ptr['second'])}"], size=17)
        stack = [f'inorder({v[i]})' for i in e['calls']]
        cap, sub, hold = words(e, notes)
        sc.frame([strip, text, TreeView(now, styles=styles, labels=labels or {0: ''}, edges=edges, rings=rings)], cap, sub, hold,
                 side=StackView(stack, 'Call stack', base='recoverTree', empty='(empty)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    def right(level):
        e = trace(level)[-1]
        return [e['vals'][i] for i in e['seen']]
    for level, wrong, bad in ((HARD1, stops_early, [1, 3, 6, 4, 5, 2, 7]), (HARD2, zero_is_nothing, [0, -4, -1, 2, 5])):
        assert right(level) == sorted(v for v in level if v is not None) and wrong(level) == bad
        assert wrong([1, 3, None, None, 2]) == [1, 2, 3] and wrong([3, 1, 4, None, None, 2]) == [1, 2, 3, 4]   # samples pass
    return [(build(HARD1, HARD1_NOTES),
             "2 and 6 were swapped, and they're far apart in the reading order: 1 6 3 4 5 2 7. Stop at the first "
             "break and you'd swap 6 with 3. The real partner only shows up at the second break."),
            (build(HARD2, HARD2_NOTES),
             "One of the swapped values is 0. Remember the previous value and test it with 'if prev and ...', and "
             "the 0 counts as nothing: the first break is missed and the wrong two values get swapped.")]


def main():
    args = cli()
    sc = build(LEVEL)
    finish(sc, 99, "Watch the second break: first stays where it is, and only second moves. The value that's too big "
                   "shows up at the first break, the one that's too small at the last.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
