#!/usr/bin/env python3
"""#339 Nested List Weight Sum: each open list knows its own depth and its own total.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import re
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[1, 1], 2, [1, 1]]                                       # LeetCode example 1
SAMPLES = [(MAIN, 10), ([1, [4, [6]]], 27), ([0], 0)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind of step, how often it has happened), or by the kind alone, and hold the frame.
# 1) Going level by level, and stopping at the first level that has no numbers.
HARD_GAP = [1, [[5, [2]]], 3]
NOTES_GAP = {
    'start': "At depth 2, there won't be a single number. Is that the end?",
    ('enter', 1): "There's no number in this list, only another list.",
    ('number', 2): "Whoever stops at the first level without numbers never sees this 5.",
    'done': "Stop at the first level without numbers, and you'd only get the 1 and the 3. That's 4.",
}
# 2) One depth for everybody, raised on the way in and lowered after the last element of a list.
HARD_EMPTY = [[], 3, [[], 4], 5]
NOTES_EMPTY = {
    'start': "Two of the lists are empty. Watch what happens to the depth after them.",
    ('back', 1): "The call for the empty list is over, and its depth is gone with it. We're still at depth 1.",
    ('number', 1): "A shared depth that is lowered after the last element would still be 2 here. An empty list has no last element.",
    'done': "With that shared depth, you'd get 37.",
}


class NestedInteger:
    """What LeetCode hands over. `node` is only for the picture."""
    def __init__(self, x, node='r'):
        self.raw, self.node = x, node
        self.x = x if isinstance(x, int) else [NestedInteger(y, f'{node}.{i}') for i, y in enumerate(x)]

    def isInteger(self):
        return isinstance(self.x, int)

    def getInteger(self):
        return self.x

    def getList(self):
        return self.x


def count_brackets(nested):
    """A certain answer in another way: count the brackets that are open in the text."""
    total = depth = 0
    for part in re.findall(r'\[|\]|-?\d+', str(nested)):
        if part in '[]':
            depth += 1 if part == '[' else -1
        else:
            total += depth * int(part)
    return total


def stops_at_a_gap(nested):
    """First attempt 1: level by level, as long as the level has numbers."""
    total, depth, level = 0, 1, nested
    while any(isinstance(x, int) for x in level):
        total += depth * sum(x for x in level if isinstance(x, int))
        level = [y for x in level if not isinstance(x, int) for y in x]
        depth += 1
    return total


def shared_depth(nested):
    """First attempt 2: one depth for everybody, lowered after the last element of a list."""
    st = dict(depth=0, total=0)

    def go(items):
        st['depth'] += 1
        for i, x in enumerate(items):
            if isinstance(x, int):
                st['total'] += x * st['depth']
            else:
                go(x)
            if i == len(items) - 1:
                st['depth'] -= 1
    go(nested)
    return st['total']


def trace(nested):
    root = NestedInteger(nested)
    events, calls = [], []                                       # display only: [node, depth, total] of the open calls
    names = {}

    def register(n):
        if not n.isInteger():
            names[id(n.x)] = n.node
            for m in n.x:
                register(m)
    register(root)

    def rec(kind, **kw):
        events.append(dict(kind=kind, calls=[tuple(c) for c in calls], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def depthSum(self, nestedList):
            def go(items, depth):
                calls.append([names[id(items)], depth, 0])       # display only
                total = 0
                rec('enter' if depth > 1 else 'start', node=names[id(items)], depth=depth, raw=[i.raw for i in items])
                for item in items:
                    if item.isInteger():
                        total += item.getInteger() * depth
                        calls[-1][2] = total                     # display only
                        rec('number', node=item.node, val=item.x, depth=depth, total=total)
                    else:
                        before = total                           # display only
                        total += go(item.getList(), depth + 1)
                        calls[-1][2] = total                     # display only
                        rec('back', node=item.node, raw=item.raw, got=total - before, depth=depth, total=total)
                calls.pop()                                      # display only
                return total

            try:                                                 # so the last step is tied to the return line
                return go(nestedList, 1)
            finally:
                rec('done', total=events[-1]['total'])

    assert Solution().depthSum(root.getList()) == count_brackets(nested)
    return events


def layout(nested):
    """{node: (x, y)}, edges, {node: raw value}: a tree with the outer list on top."""
    leaves, deepest, pos, edges, raw = [0], [0], {}, [], {}

    def place(x, node, depth):
        raw[node] = x
        deepest[0] = max(deepest[0], depth)
        if isinstance(x, int) or not x:
            at = leaves[0]
            leaves[0] += 1
        else:
            kids = [place(y, f'{node}.{i}', depth + 1) for i, y in enumerate(x)]
            edges.extend((node, f'{node}.{i}') for i in range(len(x)))
            at = sum(kids) / len(kids)
        pos[node] = (at, depth)
        return at

    place(nested, 'r', 0)
    wide, deep = max(1, leaves[0] - 1), max(1, deepest[0])
    return {k: (x / wide, y / deep) for k, (x, y) in pos.items()}, edges, raw


def show(x):
    return str(x).replace(' ', '')


def words(e, count, note):
    k = e['kind']
    first = count == 1
    hold = KEY if note or first else STEP
    if k == 'start':
        return "We start with the outer list. Its depth is 1.", note or "Each open list keeps its own depth and its own total.", KEY
    if k == 'enter':
        what = f"the list {show(e['raw'])}" if e['raw'] else 'an empty list'
        return (f"Here's {what}. Go in, with depth {e['depth']}.", note or ("The list around it waits. Its own depth doesn't change." if first else ''), hold)
    if k == 'number':
        return (f"A number: {e['val']} × depth {e['depth']} = {e['val'] * e['depth']}. The total of this list is {e['total']}.", note, hold)
    if k == 'back':
        return (f"The inner list gives {e['got']}. Back at depth {e['depth']}, the total is {e['total']}.", note or ("We didn't have to lower anything. This list still has its own depth." if first else ''), hold)
    return f"The outer list is finished. The answer is {e['total']}.", note or "Each number was multiplied by its depth, and each element was looked at once.", END


def build(nested, subtitle, notes=None):
    legend = [(style('window')[1], 'open list'), (ACTIVE, 'happening now'), (style('good')[1], 'added'), (style('muted')[1], 'finished list')]
    pos, edges, raw = layout(nested)
    tall = 100 + 66 * max(n.count('.') for n in raw)              # room for every level of the tree
    sc = Scene('#339 Nested List Weight Sum: number times depth', subtitle, side_width=270, height=max(500, 280 + tall))
    text = {n: str(x) if isinstance(x, int) else '[ ]' for n, x in raw.items()}
    notes, counts, closed, added = notes or {}, {}, set(), {}
    for e in trace(nested):
        k = e['kind']
        counts[k] = counts.get(k, 0) + 1
        cap, sub, hold = words(e, counts[k], notes.get((k, counts[k]), notes.get(k, '')))
        if k == 'number':
            added[e['node']] = f"× {e['depth']}"
        if k == 'back':
            closed.add(e['node'])
        if k == 'done':
            closed.add('r')
        styles = {n: 'muted' for n in closed} | {n: 'good' for n in added} | {n: 'window' for n, _, _ in e['calls']}
        if k != 'done':
            styles[e['node']] = 'active'
        entries = [f"depth {d}   total {t}" for _, d, t in e['calls']]
        sc.frame(GraphView(pos, edges, styles=styles, text=text, labels=added, height=tall), cap, sub, hold,
                 side=StackView(entries, title='Open lists', note='the innermost one on top', empty='(none)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nested, want in SAMPLES:
        assert count_brackets(nested) == stops_at_a_gap(nested) == shared_depth(nested) == want
    assert count_brackets(HARD_GAP) == 27 and stops_at_a_gap(HARD_GAP) == 4
    assert count_brackets(HARD_EMPTY) == 16 and shared_depth(HARD_EMPTY) == 37
    return [
        (build(HARD_GAP, 'Hard example: nestedList = [1,[[5,[2]]],3]. No number at depth 2. Answer: 27.', NOTES_GAP),
         "Go level by level, and stop at the first level without numbers. That passes all three of LeetCode's examples. "
         "But here, depth 2 has only a list in it, and the 5 and the 2 are further down. You'd get 4. The answer is 27."),
        (build(HARD_EMPTY, 'Hard example: nestedList = [[],3,[[],4],5]. Two empty lists. Answer: 16.', NOTES_EMPTY),
         "Keep one depth for everybody: raise it when a list starts, and lower it after its last element. That passes all three of LeetCode's examples. "
         "But an empty list has no last element, so the depth stays too high. You'd get 37. The answer is 16."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nestedList = [[1,1],2,[1,1]]')
    finish(sc, 339, "Watch the open lists on the right. Each one has its own depth, so the 2 counts once, although we come from a deeper list.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
