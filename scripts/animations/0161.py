#!/usr/bin/env python3
"""#161 One Edit Distance: the first difference and the two lengths settle everything.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. Its `return` lines sit in try/finally
so that the comparison of the two tails can be shown one character at a time.
"""
import os
import sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

S, T = 'ab', 'acb'                                    # LeetCode example 1: true
SAMPLES = [((S, T), True), (('', ''), False)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, i), replace the second caption line and hold the frame.
# 1) Comparing which letters are used, and not where, says true.
HARD_LETTERS = ('cola', 'coral')
NOTES_LETTERS = {
    ('start', None): "Same letters, plus one r. Anyone counting letters would stop here and say yes.",
    ('extra', 2): "The one edit is spent on this r. There's nothing left to fix any later difference.",
    'done': "The only letter that's new is r, but the others have changed order too. Counting letters says true, and the answer is false.",
}
# 2) Counting the differences met inside the loop finds none, and says false.
HARD_END = ('cared', 'care')
NOTES_END = {
    ('same', 3): "Four positions, and not one difference. Count differences and you'd have zero edits, so you'd say no.",
    'done': "The one edit is the d at the end, which the loop never reached. That's what the last line is for.",
}


class Solution:
    """The notebook's solution, to cross-check the traced run."""
    def isOneEditDistance(self, s, t):
        if len(s) > len(t):
            return self.isOneEditDistance(t, s)
        if len(t) - len(s) > 1:
            return False
        for i in range(len(s)):
            if s[i] != t[i]:
                if len(s) == len(t):
                    return s[i + 1:] == t[i + 1:]
                else:
                    return s[i:] == t[i + 1:]
        return len(s) + 1 == len(t)


def count_letters(s, t):
    """First attempt 1: the letters used differ by at most one each way, and by at least one."""
    a, b = Counter(s), Counter(t)
    return max(sum((a - b).values()), sum((b - a).values())) == 1


def count_differences(s, t):
    """First attempt 2: walk along both, count the differences met, and say yes if there was one."""
    if abs(len(s) - len(t)) > 1:
        return False
    i = j = edits = 0
    while i < len(s) and j < len(t):
        if s[i] == t[j]:
            i, j = i + 1, j + 1
        else:
            edits += 1
            i += len(s) >= len(t)
            j += len(t) >= len(s)
    return edits == 1


def trace(s, t):
    events = []

    def rec(kind, s, t, **kw):
        events.append(dict(kind=kind, s=s, t=t, **kw))

    def tails(s, t, i, j, ans):                                # display only: one frame per pair, up to the first mismatch
        while i < len(s) and j < len(t):
            rec('tail', s, t, i=i, j=j, ok=s[i] == t[j])
            if s[i] != t[j]:
                break
            i, j = i + 1, j + 1
        rec('done', s, t, i=i, j=j, ans=ans, why='tail')

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def isOneEditDistance(self, s: str, t: str) -> bool:
            if len(s) > len(t):
                rec('swap', s, t)
                return self.isOneEditDistance(t, s)
            if len(t) - len(s) > 1:
                return False
            rec('start', s, t)
            for i in range(len(s)):
                if s[i] != t[i]:
                    rec('diff', s, t, i=i)
                    if len(s) == len(t):
                        rec('replace', s, t, i=i)
                        try:
                            return s[i + 1:] == t[i + 1:]
                        finally:
                            tails(s, t, i + 1, i + 1, s[i + 1:] == t[i + 1:])
                    else:
                        rec('extra', s, t, i=i)
                        try:
                            return s[i:] == t[i + 1:]
                        finally:
                            tails(s, t, i, i + 1, s[i:] == t[i + 1:])
                rec('same', s, t, i=i)
            try:
                return len(s) + 1 == len(t)
            finally:
                rec('done', s, t, ans=len(s) + 1 == len(t), why='end')

    Solution().isOneEditDistance(s, t)
    return events


def words(e, notes):
    k, s, t, i = e['kind'], e['s'], e['t'], e.get('i')
    note = (notes or {}).get('done' if k == 'done' else (k, i))
    key = lambda plain='': (note or plain, KEY if note or plain else STEP)
    if k == 'swap':
        return (f"{s} is longer than {t}, so swap them. From here on, s is the shorter one.",
                note or "Deleting from one string is the same as inserting into the other, so one case is enough.", STEP)
    if k == 'start':
        d = len(t) - len(s)
        return (f"The lengths are {len(s)} and {len(t)}: " + ("equal. So the edit can only be a replacement." if not d else "one apart. So t must have one extra character."),
                note or "More than one apart, and we'd stop right here.", KEY if note else STEP)
    if k == 'same':
        return (f"Position {i}: {s[i]} and {t[i]} match. Keep going.", *key())
    if k == 'diff':
        return (f"Position {i}: {s[i]} and {t[i]} are different. This is where the one edit has to go.",
                *key("Which edit is it? The lengths decide." if notes is None else ''))
    if k == 'replace':
        return (f"Same length, so it's a replacement. Step over position {i} in both strings.", *key())
    if k == 'extra':
        return (f"t is longer, so its {t[i]} is the extra one. Step over it in t only.",
                *key(f"The {s[i]} in s still needs a partner. That's why it's s from {i}, and t from {i + 1}." if notes is None else ''))
    if k == 'tail':
        return ((f"{s[i]} and {t[e['j']]} match." if e['ok'] else f"{s[i]} and {t[e['j']]} are different, and the one edit is already spent."), *key())
    if e['why'] == 'end':
        cap = f"No difference anywhere, and t has one more character, {t[-1]}. The answer is true." if e['ans'] else "No difference anywhere, and the lengths are equal. Zero edits, so the answer is false."
        plain = "Equal strings would reach this line too, and there the answer is false."
    else:
        cap = "Everything after the edit matches, so the answer is true." if e['ans'] else "The rest doesn't match, so the answer is false."
        plain = "One pass along the strings, and nothing to try twice: O(n) time."
    return cap, note or plain, END


