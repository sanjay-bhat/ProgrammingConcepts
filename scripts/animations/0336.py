#!/usr/bin/env python3
"""#336 Palindrome Pairs: cut each word everywhere and look up the mirror image that's missing.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

WORDS = ["abcd", "dcba", "lls", "s", "sssll"]         # LeetCode example 1
SAMPLES = [WORDS, ["bat", "tab", "cat"], ["a", ""]]

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# Notes are keyed by (kind, word, cut) or by kind, replace the second caption line and hold the frame.
# 1) Only looking for a partner in front (with the empty word handled separately).
HARD_END = ["race", "car", "s", "sll"]
NOTES_END = {
    ('front', 'race', 0): "With nothing on the left, the partner would have to be the whole word backwards.",
    ('end+', 'race', 3): "The longer word comes first this time, so its partner goes at the end.",
    ('end+', 'sll', 1): "The same letters as s and lls in LeetCode's first example, but the other way round.",
    'done': "Look only for partners in front and you'd find no pairs at all here.",
}
# 2) Stopping as soon as a word has found one partner.
HARD_MANY = ["abacab", "bacab", "bac", "bacaba"]
NOTES_MANY = {
    ('front+', 'abacab', 0): "That's one partner in front. Don't stop here: another cut can give another one.",
    ('front+', 'abacab', 1): "A second partner in front, and a different answer.",
    ('front+', 'abacab', 3): "And a third. Each cut that leaves a palindrome on the left can have its own partner.",
    'done': "Stop at the first partner on each side and you'd find 3 of the 5.",
}


def every_pair(words):
    """The definition: join every two words and read the result backwards."""
    return sorted([i, j] for i, a in enumerate(words) for j, b in enumerate(words) if i != j and a + b == (a + b)[::-1])


def front_only(words):
    """The first attempt that only puts partners in front, with a special case for the empty word."""
    at = {w: i for i, w in enumerate(words)}
    out = [[at[w[j:][::-1]], i] for i, w in enumerate(words) for j in range(len(w) + 1)
           if w[:j] == w[:j][::-1] and at.get(w[j:][::-1], i) != i]
    if '' in at:
        out += [[i, at['']] for i, w in enumerate(words) if w and w == w[::-1]]
    return sorted(out)


def first_partner(words):
    """The first attempt that stops after one partner in front and one at the end."""
    at, out = {w: i for i, w in enumerate(words)}, []
    for i, w in enumerate(words):
        cuts = [(w[:j], w[j:]) for j in range(len(w) + 1)]
        front = [at[b[::-1]] for a, b in cuts if a == a[::-1] and at.get(b[::-1], i) != i]
        end = [at[a[::-1]] for a, b in cuts if b and b == b[::-1] and at.get(a[::-1], i) != i]
        out += [[p, i] for p in front[:1]] + [[i, p] for p in end[:1]]
    return sorted(out)


def trace(words):
    events, result = [], []

    def rec(kind, i=0, j=0, rev=None, hit=None):
        events.append(dict(kind=kind, i=i, j=j, rev=rev, hit=hit, result=[list(p) for p in result]))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def palindromePairs(self, words: list[str]) -> list[list[int]]:
            nonlocal result
            lookup = {w: i for i, w in enumerate(words)}
            rec('start')
            result = []

            for i, w in enumerate(words):
                for j in range(len(w) + 1):
                    left, right = w[:j], w[j:]
                    if left != left[::-1] and not (right and right == right[::-1]):      # display only
                        rec('split', i, j)
                    if left == left[::-1]:
                        rev = right[::-1]
                        rec('front', i, j, rev, lookup.get(rev))
                        if rev in lookup and lookup[rev] != i:
                            result.append([lookup[rev], i])
                            rec('front+', i, j, rev, lookup[rev])
                    if right and right == right[::-1]:
                        rev = left[::-1]
                        rec('end', i, j, rev, lookup.get(rev))
                        if rev in lookup and lookup[rev] != i:
                            result.append([i, lookup[rev]])
                            rec('end+', i, j, rev, lookup[rev])
            try:                                                # so the step is tied to the return line
                return result
            finally:
                rec('done')

    assert sorted(Solution().palindromePairs(words)) == every_pair(words)
    return events


def words_for(e, words, notes):
    k, j = e['kind'], e['j']
    w = words[e['i']]
    left, right, rev = w[:j], w[j:], e['rev']
    note = (notes or {}).get(k if k == 'done' else (k, w, j))
    if k == 'start':
        return ("Put every word in a map, so we can ask whether a word exists in one step.",
                "Then take each word, cut it in every place, and work out which partner it would need.", STEP)
    if k == 'split':
        if not right:
            return f"Cut {w} after the last letter. The whole word isn't a palindrome.", "", QUICK
        return f"Cut {w} into {left} and {right}. Neither part is a palindrome, so this cut can't work.", "", 0.8
    if k in ('front', 'end'):
        mid, other = (left, right) if k == 'front' else (right, left)
        where = 'in front' if k == 'front' else 'at the end'
        if not mid:
            cap = f"Cut {w} before the first letter. The whole word needs its mirror image {where}: {rev}."
        elif not other:
            cap = f"{w} is a palindrome all by itself. It would go with an empty word {where}."
        else:
            cap = f"The {'left' if k == 'front' else 'right'} part, {mid}, is a palindrome. So {other} needs its mirror image {where}: {rev}."
        got = ("That's the word itself, and a word can't be its own partner." if e['hit'] == e['i'] else
               "It's in the map." if e['hit'] is not None else "It isn't in the map.")
        return cap, note or got, KEY if note else 1.0
    if k in ('front+', 'end+'):
        a, b = (rev, w) if k == 'front+' else (w, rev)
        pair = [e['hit'], e['i']] if k == 'front+' else [e['i'], e['hit']]
        big = note or (notes is None and left and right)
        return (f"{a} then {b} makes {a + b}, which reads the same backwards. Add the pair {pair[0]}, {pair[1]}.",
                note or (f"The {left if k == 'front+' else right} sits in the middle, with matching ends on both sides." if left and right else
                         "One word is the other one backwards."), KEY if big else STEP)
    n = len(e['result'])
    return (f"Every word has been cut in every place. There are {n} pairs.",
            note or "We never joined two words just to see if they'd work.", END)


def build(words, subtitle, notes=None):
    sc = Scene('#336 Palindrome Pairs: which partner is missing?', subtitle, side_width=270)
    legend = [(style('good')[1], 'a palindrome: the middle'), (ACTIVE, 'needs a mirror image'), (style('window')[1], 'the partner')]
    for e in trace(words):
        k, i, j = e['kind'], e['i'], e['j']
        w = words[i]
        main = []
        if k in ('start', 'done'):
            main = [ChipsView([(f'{q}: {x or "(empty)"}', 'plain') for q, x in enumerate(words)], 'words')]
        else:
            front = k in ('front', 'front+')
            st = {}
            if k != 'split':
                st = {q: 'good' if (q < j) == front else 'active' for q in range(len(w))}
            main = [TextView([f'word {i}, cut at {j}'], size=14), ArrayView(list(w), styles=st, cuts=[j], cell=56, indices=False)]
            if k != 'split':
                p = list(e['rev'])
                full = p + list(w) if front else list(w) + p
                off = len(p) if front else 0
                fs = {off + q: s for q, s in st.items()} | {(q if front else len(w) + q): 'window' for q in range(len(p))}
                size = min(56, 540 // max(1, len(full)) - 6)
                ok = k.endswith('+')
                main += [TextView(['the two words together' if ok else 'what we would need'], size=14),
                         ArrayView(full, styles=fs, cell=size, indices=False)]
        main.append(ChipsView([(f'[{a},{b}]', 'good') for a, b in e['result']], 'pairs found'))
        rows = [(x or '(empty)', q, 'good' if q == e['hit'] and q != i else 'active' if q == i and k not in ('start', 'done') else None)
                for q, x in enumerate(words)]
        cap, sub, hold = words_for(e, words, notes)
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'All the words', headers=('word', 'position')),
                 counters={'pairs': len(e['result'])}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for words in SAMPLES:                                      # both shortcuts pass all three samples
        assert every_pair(words) == front_only(words) == first_partner(words)
    assert every_pair(HARD_END) == [[0, 1], [3, 2]] and front_only(HARD_END) == []
    assert len(every_pair(HARD_MANY)) == 5 and len(first_partner(HARD_MANY)) == 3
    return [
        (build(HARD_END, 'Hard example: the longer word comes first, so the partner goes at the end.', NOTES_END),
         "Both pairs have the longer word first. Looking only for a partner in front passes all three samples, but here it finds "
         "nothing. There are 2 pairs."),
        (build(HARD_MANY, 'Hard example: one word has three different partners in front.', NOTES_MANY),
         "The first word fits behind three different partners. Stopping at the first one passes all three samples, but here it finds "
         "3 pairs. There are 5."),
    ]


def main():
    args = cli()
    sc = build(WORDS, 'words = ["abcd","dcba","lls","s","sssll"]. Which two words make a palindrome, one after the other?')
    finish(sc, 336, "Watch lls get cut after ll: that part can be the middle, so all that's missing is an s in front.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
