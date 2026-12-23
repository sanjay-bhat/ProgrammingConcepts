#!/usr/bin/env python3
"""#318 Maximum Product of Word Lengths: one switch per letter, then compare whole rows of switches.

The trace comes from running the notebook's Python solution with a recorder
added. The test for a pair sits inside a generator, so its recorder shares that line;
the other algorithm lines are unchanged.
"""
import os
import sys
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ['abcw', 'baz', 'foo', 'bar', 'xtfn', 'abcdef']          # LeetCode example 1
SAMPLES = [MAIN, ['a', 'ab', 'abc', 'd', 'cd', 'bcd', 'abcd'], ['a', 'aa', 'aaa', 'aaaa']]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by ('mask', i), ('pair', i, j) or 'done' and hold the frame.
# 1) Multiplying the numbers of switches instead of the lengths.
HARD_BITS = ['poppy', 'lamp', 'queue', 'wolf', 'assess', 'dog']
NOTES_BITS = {
    ('mask', 0): "Three times p, but it's one switch, and it just stays on. The row has 3 letters, and the word has 5.",
    ('pair', 0, 4): "Count the switches, and it's only 3 x 3 = 9. The row can't tell you how long a word is.",
    ('pair', 2, 3): "By switches this would be 3 x 4 = 12, and no pair gets more than that. By length it's 20, which isn't enough.",
    'done': "Multiplying the numbers of switches would have given 12.",
}
# 2) One length per mask in a dictionary, the last word wins.
HARD_SAME = ['banana', 'kick', 'nab', 'moss', 'sock', 'elm']
NOTES_SAME = {
    ('mask', 2): "The same letters as banana, so the same row. As a key in a dictionary, nab's length 3 would overwrite banana's 6.",
    ('pair', 0, 1): "This is the pair that gets lost if banana's 6 was overwritten. You'd see 3 x 4 = 12 here.",
    'done': "With the last length for each row, the best would be kick and moss, and you'd answer 16. Keep the longest one.",
}


def best_pair(words):
    """The slow, certain answer, straight from the letters."""
    return max((len(a) * len(b) for a, b in combinations(words, 2) if not set(a) & set(b)), default=0)


def by_switches(words):
    """First attempt 1: multiply how many different letters the words have."""
    return max((len(set(a)) * len(set(b)) for a, b in combinations(words, 2) if not set(a) & set(b)), default=0)


def last_length(words):
    """First attempt 2: a dictionary from mask to length, overwritten by each word."""
    d = {frozenset(w): len(w) for w in words}
    return max((d[a] * d[b] for a, b in combinations(d, 2) if not a & b), default=0)


def trace(words):
    events = []
    st = {'masks': [], 'best': 0, 'at': None}

    def rec(kind, **kw):
        if kind == 'pair':                                     # keep the best product so far, for the picture
            i, j = kw['pair']
            kw['fits'] = not st['masks'][i] & st['masks'][j]
            kw['product'] = len(words[i]) * len(words[j])
            kw['better'] = kw['fits'] and kw['product'] > st['best']
            if kw['better']:
                st['best'], st['at'] = kw['product'], (i, j)
        events.append(dict(kind=kind, masks=list(st['masks']), best=st['best'], at=st['at'], **kw))
        return True

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxProduct(self, words):
            masks = [0] * len(words)
            st['masks'] = masks
            rec('start')
            for i, word in enumerate(words):
                for ch in word:
                    masks[i] |= 1 << (ord(ch) - ord('a'))
                rec('mask', i=i)
            try:                                               # so the last step is tied to the return line
                return max(
                    (len(words[i]) * len(words[j])
                     for i in range(len(words))
                     for j in range(i + 1, len(words))
                     if (masks[i] & masks[j] == 0, rec('pair', pair=(i, j)))[0]),
                    default=0
                )
            finally:
                rec('done')

    assert Solution().maxProduct(words) == st['best'] == best_pair(words)
    return events


def listed(cs):
    return cs[0] if len(cs) == 1 else ', '.join(cs[:-1]) + ' and ' + cs[-1]


