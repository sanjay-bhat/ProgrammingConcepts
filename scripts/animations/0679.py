#!/usr/bin/env python3
"""#679 24 Game: two numbers become one, until a single number is left.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The steps with two numbers left are only shown for the first
three cards that lead to 24, and otherwise summed up in one step.
"""
import os
import re
import sys
from fractions import Fraction
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [4, 1, 8, 7]                                    # LeetCode example 1
SAMPLES = [(MAIN, True), ([1, 2, 1, 2], False)]
# Notes are keyed by the kind of step, or by the numbers on the table, and hold the frame.
NOTES_MAIN = {
    'hit': "The brackets came by themselves. They only say which two numbers were merged first.",
}

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# 1) Always go on with the last result.
HARD_TWO_PAIRS = [9, 5, 5, 1]
NOTES_TWO_PAIRS = {
    ('5', '1', '4'): "Now 5 and 1 can be merged without the 4. If you always went on with the last result, the 4 would have to be next.",
    ('4', '6'): "Two results that don't know each other. You only get here if you leave the first one alone for a step.",
    'hit': "If you always go on with the last result, you never see 4 and 6 together. You'd return false.",
}
# 2) Decimal numbers, and a plain comparison with 24.
HARD_THIRDS = [3, 8, 3, 8]
NOTES_THIRDS = {
    ('3', '8', '8/3'): "8 divided by 3 has no exact decimal number. As a fraction, it's exact: 8 over 3.",
    ('8', '1/3'): "3 minus 8 thirds is exactly 1 third. A decimal number would be a tiny bit off here.",
    'hit': "With decimal numbers, this comes out as 23.99999999999999. That isn't equal to 24, and you'd return false.",
}


def merge_floats(cards):
    """First attempt 2: the same as the solution, but with decimal numbers and == 24."""
    def solve(numbers):
        if len(numbers) == 1:
            return numbers[0] == 24
        for i in range(len(numbers)):
            for j in range(i + 1, len(numbers)):
                rest = [numbers[k] for k in range(len(numbers)) if k != i and k != j]
                a, b = numbers[i], numbers[j]
                results = [a + b, a - b, b - a, a * b] + ([a / b] if b else []) + ([b / a] if a else [])
                if any(solve(rest + [r]) for r in results):
                    return True
        return False
    return solve([float(c) for c in cards])


def last_result_first(cards):
    """First attempt 1: every step merges the last result with one more card."""
    def go(x, rest):
        if not rest:
            return x == 24
        for k, card in enumerate(rest):
            results = [x + card, x - card, card - x, x * card, x / card] + ([card / x] if x else [])
            if any(go(r, rest[:k] + rest[k + 1:]) for r in results):
                return True
        return False
    hand = [Fraction(c) for c in cards]
    return any(go(hand[k], hand[:k] + hand[k + 1:]) for k in range(4))


def show(number):
    return str(Fraction(*number))


