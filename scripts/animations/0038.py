#!/usr/bin/env python3
"""#38 Count and Say: read the current term aloud, one group of equal neighbours
at a time, and write down what you say. That's the next term.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import itertools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

N_SAMPLE = 4                               # LeetCode example 1: answer "1211"

# Hard example (interactive page only): n = 6, answer "312211". Two first attempts
# pass both samples (n = 4 and n = 1) and break on the way here:
#   counting each digit's TOTAL goes wrong at 1211 (three 1s, but not together): 132112
#   assuming a group is one or two digits goes wrong at 111221 (a group of three): 21112211
HARD_N = 6


class Solution:
    """The notebook's solution (comments dropped), to cross-check the traced run."""
    def countAndSay(self, n: int) -> str:
        current = '1'
        for _ in range(n - 1):
            nxt = []
            for ch, group in itertools.groupby(current):
                nxt.append(str(len(list(group))))
                nxt.append(ch)
            current = ''.join(nxt)
        return current


def totals(n):
    """First attempt: count every digit once, wherever its copies are."""
    s = '1'
    for _ in range(n - 1):
        s = ''.join(f'{s.count(c)}{c}' for c in dict.fromkeys(s))
    return s


def pairs(n):
    """First attempt: look one digit ahead, so a group is either one or two long."""
    s = '1'
    for _ in range(n - 1):
        out, i = '', 0
        while i < len(s):
            two = i + 1 < len(s) and s[i] == s[i + 1]
            out += ('2' if two else '1') + s[i]
            i += 2 if two else 1
        s = out
    return s


def trace(n):
    events, history = [], ['1']

    def rec(kind, **kw):
        events.append(dict(kind=kind, current=current, nxt=list(nxt), history=list(history), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    nxt = []                                            # display only
    current = '1'
    rec('start')
    for _ in range(n - 1):
        nxt = []
        pos = 0                                         # display only
        for ch, group in itertools.groupby(current):
            nxt.append(str(len(list(group))))
            count = int(nxt[-1])                        # display only
            rec('count', ch=ch, count=count, pos=pos)
            nxt.append(ch)
            rec('say', ch=ch, count=count, pos=pos)
            pos += count                                # display only
        spoken = current                                # display only
        current = ''.join(nxt)
        history.append(current)                         # display only
        rec('join', spoken=spoken)
    rec('done')
    assert current == Solution().countAndSay(n)
    return events


WORD = {1: 'one', 2: 'two', 3: 'three'}


def said(count, ch):
    return f"{WORD[count]} {ch}{'s' if count > 1 else ''}"


def build(n, subtitle, notes=None):
    notes = notes or {}
    sc = Scene('#38 Count and Say: read the term aloud', subtitle)
    legend = [(ACTIVE, 'group being read'), (style('muted')[1], 'already read'), (style('good')[1], 'next term')]
    width = max(len(x) for x in trace(n)[-1]['history'])
    cell = min(56, 420 // width - 6)
    groups = 0
    for e in trace(n):
        k, term = e['kind'], len(e['history'])
        groups += k == 'say'
        if k in ('count', 'say'):
            top, now, nxt = e['current'], term, e['nxt']
            lo, hi = e['pos'], e['pos'] + e['count'] - 1
            st = {i: 'muted' if i < lo else ('active' if i <= hi else 'plain') for i in range(len(top))}
            new = len(nxt) - 1
            nst = {i: 'active' if i == new or (k == 'say' and i == new - 1) else 'good' for i in range(len(nxt))}
            say = f'"{said(e["count"], e["ch"])}"'
        elif k == 'join':
            top, now, nxt = e['spoken'], term - 1, e['nxt']
            st, nst, say = {i: 'muted' for i in range(len(top))}, {i: 'good' for i in range(len(nxt))}, ''
        else:
            top, now, nxt = e['current'], term, []
            st = {i: 'good' if k == 'done' else 'plain' for i in range(len(top))}
            nst, say = {}, ''
        cells = list(nxt) + [''] * ((len(e['nxt']) or 1) - len(nxt))
        main = [ArrayView(list(top), st, indices=False, title=f'term {now}', cell=cell,
                          window=(e['pos'], e['pos'] + e['count'] - 1) if k in ('count', 'say') else None),
                TextView([say or ' '], size=22)]
        if k != 'done' and k != 'start':
            main.append(ArrayView(cells, nst, indices=False, title=f'term {now + 1}', cell=cell))
        cap, sub, hold = words(e, term, n, groups)
        key = (k, e['current'], e.get('pos'))
        if key in notes:
            sub, hold = notes[key], KEY
        elif k in notes:
            sub = notes[k]
        rows = [(f'term {i + 1}', s, 'good' if i + 1 == n else None) for i, s in enumerate(e['history'])]
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Terms so far', headers=('', '')), legend=legend)
    return sc


def words(e, term, n, groups):
    k = e['kind']
    if k == 'start':
        return ('Term 1 is given: it is "1".', f"To reach term {n}, read aloud {n - 1} times.", STEP)
    if k == 'count':
        first = groups == 0
        return (f"The next group of equal neighbours is {said(e['count'], e['ch'])}. Write the count, {e['count']}.",
                "First how many." if first else "", STEP)
    if k == 'say':
        first = groups == 1
        return (f"Then write the digit itself, {e['ch']}.",
                "Then of what. Count and digit, in that order." if first else "", STEP if groups <= 4 else 0.9)
    if k == 'join':
        return (f"Term {term - 1} has been read to the end. Term {term} is {e['current']}.",
                "What was said is the next term." if term == 2 else "", STEP)
    return (f"That was {n - 1} readings. Term {n} is {e['current']}.",
            "Each term is built only from the one before it.", END)


def hard():
    """Harder input for the interactive page (scripts/motion_build.py)."""
    for v, want in ((4, '1211'), (1, '1')):             # both first attempts pass both samples
        assert Solution().countAndSay(v) == totals(v) == pairs(v) == want
    assert totals(5) == '3112' and Solution().countAndSay(5) == pairs(5) == '111221'
    assert Solution().countAndSay(HARD_N) == '312211'
    assert totals(HARD_N) == '132112' and pairs(HARD_N) == '21112211'
    sc = build(HARD_N, 'n = 6. The answer is "312211".', {
        ('count', '1211', 0): "There are three 1s in this term, but only one before the 2. Count neighbours, not totals.",
        ('count', '1211', 2): "The same digit again, and it's a new group. Counting totals would have made this term 3112.",
        ('count', '111221', 0): "A group of three. Code that only checks whether the next digit is the same would say two 1s, one 1.",
        'done': "Counting totals gives 132112 here, and pairing up neighbours gives 21112211.",
    })
    return sc, ("Two traps the samples don't show. In 1211 the 1s aren't all together, so counting totals ends at 132112. "
                "In 111221 a group has three digits, so code that only handles pairs ends at 21112211. The answer is 312211.")


def main():
    args = cli()
    sc = build(N_SAMPLE, 'n = 4. Read each term aloud to get the next one.', {
        ('count', '11', 0): "Equal digits next to each other are said together, as one group.",
        ('count', '21', 1): "The digit changed, so this is a new group.",
    })
    finish(sc, 38, "Watch 11 being read: the two 1s stand next to each other, so they're one group, \"two 1s\", and the "
                   "next term is 21.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
