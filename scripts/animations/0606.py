#!/usr/bin/env python3
"""#606 Construct String from Binary Tree: the first pair of brackets is the left child, the second one the right child.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLE1 = [1, 2, 3, 4]                                          # LeetCode example 1
SAMPLE = [1, 2, 3, None, 4]                                     # LeetCode example 2
# Notes are keyed by (kind, position in the level-order list) or 'done', and hold the frame.
SAMPLE_NOTES = {
    ('empty', 1): "The pair has to stay. Without it, the 4 would move into the first pair, and that means left.",
    'done': "The empty pair is the only sign that the 4 is a right child.",
}

# Hard examples (interactive page only).
# 1) Leaving out every empty pair: passes LeetCode's example 1, and here a different tree comes back.
HARD_PAIRS = [1, 2, 3, None, 4, None, 5, 6]
NOTES_PAIRS = {
    ('empty', 1): "Without this pair, you'd read the 4 as a left child.",
    ('left', 4): "The 6 is on the left, so nothing has to be kept free. The empty pair behind it can go.",
    ('empty', 2): "Once more, a right child without a left one. The rule is the same at every level.",
    'done': "Without the two empty pairs, somebody who draws the tree from the text would put the 4 and the 5 on the left.",
}
# 2) An own stack that remembers the numbers it has seen, instead of the nodes: passes both of LeetCode's examples.
HARD_SAME = [0, 0, -1, None, 0, -1]
NOTES_SAME = {
    ('right', 1): "This is the second 0. If you only remember the number, it looks as if we've finished it already.",
    ('empty', 1): "An empty pair, because the third 0 is on the right.",
    ('left', 2): "This one only has a left child, so it's one pair.",
    'done': "Three nodes have the number 0, and two have -1. Each of them got its own call, so they never get mixed up.",
}


class TreeNode:
    def __init__(self, val, idx=None):
        self.val, self.idx, self.left, self.right = val, idx, None, None


def make(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (a, b) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return nodes[0]


def by_cleaning_up(node):
    """The other way: write every pair, then take out the ones that aren't needed."""
    def full(n):
        return f'{n.val}({full(n.left)})({full(n.right)})' if n else ''
    return full(node).replace('()()', '').replace(')()', ')')


def no_empty_pairs(node):
    """First attempt 1."""
    if node is None:
        return ''
    return str(node.val) + ''.join(f'({no_empty_pairs(c)})' for c in (node.left, node.right) if c)


def remembers_numbers(root):
    """First attempt 2: an own stack, but the set of finished nodes holds their numbers."""
    stack, seen, out = [root], set(), ''
    while stack:
        node = stack[-1]
        if node.val in seen:
            stack.pop()
            out += ')'
            continue
        seen.add(node.val)
        out += f'({node.val}'
        if not node.left and node.right:
            out += '()'
        stack += [c for c in (node.right, node.left) if c]
    return out[1:-1]


def read_back(text):
    """Draw the tree again: the first pair is the left child, the second one the right child. Returns nested tuples."""
    def node(i):
        j = i
        while j < len(text) and text[j] not in '()':
            j += 1
        if j == i:
            return None, i
        kids = []
        while j < len(text) and text[j] == '(' and len(kids) < 2:
            kid, j = node(j + 1)
            kids.append(kid)
            j += 1
        return (int(text[i:j].split('(')[0]), *(kids + [None, None])[:2]), j
    return node(0)[0]


def shape(node):
    return (node.val, shape(node.left), shape(node.right)) if node else None


