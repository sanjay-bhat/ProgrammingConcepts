#!/usr/bin/env python3
"""#341 Flatten Nested List Iterator: a stack of open lists, each with the place where we carry on.

The trace comes from running the notebook's Python class with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[1, 1], 2, [1, 1]]                                       # LeetCode example 1
SAMPLES = [(MAIN, [1, 1, 2, 1, 1]), ([1, [4, [6]]], [1, 4, 6])]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# 1) hasNext only checks if the stack is empty: after the 3 there are only empty lists left,
#    it says true, and next has nothing to return. Answer [3].
EMPTY = [[], 3, [[], []]]
# 2) hasNext opens one list, not as many as it takes: behind [[5]] there's another list,
#    and next returns no number. Answer [5,7,8].
DEEP = [[[5]], [[[7], 8]]]

EMPTY_NOTES = {
    ('pop', 1): "We opened a list and got nothing out of it. So the loop goes on.",
    ('next', 1): "The stack isn't empty now. Whoever says true for that reason promises a number that doesn't exist.",
    ('done', 1): "The first attempt said true here, and then crashed in next().",
}
DEEP_NOTES = {
    ('open', 1): "It starts with a list again, not with a number. Opening just one isn't enough.",
    ('int', 1): "Three lists are open at the same time, and each one has its own bookmark.",
}


class NestedInteger:
    """What LeetCode hands over. `node` is only for the picture."""
    def __init__(self, x, node='r'):
        self.raw, self.node = x, node
        self.x = x if isinstance(x, int) else [NestedInteger(y, f'{node}.{i}') for i, y in enumerate(x)]

    def isInteger(self):
        return isinstance(self.x, int)

    def getInteger(self):
        return self.x if self.isInteger() else None

    def getList(self):
        return None if self.isInteger() else self.x


def flatten(x):
    """The slow, certain answer: recursion over the whole thing."""
    return [x] if isinstance(x, int) else [v for y in x for v in flatten(y)]


class StackNotEmpty:
    """First attempt 1: put the elements on a stack, and say 'more' as long as it isn't empty."""
    def __init__(self, nested):
        self.stack = nested[::-1]

    def hasNext(self):
        return len(self.stack) > 0

    def next(self):
        while not self.stack[-1].isInteger():
            self.stack.extend(self.stack.pop().getList()[::-1])
        return self.stack.pop().getInteger()


class OpensOne(StackNotEmpty):
    """First attempt 2: if there's a list on top, open it, once."""
    def hasNext(self):
        if self.stack and not self.stack[-1].isInteger():
            self.stack.extend(self.stack.pop().getList()[::-1])
        return len(self.stack) > 0

    def next(self):
        return self.stack.pop().getInteger()


def collect(cls, nested):
    it, out = cls(NestedInteger(nested).getList()), []
    while it.hasNext():
        try:
            out.append(it.next())
        except IndexError:
            return out + ['crash']
    return out


def trace(nested):
    root = NestedInteger(nested)
    events, out = [], []
    names = {id(root.getList()): root}
    asked = [False]                                              # display only: next() asks hasNext() again

    def register(n):
        if not n.isInteger():
            names[id(n.getList())] = n
            for m in n.getList():
                register(m)

    def rec(kind, it, **kw):
        if kind == 'int' and asked[0]:
            return
        events.append(dict(kind=kind, stack=[(names[id(items)].node, place) for items, place in it.stack], out=out[:], **kw))

    # ---- the notebook's class, with rec() calls added ----
    class NestedIterator:
        def __init__(self, nestedList):
            self.stack = [[nestedList, 0]]
            rec('start', self)

        def next(self) -> int:
            asked[0] = True
            self.hasNext()
            asked[0] = False
            items, place = self.stack[-1]
            self.stack[-1][1] += 1
            try:
                return items[place].getInteger()
            finally:
                out.append(items[place].x)
                rec('next', self, node=items[place].node, val=items[place].x)

        def hasNext(self) -> bool:
            while self.stack:
                items, place = self.stack[-1]
                if place == len(items):
                    self.stack.pop()
                    rec('pop', self, node=names[id(items)].node, raw=names[id(items)].raw)
                elif items[place].isInteger():
                    try:
                        return True
                    finally:
                        rec('int', self, node=items[place].node, val=items[place].x)
                else:
                    self.stack[-1][1] += 1
                    self.stack.append([items[place].getList(), 0])
                    rec('open', self, node=items[place].node, raw=items[place].raw)
            try:
                return False
            finally:
                rec('done', self)

    register(root)
    it = NestedIterator(root.getList())
    got = []
    while it.hasNext():
        got.append(it.next())
    assert got == flatten(nested)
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
    return {k: (0.5 if leaves[0] == 1 else x / wide, y / deep) for k, (x, y) in pos.items()}, edges, raw


