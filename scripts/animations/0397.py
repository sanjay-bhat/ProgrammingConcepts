#!/usr/bin/env python3
"""#397 Integer Replacement: from an odd number, go to the neighbour that can be halved twice.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. Each row of the table is one number on
the way, written in bits.
"""
import os
import sys
from functools import lru_cache
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 7                                              # LeetCode example 2: 4
SAMPLES = [(8, 3), (MAIN, 4), (4, 2)]

# Hard examples (interactive page only). The first attempts pass all three of LeetCode's examples.
# Notes are keyed by (number, kind of step); they replace the second caption line and hold the frame.
# 1) Always taking away 1.
HARD_DOWN = 59
NOTES_DOWN = {
    (59, 'look'): "One down would be 58, and half of that is 29, odd again. One up is 60, and that can be halved twice.",
    (15, 'look'): "The next odd number, and the same rule. One down would lead to 14 and 7.",
    (15, 'up'): "It got larger, but now it's halvings all the way down.",
}
# 2) No exception for 3.
HARD_THREE = 25
NOTES_THREE = {
    (25, 'look'): "This time, the lower neighbour is the one that can be halved twice.",
    (3, 'look'): "Without the exception, you'd go 3, 4, 2, 1, and answer 7. With it, it's 3, 2, 1.",
}


def always_down(n):
    """First attempt 1: at an odd number, always take away 1."""
    steps = 0
    while n != 1:
        n = n // 2 if n % 2 == 0 else n - 1
        steps += 1
    return steps


def no_exception(n):
    """First attempt 2: always go to the neighbour that can be divided by 4, from 3 as well."""
    steps = 0
    while n != 1:
        n = n // 2 if n % 2 == 0 else n - 1 if n % 4 == 1 else n + 1
        steps += 1
    return steps


@lru_cache(None)
def by_trying(n):
    """The certain answer for the check: try both ways."""
    if n == 1:
        return 0
    return 1 + (by_trying(n // 2) if n % 2 == 0 else min(by_trying(n - 1), by_trying(n + 1)))


def trace(n):
    events, path = [], [n]

    def rec(kind, n, steps, **kw):
        events.append(dict(kind=kind, n=n, steps=steps, path=list(path), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def integerReplacement(self, n: int) -> int:
            steps = 0
            rec('start', n, 0)
            while n != 1:
                old = n                                                              # display only
                if n % 2 == 0:
                    n //= 2
                    path.append(n)                                                   # display only
                    rec('half', n, steps + 1, old=old)
                elif n == 3 or n % 4 == 1:
                    rec('look', n, steps)
                    n -= 1
                    path.append(n)                                                   # display only
                    rec('down', n, steps + 1, old=old)
                else:
                    rec('look', n, steps)
                    n += 1
                    path.append(n)                                                   # display only
                    rec('up', n, steps + 1, old=old)
                steps += 1
            rec('done', n, steps)
            return steps

    assert Solution().integerReplacement(n) == by_trying(n) == len(path) - 1
    return events


def words(e, notes, seen):
    kind, n = e['kind'], e['n']
    note = notes.get((e.get('old', n), kind))
    hold = KEY if note else STEP
    if kind == 'start':
        return f"We start at {n} and want to get to 1. An even number has to be halved. At an odd one, we choose.", 'Each row shows a number in bits, the digits 0 and 1 that computers use.', KEY
    if kind == 'look':
        if n == 3:
            return "3 is the exception. Going down is shorter here, because 2 is already next to the goal.", note or '', KEY
        up = n % 4 == 3
        return (f"{n} is odd and ends in {'11' if up else '01'}. The neighbour {n + 1 if up else n - 1} can be divided by 4, so we go {'up' if up else 'down'}.",
                note or f"The other one, {n - 1 if up else n + 1}, can be halved only once, and then it's odd again.", KEY)
    if kind == 'half':
        first = 'half' not in seen
        return f"{e['old']} is even, so we halve it: {n}.", note or ('In bits, the 0 at the end goes away.' if first else ''), hold
    if kind in ('down', 'up'):
        return f"{e['old']} {'+' if kind == 'up' else '−'} 1 = {n}.", note or ('It ends in 00 now, so two halvings follow.' if n % 4 == 0 else ''), hold
    return (f"We're at 1. That took {e['steps']} steps.",
            'The number gets about half as large each time, so there are only O(log n) steps. Memory: O(1).', END)


def build(n, subtitle, notes=None):
    events = trace(n)
    path = events[-1]['path']
    width = max(x.bit_length() for x in path)
    sc = Scene('#397 Integer Replacement: look at the last two bits', subtitle, side_width=230)
    seen = set()
    for e in events:
        cap, sub, hold = words(e, notes or {}, seen)
        seen.add(e['kind'])
        rows, styles = [], {}
        now = len(e['path']) - 1
        for r in range(len(path)):
            bits = bin(path[r])[2:].rjust(width) if r <= now else ' ' * width
            rows.append([None if b == ' ' else b for b in bits])
            for c, b in enumerate(bits):
                styles[(r, c)] = 'muted' if b == ' ' else 'window' if r == now else 'plain'
            if r == now and path[r] > 1:
                for c in (width - 2, width - 1):
                    if e['kind'] == 'look' or c == width - 1:
                        styles[(r, c)] = 'gold'
        if e['kind'] == 'done':
            styles[(now, width - 1)] = 'good'
        labels = [str(x) if r <= now else '' for r, x in enumerate(path)]
        table = TableView(rows, labels, [str(1 << i) for i in reversed(range(width))], styles)
        side = MapView([('n', str(e['n'])), ('n % 4', str(e['n'] % 4)), ('steps', str(e['steps']), 'good')],
                       'What we keep', headers=('name', 'value'))
        sc.frame([table], cap, sub, hold, side=side, counters={'steps': e['steps']},
                 legend=[(style('window')[1], 'the number now'), (style('gold')[1], 'the bits that decide')])
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    def last(n):
        return trace(n)[-1]['steps']
    for n, want in SAMPLES:                                 # the first attempts pass all the samples
        assert last(n) == always_down(n) == no_exception(n) == want
    assert last(HARD_DOWN) == 8 and always_down(HARD_DOWN) == 9
    assert last(HARD_THREE) == 6 and no_exception(HARD_THREE) == 7
    return [
        (build(HARD_DOWN, 'Hard example: going up is the shorter way, two times. Answer 8.', NOTES_DOWN),
         "At 59 and again at 15, adding 1 is better. Always take away 1, and you pass all three of LeetCode's examples, but here "
         "you'd need 9 steps. The answer is 8."),
        (build(HARD_THREE, 'Hard example: the way leads to 3, the one exception. Answer 6.', NOTES_THREE),
         "The rule says go to the neighbour that can be divided by 4, but at 3 that's a detour. Forget the exception, and you pass "
         "all three of LeetCode's examples, but here you'd say 7. The answer is 6."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'Each row is one number on the way, in bits. The head of a column is what a 1 there is worth.')
    finish(sc, 397, "Watch the last two bits: 7 ends in 11, so we go up to 8, and then it's halvings all the way down.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
