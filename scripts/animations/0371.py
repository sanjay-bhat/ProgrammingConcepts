#!/usr/bin/env python3
"""#371 Sum of Two Integers: add without the carries, then add the carries.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

PAIR = (2, 3)                                          # LeetCode example 2
SAMPLES = [((1, 2), 3), (PAIR, 5)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, round) or by kind, replace the second caption line and hold the frame.
# 1) Adding the carries once and stopping.
HARD_CHAIN = (107, 86)
NOTES_CHAIN = {
    ('move', 1): "Stop here and squash the two together, and you'd get 189. But they still share a 1, in the 4 column.",
    'done': "Do only one round and you'd say 189. The carries kept causing new carries, so it took {n} rounds.",
}
# 2) Keeping 32 bits at every step and returning them as they are.
HARD_SIGN = (-45, 13)
NOTES_SIGN = {
    'start': "A negative number has 1s all the way to the left. The first column stands for all of those.",
    ('move', 1): "The first number stays negative. All its 1s on the left are still there.",
    'done': "Keep only 32 bits and forget what the 1s on the left mean, and you'd say 4294967264.",
}


def one_round(a, b):
    """The first attempt that adds the carries once and stops."""
    return (a ^ b) | ((a & b) << 1)


def forget_sign(a, b):
    """The first attempt that keeps 32 bits at every step and returns them as they are."""
    mask = 0xFFFFFFFF
    a, b = a & mask, b & mask
    while b:
        a, b = (a ^ b) & mask, ((a & b) << 1) & mask
    return a


def trace(a, b):
    events, sums = [], []

    def rec(kind, a, b, carry=None, old=None):
        events.append(dict(kind=kind, a=a, b=b, carry=carry, old=old, round=len(sums), sums=list(sums)))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def getSum(self, a: int, b: int) -> int:
            mask = 0xFFFFFFFF
            rec('start', a, b)
            while b & mask:
                sums.append((a, b))                             # display only
                carry = (a & b) << 1
                rec('carry', a, b, carry)
                old = a                                         # display only
                a ^= b
                rec('xor', a, b, carry, old)
                b = carry
                rec('move', a, b)
            try:                                                # so the step is tied to the return line
                return a if b == 0 else a & mask
            finally:
                sums.append((a, b))                             # display only
                rec('done', a, b)

    assert Solution().getSum(a, b) == a + b
    assert all(x + y == a + b for x, y in sums)
    return events


def words(e, total, notes):
    k, a, b, n = e['kind'], e['a'], e['b'], e['round']
    note = (notes or {}).get(k if k in ('start', 'done') else (k, n))
    if k == 'start':
        return (f"Add {a} and {b} without using plus. Write both of them in binary.",
                note or "Adding is two jobs: add each column, and take care of the carries. We do them one at a time.", KEY if note else STEP)
    if k == 'carry':
        if e['carry'] == 0:
            return "No column has two 1s, so nothing carries.", note or "This is the last round.", KEY if note else STEP
        return ("Find the columns where both have a 1. Those carry, one place to the left.",
                note or f"The carries on their own are worth {e['carry']}. We save them for later.", KEY if note else STEP)
    if k == 'xor':
        return ("Now add every column and forget the carries.",
                note or f"Where the bits are different we get a 1, and where they're the same a 0. That turns {e['old']} into {a}.", KEY if note else STEP)
    if k == 'move':
        if b == 0:
            return f"There are no carries, so there's nothing left to add to {a}.", note or "The loop stops here.", KEY if note else 1.4
        return (f"The carries become the second number. {a} and {b} still add up to {total}.",
                note or "The two numbers changed, but their sum didn't. So we can do the same thing again.", KEY if note or n == 1 else STEP)
    rounds = n - 1
    return (f"The answer is {total}, after {rounds} round{'' if rounds == 1 else 's'}.",
            note.format(n=rounds) if note else "We never used a plus. Each round only moved the carries, until there were none left.", END)


def build(pair, subtitle, notes=None):
    a0, b0 = pair
    total = a0 + b0
    events = trace(a0, b0)
    seen = [x for e in events for x in (e['a'], e['b'], e['carry'] or 0)]
    width = max(4, max(x.bit_length() for x in seen))
    minus = min(seen) < 0
    if minus:                                               # one more column for the endless 1s (or 0s) on the left
        width += 1
    assert all(-(1 << width - 1) <= x < 1 << width for x in seen)
    bits = lambda x: [x >> (width - 1 - c) & 1 for c in range(width)]
    heads = [str(1 << (width - 1 - c)) for c in range(width)]
    if minus:
        heads[0] = '...'
    sc = Scene('#371 Sum of Two Integers: carry separately', subtitle, side_width=250)
    legend = [(ACTIVE, 'both have a 1'), (style('good')[1], 'added, no carries'), (style('window')[1], 'carries')]
    for e in events:
        k, a, b = e['kind'], e['a'], e['b']
        values, st = [bits(a), bits(b)], {}
        both = (e['old'] if k == 'xor' else a) & b
        for c in range(width):
            here = both >> (width - 1 - c) & 1
            if k == 'carry' and here:
                st[0, c] = st[1, c] = 'active'
            if k == 'xor':
                st[0, c], st[1, c] = 'good' if values[0][c] else 'plain', 'muted'
            if k == 'move' and values[1][c]:
                st[1, c] = 'window'
            if k == 'done':
                st[0, c], st[1, c] = 'good' if values[0][c] else 'plain', 'muted'
        carry = e['carry']
        values.append([''] * width if carry is None else bits(carry))
        for c in range(width):
            st[2, c] = 'muted' if carry is None else 'window' if values[2][c] else 'plain'
        rows = [('start' if q == 0 else f'round {q}', f'{x} and {y}', 'good' if y == 0 else None)
                for q, (x, y) in enumerate(e['sums'] + ([(a, b)] if k in ('start', 'move') else []))]
        cap, sub, hold = words(e, total, notes)
        sc.frame([DPTableView(values, row_labels=['a', 'b', 'carry'], col_labels=heads, styles=st, max_cell=62)], cap, sub, hold,
                 side=MapView(rows, f'They always add up to {total}', headers=('when', 'a and b')),
                 counters={'round': min(e['round'], len(e['sums']) - (k == 'done'))}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for pair, want in SAMPLES:                                 # both shortcuts pass both samples
        assert sum(pair) == one_round(*pair) == forget_sign(*pair) == want
    assert sum(HARD_CHAIN) == 193 and one_round(*HARD_CHAIN) == 189
    assert sum(HARD_SIGN) == -32 and forget_sign(*HARD_SIGN) == 4294967264
    return [
        (build(HARD_CHAIN, 'Hard example: 107 and 86. One carry causes the next.', NOTES_CHAIN),
         "The carries here cause new carries, again and again. Doing a single round passes both samples, but here it gives 189. The "
         "answer is 193."),
        (build(HARD_SIGN, 'Hard example: -45 and 13. A negative number has 1s all the way to the left.', NOTES_SIGN),
         "One number is negative, and so is the answer. Keeping 32 bits and forgetting the sign passes both samples, but here it gives "
         "4294967264. The answer is -32."),
    ]


def main():
    args = cli()
    sc = build(PAIR, 'a = 2, b = 3. No plus and no minus allowed.')
    finish(sc, 371, "Watch the two numbers change while their sum stays the same: 2 and 3, then 1 and 4, then 5 and 0.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