def show(x):
    return str(x).replace(' ', '')


def words(e, count, note):
    k = e['kind']
    hold = KEY if note or count == 1 else STEP
    if k == 'start':
        return ("Only the outer list is open, and we stand at its first place.",
                "Nothing gets unpacked in advance. We'll open the lists as we meet them.", KEY)
    if k == 'open':
        if not e['raw']:
            return "There's a list. Step past it, and open it. It's empty.", note, hold
        return (f"There's a list, {show(e['raw'])}. Step past it, then open it.",
                note or ("The bookmark below already points behind it, so we won't open it twice." if count == 1 else ''), hold)
    if k == 'int':
        return (f"We stand on a number, the {e['val']}. So hasNext() is true.",
                note or ("It doesn't take the number. Asking again would give the same answer." if count == 1 else ''), hold)
    if k == 'next':
        return f"next() returns the {e['val']}, and moves the bookmark one place on.", note, KEY if note else STEP
    if k == 'pop':
        if not e['stack']:
            return "The outer list is finished, too. Take it off.", note, STEP
        return (f"The list {show(e['raw'])} is finished. Take it off the stack.",
                note or ("Now the list around it is on top, with its bookmark where we left it." if count == 1 else ''), hold)
    return "The stack is empty, so there's no number left. hasNext() is false.", note or "Every list was opened once and closed once.", KEY


def build(nested, subtitle, notes=None):
    legend = [(style('window')[1], 'open list'), (ACTIVE, 'happening now'), (style('good')[1], 'handed out'), (style('muted')[1], 'closed')]
    pos, edges, raw = layout(nested)
    tall = max(240, 68 + 58 * max(n.count('.') for n in raw))     # room for every level of the tree
    sc = Scene('#341 Nested List Iterator: a bookmark in every open list', subtitle, side_width=290, height=370 + tall)
    text = {n: str(x) if isinstance(x, int) else '[ ]' for n, x in raw.items()}
    notes, counts, closed, given = notes or {}, {}, set(), set()
    events = trace(nested)
    for i, e in enumerate(events):
        k = e['kind']
        counts[k] = counts.get(k, 0) + 1
        cap, sub, hold = words(e, counts[k], notes.get((k, counts[k]), ''))
        if k == 'pop':
            closed.add(e['node'])
        if k == 'next':
            given.add(e['node'])
        styles = {n: 'muted' for n in closed} | {n: 'good' for n in given} | {n: 'window' for n, _ in e['stack']}
        if k in ('int', 'open'):
            styles[e['node']] = 'active'
        entries = [(f"{show(raw[n])}  place {p}" if p < len(raw[n]) else f"{show(raw[n])}  at the end", None) for n, p in e['stack']]
        sc.frame([GraphView(pos, edges, styles=styles, text=text, height=tall),
                  ChipsView([(str(v), 'good') for v in e['out']], title='Handed out', empty='(nothing yet)')],
                 cap, sub, END if i == len(events) - 1 else hold,
                 side=StackView([(s, st) if st else s for s, st in entries], title='Open lists', note='innermost on top, places count from 0'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nested, want in SAMPLES:
        assert flatten(nested) == collect(StackNotEmpty, nested) == collect(OpensOne, nested) == want
    assert flatten(EMPTY) == [3] and collect(StackNotEmpty, EMPTY) == [3, 'crash']
    assert flatten(DEEP) == [5, 7, 8] and collect(OpensOne, DEEP) != [5, 7, 8]
    return [
        (build(EMPTY, 'Hard example 1: nestedList = [[],3,[[],[]]]. Only one number. Answer: [3].', EMPTY_NOTES),
         "After the 3, there are still three lists, but no number. If hasNext only checks that something is left on the stack, it says true, "
         "and next() crashes. LeetCode's examples have no empty lists, so they don't show it. The answer is 3."),
        (build(DEEP, 'Hard example 2: nestedList = [[[5]],[[[7],8]]]. A list that starts with a list. Answer: [5,7,8].', DEEP_NOTES),
         "Here, a list starts with another list. If hasNext opens only one of them, next() finds a list where it expects a number. "
         "Both of LeetCode's examples pass all the same. The answer is 5, 7, 8."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nestedList = [[1,1],2,[1,1]]')
    finish(sc, 341, "Watch the stack when the first list is finished: the outer list is on top again, and its bookmark already points to the 2.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
