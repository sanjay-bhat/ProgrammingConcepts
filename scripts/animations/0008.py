#!/usr/bin/env python3
"""#8 String to Integer (atoi): three steps in a fixed order (spaces, at most one
sign, digits), with one position that only moves forward.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

TEXT = '   -042'                           # LeetCode example 2: answer -42
LIMIT = (2 ** 31 - 1) // 10                # 214,748,364

# Hard examples (interactive page only), each breaking a plausible first attempt.
# 1) No 32-bit limit: all five samples pass, this returns -91283472332. Answer -2147483648.
HARD_LOW = '-91283472332'
# 2) A loop for the sign ("while" instead of "if"): all five samples pass, this
#    returns -12. Only one sign is allowed, so the answer is 0.
HARD_SIGNS = '  +-12'


class Solution:
    """The notebook's solution (comments dropped), to cross-check the traced run."""
    def myAtoi(self, s: str) -> int:
        INT_MAX, INT_MIN = 2**31 - 1, -(2**31)
        i, n = 0, len(s)
        while i < n and s[i] == ' ':
            i += 1
        if i == n:
            return 0
        sign = 1
        if s[i] in ('+', '-'):
            sign = -1 if s[i] == '-' else 1
            i += 1
        result = 0
        while i < n and s[i].isdigit():
            digit = int(s[i])
            if result > INT_MAX // 10 or (result == INT_MAX // 10 and digit > 7):
                return INT_MAX if sign == 1 else INT_MIN
            result = result * 10 + digit
            i += 1
        return result * sign


def first_attempt(s, limit=True, one_sign=True):
    """limit=False forgets the 32-bit range; one_sign=False loops over the signs."""
    i, n, sign, result = 0, len(s), 1, 0
    while i < n and s[i] == ' ':
        i += 1
    while i < n and s[i] in '+-':
        sign = -1 if s[i] == '-' else 1
        i += 1
        if one_sign:
            break
    while i < n and s[i].isdigit():
        result = result * 10 + int(s[i])
        i += 1
    result *= sign
    return max(-2 ** 31, min(2 ** 31 - 1, result)) if limit else result


