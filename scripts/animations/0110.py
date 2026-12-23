#!/usr/bin/env python3
"""#110 Balanced Binary Tree: heights travel up; the first imbalance becomes -1 and skips the rest.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The tree is the classic trap: the
root's two sides are equally tall (3 and 3), but each child of the root is
lopsided, so checking only the root would wrongly say true.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

LEVEL = [1, 2, 2, 3, None, None, 3, 4, None, None, 4]

# Hard examples (interactive page only). Notes are keyed by (kind, node value) or
# 'start' / 'done' and replace that frame's second caption line (held as a KEY moment).
# 1) Every gap is 0 or 1, so the tree IS balanced, yet its leaves sit at depths 3, 4 and 5.
#    Comparing the deepest leaf with the shallowest one passes all three of LeetCode's
#    samples and says false here. Answer: true.
HARD1 = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, None, 11, None, None, None, 12]
HARD1_NOTES = {
    'start': "The deepest leaf is at depth 5 and the shallowest is at depth 3. Is that already unbalanced?",
    ('return', 7): "This leaf is at depth 3, two levels above the deepest one. The rule never compares leaves with each other.",
    ('return', 1): "The rule only compares a node's own two sides. Every node passed, right up to the root.",
    'done': "Leaves two levels apart are fine. Comparing the deepest leaf with the shallowest would have said false.",
}
# 2) The only bad node is a right child whose sibling is empty. Treat its -1 as a height
#    and the gap from 0 is 1, which looks fine: the bad news vanishes. Checking only left_h for
#    -1 has the same hole, and both pass LeetCode's samples. Answer: false.
HARD2 = [1, 2, 3, 4, None, None, 5, None, None, 6, None, None, 7]
HARD2_NOTES = {
    'start': "Trouble is hiding deep on the right this time. Watch how the news travels back up.",
    ('return', 5): "Now that -1 has to reach the root. Its parent has an empty left side, which is where it can get lost.",
    ('return', 3): "Skip this check and the gap between 0 and -1 is only 1, which looks fine. Node 3 would report height 1.",
    ('return', 1): "Had node 3 reported 1, the root would have seen heights 2 and 1 and said balanced.",
    'done': "Checking only the left side for -1 would have said true. Both sides need the check.",
}


class TreeNode:
    def __init__(self, val, idx):
        self.val, self.idx, self.left, self.right = val, idx, None, None


def make(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (l, r) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(l), nodes.get(r)
    return nodes[0]


def trace(level):
    events, calls, done = [], [], {}

    def rec(kind, **kw):
        events.append(dict(kind=kind, calls=[list(c) for c in calls], done=dict(done), **kw))

    def ret(node, value, why, **kw):          # recorder only: logs what this call returns
        calls[-1][1] = value
        done[node.idx] = value
        rec('return', node=node.idx, value=value, why=why, **kw)
        calls.pop()

    class Solution:
        # ---- the notebook's solution, with rec()/ret() calls added ----
        def isBalanced(self, root) -> bool:
            def check_height(node) -> int:
                if calls:
                    calls[-1][2] += 1
                if not node:
                    rec('null', parent=calls[-1][0], side='left' if calls[-1][2] == 1 else 'right')
                    return 0
                calls.append([node.idx, None, 0])
                rec('call', node=node.idx)
                left_h  = check_height(node.left)
                try:
                    if left_h  == -1: return -1
                finally:                                   # recorder only
                    if left_h == -1: ret(node, -1, 'left-bad')
                right_h = check_height(node.right)
                try:
                    if right_h == -1: return -1
                finally:                                   # recorder only
                    if right_h == -1: ret(node, -1, 'right-bad')
                if abs(left_h - right_h) > 1: ret(node, -1, 'gap', l=left_h, r=right_h); return -1
                ret(node, 1 + max(left_h, right_h), 'ok', l=left_h, r=right_h)
                return 1 + max(left_h, right_h)
            return check_height(root) != -1

    rec('start')
    answer = Solution().isBalanced(make(level))
    rec('done', ans=answer)
    return events


def words(e, level, seen, notes=None):
    cap, sub, hold = _words(e, level)
    if notes is None:
        return cap, sub, hold
    k = e['kind']
    if k == 'start':
        cap = "The rule applies at every node: its two sides may differ in height by at most 1."
    key = (k, level[e['node']]) if 'node' in e else k
    if key in notes:
        return cap, notes[key], (END if k == 'done' else KEY)
    if sub in seen:                                        # explained once is enough
        sub = ''
    seen.add(sub)
    return cap, sub, min(hold, STEP)


def _words(e, level):
    k = e['kind']
    v = lambda i: level[i]
    if k == 'start':
        return ("The root's two sides are both 3 tall, so a root-only check would say true.",
                "But the rule applies at every node. Each call returns a height, or -1 for trouble.", KEY)
    if k == 'call':
        return (f"check_height({v(e['node'])}): left child first.",
                "This call waits on the stack until its children report.", STEP)
    if k == 'null':
        return (f"{v(e['parent'])}'s {e['side']} child is empty: height 0.", "", QUICK)
    if k == 'return':
        n, w = v(e['node']), e['why']
        if w == 'ok':
            return (f"Node {n}: heights {e['l']} and {e['r']}, gap {abs(e['l'] - e['r'])}. Fine, return {e['value']}.",
                    "", STEP if e['l'] or e['r'] else QUICK * 2)
        if w == 'gap':
            return (f"Node {n}: heights {e['l']} and {e['r']}, a gap of {abs(e['l'] - e['r'])}. Unbalanced: return -1.",
                    "This node is below the root, so a root-only check never sees it.", KEY)
        if w == 'right-bad':
            return (f"Node {n}: its right child reported -1, so it returns -1 too.",
                    "Bad news from either side goes straight up.", KEY)
        return (f"Node {n}: its left child reported -1, so it returns -1 at once.",
                "It doesn't even look at its right side: the answer is already settled.", KEY)
    return (f"isBalanced returns {str(e['ans']).lower()}.",
            "The faded nodes on the right were never visited: the -1 skipped them.", END)


def build(level, subtitle, notes=None):
    sc = Scene('#110 Balanced Binary Tree: check every node, pass -1 up',
               subtitle)
    legend = [(ACTIVE, 'current call'), (style('window')[1], 'waiting'),
              (style('good')[1], 'balanced here'), (style('bad')[1], 'returned -1')]
    kids = TreeView.structure(level)
    parent = {c: p for p, cs in kids.items() for c in cs if c is not None}
    seen = set()
    for e in trace(level):
        waiting = [c[0] for c in e['calls']]
        styles = {i: ('bad' if h == -1 else 'good') for i, h in e['done'].items()}
        styles.update({i: 'window' for i in waiting if i not in e['done']})
        if e['kind'] == 'done':
            styles.update({i: 'muted' for i in kids if i not in e['done']})
        rings = []
        cur = e.get('node') if e['kind'] in ('call', 'return') else (e.get('parent') if e['kind'] == 'null' else None)
        if cur is not None:
            rings.append((cur, ACTIVE))
            if e['kind'] == 'call':
                styles[cur] = 'active'
        edges = {(parent[i], i): 'active' for i in waiting if i in parent}
        labels = {i: f'{h}' if h == -1 else f'h {h}' for i, h in e['done'].items()}
        stack = [(f'check_height({level[i]})' + ('' if a is None else f'  = {a}'),
                  None if a is None else ('bad' if a == -1 else 'good')) for i, a, _ in e['calls']]
        if e['kind'] == 'null':
            stack.append(('check_height(empty)  = 0', 'muted'))
        cap, sub, hold = words(e, level, seen, notes)
        res = str(e['ans']).lower() if e['kind'] == 'done' else '?'
        sc.frame(TreeView(level, styles=styles, labels=labels, edges=edges, rings=rings),
                 cap, sub, hold,
                 side=StackView(stack, 'Call stack', base='isBalanced', empty='(empty)'),
                 counters={'answer': res}, legend=legend)
    return sc


def leaf_gap(root):
    """First attempt: the deepest and shallowest leaves may be at most one level apart."""
    depths = []

    def walk(node, d):
        if node:
            if not node.left and not node.right:
                depths.append(d)
            walk(node.left, d + 1)
            walk(node.right, d + 1)
    walk(root, 1)
    return not depths or max(depths) - min(depths) <= 1


def left_check_only(root):
    """First attempt: the notebook's code without the check on right_h."""
    def height(node):
        if not node:
            return 0
        left_h = height(node.left)
        if left_h == -1:
            return -1
        right_h = height(node.right)
        return -1 if abs(left_h - right_h) > 1 else 1 + max(left_h, right_h)
    return height(root) != -1


