#!/usr/bin/env python3
"""#224 Basic Calculator: an open bracket puts the sum so far on hold, a closed one picks it up again.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLE = '(1+(4+5+2)-3)+(6+8)'                         # LeetCode example 3: 23
SAMPLES = [('1 + 1', 2), (' 2-1 + 2 ', 3), (SAMPLE, 23)]

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# Notes are keyed by (kind, position); they replace the second caption line and hold the frame.
# 1) Leaving the brackets out and adding from left to right.
HARD_FLAT = '9-(5-2)-(3+1)'
NOTES_FLAT = {
    ('open', 2): "There's a minus in front of this bracket. It goes on the stack too, because it applies to everything inside.",
    ('join', 6): "The bracket is worth 3, and the saved minus turns it into minus 3. Without brackets, the 2 would have been taken off.",
    ('join', 12): "The same again: 3 + 1 is worked out first, and then all of it is taken away.",
    ('end', None): "None of the samples has a minus in front of a bracket. Ignore the brackets and they all pass, but here you'd get 0.",
}
# 2) Keeping one "we're inside a minus" flag, and clearing it at every closing bracket.
HARD_FLAG = '8-(6-(4-1)+2)'
NOTES_FLAG = {
    ('open', 2): "First minus in front of a bracket. The 8 waits, and so does the minus.",
    ('open', 5): "Second one, inside the first. Now two sums and two minuses are waiting, and they have to come back in reverse order.",
    ('join', 9): "Only the inner bracket is finished. The 8 and its minus are still waiting underneath.",
    ('plus', 10): "We're still inside the outer minus. A single flag would have been cleared by the bracket that just closed.",
    ('join', 12): "Now the outer minus gets its turn, and it applies to the whole 5.",
    ('end', None): "With one flag in place of a stack, the last 2 would be added and not taken away. You'd get 7.",
}


def no_brackets(s):
    """First attempt 1: skip the brackets."""
    result, num, sign = 0, 0, 1
    for c in s:
        if c.isdigit():
            num = num * 10 + int(c)
        elif c in '+-':
            result, num, sign = result + sign * num, 0, 1 if c == '+' else -1
    return result + sign * num


def one_flag(s):
    """First attempt 2: one flag for 'inside a minus', switched off by any closing bracket."""
    result, num, sign, flag = 0, 0, 1, 1
    for c in s:
        if c.isdigit():
            num = num * 10 + int(c)
        elif c in '+-':
            result, num, sign = result + flag * sign * num, 0, 1 if c == '+' else -1
        elif c == '(':
            flag, sign = flag * sign, 1
        elif c == ')':
            result, num, sign, flag = result + flag * sign * num, 0, 1, 1
    return result + flag * sign * num


def trace(s):
    events, at = [], [None]

    def rec(kind, stack, result, num, sign, **kw):
        events.append(dict(kind=kind, i=at[0], stack=stack[:], result=result, num=num, sign=sign, **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def calculate(self, s: str) -> int:
            stack = []
            result, num, sign = 0, 0, 1
            rec('start', stack, result, num, sign)
            for i, c in enumerate(s):                      # the notebook has no i; it's only for drawing
                at[0] = i
                was = (result, num, sign)                  # display only
                if c.isdigit():
                    num = num * 10 + int(c)
                    rec('digit', stack, result, num, sign)
                elif c == '+':
                    result += sign * num
                    num = 0
                    sign = 1
                    rec('plus', stack, result, num, sign, was=was)
                elif c == '-':
                    result += sign * num
                    num = 0
                    sign = -1
                    rec('minus', stack, result, num, sign, was=was)
                elif c == '(':
                    stack.append(result)
                    stack.append(sign)
                    rec('open', stack, result, num, sign, was=was)
                    result = 0
                    sign = 1
                    rec('fresh', stack, result, num, sign)
                elif c == ')':
                    result += sign * num
                    rec('close', stack, result, num, sign, was=was)
                    num = 0
                    inside, held = result, stack[-2:]      # display only
                    result *= stack.pop()
                    result += stack.pop()
                    rec('join', stack, result, num, sign, inside=inside, held=held)
            at[0] = None
            try:
                return result + sign * num
            finally:
                rec('end', stack, result + sign * num, num, sign, was=(result, num, sign))

    got = Solution().calculate(s)
    assert got == eval(s.strip()) == events[-1]['result']  # the strings are the constants above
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


def signed(v):
    return f'+{v}' if v >= 0 else str(v)


def words(e, s, notes):
    k, i = e['kind'], e['i']
    note, own = (notes or {}).get((k, i)), notes is None
    if k == 'start':
        return ("Read the sum one character at a time, and keep three things: result, sign and num.",
                "result is the total so far, num is the number being read, and sign says whether to add it or take it away.", STEP)
    if k == 'digit':
        return f"A digit. The number so far is {e['num']}.", note or '', KEY if note else QUICK * 1.6
    if k in ('plus', 'minus'):
        r, n, g = e['was']
        did = f"{'Add' if g > 0 else 'Take away'} the {n} we were holding, so result is {e['result']}." if n else "No number is waiting."
        nxt = "The next number gets added." if k == 'plus' else "The next number gets taken away."
        return f"A {k}. {did}", note or nxt, KEY if note else STEP * 0.8
    if k == 'open':
        r, n, g = e['was']
        cap = f"An open bracket. Put the result, {r}, and the sign in front, {'plus' if g > 0 else 'minus'}, on the stack."
        sub = note or "They wait there until this bracket closes."
        if i == 0:
            cap = "An open bracket. Nothing comes before it, so a result of 0 and a plus go on the stack."
        return cap, sub, KEY if note or (own and i == 3) else STEP
    if k == 'fresh':
        return "Start again from 0 and a plus, as if the inside of the bracket were a sum of its own.", note or '', STEP * 0.8
    if k == 'close':
        r, n, g = e['was']
        did = f"{'Add' if g > 0 else 'Take away'} the {n}. " if n else ''
        return f"A closed bracket. {did}The inside comes to {e['result']}.", note or '', KEY if note else STEP * 0.8
    if k == 'join':
        before, g = e['held']
        cap = f"Pick up what was waiting: {before} {'plus' if g > 0 else 'minus'} the bracket's {e['inside']} is {e['result']}."
        sub = note or "The top of the stack belongs to the bracket that opened last, and that's the one that just closed."
        return cap, sub, KEY if note or (own and i == 9) else STEP
    r, n, g = e['was']
    cap = f"No more characters. {'Add' if g > 0 else 'Take away'} the last number, {n}. " if n else "No more characters, and no number is waiting. "
    return cap + f"The answer is {e['result']}.", note or "Every character was read once: O(n) time. The stack is as tall as the brackets are deep.", END


def build(s, subtitle, notes=None):
    sc = Scene('#224 Basic Calculator: brackets put the sum on hold', subtitle)
    legend = [(ACTIVE, 'being read'), (style('window')[1], 'inside an open bracket'), (style('good')[1], 'just picked up')]
    for e in trace(s):
        k, i = e['kind'], e['i']
        styles = {}
        opened = []
        for j, c in enumerate(s):
            if i is not None and j > i:
                break
            if k == 'start':
                break
            styles[j] = 'muted'
            if c == '(':
                opened.append(j)
            elif c == ')' and opened and not (k == 'close' and j == i):
                opened.pop()
        if opened and i is not None:
            for j in range(opened[-1], i + 1):
                styles[j] = 'window'
        if i is not None:
            styles[i] = 'good' if k == 'join' else 'active'
        cells = {'digit': [2], 'plus': [0, 1], 'minus': [0, 1], 'open': [], 'fresh': [0, 1], 'close': [0], 'join': [0], 'end': [0]}.get(k, [])
        vals = DPTableView([[e['result'], signed(e['sign']), e['num']]], col_labels=['result', 'sign', 'num'],
                           styles={(0, c): 'good' if k in ('join', 'end') else 'active' for c in cells}, max_cell=74, gap=14, font=24)
        pairs = [(e['stack'][j], e['stack'][j + 1]) for j in range(0, len(e['stack']), 2)]
        held = ' '.join(f"{r} {'+' if g > 0 else '-'} (" for r, g in pairs)
        side = [it for r, g in pairs for it in (f'result {r}', f'sign   {signed(g)}')]
        cap, sub, hold = words(e, s, notes)
        sc.frame([ArrayView(list(s), styles=styles, pointers={'c': i} if i is not None else {}, indices=False),
                  Row(Column(vals, TextView([held or '(nothing)'], title='on hold', size=19)),
                      StackView(side, 'Stack', empty='(empty)'), split=0.64)],
                 cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                    # both first attempts pass all three samples
        assert no_brackets(s) == one_flag(s) == trace(s)[-1]['result'] == want
    assert trace(HARD_FLAT)[-1]['result'] == 2 and no_brackets(HARD_FLAT) == 0
    assert trace(HARD_FLAG)[-1]['result'] == 3 and one_flag(HARD_FLAG) == 7
    return [
        (build(HARD_FLAT, f'Hard example: s = "{HARD_FLAT}", with a minus in front of each bracket. Answer 2.', NOTES_FLAT),
         "Both brackets have a minus in front. Ignore the brackets completely and all three samples pass, but here you'd get 0. "
         "The answer is 2."),
        (build(HARD_FLAG, f'Hard example: s = "{HARD_FLAG}", a minus bracket inside another. Answer 3.', NOTES_FLAG),
         "One minus bracket sits inside another. Remember the minus in a single flag and all three samples pass, but here the "
         "inner bracket switches it off too early and you'd get 7. The answer is 3."),
    ]


def main():
    args = cli()
    sc = build(SAMPLE, f's = "{SAMPLE}"')
    finish(sc, 224, "Watch the second open bracket: 1 and a plus go on the stack, the inside is worked out from 0, and the closing bracket adds it back to the 1.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
