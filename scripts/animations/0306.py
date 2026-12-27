#!/usr/bin/env python3
"""#306 Additive Number: choose the first two numbers, then only check the sums.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = "199100199"                                     # LeetCode example 2
SAMPLES = [("112358", True), ("199100199", True)]
# Notes are keyed by (kind of step, first number, second number, position) or by the kind, and hold the frame.
NOTES_MAIN = {
    'start': "We only choose where the first two numbers end. After that, each number is a sum, so there's nothing left to choose.",
    ('no', '1', '9', 2): "The third number can't be anything else than 10. So this start is wrong, whatever comes later.",
    ('yes', '1', '99', 3): "But there are still three digits left, and they have to fit, too.",
    'true': "From the third number on, we never made a choice. We only looked if the sum was there.",
}

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# 1) Cut out the next piece and compare values: 001 counts as 1.
HARD_ZERO = "199001200"
NOTES_ZERO = {
    ('pair', '199', '0', 4): "A single 0 is a real number. So this start is allowed.",
    ('zero', '199', '00', 5): "If you read the text 001 as the number 1, you'd get 199 + 1 = 200, and it would all fit.",
    'false': "If you read 001 as 1, you'd return true.",
}
# 2) Return the result of the first start whose third number fits.
HARD_COMMIT = "12358181"
NOTES_COMMIT = {
    ('yes', '1', '2', 2): "The third number is there. If you trusted this start now, you'd return whatever comes out of it.",
    ('no', '1', '2', 5): "Three sums fit, and the fourth one doesn't. That's only the end of this start, not of the search.",
    ('yes', '123', '58', 5): "No small number at the front gave this away.",
    'true': "If you returned false when the first good start broke, you'd never get here.",
}


def by_every_cut(num):
    """The slow, certain answer: cut the string in every possible way."""
    n = len(num)
    for m in range(1 << (n - 1)):
        parts, last = [], 0
        for k in range(1, n + 1):
            if k == n or m >> (k - 1) & 1:
                parts.append(num[last:k])
                last = k
        if len(parts) >= 3 and not any(len(p) > 1 and p[0] == '0' for p in parts):
            v = list(map(int, parts))
            if all(v[i] == v[i - 1] + v[i - 2] for i in range(2, len(v))):
                return True
    return False


def zeros_welcome(num):
    """First attempt 1: compare values, and don't look at zeros in front."""
    def go(a, b, rest):
        return not rest or any(int(rest[:k]) == a + b and go(b, a + b, rest[k:]) for k in range(1, len(rest) + 1))
    n = len(num)
    return any(go(int(num[:i]), int(num[i:j]), num[j:]) for i in range(1, n) for j in range(i + 1, n))


def first_good_start(num):
    """First attempt 2: the first start whose third number fits decides."""
    n = len(num)
    for i in range(1, n):
        for j in range(i + 1, n):
            if (num[0] == '0' and i > 1) or (num[i] == '0' and j - i > 1):
                continue
            a, b, at = int(num[:i]), int(num[i:j]), j
            if num.startswith(str(a + b), at):
                while at < n:
                    a, b = b, a + b
                    if not num.startswith(str(b), at):
                        return False
                    at += len(str(b))
                return True
    return False


