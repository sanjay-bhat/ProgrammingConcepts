#!/usr/bin/env python3
"""#1067 Digit Count in Range: watch one position at a time, like one wheel of a mileage counter.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (3, 100, 250)                                            # LeetCode example 2
SAMPLES = [((1, 1, 13), 6), (MAIN, 35)]
NAMES = ['ones', 'tens', 'hundreds', 'thousands']

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (kind, n, position) or by kind alone, and hold the frame.
# 1) A 0 is counted like any other digit.
HARD_ZERO = (0, 1, 105)
NOTES_ZERO = {
    'start': "None of LeetCode's examples asks for a 0. And a 0 behaves differently from all other digits.",
    ('zero', 105, 1): "Without this step, the numbers from 0 to 9 would count as 00 to 09. That's ten zeros nobody writes.",
    ('past', 105, 2): "Without the correction, this position alone would add 100 zeros, for 000 to 099.",
    'done': "Count the 0 like any other digit, and you'd return 127.",
}
# 2) When the wheel shows d right now, only the started round is counted.
HARD_EQUAL = (5, 1, 257)
NOTES_EQUAL = {
    'start': "The 5 comes up in 257 itself, at the tens. So the tens stop in the middle of a block.",
    ('equal', 257, 1): "It's easy to add only the 8 and forget the two full rounds before it, 50 to 59 and 150 to 159.",
    'done': "Forget the full rounds at the tens, and you'd return 34.",
}


def by_writing(d, low, high):
    """The slow, certain answer: write every number and count."""
    return sum(str(x).count(str(d)) for x in range(low, high + 1))


def with_slip(d, low, high, zero_like_others=False, forget_rounds=False):
    """The same formula with one of the two slips switched on."""
    def count(n):
        result, factor = 0, 1
        while factor <= n:
            hi, digit, lo = n // factor // 10, n // factor % 10, n % factor
            if d == 0 and not zero_like_others:
                hi -= 1
            if digit == d:
                result += (0 if forget_rounds else hi * factor) + lo + 1
            else:
                result += (hi + (digit > d)) * factor
            factor *= 10
        return result
    return count(high) - count(low - 1)


def trace(d, low, high):
    events = []
    st = {'n': high, 'rows': [], 'totals': []}

    def rec(kind, **kw):
        events.append(dict(kind=kind, n=st['n'], rows=[dict(r) for r in st['rows']], totals=list(st['totals']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def digitCountInRange(self, d: int, low: int, high: int) -> int:
            def count(n: int) -> int:
                st.update(n=n, rows=[])
                if n < 0:
                    return 0
                result, factor = 0, 1
                rec('begin')
                while factor <= n:
                    hi, lo = divmod(n, factor)
                    digit = hi % 10
                    hi //= 10
                    row = dict(factor=factor, left=hi, digit=digit, lo=lo, hi=hi, more=None, add=None)
                    st['rows'].append(row)
                    rec('cut')
                    if d == 0:
                        hi -= 1
                        row['hi'] = hi
                        rec('zero')
                    before = result
                    if digit > d:
                        result += (hi + 1) * factor
                        row.update(more=factor, add=result - before)
                        rec('past')
                    elif digit == d:
                        result += hi * factor + lo + 1
                        row.update(more=lo + 1, add=result - before)
                        rec('equal')
                    else:
                        result += hi * factor
                        row.update(more=0, add=result - before)
                        rec('before')
                    factor *= 10
                st['totals'].append((n, result))
                rec('sum')
                return result

            rec('start')
            ans = count(high) - count(low - 1)
            rec('done', ans=ans)
            return ans

    assert Solution().digitCountInRange(d, low, high) == by_writing(d, low, high)
    return events


def blocks(d, r, n):
    """The stretches of numbers in which this position shows d, as (first, last)."""
    f, out = r['factor'], []
    start = d * f + (10 * f if d == 0 else 0)
    while start <= n:
        out.append((start, min(start + f - 1, n)))
        start += 10 * f
    return out


def words(e, d, low, high, notes, seen):
    kind, n, r = e['kind'], e['n'], (e['rows'] or [None])[-1]
    pos = len(e['rows']) - 1
    note = (notes or {}).get(kind) or (notes or {}).get((kind, n, pos), '')
    first = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return (f"How often is the digit {d} written, from {low} to {high}?",
                note or "We never look at the numbers one by one. We look at one position at a time.", KEY if note else 2.8)
    if kind == 'begin':
        if n == high:
            return f"First, count all the {d}s from the start up to {n}.", "Then take off everything below " + str(low) + ".", 2.4
        if n == 0:
            return "Now everything below 1. There's nothing there.", '', STEP
        return f"Now the same for everything below {low}, so up to {n}.", "That's in the first count, too, and has to go.", 2.4
    name = NAMES[pos] if pos >= 0 else ''
    if kind == 'cut':
        f, h = r['factor'], r['left']
        why = f"On the left is a {h}, so the {name} have gone round {h} time{'' if h == 1 else 's'}, from 0 to 9." if h else "Nothing is on the left, so there's no full round yet."
        return f"Look at the {name} of {n}. There's a {r['digit']}.", why, 2.6 if first else 1.8
    if kind == 'zero':
        return "We're counting zeros, and no number starts with one. So the first round doesn't count.", note or f"That makes it {r['hi']} full round{'' if r['hi'] == 1 else 's'}.", KEY if note or first else 1.8
    f = r['factor'] if r else 0
    sums = '' if not r else f"{r['hi']} times {f}" if r['hi'] >= 0 else 'minus one round'
    if kind == 'past':
        blk = f"another {f}" if f > 1 else 'one more'
        return (f"{r['digit']} is past the {d}. So the started round has shown it, too: {blk}.",
                note or f"{sums}, plus {f}, is {r['add']}.", KEY if note or first else 2.0)
    if kind == 'equal':
        return (f"It shows the {d} right now, from {n - r['lo']} to {n}. That's {r['lo'] + 1} number{'' if r['lo'] == 0 else 's'}, so {r['lo']} plus 1.",
                note or f"{sums}, plus {r['more']}, is {r['add']}.", KEY)
    if kind == 'before':
        return (f"{r['digit']} hasn't got to the {d} yet. So the started round adds nothing.",
                note or f"{sums} is {r['add']}.", KEY if note or first else 2.0)
    if kind == 'sum':
        t = e['totals'][-1][1]
        if n == 0:
            return "So there's nothing to take off.", '', STEP
        adds = ' plus '.join(str(x['add']) for x in e['rows'])
        return f"Up to {n}, the {d} is written {t} time{'' if t == 1 else 's'}.", f"{adds} is {t}." if len(e['rows']) > 1 else '', 2.2
    a, b = e['totals'][0][1], e['totals'][1][1]
    return f"{a} minus {b} is {e['ans']}.", note or f"{high - low + 1} numbers, and we only looked at the digits of two.", END


def build(case, subtitle, notes=None):
    d, low, high = case
    sc = Scene('#1067 Digit Count in Range: one position at a time', subtitle, side_width=230)
    legend = [(style('window')[1], 'left: full rounds'), (ACTIVE, 'this position'), (style('gold')[1], 'right of it')]
    seen = set()
    for e in trace(d, low, high):
        kind, n, rows = e['kind'], e['n'], e['rows']
        now = rows[-1] if rows and kind not in ('sum', 'done') else None
        if kind in ('start', 'done'):
            main = [TextView([f'{low} to {high}'], title='The range', size=26), TextView([f'{d}'], title='The digit', size=26)]
            if kind == 'done':
                main.append(TextView([f"{e['totals'][0][1]} - {e['totals'][1][1]} = {e['ans']}"], title='The answer', size=26))
        else:
            s = str(n)
            at = len(s) - len(rows) if now else None
            st = {i: 'plain' if at is None else 'window' if i < at else 'active' if i == at else 'gold' for i in range(len(s))}
            main = [ArrayView(list(s), st, pointers={NAMES[len(rows) - 1]: at} if now else {}, title='n =', indices=False, cell=48)]
            if now:
                b = blocks(d, now, n)
                show = [f'{x}' if x == y and now['factor'] == 1 else f'{x} to {y}' for x, y in b]
                cut = 7 if now['factor'] == 1 else 4
                if len(show) > cut:
                    show = show[:cut - 2] + ['...'] + show[-1:]
                chips = [(x, 'good') for x in show]
                if b and kind == 'equal':
                    chips[-1] = (show[-1], 'active')
                main.append(ChipsView(chips, title=f'Numbers with a {d} there', empty='(none)', size=14))
            if rows:
                last = len(rows) - 1
                vals = [[x['hi'], x['factor'], x['more'], x['add']] for x in rows]
                cst = {(r, 3): 'good' for r in range(len(rows)) if rows[r]['add'] is not None}
                if now:
                    cst.update({(last, 0): 'window', (last, 1): 'window'})
                    if now['more'] is not None:
                        cst[(last, 2)] = 'active'
                main.append(DPTableView(vals, row_labels=NAMES[:len(rows)], col_labels=['rounds', 'each', 'started', 'adds'], styles=cst, max_cell=42, gap=18, font=16))
        cap, sub, hold = words(e, d, low, high, notes, seen)
        side = [(f'up to {x}', t, 'good' if i == 0 else 'bad') for i, (x, t) in enumerate(e['totals'])]
        sc.frame(main, cap, sub, hold, side=MapView(side, f'How many {d}s', headers=('numbers', 'count'), empty='(not known yet)'),
                 counters={'digit': d}, legend=legend if now else None)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_writing(*case) == with_slip(*case) == with_slip(*case, zero_like_others=True) == with_slip(*case, forget_rounds=True) == want
    assert by_writing(*HARD_ZERO) == 16 and with_slip(*HARD_ZERO, zero_like_others=True) == 127
    assert by_writing(*HARD_EQUAL) == 54 and with_slip(*HARD_EQUAL, forget_rounds=True) == 34
    return [
        (build(HARD_ZERO, 'Hard example: d = 0, low = 1, high = 105. Zeros at the front are never written. Answer: 16.', NOTES_ZERO),
         "LeetCode's examples ask for a 1 and a 3, so a formula that treats the 0 like any other digit passes them. For zeros, it also counts 00 to 09 and 000 to 099, "
         "and nobody writes numbers like that. From 1 to 105, it returns 127. The answer is 16."),
        (build(HARD_EQUAL, 'Hard example: d = 5, low = 1, high = 257. The tens stop in the middle of a block. Answer: 54.', NOTES_EQUAL),
         "When a position shows the digit right now, it's easy to add only what the started round has so far, and forget the full rounds before it. "
         "LeetCode's examples don't catch that. Here, the tens would add 8 and not 28. That version returns 34. The answer is 54."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'd = 3, low = 100, high = 250')
    assert trace(*MAIN)[-1]['ans'] == 35
    finish(sc, 1067, "Watch the started round: what it adds depends only on whether this position is before the digit, past it, or showing it right now.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