def trace(cards):
    events, tables, calls = [], [], 0

    def rec(kind, **kw):
        events.append(dict(kind=kind, tables=[dict(t) for t in tables], calls=calls, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def judgePoint24(self, cards: list[int]) -> bool:
            def solve(numbers):
                nonlocal calls
                calls += 1                                                   # display only
                me = tables[-1]                                              # display only
                me.update(numbers=[show(n) for n in numbers])                # display only
                if len(numbers) == 1:
                    top, bottom = numbers[0]
                    if top == 24 * bottom:                                   # display only
                        rec('hit')
                    return top == 24 * bottom
                before = calls                                               # display only
                if len(numbers) > 2:                                         # display only
                    rec('table', size=len(numbers))
                for i in range(len(numbers)):
                    for j in range(i + 1, len(numbers)):
                        rest = [numbers[k] for k in range(len(numbers)) if k != i and k != j]
                        (a, b), (c, d) = numbers[i], numbers[j]
                        results = [(a * d + c * b, b * d), (a * d - c * b, b * d), (c * b - a * d, b * d), (a * c, b * d)]
                        if c != 0:
                            results.append((a * d, b * c))
                        if a != 0:
                            results.append((c * b, d * a))
                        x, y, tx, ty = show(numbers[i]), show(numbers[j]), me['texts'][i], me['texts'][j]                                         # display only
                        how = [('+', x, y, tx, ty), ('-', x, y, tx, ty), ('-', y, x, ty, tx), ('*', x, y, tx, ty)] + [('/', x, y, tx, ty)] * (c != 0) + [('/', y, x, ty, tx)] * (a != 0)   # display only
                        if len(numbers) == 2:                                # display only
                            rec('two', results=[show(r) for r in results])
                        at = -1                                              # display only
                        for result in results:
                            at += 1                                          # display only
                            sign, p, q, tp, tq = how[at]                     # display only
                            tables.append(dict(texts=[me['texts'][k] for k in range(len(numbers)) if k != i and k != j] + [f'({tp} {sign} {tq})'],   # display only
                                               step=f"{p} {sign} {q} = {show(result)}".replace('*', '×').replace('- -', '- (-') + (')' if sign == '-' and q[0] == '-' else '')))
                            if solve(rest + [result]):
                                return True
                            tables.pop()                                     # display only
                if len(numbers) == 3:                                        # display only
                    rec('back', tried=calls - before)
                return False

            tables.append(dict(texts=[str(card) for card in cards], step='the four cards'))   # display only
            return solve([(card, 1) for card in cards])

    assert Solution().judgePoint24(list(cards))
    text = tables[-1]['texts'][0][1:-1]
    assert eval(re.sub(r'\d+', r'Fraction(\g<0>)', text)) == 24          # the formula we show is right
    # keep the steps with two numbers left only where they lead on to 24
    last = max(k for k, e in enumerate(events) if e['kind'] == 'table' and e['size'] == 3)
    return [e for k, e in enumerate(events) if e['kind'] != 'two' or k > last]


def say(items, word='and'):
    items = [x.replace('-', 'minus ').replace('/', ' over ') for x in items]
    return ', '.join(items[:-1]) + f' {word} ' + items[-1]


SIGNS = {'+': 'plus', '-': 'minus', '×': 'times', '/': 'divided by'}


def speak(step):
    left, result = step.split(' = ')
    p, sign, q = left.replace('(', '').replace(')', '').split(' ')
    fix = lambda x: x.replace('-', 'minus ').replace('/', ' over ')
    return f"{fix(p)} {SIGNS[sign]} {fix(q)} is {fix(result)}"


def words(e, note):
    kind, me = e['kind'], e['tables'][-1]
    if kind == 'hit':
        return f"{speak(me['step'])[0].upper() + speak(me['step'])[1:]}. That's exactly what we want, so the answer is true.", note, END
    if kind == 'table' and e['size'] == 4:
        return "Four numbers. Take any two of them, and put their result back on the table.", note or "After three such steps, one number is left. If it's 24, we're done.", KEY
    if kind == 'table':
        text = speak(me['step'])
        return f"{text[0].upper() + text[1:]}. Now there are three numbers: {say(me['numbers'])}.", note, KEY if note else STEP + .5
    if kind == 'back':
        return (f"{say(me['numbers'])[0].upper() + say(me['numbers'])[1:]} can't make 24. We tried it in {e['tried']} calls. So go back, and take another result.", note,
                KEY if note else STEP + .4)
    text = speak(me['step'])
    works = '24' in e['results']
    return (f"{text[0].upper() + text[1:]}. With {say(me['numbers'])}, " + ("one of the results is 24!" if works else "none of the results is 24."),
            note, KEY if note or works else QUICK + .5)


def build(cards, subtitle, notes=None):
    sc = Scene('#679 24 Game: two numbers become one', subtitle, height=600)
    notes = notes or {}
    legend = [(style('gold')[1], 'the newest result'), (style('good')[1], '24')]
    for e in trace(cards):
        kind, me = e['kind'], e['tables'][-1]
        note = notes.get(kind) or (notes.get(tuple(me['numbers']), '') if kind != 'back' else '')
        looks = {k: 'plain' for k in range(len(me['numbers']))}
        if len(e['tables']) > 1:
            looks[len(me['numbers']) - 1] = 'good' if kind == 'hit' else 'gold'
        views = [TextView([], 'On the table'), ArrayView(me['numbers'], looks, indices=False, cell=78),
                 TextView([f"{n}  =  {t.replace('*', '×')}" for n, t in zip(me['numbers'], me['texts']) if t != n], 'How we got them', size=17)]
        if len(e['tables']) == 1:
            views.pop()
        if kind == 'two':
            views.append(ChipsView([(r, 'good' if r == '24' else 'muted') for r in e['results']], 'All the results they can give'))
        steps = [(t['step'], 'gold' if k else None) for k, t in enumerate(e['tables'])]
        cap, sub, hold = words(e, note)
        sc.frame(views, cap, sub, hold, legend=legend, side=StackView(steps, 'Steps so far', note='newest on top'), counters={'calls': e['calls']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for cards, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert merge_floats(cards) is last_result_first(cards) is want
    assert not last_result_first(HARD_TWO_PAIRS) and merge_floats(HARD_TWO_PAIRS)
    assert not merge_floats(HARD_THIRDS)
    return [
        (build(HARD_TWO_PAIRS, 'Hard example: cards = [9,5,5,1]. It needs two separate pairs. Answer: true.', NOTES_TWO_PAIRS),
         "Take two cards, and then always go on with the last result and one more card. That passes both of LeetCode's examples. Here, you have to make a 4 and a 6 "
         "separately, and then multiply them. You'd return false."),
        (build(HARD_THIRDS, 'Hard example: cards = [3,8,3,8]. It only works with thirds. Answer: true.', NOTES_THIRDS),
         "Use decimal numbers, and check if the last one equals 24. That's right for every hand except this one: 8 divided by (3 minus 8 thirds) comes out as "
         "23.99999999999999. You'd return false."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: cards = [4,1,8,7]', NOTES_MAIN)
    finish(sc, 679, "Watch how the table gets shorter: every step turns two numbers into one, and the brackets come by themselves.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