def words_for(e, words, notes, seen):
    k, own, notes = e['kind'], notes is None, notes or {}
    if k == 'start':
        return ("Two words that share no letter, with the largest product of their lengths.",
                "Each word gets a row of switches, one per letter. Only the letters that come up are drawn here.", 2.4)
    if k == 'mask':
        w = words[e['i']]
        note = notes.get(('mask', e['i']))
        cs = sorted(set(w))
        return (f"{w}: turn on {listed(cs)}.",
                note or ("There are two o's, but it's one switch. It just stays on." if own and w == 'foo' else ''),
                KEY if note else 2.0 if own and w == 'foo' else 0.8)
    if k == 'done':
        i, j = e['at']
        return (f"Every pair is checked. The best is {words[i]} and {words[j]}: {e['best']}.",
                notes.get('done') or f"{len(words)} words were read once each, and each of the {len(words) * (len(words) - 1) // 2} pairs took one comparison.", END)
    i, j = e['pair']
    a, b = words[i], words[j]
    note = notes.get(('pair', i, j))
    if not e['fits']:
        both = sorted(set(a) & set(b))
        first = own and 'no' not in seen
        seen.add('no')
        return (f"{a} and {b} share {listed(both)}, so they don't count.",
                note or ("The two rows are compared in one step: is there a column where both switches are on?" if first else ''),
                KEY if note or first else 0.8)
    head = f"{a} and {b} share nothing: {len(a)} x {len(b)} = {e['product']}."
    if e['better']:
        first = own and 'yes' not in seen
        seen.add('yes')
        return head, note or ("There's no column with two switches on. It's the best so far." if first else "That's the best so far."), KEY if note or first or own else STEP
    return head, note or f"No better than {e['best']}.", KEY if note else 0.9


def build(words, subtitle, notes=None):
    sc = Scene('#318 Maximum Product of Word Lengths: one switch per letter', subtitle, side_width=210)
    legend = [(style('window')[1], 'switch is on'), (style('bad')[1], 'on in both words'), (style('good')[1], 'nothing in common')]
    letters = sorted(set(''.join(words)))
    size = 40 if len(letters) <= 13 else 36
    seen = set()
    for e in trace(words):
        k = e['kind']
        on = lambda r, c: e['masks'][r] >> (ord(letters[c]) - 97) & 1
        look = e.get('pair', ()) or ((e['i'],) if k == 'mask' else ())
        st = {}
        for r in range(len(words)):
            for c in range(len(letters)):
                if k == 'done':
                    st[(r, c)] = ('good' if on(r, c) else 'plain') if r in e['at'] else 'muted'
                elif k == 'pair' and r not in look:
                    st[(r, c)] = 'muted'
                elif on(r, c):
                    st[(r, c)] = 'window'
        if k == 'pair':
            i, j = e['pair']
            for c in range(len(letters)):
                if on(i, c) and on(j, c):
                    st[(i, c)] = st[(j, c)] = 'bad'
                elif e['fits']:
                    st.update({(r, c): 'good' for r in (i, j) if on(r, c)})
        if k == 'mask':
            st.update({(e['i'], c): 'active' for c in range(len(letters)) if on(e['i'], c)})
        vals = [[on(r, c) for c in range(len(letters))] for r in range(len(words))]
        table = DPTableView(vals, row_labels=words, col_labels=letters, styles=st, max_cell=size, font=16, gap=6)
        cap, sub, hold = words_for(e, words, notes, seen)
        lens = MapView([(w, len(w), 'active' if r in look else 'good' if k == 'done' and r in e['at'] else 'plain') for r, w in enumerate(words)],
                       title='length')
        sc.frame([table], cap, sub, hold, side=lens, counters={'best': e['best']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for ws in SAMPLES:                                         # both first attempts pass LeetCode's examples
        assert by_switches(ws) == last_length(ws) == best_pair(ws)
    assert best_pair(HARD_BITS) == 30 and by_switches(HARD_BITS) == 12
    assert best_pair(HARD_SAME) == 24 and last_length(HARD_SAME) == 16
    return [
        (build(HARD_BITS, 'Hard example: words that use the same letter again and again. Answer: 30.', NOTES_BITS),
         "The row of switches says which letters a word has, not how long it is. Multiplying the numbers of switches passes LeetCode's "
         "examples, because the best words there have no letter twice. Here it answers 12, and the answer is 30."),
        (build(HARD_SAME, 'Hard example: banana and nab have the same letters. Answer: 24.', NOTES_SAME),
         "It's a good idea to keep one length for each row of switches, because words with the same letters are interchangeable. But keep "
         "the longest. If the last word wins, nab replaces banana, and you'd answer 16. The answer is 24."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'words = {MAIN}')
    finish(sc, 318, "Watch the columns: a red column means both words have that letter. When there's no red one, the two lengths may be multiplied.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
