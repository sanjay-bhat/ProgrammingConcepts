#!/usr/bin/env python3
"""#385 Mini Parser: keep the lists that are still open on a stack.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. LeetCode's NestedInteger is replaced by a small class here.
"""
import json
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = '[123,[456,[789]]]'                                      # LeetCode's second example
SAMPLES = ['324', MAIN]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (kind, position in the text) or 'done', and hold the frame.
HARD_ZERO = '[0,[],[10,0]]'                                     # 1) "if num:" as the check for a number
NOTES_ZERO = {
    ('add', 2): "There's text before the comma, so it's a number. Whoever checks the value with \"if num\" loses this zero.",
    ('close', 4): "No text between the brackets, so there's no number. This is the case the check is meant for.",
    ('add', 11): "Another real zero.",
    'done': "Checking the value instead of the text gives [[],[10]]. Both zeros are gone.",
}
HARD_MINUS = '[-7,[[-12],[]],3]'                                # 2) only the digits are collected
NOTES_MINUS = {
    ('add', 3): "The text of the number is -7, with the sign. LeetCode's examples have no negative numbers.",
    ('skip', 10): "Only the innermost list has closed. The one around it is still open and goes on.",
    ('add', 16): "Two lists have closed, so the 3 goes into the outermost one again.",
    'done': "Whoever only collects the digits gets [7,[[12],[]],3].",
}


class NestedInteger:
    def __init__(self, value=None):
        self.value, self.items, self.node = value, [], None

    def add(self, elem):
        self.items.append(elem)


def plain(x):
    return x.value if x.value is not None else [plain(y) for y in x.items]


def text(x):
    return json.dumps(plain(x), separators=(',', ':'))


def digit_loop(s, zeros=True, signs=True):
    """The common first attempt: build the number digit by digit. zeros=False: "if num" decides whether
    there's a number. signs=False: a minus is ignored."""
    if s[0] != '[':
        return int(s)
    stack, num, have, sign = [], 0, False, 1
    for c in s:
        if c == '[':
            stack.append([])
        elif c == '-':
            sign = -1 if signs else 1
        elif c.isdigit():
            num, have = num * 10 + int(c), True
        else:
            if have if zeros else num:
                stack[-1].append(sign * num)
            num, have, sign = 0, False, 1
            if c == ']' and len(stack) > 1:
                x = stack.pop()
                stack[-1].append(x)
    return stack[0]


def trace(s):
    events, made, edges = [], [], []                            # display only: the nodes and lines of the drawing

    def rec(kind, i, start, open_lists, **kw):
        events.append(dict(kind=kind, i=i, start=start, open=[(x.node, text(x)) for x in open_lists],
                           made=list(made), edges=list(edges), **kw))

    def new(x, parent):                                         # display only: where the element will stand in the tree
        x.node = f'{parent.node}.{len(parent.items)}' if parent else 'r'
        made.append(x.node)

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def deserialize(self, s: str) -> NestedInteger:
            if s[0] != '[':
                return NestedInteger(int(s))
            open_lists = []
            start = 0
            rec('start', None, 0, open_lists)
            for i, c in enumerate(s):
                if c == '[':
                    open_lists.append(NestedInteger())
                    new(open_lists[-1], open_lists[-2] if len(open_lists) > 1 else None)
                    rec('open', i, i, open_lists, node=open_lists[-1].node)
                    start = i + 1
                elif c == ',' or c == ']':
                    if start < i:
                        top = open_lists[-1]                    # display only
                        node = f'{top.node}.{len(top.items)}'
                        open_lists[-1].add(NestedInteger(int(s[start:i])))
                        made.append(node)
                        edges.append((top.node, node))
                        rec('add', i, start, open_lists, node=node, number=s[start:i])
                    elif c == ',':                              # display only
                        rec('skip', i, start, open_lists)
                    empty = c == ']' and s[i - 1] == '['        # display only
                    start = i + 1
                    if c == ']' and len(open_lists) > 1:
                        inner = open_lists.pop()
                        open_lists[-1].add(inner)
                        edges.append((open_lists[-1].node, inner.node))
                        rec('close', i, i, open_lists, node=inner.node, inner=text(inner), empty=empty)
            rec('done', None, len(s), open_lists)
            return open_lists[0]

    assert plain(Solution().deserialize(s)) == json.loads(s)
    return events