def trace(level):
    events, open_calls, partly, finished = [], [], {}, set()    # partly: node -> its string so far, as pieces

    def rec(kind, i, **kw):
        events.append(dict(kind=kind, node=i, calls=list(open_calls), partly={k: list(v) for k, v in partly.items()},
                           finished=set(finished), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def tree2str(self, root) -> str:
            if not root:
                partly[open_calls[-1]] += ['(', ')']
                rec('empty', open_calls[-1])
                return ""
            if open_calls:
                partly[open_calls[-1]] += ['(']
            open_calls.append(root.idx)
            val = str(root.val)
            partly[root.idx] = [val]
            if not root.left and not root.right:
                rec('leaf', root.idx, text=val)
                leave(root.idx, val)
                return val
            if not root.right:
                rec('left', root.idx)
                try:                                            # so the step is tied to the return line
                    return f"{val}({self.tree2str(root.left)})"
                finally:
                    leave(root.idx, ''.join(partly[root.idx]), 'join')
            rec('right', root.idx)
            try:
                return f"{val}({self.tree2str(root.left)})({self.tree2str(root.right)})"
            finally:
                leave(root.idx, ''.join(partly[root.idx]), 'join')

    def leave(i, text, kind=None):
        if kind:
            rec(kind if len(open_calls) > 1 else 'done', i, text=text)
        open_calls.pop()
        finished.add(i)
        del partly[i]
        if open_calls:
            partly[open_calls[-1]] += [text, ')']

    got = Solution().tree2str(make(level))
    assert got == events[-1]['text'] == by_cleaning_up(make(level)) and read_back(got) == shape(make(level))
    return events


def words(e, level, notes, seen):
    k, v = e['kind'], level[e['node']]
    note = notes.get(k if k == 'done' else (k, e['node']))
    first = k not in seen
    seen.add(k)
    if k == 'right':
        return f"The {v} has a right child, so it needs both pairs of brackets.", note or ("The first pair is for the left child, and the second one for the right child." if first else ''), KEY if note else STEP
    if k == 'left':
        return f"The {v} only has a left child, so it needs one pair of brackets.", note or '', KEY if note else STEP
    if k == 'empty':
        return f"The {v} has no left child, so there's nothing to put into the first pair.", note or '', KEY if note else STEP
    if k == 'leaf':
        return f"The {v} has no children. Its string is just the number.", "No brackets at all, and it's finished." if first else '', STEP if first else 1.3
    if k == 'join':
        return f"The {v} is finished: {e['text']}", note or ("This whole string goes into the brackets of the node above." if first else ''), STEP
    return f"The root is finished too: {e['text']}", notes['done'], END


def pieces(parts, look):
    """Chips for a string: the number, brackets, and the finished strings of the children."""
    out = []
    for j, s in enumerate(parts):
        empty = s in '()' and (parts[j:j + 2] == ['(', ')'] or parts[j - 1:j + 1] == ['(', ')'])
        out.append((s, 'gold' if empty else 'window' if s in '()' else 'active' if j == 0 else 'good'))
    return [(s, 'good') for s, _ in out] if look == 'done' else out


def build(level, subtitle, notes):
    sc = Scene('#606 Construct String from Binary Tree: first pair left, second pair right', subtitle, side_width=270)
    legend = [(ACTIVE, 'we are here'), (style('window')[1], 'waiting for a child'), (style('gold')[1], 'empty pair that stays'), (style('good')[1], 'finished')]
    seen = set()
    for e in trace(level):
        k, cur = e['kind'], e['node']
        styles = {i: 'good' for i in e['finished']}
        styles.update({i: 'window' for i in e['calls']})
        styles[cur] = 'good' if k == 'done' else 'active'
        waiting = [(f"{level[i]}:  {''.join(e['partly'][i])}", 'active' if i == cur else None) for i in e['calls']]
        cap, sub, hold = words(e, level, notes, seen)
        now = ChipsView(pieces(e['partly'][cur], k), title='The answer' if k == 'done' else f'The string of the {level[cur]}, so far' if k not in ('leaf', 'join') else f'The string of the {level[cur]}', size=19)
        sc.frame([TreeView(level, styles=styles, rings=[] if k == 'done' else [(cur, ACTIVE)]), now], cap, sub, hold,
                 side=StackView([] if k == 'done' else waiting, title='Open calls', note='node: its string so far', empty='(all finished)'),
                 legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert no_empty_pairs(make(SAMPLE1)) == by_cleaning_up(make(SAMPLE1)) == no_empty_pairs(make(SAMPLE)) == '1(2(4))(3)'
    assert by_cleaning_up(make(HARD_PAIRS)) == '1(2()(4(6)))(3()(5))' and no_empty_pairs(make(HARD_PAIRS)) == '1(2(4(6)))(3(5))'
    assert read_back('1(2(4(6)))(3(5))') == shape(make([1, 2, 3, 4, None, 5, None, 6]))
    for lv in (SAMPLE1, SAMPLE):                                # first attempt 2 passes both of LeetCode's examples
        assert remembers_numbers(make(lv)) == by_cleaning_up(make(lv))
    assert by_cleaning_up(make(HARD_SAME)) == '0(0()(0))(-1(-1))' and remembers_numbers(make(HARD_SAME)) == '0)(-1))'
    return [(build(HARD_PAIRS, 'Hard example: right children without a left one, in two places.', NOTES_PAIRS),
             "Leaving out every empty pair passes LeetCode's first example. Here it gives 1(2(4(6)))(3(5)), and that's the text of another tree, with the 4 "
             "and the 5 on the left. The answer is 1(2()(4(6)))(3()(5))."),
            (build(HARD_SAME, 'Hard example: the same numbers come up again and again.', NOTES_SAME),
             "If you do it with your own stack, you have to remember which nodes you've seen. If you remember their numbers instead, both of LeetCode's examples "
             "still pass. Here it gives 0)(-1)), which isn't even a valid string. The answer is 0(0()(0))(-1(-1)).")]


def main():
    args = cli()
    sc = build(SAMPLE, 'Each node puts the finished strings of its children into its own brackets.', SAMPLE_NOTES)
    finish(sc, 606, "Watch the 2: it has no left child, but its first pair of brackets stays, so that the 4 lands in the second one.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
