#!/usr/bin/env python3
"""#479 Largest Palindrome Product: go down through the palindromes and look for a factor that is a multiple of 11.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 2                                              # LeetCode's first example
MAIN_ANSWER = 987

# Notes are keyed by (left half, x) for a division and (left half, None) for a new palindrome.
NOTES_MAIN = {
    (99, None): "We start with the largest palindrome with four digits. The right half is the mirror image of the left half.",
    (97, None): "This one is small enough. So we try the multiples of 11 whose partner still has two digits.",
    (97, 99): "88 isn't worth a try: its partner would have three digits. So we go to the next palindrome.",
}
# Hard examples (interactive page only): (n, the left halves that are shown in detail).
HARD_SMALL = (3, (999, 998, 988, 906))                # 1) the multiple of 11 is the smaller factor
NOTES_SMALL = {
    (906, None): "The factor with the 11 can be the larger or the smaller one of the two. So we try the whole range.",
    (906, 957): "The root of 906,609 is about 952. So you might stop around here, because the larger factor can't be smaller than that.",
    (906, 913): "The factor with the 11 is the smaller one here. If you only look above the root, you end at 886688.",
}
HARD_LOOPS = (5, (99999, 99998, 99950, 99660))        # 2) the first palindrome from two nested loops
NOTES_LOOPS = {
    (99999, None): "Ten digits. That's too much for 32 bits, so the search needs 64-bit numbers.",
    (99660, 99979): "Two nested loops, from 99999 downward, find 99995 times 58663 first. That's only 5866006685.",
}


def all_pairs(n):
    """The largest palindrome, straight from the statement."""
    best = 0
    for a in range(10 ** n - 1, 10 ** (n - 1) - 1, -1):
        for b in range(a, 10 ** (n - 1) - 1, -1):
            if a * b <= best:
                break
            if str(a * b) == str(a * b)[::-1]:
                best = a * b
        if a * a < best:
            break
    return best


def first_from_loops(n):
    """First attempt 2: two nested loops, both downward, and the first palindrome wins."""
    for a in range(10 ** n - 1, 0, -1):
        for b in range(a, 10 ** (n - 1) - 1, -1):
            if str(a * b) == str(a * b)[::-1]:
                return a * b


def only_above_root(n):
    """First attempt 1: the multiples of 11 are only tried down to the square root."""
    largest = 10 ** n - 1
    for left in range(largest, largest // 10, -1):
        palindrome = int(str(left) + str(left)[::-1])
        x = largest - largest % 11
        while x * x >= palindrome:
            if palindrome % x == 0:
                return palindrome
            x -= 11


def trace(n, shown):
    """shown: the left halves that get their own steps (None: all). The others are only counted."""
    events, st = [], {'tried': 0, 'skipped': 0, 'divisions': 0}
    detail = lambda left: shown is None or left in shown

    def rec(kind, **kw):
        events.append(dict(kind=kind, **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def largestPalindrome(self, n: int) -> int:
            if n == 1:
                return 9
            largest = 10 ** n - 1
            for left in range(largest, largest // 10, -1):
                palindrome = int(str(left) + str(left)[::-1])
                x = largest - largest % 11
                st['tried'] += 1                                                     # display only
                if detail(left):
                    rec('left', left=left, p=palindrome, x=x, fits=x * largest >= palindrome)
                    st['skipped'] = 0
                else:
                    st['skipped'] += 1
                while x * largest >= palindrome:
                    st['divisions'] += 1                                             # display only
                    if palindrome % x == 0:
                        rec('found', left=left, p=palindrome, x=x)
                        return palindrome % 1337
                    if detail(left):
                        rec('check', left=left, p=palindrome, x=x, last=(x - 11) * largest < palindrome)
                    x -= 11
            return -1

    answer = Solution().largestPalindrome(n)
    assert answer == all_pairs(n) % 1337 and events[-1]['p'] == all_pairs(n)
    return events, answer


def words(e, n, notes, seen):
    k, left, p, x = e['kind'], e['left'], e['p'], e['x']
    largest = 10 ** n - 1
    note = notes.get((left, None if k == 'left' else x), '')
    first = k not in seen
    seen.add(k)
    if k == 'left':
        start = f"{e['skipped']} palindromes later, the" if e['skipped'] else 'The'
        cap = f"{start} left half is {left}, so the palindrome is {p}."
        if not e['fits']:
            return f"{cap} Even {x} times {largest} is smaller, so it's out.", note, KEY if note else STEP
        return f"{cap} Has it got a factor?", note, KEY if note else STEP
    if k == 'check':
        return f"{p} divided by {x} leaves {p % x}, so {x} isn't a factor.", \
            note or ("The next multiple of 11 is too small: its partner would have too many digits." if e['last'] and 'last' not in seen and not seen.add('last') else ''), KEY if note else STEP
    return f"{p} divided by {x} is exactly {p // x}. So {p} is the largest palindrome.", \
        f"The search stops here, and {p} modulo 1337 is {p % 1337}. Nothing is stored on the way, so the memory is O(1)." if not note else \
        f"{note} We return {p} modulo 1337, that's {p % 1337}.", END


def build(n, subtitle, notes, shown=None):
    sc = Scene('#479 Largest Palindrome Product: from the top down', subtitle, side_width=300)
    legend = [(style('window')[1], 'left half'), (style('gold')[1], 'its mirror image'), (style('bad')[1], 'no'), (style('good')[1], 'found')]
    seen, tried = set(), []
    for e in trace(n, shown)[0]:
        k, p, x = e['kind'], e['p'], e['x']
        cap, sub, hold = words(e, n, notes, seen)
        if k == 'left':
            tried = [(t, 'muted' if 'more' in t else 'bad') for t, _ in tried] + ([(f"{e['skipped']} more", 'muted')] if e['skipped'] else []) + [(str(p), 'active' if e['fits'] else 'bad')]
        elif k == 'found':
            tried[-1] = (str(p), 'good')
        digits = str(p)
        look = {i: 'good' if k == 'found' else 'window' if i < n else 'gold' for i in range(2 * n)}
        largest = 10 ** n - 1
        tries = [m for m in range(largest - largest % 11, 0, -11) if m * largest >= p]
        small = (tries or [largest - largest % 11 + 11])[-1] - 11
        factors = [(str(m), 'plain' if k == 'left' or m < x else 'bad' if m > x or k == 'check' else 'good') for m in tries] + [(f'{small}: too small', 'muted')]
        if len(factors) > 12:
            factors[7:-1] = [(f'{len(factors) - 8} more', 'plain')]
        rows = [('limit', f'{x} × {10 ** n - 1}'), ('that is', x * (10 ** n - 1), 'bad' if not e['fits'] else 'good')] if k == 'left' else \
            [('divide by', x, 'active'), ('remainder', p % x, 'good' if k == 'found' else 'bad')] + ([('partner', p // x, 'good')] if k == 'found' else [])
        rows += [('palindromes', e['tried']), ('divisions', e['divisions'])]
        sc.frame([ArrayView(list(digits), look, indices=False, cell=56 if n < 5 else 46, cuts=[n]),
                  ChipsView(factors, title='Multiples of 11 to try'),
                  ChipsView(tried, title='Palindromes so far', max_rows=4)],
                 cap, sub, hold, side=MapView(rows, 'This step', headers=('', '')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for n in (2, 4):                                                             # both first attempts are right for these
        assert first_from_loops(n) == only_above_root(n) == all_pairs(n)
    assert only_above_root(3) == 886688 and all_pairs(3) == 906609 == 993 * 913
    assert first_from_loops(5) == 5866006685 == 99995 * 58663 and all_pairs(5) == 9966006699
    n, shown = HARD_SMALL
    m, seen = HARD_LOOPS
    return [
        (build(n, 'Hard example: n = 3. The factor with the 11 is the smaller one.', NOTES_SMALL, shown),
         "One factor has to be a multiple of 11, and the larger factor is at least the square root. Each of the two is true. But if you look "
         "for the multiple of 11 only above the root, you miss 906609 = 993 × 913."),
        (build(m, 'Hard example: n = 5. The first palindrome that two loops find is far too small.', NOTES_LOOPS, seen),
         "Two nested loops over the factors, both from the top, find a palindrome quickly. For n = 2 and n = 4, it's even the right one. "
         "Here, it's 5866006685, and the largest is 9966006699."),
    ]


def main():
    args = cli()
    assert trace(MAIN, None)[1] == MAIN_ANSWER
    sc = build(MAIN, 'n = 2. Which is the largest palindrome that is a product of two numbers with two digits?', NOTES_MAIN)
    finish(sc, 479, "Watch how the palindromes come in order, from the largest down. That's why the first one with a fitting factor is the answer.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
