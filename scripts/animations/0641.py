#!/usr/bin/env python3
"""#641 Design Circular Deque: an array bent into a ring that grows and shrinks at both ends.

The trace comes from running the notebook's Python class with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# LeetCode's example
MAIN = (3, [('insertLast', 1), ('insertLast', 2), ('insertFront', 3), ('insertFront', 4), ('getRear',), ('isFull',),
            ('deleteLast',), ('insertFront', 4), ('getFront',)])
WANT = [True, True, True, False, 2, True, True, True, 4]

# Hard examples (interactive page only). Both first attempts pass LeetCode's example.
# 1) Two stacks, one for each end. deleteFront finds its own stack empty and says false. Answers true, 2.
SIDES = (3, [('insertLast', 1), ('insertLast', 2), ('deleteFront',), ('getFront',)])
# 2) deleteFront moves on without % k. The front is in the last slot, so it ends up behind the array.
WRAP = (4, [('insertFront', 8), ('insertLast', 9), ('deleteFront',), ('getFront',), ('getRear',)])

SIDES_NOTES = {
    ('start', 1): "With one stack for each end, both values would lie in the back one, and the front one would stay empty.",
    ('front out', 1): "It came in at the back, and it leaves at the front. With two stacks, it would lie under the 2, in the back one.",
    ('front', 1): "It's the only value left, so it's the back as well.",
}
WRAP_NOTES = {
    ('front free', 1): "0 minus 1 is -1. Plus 4, modulo 4, it's 3, the last slot.",
    ('front out', 1): "3 plus 1 is 4, and 4 modulo 4 is 0. Without the modulo, the front would be 4, and there's no slot 4.",
    ('front', 1): "The first attempt looks into slot 4 here, and crashes.",
}


class Plain:
    """The slow, certain answer: a list."""
    def __init__(self, k):
        self.k, self.a = k, []

    def insertFront(self, value):
        if len(self.a) == self.k:
            return False
        self.a.insert(0, value)
        return True

    def insertLast(self, value):
        if len(self.a) == self.k:
            return False
        self.a.append(value)
        return True

    def deleteFront(self):
        return bool(self.a) and self.a.pop(0) is not None

    def deleteLast(self):
        return bool(self.a) and self.a.pop() is not None

    def getFront(self):
        return self.a[0] if self.a else -1

    def getRear(self):
        return self.a[-1] if self.a else -1

    def isEmpty(self):
        return not self.a

    def isFull(self):
        return len(self.a) == self.k


class TwoStacks:
    """First attempt 1: a stack for each end, and each end only looks at its own stack when it deletes."""
    def __init__(self, k):
        self.k, self.f, self.b = k, [], []

    def isEmpty(self):
        return not self.f and not self.b

    def isFull(self):
        return len(self.f) + len(self.b) == self.k

    def insertFront(self, value):
        if self.isFull():
            return False
        self.f.append(value)
        return True

    def insertLast(self, value):
        if self.isFull():
            return False
        self.b.append(value)
        return True

    def deleteFront(self):
        return bool(self.f) and self.f.pop() is not None

    def deleteLast(self):
        return bool(self.b) and self.b.pop() is not None

    def getFront(self):
        return self.f[-1] if self.f else self.b[0] if self.b else -1

    def getRear(self):
        return self.b[-1] if self.b else self.f[0] if self.f else -1


class NoWrap:
    """First attempt 2: a correct ring, but deleteFront just adds 1."""
    def __init__(self, k):
        self.slots, self.front, self.count = [0] * k, 0, 0

    def insertFront(self, value):
        if self.isFull():
            return False
        self.front = (self.front - 1 + len(self.slots)) % len(self.slots)
        self.slots[self.front] = value
        self.count += 1
        return True

    def insertLast(self, value):
        if self.isFull():
            return False
        self.slots[(self.front + self.count) % len(self.slots)] = value
        self.count += 1
        return True

    def deleteFront(self):
        if self.isEmpty():
            return False
        self.front += 1
        self.count -= 1
        return True

    def deleteLast(self):
        if self.isEmpty():
            return False
        self.count -= 1
        return True

    def getFront(self):
        return -1 if self.isEmpty() else self.slots[self.front]

    def getRear(self):
        return -1 if self.isEmpty() else self.slots[(self.front + self.count - 1) % len(self.slots)]

    def isEmpty(self):
        return self.count == 0

    def isFull(self):
        return self.count == len(self.slots)


def answers(cls, example):
    k, calls = example
    q, out = cls(k), []
    for name, *args in calls:
        try:
            out.append(getattr(q, name)(*args))
        except IndexError:
            return out + ['crash']
    return out


def trace(k, calls):
    events, log = [], []
    written = set()                                              # display only: slots that have ever been used

    def rec(kind, q, **kw):
        events.append(dict(kind=kind, slots=[v if i in written else '' for i, v in enumerate(q.slots)], front=q.front, count=q.count,
                           log=[tuple(x) for x in log], **kw))

    def say(value):                                              # display only: what the call returns
        log[-1][1] = str(value).lower()

    # ---- the notebook's class, with rec() calls added ----
    # (try/finally lets rec() run after a `return` line without changing that line)
    class MyCircularDeque:
        def __init__(self, k: int):
            self.slots = [0] * k
            self.front = 0
            self.count = 0
            rec('start', self)

        def insertFront(self, value: int) -> bool:
            if self.isFull():
                say(False)
                rec('refuse', self)
                return False
            old = self.front                                     # display only
            self.front = (self.front - 1 + len(self.slots)) % len(self.slots)
            rec('front free', self, val=value, slot=self.front, old=old, pending=True)
            self.slots[self.front] = value
            written.add(self.front)
            self.count += 1
            say(True)
            rec('put', self, val=value, slot=self.front)
            return True

        def insertLast(self, value: int) -> bool:
            if self.isFull():
                say(False)
                rec('refuse', self)
                return False
            free = (self.front + self.count) % len(self.slots)
            rec('last free', self, val=value, slot=free)
            self.slots[free] = value
            written.add(free)
            self.count += 1
            say(True)
            rec('put', self, val=value, slot=free)
            return True

        def deleteFront(self) -> bool:
            if self.isEmpty():
                say(False)
                rec('refuse', self)
                return False
            old = self.front                                     # display only
            self.front = (self.front + 1) % len(self.slots)
            self.count -= 1
            say(True)
            rec('front out', self, val=self.slots[old], slot=old)
            return True

        def deleteLast(self) -> bool:
            if self.isEmpty():
                say(False)
                rec('refuse', self)
                return False
            old = (self.front + self.count - 1) % len(self.slots)  # display only
            self.count -= 1
            say(True)
            rec('last out', self, val=self.slots[old], slot=old)
            return True

        def getFront(self) -> int:
            if self.isEmpty():
                say(-1)
                rec('none', self)
                return -1
            say(self.slots[self.front])
            try:
                return self.slots[self.front]
            finally:
                rec('front', self, val=self.slots[self.front], slot=self.front)

        def getRear(self) -> int:
            if self.isEmpty():
                say(-1)
                rec('none', self)
                return -1
            at = (self.front + self.count - 1) % len(self.slots)  # display only
            say(self.slots[at])
            try:
                return self.slots[(self.front + self.count - 1) % len(self.slots)]
            finally:
                rec('rear', self, val=self.slots[at], slot=at)

        def isEmpty(self) -> bool:
            try:
                return self.count == 0
            finally:
                if log[-1][0].startswith('isEmpty'):
                    say(self.count == 0)
                    rec('ask', self, val=self.count == 0)

        def isFull(self) -> bool:
            try:
                return self.count == len(self.slots)
            finally:
                if log[-1][0].startswith('isFull'):
                    say(self.count == len(self.slots))
                    rec('ask', self, val=self.count == len(self.slots))

    q, out = MyCircularDeque(k), []
    for name, *args in calls:
        log.append([f"{name}({', '.join(map(str, args))})", '...'])
        out.append(getattr(q, name)(*args))
    assert out == answers(Plain, (k, calls))
    return events


def words(e, k, count, note):
    kind, call = e['kind'], e['log'][-1][0] if e['log'] else ''
    hold = KEY if note or count == 1 else STEP
    if kind == 'start':
        return (f"The array has {k} slots, drawn as a ring. After slot {k - 1} comes slot 0, and before slot 0 comes slot {k - 1}.",
                note or "We only store which slot is the front, and how many values there are.", KEY)
    if kind == 'last free':
        return (f"{call}: the free slot is front plus count, {e['front']} plus {e['count']}, modulo {k}. That's slot {e['slot']}.", note, hold)
    if kind == 'front free':
        return (f"{call}: the front takes one step back, from slot {e['old']} to slot {e['slot']}.",
                note or ("In the ring, that's the slot before slot 0." if e['old'] == 0 else f"Slot {e['slot']} is free. An old value there doesn't matter."), KEY)
    if kind == 'put':
        return f"Put the {e['val']} into slot {e['slot']}. The count is {e['count']}.", note, KEY if note else STEP
    if kind == 'refuse':
        why = "all the slots are taken" if e['count'] else "there's nothing to delete"
        return f"{call}: {why}, so return false.", note or "Nothing changes.", KEY
    if kind == 'front out':
        return f"{call}: the {e['val']} leaves, and the front goes on to slot {e['front']}.", note, hold
    if kind == 'last out':
        return (f"{call}: the count goes down to {e['count']}, and the {e['val']} isn't part of the deque any more.",
                note or "It's still in its slot, but that slot is free now.", hold)
    if kind == 'front':
        return f"{call} looks into slot {e['slot']}, the front. It returns the {e['val']}.", note, KEY if note else STEP
    if kind == 'rear':
        return f"{call} looks at front plus count minus 1, modulo {k}. That's slot {e['slot']}, with the {e['val']}.", note, KEY if note else STEP
    if kind == 'none':
        return f"{call}: the count is 0, so the deque is empty. Return -1.", note, KEY
    return (f"{call}: the count is {e['count']}, and there are {k} slots. Return {str(e['val']).lower()}.",
            note or "One comparison, without looking at a single slot.", STEP)


def build(example, subtitle, notes=None):
    k, calls = example
    sc = Scene('#641 Design Circular Deque: a ring that grows at both ends', subtitle, side_width=300, height=640)
    legend = [(style('gold')[1], 'front'), (style('good')[1], 'behind it'), (ACTIVE, 'happening now'), (style('muted')[1], 'free')]
    ring = {str(i): (0.5 + 0.27 * math.cos(2 * math.pi * i / k - math.pi / 2), 0.5 + 0.46 * math.sin(2 * math.pi * i / k - math.pi / 2)) for i in range(k)}
    edges = [(str(i), str((i + 1) % k)) for i in range(k)]
    notes, counts = notes or {}, {}
    events = trace(k, calls)
    for i, e in enumerate(events):
        kind = e['kind']
        counts[kind] = counts.get(kind, 0) + 1
        cap, sub, hold = words(e, k, counts[kind], notes.get((kind, counts[kind]), ''))
        first = e['front'] + (1 if e.get('pending') else 0)      # the new value isn't in its slot yet
        inside = [(first + j) % k for j in range(e['count'])]
        styles = {str(j): 'muted' for j in range(k)} | {str(j): 'good' for j in inside}
        if inside:
            styles[str(inside[0])] = 'gold'
        if 'slot' in e:
            styles[str(e['slot'])] = 'active'
        rows = [(c, a, 'active' if j == len(e['log']) - 1 else None) for j, (c, a) in enumerate(e['log'])]
        line = [(str(e['slots'][j]), 'gold' if n == 0 else 'good') for n, j in enumerate(inside)]
        sc.frame([GraphView(ring, edges, directed=True, styles=styles, labels={str(j): f'slot {j}' for j in range(k)},
                            text={str(j): str(v) for j, v in enumerate(e['slots'])}, height=215),
                  QueueView(line, title='The deque'), TextView([f"front: {e['front']}    count: {e['count']}"], size=17)],
                 cap, sub, END if i == len(events) - 1 else hold, side=MapView(rows, 'Calls', headers=('call', 'returns')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for cls in (Plain, TwoStacks, NoWrap):
        assert answers(cls, MAIN) == WANT
    assert answers(Plain, SIDES) == [True, True, True, 2] and answers(TwoStacks, SIDES) == [True, True, False, 1]
    assert answers(Plain, WRAP) == [True, True, True, 9, 9] and answers(NoWrap, WRAP) == [True, True, True, 'crash']
    return [
        (build(SIDES, 'Hard example 1: k = 3, insert 1 and 2 at the back, then delete at the front. Answers: true, and the front is 2.', SIDES_NOTES),
         "A stack for each end sounds natural, and it passes LeetCode's example, where every value leaves on the side it came in. "
         "Here, both values come in at the back. The front stack is empty, so deleteFront says false, although there are two values. The right answer is true, and then the front is 2."),
        (build(WRAP, 'Hard example 2: k = 4, one value at each end, then delete at the front. The front and the back are 9.', WRAP_NOTES),
         "After insertFront, the front is in the last slot. If deleteFront just adds 1, it points behind the array, and getFront crashes. "
         "LeetCode's example never calls deleteFront, so it doesn't show this. The answer is 9 for both ends."),
    ]


def main():
    args = cli()
    sc = build(MAIN, "LeetCode's example: k = 3, with insertions at both ends and one deletion at the back.")
    finish(sc, 641, "Watch the 3: it goes in front of slot 0, and in a ring, that's the last slot.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