def trace(s):
    events, roles = [], {}

    def rec(kind, **kw):
        events.append(dict(kind=kind, i=i, sign=sign, result=result, roles=dict(roles), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    sign = result = None                                # display only
    INT_MAX, INT_MIN = 2**31 - 1, -(2**31)
    i, n = 0, len(s)
    rec('start')
    while i < n and s[i] == ' ':
        roles[i] = 'space'                              # display only
        rec('space')
        i += 1
    if i == n:
        rec('empty', ans=0)
        return events
    sign = 1
    if s[i] in ('+', '-'):
        sign = -1 if s[i] == '-' else 1
        roles[i] = 'sign'                               # display only
        rec('sign')
        i += 1
    else:
        rec('nosign')
    result = 0
    while i < n and s[i].isdigit():
        digit = int(s[i])
        if result > INT_MAX // 10 or (result == INT_MAX // 10 and digit > 7):
            ans = INT_MAX if sign == 1 else INT_MIN
            roles[i] = 'stop'                           # display only
            rec('limit', ans=ans, digit=digit)
            assert ans == Solution().myAtoi(s)
            return events
        old = result                                    # display only
        result = result * 10 + digit
        roles[i] = 'digit'                              # display only
        rec('digit', digit=digit, old=old)
        i += 1
    if i < n:
        roles[i] = 'stop'                               # display only
        rec('stop')
    rec('done', ans=result * sign)
    assert result * sign == Solution().myAtoi(s)
    return events


def fmt(v):
    return f'{v:,}'


LOOK = {'space': 'gold', 'sign': 'window', 'digit': 'good', 'stop': 'bad'}
STEP_OF = {'start': 1, 'space': 1, 'empty': 1, 'sign': 2, 'nosign': 2, 'digit': 3, 'limit': 3, 'stop': 3, 'done': 3}


def build(s, subtitle, notes=None):
    notes = notes or {}
    sc = Scene('#8 String to Integer: spaces, one sign, digits', subtitle)
    legend = [(style('gold')[1], 'space, skipped'), (style('window')[1], 'sign'),
              (style('good')[1], 'digit, used'), (style('bad')[1], 'where it stops')]
    n = len(s)
    cell = min(56, 500 // n - 6)
    seen = {}
    for e in trace(s):
        k = e['kind']
        seen[k] = seen.get(k, 0) + 1
        styles = {j: LOOK[r] for j, r in e['roles'].items()}
        if k in ('start', 'nosign'):
            styles[e['i']] = 'active'
        chars = ['␣' if c == ' ' else c for c in s]
        now = STEP_OF[k]
        doors = [(f'{d}. {t}', 'active' if d == now and k != 'done' else ('muted' if d < now or k == 'done' else None))
                 for d, t in ((1, 'spaces'), (2, 'one sign'), (3, 'digits'))]
        if k == 'digit':
            line = f"result = {fmt(e['old'])} × 10 + {e['digit']} = {fmt(e['result'])}"
        elif k == 'limit':
            line = f"result {fmt(e['result'])} > {fmt(LIMIT)}"
        elif k in ('done', 'empty'):
            line = f"answer: {fmt(e['ans'])}"
        else:
            line = ''
        cap, sub, hold = words(e, s, seen)
        if (k, seen[k]) in notes:
            sub, hold = notes[(k, seen[k])], (END if k in ('done', 'limit') else KEY)
        sign = '-' if e['sign'] is None else ('plus' if e['sign'] == 1 else 'minus')
        rows = [('i', e['i']), ('sign', sign, 'window'),
                ('result', '-' if e['result'] is None else fmt(e['result']), 'good')]
        if k in ('done', 'limit'):
            rows.append(('answer', fmt(e['ans']), 'good'))
        sc.frame([ChipsView(doors, 'Step'),
                  ArrayView(chars, styles, pointers={'i': e['i'] if e['i'] < n else None}, cell=cell),
                  TextView([line], size=18)],
                 cap, sub, hold, side=MapView(rows, 'State', headers=('', '')), legend=legend)
    return sc


def words(e, s, seen):
    k, i = e['kind'], e['i']
    count = seen[k]
    ch = s[i] if i < len(s) else ''
    if k == 'start':
        return ("Read the number at the front of this text, in three steps.",
                "The position i only ever moves forward, and a finished step never comes back.", STEP)
    if k == 'space':
        return (f"Position {i} is a space: skip it.",
                "Step 1 skips every space in front of the number." if count == 1 else "", STEP if count == 1 else 0.7)
    if k == 'empty':
        return ("The text ends before any number starts. The answer is 0.", "", END)
    if k == 'sign':
        name = 'minus' if e['sign'] == -1 else 'plus'
        return (f"Position {i} is a {name} sign. Remember it, and step 2 is over.",
                "Only one sign is allowed. Anything after this has to be a digit.", KEY)
    if k == 'nosign':
        return (f"Position {i} is not a sign, so the number counts as positive.", "", STEP)
    if k == 'digit':
        if e['result'] == 0:
            return (f"The digit {e['digit']}: result is 0 times 10 plus 0, still 0.",
                    "So a zero in front disappears, with no rule of its own.", KEY if count == 1 else 0.8)
        if e['old'] == 0:
            return (f"The digit {e['digit']}: result is {fmt(e['result'])}.", "", STEP)
        return (f"The digit {e['digit']}: {fmt(e['old'])} times 10 plus {e['digit']} is {fmt(e['result'])}.",
                "Times 10 moves the earlier digits up one place." if count <= 3 else "", STEP if count <= 3 else 0.9)
    if k == 'limit':
        return (f"result is above {fmt(LIMIT)}, so one more digit can't fit in 32 bits.",
                f"Return the nearest limit: {fmt(e['ans'])}.", END)
    if k == 'stop':
        return (f"Position {i} is '{ch}', which isn't a digit. Stop reading.", "Whatever comes after it doesn't matter.", STEP)
    if e['result'] and e['sign'] == -1:
        return (f"The text has ended. Put the minus back: {fmt(e['ans'])}.", "One trip through the text, left to right.", END)
    return (f"The answer is {fmt(e['ans'])}.", "One trip through the text, left to right.", END)


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    samples = {'42': 42, '   -042': -42, '1337c0d3': 1337, '0-1': 0, 'words and 987': 0}
    for s, want in samples.items():                     # both first attempts pass every sample
        assert Solution().myAtoi(s) == want == first_attempt(s, limit=False) == first_attempt(s, one_sign=False)
    assert Solution().myAtoi(HARD_LOW) == -2147483648 and first_attempt(HARD_LOW, limit=False) == -91283472332
    assert Solution().myAtoi(HARD_SIGNS) == 0 and first_attempt(HARD_SIGNS, one_sign=False) == -12
    low = build(HARD_LOW, 's = "-91283472332". Too low for 32 bits, so the answer is -2,147,483,648.', {
        ('digit', 9): "That's above 214,748,364, and there are more digits to come.",
        ('limit', 1): "It's checked before multiplying. The nearest limit for a minus is -2,147,483,648.",
    })
    signs = build(HARD_SIGNS, 's = "  +-12". The answer is 0, not -12.', {
        ('sign', 1): "What happens at the next character, which is a second sign?",
        ('stop', 1): "A second sign isn't a sign. Reading signs in a loop would carry on and return -12.",
        ('done', 1): "No digits were read, so result is still 0. No special rule was needed.",
    })
    return [
        (low, "Far below the lowest 32-bit number. Code with no limit passes all five samples and returns "
              "-91,283,472,332 here; the answer is -2,147,483,648."),
        (signs, "Two signs in a row. Code that reads signs in a loop passes all five samples and returns -12 here; "
                "only one sign is allowed, so the answer is 0."),
    ]


def main():
    args = cli()
    sc = build(TEXT, 's = "   -042". Skip spaces, take one sign, read digits, stop.')
    finish(sc, 8, "Watch the step labels: once a step is finished it never comes back, so a character's place decides "
                  "what it means.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
