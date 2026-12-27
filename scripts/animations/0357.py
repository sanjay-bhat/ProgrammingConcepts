#!/usr/bin/env python3
"""#357 Count Numbers with Unique Digits: fill the places, and multiply the choices.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The numbers in the pictures are really checked, one by one,
and they have to agree with what the solution multiplied.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 2                                                         # LeetCode example 1, answer 91
SAMPLES = [(2, 91), (0, 1)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's examples.
# Notes are keyed by (kind of step, length), or by the kind alone, and hold the frame.
# 1) Taking out only the numbers that repeat one single digit: 11, 22, ..., 111, 222, ...
HARD_ONE = 3
NOTES_ONE = {
    ('add', 2): "Up to here, only the nine doubles are missing. It looks as if it could go on like that.",
    ('next', 2): "If only 222 were wrong, there'd be 10 choices nearly every time. But two digits are used up, not one.",
    ('add', 3): "252 of the 900 numbers with three digits are out. Only nine of them are like 111.",
    'done': "If you only take out 11, 22, 111, 222 and so on, you get 982.",
}
# 2) Comparing each digit only with the one before it.
HARD_NEXT = 4
NOTES_NEXT = {
    ('next', 1): "The second digit has only one digit before it. So a look at the neighbour is enough, but only here.",
    ('next', 2): "The third digit has to be different from both digits before it, and not only from its neighbour. So 101 is out.",
    ('next', 3): "Every place loses one more choice than the one before it: 9, 9, 8, 7.",
    ('add', 4): "Only about half of the 9000 numbers with four digits are left.",
    'done': "If you only compare neighbours, there are 9 choices for each place. Then you'd get 7381.",
}


def by_checking(n):
    """The slow, certain answer: look at every number."""
    return sum(len(set(str(x))) == len(str(x)) for x in range(10 ** n))


def only_repeats(n):
    """First attempt 1: take out only the numbers made of one single digit."""
    return sum(len(str(x)) == 1 or len(set(str(x))) > 1 for x in range(10 ** n))


def only_neighbours(n):
    """First attempt 2: a digit only has to be different from the one before it."""
    return sum(all(a != b for a, b in zip(str(x), str(x)[1:])) for x in range(10 ** n))


def trace(n):
    events = []
    st = dict(total=None, sizes=[(1, 'the number 0')], places=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, total=st['total'], sizes=list(st['sizes']), places=list(st['places']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def countNumbersWithUniqueDigits(self, n: int) -> int:
            rec('start')
            total = 1
            st['total'] = total                                  # display only
            rec('zero')
            ways = 9
            free = 9
            st['places'].append(9)                               # display only
            rec('first')

            for length in range(1, n + 1):
                total += ways
                st['total'] = total                              # display only
                st['sizes'].append((ways, f'{length} digit' + 's' * (length > 1)))               # display only
                assert ways == sum(len(set(str(x))) == length for x in range(10 ** (length - 1), 10 ** length))
                rec('add', length=length, ways=ways)
                if length == 2 and n == 2:                       # display only
                    for d in range(1, 10):                       # display only
                        rec('row', d=d)
                before = ways                                    # display only
                ways *= free
                if length < n:                                   # display only
                    st['places'].append(free)                    # display only
                    rec('next', length=length, before=before, ways=ways, free=free)
                free -= 1
            try:                                                 # so the last step is tied to the return line
                return total
            finally:
                rec('done')

    assert Solution().countNumbersWithUniqueDigits(n) == by_checking(n)
    return events


PICK = '4071'                                                    # the digits put into the places, as an example


def words(e, n, notes):
    kind, L = e['kind'], e.get('length')
    note = notes.get((kind, L)) or notes.get(kind, '')
    if kind == 'start':
        return (f"Look at all numbers from 0 to {10 ** n - 1}. How many of them have no digit twice?",
                note or "Checking each one would work. But we only need to know how many there are, so we count the choices.", KEY)
    if kind == 'zero':
        return ("The number 0 has only one digit. It's fine, so the total starts at 1.", note, STEP + .4)
    if kind == 'first':
        return ("Now a number with one digit or more. For its first place, there are 9 choices: 1 to 9.",
                note or "0 can't be the first digit. Otherwise, the number would be shorter.", KEY)
    if kind == 'add':
        if L == 1:
            return (f"With one digit, that's all: 9 numbers. The total is {e['total']}.", note, STEP + .4)
        return (f"So {e['ways']} numbers with {L} digits have no digit twice. Add them: the total is {e['total']}.", note, KEY if note else STEP + 1)
    if kind == 'next':
        gone = ' and '.join(filter(None, [', '.join(PICK[:L - 1]), PICK[L - 1]]))
        return (f"One more place. Say {gone} {'is' if L == 1 else 'are'} used up. Then {e['free']} of the ten digits are left, and {e['before']} times {e['free']} is {e['ways']}.",
                note or ("There are 9 choices again, because 0 is allowed now." if L == 1 else ""), KEY)
    if kind == 'row':
        d = e['d']
        return (f"Check it: from {d}0 to {d}9, only {d}{d} is out. That's 9 good ones.",
                "Nine rows with nine good numbers each: 81, as we've multiplied." if d == 9 else "", KEY if d in (1, 9) else QUICK * 1.5)
    return (f"All lengths are counted. The answer is {e['total']}.", note or "It took one multiplication for each digit, and we never made a list.", END)


def grid(e):
    """0 to 99 as a square, coloured as far as they're counted."""
    shown = {'start': 0, 'zero': 1, 'first': 1, 'next': 10}.get(e['kind'])
    if e['kind'] == 'add':
        shown = 10
    elif e['kind'] == 'row':
        shown = 10 * e['d'] + 10
    elif shown is None:
        shown = 100
    looks = {}
    for x in range(100):
        good = len(set(str(x))) == len(str(x))
        looks[x // 10, x % 10] = 'plain' if x >= shown else 'good' if good else 'bad'
    rings = [((e['d'], c), ACTIVE) for c in range(10)] if e['kind'] == 'row' else []
    return TableView([[10 * r + c for c in range(10)] for r in range(10)], styles=looks, rings=rings)


def build(n, subtitle, notes=None):
    sc = Scene('#357 Count Numbers with Unique Digits', subtitle, side_width=270)
    for e in trace(n):
        kind, places = e['kind'], e['places']
        cap, sub, hold = words(e, n, notes or {})
        rows = [(name, str(k), 'active' if kind == 'add' and i == len(e['sizes']) - 1 else 'good') for i, (k, name) in enumerate(e['sizes'])] if e['total'] else []
        side = MapView(rows, 'How many', headers=('numbers', 'good ones'), empty='(nothing yet)')
        legend = [(style('good')[1], 'no digit twice'), (style('bad')[1], 'a digit twice')]
        if n == 2:
            main = grid(e)
        else:
            k = len(places)
            used = PICK[:max(0, k - 1)] if kind != 'done' else ''
            digits = [(str(d), 'bad' if str(d) in used or (d == 0 and k == 1) else 'good' if k else 'plain') for d in range(10)]
            boxes = [ArrayView([str(p) for p in places] + [''] * (n - k), {i: 'active' if i == k - 1 and kind in ('first', 'next') else 'good' if i < k else 'muted' for i in range(n)},
                               subs={}, title='choices', indices=False)]
            length = k if kind in ('add', 'first', 'next') else 0
            out = [x for x in range(10 ** (length - 1), 10 ** length) if len(set(str(x))) < length] if length > 1 else []
            if kind == 'done':
                main = boxes
            else:
                main = boxes + [ChipsView(digits, 'Digits for this place')]
                if out:
                    main.append(ChipsView([(str(x), 'bad') for x in out[:9]], 'The first ones that are out'))
            legend = [(ACTIVE, 'this place'), (style('good')[1], 'free digit'), (style('bad')[1], 'not possible')]
        sc.frame(main, cap, sub, hold, side=side, legend=legend, counters={'total': e['total']} if e['total'] else None)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for n, want in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert by_checking(n) == only_repeats(n) == only_neighbours(n) == want
    assert by_checking(HARD_ONE) == 739 and only_repeats(HARD_ONE) == 982
    assert by_checking(HARD_NEXT) == 5275 and only_neighbours(HARD_NEXT) == 7381
    return [
        (build(HARD_ONE, 'Hard example: n = 3, so all numbers from 0 to 999. Answer: 739.', NOTES_ONE),
         "LeetCode's explanation for n = 2 lists 11, 22, up to 99. So you might take out only the numbers made of one digit. That passes the examples. "
         "With three digits, you'd get 982, because 100, 121 and 112 would stay in. The right answer is 739."),
        (build(HARD_NEXT, 'Hard example: n = 4, so all numbers from 0 to 9999. Answer: 5275.', NOTES_NEXT),
         "Or you compare each digit with the one before it. For two digits, that's the same thing, so the examples pass as well. But 101 has two 1s that "
         "aren't next to each other. With four digits, you'd get 7381. The right answer is 5275."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: n = 2. All numbers from 0 to 99.')
    finish(sc, 357, "Watch the second place. 0 is allowed now, but the first digit is gone, so there are 9 choices again. Then we check it, row by row.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
