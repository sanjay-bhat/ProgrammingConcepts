#!/usr/bin/env python3
"""#284 Peeking Iterator: take the next value out early, and hold it until somebody asks.

The trace comes from running the notebook's Python class with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 2, 3], ['next', 'peek', 'next', 'next', 'hasNext'])          # LeetCode's example
WANT = [1, 2, 2, 3, False]

# Hard examples (interactive page only). Both first attempts pass LeetCode's example.
# 1) hasNext asks the inner iterator, which is one step ahead: it says false while the 7 is
#    still in our hand, and a caller who loops on hasNext never gets it.
LAST = ([5, 7], ['peek', 'hasNext', 'next', 'peek', 'hasNext', 'next', 'hasNext'])
# 2) peek takes a new value every time: the second look shows the 8, and the 6 is gone.
TWICE = ([6, 8], ['peek', 'peek', 'next', 'hasNext', 'peek', 'next'])

LAST_NOTES = {
    ('hasNext', 2): "The iterator inside is empty, and would say false. Whoever passes that on never hands out the 7.",
    ('next', 2): "With the wrong answer before, nobody would have made this call.",
}
TWICE_NOTES = {
    ('peek', 2): "Still the 6. A peek that takes a new value each time would show the 8 now, and the 6 would be gone.",
    ('peek', 3): "The 8 is the last one, and we can look at it as often as we like.",
}


class Iterator:
    """What LeetCode hands over: next() and hasNext(), and nothing else."""
    def __init__(self, nums):
        self.nums, self.i = nums, 0

    def hasNext(self):
        return self.i < len(self.nums)

    def next(self):
        self.i += 1
        return self.nums[self.i - 1]


class ByIndex:
    """The slow, certain answer: keep the array, and count."""
    def __init__(self, inner):
        self.nums, self.i = inner.nums, 0

    def next(self):
        self.i += 1
        return self.nums[self.i - 1]

    def peek(self):
        return self.nums[self.i]

    def hasNext(self):
        return self.i < len(self.nums)


class AsksInside:
    """First attempt 1: fetch on peek, but let the inner iterator answer hasNext."""
    def __init__(self, inner):
        self.inner, self.held = inner, None

    def peek(self):
        if self.held is None:
            self.held = self.inner.next()
        return self.held

    def next(self):
        value, self.held = self.held, None
        return self.inner.next() if value is None else value

    def hasNext(self):
        return self.inner.hasNext()


class FetchesAgain(AsksInside):
    """First attempt 2: every peek takes a new value, without checking if one is held already."""
    def peek(self):
        self.held = self.inner.next()
        return self.held

    def hasNext(self):
        return self.held is not None or self.inner.hasNext()


def answers(cls, example):
    nums, calls = example
    p, out = cls(Iterator(nums)), []
    for c in calls:
        try:
            out.append(getattr(p, c)())
        except IndexError:
            return out + ['crash']
    return out


def trace(nums, calls):
    events, log = [], []

    def rec(kind, p, **kw):
        events.append(dict(kind=kind, taken=p.inner.i, held=p.ahead if p.has_ahead else None,
                           log=[tuple(x) for x in log], **kw))

    # ---- the notebook's class, with rec() calls added ----
    # (try/finally lets rec() run after a `return` line without changing that line)
    class PeekingIterator:
        def __init__(self, iterator):
            self.inner = iterator
            self.ahead = None
            self.has_ahead = False
            rec('start', self)
            self._take()

        def _take(self):
            self.has_ahead = self.inner.hasNext()
            if self.has_ahead:
                self.ahead = self.inner.next()
                rec('take', self)
            else:
                rec('empty', self)

        def peek(self):
            try:
                return self.ahead
            finally:
                log[-1][1] = str(self.ahead)
                rec('peek', self, val=self.ahead)

        def next(self):
            value = self.ahead
            rec('save', self, val=value)
            self._take()
            try:
                return value
            finally:
                log[-1][1] = str(value)
                rec('next', self, val=value)

        def hasNext(self):
            try:
                return self.has_ahead
            finally:
                log[-1][1] = str(self.has_ahead).lower()
                rec('hasNext', self, val=self.has_ahead)

    p = PeekingIterator(Iterator(nums))
    out = []
    for c in calls:
        log.append([c + '()', '...'])
        out.append(getattr(p, c)())
    assert out == answers(ByIndex, (nums, calls))
    return events


def words(e, nums, count, note):
    k, held = e['kind'], e['held']
    inside = len(nums) - e['taken']
    hold = KEY if note or count == 1 else STEP
    if k == 'start':
        return ("We only get an iterator. It can hand out the next value, but it can't show it.",
                "And once a value is out, we can't put it back.", KEY)
    if k == 'take':
        if count == 1:
            return (f"So take the {held} out right away, and hold it. That's our ahead.",
                    "Nobody has asked for it yet. We're one step ahead from now on.", KEY)
        return (f"Take the {held} out of the iterator, and hold it.",
                "Our hand is full again, before anybody asks." if count == 2 else '', STEP)
    if k == 'empty':
        return "Nothing is left inside, so our hand stays empty. has_ahead is false.", note, STEP
    if k == 'save':
        return (f"Someone calls next(). Save the {e['val']}, because the next step overwrites it.",
                note or ("It's the value we've been holding all along." if count == 1 else ''), hold)
    if k == 'next':
        return f"Return the {e['val']} that we saved.", note, KEY if note else STEP
    if k == 'peek':
        return (f"Someone calls peek(). Show the {e['val']}, and keep it.",
                note or "The iterator inside isn't touched at all.", hold)
    if e['val']:
        why = f"We're holding the {held}, so there's one left."
        return f"hasNext() is true. {why}", note or ("There's nothing left inside, but that isn't the question." if not inside else ''), hold
    return "hasNext() is false. Our hand is empty.", note or "Then the iterator inside is empty, too.", KEY


def build(example, subtitle, notes=None):
    nums, calls = example
    sc = Scene('#284 Peeking Iterator: hold the next value', subtitle, side_width=300, height=560)
    legend = [(style('good')[1], 'in our hand'), (style('window')[1], 'still inside the iterator'), (style('muted')[1], 'already returned')]
    notes, counts = notes or {}, {}
    events = trace(nums, calls)
    for i, e in enumerate(events):
        k = e['kind']
        counts[k] = counts.get(k, 0) + 1
        cap, sub, hold = words(e, nums, counts[k], notes.get((k, counts[k]), ''))
        styles = {j: 'window' if j >= e['taken'] else 'muted' for j in range(len(nums))}
        if e['held'] is not None:
            styles[e['taken'] - 1] = 'good'
        hand = 'empty' if e['held'] is None else e['held']
        rows = [(c, a, 'active' if j == len(e['log']) - 1 else None) for j, (c, a) in enumerate(e['log'])]
        sc.frame([ArrayView(nums, styles, {'ahead': e['taken'] - 1} if e['held'] is not None else {}, title='nums', indices=False),
                  TextView([f'ahead:      {hand}', f"has_ahead:  {str(e['held'] is not None).lower()}"], title='What we store', size=17)],
                 cap, sub, END if i == len(events) - 1 else hold, side=MapView(rows, 'Calls', headers=('call', 'returns')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for cls in (ByIndex, AsksInside, FetchesAgain):
        assert answers(cls, MAIN) == WANT
    assert answers(ByIndex, LAST) == [5, True, 5, 7, True, 7, False] and answers(AsksInside, LAST)[4] is False
    assert answers(ByIndex, TWICE) == [6, 6, 6, True, 8, 8]
    assert answers(FetchesAgain, TWICE) == [6, 8, 8, False, 'crash']
    return [
        (build(LAST, 'nums = [5,7]. After the second peek, hasNext has to say true.', LAST_NOTES),
         "Let the iterator inside answer hasNext, and LeetCode's example passes. Here, that iterator is empty while we still hold the 7. "
         "It says false, and the 7 is never handed out. The right answer is true."),
        (build(TWICE, 'nums = [6,8]. Two peeks in a row have to show the same value.', TWICE_NOTES),
         "LeetCode's example never peeks twice in a row. If every peek takes a new value, the second one shows the 8, and the 6 is lost. "
         "The right answers are 6 and 6."),
    ]


def main():
    args = cli()
    sc = build(MAIN, "LeetCode's example: nums = [1,2,3], then next, peek, next, next, hasNext")
    finish(sc, 284, "Watch the 1 leave the iterator before anybody asks for it. That's what makes peeking possible later on.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
