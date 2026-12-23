#!/usr/bin/env python3
"""#536 Construct Binary Tree from String: one reading position, and one call for each block.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403
from anim_lib import _cell, _ring  # noqa: E402

MAIN = '4(2(3)(1))(6(5))'                                      # LeetCode example 1
SAMPLES = [MAIN, '4(2(3)(1))(6(5)(7))', '-4(2(3)(1))(6(5)(7))']
# Notes are keyed by (step, node value) and hold the frame.
NOTES_MAIN = {
    ('open', 2): "The 4 has to wait. A new call reads this block on its own, exactly as if it were the whole string.",
    ('left', 2): "The bracket that closes the block belongs to the 2. It opened it, so it steps over it. Now it can see the next block.",
    ('left', 6): "The next character is a closing bracket, so the 6 has no second block. It has no right child.",
}

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's three examples.
# 1) Reading only one digit for each number.
HARD_DIGITS = '5(12(3)(40))(6(78))'
NOTES_DIGITS = {
    ('read', 12): "Both digits belong to it. If you read only one, you'd get a 1, and you'd step over the 2 as if it were the closing bracket.",
    ('read', 3): "With the 2 skipped, the 5 would take this block for its own second one, and the 3 would be its right child.",
}
# 2) Looking for a minus only at the start of the string.
HARD_MINUS = '8(-3(6(-1)(4))(-2))(7)'
NOTES_MINUS = {
    ('read', -3): "If you only check the first character of the string, you'd find no digit here. You'd make a 0 and stop reading.",
    ('read', 4): "The number before it was negative, but this one isn't. The sign starts with plus in every call.",
}


class TreeNode:
    def __init__(self, val):
        self.val, self.left, self.right = val, None, None


def to_level(root):
    """LeetCode's level-order list, and the position of each node in it."""
    out, where, row = [], {}, [root]
    while row:
        nxt = []
        for n in row:
            if n:
                where[id(n)] = len(out)
                nxt += [n.left, n.right]
            out.append(n.val if n else None)
        row = nxt
    while out and out[-1] is None:
        out.pop()
    return out, where


def by_cutting(s):
    """An independent check: find the end of each block by counting brackets, and cut it out."""
    cut = s.find('(')
    if cut < 0:
        return TreeNode(int(s))
    node, blocks, depth, start = TreeNode(int(s[:cut])), [], 0, cut
    for i in range(cut, len(s)):
        depth += {'(': 1, ')': -1}.get(s[i], 0)
        if depth == 0:
            blocks.append(s[start + 1:i])
            start = i + 1
    node.left = by_cutting(blocks[0])
    node.right = by_cutting(blocks[1]) if len(blocks) > 1 else None
    return node


def first_attempt(s, one_digit=False, root_minus=False):
    """The notebook's method in short, with one of two mistakes."""
    idx = 0

    def parse():
        nonlocal idx
        sign, num = 1, 0
        if idx < len(s) and s[idx] == '-' and (idx == 0 or not root_minus):
            sign, idx = -1, idx + 1
        while idx < len(s) and s[idx].isdigit():
            num, idx = num * 10 + int(s[idx]), idx + 1
            if one_digit:
                break
        node = TreeNode(sign * num)
        if idx < len(s) and s[idx] == '(':
            idx += 1
            node.left = parse()
            idx += 1
        if idx < len(s) and s[idx] == '(':
            idx += 1
            node.right = parse()
            idx += 1
        return node
    return to_level(parse())[0]


