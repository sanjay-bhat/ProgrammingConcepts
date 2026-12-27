#!/usr/bin/env python3
"""#622 Design Circular Queue: an array bent into a ring, where the values stay and the front moves on.

The trace comes from running the notebook's Python class with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# LeetCode's example
MAIN = (3, [('enQueue', 1), ('enQueue', 2), ('enQueue', 3), ('enQueue', 4), ('Rear',), ('isFull',), ('deQueue',), ('enQueue', 4), ('Rear',)])
WANT = [True, True, True, False, 3, True, True, True, 4]

# Hard examples (interactive page only). Both first attempts pass LeetCode's example.
# 1) The head moves on without % k. After three removals it points behind the array, and Front crashes.
ROUND = (3, [('enQueue', 1), ('enQueue', 2), ('enQueue', 3), ('deQueue',), ('deQueue',), ('deQueue',), ('enQueue', 4), ('Front',)])
# 2) Front and Rear don't ask if the queue is empty, and return what's still in the slots. Answers -1 and -1.
STALE = (2, [('enQueue', 5), ('enQueue', 6), ('deQueue',), ('deQueue',), ('Front',), ('Rear',)])

ROUND_NOTES = {
    ('take', 3): "2 plus 1 is 3, and 3 modulo 3 is 0. Without the modulo, the head would be 3, and there's no slot 3.",
    ('front', 1): "The first attempt looks into slot 3 here, and crashes.",
}
STALE_NOTES = {
    ('take', 2): "The 5 and the 6 are still in their slots. That's fine, as long as nobody reads them.",
    ('none', 1): "Slot 0 still holds the 5. Without the check, Front would return it, although it left long ago.",
    ('none', 2): "The same for the back. Without the check, we'd get the 6.",
}


class Shifting:
    """The slow, certain answer: a list, and everybody moves up."""
    def __init__(self, k):
        self.k, self.a = k, []

    def enQueue(self, value):
        if len(self.a) == self.k:
            return False
        self.a.append(value)
        return True

    def deQueue(self):
        return bool(self.a) and self.a.pop(0) is not None

    def Front(self):
        return self.a[0] if self.a else -1

    def Rear(self):
        return self.a[-1] if self.a else -1

    def isEmpty(self):
        return not self.a

    def isFull(self):
        return len(self.a) == self.k


class NoWrap:
    """First attempt 1: the free slot wraps round, but the head just counts up."""
    def __init__(self, k):
        self.slots, self.head, self.count = [0] * k, 0, 0

    def enQueue(self, value):
        if self.isFull():
            return False
        self.slots[(self.head + self.count) % len(self.slots)] = value
        self.count += 1
        return True

    def deQueue(self):
        if self.isEmpty():
            return False
        self.head += 1
        self.count -= 1
        return True

    def Front(self):
        return -1 if self.isEmpty() else self.slots[self.head]

    def Rear(self):
        return -1 if self.isEmpty() else self.slots[(self.head + self.count - 1) % len(self.slots)]

    def isEmpty(self):
        return self.count == 0

    def isFull(self):
        return self.count == len(self.slots)


class NoCheck(NoWrap):
    """First attempt 2: a correct ring, but Front and Rear read the slot without asking first."""
    def deQueue(self):
        done = super().deQueue()
        self.head %= len(self.slots)
        return done

    def Front(self):
        return self.slots[self.head]

    def Rear(self):
        return self.slots[(self.head + self.count - 1) % len(self.slots)]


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
        events.append(dict(kind=kind, slots=[v if i in written else '' for i, v in enumerate(q.slots)], head=q.head, count=q.count,
                           log=[tuple(x) for x in log], **kw))

    def say(value):                                              # display only: what the call returns
        log[-1][1] = str(value).lower()

    # ---- the notebook's class, with rec() calls added ----
    # (try/finally lets rec() run after a `return` line without changing that line)
    class MyCircularQueue:
        def __init__(self, k: int):
            self.slots = [0] * k
            self.head = 0
            self.count = 0
            rec('start', self)

        def enQueue(self, value: int) -> bool:
            if self.isFull():
                say(False)
                rec('refuse', self, val=value)
                return False
            free = (self.head + self.count) % len(self.slots)
            rec('free', self, val=value, free=free)
            self.slots[free] = value
            written.add(free)
            self.count += 1
            say(True)
            rec('put', self, val=value, slot=free)
            return True

        def deQueue(self) -> bool:
            if self.isEmpty():
                say(False)
                rec('refuse', self, val=None)
                return False
            old = self.head                                      # display only
            self.head = (self.head + 1) % len(self.slots)
            self.count -= 1
            say(True)
            rec('take', self, val=self.slots[old], old=old)
            return True

        def Front(self) -> int:
            if self.isEmpty():
                say(-1)
                rec('none', self)
                return -1
            say(self.slots[self.head])
            try:
                return self.slots[self.head]
            finally:
                rec('front', self, val=self.slots[self.head], slot=self.head)

        def Rear(self) -> int:
            if self.isEmpty():
                say(-1)
                rec('none', self)
                return -1
            at = (self.head + self.count - 1) % len(self.slots)  # display only
            say(self.slots[at])
            try:
                return self.slots[(self.head + self.count - 1) % len(self.slots)]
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

    q, out = MyCircularQueue(k), []
    for name, *args in calls:
        log.append([f"{name}({', '.join(map(str, args))})", '...'])
        out.append(getattr(q, name)(*args))
    assert out == answers(Shifting, (k, calls))
    return events


def words(e, k, count, note):
    kind, call = e['kind'], e['log'][-1][0] if e['log'] else ''
    hold = KEY if note or count == 1 else STEP
    if kind == 'start':
        return (f"The array has {k} slots. We draw it as a ring, so slot 0 comes right after slot {k - 1}.",
                "We only store which slot is the front, and how many values there are.", KEY)
    if kind == 'free':
        total = e['head'] + e['count']
        wraps = total >= k
        return (f"{call}: the free slot is head plus count, {e['head']} plus {e['count']}, modulo {k}. That's slot {e['free']}.",
                note or ("Behind the last slot, we go on at slot 0." if wraps else ''), KEY if wraps or count == 1 else STEP)
    if kind == 'put':
        return f"Put the {e['val']} into slot {e['slot']}. The count is {e['count']}.", note, KEY if note else STEP
    if kind == 'refuse':
        why = "all the slots are taken" if e['count'] else "there's nothing to remove"
        return f"{call}: {why}, so return false.", note or "Nothing changes.", KEY
    if kind == 'take':
        return (f"{call}: the {e['val']} leaves. Nobody moves up, but the head goes on to slot {e['head']}.",
                note or (f"Slot {e['old']} is free now. The old {e['val']} can stay there until it's overwritten." if count == 1 else ''), hold)
    if kind == 'front':
        return f"{call} looks into slot {e['slot']}, the head. It returns the {e['val']}.", note, KEY if note else STEP
    if kind == 'rear':
        return (f"{call} looks at head plus count minus 1. That's slot {e['slot']}, with the {e['val']}.", note, KEY if note else STEP)
    if kind == 'none':
        return f"{call}: the count is 0, so the queue is empty. Return -1.", note, KEY
    return (f"{call}: the count is {e['count']}, and there are {k} slots. Return {str(e['val']).lower()}.",
            note or "One comparison, without looking at a single slot.", STEP)


def build(example, subtitle, notes=None):
    k, calls = example
    sc = Scene('#622 Design Circular Queue: the front moves, the values stay', subtitle, side_width=300, height=640)
    legend = [(style('gold')[1], 'front'), (style('good')[1], 'waiting behind it'), (ACTIVE, 'happening now'), (style('muted')[1], 'free')]
    ring = {str(i): (0.5 + 0.27 * math.cos(2 * math.pi * i / k - math.pi / 2), 0.5 + 0.46 * math.sin(2 * math.pi * i / k - math.pi / 2)) for i in range(k)}
    if k == 2:
        ring = {'0': (0.28, 0.5), '1': (0.72, 0.5)}
    edges = [(str(i), str((i + 1) % k)) for i in range(k)]
    notes, counts = notes or {}, {}
    events = trace(k, calls)
    for i, e in enumerate(events):
        kind = e['kind']
        counts[kind] = counts.get(kind, 0) + 1
        cap, sub, hold = words(e, k, counts[kind], notes.get((kind, counts[kind]), ''))
        waiting = [(e['head'] + j) % k for j in range(e['count'])]
        styles = {str(j): 'muted' for j in range(k)} | {str(j): 'good' for j in waiting}
        if waiting:
            styles[str(waiting[0])] = 'gold'
        now = e.get('free', e.get('slot', e.get('old')))
        if now is not None:
            styles[str(now)] = 'active'
        labels = {str(j): f'slot {j}' for j in range(k)}
        rows = [(c, a, 'active' if j == len(e['log']) - 1 else None) for j, (c, a) in enumerate(e['log'])]
        queue = [(str(e['slots'][j]), 'gold' if n == 0 else 'good') for n, j in enumerate(waiting)]
        sc.frame([GraphView(ring, edges, directed=True, split=k == 2, styles=styles, labels=labels, text={str(j): str(v) for j, v in enumerate(e['slots'])}, height=215),
                  QueueView(queue, title='The queue'), TextView([f"head: {e['head']}    count: {e['count']}"], size=17)],
                 cap, sub, END if i == len(events) - 1 else hold, side=MapView(rows, 'Calls', headers=('call', 'returns')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for cls in (Shifting, NoWrap, NoCheck):
        assert answers(cls, MAIN) == WANT
    assert answers(Shifting, ROUND)[-1] == 4 and answers(NoWrap, ROUND)[-1] == 'crash'
    assert answers(Shifting, STALE)[-2:] == [-1, -1] and answers(NoCheck, STALE)[-2:] == [5, 6]
    return [
        (build(ROUND, 'Hard example 1: k = 3, fill it, empty it, add a 4, and ask for the front. Answer: 4.', ROUND_NOTES),
         "LeetCode's example removes only one value, so the head never gets to the end of the array. Here, it goes round once. "
         "If you write head += 1 without the modulo, Front looks into slot 3, and crashes. The answer is 4."),
        (build(STALE, 'Hard example 2: k = 2, add 5 and 6, remove both, then ask for Front and Rear. Answers: -1 and -1.', STALE_NOTES),
         "The values stay in their slots after they've left. If Front and Rear don't ask whether the queue is empty, they return 5 and 6. "
         "LeetCode's example never empties the queue. The answers are -1 and -1."),
    ]


def main():
    args = cli()
    sc = build(MAIN, "LeetCode's example: k = 3. Add 1, 2, 3 and 4, remove one, and add the 4 again.")
    finish(sc, 622, "Watch the second try with the 4: it goes into slot 0, right behind the 3, because the array is a ring.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
