#!/usr/bin/env python3
"""#483 Smallest Good Base: fix the number of ones, and search for the base by halving.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. For the 18-digit example, `shorten` leaves out most of the
3,400 guesses and says so in the caption.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('13', '3')
SAMPLES = [('13', '3'), ('4681', '8'), ('1000000000000000000', '999999999999999999')]

# Notes are keyed by (number of ones, base) for a guess, (number of ones, 'begin' or 'none'), or 'found'.
NOTES_MAIN = {
    (4, 'begin'): "13 has four digits in base 2, and a larger base never needs more. So there can't be more than four ones.",
    (4, 7): "Every larger base gives even more. So the bases from 7 up are out.",
    (3, 'begin'): "One place less, so there's room for a larger base. The range starts afresh.",
    (3, 2): "Now it's too small, so the base has to be larger than 2.",
}
# Hard examples (interactive page only).
HARD_ORDER = ('31', '2')                              # 1) beginning with few ones
NOTES_ORDER = {
    (5, 'begin'): "It's tempting to begin with three ones. But we want a small base, and that needs many ones.",
    'found': "31 is also 111 in base 5. Beginning with three ones, you'd stop there and return 5.",
}
HARD_ROUND = ('999999999000000003', '999999999000000002')   # 2) calculating with decimal numbers
NOTES_ROUND = {
    (3, 'begin'): "The first guess is about half of n, and each guess halves what's left.",
    (3, 999999999): "It's only 2 below n. As decimal numbers, both are rounded to 999999999000000000, so they'd look equal.",
    'last': "With decimal numbers, you'd have returned 999999999. In that base, n is 113, so it's wrong.",
}


def from_definition(n):
    """Try every number of ones with an exact whole-number root. No binary search over bases."""
    n, best = int(n), int(n) - 1
    for ones in range(3, n.bit_length() + 1):
        b = 1
        for bit in reversed(range(n.bit_length() // (ones - 1) + 1)):
            if (b + 2 ** bit) ** (ones - 1) <= n:
                b += 2 ** bit
        if b > 1 and sum(b ** i for i in range(ones)) == n:
            best = min(best, b)
    return str(best)


def few_ones_first(n):
    """The first attempt that begins with three ones."""
    n = int(n)
    for ones in range(3, n.bit_length() + 1):
        for b in range(2, n):
            v = sum(b ** i for i in range(ones))
            if v == n:
                return str(b)
            if v > n:
                break
    return str(n - 1)


def with_decimals(n):
    """The same search, but the value is a decimal number."""
    num = int(n)
    for ones in range(num.bit_length(), 2, -1):
        lo, hi = 2, num - 1
        while lo <= hi:
            middle = (lo + hi) // 2
            try:
                value = (float(middle) ** ones - 1) / (middle - 1)
            except OverflowError:
                value = float('inf')
            if value == float(num):
                return str(middle)
            if value < num:
                lo = middle + 1
            else:
                hi = middle - 1
    return str(num - 1)


def trace(n):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def smallestGoodBase(self, n: str) -> str:
            num = int(n)
            most_ones = num.bit_length()
            for ones in range(most_ones, 2, -1):
                lo, hi = 2, num - 1
                rec('begin', ones=ones, lo=lo, hi=hi, base=None)
                while lo <= hi:
                    middle = (lo + hi) // 2
                    value = self.value_of(ones, middle, num)
                    was = (lo, hi)  # display only
                    if value == num:
                        rec('found', ones=ones, lo=lo, hi=hi, base=middle)
                        return str(middle)
                    if value < num:
                        lo = middle + 1
                        rec('small', ones=ones, lo=was[0], hi=was[1], base=middle)
                    else:
                        hi = middle - 1
                        rec('large', ones=ones, lo=was[0], hi=was[1], base=middle)
            rec('last', ones=2, lo=num - 1, hi=num - 1, base=num - 1)
            return str(num - 1)

        def value_of(self, ones: int, base: int, limit: int) -> int:
            value = 1
            for _ in range(ones - 1):
                if value > (limit - 1) // base:
                    return limit + 1
                value = value * base + 1
            return value

    answer = Solution().smallestGoodBase(n)
    assert answer == from_definition(n)
    return events, answer


def shorten(events):
    """For a huge n: one step for all lengths above three, then the first and the last guesses for three ones."""
    if len(events) < 100:
        return events
    long = [e for e in events if e['ones'] > 3]
    three = [e for e in events if e['ones'] == 3]
    lengths = len({e['ones'] for e in long})
    assert not any(e['kind'] == 'found' for e in events)
    skipped = dict(long[-1], kind='skip', lengths=lengths, most=long[0]['ones'], guesses=sum(e['base'] is not None for e in long))
    keep = 6
    jump = dict(three[-keep - 1], kind='jump', guesses=len(three) - keep - 2, lo=three[-keep]['lo'], hi=three[-keep]['hi'])
    return [long[0], skipped, three[0], three[1], jump] + three[-keep:] + events[-1:]


COUNT = {3: 'three', 4: 'four', 5: 'five'}


def words(e, n, answer, notes):
    k, ones, base = e['kind'], e['ones'], e['base']
    many = f"{COUNT.get(ones, ones)} ones"
    if k == 'begin':
        note = notes.get((ones, 'begin'), '')
        return f"We try {many}. The base can be anything from {e['lo']} to {e['hi']}.", note, KEY if note else STEP
    if k == 'skip':
        return f"We search for {e['most']} ones, then {e['most'] - 1}, and so on down to {ones}. None of them fits.", \
            f"That's the same search {e['lengths']} times, with {e['guesses']:,} guesses in all.", KEY
    if k == 'jump':
        return f"After {e['guesses']} more guesses, only {e['hi'] - e['lo'] + 1} bases are left.", \
            "Each guess halved the range. The bases are close to a billion now, because a billion squared is a bit more than n.", KEY
    if k in ('small', 'large'):
        note = notes.get((ones, base), '')
        up = 'larger' if k == 'small' else 'smaller'
        left = e['hi'] - base if k == 'small' else base - e['lo']
        end = f"the base has to be {up}." if left else f"there's no base for {many}."
        return f"In base {base}, {many} are too {k}. So {end}", note, KEY if note else STEP
    if k == 'found':
        return f"In base {base}, {many} are exactly {n}. We return {base}.", \
            notes.get('found', "More ones didn't fit, so there's no smaller base. That's about log n numbers of ones, with log n guesses each."), END
    return f"No base fits, so two ones are left. {n} is 11 in base {answer}.", notes['last'], END


def build(case, subtitle, notes):
    n, want = case
    sc = Scene('#483 Smallest Good Base: how many ones, and in which base?', subtitle, side_width=350, height=560)
    events, answer = trace(n)
    assert answer == want
    legend = [(ACTIVE, 'this guess'), (style('bad')[1], 'too large'), (style('gold')[1], 'too small'), (style('good')[1], 'equal to n')]
    num, tried, most = int(n), [], events[0]['ones']
    for e in shorten(events):
        k, ones, base = e['kind'], e['ones'], e['base']
        cap, sub, hold = words(e, n, answer, notes)
        if k in ('begin', 'last'):
            tried = []
        if k == 'jump':
            tried = tried + [(f"{e['guesses']} guesses", 'plain')]
        elif base is not None and k != 'skip':
            tried = tried + [(f'{base}', {'small': 'gold', 'large': 'bad'}.get(k, 'good'))]
        worth = None if base is None or k in ('skip', 'jump') else [base ** i for i in reversed(range(ones))]
        look = {i: 'good' if k in ('found', 'last') else 'active' if worth else 'plain' for i in range(ones)}
        shown = min(ones, 14)
        cells = ['1'] * shown if shown == ones else ['1'] * 6 + ['...'] + ['1'] * 7
        subs = {i: str(w) for i, w in enumerate(worth)} if worth and max(worth) < 10 ** 5 else {}
        total = None if worth is None else sum(worth)
        value = '' if total is None else str(total) if total < 10 ** 19 else f'{len(str(total))} digits'
        rows = [('n', n, 'plain'), ('ones', ones, 'plain')]
        if k != 'skip':
            rows += [('from', e['lo'], 'plain'), ('to', e['hi'], 'plain')]
        if worth:
            state = 'good' if total == num else 'bad' if total > num else 'gold'
            rows += [('middle' if k != 'last' else 'base', base, 'active'), ('value', value, state)]
        sc.frame([ArrayView(cells, {i: look[min(i, ones - 1)] for i in range(shown)}, indices=False, subs=subs, cell=62 if ones < 7 else 30,
                            title=None),
                  ChipsView(tried, title=f'Bases tried with {ones} ones', empty='(none yet)' if k != 'skip' else '(left out here)')],
                 cap, sub, hold, side=MapView(rows, 'The search', headers=('', '')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for n, want in SAMPLES[:2]:
        assert few_ones_first(n) == want                          # both first attempts are right for LeetCode's examples
    for n, want in SAMPLES:
        assert with_decimals(n) == want
    assert few_ones_first(HARD_ORDER[0]) == '5'
    assert with_decimals(HARD_ROUND[0]) == '999999999' and float(999999999000000001) == float(HARD_ROUND[0]) == 999999999000000000
    b = 999999999
    assert b * b + b + 3 == int(HARD_ROUND[0])
    return [
        (build(HARD_ORDER, 'Hard example: n = 31. Two different bases give nothing but ones.', NOTES_ORDER),
         "31 is 11111 in base 2 and 111 in base 5. More ones always mean a smaller base, so the search has to begin with the most ones. "
         "Beginning with three gives 5, and that isn't the smallest."),
        (build(HARD_ROUND, 'Hard example: n = 999999999000000003, only 2 more than a good number', NOTES_ROUND),
         "111 in base 999999999 is 999999999000000001, just 2 below n. A decimal number keeps about 16 digits, so both look the same, and "
         "you'd return 999999999. With whole numbers, the search sees that they're different."),
    ]


def main():
    args = cli()
    for n, want in SAMPLES:
        assert trace(n)[1] == want
    sc = build(MAIN, 'n = 13. In which base is it written with nothing but ones?', NOTES_MAIN)
    finish(sc, 483, "First the number of ones is fixed, starting with the most. Then the base is found by halving the range: too large, go lower; too small, go higher.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
