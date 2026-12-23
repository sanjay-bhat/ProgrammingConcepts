#!/usr/bin/env python3
"""#784 Letter Case Permutation: leave the letter, come back, change it, come back again.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import product
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 'a1b2'                                                   # LeetCode example 1
SAMPLES = [MAIN, '3z4']

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (kind, what the array holds) or 'start' / 'done', and hold the frame.
# 1) Only ever making letters large.
HARD_LARGE = 'T3a'
NOTES_LARGE = {
    'start': "The T is large already. If your second choice is always \"make it large\", nothing happens to it.",
    ('flip', 't3a'): "This is the step that gets lost if you only make letters large. The case has to flip.",
    'done': "If you only make letters large, you find T3a and T3A, twice each. The two strings with a small t are missing.",
}
# 2) replace() changes every copy of the letter at once.
HARD_TWICE = 'a1a'
NOTES_TWICE = {
    'start': "The same letter comes up twice. If you change letters with replace, both of them change together.",
    ('flip', 'a1A'): "Only the letter at position 2 is changed. The other a isn't touched.",
    ('flip', 'A1a'): "And now it's the first one alone. We change a position, not a letter.",
    'done': "With replace, you'd get a1a once and A1A three times. The two mixed ones would be missing.",
}


def by_product(s):
    """The certain answer: every combination of the two forms of each character."""
    return sorted(map(''.join, product(*[sorted({c.lower(), c.upper()}) for c in s])))


def only_large(s):
    """First attempt 1: leave the letter, then make it large."""
    out = []

    def go(i, cur):
        if i == len(s):
            out.append(cur)
            return
        go(i + 1, cur + s[i])
        if s[i].isalpha():
            go(i + 1, cur + s[i].upper())
    go(0, '')
    return sorted(out)


def with_replace(s):
    """First attempt 2: for each letter, add every string so far with that letter replaced."""
    out = [s]
    for c in s:
        if c.isalpha():
            out += [x.replace(c, c.upper()) for x in out]
    return sorted(out)


def trace(s):
    events = []
    st = {'calls': [], 'kept': True, 'found': []}

    def rec(kind, arr, i, **kw):
        events.append(dict(kind=kind, arr=''.join(arr), i=i, calls=list(st['calls']), found=list(st['found']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def letterCasePermutation(self, s: str) -> list[str]:
            result = []
            arr = list(s)
            rec('start', arr, 0)

            def backtrack(i: int) -> None:
                st['calls'].append(i)
                if st['kept'] and i:
                    rec('keep', arr, i)
                st['kept'] = True
                if i == len(arr):
                    result.append(''.join(arr))
                    st['found'].append(''.join(arr))
                    rec('found', arr, i)
                    st['calls'].pop()
                    return
                backtrack(i + 1)
                if arr[i].isalpha():
                    arr[i] = arr[i].upper() if arr[i].islower() else arr[i].lower()
                    rec('flip', arr, i)
                    st['kept'] = False
                    backtrack(i + 1)
                    arr[i] = arr[i].upper() if arr[i].islower() else arr[i].lower()
                    rec('back', arr, i)
                st['calls'].pop()

            backtrack(0)
            try:                                               # so the step is tied to the return line
                return result
            finally:
                rec('done', arr, 0)

    assert sorted(Solution().letterCasePermutation(s)) == by_product(s)
    return events


def size(c):
    return 'large' if c.isupper() else 'small'


def words(e, notes, seen):
    k, arr, i = e['kind'], e['arr'], e['i']
    own = notes is None
    note = (notes or {}).get(k) or (notes or {}).get((k, arr), '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return ("Two letters, so two forks. Every way down the tree is one string.",
                note or "Each letter is left alone first, and changed second. Digits have no choice.", KEY if note else 2.8)
    if k == 'keep':
        c = arr[i - 1]
        if c.isalpha():
            return f"Position {i - 1} is a {size(c)} {c}. Leave it as it is, and go on.", note, KEY if note else STEP
        return f"Position {i - 1} is a digit. There's only one way to go on.", note, KEY if note else 0.9
    if k == 'found':
        return (f"We're past the end. Copy down {arr}.", note or ("A copy, because the array goes on changing." if first else ''),
                KEY if note else 2.0 if first else STEP)
    if k == 'flip':
        c = arr[i]
        why = "The first way is done, so now it's the second one." if first else ''
        if own and i == 0:
            why = "Everything behind it is as it was at the start, so the same steps come again."
        return f"Back at position {i}. Change it to a {size(c)} {c}, and go on.", note or why, KEY if note or why else 1.8
    if k == 'back':
        c = arr[i]
        why = "Whoever called us finds the array just as they left it." if first else ''
        return f"Both ways are done. Change position {i} back to a {size(c)} {c}.", note or why, KEY if note or first and own else STEP
    return f"All {len(e['found'])} strings are found.", note or "Two choices for each of two letters: 2 times 2 is 4.", END


def build(s, subtitle, notes=None):
    sc = Scene('#784 Letter Case Permutation: every fork, both ways', subtitle, side_width=230)
    spots = [j for j, c in enumerate(s) if c.isalpha()]
    assert len(spots) == 2
    legend = [(ACTIVE, 'where we are'), (style('good')[1], 'finished string')]
    ids = [()] + [(a,) for a in (0, 1)] + [(a, b) for a in (0, 1) for b in (0, 1)]        # 0 = left alone, 1 = changed
    pos = {(): (0.5, 0.0), (0,): (0.22, 0.5), (1,): (0.78, 0.5), (0, 0): (0.06, 1.0), (0, 1): (0.38, 1.0), (1, 0): (0.62, 1.0), (1, 1): (0.94, 1.0)}
    edges = [(p[:-1], p) for p in ids if p]
    text, seen = {(): '·'}, set()
    for e in trace(s):
        k, i, arr = e['kind'], e['i'], e['arr']
        upto = i + 1 if k == 'flip' else i
        here = tuple(int(arr[j] != s[j]) for j in spots if j < upto)
        if here:
            end = spots[len(here)] if len(here) < 2 else len(s)
            text[here] = arr[:end] if len(here) < 2 else arr
        done = {tuple(int(f[j] != s[j]) for j in spots) for f in e['found']}
        ns = {p: 'good' if p in done else 'window' if p in text else 'muted' for p in ids}
        if k != 'done':
            ns[here] = 'active'
        es = {(p[:-1], p): 'active' for p in (here[:1], here[:2]) if p and k != 'done'}
        ast = {j: 'window' for j in spots}
        at = i if k == 'flip' or k == 'back' else i - 1 if k == 'keep' else None
        if at is not None:
            ast[at] = 'active'
        if k == 'found':
            ast = {j: 'good' for j in range(len(s))}
        main = [ArrayView(list(arr), styles=ast, title='arr', cell=50),
                GraphView(pos, edges, styles=ns, edge_styles=es, text={p: text.get(p, '') for p in ids}, height=170)]
        if e['found']:
            main.append(ChipsView([(f, 'good') for f in e['found']], title='Result'))
        cap, sub, hold = words(e, notes, seen)
        calls = [f'backtrack({c})' for c in e['calls']]
        sc.frame(main, cap, sub, hold, side=StackView(calls, 'Calls', empty='(none)'), counters={'found': len(e['found'])},
                 legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s in SAMPLES:                                           # both first attempts pass LeetCode's examples
        assert only_large(s) == with_replace(s) == by_product(s)
    assert only_large(HARD_LARGE) == ['T3A', 'T3A', 'T3a', 'T3a'] and len(by_product(HARD_LARGE)) == 4
    assert with_replace(HARD_TWICE) == ['A1A', 'A1A', 'A1A', 'a1a'] and len(by_product(HARD_TWICE)) == 4
    return [
        (build(HARD_LARGE, 'Hard example: s = "T3a". One letter is large already. Four strings.', NOTES_LARGE),
         "\"Leave the letter, then make it large\" passes both of LeetCode's examples, because all their letters are small. Here it finds T3a and T3A twice "
         "each, and nothing with a small t. The right answer has four different strings."),
        (build(HARD_TWICE, 'Hard example: s = "a1a". The same letter twice. Four strings.', NOTES_TWICE),
         "Changing a letter with replace changes every copy of it. That passes LeetCode's examples, where no letter comes up twice. Here it "
         "finds a1a once and A1A three times, and misses a1A and A1a."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 's = "a1b2"')
    finish(sc, 784, "Watch the array when we come back to a fork: the letter is changed back first, so the other half of the tree starts from the same string.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
