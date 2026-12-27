#!/usr/bin/env python3
"""#524 Longest Word in Dictionary through Deleting: one walk through s per word, and only if it could win.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('abpcplea', ['ale', 'apple', 'monkey', 'plea'])          # LeetCode example 1
SAMPLES = [(MAIN, 'apple'), (('abpcplea', ['a', 'b', 'c']), 'a')]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, number of the word), or by the kind alone, and hold the frame.
# 1) Replacing the best word only by a longer one.
HARD_TIE = ('streaming', ['string', 'strain', 'stream', 'mining'])
NOTES_TIE = {
    'start': "All four words have six letters. So the alphabet will decide.",
    ('try', 1): "Both have six letters. But a comes before i, so strain comes first in the alphabet.",
    ('lose', 2): "The first letters are the same, s, t and r. Then it's e against a.",
    'done': "Only ever replace the best word by a longer one, and you'd stay with string.",
}
# 2) Not moving on in s after a match, so that a letter is used twice.
HARD_TWICE = ('hoping', ['hopping', 'ping', 'hog'])
NOTES_TWICE = {
    'start': "Look at the first word. It has two letters p, and s has only one.",
    ('out', 0): "The only p was used up by the first p of the word. The second one would need its own.",
    'done': "If you don't move on in s after a match, one p counts for both, and you'd return hopping.",
}


def by_deleting(s, dictionary):
    """The slow, certain answer: really delete letters in every possible way."""
    made = {''.join(c) for k in range(len(s) + 1) for c in combinations(s, k)}
    return min((w for w in dictionary if w in made), key=lambda w: (-len(w), w), default='')


def only_longer(s, dictionary):
    """First attempt 1: the right test, but a tie never replaces the best word."""
    best = ''
    for w in dictionary:
        if len(w) > len(best) and by_deleting(s, [w]):
            best = w
    return best


def letter_twice(s, dictionary):
    """First attempt 2: find the next letter from the place of the last match, not from behind it."""
    def fits(w):
        at = 0
        for c in w:
            at = s.find(c, at)                                   # should be at + 1 after a match
            if at < 0:
                return False
        return True
    return min((w for w in dictionary if fits(w)), key=lambda w: (-len(w), w), default='')


def trace(s, dictionary):
    events = []
    st = dict(at=None, best='', state={})

    def rec(kind, **kw):
        events.append(dict(kind=kind, at=st['at'], best=st['best'], state=dict(st['state']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findLongestWord(self, s: str, dictionary: list[str]) -> str:
            def fits(word):
                i = 0
                hits = {}                                        # display only: place in s -> place in word
                for k, letter in enumerate(s):                   # k: display only
                    if i < len(word) and word[i] == letter:
                        i += 1
                        hits[k] = i - 1                          # display only
                        rec('hit', k=k, i=i, hits=dict(hits))
                    else:                                        # display only
                        rec('skip', k=k, i=i, hits=dict(hits))
                try:                                             # so the step is tied to the return line
                    return i == len(word)
                finally:
                    if i < len(word):
                        rec('out', k=len(s), i=i, hits=dict(hits))

            best = ""
            rec('start')
            for n, word in enumerate(dictionary):                # n: display only
                st['at'] = n                                     # display only
                if len(word) < len(best):
                    st['state'][n] = 'too short'                 # display only
                    rec('short')
                    continue
                if len(word) == len(best) and word >= best:
                    st['state'][n] = 'later'                     # display only
                    rec('lose')
                    continue
                rec('try')
                if fits(word):
                    old = best                                   # display only
                    best = word
                    st['best'] = best                            # display only
                    st['state'][n] = 'fits'                      # display only
                    rec('new', old=old)
                else:                                            # display only
                    st['state'][n] = "doesn't fit"               # display only
            st['at'] = None                                      # display only
            try:                                                 # so the last step is tied to the return line
                return best
            finally:
                rec('done')

    assert Solution().findLongestWord(s, dictionary) == by_deleting(s, dictionary)
    return events


def words(e, s, ws, notes, seen):
    k, n, best = e['kind'], e['at'], e['best']
    w = ws[n] if n is not None else ''
    note = notes.get((k, n), notes.get(k, ''))
    if k == 'start':
        return "For each word, we ask two things. Would it be better than our best one? And does it fit into s?", note or "The first question is cheap, so it comes first.", KEY
    if k == 'try':
        if not best:
            return f"We don't have a best word yet, so {w} is worth a test.", note or "We walk through s once, and look for the letters of the word in order.", STEP
        if len(w) > len(best):
            return f"The word {w} is longer than {best}. So it's worth a test.", note, STEP
        return f"The word {w} is as long as {best}, but it comes earlier in the alphabet. So it's worth a test.", note, KEY
    if k == 'short':
        return f"The word {w} is shorter than {best}. It can't win, so we don't even test it.", note or "That saves a whole walk through s.", KEY
    if k == 'lose':
        return f"The word {w} is as long as {best}, but it comes later in the alphabet. We skip it.", note, KEY
    if k == 'hit':
        i = e['i']
        left = f"Next, we need {'another ' if w[i] == w[i - 1] else ''}{w[i]}." if i < len(w) else "That was the last one we needed."
        return f"We need {s[e['k']]}, and here it is. {left}", "We take the first one that comes along. That leaves the most of s for the rest." if 'hit' not in seen else '', KEY if 'hit' not in seen else QUICK * 1.6
    if k == 'skip':
        if e['i'] == len(w):
            return f"We've found all of {w}, so the {s[e['k']]} doesn't matter.", '', QUICK * 1.6
        return f"We need {w[e['i']]}, but here's {s[e['k']]}. So we delete it and go on.", '', QUICK * 1.6
    if k == 'out':
        i = e['i']
        again = 'another ' if w[i] in w[:i] else ''
        return f"That's the end of s, and we're still missing {again}{w[i]}. So {w} doesn't fit.", note, KEY
    if k == 'new':
        tail = f" It replaces {e['old']}." if e['old'] else ''
        return f"All the letters of {w} were there, in order. It's our best word now.{tail}", note, KEY
    if not best:
        return "No word fits, so the answer is the empty text.", note, END
    return f"That was the whole list. The answer is {best}.", note, END


def build(case, subtitle, notes=None):
    s, ws = case
    sc = Scene('#524 Longest Word in Dictionary through Deleting', subtitle, width=900, height=520, side_width=270)
    legend = [(style('good')[1], 'taken'), (ACTIVE, 'looking here'), (style('muted')[1], 'deleted')]
    seen = set()
    cell = min(50, (900 - 44 - 52 - 270 - 24 - 60) // len(s) - 6)
    for e in trace(s, ws):
        k, n, best = e['kind'], e['at'], e['best']
        cap, sub, hold = words(e, s, ws, notes or {}, seen)
        seen.add(k)
        rows = []
        for j, w in enumerate(ws):
            text = e['state'].get(j, 'testing' if j == n else '')
            look = 'active' if j == n else 'muted' if text else None
            if w == best and text == 'fits':
                text, look = 'best', 'good'
            rows.append((w, text, look))
        hits, at = e.get('hits', {}), e.get('k', -1)
        looks = {i: 'good' if i in hits else 'muted' for i in range(min(at + 1, len(s)))}
        if k == 'hit':
            looks[at] = 'active'
        w = ws[n] if n is not None else best
        if k in ('new', 'done') and best:                        # show the finished match of the best word
            i = 0
            for q, c in enumerate(s):
                got = i < len(best) and best[i] == c
                looks[q] = 'good' if got else 'muted'
                i += got
        main = [ArrayView(list(s), looks, {'here': at} if k in ('hit', 'skip') else {}, title='s   ', indices=False, cell=cell)]
        if w:
            got = {i: 'good' for i in hits.values()} if k not in ('new', 'done') else {i: 'good' for i in range(len(w))}
            if k == 'out':
                got[e['i']] = 'bad'
            if k in ('short', 'lose'):
                got = {i: 'muted' for i in range(len(w))}
            main.append(ArrayView(list(w), got, {'need': e['i']} if k in ('hit', 'skip') and e['i'] < len(w) else {}, title='word', indices=False, cell=cell))
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Dictionary', headers=('word', '')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_deleting(*case) == only_longer(*case) == letter_twice(*case) == want
    assert (by_deleting(*HARD_TIE), only_longer(*HARD_TIE)) == ('strain', 'string')
    assert (by_deleting(*HARD_TWICE), letter_twice(*HARD_TWICE)) == ('ping', 'hopping')
    return [
        (build(HARD_TIE, 'Hard example: s = "streaming", and four words with six letters. Answer: "strain".', NOTES_TIE),
         "Replace the best word only when a longer one fits. That passes both of LeetCode's examples. "
         "Here, all the words are equally long, so you'd stay with the first one, string. But strain comes earlier in the alphabet."),
        (build(HARD_TWICE, 'Hard example: s = "hoping", with "hopping", "ping" and "hog". Answer: "ping".', NOTES_TWICE),
         "Look for each letter from the place of the last match, and forget to move on by one. That passes both of LeetCode's examples too. "
         "Here, the only p would be used twice, and you'd return hopping."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: s = "abpcplea", dictionary = ["ale","apple","monkey","plea"]')
    finish(sc, 524, "Watch the word plea. It would fit, but it's shorter than apple, so we don't even test it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
