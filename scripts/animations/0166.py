#!/usr/bin/env python3
"""#166 Fraction to Recurring Decimal: long division, remembering every remainder.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

CASE = (4, 333)                                       # LeetCode example 3: "0.(012)"
SAMPLES = [((1, 2), '0.5'), ((2, 1), '2'), (CASE, '0.(012)')]

# Hard examples (interactive page only), each breaking first attempts that pass all three samples.
# Notes are keyed by (kind, remainder) or a kind; they replace the second caption line and hold the frame.
# 1) Looking for a repeated DIGIT stops at the second 1. Opening the bracket at the point is wrong too.
HARD_DIGIT = (1, 88)
NOTES_DIGIT = {
    ('digit', 12): "That's the second 1 in a row. Watch for repeated digits, and you'd stop here with 0.0(1).",
    ('new', 32): "The two 1s came from remainders 10 and 12. Different remainders, so nothing has repeated yet.",
    ('seen', 32): "Remainder 32 made the digit at position 3. The digits before it happened only once, so they stay outside.",
    'done': "Looking for a repeated digit gives 0.0(1). Always opening the bracket at the point gives 0.(01136).",
}
# 2) The whole part is 0, so a sign taken from the whole part disappears.
HARD_SIGN = (-7, 12)
NOTES_SIGN = {
    'sign': "The whole part is about to be 0, and 0 can't carry a minus. Take the sign from there, and it's lost.",
    ('new', 4): "This one isn't in the map yet. So far we've stored 7, 10 and now 4.",
    ('seen', 4): "Remainder 4 made the digit at position 2, so the 5 and the 8 stay outside the bracket.",
    'done': "Take the sign from the whole part, and you'd return 0.58(3): a positive answer to a negative question.",
}


def plain_solution(numerator, denominator):
    """The notebook's solution, to cross-check the traced run."""
    if numerator == 0:
        return '0'
    sign = '-' if (numerator < 0) ^ (denominator < 0) else ''
    num, den = abs(numerator), abs(denominator)
    rem, decimal, seen = num % den, [], {}
    if rem == 0:
        return sign + str(num // den)
    while rem != 0:
        if rem in seen:
            decimal.insert(seen[rem], '(')
            decimal.append(')')
            break
        seen[rem] = len(decimal)
        rem *= 10
        decimal.append(str(rem // den))
        rem %= den
    return sign + str(num // den) + '.' + ''.join(decimal)


def divide(numerator, denominator, sign, stop):
    """Shared by the wrong versions: stop(rem, digit, digits, seen) says where the bracket opens."""
    num, den = abs(numerator), abs(denominator)
    out, rem, digits, seen = sign + str(num // den), num % den, [], {}
    if rem == 0:
        return out
    while rem:
        digit = str(rem * 10 // den)
        at = stop(rem, digit, digits, seen)
        if at is not None:
            return f"{out}.{''.join(digits[:at])}({''.join(digits[at:])})"
        seen[rem] = len(digits)
        digits.append(digit)
        rem = rem * 10 % den
    return out + '.' + ''.join(digits)


def true_sign(a, b):
    return '-' if (a < 0) != (b < 0) and a else ''


def repeated_digit(a, b):
    """First attempt 1: the loop starts where a digit comes up for the second time."""
    return divide(a, b, true_sign(a, b), lambda rem, d, ds, seen: ds.index(d) if d in ds else None)


def bracket_at_point(a, b):
    """First attempt 2: spot the repeat correctly, but always open the bracket at the point."""
    return divide(a, b, true_sign(a, b), lambda rem, d, ds, seen: 0 if rem in seen else None)


def sign_from_whole_part(a, b):
    """First attempt 3: take the minus sign from the whole part, which may be 0."""
    whole = abs(a) // abs(b) * (-1 if (a < 0) != (b < 0) else 1)
    return divide(a, b, '-' if whole < 0 else '', lambda rem, d, ds, seen: seen.get(rem))


def trace(numerator, denominator):
    events = []

    def rec(kind, sign='', whole=None, rem=None, digits=(), seen=None, **kw):
        events.append(dict(kind=kind, sign=sign, whole=whole, rem=rem, digits=list(digits), seen=dict(seen or {}), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def fractionToDecimal(self, numerator: int, denominator: int) -> str:
            decimal, remainder_map, rem, integer_part, sign = [], {}, None, None, ''   # display only
            rec('start')
            if numerator == 0:
                return '0'
            sign = '-' if (numerator < 0) ^ (denominator < 0) else ''
            if sign:
                rec('sign', sign)
            num, den = abs(numerator), abs(denominator)
            integer_part = num // den
            rem = num % den
            rec('whole', sign, integer_part, rem, num=num, den=den)
            if rem == 0:
                return sign + str(integer_part)
            decimal = []
            remainder_map = {}
            while rem != 0:
                if rem in remainder_map:
                    idx = remainder_map[rem]
                    rec('seen', sign, integer_part, rem, decimal, remainder_map, at=idx, den=den)
                    decimal.insert(idx, '(')
                    decimal.append(')')
                    rec('bracket', sign, integer_part, rem, decimal, remainder_map, at=idx, den=den)
                    break
                remainder_map[rem] = len(decimal)
                rec('new', sign, integer_part, rem, decimal, remainder_map, den=den)
                rem *= 10
                decimal.append(str(rem // den))
                big = rem                                          # display only
                rem %= den
                rec('digit', sign, integer_part, rem, decimal, remainder_map, big=big, den=den)
            try:                                                   # so the last step is tied to the return line
                return sign + str(integer_part) + '.' + ''.join(decimal)
            finally:
                rec('done', sign, integer_part, rem, decimal, remainder_map, den=den)

    got = Solution().fractionToDecimal(numerator, denominator)
    events[-1]['answer'] = got
    assert got == plain_solution(numerator, denominator)
    return events


def words(e, notes, a, b):
    k, rem = e['kind'], e['rem']
    before = e['big'] // 10 if k == 'digit' else rem                # the remainder this digit came from
    note = (notes or {}).get(k) or (notes or {}).get((k, before))
    own = notes is None
    if k == 'start':
        return (f"Write {a} divided by {b} as a decimal. If some digits repeat forever, put them in brackets.",
                "We'll do it like long division on paper, one digit at a time.", STEP)
    if k == 'sign':
        return ("Exactly one of the two numbers is negative, so the answer starts with a minus.", note or '', KEY if note else STEP)
    if k == 'whole':
        return (f"{e['num']} divided by {e['den']} is {e['whole']}, and {rem} is left over. That's the first remainder.",
                "The next digit depends only on the remainder. So the remainder is the thing to watch.", STEP)
    if k == 'new':
        at = e['seen'][rem]
        return (f"Remainder {rem} is new. Store it: its digit will go at position {at}.",
                note or ("Store it before making the digit, so the position is right." if at == 0 else ''), KEY if note else STEP)
    if k == 'digit':
        d = e['digits'][-1]
        return (f"Bring down a zero: {e['big']} divided by {e['den']} is {d}, and {rem} is left over.",
                note or '', KEY if note else STEP)
    if k == 'seen':
        return (f"Remainder {rem} again! It's in the map, at position {e['at']}.",
                note or "The same remainder makes the same digits, forever. This is where the loop starts.", KEY)
    if k == 'bracket':
        return (f"Open the bracket at position {e['at']}, and close it at the end.", '', STEP)
    return (f'The answer is "{e["answer"]}".',
            note or "One lookup and one division for each digit.", END)


def layout(rems, loop_at):
    """Remainders before the loop on a line, the loop itself on a circle, so it looks like what it is."""
    n, tail = len(rems), loop_at if loop_at is not None else len(rems)
    ring = n - tail
    pos = {rems[i]: (0.02 + 0.17 * i, 0.5) for i in range(tail)}
    left = 0.02 + 0.17 * tail
    r = 0 if ring == 1 else 0.14 if ring == 2 else 0.17
    for k in range(ring):
        t = math.pi - 2 * math.pi * k / ring
        pos[rems[tail + k]] = (left + r + r * math.cos(t), 0.5 - (0.5 if ring > 2 else 0) * math.sin(t))
    return pos


def build(case, subtitle, notes=None):
    a, b = case
    sc = Scene('#166 Fraction to Decimal: remember every remainder', subtitle, side_width=270)
    legend = [(ACTIVE, 'now'), (style('good')[1], 'the repeating part')]
    events = trace(a, b)
    last = next(e for e in reversed(events) if e['kind'] != 'done')
    rems = list(last['seen'])
    pos = layout(rems, last.get('at'))
    size = len(last['digits']) + 2 + (1 if last['sign'] else 0)
    cell = min(58, 520 // size - 6)
    for e in events:
        k, seen = e['kind'], e['seen']
        digits = e['digits']
        head = (['-'] if e['sign'] else []) + ([] if e['whole'] is None else [str(e['whole'])] + (['.'] if k != 'whole' else []))
        off = len(head)
        styles, closed = {}, '(' in digits
        if k == 'digit':
            styles[off + len(digits) - 1] = 'active'
        if k in ('seen', 'bracket') or closed:
            at = e['at'] if k in ('seen', 'bracket') else digits.index('(')
            styles.update({i: 'good' for i in range(off + at, off + len(digits))})
        shown = head + digits
        shown += [None] * (size - len(shown))
        if k == 'start':
            views = [TextView([f'{a} / {b}'], title='the fraction', size=34)]
        else:
            views = [TextView([], title='the answer so far'),
                     ArrayView(shown, styles, indices=False, cell=cell,
                               subs={} if closed else {off + i: f'pos {i}' for i in range(len(digits))})]
        line = None
        if k == 'digit':
            line = (f"{e['big'] // 10} x 10 = {e['big']}.   {e['big']} / {e['den']} = {digits[-1]}, remainder {e['rem']}", 'active')
        elif k == 'new':
            line = (f"remainder {e['rem']}: not in the map yet", 'active')
        elif k == 'seen':
            line = (f"remainder {e['rem']}: in the map, at position {e['at']}", 'good')
        elif k == 'whole':
            line = (f"{e['num']} / {e['den']} = {e['whole']}, remainder {e['rem']}", 'active')
        elif k in ('bracket', 'done'):
            line = 'each arrow writes one digit'
        if line:
            views.append(TextView([line], title='remainders, joined by the digits they make' if k in ('bracket', 'done') else 'this step', size=18))
        if e['rem'] is not None and k != 'start':
            order = list(seen)
            nodes = [r for r in rems if r in seen or r == e['rem']]
            made = [d for d in digits if d not in '()']
            edges = []
            for i, d in enumerate(made):
                to = order[i + 1] if i + 1 < len(order) else e['rem']
                if to != order[i] and to in pos:                   # a remainder that leads to itself gets a label instead
                    edges.append((order[i], to, d))
            back = {(v, u): d for u, v, d in edges}
            edges = [(u, v) if (u, v) in back and order.index(v) < order.index(u) else
                     (u, v, f'{d}, then {back[(u, v)]}') if (u, v) in back else (u, v, d) for u, v, d in edges]   # two-way pair: one label
            looped = k in ('seen', 'bracket', 'done') and e['rem'] in seen
            ring = order[seen[e['rem']]:] if looped else []
            st = {r: 'good' for r in ring}
            if not looped:
                st[e['rem']] = 'active'
            own = {e['rem']: f'leads back to itself: {made[-1]}'} if len(made) == len(order) and made and order[-1] == e['rem'] else {}
            views.append(GraphView({r: pos[r] for r in nodes}, edges, directed=True, split=True, styles=st, labels=own,
                                   edge_styles={(u, v): 'good' for u, v, *_ in edges if u in ring and v in ring}, height=172))
        rows = [(r, p, 'good' if k in ('seen', 'bracket') and r == e['rem'] else 'active' if k == 'new' and r == e['rem'] else None)
                for r, p in seen.items()]
        cap, sub, hold = words(e, notes, a, b)
        sc.frame(views, cap, sub, hold, side=MapView(rows, 'Remainders seen', headers=('remainder', 'position'), empty='(none yet)'),
                 legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                 # all three first attempts pass every sample
        assert plain_solution(*case) == want
        assert repeated_digit(*case) == bracket_at_point(*case) == sign_from_whole_part(*case) == want
    assert plain_solution(*HARD_DIGIT) == '0.011(36)'
    assert repeated_digit(*HARD_DIGIT) == '0.0(1)' and bracket_at_point(*HARD_DIGIT) == '0.(01136)'
    assert plain_solution(*HARD_SIGN) == '-0.58(3)' and sign_from_whole_part(*HARD_SIGN) == '0.58(3)'
    return [
        (build(HARD_DIGIT, 'Hard example: 1 / 88. A digit repeats before the loop has even started. Answer "0.011(36)".', NOTES_DIGIT),
         "Two 1s in a row that aren't a loop. Look for a repeated digit and all three samples pass, but here you'd "
         "return 0.0(1). The answer is 0.011(36)."),
        (build(HARD_SIGN, 'Hard example: -7 / 12. The whole part is 0, which has no sign. Answer "-0.58(3)".', NOTES_SIGN),
         "A negative fraction smaller than 1. Take the sign from the whole part and all three samples pass, but here the "
         "minus disappears. The answer is -0.58(3)."),
    ]


def main():
    args = cli()
    sc = build(CASE, 'numerator = 4, denominator = 333')
    finish(sc, 166, "Watch the remainders on the right: when 4 comes back, the digits must start again too, and the map knows where.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
