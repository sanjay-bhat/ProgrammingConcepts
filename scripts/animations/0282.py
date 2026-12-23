#!/usr/bin/env python3
"""#282 Expression Add Operators: carry the total and its last term, so a * can undo it.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import itertools
import os
import re
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('123', 6)                                               # LeetCode example 1
SAMPLES = [(MAIN, ['1*2*3', '1+2+3']), (('232', 8), ['2*3+2', '2+3*2']), (('3456237490', 9191), [])]

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# Notes are keyed by the expression, by ('zero', expression) or 'done', and hold the frame.
# 1) No rule about leading zeros.
HARD_ZERO = ('1050', 5)
NOTES_ZERO = {
    '1*0': "A 0 on its own is a perfectly good number.",
    ('zero', '1'): "This is the trap: read 05 as a 5, and 1*05+0 and 1*05-0 would both make 5.",
    '10': "Here the 0 ends a number. Only starting one is forbidden.",
    'done': "Leave out the rule, and you'd also return 1*05+0 and 1*05-0. All three LeetCode examples pass without it.",
}
# 2) After a multiplication, the last term is only the newest number.
HARD_CHAIN = ('1234', 24)
NOTES_CHAIN = {
    '1*2': "Is the last term 2, or 1 times 2? It's the same number here, and that's why the first LeetCode example can't catch the mistake.",
    '1*2*3': "The last term is the whole product, 6. Remember only the 3, and the next step goes wrong.",
    '1*2*3*4': "6 minus 6 plus 24. With a last term of 3, it would be 6 minus 3 plus 12, which is 15, and this answer would be lost.",
    '12+3*4': "Only one multiplication, so the mistake doesn't show here. You'd get this answer either way.",
    'done': "Remember only the newest number after a multiplication, and you'd return just 12+3*4.",
}


def every_expression(num, target, zeros=False):
    """The slow, certain answer: write all of them, and let Python calculate."""
    out = []
    for ops in itertools.product(['', '+', '-', '*'], repeat=len(num) - 1):
        ex = num[0] + ''.join(o + d for o, d in zip(ops, num[1:]))
        parts = re.split(r'[-+*]', ex)
        if not zeros and any(len(x) > 1 and x[0] == '0' for x in parts):
            continue
        if eval(re.sub(r'\d+', lambda m: str(int(m[0])), ex)) == target:
            out.append(ex)
    return sorted(out)


def newest_only(num, target):
    """First attempt 2: after a multiplication, remember only the number just used."""
    out = []

    def go(idx, total, last, path):
        if idx == len(num):
            if total == target:
                out.append(path)
            return
        for i in range(idx, len(num)):
            if i > idx and num[idx] == '0':
                break
            cur = int(num[idx:i + 1])
            if idx == 0:
                go(i + 1, cur, cur, str(cur))
            else:
                go(i + 1, total + cur, cur, f'{path}+{cur}')
                go(i + 1, total - cur, -cur, f'{path}-{cur}')
                go(i + 1, total - last + last * cur, cur, f'{path}*{cur}')
    go(0, 0, 0, '')
    return sorted(out)


def trace(num, target):
    events, calls = [], []

    def rec(kind, result, **kw):
        events.append(dict(kind=kind, calls=list(calls), result=list(result), **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def addOperators(self, num: str, target: int) -> list[str]:
            result = []

            def backtrack(idx: int, eval_: int, multed: int, path: str) -> None:
                calls.append((idx, eval_, multed, path))
                if idx < len(num):
                    rec('call', result)
                if idx == len(num):
                    if eval_ == target:
                        result.append(path)
                        rec('hit', result)
                    else:
                        rec('miss', result)
                    calls.pop()
                    return
                for i in range(idx, len(num)):
                    if i > idx and num[idx] == '0':
                        rec('zero', result, idx=idx, i=i)
                        break
                    cur = int(num[idx:i + 1])
                    if idx == 0:
                        backtrack(i + 1, cur, cur, str(cur))
                    else:
                        backtrack(i + 1, eval_ + cur, cur, path + '+' + str(cur))
                        backtrack(i + 1, eval_ - cur, -cur, path + '-' + str(cur))
                        backtrack(i + 1, eval_ - multed + multed * cur, multed * cur, path + '*' + str(cur))
                calls.pop()

            backtrack(0, 0, 0, '')
            try:                                               # so the step is tied to the return line
                return result
            finally:
                rec('done', result)

    assert sorted(Solution().addOperators(num, target)) == every_expression(num, target)
    return events


def par(x):
    return f'({x})' if x < 0 else str(x)


def sums(e):
    """How the newest total was worked out, as text."""
    idx, total, last, path = e['calls'][-1]
    if len(e['calls']) < 3:
        return f'total = {total}'
    _, t0, l0, p0 = e['calls'][-2]
    op, cur = path[len(p0)], path[len(p0) + 1:]
    if op == '*':
        return f'{t0} - {par(l0)} + {par(l0)} x {cur} = {total}'
    return f'{t0} {op} {cur} = {total}'


def words(e, num, target, notes, seen):
    k, own = e['kind'], notes is None
    if k == 'done':
        n = len(e['result'])
        return (f"Everything has been tried. {n} expressions make {target}.",
                (notes or {}).get('done') or "Four choices for every gap: nothing, plus, minus or times. That's 4 to the power of n minus 1 expressions.", END)
    idx, total, last, path = e['calls'][-1]
    if k == 'zero':
        key = ('zero', path)
        return (f"The next digits are {num[idx:e['i'] + 1]}. A number can't start with a 0, so stop here.",
                (notes or {}).get(key) or '', KEY if key in (notes or {}) else STEP)
    note = (notes or {}).get(path)
    if not path:
        opts = [num[:j] for j in range(1, len(num) + 1)]
        return (f"No digits used yet. The first number can be {', '.join(opts[:-1])} or {opts[-1]}.", note or '', STEP)
    if len(e['calls']) == 2:
        cap = f"The first number is {path}. It has no operator in front."
        end = '' if k == 'call' else f" All the digits are used, but {total} isn't {target}."
        return cap + end, note or (f"The total and its last term are both {path}." if k == 'call' else ''), KEY if note else STEP
    _, t0, l0, p0 = e['calls'][-2]
    op, cur = path[len(p0)], path[len(p0) + 1:]
    over = {'hit': " That's the target!", 'miss': f" That isn't {target}.", 'call': ''}[k]
    hold = 0.8 if k == 'miss' else STEP if k == 'call' else 1.8
    if op == '*':
        cap = f"{path}: take out the last term, {l0}, and put back {l0} times {cur}. The total is {total}.{over}"
        first = own and '*' not in seen
        seen.add('*')
        sub = note or (f"The {l0} is already inside the {t0}. Multiply the whole {t0}, and you'd get {t0 * int(cur)}, which breaks the order of operations." if first else
                       f"Now the last term is the whole product, {last}." if own and k == 'call' else '')
        return cap, sub, KEY if note or first else hold
    verb = 'add' if op == '+' else 'take away'
    cap = f"{path}: {verb} {cur}, so the total is {total}.{over}"
    first = own and op not in seen and k == 'call'
    if k == 'call':
        seen.add(op)
    sub = note or (f"Remember the last term, {last}. A times sign would need it." if first and op == '+' else
                   f"The last term is {last}: the minus sign belongs to it." if first else '')
    return cap, sub, KEY if note else hold


def tokens(path):
    return re.findall(r'\d+|[-+*]', path)


def build(num, target, subtitle, notes=None):
    sc = Scene('#282 Expression Add Operators: undo the last term', subtitle, side_width=290)
    legend = [(style('gold')[1], 'the last term'), (style('window')[1], 'digits used'), (style('good')[1], 'an answer')]
    seen = set()
    for e in trace(num, target):
        k = e['kind']
        idx, total, last, path = e['calls'][-1] if e['calls'] else (len(num), None, None, '')
        prev = e['calls'][-2][0] if len(e['calls']) > 1 else 0
        ds = {i: 'window' for i in range(idx)}
        ds.update({i: 'active' for i in range(prev, idx)} if k != 'done' else {})
        if k == 'zero':
            ds.update({i: 'bad' for i in range(e['idx'], e['i'] + 1)})
        views = [ArrayView(list(num), styles=ds, title='digits', indices=False, cell=46)]
        tk = tokens(path)
        if tk:
            cut = max([i for i, t in enumerate(tk) if t in '+-'], default=0)
            ts = {i: 'gold' for i in range(cut, len(tk))}
            if k == 'hit':
                ts = {i: 'good' for i in range(len(tk))}
            views.append(ArrayView(tk, styles=ts, title='so far', indices=False, cell=46))
            views.append(TextView([sums(e), f'last term = {last}'], size=18))
        chips = [(r, 'active' if k == 'hit' and i == len(e['result']) - 1 else 'good') for i, r in enumerate(e['result'])]
        views.append(ChipsView(chips, title=f'Answers that make {target}', max_rows=2))
        stack = [p or 'start' for _, _, _, p in e['calls']]
        cap, sub, hold = words(e, num, target, notes, seen)
        sc.frame(views, cap, sub, hold, side=StackView(stack, 'Call stack', 'one call per number', empty='(finished)'),
                 counters={'answers': len(e['result'])}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for (num, t), want in SAMPLES:                             # both first attempts pass all three samples
        assert every_expression(num, t) == every_expression(num, t, zeros=True) == newest_only(num, t) == want
    assert every_expression(*HARD_ZERO) == ['1*0+5+0', '1*0+5-0', '10-5+0', '10-5-0']
    assert sorted(set(every_expression(*HARD_ZERO, zeros=True)) - set(every_expression(*HARD_ZERO))) == ['1*05+0', '1*05-0']
    assert every_expression(*HARD_CHAIN) == ['1*2*3*4', '12+3*4'] and newest_only(*HARD_CHAIN) == ['12+3*4']
    return [
        (build(*HARD_ZERO, 'Hard example: "1050", target 5. A 0 may stand alone or end a number, but not start one. 4 answers.', NOTES_ZERO),
         "None of LeetCode's three examples needs the rule about leading zeros. Without it, this input also gives 1*05+0 and 1*05-0, "
         "so you'd return 6 expressions. Only 4 are allowed."),
        (build(*HARD_CHAIN, 'Hard example: "1234", target 24, with three multiplications in a row. 2 answers.', NOTES_CHAIN),
         "After a multiplication, the last term has to be the whole product. Remember only the newest number and all three examples still "
         "pass, but here 1*2*3*4 comes out as 15 and is lost. You'd return 1 of the 2 answers."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'num = "123", target = 6. Gold is the last term: the part that a times sign would belong to.')
    finish(sc, 282, "Watch 1+2*3: the 2 is already inside the total, 3. So it's taken out again, multiplied by 3, and put back, which gives 7 and not 9.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
