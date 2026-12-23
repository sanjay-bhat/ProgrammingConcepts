#!/usr/bin/env python3
"""#515 Largest Value in Each Tree Row: one round of the queue per row, with a fresh maximum each time.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 3, 2, 5, 3, None, 9]                                # LeetCode example 1
SAMPLES = [MAIN, [1, 2, 3]]
# Notes are keyed by (step, row, node value or None) and hold the frame.
NOTES_MAIN = {
    ('take', 2, 2): "The 2 can't be the largest of its row. But its child might be the largest of the next one, so it has to join.",
    ('take', 3, 9): "It's the child of the 2, the smaller node of the row above. The rows have nothing to do with each other.",
}

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# 1) Starting the maximum at 0.
HARD_ZERO = [-4, -2, 3, -5, -1, -6, None, None, None, -3, -7]
NOTES_ZERO = {
    ('take', 1, -4): "Starting at 0, the -4 would lose, and you'd report a 0 that isn't in the tree.",
    ('take', 2, 3): "This is the only row with a positive value, and the only one where starting at 0 would do no harm.",
    ('row', 3, None): "All three values are negative. The largest one is the one closest to 0.",
    ('row', 4, None): "Starting at 0, you'd have returned 0, 3, 0 and 0.",
}
# 2) Setting the maximum once, before the first row.
HARD_CARRY = [4, 9, 6, -1, None, 5, 8, 2, None, None, None, 7]
NOTES_CARRY = {
    ('round', 3, None): "The 9 from the row above is forgotten now. If it weren't, nothing in this row could beat it.",
    ('take', 3, -1): "It's the child of the 9, the largest one above. That doesn't help it in this row.",
    ('row', 3, None): "Without the fresh start, you'd write down 9 again.",
    ('row', 4, None): "The largest values can go down from row to row. Without the fresh start, you'd have returned 4, 9, 9 and 9.",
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


def rows(root):
    """The values of each row."""
    out, row = [], [root]
    while row:
        out.append([n.val for n in row])
        row = [c for n in row for c in (n.left, n.right) if c]
    return out


def largest(root):
    """The plain, certain answer."""
    return [max(r) for r in rows(root)]


def from_zero(root):
    """First attempt 1: the maximum of each row starts at 0."""
    return [max([0] + r) for r in rows(root)]


def carried_over(root):
    """First attempt 2: the maximum is set once, before the first row."""
    out, best = [], float('-inf')
    for r in rows(root):
        best = max([best] + r)
        out.append(best)
    return out


def trace(level):
    events = []
    st = {'queue': [], 'row': 0, 'best': None, 'done': [], 'result': [], 'won': []}

    def rec(kind, **kw):
        events.append(dict(kind=kind, queue=[n.idx for n in st['queue']], row=st['row'], best=st['best'],
                           done=list(st['done']), result=list(st['result']), won=list(st['won']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def largestValues(self, root):
            if not root:
                return []
            result, queue = [], deque([root])
            st['queue'], st['result'] = queue, result
            while queue:
                level_max = float('-inf')
                st['row'] += 1
                st['best'] = None
                rec('round')
                for _ in range(len(queue)):
                    node = queue.popleft()
                    before = level_max
                    st['done'].append(node.idx)
                    level_max = max(level_max, node.val)
                    if level_max > before:
                        st['best'] = node
                    # the queue is drawn as it looks once the children have joined
                    rec('take', node=node, before=before, kids=[c for c in (node.left, node.right) if c])
                    if node.left:  queue.append(node.left)
                    if node.right: queue.append(node.right)
                result.append(level_max)
                st['won'].append(st['best'].idx)
                rec('row')
            try:                                               # so the last step is tied to the return line
                return result
            finally:
                rec('done')

    got = Solution().largestValues(make(level))
    assert got == largest(make(level))
    return events


def words(e, level, notes, first):
    k, r = e['kind'], e['row']
    if k == 'round':
        names = ', '.join(str(level[i]) for i in e['queue'])
        one = len(e['queue']) == 1
        cap = f"Row {r} is {'only ' if one else ''}{names}. The largest value starts {'again, ' if r > 1 else ''}lower than any number."
        note = notes.get(('round', r, None), '')
        if not note and first and r == 1:
            note = "The queue always holds exactly one row at the start of a round."
        return cap, note, KEY if ('round', r, None) in notes else 2.2 if note else 1.4
    if k == 'take':
        n = e['node']
        if e['best'] is n:
            cap = f"Take out {n.val}. " + ("It's the first one, so it's the largest so far." if e['before'] == float('-inf') else f"It beats the {e['before']}.")
        else:
            cap = f"Take out {n.val}. The {e['best'].val} is still the largest." if n.val < e['best'].val else f"Take out {n.val}. It's equal, so nothing changes."
        kids = [c.val for c in e['kids']]
        if kids:
            cap += f" Its {'child' if len(kids) == 1 else 'children'} {' and '.join(map(str, kids))} {'joins' if len(kids) == 1 else 'join'} at the back."
        note = notes.get(('take', r, n.val), '')
        return cap, note, KEY if note else 1.2
    if k == 'row':
        note = notes.get(('row', r, None), '')
        return f"Row {r} is finished. Its largest value is {e['best'].val}.", note, KEY if note else 1.3
    return f"The queue is empty. The answer is {e['result']}.", "One value per row, and every node was looked at once.", END


def build(level, subtitle, notes, first=False):
    sc = Scene('#515 Largest Value in Each Row: start again for every row', subtitle)
    legend = [(ACTIVE, 'just taken out'), (style('window')[1], 'in the queue'), (style('good')[1], 'largest of its row')]
    for e in trace(level):
        k = e['kind']
        waiting = e['queue'] + ([c.idx for c in e['kids']] if k == 'take' else [])
        styles = {i: 'muted' for i in e['done']}
        styles.update({i: 'window' for i in waiting})
        styles.update({i: 'good' for i in e['won']})
        if e['best']:
            styles[e['best'].idx] = 'good'
        rings = [(e['node'].idx, ACTIVE)] if k == 'take' else []
        cap, sub, hold = words(e, level, notes, first)
        sc.frame([QueueView([(str(level[i]), 'window') for i in waiting], 'Queue'),
                  TextView([(f"result = {e['result']}", 'good')], size=17),
                  TreeView(level, styles=styles, rings=rings)], cap, sub, hold,
                 counters={'largest': e['best'].val if e['best'] else '-∞'}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert from_zero(make(level)) == carried_over(make(level)) == largest(make(level))
    assert (largest(make(HARD_ZERO)), from_zero(make(HARD_ZERO))) == ([-4, 3, -1, -3], [0, 3, 0, 0])
    assert (largest(make(HARD_CARRY)), carried_over(make(HARD_CARRY))) == ([4, 9, 8, 7], [4, 9, 9, 9])
    return [
        (build(HARD_ZERO, 'Hard example: almost all values are negative.', NOTES_ZERO),
         "Starting each row's maximum at 0 passes LeetCode's examples, because they only have positive values. Here, three of the four rows "
         f"are all negative. You'd answer {from_zero(make(HARD_ZERO))}. The answer is {largest(make(HARD_ZERO))}."),
        (build(HARD_CARRY, 'Hard example: the largest values go down again further below.', NOTES_CARRY),
         "If the maximum is set once and not for every row, the largest value so far is carried down. In LeetCode's examples each row beats "
         f"the one above, so it passes. Here you'd answer {carried_over(make(HARD_CARRY))}. The answer is {largest(make(HARD_CARRY))}."),
    ]


def main():
    args = cli()
    assert trace(MAIN)[-1]['result'] == [1, 3, 9]
    sc = build(MAIN, 'root = [1,3,2,5,3,null,9]. One round of the queue for each row.', NOTES_MAIN, first=True)
    finish(sc, 515, "Watch the 2 in the second row: it can't win there, but its child, the 9, wins the row below.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