def prove():
    """The first attempts pass LeetCode's samples and get the hard examples wrong."""
    for lv, ans in (([3, 9, 20, None, None, 15, 7], True), ([1, 2, 2, 3, 3, None, None, 4, 4], False)):
        assert trace(lv)[-1]['ans'] == leaf_gap(make(lv)) == left_check_only(make(lv)) == ans
    assert trace(HARD1)[-1]['ans'] is True and leaf_gap(make(HARD1)) is False
    assert trace(HARD2)[-1]['ans'] is False and left_check_only(make(HARD2)) is True


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(HARD1, 'Hard example: leaves at depths 3, 4 and 5, but no node has a gap over 1.', HARD1_NOTES),
             "Comparing the deepest leaf with the shallowest passes every LeetCode sample, then says false here "
             "because they're two levels apart. No single node has a gap over 1, so the answer is true."),
            (build(HARD2, 'Hard example: one bad node, on the right, next to an empty spot.', HARD2_NOTES),
             "Forget to check the right side for -1 and node 3 sees 0 and -1, a gap of only 1, so the bad news "
             "vanishes and the code says true. Node 5 really is unbalanced, so the answer is false.")]


def main():
    args = cli()
    sc = build(LEVEL, 'Under each node: the height it returned, or -1 if something below is unbalanced.')
    finish(sc, 110, "Watch the left 2: one side is 2 tall and the other is empty, so it returns -1, "
                    "and the root passes that straight up without visiting its right side.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
