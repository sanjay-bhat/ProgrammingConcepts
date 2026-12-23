#!/usr/bin/env python3
"""#7 Reverse Integer: take digits off the end of x and add them to the end of
rev, checking before every multiplication that the result still fits.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

X = 123                                    # LeetCode example 1: answer 321
LIMIT = (2 ** 31 - 1) // 10                # 214,748,364

# Hard examples (interactive page only), each breaking a plausible first attempt.
# 1) No overflow check: every sample passes, this returns 9646324351. Answer 0.
HARD_OVER = 1534236469
# 2) The check written with >= : rev is exactly 214,748,364 with one digit to go,
#    so it returns 0. Answer 2147483641, which fits.
HARD_EXACT = 1463847412


class Solution:
    """The notebook's solution (comments dropped), to cross-check the traced run."""
    def reverse(self, x: int) -> int:
        INT_MAX = 2**31 - 1
        sign = -1 if x < 0 else 1
        x = abs(x)
        rev = 0
        while x != 0:
            pop = x % 10
            x //= 10
            if rev > INT_MAX // 10 or (rev == INT_MAX // 10 and pop > 7):
                return 0
            rev = rev * 10 + pop
        return rev * sign


def no_check(x):
    """First attempt: reverse the digits and hope the result fits."""
    sign, x, rev = (-1 if x < 0 else 1), abs(x), 0
    while x:
        rev, x = rev * 10 + x % 10, x // 10
    return rev * sign


def at_least(x):
    """First attempt: >= in the check, so a rev equal to the limit counts as too big."""
    sign, x, rev = (-1 if x < 0 else 1), abs(x), 0
    while x:
        if rev >= LIMIT:
            return 0
        rev, x = rev * 10 + x % 10, x // 10
    return rev * sign


