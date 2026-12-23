#!/usr/bin/env python3
"""#1048 Longest String Chain: leave out one letter at a time, and look the shorter word up.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from functools import lru_cache
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ["a", "b", "ba", "bca", "bda", "bdca"]                    # LeetCode example 1
SAMPLES = [(MAIN, 4), (["xbc", "pcxbcf", "xb", "cxbc", "pcxbc"], 5), (["abcd", "dbqca"], 1)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (word, place of the letter) or 'start' / 'done', and hold the frame.
# 1) Going on with the first word that fits.
HARD_FIRST = ["a", "ac", "ba", "bca", "bcda"]
NOTES_FIRST = {
    'start': "From a, the first word that fits is ac. But where would you go from there?",
    ('ac', 1): "This fits. But nothing in the list can come after ac, so it's a dead end.",
    ('ba', 0): "The same a can also go on with ba. The table keeps both ways open.",
    ('bca', 0): "This would be ac with its letters swapped, so it's another word. The dead end isn't used.",
    'done': "Always go on with the first word that fits, and you'd find a chain of 3 at most.",
}
# 2) Checking only whether the short word is hidden in the long one, however many letters are added.
HARD_GAP = ["abcd", "b", "xabcyd", "bd", "abd"]
NOTES_GAP = {
    'start': "The letters of abcd are all in xabcyd, in the right order. Is that enough?",
    ('xabcyd', 0): "One letter less is still five letters. The list has no word with five letters, so this can't work.",
    ('xabcyd', 4): "Even without the y, the x is still there. abcd is two letters away, not one.",
    'done': "If you only check for letters in the right order, xabcyd joins the chain, and you'd answer 5.",
}


def follows(a, b):
    """True if b is a with exactly one letter added."""
    return len(b) == len(a) + 1 and any(b[:i] + b[i + 1:] == a for i in range(len(b)))


def hidden(a, b):
    """True if the letters of a appear in b in the same order."""
    it = iter(b)
    return all(c in it for c in a)


def by_search(words):
    """The slow, certain answer: from each word, try every word that can follow."""
    @lru_cache(None)
    def longest(w):
        return 1 + max([longest(x) for x in words if follows(w, x)], default=0)
    return max(map(longest, words))


def first_that_fits(words):
    """First attempt 1: from each word, always go on with the first one that fits."""
    order, best = sorted(words, key=len), 0
    for i, w in enumerate(order):
        n = 1
        for x in order[i + 1:]:
            if follows(w, x):
                w, n = x, n + 1
        best = max(best, n)
    return best


def any_gap(words):
    """First attempt 2: a word can follow if the shorter one is hidden in it."""
    order, best = sorted(words, key=len), {}
    for w in order:
        best[w] = 1 + max([best[x] for x in best if len(x) < len(w) and hidden(x, w)], default=0)
    return max(best.values())


def trace(words):
    events = []
    st = {'words': [], 'chain_len': {}, 'result': 0}
    way = {}                                                     # recorder only: the chain that ends with each word

    def rec(kind, **kw):
        events.append(dict(kind=kind, words=list(st['words']), chain_len=dict(st['chain_len']), way=dict(way), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def longestStrChain(self, words):
            words.sort(key=len)
            st['words'] = words
            rec('start', result=0)
            chain_len: dict[str, int] = {}
            st['chain_len'] = chain_len
            result = 1

            for word in words:
                chain_len[word] = 1
                way[word] = [word]
                if len(word) > 1:
                    rec('word', word=word, result=result)
                for i in range(len(word)):
                    predecessor = word[:i] + word[i+1:]
                    found = better = False
                    if predecessor in chain_len:
                        found, better = True, chain_len[predecessor] + 1 > chain_len[word]
                        if better:
                            way[word] = way[predecessor] + [word]
                        chain_len[word] = max(chain_len[word], chain_len[predecessor] + 1)
                    rec('cut', word=word, i=i, short=predecessor, found=found, better=better, result=result)
                result = max(result, chain_len[word])

            try:                                               # so the step is tied to the return line
                return result
            finally:
                rec('done', result=result)

    assert Solution().longestStrChain(list(words)) == by_search(tuple(words))
    return events


def words_for(e, note, seen):
    k = e['kind']
    if k == 'start':
        return ("Sort the words by length. A word can only follow one that's a letter shorter.",
                note or "So when we get to a word, everything that could come before it is finished.", KEY)
    if k == 'done':
        n = e['result']
        return f"The largest number in the table is {n}. That's the answer.", note or "The chain can end with any word, so we look at all of them.", END
    w = e['word']
    if k == 'word':
        first = k not in seen
        seen.add(k)
        return (f"Now {w}. On its own, it's a chain of 1. What could come before it?",
                "Leave out each of its letters once, and look the rest up." if first else '', KEY if first else 1.3)
    i, short = e['i'], e['short']
    if not short:
        return (f"The word {w} has only one letter. Nothing can come before it, so it's a chain of 1.", note, KEY if note else 1.6)
    cap = f"Without the {w[i]}, it's {short}."
    if not e['found']:
        return cap + " That's not in the list.", note, KEY if note else 1.1
    n = e['chain_len'][short]
    if e['better']:
        first = 'hit' not in seen
        seen.add('hit')
        return (f"{cap} That ends a chain of {n}, so {w} ends a chain of {n + 1}.",
                note or ("We don't have to follow the chain back. The table knows how long it is." if first else ''), KEY if note or first or n == 3 else 2.0)
    return f"{cap} That ends a chain of {n}, too. It's no better than what we have.", note, KEY if note else 1.8


def build(words, subtitle, notes=None):
    sc = Scene('#1048 Longest String Chain: which word could come before?', subtitle, side_width=270)
    legend = [(ACTIVE, 'word now'), (style('bad')[1], 'left out'), (style('good')[1], 'chain')]
    seen = set()
    for e in trace(words):
        k = e['kind']
        note = (notes or {}).get((e['word'], e['i']) if k == 'cut' else k, '')
        now = e.get('word')
        done = e['chain_len']
        chips = [(w, 'active' if w == now else 'good' if k == 'cut' and e['found'] and w == e['short'] else 'window' if w in done else 'plain') for w in e['words']]
        main = [ChipsView(chips, title='Words, short ones first', size=17)]
        if now:
            cut = e['i'] if k == 'cut' else None
            main.append(ArrayView(list(now), {x: 'bad' if x == cut else 'active' for x in range(len(now))}, title='word', cell=50, indices=False))
            if k == 'cut' and e['short']:
                main.append(ArrayView(list(e['short']), {x: 'good' if e['found'] else 'muted' for x in range(len(e['short']))}, title='rest', cell=50, indices=False))
            else:
                main.append(ArrayView([None] * max(1, len(now) - 1), {x: 'muted' for x in range(len(now))}, title='rest', cell=50, indices=False))
            main.append(ChipsView([(w, 'good') for w in e['way'][now]], title=f'Longest chain that ends with {now}', size=16))
        elif k == 'done':
            top = next(w for w in done if done[w] == e['result'])
            main.append(ChipsView([(w, 'good') for w in e['way'][top]], title='A longest chain', size=20))
        rows = [(w, str(n), 'active' if w == now else 'good' if k == 'cut' and e['found'] and w == e['short'] or k == 'done' and n == e['result'] else None) for w, n in done.items()]
        cap, sub, hold = words_for(e, note, seen)
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Longest chain', headers=('ends with', 'length')),
                 counters={'best': max([e['result']] + list(done.values()))}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for w, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert by_search(tuple(w)) == first_that_fits(w) == any_gap(w) == want
    assert by_search(tuple(HARD_FIRST)) == 4 and first_that_fits(HARD_FIRST) == 3
    assert by_search(tuple(HARD_GAP)) == 4 and any_gap(HARD_GAP) == 5
    return [
        (build(HARD_FIRST, 'Hard example: words = ["a","ac","ba","bca","bcda"]. The first word that fits is a dead end. Answer: 4.', NOTES_FIRST),
         "Start with each word and always go on with the first one that fits. That passes all three of LeetCode's examples. Here a leads to ac, and "
         "nothing follows. Starting from ba gives 3. The answer is 4, because a can go on with ba as well."),
        (build(HARD_GAP, 'Hard example: words = ["abcd","b","xabcyd","bd","abd"]. The last step adds two letters. Answer: 4.', NOTES_GAP),
         "Check only whether the letters of the short word appear in the long one, in the same order, and all three examples come out right. Here "
         "xabcyd contains abcd in that sense, but it has two more letters, not one. You'd answer 5 instead of 4."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: words = ["a","b","ba","bca","bda","bdca"]')
    finish(sc, 1048, "Watch bdca: leave out one letter at a time, and two of the four shorter words are in the list, each with a chain that only has to be continued.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
