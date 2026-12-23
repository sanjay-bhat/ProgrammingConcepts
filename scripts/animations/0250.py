#!/usr/bin/env python3
"""#250 Count Univalue Subtrees: ask both children first, then answer yes or no, and count each yes.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [5, 1, 5, 5, 5, None, 5]                       # LeetCode example 1
SAMPLES = [(MAIN, 4), ([], 0), ([5, 5, 5, 5, 5, None, 5], 6)]

# Hard examples (interactive page only). Notes are keyed by (kind, node index) or 'done', and hold the frame.
# 1) Comparing a node with its two children only, and ignoring what they answered. Passes all three samples.
HARD_DEEP = [4, 4, 4, 4, 4, None, 4, 7]
NOTES_DEEP = {
    ('mismatch', 3): "The 7 is a perfectly good subtree by itself, but it spoils every subtree above it.",
    ('side', 1): "Look at its two children: 4 and 4, the same as this node. The 7 is one level further down, where a quick look doesn't reach.",
    ('side', 0): "The root matches both its children as well. It has to go by their answers, not only by their values.",
    'done': "Compare each node only with its children, and you'd count the root and the 4 on its left as well. You'd answer 6.",
}
# 2) Joining the two calls with 'and', so the second side is skipped after a no. Asked left first, LeetCode's
#    first sample catches it. Asked right first, all three samples pass, and this one doesn't.
HARD_SKIP = [1, 2, 3, 2, 2, 3, 4]
NOTES_SKIP = {
    ('mismatch', 2): "This no doesn't spoil the 3 and the 4 below. They were counted before the answer came up.",
    ('side', 0): "If we'd asked the right side first and stopped at its no, we'd never have visited the left. All three subtrees there would be missing.",
    'done': "Ask the right side first, and stop when it says no, and you'd answer 2.",
}


class TreeNode:
    def __init__(self, val, idx):
        self.val, self.idx, self.left, self.right = val, idx, None, None


def make(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (l, r) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(l), nodes.get(r)
    return nodes.get(0)


def values(node):
    return [node.val] + values(node.left) + values(node.right) if node else []


def every_subtree(node):
    """The slow, certain answer: walk the whole subtree of every node."""
    return every_subtree(node.left) + every_subtree(node.right) + (len(set(values(node))) == 1) if node else 0


def children_only(node):
    """First attempt 1: a node counts when its own children match it, whatever is further down."""
    if not node:
        return 0
    same = all(c is None or c.val == node.val for c in (node.left, node.right))
    return children_only(node.left) + children_only(node.right) + same


def stop_at_a_no(root, first, second):
    """First attempt 2: 'is_uni(first) and is_uni(second)', which skips the second side after a no."""
    count = 0

    def is_uni(node):
        nonlocal count
        if not node:
            return True
        if not (is_uni(getattr(node, first)) and is_uni(getattr(node, second))):
            return False
        if any(c and c.val != node.val for c in (node.left, node.right)):
            return False
        count += 1
        return True

    is_uni(root)
    return count


def trace(level):
    events, calls, done, asking = [], [], {}, []

    class Solution:
        def countUnivalSubtrees(self, root: TreeNode) -> int:
            def rec(kind, node=None, **kw):
                events.append(dict(kind=kind, node=node.idx if node else None, calls=list(calls), done=dict(done), count=self.count, **kw))

            # ---- the notebook's solution, with rec() calls added ----
            self.count = 0

            def is_uni(node):
                if asking:
                    rec('ask', asking.pop())                   # recorded here, so the line shown is the caller's question
                if not node:
                    return True
                calls.append(node.idx)
                if node.left or node.right:
                    asking.append(node)
                left = is_uni(node.left)
                right = is_uni(node.right)
                if left and right:
                    if node.left and node.left.val != node.val:
                        done[node.idx] = False
                        rec('mismatch', node, child=node.left.val)
                        calls.pop()
                        return False
                    if node.right and node.right.val != node.val:
                        done[node.idx] = False
                        rec('mismatch', node, child=node.right.val)
                        calls.pop()
                        return False
                    self.count += 1
                    done[node.idx] = True
                    rec('yes', node, kids=[c.val for c in (node.left, node.right) if c])
                    calls.pop()
                    return True
                done[node.idx] = False
                rec('side', node, left=left, right=right)
                calls.pop()
                return False

            is_uni(root)
            rec('done')
            return self.count

    assert Solution().countUnivalSubtrees(make(level)) == every_subtree(make(level))
    return events


def words(e, level, notes, seen):
    k = e['kind']
    note = (notes or {}).get('done' if k == 'done' else (k, e['node']))
    hold = KEY if note else STEP
    first = k not in seen
    seen.add(k)
    if k == 'done':
        return f"The root has answered. {e['count']} subtrees have a single value.", note or "Every node was visited once, and each one only looked at its own children.", END
    v = level[e['node']]
    if k == 'ask':
        why = "It can't answer until both of them have." if first else ''
        return f"This node is a {v}. Before it answers, it asks its children, left side first.", note or why, hold
    if k == 'yes':
        n = len(e['kids'])
        if n == 0:
            why = "Its two empty sides say yes, because there's nothing in them that could be different." if 'leaf' not in seen else ''
            seen.add('leaf')
            return f"This {v} has nothing below it, so it's a yes. That's {e['count']}.", note or why, KEY if note else STEP
        who = "its only child says yes, and it's" if n == 1 else "both children say yes, and they're"
        return f"This is a {v}: {who} {v} as well. That's {e['count']}.", note or '', hold
    if k == 'mismatch':
        n = sum(c is not None for c in TreeView.structure(level)[e['node']])
        who = "Its child says yes" if n == 1 else "Both sides say yes"
        why = "Its children's subtrees were already counted, and they stay counted." if first else ''
        return f"{who}, but this is a {v} and it has a {e['child']} below it. So it's a no.", note or why, KEY if note or notes is None else STEP
    side = 'left' if not e['left'] else 'right'
    why = "We still asked the right side. Stop at the first no, and those subtrees would never be counted." if side == 'left' else ''
    return f"The {side} side of this {v} said no, so it's a no here too.", note or why, KEY if note or notes is None else STEP


def build(level, subtitle, notes=None):
    sc = Scene('#250 Count Univalue Subtrees: ask the children first', subtitle, side_width=270)
    parent = {c: p for p, cs in TreeView.structure(level).items() for c in cs if c is not None}
    legend = [(ACTIVE, 'answering now'), (style('window')[1], 'waiting for its children'), (style('good')[1], 'yes, counted'), (style('bad')[1], 'no')]
    seen = set()
    for e in trace(level):
        st = {i: 'window' for i in e['calls']}
        st.update({i: 'good' if yes else 'bad' for i, yes in e['done'].items()})
        cur = e['node']
        if e['kind'] == 'ask':
            st[cur] = 'active'
        labels = {i: 'yes' if yes else 'no' for i, yes in e['done'].items()}
        stack = [(f'is_uni({level[i]})' + ('' if i not in e['done'] else '  = yes' if e['done'][i] else '  = no'),
                  None if i not in e['done'] else 'good' if e['done'][i] else 'bad') for i in e['calls']]
        cap, sub, hold = words(e, level, notes, seen)
        sc.frame(TreeView(level, styles=st, labels=labels, edges={(parent[i], i): 'active' for i in e['calls'] if i in parent},
                          rings=[(cur, ACTIVE)] if cur is not None else []),
                 cap, sub, hold, side=StackView(stack, 'Waiting to answer', base='caller', empty='(finished)'),
                 counters={'count': e['count']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for lv, want in SAMPLES:                                   # attempt 1, and attempt 2 asked right first, pass all three samples
        assert every_subtree(make(lv)) == children_only(make(lv)) == stop_at_a_no(make(lv), 'right', 'left') == want
    assert stop_at_a_no(make(MAIN), 'left', 'right') == 2      # asked left first, the first sample catches it
    assert every_subtree(make(HARD_DEEP)) == 4 and children_only(make(HARD_DEEP)) == 6
    assert every_subtree(make(HARD_SKIP)) == 5 and stop_at_a_no(make(HARD_SKIP), 'right', 'left') == 2
    return [
        (build(HARD_DEEP, 'Hard example: a 7 hidden at the bottom of a tree of 4s. Answer 4.', NOTES_DEEP),
         "A tree of 4s with one 7 at the very bottom. Comparing each node with its two children, and not with what they answered, passes "
         "all three samples. Here it counts two nodes that have the 7 further down, and answers 6. The right answer is 4."),
        (build(HARD_SKIP, 'Hard example: the right side says no, and the left side has three subtrees to count. Answer 5.', NOTES_SKIP),
         "One side says no while the other has plenty to count. Joining the two calls with an 'and' stops at the first no. Ask the right "
         "side first, and all three samples pass, but here it answers 2. The right answer is 5."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: how many nodes have only one value from there down?')
    finish(sc, 250, "Watch what happens after the 1 says no: the right side is still asked, and it adds two more to the count.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
