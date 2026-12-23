#!/usr/bin/env python3
"""#204 Count Primes: the sieve of Eratosthenes. Every number still standing when
you reach it is prime; cross out its multiples, starting at its square.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

N_SAMPLE = 10                              # LeetCode example 1: answer 4

# Hard examples (interactive page only), each breaking a plausible first attempt.
# 1) Only crossing out multiples of 2, 3 and 5. Passes all samples; here 49 = 7 x 7
#    is left standing, so it says 16. Answer 15.
HARD_SEVEN = 50
# 2) Counting n itself. Passes all samples (10, 0 and 1 aren't prime); 29 is prime
#    but isn't less than 29, so it says 10. Answer 9.
HARD_EDGE = 29


class Solution:
    """The notebook's solution (comments dropped), to cross-check the traced run."""
    def countPrimes(self, n: int) -> int:
        if n <= 2:
            return 0
        is_prime = [True] * n
        is_prime[0] = is_prime[1] = False
        i = 2
        while i * i < n:
            if is_prime[i]:
                for j in range(i * i, n, i):
                    is_prime[j] = False
            i += 1
        return sum(is_prime)


def two_three_five(n):
    """First attempt: a number is prime if 2, 3 and 5 don't divide it."""
    return sum(all(x == p or x % p for p in (2, 3, 5)) for x in range(2, n))


def includes_n(n):
    """First attempt: primes up to AND including n."""
    return Solution().countPrimes(n + 1)


