#!/usr/bin/env python3
"""#472 Concatenated Words: mark the places in a word that whole pieces can get to.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ['cat', 'cats', 'catsdogcats', 'dog', 'dogcatsdog', 'hippopotamuses', 'rat', 'ratcatdogcat']      # LeetCode example 1
SECOND = ['cat', 'dog', 'catdog']                                                                       # LeetCode example 2
# Notes are keyed by (word, place), or by the kind of step, and hold the frame.
NOTES_MAIN = {
    ('cat', 3): "Without this rule, every word in the list would be an answer.",
    ('catsdogcats', 4): "Now there are two places to go on from: after cat, and after cats.",
    ('catsdogcats', 7): "It starts after cats. After cat, there's an s, and that didn't lead anywhere.",
}

# Hard examples (interactive page only). Both first attempts give the right answer for both of LeetCode's examples.
# 1) Always take the longest piece that fits, and never go back.
HARD_LONGEST = ['cat', 'cats', 'sand', 'catsand']
NOTES_LONGEST = {
    ('catsand', 3): "The piece cat gets us here. There may be a longer one, but we keep this place.",
    ('catsand', 4): "And cats is the longest piece at the front. But what comes after it is and, which isn't a word.",
    ('catsand', 7): "It starts at 3, the place we got to with the shorter piece. So it was good that we kept both.",
    'done': "If you always take the longest piece, you take cats, get stuck, and return an empty list.",
}
# 2) Try every way through the word, with no memory.
HARD_MEMORY = ['a', 'aa', 'aaa', 'aaaaaaaab']
NOTES_MEMORY = {
    ('aaaaaaaab', 8): "There are 81 ways to get here. We only know that we can, and that's all we need.",
    ('aaaaaaaab', 9): "No piece has a b. If you try every way, that's 177 calls for this word, and all of them fail.",
    'done': "With 11 more a's, trying every way would take 144,672 calls. We'd need 11 more steps.",
}


def every_way(words):
    """First attempt 2: every way through each word, no memory. Right, but slow. Returns (answers, number of calls)."""
    known, calls = set(words), 0

    def go(word, place):
        nonlocal calls
        calls += 1
        if place == len(word):
            return True
        return any(go(word, end) for end in range(place + 1, len(word) + 1) if end - place < len(word) and word[place:end] in known)
    return [word for word in words if go(word, 0)], calls


def longest_piece(words):
    """First attempt 1: always the longest piece that fits, and no way back."""
    known, answers = set(words), []
    for word in words:
        place = 0
        while place < len(word):
            end = next((e for e in range(len(word), place, -1) if e - place < len(word) and word[place:e] in known), None)
            if end is None:
                break
            place = end
        else:
            answers.append(word)
    return answers


def trace(words):
    events, st = [], dict(word=None, reach=None, answers=[])

    def rec(kind, **kw):
        events.append({**st, 'reach': list(st['reach'] or []), 'answers': list(st['answers']), 'kind': kind, **kw})

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findAllConcatenatedWordsInADict(self, words: list[str]) -> list[str]:
            known = set(words)
            rec('start')

            def is_made_of_others(word):
                reach = [False] * (len(word) + 1)
                reach[0] = True
                st.update(word=word, reach=reach)                          # display only
                for end in range(1, len(word) + 1):
                    found = None                                           # display only
                    for start in range(end):
                        if reach[start] and end - start < len(word) and word[start:end] in known:
                            reach[end] = True
                            found = start                                  # display only
                            break
                    if found is not None and end == len(word):             # display only
                        st['answers'].append(word)                         # display only
                    rec('place', end=end, start=found)
                return reach[len(word)]

            try:                                                           # so the last step is tied to the return line
                return [word for word in words if is_made_of_others(word)]
            finally:
                rec('done')

    got = Solution().findAllConcatenatedWordsInADict(list(words))
    assert got == every_way(words)[0] == events[-1]['answers']
    return events


def words_for(e, note, count):
    kind, word = e['kind'], e['word']
    if kind == 'start':
        return "All the words are in the set. Now we check for each one if it's made of others.", note or "We mark every place in the word that we can get to with whole pieces.", KEY
    if kind == 'done':
        n = len(e['answers'])
        return f"All the words are checked. {n} of {count} are made of others.", note or "We never had to go back, because we kept every place we could get to.", END
    end, start = e['end'], e['start']
    last = end == len(word)
    if start is not None:
        piece = word[start:end]
        if last:
            return f"The piece {piece} goes from {start} to {end}, and that's the end. So {word} is made of others.", note, KEY if note else STEP + .8
        return f"The piece {piece} goes from {start} to {end}. So we can get to place {end}.", note, KEY if note else STEP + .2
    if last:
        if not any(e['reach'][1:]):
            return f"Only the whole word {word} gets from 0 to {end}, and that doesn't count. So it isn't made of others.", note, KEY if note else STEP
        return f"No piece ends at the last place. So {word} isn't made of others.", note, KEY if note else STEP + .3
    return f"No piece from a marked place ends at {end}.", note, KEY if note else QUICK


def build(words, subtitle, notes=None):
    sc = Scene('#472 Concatenated Words: how far can we get?', subtitle, height=600)
    notes = notes or {}
    legend = [(ACTIVE, 'we can get here'), (style('good')[1], 'the piece'), (style('gold')[1], 'word being checked')]
    for e in trace(words):
        kind, word = e['kind'], e['word']
        note = notes.get(kind) or notes.get((word, e.get('end')), '')
        views = []
        if kind == 'place':
            end, start = e['end'], e['start']
            looks = {k: 'good' for k in range(start, end)} if start is not None else {}
            for k in range(end, len(word)):
                looks[k] = 'muted'
            if start is None:
                looks[end - 1] = 'window'
            size = min(58, 830 // len(word) - 6)
            views += [TextView([], f'Checking {word}'),
                      ArrayView(list(word), looks, pointers={'end': end - 1}, indices=False, cell=size, cuts=[k for k, yes in enumerate(e['reach']) if yes]),
                      TextView(['places we can get to: ' + ', '.join(str(k) for k, yes in enumerate(e['reach']) if yes)], size=17)]
        chips = [(w, 'good' if w in e['answers'] else 'gold' if w == word and kind == 'place' else 'plain') for w in words]
        views.append(ChipsView(chips, 'All the words (green: made of others)'))
        cap, sub, hold = words_for(e, note, len(words))
        sc.frame(views, cap, sub, hold, legend=legend, counters={'answers': len(e['answers'])})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for words, want in ((MAIN, ['catsdogcats', 'dogcatsdog', 'ratcatdogcat']), (SECOND, ['catdog'])):
        assert every_way(words)[0] == longest_piece(words) == want
    assert every_way(HARD_LONGEST)[0] == ['catsand'] and longest_piece(HARD_LONGEST) == []
    assert every_way(HARD_MEMORY) == (['aa', 'aaa'], 185)
    return [
        (build(HARD_LONGEST, 'Hard example: words = ["cat","cats","sand","catsand"]. The longest piece leads nowhere. Answer: ["catsand"].', NOTES_LONGEST),
         "Always take the longest piece that fits, and never go back. That passes both of LeetCode's examples. Here, cats fits at the front of catsand, and then "
         "you're stuck with and. You'd return an empty list. With the shorter cat, it works."),
        (build(HARD_MEMORY, 'Hard example: words = ["a","aa","aaa","aaaaaaaab"]. Everything fits, except the last letter. Answer: ["aa","aaa"].', NOTES_MEMORY),
         "Try every way through each word, without a memory. The answers are right, but all the ways through the a's fail at the b, one after the other. That's 185 "
         "calls here. With 19 times a before the b, it's 144,672. Marking the places takes one step for each letter."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1. The orange lines are the places that whole pieces can get to.', NOTES_MAIN)
    finish(sc, 472, "Watch the orange lines: they mark the places you can get to. How you got there doesn't matter any more.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
