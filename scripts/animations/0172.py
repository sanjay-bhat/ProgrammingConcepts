#!/usr/bin/env python3
"""#172 Factorial Trailing Zeroes: count the 5s in n! by dividing n by 5 again
and again, adding up what each division gives.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. LeetCode's own example (n = 5) is over
after one division, so the walkthrough goes on with n = 25 straight after it,
the smallest input that shows why one division isn't enough.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLE, NEXT = 5, 25                       # LeetCode example 2 (answer 1), then 25 (answer 6)

# Hard examples (interactive page only), each breaking a plausible first attempt.
# 1) Adding n/5 and n/25 and stopping there. Right for every n up to 124, so it passes
#    all samples; here 125 brings a third 5. It says 31, the answer is 32.
HARD_125 = 130
# 2) Working out n! and counting every 0 in it. Passes all samples; 13! = 6227020800
#    has four zeros, but only two at the end. Answer 2.
HARD_MIDDLE = 13


class Solution:
    """The notebook's solution (comments dropped), to cross-check the traced run."""
    def trailingZeroes(self, n: int) -> int:
        count = 0
        while n >= 5:
            n //= 5
            count += n
        return count


def two_powers(n):
    """First attempt: multiples of 5, plus multiples of 25."""
    return n // 5 + n // 25


def all_zeros(n):
    """First attempt: write out n! and count the zeros, wherever they are."""
    return str(math.factorial(n)).count('0')