def build(pair, subtitle, notes=None):
    sc = Scene('#161 One Edit Distance: spend the edit at the first difference', subtitle, side_width=250)
    legend = [(ACTIVE, 'comparing'), (style('good')[1], 'matches'), (style('gold')[1], 'the edit'), (style('bad')[1], "doesn't match")]
    spent = None                                               # (index in s or None, index in t) once the edit is placed
    for e in trace(*pair):
        k, s, t, i = e['kind'], e['s'], e['t'], e.get('i')
        a, b, pa, pb = {}, {}, {}, {}
        if k in ('same', 'diff'):
            for x in range(i):
                a[x] = b[x] = 'good'
            a[i] = b[i] = 'good' if k == 'same' else 'bad'
            pa = pb = {'i': i}
        elif k in ('replace', 'extra', 'tail') or (k == 'done' and e['why'] == 'tail'):
            if k in ('replace', 'extra'):
                spent = (i if k == 'replace' else None, i)
            p = spent[1]
            for x in range(p):
                a[x] = b[x] = 'good'
            b[p] = 'gold'
            if spent[0] is not None:
                a[p] = 'gold'
            si, tj = (p + 1 if spent[0] is not None else p, p + 1) if k in ('replace', 'extra') else (i, e['j'])
            start = p + 1 if spent[0] is not None else p
            for x in range(start, si):
                a[x] = 'good'
            for x in range(p + 1, tj):
                b[x] = 'good'
            if k == 'tail':
                a[i] = b[e['j']] = 'good' if e['ok'] else 'bad'
            if k == 'done' and not e['ans']:
                if i < len(s):
                    a[i] = 'bad'
                if e['j'] < len(t):
                    b[e['j']] = 'bad'
            if k != 'done':
                pa, pb = {'here': si}, {'here': tj}
        elif k == 'done':
            a = {x: 'good' for x in range(len(s))}
            b = dict(a)
            if e['ans']:
                b[len(t) - 1] = 'gold'
        views = [ArrayView(list(s), a, pointers=pa, title='s', cell=54), ArrayView(list(t), b, pointers=pb, title='t', cell=54)]
        rows = [('length of s', len(s), None), ('length of t', len(t), None)]
        if k in ('replace', 'extra', 'tail') or (k == 'done' and e['why'] == 'tail'):
            rows += [('edit', 'replace' if spent[0] is not None else f'insert {t[spent[1]]}', 'gold')]
            p = spent[1]
            rows += [('rest of s', s[p + (spent[0] is not None):] or '(empty)', None), ('rest of t', t[p + 1:] or '(empty)', None)]
        if k == 'done':
            if e['why'] == 'end':
                rows.append(('left over in t', t[len(s):] or 'nothing', 'gold' if e['ans'] else None))
            rows.append(('answer', str(e['ans']).lower(), 'good' if e['ans'] else 'bad'))
        cap, sub, hold = words(e, notes)
        sc.frame(views, cap, sub, hold, side=MapView(rows, 'What we know', headers=('what', 'value')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    ok = Solution().isOneEditDistance
    for pair, want in SAMPLES:                                 # both shortcuts pass both samples
        assert ok(*pair) == count_letters(*pair) == count_differences(*pair) == want == trace(*pair)[-1]['ans']
    assert ok(*HARD_LETTERS) is False is trace(*HARD_LETTERS)[-1]['ans'] and count_letters(*HARD_LETTERS) is True
    assert ok(*HARD_END) is True is trace(*HARD_END)[-1]['ans'] and count_differences(*HARD_END) is False
    return [
        (build(HARD_LETTERS, 'Hard example: s = "cola", t = "coral". The same letters plus one r, in a different order. Answer false.', NOTES_LETTERS),
         "cola and coral use the same letters, plus one r. Compare which letters are used and both samples pass, but here you'd "
         "say true. The order is different, so the answer is false."),
        (build(HARD_END, 'Hard example: s = "cared", t = "care". The only difference is past the end of the shorter one. Answer true.', NOTES_END),
         "The longer string comes first, and the extra letter is at the very end. Count the differences you meet along the way and "
         "both samples pass, but here you'd meet none and say false. The answer is true."),
    ]


def main():
    args = cli()
    sc = build((S, T), f's = "{S}", t = "{T}"')
    assert trace(S, T)[-1]['ans'] is True
    finish(sc, 161, "Watch the first difference, b against c. The lengths say it's an extra letter in t, so only t steps over it, "
                    "and b still gets its partner.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
