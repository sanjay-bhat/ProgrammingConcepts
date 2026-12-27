#!/usr/bin/env python3
"""#707 Design Linked List: two arrows per node, and a dummy at each end.

The trace comes from running the notebook's Python class with a recorder added; the
algorithm lines are unchanged. Every arrow is drawn from the real `next` and `prev`.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# LeetCode's example: answers 2, 3
CALLS = [('addAtHead', 1), ('addAtTail', 3), ('addAtIndex', 1, 2), ('get', 1), ('deleteAtIndex', 1), ('get', 1)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's example.
# 1) One arrow per node and a pointer to the last node: when the last node is deleted, the
#    pointer stays on it, and the next node hangs on a node that's gone. Answer 4.
HARD_LAST = [('addAtTail', 1), ('addAtTail', 2), ('addAtTail', 3), ('deleteAtIndex', 2), ('addAtTail', 4), ('get', 2)]
# 2) `index >= size` as the check in addAtIndex: adding at the end by index is refused.
#    Answers 10 and 20.
HARD_END = [('addAtIndex', 0, 10), ('addAtIndex', 1, 20), ('addAtIndex', 3, 30), ('get', 0), ('get', 1)]

LAST_NOTES = {
    ('gone', 1): "The tail dummy knows its new neighbour, the 2. A separate pointer to the last node would still show the 3.",
    ('gap', 4): "The neighbour is the 2. With the forgotten pointer, the 4 would hang on the deleted 3, and nobody would find it.",
    ('get', 1): "The first attempt walks off the end of the list here, and crashes.",
}
END_NOTES = {
    ('gap', 1): "The list is empty, and place 0 is its end. A check with index >= size would refuse this call.",
    ('gap', 2): "Place 1 is the end again, right behind the 10. That's a valid place to add.",
    ('ignored', 1): "Place 2 would be the end. Place 3 leaves a gap, and that's what the check is for.",
}


class Model:
    """The slow, certain answer: an ordinary Python list."""
    def __init__(self):
        self.a = []

    def get(self, i):
        return self.a[i] if i < len(self.a) else -1

    def addAtHead(self, v):
        self.a.insert(0, v)

    def addAtTail(self, v):
        self.a.append(v)

    def addAtIndex(self, i, v):
        if i <= len(self.a):
            self.a.insert(i, v)

    def deleteAtIndex(self, i):
        if i < len(self.a):
            self.a.pop(i)


class RefusesTheEnd(Model):
    """First attempt 2: the same check for adding as for reading."""
    def addAtIndex(self, i, v):
        if i < len(self.a):
            self.a.insert(i, v)


class LinkNode:
    def __init__(self, val):
        self.val, self.prev, self.next = val, None, None


class ForgetsLast:
    """First attempt 1: one arrow per node, a head and a pointer to the last node."""
    def __init__(self):
        self.head = self.last = None
        self.size = 0

    def node(self, i):
        n = self.head
        for _ in range(i):
            n = n.next
        return n

    def get(self, i):
        return self.node(i).val if i < self.size else -1

    def addAtHead(self, v):
        n = LinkNode(v)
        n.next, self.head = self.head, n
        self.last = self.last or n
        self.size += 1

    def addAtTail(self, v):
        if not self.head:
            return self.addAtHead(v)
        self.last.next = LinkNode(v)
        self.last = self.last.next
        self.size += 1

    def addAtIndex(self, i, v):
        if i == 0:
            self.addAtHead(v)
        elif i == self.size:
            self.addAtTail(v)
        elif i < self.size:
            n, before = LinkNode(v), self.node(i - 1)
            n.next, before.next = before.next, n
            self.size += 1

    def deleteAtIndex(self, i):
        if i < self.size:
            if i == 0:
                self.head = self.head.next
            else:
                before = self.node(i - 1)
                before.next = before.next.next               # `last` may still show the deleted node
            self.size -= 1


def answers(cls, calls):
    obj, out = cls(), []
    for name, *args in calls:
        try:
            r = getattr(obj, name)(*args)
        except AttributeError:
            return out + ['crash']
        if r is not None:
            out.append(r)
    return out


def trace(calls):
    events, log = [], []

    def rec(kind, lst, **kw):
        nodes, n = [lst.head], lst.head
        while n is not lst.tail:
            assert n.next.prev is n                          # both directions agree
            n = n.next
            nodes.append(n)
        at = {id(n): i for i, n in enumerate(nodes)}
        events.append(dict(kind=kind, vals=[n.val for n in nodes[1:-1]], size=lst.size, log=[tuple(x) for x in log],
                           **{k: at.get(id(v)) if isinstance(v, LinkNode) else v for k, v in kw.items()}))

    # ---- the notebook's class, with rec() calls added ----
    # (try/finally lets rec() run after a `return` line without changing that line)
    class MyLinkedList:
        def __init__(self):
            self.head = LinkNode(0)
            self.tail = LinkNode(0)
            self.head.next = self.tail
            self.tail.prev = self.head
            self.size = 0
            rec('start', self)

        def _find(self, index: int) -> LinkNode:
            if index < self.size - index:
                node = self.head.next
                for i in range(index):
                    node = node.next
                    rec('walk', self, node=node, place=i + 1, side='front')
            else:
                node = self.tail
                for i in range(self.size - index):
                    node = node.prev
                    rec('walk', self, node=node, place=self.size - i - 1, side='end')
            return node

        def get(self, index: int) -> int:
            if index >= self.size:
                try:
                    return -1
                finally:
                    log[-1][1] = '-1'
                    rec('miss', self, index=index)
            try:
                return self._find(index).val
            finally:
                found = Model.get(type('', (), dict(a=events[-1]['vals'])), index)      # display only
                log[-1][1] = str(found)
                rec('get', self, index=index, val=found)

        def addAtHead(self, val: int) -> None:
            self.addAtIndex(0, val)

        def addAtTail(self, val: int) -> None:
            self.addAtIndex(self.size, val)

        def addAtIndex(self, index: int, val: int) -> None:
            if index > self.size:
                rec('ignored', self, index=index, val=val)
                return
            after = self._find(index)
            before = after.prev
            rec('gap', self, index=index, val=val, before=before, after=after)
            node = LinkNode(val)
            node.prev = before
            node.next = after
            before.next = node
            after.prev = node
            self.size += 1
            rec('linked', self, index=index, val=val, node=node)

        def deleteAtIndex(self, index: int) -> None:
            if index >= self.size:
                rec('ignored', self, index=index, val=None)
                return
            node = self._find(index)
            rec('found', self, index=index, val=node.val, node=node)
            before, after = node.prev, node.next             # display only
            node.prev.next = node.next
            node.next.prev = node.prev
            self.size -= 1
            rec('gone', self, index=index, val=node.val, before=before, after=after)

    lst, out = MyLinkedList(), []
    for name, *args in calls:
        log.append([f"{name}({', '.join(map(str, args))})", ''])
        out.append(getattr(lst, name)(*args))
    assert [x for x in out if x is not None] == answers(Model, calls)
    return events


def words(e, count, note):
    k, n = e['kind'], len(e['vals'])
    name = lambda i: 'the head dummy' if i == 0 else 'the tail dummy' if i == n + 1 else f"the {e['vals'][i - 1]}"
    hold = KEY if note or count == 1 else STEP
    call = e['log'][-1][0] if e['log'] else ''
    if k == 'start':
        return ("The list is empty: just the two dummies, side by side.",
                "They hold no value and never leave. So there's always a node on both sides.", KEY)
    if k == 'walk':
        return (f"{call}: walk from the {e['side']}. Now we're at place {e['place']}.", note or ("We always start at whichever end is closer." if count == 1 else ''), STEP if not note else KEY)
    if k == 'gap':
        a, b = name(e['before']), name(e['after'])
        return (f"{call}: the {e['val']} goes between {a} and {b}.",
                note or ("Both of them exist, so there's nothing to check." if count == 1 else "It's the same job as before, only in another place."), hold)
    if k == 'linked':
        return (f"Four arrows: two of the {e['val']}'s own, and one from each neighbour.",
                note or ("The size goes up by one." if count == 1 else ''), hold)
    if k == 'ignored':
        return (f"{call}: the size is {e['size']}, so that place doesn't exist. Do nothing.", note, KEY)
    if k == 'get':
        return f"{call}: place {e['index']} holds the {e['val']}. Return it.", note, KEY if note else STEP
    if k == 'miss':
        return f"{call}: there's no place {e['index']}. Return -1.", note, KEY
    if k == 'found':
        return (f"{call}: that's the {e['val']}. It knows both of its neighbours.",
                note or "With one arrow per node, we'd have needed to stop one node earlier.", hold)
    return (f"{name(e['before'])[0].upper()}{name(e['before'])[1:]} and {name(e['after'])} point at each other. The {e['val']} is out.",
            note or "Two arrows, whether it was the first, the last or one in the middle.", hold)


def build(calls, subtitle, notes=None):
    sc = Scene('#707 Design Linked List: a dummy at each end', subtitle, side_width=310, height=560)
    legend = [(style('muted')[1], 'dummy (H, T)'), (ACTIVE, 'looking here'), (style('good')[1], 'just added'), (ListView.EXTRA, 'prev arrow')]
    notes, counts = notes or {}, {}
    events = trace(calls)
    for i, e in enumerate(events):
        k, n = e['kind'], len(e['vals'])
        counts[k] = counts.get(k, 0) + 1
        cap, sub, hold = words(e, counts[k], notes.get((k, counts[k]), ''))
        styles = {0: 'muted', n + 1: 'muted'}
        if k in ('gap', 'gone'):
            styles[e['before']] = styles[e['after']] = 'active'
        if k in ('walk', 'found'):
            styles[e['node']] = 'active'
        if k == 'linked':
            styles[e['node']] = 'good'
        if k == 'get':
            styles[e['index'] + 1] = 'window'
        rows = [(c, a or '-', 'active' if j == len(e['log']) - 1 else None) for j, (c, a) in enumerate(e['log'])]
        views = [ListView(['H'] + e['vals'] + ['T'], None, styles, null=False, room=10, extra=[(j + 1, j) for j in range(n + 1)]),
                 TextView([f"size: {e['size']}"], size=17)]
        if k == 'gap':
            views.append(ListView([e['val']], [None], {0: 'good'}, null=False, room=6, title='new node '))
        sc.frame(views, cap, sub, END if i == len(events) - 1 else hold,
                 side=MapView(rows, 'Calls', headers=('call', 'returns')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for cls in (Model, RefusesTheEnd, ForgetsLast):
        assert answers(cls, CALLS) == [2, 3]
    assert answers(Model, HARD_LAST) == [4] and answers(ForgetsLast, HARD_LAST) == ['crash']
    assert answers(Model, HARD_END) == [10, 20] and answers(RefusesTheEnd, HARD_END) == [-1, -1]
    return [
        (build(HARD_LAST, 'Hard example 1: delete the last node, then add at the end again. Answer: 4.', LAST_NOTES),
         "With one arrow per node and a pointer to the last one, it's easy to forget that pointer when the last node is deleted. "
         "The new node then hangs on a node that's gone, and get(2) crashes. LeetCode's example never deletes the last node. The answer is 4."),
        (build(HARD_END, 'Hard example 2: add at the end by index, and once too far. Answers: 10 and 20.', END_NOTES),
         "If addAtIndex uses the same check as get, it refuses place 0 of an empty list, and every other end as well. Then both reads give -1. "
         "LeetCode's example only adds in the middle by index. The answers are 10 and 20."),
    ]


def main():
    args = cli()
    sc = build(CALLS, "LeetCode's example: add 1, 3 and 2, read place 1, delete it, read it again")
    finish(sc, 707, "Watch the very first add: the list is empty, and still the new node has a neighbour on both sides.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