def trace(n):
    events, full, power = [], n, 1

    def rec(kind, **kw):
        events.append(dict(kind=kind, full=full, n=n, count=count, power=power, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    count = 0
    rec('start')
    while n >= 5:
        rec('look')
        old = n                                         # display only
        n //= 5
        rec('divide', old=old)
        count += n
        rec('add', old=old)
        power *= 5                                      # display only
    rec('done')
    assert count == Solution().trailingZeroes(full)
    return events


def fmt(v):
    return f'{v:,}'


def grid(top, power, marked):
    """1..top in rows of five, so the last column is the multiples of 5 and the
    number of full rows is top // 5. Each cell stands for value * power."""
    rows = [list(range(r, min(r + 5, top + 1))) for r in range(1, top + 1, 5)]
    if len(rows) > 6:
        rows = rows[:2] + [None] + rows[-2:]
    cells = []
    for row in rows:
        if row is None:
            cells.append([{'style': 'muted', 'label': '...'}] * 5)
            continue
        out = []
        for v in row:
            hit = v % 5 == 0
            out.append({'style': ('good' if marked else 'active') if hit else 'plain', 'label': v,
                        'sub': f'from {fmt(v * power)}' if power > 1 else ''})
        cells.append(out + [{'style': 'muted'}] * (5 - len(out)))
    return GridView(cells, bridges=False, indices=False, cell=min(70, (330 - 8 * len(rows)) // len(rows)))


def build(ns, subtitle, notes=None):
    notes = notes or {}
    sc = Scene('#172 Factorial Trailing Zeroes: count the 5s', subtitle)
    legend = [(ACTIVE, 'multiple of 5: has a 5 in it'), (style('good')[1], 'counted')]
    for full in ns:
        rows = []
        for e in trace(full):
            k = e['kind']
            if k == 'add':
                rows.append((f"has {fmt(e['power'] * 5)} in it", f"{fmt(e['n'])} number{'s' if e['n'] > 1 else ''}", 'good'))
            top = e['old'] if k in ('divide', 'add') else e['n']
            main = [grid(max(top, 1), e['power'], k in ('divide', 'add'))]
            if k == 'done' and full <= 25:
                main.append(TextView([f"{full}! = {fmt(math.factorial(full))}"], size=18))
            elif k in ('divide', 'add'):
                main.append(TextView([f"{fmt(e['old'])} / 5 = {fmt(e['n'])}" + ('' if e['old'] % 5 == 0 else '   (fraction dropped)')], size=18))
            cap, sub, hold = words(e, len(rows))
            if (full, k, e['power']) in notes:
                sub, hold = notes[(full, k, e['power'])], KEY
            elif (full, k) in notes:
                sub = notes[(full, k)]
            sc.frame(main, cap, sub, hold,
                     side=MapView(list(rows) + [('count', e['count'], 'active' if k == 'add' else None)],
                                  f'5s found, n = {fmt(full)}', headers=('', '')),
                     counters={'n': fmt(e['n']), 'count': fmt(e['count'])}, legend=legend)
    return sc


def words(e, rounds):
    k, n = e['kind'], e['n']
    if k == 'start':
        return (f"How many zeros are at the end of {fmt(n)} factorial?",
                "Each one is a 10, which is a 2 times a 5. There are plenty of 2s, so count the 5s.", STEP * 2)
    if k == 'look':
        if e['power'] == 1:
            return (f"{fmt(n)} is at least 5. Every fifth number is a multiple of 5.",
                    "In rows of five, they're all in the last column.", STEP)
        return (f"Take one 5 out of each multiple, and 1 to {fmt(n)} are left. Any more 5s?",
                "The small print shows which number each one came from.", STEP * 1.6)
    if k == 'divide':
        s = 's' if n > 1 else ''
        return (f"{fmt(e['old'])} divided by 5 is {fmt(n)}, so there {'are' if n > 1 else 'is'} {fmt(n)} multiple{s} of 5.",
                "That's the number of full rows. Nothing had to be visited one by one.", STEP)
    if k == 'add':
        s = 's' if n > 1 else ''
        return (f"Add {fmt(n)} to the count. That makes {fmt(e['count'])}.",
                f"{fmt(n)} more 5{s}, so {fmt(n)} more zero{s}.", STEP)
    if e['count'] == 0:
        return (f"{fmt(n)} is less than 5, so there are no 5s and no zeros.", "", END)
    z = 'zeros' if e['count'] > 1 else 'zero'
    return (f"{fmt(n)} is less than 5, so stop. {fmt(e['full'])} factorial ends in {fmt(e['count'])} {z}.",
            f"It took {rounds} division{'s' if rounds > 1 else ''}.", END)


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for v, want in ((3, 0), (5, 1), (0, 0)):            # both first attempts pass every sample
        assert Solution().trailingZeroes(v) == two_powers(v) == all_zeros(v) == want
    assert Solution().trailingZeroes(HARD_125) == 32 and two_powers(HARD_125) == 31
    assert Solution().trailingZeroes(HARD_MIDDLE) == 2 and all_zeros(HARD_MIDDLE) == 4
    big = build([HARD_125], 'n = 130. The answer is 32.', {
        (130, 'look', 25): "These five numbers have already given two 5s each. One still has a third, and it came from 125.",
        (130, 'done'): "Adding only the multiples of 5 and of 25 stops at 31.",
    })
    mid = build([HARD_MIDDLE], 'n = 13. The answer is 2.', {
        (13, 'divide', 1): "Two multiples of 5, so two zeros at the end. The other zeros in 13! have nothing to do with it.",
        (13, 'done'): "Look at the number: four zeros, but only two at the end. Counting them all gives 4.",
    })
    return [
        (big, "125 is 5 × 5 × 5, so it brings three 5s. Adding n / 5 and n / 25 is right for every n up to 124, and says "
              "31 here; the answer is 32."),
        (mid, "13! is 6,227,020,800. Counting every zero in it passes LeetCode's samples and gives 4 here, but only the "
              "2 at the end count."),
    ]


def main():
    args = cli()
    sc = build([SAMPLE, NEXT], 'n = 5 (LeetCode\'s example), and then n = 25, where one division isn\'t enough.', {
        (25, 'look', 5): "25 was 5 times 5, so it still has one. That's why one division isn't enough.",
    })
    finish(sc, 172, "First LeetCode's n = 5, then n = 25. Watch what's left after one 5 is taken out of 5, 10, 15, 20 and "
                    "25: the last one still has another 5 in it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
