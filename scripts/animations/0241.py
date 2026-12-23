#!/usr/bin/env python3
"""#241 Different Ways to Add Parentheses: pick the operator done last, solve both sides, combine every pair.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import re
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = '2*3-4*5'                                      # LeetCode example 2
SAMPLES = [('2-1-1', [0, 2]), ('2*3-4*5', [-34, -14, -10, -10, 10])]

# The hard example (interactive page only): "if the length is 1, it's a number" passes both samples,
# because every number in them has one digit. Here 10 and 12 have two, every way of bracketing needs
# both of them, and the whole answer comes out empty.
# Notes are keyed by the piece being worked on, replace the second caption line and hold the frame.
HARD = '10-2*3-12'
NOTES = {
    ('split', HARD, 2): "The left side is 10. It has two characters and no operator, and it's still just a number.",
    ('combine', '3-12', 1): "The 12 has two digits. A check for length 1 would return an empty list here, and nothing could be combined.",
    'done': "Ask for length 1, and you'd get an empty list. The test that works is 'I didn't find an operator'.",
}


def plain_solution(expression):
    result = []
    for i, c in enumerate(expression):
        if c in '+-*':
            for l in plain_solution(expression[:i]):
                for r in plain_solution(expression[i + 1:]):
                    result.append(l + r if c == '+' else l - r if c == '-' else l * r)
    if not result:
        result.append(int(expression))
    return result


def length_one(expression):
    """First attempt: treats a piece as a number only when it's one character long."""
    if len(expression) == 1:
        return [int(expression)]
    result = []
    for i, c in enumerate(expression):
        if c in '+-*':
            for l in length_one(expression[:i]):
                for r in length_one(expression[i + 1:]):
                    result.append(l + r if c == '+' else l - r if c == '-' else l * r)
    return result


def trace(whole):
    events, calls, offsets = [], [], [0]

    def rec(kind, **kw):
        events.append(dict(kind=kind, calls=list(calls), **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def diffWaysToCompute(self, expression: str) -> list[int]:
            off = offsets.pop()                                # where this piece starts in the whole expression
            calls.append((expression, off))
            result = []

            for i, c in enumerate(expression):
                if c in '+-*':
                    rec('split', piece=expression, off=off, i=i, op=c, left=None, right=None, result=list(result))
                    offsets.append(off)
                    left = self.diffWaysToCompute(expression[:i])
                    offsets.append(off + i + 1)
                    right = self.diffWaysToCompute(expression[i + 1:])

                    had = len(result)                          # display only
                    for l in left:
                        for r in right:
                            if c == '+': result.append(l + r)
                            elif c == '-': result.append(l - r)
                            else: result.append(l * r)
                    rec('combine', piece=expression, off=off, i=i, op=c, left=left, right=right, result=list(result), had=had)

            if not result:
                result.append(int(expression))

            calls.pop()
            return result

    result = Solution().diffWaysToCompute(whole)
    rec('done', piece=whole, off=0, i=None, op=None, left=None, right=None, result=result)
    assert result == plain_solution(whole)
    return events


SAY = {'+': 'plus', '-': 'minus', '*': 'times'}


def listing(xs):
    return str(xs[0]) if len(xs) == 1 else ', '.join(map(str, xs[:-1])) + ' and ' + str(xs[-1])


def words(e, notes, seen):
    k, p, i = e['kind'], e['piece'], e['i']
    note = (notes or {}).get('done' if k == 'done' else (k, p, i))
    if k == 'done':
        return (f"Every operator has had its turn at going last. {len(e['result'])} ways, {len(e['result'])} results.",
                note or "One result for each way of placing the brackets, even when two of them are equal.", END)
    a, b = p[:i], p[i + 1:]
    if k == 'split':
        first = 'split' not in seen
        seen.add('split')
        why = "Then each side is a smaller expression of its own, and we can solve it the same way." if first else ''
        return f"In {p}, say the {SAY[e['op']]} between {a} and {b} goes last.", note or why, KEY if note or first else 0.9
    l, r, new = e['left'], e['right'], e['result'][e['had']:]
    if len(l) == len(r) == 1:
        return f"{l[0]} {SAY[e['op']]} {r[0]} is {new[0]}.", note or '', KEY if note else STEP
    first = 'pairs' not in seen
    seen.add('pairs')
    n = f"{len(l)} on the left and {len(r)} on the right"
    return (f"The left can be {listing(l)}, the right can be {listing(r)}. {SAY[e['op']].capitalize()} gives {listing(new)}.",
            note or (f"{n}, so {len(new)} results. Every left result goes with every right result." if first else ''), KEY if note or first else STEP)


def build(expression, subtitle, notes=None):
    sc = Scene('#241 Different Ways to Add Parentheses: which goes last?', subtitle, side_width=250)
    tokens = [(m.group(), m.start()) for m in re.finditer(r'\d+|[-+*]', expression)]
    legend = [(ACTIVE, 'done last'), (style('window')[1], 'left side'), (style('gold')[1], 'right side'), (style('muted')[1], 'not in this piece')]
    seen = set()
    for e in trace(expression):
        k, off = e['kind'], e['off']
        st = {}
        for t, (text, at) in enumerate(tokens):
            if k == 'done':
                st[t] = 'good'
            elif not off <= at < off + len(e['piece']):
                st[t] = 'muted'
            else:
                st[t] = 'active' if at == off + e['i'] else ('window' if at < off + e['i'] else 'gold')
        row = ArrayView([t for t, _ in tokens], st, indices=False, cell=56)
        res = [str(v) for v in e['result']]
        if k == 'done':
            views = [row, ChipsView([(r, 'good') for r in res], 'All the results')]
        else:
            show = lambda xs, s: [(str(v), s) for v in xs] if xs else []
            views = [row, ChipsView(show(e['left'], 'window'), f"Left side, {e['piece'][:e['i']]}", empty='(solving it next)'),
                     ChipsView(show(e['right'], 'gold'), f"Right side, {e['piece'][e['i'] + 1:]}", empty='(solving it next)'),
                     ChipsView([(r, 'good' if k == 'combine' and j >= e['had'] else 'plain') for j, r in enumerate(res)],
                               f"Results for {e['piece']} so far")]
        cap, sub, hold = words(e, notes, seen)
        sc.frame(views, cap, sub, hold, side=StackView([p for p, _ in e['calls']], 'Being worked on', note='smallest piece on top', empty='(finished)'),
                 counters={'results': len(e['result'])} if k == 'done' else None,
                 legend=legend if k != 'done' else None)
    return sc


def hard():
    """Harder input for the interactive page (scripts/motion_build.py)."""
    for ex, want in SAMPLES:                                   # the shortcut passes both samples
        assert sorted(plain_solution(ex)) == sorted(length_one(ex)) == want
    assert plain_solution(HARD) == [28, 16, -72, -8, 12] and length_one(HARD) == []
    return build(HARD, 'Hard example: 10-2*3-12, with numbers of two digits. Answer: 28, 16, -72, -8 and 12.', NOTES), (
        "Numbers with two digits. Deciding that a piece is a number when it's one character long passes both samples, because every "
        "number in them has one digit. Here it returns an empty list. The answer has 5 results.")


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: every result of 2*3-4*5, for every way of adding brackets.')
    finish(sc, 241, "Watch the first operator with two results on one side: every left result is combined with every right one.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