def trace(x):
    events = []
    full = x

    def rec(kind, **kw):
        events.append(dict(kind=kind, x=x, rev=rev, pop=pop, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    pop = None                                          # display only
    INT_MAX = 2**31 - 1
    sign = -1 if x < 0 else 1
    x = abs(x)
    rev = 0
    rec('start')
    while x != 0:
        pop = x % 10
        x //= 10
        rec('take')
        if rev > INT_MAX // 10 or (rev == INT_MAX // 10 and pop > 7):
            rec('over', ans=0)
            assert Solution().reverse(full) == 0
            return events
        rec('check')
        old = rev                                       # display only
        rev = rev * 10 + pop
        rec('push', old=old)
    rec('done', ans=rev * sign)
    assert rev * sign == Solution().reverse(full)
    return events


def fmt(v):
    return f'{v:,}'


def build(x, subtitle, notes=None):
    notes = notes or {}
    sc = Scene('#7 Reverse Integer: ask before you multiply', subtitle)
    legend = [(style('window')[1], 'still in x'), (ACTIVE, 'digit being moved'), (style('good')[1], 'in rev')]
    width = len(str(abs(x)))
    cell = min(62, 462 // width - 6)
    count = 0
    for e in trace(x):
        k = e['kind']
        count += k == 'take'
        xs = list(str(e['x'])) if e['x'] else []
        rs = list(str(e['rev'])) if e['rev'] or k in ('push', 'done') else []
        moving = k in ('take', 'check', 'over')
        xv, xst = xs + [''] * (width - len(xs)), {i: 'window' if i < len(xs) else 'muted' for i in range(width)}
        if moving:                                      # the digit just taken, still beside x
            xv[len(xs)], xst[len(xs)] = str(e['pop']), 'active'
        rv, rst = rs + [''] * (width - len(rs)), {i: 'good' if i < len(rs) else 'muted' for i in range(width)}
        if k == 'push':
            rst[len(rs) - 1] = 'active'
        if k == 'over':
            rst = {i: 'bad' if i < len(rs) else 'muted' for i in range(width)}
        if k == 'push':
            line = f"rev = {fmt(e['old'])} × 10 + {e['pop']} = {fmt(e['rev'])}"
        elif k == 'take':
            line = f"digit: {fmt(e['x'] * 10 + e['pop'])} % 10 = {e['pop']}"
        elif k in ('check', 'over'):
            sign = '>' if e['rev'] > LIMIT else ('=' if e['rev'] == LIMIT else '<')
            line = f"check: rev {fmt(e['rev'])} {sign} {fmt(LIMIT)}"
        elif k == 'done':
            line = f"answer: {fmt(e['ans'])}"
        else:
            line = 'rev starts at 0'
        cap, sub, hold = words(e, count, width)
        if (k, count) in notes:
            sub, hold = notes[(k, count)], KEY
            cap = f"rev is {fmt(e['rev'])}: exactly the limit, not above it. Go on."
        elif k in notes:
            sub = notes[k]
        sc.frame([ArrayView(xv, xst, indices=False, title='x  ', cell=cell),
                  ArrayView(rv, rst, indices=False, title='rev', cell=cell),
                  TextView([line], size=19)],
                 cap, sub, hold,
                 side=MapView([('x', fmt(e['x'])), ('digit', '-' if e['pop'] is None else e['pop'], 'active'),
                               ('rev', fmt(e['rev']), 'bad' if k == 'over' else 'good'),
                               ('limit', fmt(LIMIT))], 'State', headers=('', '')),
                 counters={'digits moved': count}, legend=legend)
    return sc


def words(e, count, width):
    k, first = e['kind'], count == 1
    if k == 'start':
        return (f"Reverse the digits of {fmt(e['x'])}. The new number, rev, starts at 0.",
                "Digits leave x on the right, and join rev on the right.", STEP)
    if k == 'take':
        rest = f"x is now {fmt(e['x'])}." if e['x'] else "x is now 0."
        if first:
            return (f"The remainder after dividing by 10 is the last digit: {e['pop']}. {rest}",
                    "Dividing by 10 and dropping the fraction removes it from x.", STEP)
        return (f"Take {e['pop']} off the end. {rest}", "", STEP if width <= 4 else 0.9)
    if k == 'check':
        if first:
            return (f"Before multiplying, ask: is rev above {fmt(LIMIT)}? No, it's {fmt(e['rev'])}.",
                    "That's the 32-bit limit without its last digit. Above it, 10 times rev can't fit.", KEY)
        return (f"Check first: rev is {fmt(e['rev'])}, not above the limit. It's safe to multiply.", "",
                STEP if width <= 4 else 0.6)
    if k == 'push':
        if e['old'] == 0 and first:
            return (f"rev times 10 plus {e['pop']} is {fmt(e['rev'])}.", "There was nothing in rev yet, so the digit is all there is.", STEP)
        if count == 2 and width <= 4:
            return (f"Multiply by 10 to free a place on the right, then add {e['pop']}: {fmt(e['rev'])}.",
                    "That's how the first digit taken ends up at the front.", KEY)
        return (f"rev times 10, plus {e['pop']}, is {fmt(e['rev'])}.", "", STEP if width <= 4 else 0.9)
    if k == 'over':
        return (f"rev is {fmt(e['rev'])}, above {fmt(LIMIT)}. Return 0.",
                "The check stops it before the multiplication, so nothing overflows.", END)
    return (f"x is 0, so every digit has moved. The answer is {fmt(e['ans'])}.",
            f"One pass per digit: {count} passes.", END)


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for v, want in ((123, 321), (-123, -321), (120, 21)):          # both first attempts pass the samples
        assert Solution().reverse(v) == no_check(v) == at_least(v) == want
    assert Solution().reverse(HARD_OVER) == 0 and no_check(HARD_OVER) == 9646324351
    assert Solution().reverse(HARD_EXACT) == 2147483641 and at_least(HARD_EXACT) == 0
    over = build(HARD_OVER, 'x = 1,534,236,469 fits in 32 bits. Its reverse does not, so the answer is 0.', {
        'over': "Without the check, Python returns 9,646,324,351, and a 32-bit integer wraps round to 1,056,389,759.",
    })
    exact = build(HARD_EXACT, 'x = 1,463,847,412. The answer, 2,147,483,641, only just fits.', {
        ('check', 10): "Equal is still fine when the last digit is 7 or less, and here it's 1.",
        'done': "A check written with 'greater than or equal' would have returned 0 here.",
    })
    return [
        (over, "The input fits in 32 bits, but its reverse doesn't. Without a check every sample passes, and this "
               "returns 9,646,324,351; the answer is 0."),
        (exact, "With one digit to go, rev is exactly the limit, 214,748,364. Checking with >= returns 0; the answer "
                "is 2,147,483,641."),
    ]


def main():
    args = cli()
    sc = build(X, f'x = {X}. The answer must fit in 32 bits: at most 2,147,483,647.')
    finish(sc, 7, "Watch rev when the second digit arrives: multiplying by 10 frees a place on the right, so the "
                  "first digit taken moves to the front.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
