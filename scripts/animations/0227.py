#!/usr/bin/env python3
"""#227 Basic Calculator II: plus and minus wait on a stack, times and divide act on its top at once.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import re
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLE = ' 3+5 / 2 '                                   # LeetCode example 3: 5
SAMPLES = [('3+2*2', 7), (' 3/2 ', 1), (SAMPLE, 5)]

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# Notes are keyed by (kind, position); they replace the second caption line and hold the frame.
# 1) Python's // on a negative number.
HARD_FLOOR = '15-7/2-3/4+2*5'
NOTES_FLOOR = {
    ('push', 4): "The minus is stored inside the number. So the next division starts from a negative 7.",
    ('fold', 6): "Minus 7 over 2 is minus 3.5. Throw away the half and you get minus 3. Python's // would go down to minus 4.",
    ('fold', 10): "Minus 3 over 4 is minus 0.75, so nothing is left. Python's // would say minus 1.",
    ('end', None): "No sample divides a negative number. With // they all pass, but here each division is one too low, and you'd get 20.",
}
# 2) Doing all the multiplications first, then the divisions.
HARD_ORDER = '20-9/4*2+8/3*3'
NOTES_ORDER = {
    ('fold', 6): "The division comes first because it's written first. Minus 9 over 4 is minus 2, and the rest is thrown away right here.",
    ('fold', 8): "Now times 2, on what's left. Work out 4 times 2 first, and you'd have 9 over 8, which is 1.",
    ('fold', 12): "The same again: 8 over 3 is 2.",
    ('fold', 13): "2 times 3 is 6. With the multiplication first, it would be 8 over 9, which is 0.",
    ('end', None): "Times doesn't beat divide. They're equals, read from left to right. Do every times first, and you'd get 19.",
}


def spelled(v):
    return f'minus {-v}' if v < 0 else str(v)


def floor_division(s):
    """First attempt 1: the same code with // for the division."""
    stack, num, op = [], 0, '+'
    for i, c in enumerate(s):
        if c.isdigit():
            num = num * 10 + int(c)
        if (not c.isdigit() and c != ' ') or i == len(s) - 1:
            if op in '+-':
                stack.append(num if op == '+' else -num)
            else:
                stack.append(stack.pop() * num if op == '*' else stack.pop() // num)
            op, num = c, 0
    return sum(stack)


def times_first(s):
    """First attempt 2: one pass for *, one for /, one for + and -."""
    parts = re.findall(r'\d+|[-+*/]', s)
    for ops in ('*', '/', '+-'):
        out = [parts[0]]
        for op, n in zip(parts[1::2], parts[2::2]):
            if op in ops:
                a, b = int(out.pop()), int(n)
                out.append(str(a * b if op == '*' else int(a / b) if op == '/' else a + b if op == '+' else a - b))
            else:
                out += [op, n]
        parts = out
    return int(parts[0])


def plain_solution(s):
    """An independent check: split into terms at + and -, and work each one out from the left."""
    total = 0
    for sign, term in re.findall(r'([+-]?)([\d*/]+)', s.replace(' ', '')):
        value = None
        for op, n in re.findall(r'([*/]?)(\d+)', term):
            value = int(n) if value is None else value * int(n) if op == '*' else value // int(n)
        total += -value if sign == '-' else value
    return total


def trace(s):
    events, at = [], [None]

    def rec(kind, stack, num, op, **kw):
        events.append(dict(kind=kind, i=at[0], stack=stack[:], num=num, op=op, **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def calculate(self, s: str) -> int:
            stack = []
            num = 0
            op = '+'
            rec('start', stack, num, op)
            for i, c in enumerate(s):
                at[0] = i
                if c.isdigit():
                    num = num * 10 + int(c)
                    rec('digit', stack, num, op)
                if (not c.isdigit() and c != ' ') or i == len(s) - 1:
                    top = stack[-1] if stack else None      # display only
                    if op == '+':
                        stack.append(num)
                        rec('push', stack, num, op)
                    elif op == '-':
                        stack.append(-num)
                        rec('push', stack, num, op)
                    elif op == '*':
                        stack.append(stack.pop() * num)
                        rec('fold', stack, num, op, top=top)
                    elif op == '/':
                        stack.append(int(stack.pop() / num))
                        rec('fold', stack, num, op, top=top)
                    op = c
                    if i < len(s) - 1:
                        rec('next', stack, num, op)
                    num = 0
                elif c == ' ':
                    rec('space', stack, num, op)
            at[0] = None
            try:
                return sum(stack)
            finally:
                rec('end', stack, num, op, answer=sum(stack))

    got = Solution().calculate(s)
    assert got == plain_solution(s)
    return events


class Row(View):
    """Two views side by side."""

    def __init__(self, left, right, split=0.5):
        self.left, self.right, self.split = left, right, split

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        mid = x0 + (x1 - x0) * self.split
        self.left.draw(p, (x0, y0, mid - 12, y1))
        self.right.draw(p, (mid + 12, y0, x1, y1))
        self.used = max(self.left.used, self.right.used)


class Column(View):
    """Views on top of each other."""

    def __init__(self, *views):
        self.views = list(views)

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        y = y0
        for v in self.views:
            v.draw(p, (x0, y, x1, y1))
            y += v.used + 22
        self.used = y - y0 - 22


NAMES = {'+': 'plus', '-': 'minus', '*': 'times', '/': 'divide'}


def words(e, s, notes):
    k, i, op, n = e['kind'], e['i'], e['op'], e['num']
    note, own = (notes or {}).get((k, i)), notes is None
    last = i == len(s) - 1
    if k == 'start':
        return ("Read the sum one character at a time. op is the operator in front of the number we're reading.",
                "The first number has nothing in front of it, so pretend there's a plus.", STEP)
    if k == 'digit':
        return f"A digit. The number so far is {n}.", note or '', KEY if note else QUICK * 1.8
    if k == 'space':
        return "A space. Skip it.", '', QUICK * 1.4
    if k == 'next':
        return f"Remember the {NAMES[op]}. It belongs to the number that comes next.", note or '', KEY if note else STEP * 0.8
    if k == 'end':
        return (f"Only plus and minus are left. Add up the stack: {e['answer']}.",
                note or "Every character was read once, and every number went on the stack once: O(n) time.", END)
    why = "That was the last character, so" if last else f"The {NAMES[s[i]]} ends the number, so"
    if k == 'push':
        sub = note or (f"The next operator is a {NAMES[s[i]]}, and it's going to need this number. So don't add it to anything yet." if not last and s[i] in '*/' else
                       "It can wait there until the end.")
        return f"{why} deal with {n}. In front of it was a {NAMES[op]}: put {spelled(e['stack'][-1])} on the stack.", sub, KEY if note or (own and not last and s[i] in '*/') else STEP
    r = e['stack'][-1]
    verb = 'times' if op == '*' else 'divided by'
    cap = f"{why} deal with {n}. Take {spelled(e['top'])} off the stack. {spelled(e['top']).capitalize()} {verb} {n} is {spelled(r)}."
    sub = note or ("Division throws away what's left over, so 2.5 becomes 2. The 3 underneath isn't touched." if own else
                   "Times and divide always work on the top of the stack, straight away.")
    return cap, sub, KEY if note or own else STEP


def build(s, subtitle, notes=None):
    sc = Scene('#227 Basic Calculator II: times and divide don\'t wait', subtitle)
    legend = [(ACTIVE, 'being read'), (style('window')[1], 'the number and its operator'), (style('good')[1], 'just worked out')]
    for e in trace(s):
        k, i = e['kind'], e['i']
        styles = {j: 'muted' for j in range(len(s)) if i is None or j < i}
        if k == 'start':
            styles = {}
        if k in ('digit', 'push', 'fold') and i is not None:
            j = i if s[i].isdigit() else i - 1             # the number being read, and the operator before it
            while j >= 0 and not s[j].isdigit():
                j -= 1
            while j >= 0 and s[j].isdigit():
                styles[j] = 'window'
                j -= 1
            while j >= 0 and s[j] == ' ':
                j -= 1
            if j >= 0:
                styles[j] = 'window'
        if i is not None:
            styles[i] = 'active'
        hot = {'digit': [1], 'next': [0], 'push': [0, 1], 'fold': [0, 1]}.get(k, [])
        op = e['op'] if k != 'end' else ''
        vals = DPTableView([[op, e['num']]], col_labels=['op', 'num'], styles={(0, c): 'active' for c in hot},
                           max_cell=74, gap=14, font=24)
        terms = [f'{v}' if j == 0 else f"{'+' if v >= 0 else '-'} {abs(v)}" for j, v in enumerate(e['stack'])]
        line = ' '.join(terms) or '(nothing)'
        if k == 'end':
            line = (f"{line} = {e['answer']}", 'good')
        items = [str(v) for v in e['stack']]
        if k in ('push', 'fold'):
            items[-1] = (items[-1], 'good')
        cap, sub, hold = words(e, s, notes)
        sc.frame([ArrayView(list(s), styles=styles, pointers={'c': i} if i is not None else {}, indices=False),
                  Row(Column(vals, TextView([line], title='left to add up', size=19)),
                      StackView(items, 'Stack', empty='(empty)'), split=0.64)],
                 cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                    # both first attempts pass all three samples
        assert floor_division(s) == times_first(s) == trace(s)[-1]['answer'] == want
    assert trace(HARD_FLOOR)[-1]['answer'] == 22 and floor_division(HARD_FLOOR) == 20
    assert trace(HARD_ORDER)[-1]['answer'] == 22 and times_first(HARD_ORDER) == 19
    return [
        (build(HARD_FLOOR, f'Hard example: s = "{HARD_FLOOR}", which divides negative numbers. Answer 22.', NOTES_FLOOR),
         "Two of the divisions have a minus in front. Use Python's // and all three samples pass, but it rounds down where the "
         "question wants rounding towards zero, and you'd get 20. The answer is 22."),
        (build(HARD_ORDER, f'Hard example: s = "{HARD_ORDER}", with a divide before a times. Answer 22.', NOTES_ORDER),
         "Here a divide comes before a times, twice. Work out every times first and all three samples pass, but here you'd get 19. "
         "The answer is 22."),
    ]


def main():
    args = cli()
    sc = build(SAMPLE, f's = "{SAMPLE}", with spaces at both ends')
    finish(sc, 227, "Watch the 5: it goes on the stack and isn't added to the 3, because a divide is coming and needs it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