def trace(n):
    events = []
    by = {}                                             # number -> prime that crossed it out

    def rec(kind, **kw):
        events.append(dict(kind=kind, i=i, by=dict(by), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    i = None                                            # display only
    is_prime = [True] * n
    is_prime[0] = is_prime[1] = False
    rec('start')
    i = 2
    while i * i < n:
        if is_prime[i]:
            rec('prime')
            new, old = [], []                           # display only
            for j in range(i * i, n, i):
                (new if is_prime[j] else old).append(j)
                is_prime[j] = False
                by.setdefault(j, i)                     # display only
                rec('cross', j=j, new=new[:], old=old[:], last=j + i >= n)
        else:
            rec('skip')
        i += 1
    rec('end')
    ans = sum(is_prime)
    rec('done', ans=ans)
    assert ans == Solution().countPrimes(n)
    return events


def some(xs):
    """'25 and 35', or '9, 15, 21 and 4 more' for a long list."""
    xs = [str(x) for x in xs]
    if len(xs) > 5:
        return ', '.join(xs[:3]) + f' and {len(xs) - 3} more'
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def build(n, subtitle, notes=None, one_by_one=False):
    notes = notes or {}
    sc = Scene('#204 Count Primes: cross out the multiples', subtitle)
    legend = [(ACTIVE, 'prime at work'), (style('bad')[1], 'crossed out now'),
              (style('muted')[1], 'crossed out before'), (style('good')[1], 'prime')]
    seen, cols = 0, 5 if n <= 10 else 10
    for e in trace(n):
        k, i = e['kind'], e['i']
        if k == 'cross' and not one_by_one and not e['last']:
            continue
        seen += k == 'prime'
        now = {e['j']} if k == 'cross' and one_by_one else set(e.get('new', []) + e.get('old', []))
        cells, marks = [], {}
        for r in range(0, n, cols):
            row = []
            for x in range(r, r + cols):
                if x >= n:
                    row.append({'style': 'muted'})
                    continue
                st = 'muted' if x < 2 or x in e['by'] else 'plain'
                if k in ('end', 'done') and st == 'plain':
                    st = 'good'
                if x in now:
                    st = 'bad'
                if x == i and k in ('prime', 'cross', 'skip'):
                    st = 'active'
                if x in e['by'] and cols == 5:             # small cells have no room for the badge
                    marks[(x // cols, x % cols)] = '×'
                row.append({'style': st, 'label': x})
            cells.append(row)
        if k == 'cross' and one_by_one:
            line = f"j = {e['j']} = {i} × {e['j'] // i}"
        elif k in ('prime', 'cross'):
            line = f'{i} × {i} = {i * i}, then steps of {i}'
        elif k == 'end':
            line = f'{i} × {i} = {i * i}, not below {n}'
        elif k == 'done':
            line = 'primes: ' + ' '.join(str(x) for x in range(2, n) if x not in e['by'])
        else:
            line = ' '
        rows = []
        for p in sorted(set(e['by'].values())):
            got = [x for x, q in e['by'].items() if q == p]
            rows.append((f'by {p}', ' '.join(map(str, got)) if len(got) <= 5 else f'{len(got)} numbers'))
        left = n - 2 - len(e['by'])
        rows.append(('still standing', left, 'good'))
        cap, sub, hold = words(e, n, seen, one_by_one)
        if (k, i) in notes:
            sub, hold = notes[(k, i)], KEY
        elif k in notes:
            sub = notes[k]
        sc.frame([GridView(cells, bridges=False, indices=False, marks=marks, cell=70 if cols == 5 else None), TextView([line], size=17)],
                 cap, sub, hold, side=MapView(rows, 'Crossed out', headers=('', '')),
                 counters={'i': '-' if i is None else i}, legend=legend)
    return sc


def words(e, n, seen, one_by_one):
    k, i = e['kind'], e['i']
    if k == 'start':
        return (f"Write down the numbers 0 to {n - 1}. {n} itself isn't there.",
                "0 and 1 aren't primes. Every other number counts as prime until something crosses it out.", STEP * 1.6)
    if k == 'prime':
        if seen == 1:
            return ("2 is still standing, so it's prime.",
                    "Nothing smaller divides it, or it would be crossed out. Now cross out its multiples.", KEY)
        if seen == 2:
            return (f"{i} is still standing, so it's prime. Start at {i} times {i}, which is {i * i}.",
                    f"Smaller multiples are gone already: {2 * i} went with the 2s.", KEY)
        return (f"{i} is still standing, so it's prime. Start at {i} times {i}, which is {i * i}.",
                "Every smaller multiple has a smaller factor, which has crossed it out.", STEP)
    if k == 'cross':
        if one_by_one:
            return (f"{e['j']} is {i} times {e['j'] // i}: cross it out.", "", STEP * 0.8)
        gone = f" {some(e['old'])} {'was' if len(e['old']) == 1 else 'were'} gone already." if e['old'] else ""
        return (f"Cross out {some(e['new'])}.", f"One jump of {i} at a time, with no divisions." + gone, STEP * 1.3)
    if k == 'skip':
        return (f"{i} is crossed out, so skip it.", f"Its multiples are multiples of {e['by'][i]}, and those are gone.", STEP)
    if k == 'end':
        return (f"{i} times {i} is {i * i}, which isn't below {n}. Stop.",
                "Nothing is left to cross out, so everything still standing is prime.", KEY)
    return (f"Count what's still standing: {e['ans']} primes below {n}.", "Not one number had to be tested.", END)


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for v, want in ((10, 4), (0, 0), (1, 0)):           # both first attempts pass every sample
        assert Solution().countPrimes(v) == two_three_five(v) == includes_n(v) == want
    assert Solution().countPrimes(HARD_SEVEN) == 15 and two_three_five(HARD_SEVEN) == 16
    assert Solution().countPrimes(HARD_EDGE) == 9 and includes_n(HARD_EDGE) == 10
    seven = build(HARD_SEVEN, 'n = 50. The answer is 15.', {
        ('prime', 7): "The multiples up to 42 went with 2, 3 and 5. Only 49 is left.",
        ('cross', 7): "49 is 7 times 7. If you only use 2, 3 and 5, it's left standing and looks prime.",
        'done': "Crossing out only for 2, 3 and 5 gives 16.",
    })
    edge = build(HARD_EDGE, 'n = 29. The answer is 9.', {
        'start': "29 is a prime, but the question asks for primes less than 29. The list has to stop at 28.",
        'done': "With 29 in the list it would be 10. For LeetCode's n = 10, both versions say 4.",
    })
    return [
        (seven, "Dividing by 2, 3 and 5 is enough for LeetCode's samples. Below 50 it lets 49 through, which is 7 × 7, and "
                "says 16; the answer is 15."),
        (edge, "29 is prime, and it isn't less than 29. Counting n itself passes every sample and says 10 here; the "
               "answer is 9."),
    ]


def main():
    args = cli()
    sc = build(N_SAMPLE, 'n = 10. How many primes are less than 10?', one_by_one=True)
    finish(sc, 204, "Watch 3 start at 9, not at 6: the 6 went with the 2s, and every smaller multiple is always gone "
                    "already.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
