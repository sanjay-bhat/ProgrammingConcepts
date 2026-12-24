#!/usr/bin/env python3
"""#150 Evaluate Reverse Polish Notation: a pile of numbers that wait for an operator.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ['4', '13', '5', '/', '+']                                # LeetCode example 2
LONG = ['10', '6', '9', '3', '+', '-11', '*', '/', '*', '17', '+', '5', '+']
SAMPLES = [(['2', '1', '+', '3', '*'], 9), (MAIN, 6), (LONG, 22)]

# Hard examples (interactive page only).
# Notes are keyed by (kind of step, index of the token), or by the kind alone, and hold the frame.
# 1) Rounding down, and not toward zero. LeetCode's third example catches this one, the first two don't.
HARD_ROUND = ['7', '-2', '/', '3', '-']
NOTES_ROUND = {
    'start': "Minus 2 starts with a minus sign, but it's a number. The minus at the end is an operator.",
    ('push', 1): "Compare the whole token, and not just its first character.",
    ('push back', 2): "Rounding down would give minus 4. That's what Python's double slash does.",
    'done': "Use Python's double slash for the division, and you'd return -7.",
}
# 2) The two numbers swapped, but only for the division. All of LeetCode's examples pass, because none of them subtracts.
HARD_SWAP = ['5', '1', '2', '+', '4', '*', '+', '3', '-']
NOTES_SWAP = {
    'start': "Written the usual way, this is 5 + (1 + 2) * 4 - 3. Here it works without brackets.",
    ('take', 5): "The result of the plus was put back, so it can be used right away.",
    ('take', 8): "3 is on top, so it's the right side: 17 minus 3, and not 3 minus 17.",
    'done': "Swap the two numbers in the subtraction, and you'd return -14.",
}


def by_rewriting(tokens):
    """The slow, certain answer: replace the first operator and its two numbers, and start over."""
    t = list(tokens)
    while len(t) > 1:
        i = next(k for k, x in enumerate(t) if x in ('+', '-', '*', '/'))
        a, b = int(t[i - 2]), int(t[i - 1])
        if t[i] == '/':
            r = abs(a) // abs(b) * (1 if (a < 0) == (b < 0) else -1)
        else:
            r = a + b if t[i] == '+' else a - b if t[i] == '-' else a * b
        t[i - 2:i + 1] = [str(r)]
    return int(t[0])


def first_attempt(tokens, floor=False, swap_minus=False):
    """The same stack, but it rounds down, or subtracts the wrong way round."""
    stack = []
    for x in tokens:
        if x in ('+', '-', '*', '/'):
            b, a = stack.pop(), stack.pop()
            stack.append(a + b if x == '+' else a * b if x == '*' else (b - a if swap_minus else a - b) if x == '-'
                         else a // b if floor else math.trunc(a / b))
        else:
            stack.append(int(x))
    return stack[-1]


def trace(tokens):
    events = []
    want = by_rewriting(tokens)
    st = dict(stack=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, stack=list(st['stack']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def evalRPN(self, tokens):
            stack = []
            st['stack'] = stack                                  # display only
            rec('start')
            ops = {
                '+': lambda a, b: a + b,
                '-': lambda a, b: a - b,
                '*': lambda a, b: a * b,
                '/': lambda a, b: math.trunc(a / b)
            }
            i = -1                                               # display only
            for token in tokens:
                i += 1                                           # display only
                if token in ops:
                    b, a = stack.pop(), stack.pop()
                    rec('take', i=i, a=a, b=b, op=token)
                    stack.append(ops[token](a, b))
                    rec('push back', i=i, a=a, b=b, op=token)
                else:
                    stack.append(int(token))
                    rec('push', i=i)
            rec('done')
            return stack[-1]

    assert Solution().evalRPN(tokens) == want
    return events


NAMES = {'+': 'plus', '-': 'minus', '*': 'times', '/': 'divided by'}


def said(x):
    return f'minus {-x}' if x < 0 else str(x)


def words(e, tokens, note):
    k = e['kind']
    if k == 'start':
        return ("Read from left to right. Each operator comes after its two numbers.",
                note or "A number can't do anything on its own. It goes onto the stack and waits.", KEY)
    if k == 'done':
        return f"One number is left on the stack. The answer is {said(e['stack'][-1])}.", note or "Each token was looked at once.", END
    if k == 'push':
        return f"{said(e['stack'][-1]).capitalize()} is a number. Put it on the stack.", note, KEY if note else STEP
    a, b, op = e['a'], e['b'], e['op']
    if k == 'take':
        return (f"An operator. Take two numbers off: {said(b)} first, then {said(a)}.",
                note or (f"The first one off is the right side: {said(a)} {NAMES[op]} {said(b)}." if op in '/-' else
                         f"That's {said(a)} {NAMES[op]} {said(b)}. The order doesn't matter here."), KEY if note or op in '/-' else STEP)
    r = e['stack'][-1]
    if op == '/' and a % b:
        exact = '' if round(a / b, 2) == a / b else 'about '
        return (f"{said(a).capitalize()} {NAMES[op]} {said(b)} is {exact}{'minus ' if a / b < 0 else ''}{abs(a / b):.3g}. Drop the part after the point: {said(r)}.",
                note or "The result goes back onto the stack.", KEY)
    return f"{said(a).capitalize()} {NAMES[op]} {said(b)} is {said(r)}. Put the result back.", note or "It's waiting now, like any other number.", KEY if note else STEP


def build(tokens, subtitle, notes=None):
    sc = Scene('#150 Reverse Polish Notation: numbers wait for an operator', subtitle, side_width=240)
    notes = notes or {}
    legend = [(ACTIVE, 'this token'), (style('window')[1], 'waiting'), (style('good')[1], 'result')]
    for e in trace(tokens):
        k, i = e['kind'], e.get('i')
        note = notes.get((k, i), notes.get(k, ''))
        cells = {x: 'muted' for x in range(i if i is not None else len(tokens) if k == 'done' else 0)}
        if i is not None:
            cells[i] = 'active'
        items = [(str(x), 'window') for x in e['stack']]
        if k in ('push back', 'done'):
            items[-1] = (items[-1][0], 'good')
        main = [ArrayView(tokens, cells, {'here': i} if i is not None else {}, title='tokens', indices=False)]
        if k in ('take', 'push back'):
            shown = lambda x: str(x) if x >= 0 else f'({x})'
            line = f"{e['a']} {e['op']} {shown(e['b'])} = " + ('?' if k == 'take' else str(e['stack'][-1]))
            main.append(TextView([(line, 'active' if k == 'take' else 'good')], title='left, operator, right', size=26))
        cap, sub, hold = words(e, tokens, note)
        sc.frame(main, cap, sub, hold, side=StackView(items, 'Stack', 'numbers that wait'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for t, want in SAMPLES:
        assert by_rewriting(t) == first_attempt(t, swap_minus=True) == want
    assert [first_attempt(t, floor=True) for t, _ in SAMPLES] == [9, 6, 12]     # the third example catches it
    assert by_rewriting(HARD_ROUND) == -6 and first_attempt(HARD_ROUND, floor=True) == -7
    assert by_rewriting(HARD_SWAP) == 14 and first_attempt(HARD_SWAP, swap_minus=True) == -14
    return [
        (build(HARD_ROUND, 'Hard example: 7 divided by -2, minus 3. Answer: -6.', NOTES_ROUND),
         "In Python, the double slash is the usual way to divide whole numbers. It rounds down, so it turns -3.5 into -4. That goes well for positive "
         "numbers, and for LeetCode's first two examples. Here you'd return -7. The problem wants the part after the point dropped, so the answer is -6."),
        (build(HARD_SWAP, 'Hard example: 5 1 2 + 4 * + 3 -. A result is used again, and then a minus. Answer: 14.', NOTES_SWAP),
         "The first number off the stack is the right side. Get that wrong for the minus, and all three of LeetCode's examples still pass, because none of "
         "them subtracts. Here you'd compute 3 minus 17 and return -14. It's 17 minus 3, so the answer is 14."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: tokens = ["4","13","5","/","+"]')
    finish(sc, 150, "Watch the division: 5 comes off the stack first, so it's the right side. It's 13 divided by 5, not 5 divided by 13.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