def layout(nested):
    """{node: (x, y)} and {node: text}: a tree with the outer list on top."""
    leaves, pos, label = [0], {}, {}

    def place(x, node, depth):
        label[node] = '[ ]' if isinstance(x, list) else str(x)
        kids = [place(y, f'{node}.{i}', depth + 1) for i, y in enumerate(x)] if isinstance(x, list) else []
        if not kids:
            kids = [leaves[0]]
            leaves[0] += 1
        pos[node] = (sum(kids) / len(kids), depth)
        return pos[node][0]

    place(nested, 'r', 0)
    wide, deep = max(1, leaves[0] - 1), max(1, max(d for _, d in pos.values()))
    return {k: (0.5 if leaves[0] == 1 else x / wide, y / deep) for k, (x, y) in pos.items()}, label, deep


def words(e, s, note, seen):
    k = e['kind']
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return "Read the text once. Lists that aren't closed yet wait on a stack.", "The list we opened last is always the first one to close.", KEY
    if k == 'done':
        return "The last bracket closes the outermost list, and that's the result.", note, END
    if k == 'open':
        n = len(e['open'])
        cap = "An opening bracket: start a new, empty list." if n == 1 else f"An opening bracket: start a new list. {n} lists are open now."
        return cap, note or ("Whatever comes next goes into this one." if n == 2 and 'inner' not in seen and not seen.add('inner') else ''), KEY if note else STEP
    if k == 'add':
        c = 'comma' if s[e['i']] == ',' else 'closing bracket'
        cap = f"A {c}, so the number before it is finished. Add {e['number']} to the list on top."
        return cap, note or ("A number has no end sign of its own. It ends when a comma or a bracket comes." if first else ''), KEY if note or first else STEP
    if k == 'skip':
        return "A comma right after a bracket. There's no number in between, so there's nothing to add.", note, KEY if note or first else STEP
    if e['empty']:
        cap = "A closing bracket right after the opening one. The empty list goes into the list around it."
    else:
        cap = f"The bracket closes {e['inner']}. It leaves the stack and goes into the list around it."
    return cap, note or ("It's complete now, so nothing in it can change any more." if first else ''), KEY if note or first else STEP


def build(s, subtitle, notes=None):
    pos, label, deep = layout(json.loads(s))
    tall = 60 + 72 * deep
    sc = Scene('#385 Mini Parser: a stack of open lists', subtitle, side_width=270, height=380 + tall)
    legend = [(ACTIVE, 'right now'), (style('gold')[1], 'this number'), (style('window')[1], 'open list'), (style('good')[1], 'finished')]
    seen, notes = set(), notes or {}
    for e in trace(s):
        k, i = e['kind'], e['i']
        cap, sub, hold = words(e, s, notes.get('done' if k == 'done' else (k, i), ''), seen)
        read = len(s) if k == 'done' else -1 if i is None else i
        look = {p: 'muted' if p < read else 'plain' for p in range(len(s))}
        if k == 'add':
            look |= {p: 'gold' for p in range(e['start'], i)}
        if i is not None:
            look[i] = 'active'
        waiting = {n for n, _ in e['open']} if k != 'done' else set()
        nodes = {n: 'window' if n in waiting else 'good' for n in e['made']}
        if 'node' in e:
            nodes[e['node']] = 'active' if k != 'add' else 'gold'
        stack = [(t, 'window') for _, t in e['open']] if k != 'done' else [(e['open'][0][1], 'good')]
        tree = GraphView({n: pos[n] for n in e['made']}, e['edges'], styles=nodes, text={n: label[n] for n in e['made']}, height=tall)
        if not e['made']:
            tree = TextView(['(nothing built yet)'], size=16)
        sc.frame([ArrayView(list(s), styles=look, indices=False, cell=32), tree], cap, sub, hold,
                 side=StackView(stack, title='Open lists' if k != 'done' else 'Result', note='innermost on top' if k != 'done' else ''), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s in SAMPLES:
        assert digit_loop(s, zeros=False) == digit_loop(s, signs=False) == json.loads(s)    # both attempts pass LeetCode's examples
    for s in (HARD_ZERO, HARD_MINUS):
        assert digit_loop(s) == json.loads(s)
    assert digit_loop(HARD_ZERO, zeros=False) == [[], [10]]
    assert digit_loop(HARD_MINUS, signs=False) == [7, [[12], []], 3]
    return [
        (build(HARD_ZERO, 'Hard example: a zero is a number, and an empty list has none.', NOTES_ZERO),
         "Many solutions build the number digit by digit and then ask \"if num\" to see whether there was one. That works until a 0 comes: "
         "it looks the same as no number at all."),
        (build(HARD_MINUS, 'Hard example: minus signs, and numbers after an inner list.', NOTES_MINUS),
         "LeetCode's examples have no negative numbers, so a forgotten minus sign goes unnoticed. And here, the outer lists go on after an inner "
         "one has closed, so the stack has to be right."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 's = "[123,[456,[789]]]"')
    finish(sc, 385, "Watch the lines in the tree: a list is only connected to the one around it when its closing bracket comes.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
