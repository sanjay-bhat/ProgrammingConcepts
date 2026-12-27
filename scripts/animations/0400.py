#!/usr/bin/env python3
"""#400 Nth Digit: skip whole groups of numbers that are equally long, then divide.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The upper table shows the start of the
current group, and in the end the numbers around the one that we want. Its head
counts the places from the start of the group.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 11                                             # LeetCode example 2: 0
SAMPLES = [(3, 3), (MAIN, 0)]

# Hard examples (interactive page only). The first attempts pass both of LeetCode's examples.
# Notes are keyed by (group, kind of step); they replace the second caption line and hold the frame.
# 1) Taking away the numbers of a group, and not their digits.
HARD_COUNT = 500
NOTES_COUNT = {
    (2, 'check'): "There are only 90 numbers, but each one takes 2 places. So it's 180, and not 90.",
    (2, 'skip'): "If you took away only 90, you'd have 401 left, and end up at the 233 instead of the 203.",
    (3, 'number'): "The rest is easy, because all the numbers in here have 3 digits.",
}
# 2) Skipping a group that's exactly as large as what's left.
HARD_EXACT = 189
NOTES_EXACT = {
    (2, 'next'): "Exactly 180, and that's not larger. If you skip a group of the same size, nothing is left, and there's no place 0 to read.",
    (2, 'digit'): "It's the very last digit of this group. Place 190 is the 1 of the 100.",
}


def count_only(n):
    """First attempt 1: take away how many numbers a group has, and forget their digits."""
    length, count, start = 1, 9, 1
    while n > count:
        n, length, count, start = n - count, length + 1, count * 10, start * 10
    return int(str(start + (n - 1) // length)[(n - 1) % length])


def skip_exact(n):
    """First attempt 2: skip a group that's exactly as large, too."""
    length, count, start = 1, 9, 1
    while n >= length * count:
        n, length, count, start = n - length * count, length + 1, count * 10, start * 10
    try:
        return int(str(start + (n - 1) // length)[(n - 1) % length])
    except IndexError:
        return 'crash'


def by_writing(n):
    """The certain answer for the check: write the whole row down."""
    return int(''.join(map(str, range(1, n + 1)))[n - 1])


def trace(n):
    events = []

    def rec(kind, n, length, count, start, **kw):
        events.append(dict(kind=kind, n=n, length=length, count=count, start=start, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findNthDigit(self, n: int) -> int:
            length, count, start = 1, 9, 1
            rec('start', n, length, count, start)
            while n > length * count:
                rec('check', n, length, count, start)
                n -= length * count
                rec('skip', n, length, count, start)
                length += 1
                count *= 10
                start *= 10
                rec('next', n, length, count, start)
            number = start + (n - 1) // length
            rec('number', n, length, count, start, number=number)
            try:                                                     # so the step can show the digit on its way out
                return int(str(number)[(n - 1) % length])
            finally:
                rec('digit', n, length, count, start, number=number, digit=str(number)[(n - 1) % length])

    assert Solution().findNthDigit(n) == by_writing(n)
    return events


def words(e, n0, notes):
    kind, n, length, places = e['kind'], e['n'], e['length'], e['length'] * e['count']
    note = notes.get((length, kind), '')
    if kind == 'start':
        return (f"We want the digit at place {n0:,}. The numbers with one digit are the first group: 9 numbers, so 9 places.",
                "Above, you see how this group starts. Below, there's a line for each group.", STEP)
    if kind == 'check':
        return f"Is the digit in this group? The group has {places:,} places, and {n:,} is larger. So it isn't.", note, KEY
    if kind == 'skip':
        return f"We skip the whole group: {n + places:,} − {places:,} = {n:,}. So we need place {n:,} after this group.", note, KEY if note or length == 1 else STEP
    if kind == 'next':
        end = f"{n:,} isn't larger than that, so the digit is in here." if n <= places else ''
        return f"The next group: {e['count']:,} numbers with {length} digits, so {places:,} places. {end}".strip(), note or f"It starts with {e['start']:,}, and we count its places from 1 again.", KEY if end else STEP
    q, r = divmod(n - 1, length)
    if kind == 'number':
        return (f"Each number takes {length} places. {n - 1} {'place comes' if n == 2 else 'places come'} before ours: {n - 1} ÷ {length} = {q}, remainder {r}. So it's in {e['start']} + {q} = {e['number']}.",
                note or "We divide n − 1, because the first number is 0 steps away from the start.", KEY)
    order = ['first', 'second', 'third', 'fourth'][r]
    return (f"The remainder is {r}, so it's the {order} digit of {e['number']}. The answer is {e['digit']}.",
            note or 'The groups get ten times larger each time, so there are few of them. O(log n) time and O(1) space.', END)


def build(n0, subtitle, notes=None):
    sc = Scene('#400 Nth Digit: skip whole groups', subtitle, side_width=230)
    events = trace(n0)
    groups = max(3, events[-1]['length'])
    for e in events:
        cap, sub, hold = words(e, n0, notes or {})
        kind, n, length = e['kind'], e['n'], e['length']
        start, end = e['start'], e['start'] + e['count'] - 1
        # the row: the start of the group, or the numbers around the one that we want
        first = max(start, e['number'] - 1) if kind in ('number', 'digit') else start
        places, digits, owner, styles, x = [], [], [], {}, first
        while len(digits) + len(str(x)) <= 9:
            for i, c in enumerate(str(x)):
                place, at = (x - start) * length + i + 1, len(digits)
                places.append(str(place))
                digits.append(c)
                owner.append(x)
                styles[(0, at)] = 'muted' if kind == 'skip' else 'plain'
                styles[(1, at)] = 'muted'
                if kind in ('number', 'digit') and x == e['number']:
                    styles[(0, at)] = 'good' if kind == 'digit' and place == n else 'window'
                    styles[(1, at)] = 'window'
            x += 1
            if x > end:
                break
        row = TableView([digits, owner], ['digit', 'in number'], places, styles, title='Places in this group' if kind in ('number', 'digit') else 'The first places of this group')
        # the table of the groups
        rows, looks = [], {}
        for g in range(1, groups + 1):
            rows.append([10 ** (g - 1), 9 * 10 ** (g - 1), g, 9 * 10 ** (g - 1) * g])
            gone = g < length or g == length and kind == 'skip'
            for c in range(4):
                looks[(g - 1, c)] = 'bad' if gone else 'active' if g == length else 'muted'
        table = TableView(rows, [f'group {g}' for g in range(1, groups + 1)], ['start', 'count', 'length', 'places'], looks, title='The groups')
        side = MapView([('n', f'{n:,}', 'good'), ('length', str(length)), ('count', f"{e['count']:,}"), ('start', f'{start:,}')],
                       'What we keep', headers=('name', 'value'))
        sc.frame([row, table], cap, sub, hold, side=side,
                 counters={'place': f'{n0:,}'},
                 legend=[(ACTIVE, 'the group now'), (REJECT, 'skipped'), (style('window')[1], 'the number'), (style('good')[1], 'the answer')])
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    def last(n):
        return int(trace(n)[-1]['digit'])
    for n, want in SAMPLES:                                 # the first attempts pass both samples
        assert last(n) == count_only(n) == skip_exact(n) == want
    assert last(HARD_COUNT) == 0 and count_only(HARD_COUNT) == 3
    assert last(HARD_EXACT) == 9 and skip_exact(HARD_EXACT) == 'crash'
    return [
        (build(HARD_COUNT, 'Hard example: place 500 is in the third group. Answer 0.', NOTES_COUNT),
         "Two groups have to be skipped. Take away the 90 numbers of the second one instead of their 180 digits, and you pass both of "
         "LeetCode's examples, but here you'd say 3. The answer is 0, from the 203."),
        (build(HARD_EXACT, 'Hard example: the last place of a group. Answer 9.', NOTES_EXACT),
         "What's left is exactly as large as the second group. If you skip it because of that, you pass both of LeetCode's examples, "
         "but here nothing is left, and the code crashes. The answer is 9, the last digit of the 99."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'The numbers 1, 2, 3 and so on, written next to each other. Which digit is at place 11?')
    finish(sc, 400, "Watch n: after the first group is skipped, only 2 places are left, and they belong to the 10.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
