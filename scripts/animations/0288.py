#!/usr/bin/env python3
"""#288 Unique Word Abbreviation: each short form has one owner, or it's shared.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (["deer", "door", "cake", "card"], ["dear", "cart", "cane", "make", "cake"])      # LeetCode's example

# Hard examples (interactive page only). Both first attempts pass LeetCode's example.
# Notes are keyed by (kind of step, word), or by the kind alone, and hold the frame.
# 1) Counting how often a short form occurs.
HARD_TWICE = (["cake", "deer", "cake"], ["cake", "deer", "dear"])
NOTES_TWICE = {
    ('again', 'cake'): "It's the same word, so there's still nobody else. A counter would go up to 2 here.",
    ('answer', 'cake'): "With a counter, you'd see a 2 and return false.",
}
# 2) Letting the last word win.
HARD_LAST = (["door", "deer", "door", "it"], ["door", "deer", "it", "at"])
NOTES_LAST = {
    ('clash', 'deer'): "If the deer simply took over, the table would forget that there was a door.",
    ('clash', 'door'): "The door was here first, but that doesn't help. The mark stays for good.",
    ('answer', 'door'): "Let the last word win, and the owner would be door. You'd return true.",
    ('answer', 'it'): "With two letters, there's nothing in between. The word is its own short form.",
}


def by_comparing(dictionary, word):
    """The certain answer for the check, straight from the question: no different word has the same short form."""
    def alike(a, b):
        return a == b or (len(a) == len(b) > 2 and a[0] == b[0] and a[-1] == b[-1])
    return not any(alike(w, word) and w != word for w in dictionary)


def short(w):
    return w if len(w) <= 2 else f'{w[0]}{len(w) - 2}{w[-1]}'


def by_counting(dictionary, word):
    """First attempt 1: count the words with each short form."""
    k = sum(short(w) == short(word) for w in dictionary)
    return k == 0 or (k == 1 and word in dictionary)


def last_wins(dictionary, word):
    """First attempt 2: a plain table from the short form to a word, without a mark."""
    owner = {short(w): w for w in dictionary}
    return owner.get(short(word), word) == word


def trace(dictionary, questions):
    events, answers = [], []
    st = dict(owner={}, key=None)

    def rec(kind, word=None, k=None):
        events.append(dict(kind=kind, word=word, k=k, key=st['key'], owner=dict(st['owner']), answers=list(answers)))

    # ---- the notebook's solution, with rec() calls added ----
    class ValidWordAbbr:

        def __init__(self, dictionary: list[str]):
            self.owner = {}
            st['owner'] = self.owner                             # display only
            rec('start')
            k = -1                                               # display only
            for word in dictionary:
                k += 1                                           # display only
                key = self.shorten(word)
                st['key'] = key                                  # display only
                if key in self.owner and self.owner[key] != word:
                    self.owner[key] = ""
                    rec('clash', word, k)
                else:
                    again = key in self.owner                    # display only
                    self.owner[key] = word
                    rec('again' if again else 'store', word, k)

        def shorten(self, word: str) -> str:
            if len(word) <= 2:
                return word
            return word[0] + str(len(word) - 2) + word[-1]

        def isUnique(self, word: str) -> bool:
            key = self.shorten(word)
            st['key'] = key                                      # display only
            rec('ask', word)
            answers.append((word, key not in self.owner or self.owner[key] == word))      # display only
            try:                                                 # so the step is tied to the return line
                return key not in self.owner or self.owner[key] == word
            finally:
                rec('answer', word)

    o = ValidWordAbbr(list(dictionary))
    for word in questions:
        assert o.isUnique(word) == by_comparing(dictionary, word)
    return events


def words(e, note, last):
    kind, w, key = e['kind'], e['word'], e['key']
    if kind == 'start':
        return "First we read the list, one word at a time. The table on the right is still empty.", note or "Next to each short form, we'll write the only word that has it.", KEY
    if kind == 'store':
        return f'"{w}" becomes {key}. Nobody has that yet, so "{w}" is the owner.', note, KEY if note else STEP
    if kind == 'again':
        return f'"{w}" becomes {key}. The owner is "{w}" already, so nothing changes.', note, KEY if note else STEP
    if kind == 'clash':
        old = next(x for x in e['before'] if short(x) == key and x != w)
        if e['again']:
            return f'"{w}" becomes {key}. That one is crossed out already, and it stays that way.', note, KEY
        return f'"{w}" becomes {key}, too, like "{old}". Two different words share it, so we cross out the owner.', note or "From now on, nobody can use this short form.", KEY
    if kind == 'ask':
        return f'Now a question: is "{w}" unique? Its short form is {key}.', note or "One look at the table is enough.", KEY if note else STEP
    own, ok = e['owner'].get(key), e['answers'][-1][1]
    if own is None:
        cap = f'Nobody has {key}. So "{w}" can\'t be confused with anything: true.'
    elif own == '':
        cap = f"{key} is shared by different words: false."
    elif ok:
        cap = f'The owner is "{w}" itself, and nobody else has that short form: true.'
    else:
        cap = f'{key} belongs to "{own}", and that\'s a different word: false.'
    return cap, note or ("Every question was one look at the table." if last else ''), END if last else KEY if note else STEP


def build(dictionary, questions, subtitle, notes=None):
    sc = Scene('#288 Unique Word Abbreviation: one owner each', subtitle, height=600)
    notes, seen = notes or {}, {}
    legend = [(style('good')[1], 'stays in the short form'), (style('muted')[1], 'only counted'), (style('bad')[1], 'shared')]
    events = trace(dictionary, questions)
    for e in events:
        kind, w, k = e['kind'], e['word'], e['k']
        e['before'] = dictionary[:k]
        e['again'] = len({x for x in e['before'] if short(x) == e['key']}) > 1
        first = (kind, w) not in seen
        seen[kind, w] = True
        note = (notes.get((kind, w)) if first else '') or notes.get(kind, '')
        read = -1 if kind == 'start' else len(dictionary) if k is None else k
        chips = [(x, 'active' if j == k else 'window' if j < read else 'plain') for j, x in enumerate(dictionary)]
        asked = [(f'{x}: {str(a).lower()}', 'good' if a else 'bad') for x, a in e['answers']]
        main = [ChipsView(chips, 'dictionary')]
        if w is None:
            main.append(TextView(['deer = d + 2 letters + r = d2r'], 'How to shorten a word'))
        else:
            n = len(w)
            main.append(ArrayView(list(w), {i: 'good' if i in (0, n - 1) or n < 3 else 'muted' for i in range(n)}, indices=False, cell=56))
            main.append(TextView([f'{w[0]} + {n - 2} letters + {w[-1]} = {e["key"]}' if n > 2 else f'{w}: too short, so it stays {w}'], 'Short form', size=18))
        if kind in ('ask', 'answer'):
            main.append(ChipsView(asked, 'answers', empty='(none yet)'))
        table = [(key, own or 'shared', 'active' if key == e['key'] and kind != 'start' and own else 'bad' if not own else None) for key, own in e['owner'].items()]
        cap, sub, hold = words(e, note, e is events[-1])
        sc.frame(main, cap, sub, hold, side=MapView(table, 'Owners', headers=('short form', 'owner')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    want = [False, True, False, True, True]
    for way in (by_comparing, by_counting, last_wins):           # both first attempts pass LeetCode's example
        assert [way(MAIN[0], w) for w in MAIN[1]] == want
    assert [by_comparing(HARD_TWICE[0], w) for w in HARD_TWICE[1]] == [True, True, False] and by_counting(HARD_TWICE[0], 'cake') is False
    assert [by_comparing(HARD_LAST[0], w) for w in HARD_LAST[1]] == [False, False, True, True] and last_wins(HARD_LAST[0], 'door') is True
    return [
        (build(*HARD_TWICE, 'Hard example: "cake" is in the dictionary twice. Answers: true, true, false.', NOTES_TWICE),
         "Count how many words have each short form, and return true for a count of 1 if the word is in the list. That passes LeetCode's example. "
         "Here, the same word is in the list twice. The count is 2, and you'd return false for cake, although no other word has its short form."),
        (build(*HARD_LAST, 'Hard example: dictionary = ["door","deer","door","it"]. Answers: false, false, true, true.', NOTES_LAST),
         "Keep one word for each short form, and let the last one win. That passes LeetCode's example, because it never asks for deer or door. "
         "Here, door comes last. You'd return true for it, and deer has the same short form."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'LeetCode\'s example: dictionary = ["deer","door","cake","card"], then five questions')
    finish(sc, 288, "Watch what happens to the owner of d2r when door comes in. After that, nobody can use that short form.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
