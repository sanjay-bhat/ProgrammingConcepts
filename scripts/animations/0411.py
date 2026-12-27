#!/usr/bin/env python3
"""#411 Minimum Unique Word Abbreviation: a word that still fits says which letters are worth keeping.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import itertools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('apple', ['blade', 'plain', 'amber'])                    # LeetCode example 2
SAMPLES = [(('apple', ['blade']), 2), (MAIN, 3)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by the short form, or by the kind of step, and hold the frame.
# 1) Keep as few letters as possible: 1r1m1 (length 5) instead of fr2e (length 4).
HARD_FEWEST = ('frame', ['brave', 'flame', 'frank'])
NOTES_FEWEST = {
    'start': "Two letters are enough to rule out all three words. But is that the shortest form?",
    'fr1m1': "This works, so it's our best one for now. But it has 5 parts, as many as the word has letters.",
    'fr2e': "Three letters stay, but they're at the edges. So there's only one number between them.",
    '1r1m1': "This keeps only two letters, the fewest possible. But three pieces are cut out, and each one costs a number.",
    'done': "Look for the fewest letters, and you'd return 1r1m1, with length 5.",
}
# 2) Always keep the letter that rules out the most words: 1r1w1 (length 5) instead of length 3.
HARD_GREEDY = ('brown', ['brood', 'blowy', 'brownie', 'croon'])
NOTES_GREEDY = {
    'start': "The w rules out two words, and so does the n. After that, it matters what goes with it.",
    '1r1w1': "That's what you get if you always keep the letter that rules out the most words, and take the first one if it's a tie.",
    '3wn': "Two neighbours at the end cost only one number. That's much better.",
    'done': "Always keep the letter that rules out the most words, and you'd return 1r1w1, with length 5.",
}


def text_of(kept, target):
    """The parts of a short form, built in another way than in the solution."""
    out = []
    for stays, group in itertools.groupby(range(len(target)), key=lambda i: i in kept):
        group = list(group)
        out += [target[i] for i in group] if stays else [str(len(group))]
    return out


def rules_out_all(kept, target, words):
    return all(len(w) != len(target) or any(w[i] != target[i] for i in kept) for w in words)


def every_set(target):
    n = range(len(target))
    return [c for k in range(len(target) + 1) for c in itertools.combinations(n, k)]


def by_trying_all(target, words):
    """The slow, certain answer: the length of the shortest form that no word fits."""
    return min(len(text_of(k, target)) for k in every_set(target) if rules_out_all(k, target, words))


def fewest_letters(target, words):
    """First attempt 1: the smallest set of letters, and among those the shortest form."""
    good = [k for k in every_set(target) if rules_out_all(k, target, words)]
    few = min(map(len, good))
    return ''.join(min((text_of(k, target) for k in good if len(k) == few), key=len))


def most_words_first(target, words):
    """First attempt 2: always keep the letter that rules out the most of the words that still fit."""
    kept, left = [], [w for w in words if len(w) == len(target)]
    while left:
        best = max(range(len(target)), key=lambda i: sum(w[i] != target[i] for w in left))
        kept.append(best)
        left = [w for w in left if w[best] == target[best]]
    return ''.join(text_of(kept, target))


def trace(target, dictionary):
    events, path, known = [], [], []
    st = dict(best=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, path=list(path), known=list(known), best=st['best'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minAbbreviation(self, target: str, dictionary: list[str]) -> str:
            m = len(target)
            differs = []
            rec('start')
            row = {}                                             # display only: places -> word
            for word in dictionary:
                if len(word) == m:
                    differs.append(sum(1 << i for i in range(m) if word[i] != target[i]))
                    row[differs[-1]] = word                 # display only
                    known.append(word)                           # display only
                    rec('differs', word=word)
                else:                                            # display only
                    rec('length', word=word)

            best = None
            tried = set()

            def shorten(kept):
                parts, gone = [], 0
                for i in range(m):
                    if not kept >> i & 1:
                        gone += 1
                        continue
                    if gone:
                        parts.append(str(gone))
                    parts.append(target[i])
                    gone = 0
                if gone:
                    parts.append(str(gone))
                return parts

            def search(kept):
                nonlocal best
                path.append(kept)                                # display only
                try:                                             # display only: take it off the path again
                    if kept in tried:
                        rec('seen', kept=kept, parts=shorten(kept))
                        return
                    tried.add(kept)
                    parts = shorten(kept)
                    if best and len(parts) >= len(best):
                        rec('long', kept=kept, parts=parts)
                        return

                    for places in differs:
                        if kept & places == 0:
                            rec('fits', kept=kept, parts=parts, word=row[places])
                            for i in range(m):
                                if places >> i & 1:
                                    search(kept | 1 << i)
                            return
                    best = parts
                    before = st['best']                          # display only
                    st['best'] = parts                           # display only
                    rec('best', kept=kept, parts=parts, before=before)
                finally:                                         # display only
                    path.pop()                                   # display only

            search(0)
            try:                                                 # so the last step is tied to the return line
                return "".join(best)
            finally:
                rec('done')

    out = Solution().minAbbreviation(target, dictionary)
    assert len(st['best']) == by_trying_all(target, dictionary) and out == ''.join(st['best'])
    return events


def places(bits, target):
    return [i for i in range(len(target)) if bits >> i & 1]


def letter(i, target):
    c = target[i]
    if target.count(c) == 1:
        return f'the {c}'
    return f"the {'first' if target.index(c) == i else 'second'} {c}"


def listed(xs):
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def words(e, target, notes, seen):
    k = e['kind']
    note = notes.get(''.join(e['parts']) if k in ('long', 'best') else k, '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return (f"We want a short form of {target} that fits none of the words below it.", note or
                "A letter counts as 1, and so does a number, no matter how large it is.", KEY)
    if k == 'differs':
        w = e['word']
        at = [letter(i, target) for i in range(len(target)) if w[i] != target[i]]
        if len(at) == len(target):
            return f"Compare {target} and {w}. They're different at every place.", '', STEP
        return (f"Compare {target} and {w}. They're different at {listed(at)}.",
                "Only these letters can tell the two words apart." if first else '', KEY if first else STEP)
    if k == 'length':
        return (f"{e['word']} has {len(e['word'])} letters, not {len(target)}. No short form can fit both, so we leave it out.", note, KEY)
    if k == 'done':
        best = ''.join(e['best'])
        return f"We've tried every place that's worth it. The answer is {best}, with length {len(e['best'])}.", note or "Other forms of the same length would be right, too.", END
    form = ''.join(e['parts'])
    stay = [letter(i, target) for i in places(e['kept'], target)]
    if k == 'fits':
        if not stay:
            return (f"Start with {form}, the shortest form of all. It also fits {e['word']}, so it's no good.",
                    f"Every word with {len(target)} letters could be called {form}.", KEY)
        lead = f"So we try the places where {e['before']} differs. " if e['before'] else ''
        return (f"{lead}Keep {listed(stay)}: {form}. But this also fits {e['word']}.", note or
                (f"{e['word'].capitalize()} has the same {'letter' if len(stay) == 1 else 'letters'} there." if e['before'] or first else ''), KEY if e['before'] else STEP)
    lead = f"Keep {listed(stay)}: {form}."
    n = len(e['parts'])
    if k == 'best':
        if e['before'] is None:
            return f"{lead} No word fits any more, so this is our best form so far.", note or f"Its length is {n}. From now on, we only care about shorter ones.", KEY
        return f"{lead} No word fits, and its length is only {n}. That's the new best one.", note, KEY
    if k == 'long':
        b = len(e['best'])
        if n == b:
            return f"{lead} Its length is {n}, the same as our best one. That's no gain, so we drop it.", note, KEY if note or n not in seen else STEP
        return (f"{lead} Its length is {n}, and our best one has {b}. So we stop here.", note or
                ("Keeping even more letters can't make it shorter again." if first else ''), KEY if note or first else STEP)
    return f"{lead} We've had exactly these letters before, in another order.", note or ("There's no need to look at the same set twice." if first else ''), STEP


def build(case, subtitle, notes=None):
    target, dictionary = case
    m = len(target)
    sc = Scene('#411 Minimum Unique Word Abbreviation: which letters have to stay?', subtitle, width=900,
               height=520 + 46 * len(dictionary), side_width=240)
    legend = [(style('good')[1], 'stays, and tells them apart'), (style('gold')[1], 'different'), (ACTIVE, 'still fits')]
    seen, first_branch = set(), True
    events = trace(target, dictionary)
    for e in events:
        k = e['kind']
        if k == 'fits':                                          # say once where the letters to try come from
            e['before'] = dictionary[0] if e['kept'] and first_branch else ''
            first_branch = first_branch and not e['kept']
        kept = places(e.get('kept', 0), target)
        if k == 'done':
            left = []                                            # the kept letters of the answer, read off its parts
            at = 0
            for part in e['best']:
                if part.isdigit():
                    at += int(part)
                else:
                    left.append(at)
                    at += 1
            kept = left
        wide = max(map(len, [target] + dictionary))
        looks = {(0, i): 'good' if i in kept else 'plain' for i in range(m)}
        rows = [list(target) + [None] * (wide - m)]
        for r, w in enumerate(dictionary, 1):
            rows.append(list(w) + [None] * (wide - len(w)))
            for i in range(wide):
                if i >= len(w) or (len(w) != m and (w not in e['known']) and k != 'start'):
                    looks[r, i] = 'muted'
                elif w not in e['known']:
                    looks[r, i] = 'plain'
                else:
                    looks[r, i] = 'muted' if w[i] == target[i] else 'good' if i in kept else 'gold'
        for i in range(m, wide):
            looks[0, i] = 'muted'
        rings = []
        if 'word' in e:
            r = dictionary.index(e['word']) + 1
            rings = [((r, i), ACTIVE) for i in range(len(e['word']))]
        parts = e['best'] if k == 'done' else e.get('parts')
        cap, sub, hold = words(e, target, notes or {}, seen)
        if k == 'long':
            seen.add(len(e['parts']))
        main = [TableView(rows, row_labels=['target'] + [f'word {r}' for r in range(1, len(rows))], styles=looks, rings=rings)]
        if parts:
            look = {'best': 'good', 'done': 'good', 'long': 'bad', 'seen': 'muted', 'fits': 'active'}[k]
            main.append(ArrayView(parts, {i: look for i in range(len(parts))}, title='short form', indices=False, cell=46))
        calls = [''.join(text_of(places(b, target), target)) for b in e['path']]
        side = StackView([(c, 'gold') for c in calls], 'The path so far', note='the last one on top', empty='(not started yet)')
        sc.frame(main, cap, sub, hold, side=side, legend=legend,
                 counters={'best so far': f"{''.join(e['best'])} ({len(e['best'])})"} if e['best'] else None)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    size = lambda form: len(''.join(' ' + c if c.isalpha() else c if i == 0 or form[i - 1].isdigit() else ' ' + c for i, c in enumerate(form)).split())
    for case, want in SAMPLES:
        assert by_trying_all(*case) == size(fewest_letters(*case)) == size(most_words_first(*case)) == want
    assert by_trying_all(*HARD_FEWEST) == 4 and fewest_letters(*HARD_FEWEST) == '1r1m1'
    assert by_trying_all(*HARD_GREEDY) == 3 and most_words_first(*HARD_GREEDY) == '1r1w1'
    return [
        (build(HARD_FEWEST, 'Hard example: "frame" with "brave", "flame", "frank". The shortest form has length 4.', NOTES_FEWEST),
         "Look for the fewest letters that rule out all the words. That passes both of LeetCode's examples. Here, two letters are enough, the r and the m, "
         "but they give 1r1m1, with length 5. With three letters, you get fr2e, and that's only 4."),
        (build(HARD_GREEDY, 'Hard example: "brown" with "brood", "blowy", "brownie", "croon". The shortest form has length 3.', NOTES_GREEDY),
         "Always keep the letter that rules out the most words. That's fast, and it passes both of LeetCode's examples. Here, it takes the r and the w, "
         "and returns 1r1w1, with length 5. The w and the n are next to each other, and 3wn has length 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: target = "apple", dictionary = ["blade","plain","amber"]')
    finish(sc, 411, "Watch what happens when a short form still fits a word. Only the letters where that word is different are worth keeping.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