def trace(s):
    events, calls, made, keep = [], [], [], []

    def rec(kind, me, node=None, **kw):
        events.append(dict(kind=kind, idx=me.idx, node=node, calls=[tuple(c) for c in calls], made=made[:], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def str2tree(self, s):
            if not s:
                return None
            self.idx = 0
            rec('start', self)

            def parse():
                begin = self.idx
                sign = 1
                if self.idx < len(s) and s[self.idx] == '-':
                    sign = -1; self.idx += 1
                num = 0
                while self.idx < len(s) and s[self.idx].isdigit():
                    num = num * 10 + int(s[self.idx]); self.idx += 1
                node = TreeNode(sign * num)
                calls.append([node, 'read'])
                made.append(node)
                rec('read', self, node, begin=begin)
                if self.idx < len(s) and s[self.idx] == '(':
                    calls[-1][1] = 'left'
                    rec('open', self, node, side='left')
                    self.idx += 1; node.left = parse(); self.idx += 1
                    calls[-1][1] = 'read'
                    rec('left', self, node)
                if self.idx < len(s) and s[self.idx] == '(':
                    calls[-1][1] = 'right'
                    rec('open', self, node, side='right')
                    self.idx += 1; node.right = parse(); self.idx += 1
                    calls[-1][1] = 'read'
                    rec('right', self, node)
                calls.pop()
                return node

            try:                                               # so the last step is tied to the return line
                keep.append(parse())
                return keep[0]
            finally:
                rec('done', self)

    root = Solution().str2tree(s)
    level, where = to_level(root)
    assert level == to_level(by_cutting(s))[0] == first_attempt(s)
    return events, level, where


def words(e, s, notes, seen):
    k, i = e['kind'], e['idx']
    after = s[i] if i < len(s) else ''
    v = e['node'].val if e['node'] else None
    if k == 'start':
        return ("One position moves through the string, and all calls share it.",
                "A tree is a number with up to two blocks in brackets, and each block is a tree again.", 2.6)
    if k == 'read':
        cap = f"Read the number {v} and make a node."
        sub = "No bracket opens after it, so it's a leaf, and this call is done." if after != '(' else ''
        hold = 1.7 if sub else 1.2
        if sub and 'leaf' in seen:
            sub, hold = "It's a leaf.", 1.3
        elif sub:
            seen.add('leaf')
    elif k == 'open':
        cap = f"A bracket opens: that's the {e['side']} child of {v}. Step over the bracket and start a new call."
        sub, hold = ('', 1.5)
    elif k == 'left':
        cap = f"The left child of {v} is done. Step over the closing bracket."
        sub = "Another bracket opens, so there's a right child too." if after == '(' else f"No other bracket opens, so {v} has no right child, and its call is done."
        hold = 1.8
    elif k == 'right':
        cap, sub, hold = f"The right child of {v} is done. Step over the closing bracket.", f"{v} has both children, so its call is done.", 1.5
    else:
        return "The string is over, and the tree is finished.", f"{len(s)} characters, and each one was read once.", END
    note = notes.get(('open' if k == 'open' and e['side'] == 'left' else k, v), '') if k != 'open' else ''
    return cap, note or sub, KEY if note else hold


class Letters(View):
    """The string in rows of 12, so that it stays readable on a phone. Read characters are grey."""
    PER = 12

    def __init__(self, s, styles, at):
        self.s, self.styles, self.at = s, styles, at

    def draw(self, p, box):
        x0, y0, _, _ = box
        size, gap, high = 38, 5, 50
        for i, c in enumerate(self.s):
            x, y = x0 + (i % self.PER) * (size + gap), y0 + 2 + (i // self.PER) * high
            _cell(p, (x, y, x + size, y + size), self.styles.get(i, 'plain'), c, lw=2)
            if i == self.at:
                _ring(p, (x, y, x + size, y + size), ACTIVE, 4, 3, 9)
        self.used = (len(self.s) - 1) // self.PER * high + size + 12


def build(s, subtitle, notes):
    sc = Scene('#536 Tree from String: one call for each block', subtitle)
    legend = [(ACTIVE, 'position, or this call'), (style('good')[1], 'just read'), (style('window')[1], 'node with an open call'), (style('muted')[1], 'done')]
    events, level, where = trace(s)
    waits = {'read': 'reading', 'left': 'waits for the left', 'right': 'waits for the right'}
    seen = set()
    for q, e in enumerate(events):
        k = e['kind']
        made = {where[id(n)] for n in e['made']}
        shown = [v if j in made else None if v is None else '' for j, v in enumerate(level)]
        styles = {j: 'plain' for j, v in enumerate(level) if v is not None}
        styles.update({j: 'muted' for j in made})
        if k == 'done':
            styles = {j: 'good' for j in made}
        for n, _ in e['calls']:
            styles[where[id(n)]] = 'window'
        rings = [(where[id(e['node'])], ACTIVE)] if e['node'] else []
        chars = {j: 'muted' for j in range(e['idx'])}
        if k == 'read':
            chars.update({j: 'good' for j in range(e['begin'], e['idx'])})
            styles[where[id(e['node'])]] = 'good'
        pile = [f"{n.val}: {waits[w]}" for n, w in e['calls']]
        cap, sub, hold = words(e, s, notes, seen)
        if k == 'open' and e['side'] == 'left':
            child = e['node'].left.val                         # notes for a block are keyed by its first number
            if ('open', child) in notes:
                sub, hold = notes[('open', child)], KEY
        sc.frame([Letters(s, chars, e['idx']), TreeView(shown, styles=styles, rings=rings)], cap, sub, hold,
                 side=StackView(pile, 'Open calls', empty='(none yet)' if k == 'start' else '(all done)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s in SAMPLES:                                          # both first attempts pass LeetCode's examples
        right = to_level(by_cutting(s))[0]
        assert first_attempt(s, one_digit=True) == first_attempt(s, root_minus=True) == right
    assert (trace(HARD_DIGITS)[1], first_attempt(HARD_DIGITS, one_digit=True)) == ([5, 12, 6, 3, 40, 78], [5, 1, 3])
    assert (trace(HARD_MINUS)[1], first_attempt(HARD_MINUS, root_minus=True)) == ([8, -3, 7, 6, -2, None, None, -1, 4], [8, 0])
    return [
        (build(HARD_DIGITS, 'Hard example: some numbers have two digits.', NOTES_DIGITS),
         "All numbers in LeetCode's examples have one digit, so reading a single character passes. Here, the 12 would become a 1, and its 2 "
         "would be skipped like a bracket. You'd build [5, 1, 3]. The answer is [5, 12, 6, 3, 40, 78]."),
        (build(HARD_MINUS, 'Hard example: the negative numbers are further down.', NOTES_MINUS),
         "In LeetCode's examples, only the root is negative, so checking the first character of the string for a minus passes. Here, you'd "
         "build [8, 0] and stop. The answer is [8, -3, 7, 6, -2, null, null, -1, 4]."),
    ]


def main():
    args = cli()
    assert trace(MAIN)[1] == [4, 2, 6, 3, 1, 5]
    sc = build(MAIN, f's = "{MAIN}"', NOTES_MAIN)
    finish(sc, 536, "Watch what happens after the 3: its call ends, the 2 steps over the closing bracket, and finds its second block.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
