#!/usr/bin/env python3
"""#423 Reconstruct Original Digits from English: the pile of letters, and the clue that gives each word away.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

EX1 = 'owoztneoer'
SAMPLES = [(EX1, '012'), ('fviefuro', '45')]
NAMES = 'zero one two three four five six seven eight nine'.split()

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by the word of the step, and hold the frame.
# 1) Look for the words in the pile, from zero to nine.
HARD_SEARCH = 'vewesotnseenv'
NOTES_SEARCH = {
    'start': "Look closely, and you'll find o, n and e. But was that really one of the words?",
    'two': "The o belongs to this two. So nothing is left to make a \"one\" with.",
    'seven': "There are two s, so both sevens go at once.",
    'one': "The o is long gone, and so there's no \"one\".",
    'done': "Look for words from zero to nine, and you'd take o, n and e for a one. The rest would then be useless.",
}
# 2) Use n as the clue for nine, instead of i.
HARD_N = 'nhfeeiitrnheeeitgv'
NOTES_N = {
    'start': "There's an h in three and in eight, and an i in five, eight and nine. So the order is what counts.",
    'eight': "Now one of the two h is gone, and the other one can only be from a three.",
    'five': "And that takes one more i away. Only the one from the nine is left.",
    'nine': "There are two n left, but only one i. That's because nine has two n.",
    'done': "Take n as the clue for nine, and you'd count two n, so two nines. The answer would be 35899.",
}


def look_for_words(s):
    """First attempt 1: is the word in the pile? Then take it out."""
    left, out = Counter(s), ''
    for d, word in enumerate(NAMES):
        while not Counter(word) - left:
            left -= Counter(word)
            out += str(d)
    return out


def n_for_nine(s):
    """First attempt 2: the right order, but nine is counted by its n."""
    left, found = Counter(s), [0] * 10
    for letter, d in zip('zwuxghfson', (0, 2, 4, 6, 8, 3, 5, 7, 1, 9)):
        found[d] = times = left[letter]
        for c in NAMES[d]:
            left[c] -= times
    return ''.join(str(d) * found[d] for d in range(10))


def trace(s):
    events = []
    st = dict(gone=[], taken=[], clue=[], times={}, answer=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, **{**st, 'gone': list(st['gone']), 'times': dict(st['times'])}, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def originalDigits(self, s: str) -> str:
            words = [("z", "zero", 0), ("w", "two", 2), ("u", "four", 4), ("x", "six", 6), ("g", "eight", 8),
                     ("h", "three", 3), ("f", "five", 5), ("s", "seven", 7), ("o", "one", 1), ("i", "nine", 9)]

            left = Counter(s)
            rec('start')

            found = [0] * 10
            for letter, word, digit in words:
                times = left[letter]
                found[digit] = times
                for c in word:
                    left[c] -= times
                st['gone'] += st['taken']                        # display only
                st['taken'] = []                                 # display only
                for c in word * times:                           # display only: which tiles go
                    st['taken'].append(next(i for i, x in enumerate(s) if x == c and i not in st['gone'] + st['taken']))
                st['clue'] = [i for i in st['taken'] if s[i] == letter]  # display only
                st['times'][digit] = times                       # display only
                assert +left == Counter(s) - Counter(s[i] for i in st['gone'] + st['taken'])     # display only
                rec('word', letter=letter, word=word, digit=digit, count=times)

            st['gone'] += st['taken']                            # display only
            st['taken'], st['clue'] = [], []                     # display only
            st['answer'] = "".join(str(d) * found[d] for d in range(10))     # display only
            rec('done')
            return "".join(str(d) * found[d] for d in range(10))

    out = Solution().originalDigits(s)
    assert events[-1]['answer'] == out and len(events[-1]['gone']) == len(s)
    return events


WHY = {'z': 'z is only in zero.', 'w': 'w is only in two.', 'u': 'u is only in four.', 'x': 'x is only in six.',
       'g': 'g is only in eight.', 'h': 'h is in three and in eight, but the eights are gone.',
       'f': 'f is in five and in four, but the fours are gone.', 's': 's is in seven and in six, but the sixes are gone.',
       'o': 'o is in one, zero, two and four, but the others are gone.',
       'i': 'i is in nine, five, six and eight, but the others are gone.'}


def words(e, s, notes):
    k = e['kind']
    if k == 'done':
        return f'All {len(s)} letters are used up. Write the digits in ascending order: "{e["answer"]}".', notes.get('done', 'The clues found them in a different order, but we only counted.'), END
    if k == 'start':
        return f"{len(s)} letters in one pile. Which digits were written here?", notes.get('start', "Don't look for words. Look for letters that appear in only one word."), KEY
    n, w, x = e['count'], e['word'], e['letter']
    note = notes.get(w, '')
    if not n:
        return f'There\'s no {x} in the pile, so there\'s no "{w}".', note or WHY[x], KEY if note else STEP
    what = f'There\'s one {x}, so there\'s one "{w}".' if n == 1 else f'There are {n} {x}, so "{w}" is there {n} times.'
    return f"{what} Take {'its' if n == 1 else 'all their'} letters away.", note or WHY[x], KEY


ORDER = [('z', 0), ('w', 2), ('u', 4), ('x', 6), ('g', 8), ('h', 3), ('f', 5), ('s', 7), ('o', 1), ('i', 9)]


def build(s, subtitle, notes=None):
    sc = Scene('#423 Reconstruct Original Digits: letters that give the word away', subtitle, width=900, height=480)
    legend = [(ACTIVE, 'the clue'), (style('gold')[1], 'rest of the word'), (style('good')[1], 'found')]
    for e in trace(s):
        looks = {i: 'muted' for i in e['gone']}
        looks.update({i: 'gold' for i in e['taken']})
        looks.update({i: 'active' for i in e['clue']})
        chips = []
        for x, d in ORDER:
            n = e['times'].get(d)
            chips.append((f"{x} {NAMES[d]}" + ('' if n is None else f" ×{n}"),
                          'active' if e.get('digit') == d else 'plain' if n is None else 'good' if n else 'muted'))
        cap, sub, hold = words(e, s, notes or {})
        main = [ArrayView(list(s), looks, title=None, indices=False, cell=min(46, 780 // len(s) - 8)),
                ChipsView(chips[:5], title='The clues, in this order'), ChipsView(chips[5:], title=None)]
        sc.frame(main, cap, sub, hold, legend=legend, counters={'letters left': len(s) - len(e['gone']) - len(e['taken'])} | ({'answer': e['answer']} if e['answer'] else {}))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:
        assert look_for_words(s) == n_for_nine(s) == want
    assert trace(HARD_SEARCH)[-1]['answer'] == '277' and look_for_words(HARD_SEARCH) == '17', look_for_words(HARD_SEARCH)
    assert trace(HARD_N)[-1]['answer'] == '3589' and n_for_nine(HARD_N) == '35899'
    return [
        (build(HARD_SEARCH, f'Hard example: s = "{HARD_SEARCH}". Answer: "277".', NOTES_SEARCH),
         "Look for the words from zero to nine, and take each one that you find out of the pile. Both of LeetCode's examples pass. "
         "Here, you'd find \"one\", though it was never there, and return \"17\", with letters left over. The right answer is \"277\"."),
        (build(HARD_N, f'Hard example: s = "{HARD_N}". Answer: "3589".', NOTES_N),
         "At the end, only nine is left, so count the n. LeetCode's examples have no nine, so that passes. "
         "But nine has two n, and you'd return \"35899\". The right answer is \"3589\"."),
    ]


def main():
    args = cli()
    assert trace(EX1)[-1]['answer'] == '012'
    sc = build(EX1, f"LeetCode's example 1: s = \"{EX1}\"")
    finish(sc, 423, "Watch the clue in each step. There's always one letter that can only be from one word, and once that word is gone, the next clue works.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