def trace(num):
    events, st = [], dict(tries=0, row=[])

    def rec(kind, i=0, j=0, **kw):
        events.append(dict(kind=kind, i=i, j=j, num=num, row=list(st['row']), tries=st['tries'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def isAdditiveNumber(self, num: str) -> bool:
            n = len(num)
            rec('start')
            for i in range(1, n // 2 + 1):
                if num[0] == '0' and i > 1:
                    rec('zero1', i, i)
                    break
                for j in range(i + 1, n):
                    if num[i] == '0' and j - i > 1:
                        rec('zero', i, j)
                        break
                    if n - j < max(i, j - i):
                        rec('room', i, j, need=max(i, j - i))
                        break
                    st['tries'] += 1                                         # display only
                    st['row'] = [(0, i), (i, j)]                             # display only
                    if self.follows(num, i, j):
                        try:                                                 # so this step is tied to the return line
                            return True
                        finally:
                            rec('true', i, j)
                    st['row'] = []                                           # display only
            try:                                                             # so this step is tied to the return line
                return False
            finally:
                rec('false')

        def follows(self, num: str, i: int, j: int) -> bool:
            a, b = int(num[:i]), int(num[i:j])
            rec('pair', i, j, a=a, b=b, at=j)
            at = j
            while at < len(num):
                a, b = b, a + b
                text = str(b)
                if not num.startswith(text, at):
                    rec('no', i, j, a=b - a, b=a, sum=text, at=at)
                    return False
                rec('yes', i, j, a=b - a, b=a, sum=text, at=at)
                st['row'].append((at, at + len(text)))                       # display only
                at += len(text)
            return True

    got = Solution().isAdditiveNumber(num)
    assert got is by_every_cut(num) is (events[-1]['kind'] == 'true')
    return events


def digits(k):
    return f"{k} digit{'' if k == 1 else 's'}"


def words(e, note):
    kind, num, i, j = e['kind'], e['num'], e['i'], e['j']
    if kind == 'start':
        return "Can we put gaps into these digits, so that each number from the third one on is a sum?", note or "We only choose where the first two numbers end. The rest is checking.", KEY
    if kind == 'true':
        return f"All {len(num)} digits are used, and every sum was there. So the answer is true.", note, END
    if kind == 'false':
        return "No start works, so the answer is false.", note, END
    first, second = num[:i], num[i:j]
    if kind == 'zero1':
        return f"{first} starts with an extra 0, and so would every longer first number. Stop here.", note, KEY if note else STEP
    if kind == 'zero':
        return f"After {first}, the second number would be {second}. That has an extra 0 in front, so it isn't allowed.", note or "A longer one would start with the same 0. So we go on with a longer first number.", KEY if note else STEP + .4
    left = len(num) - j
    if kind == 'room':
        return f"After {first}, the second number would be {second}. The sum needs at least {digits(e['need'])}, but there {'is' if left == 1 else 'are'} only {left} left.", note or "A longer second number leaves even less room. So we go on with a longer first number.", KEY if note else STEP + .4
    if kind == 'pair':
        return f"Start with {first} and {second}.", note, KEY if note else STEP
    there = num[e['at']:e['at'] + len(e['sum'])]
    add = f"{e['a']} + {e['b']} = {e['sum']}"
    if kind == 'yes':
        return f"{add}, and the string goes on with {e['sum']}. It fits.", note, KEY if note else STEP + .2
    return f"{add}, but the string goes on with {there}. So this start is wrong.", note, KEY if note else STEP + .2


def build(num, subtitle, notes=None):
    sc = Scene('#306 Additive Number: choose two, check the rest', subtitle, height=560)
    notes = notes or {}
    legend = [(style('window')[1], 'first number'), (style('gold')[1], 'second number'), (style('good')[1], 'sum that fits'), (style('bad')[1], 'sum that does not fit')]
    events = trace(num)
    width = max([len(num)] + [e['at'] + len(e['sum']) for e in events if 'sum' in e])
    for e in events:
        kind, i, j = e['kind'], e['i'], e['j']
        look = {(0, c): 'muted' for c in range(len(num), width)}
        look.update({(1, c): 'muted' for c in range(width)})
        needed = [None] * width
        if i:
            look.update({(0, c): 'window' for c in range(i)})
            look.update({(0, c): 'bad' if kind in ('zero', 'zero1', 'room') else 'gold' for c in range(i, j)})
        if kind == 'zero1':
            look.update({(0, c): 'bad' for c in range(i)})
        for lo, hi in e['row'][2:]:
            look.update({(0, c): 'good' for c in range(lo, hi)})
        if kind in ('yes', 'no'):
            for k, d in enumerate(e['sum']):
                c = e['at'] + k
                needed[c] = d
                fits = c < len(num) and num[c] == d
                look[(1, c)] = 'good' if fits else 'bad'
                if c < len(num):
                    look[(0, c)] = 'good' if fits else 'bad'
        top = TableView([list(num) + [None] * (width - len(num)), needed], row_labels=['digits', 'sum'], styles=look)
        parts = [(num[lo:hi], ('window', 'gold')[k] if k < 2 else 'good') for k, (lo, hi) in enumerate(e['row'])]
        if kind == 'yes':
            parts.append((e['sum'], 'good'))
        chips = ChipsView(parts, 'The numbers so far', size=20)
        pair = [('one before', str(e['a']), None), ('last number', str(e['b']), None)] if 'a' in e else []
        if 'sum' in e:
            pair.append(('their sum', e['sum'], 'good' if kind == 'yes' else 'bad'))
        key = (kind, num[:i], num[i:j], e.get('at', j)) if i and kind != 'true' else kind
        cap, sub, hold = words(e, notes.get(key, ''))
        sc.frame([top, chips], cap, sub, hold, legend=legend, side=MapView(pair, 'What we keep', ('', ''), empty='(done)' if kind in ('true', 'false') else '(no start chosen)'), counters={'starts tried': e['tries']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for num, want in SAMPLES:                                    # both first attempts pass LeetCode's examples
        assert zeros_welcome(num) is first_good_start(num) is by_every_cut(num) is want
    assert zeros_welcome(HARD_ZERO) and not by_every_cut(HARD_ZERO)
    assert not first_good_start(HARD_COMMIT) and by_every_cut(HARD_COMMIT)
    return [
        (build(HARD_ZERO, 'Hard example: zeros in front. num = "199001200". Answer: false.', NOTES_ZERO),
         "Cut out a piece, turn it into a number, and compare. That passes both of LeetCode's examples. Here, 001 turns into 1, and 199 + 1 = 200 seems to fit. You'd return true."),
        (build(HARD_COMMIT, 'Hard example: a good start that breaks. num = "12358181". Answer: true.', NOTES_COMMIT),
         "Take the first start whose third number fits, and return what comes out of it. That passes both of LeetCode's examples. Here, 1, 2, 3, 5, 8 breaks at the end, but another start works. You'd return false."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'num = "199100199"', NOTES_MAIN)
    finish(sc, 306, "Watch the row below the digits: once two numbers are chosen, we calculate what has to come next, and only look if it's there.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
