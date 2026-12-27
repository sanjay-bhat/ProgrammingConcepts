#!/usr/bin/env python3
"""#291 Word Pattern II: give a letter a word, go on, and take the word back if it fails.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ("abab", "redblueredblue")                                # LeetCode example 1
SAMPLES = [(*MAIN, True), ("aaaa", "asdasdasdasd", True), ("aabb", "xyzabcxzyabc", False)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's three examples.
# Notes are keyed by (kind of step, letter, word), or by the kind alone, and hold the frame.
# 1) Not checking that different letters have different words.
HARD_SHARED = ("abac", "bonbon")
NOTES_SHARED = {
    'start': "The word bon is there twice, and that looks tempting.",
    ('taken', 'c', 'on'): "Without this check, we'd be done here, and we'd return true.",
    'done': "Whatever we try, b and c would end up with the same word, or something doesn't fit.",
}
# 2) Taking the word out of the map, but not out of the set.
HARD_FREE = ("aab", "tomtomto")
NOTES_FREE = {
    ('stuck', 'a', 'to'): "So \"to\" is wrong for a. We take it back, and it's free for other letters again.",
    ('give', 'b', 'to'): "This is the word that a gave back. Forget to free it, and it would still be taken here.",
}


def by_cutting(pattern, s):
    """The certain answer for the check: cut s in every possible way, and look at the rules."""
    for cuts in combinations(range(1, len(s)), len(pattern) - 1):
        ends = (0, *cuts, len(s))
        pieces = [s[a:b] for a, b in zip(ends, ends[1:])]
        if len(set(zip(pattern, pieces))) == len(set(pattern)) == len(set(pieces)):
            return True
    return False


def first_attempt(pattern, s, share=False, keep=False):
    """share: two letters may have the same word. keep: a word that failed is never set free."""
    word, used = {}, set()

    def place(i, j):
        if i == len(pattern):
            return j == len(s)
        letter = pattern[i]
        if letter in word:
            return s.startswith(word[letter], j) and place(i + 1, j + len(word[letter]))
        for end in range(j + 1, len(s) - (len(pattern) - i - 1) + 1):
            w = s[j:end]
            if w in used and not share:
                continue
            word[letter] = w
            used.add(w)
            if place(i + 1, end):
                return True
            del word[letter]
            if not keep:
                used.discard(w)
        return False
    return place(0, 0)


def trace(pattern, s):
    events = []
    st = dict(word={}, used=set())

    def rec(kind, i, j, w=None):
        events.append(dict(kind=kind, i=i, j=j, w=w, word=dict(st['word']), used=sorted(st['used'])))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def wordPatternMatch(self, pattern: str, s: str) -> bool:
            word = {}
            used = set()
            st.update(word=word, used=used)                      # display only
            rec('start', 0, 0)

            def place(i, j):
                if i == len(pattern):
                    rec('done' if j == len(s) else 'left', i, j)
                    return j == len(s)

                letter = pattern[i]
                if letter in word:
                    if not s.startswith(word[letter], j):
                        rec('stuck', i, j, word[letter])
                        return False
                    rec('fits', i, j, word[letter])
                    return place(i + 1, j + len(word[letter]))

                last = len(s) - (len(pattern) - i - 1)
                for end in range(j + 1, last + 1):
                    w = s[j:end]
                    if w in used:
                        rec('taken', i, j, w)
                        continue
                    word[letter] = w
                    used.add(w)
                    rec('give', i, j, w)
                    if place(i + 1, end):
                        return True
                    del word[letter]
                    used.remove(w)
                rec('done' if i == 0 else 'back', i, j)
                return False

            return place(0, 0)

    assert Solution().wordPatternMatch(pattern, s) == by_cutting(pattern, s)
    return events


def words(e, pattern, s, note, before, found):
    kind, i, j, w = e['kind'], e['i'], e['j'], e['w']
    c = pattern[i] if i < len(pattern) else ''
    hold = KEY if note else STEP
    if kind == 'start':
        return "Nobody tells us where the words end. So we guess, and start with the shortest word.", note or "If a guess turns out wrong, we take it back.", KEY
    if kind == 'give':
        if len(w) == 1 or before in ('fits', 'give', 'start', 'taken'):
            return f'{c} is a new letter. Say it stands for "{w}".', note, hold
        return f'Then {c} gets one character more: "{w}".', note, hold
    if kind == 'taken':
        owner = next(x for x, v in e['word'].items() if v == w)
        return f'{c} can\'t have "{w}". That word belongs to {owner} already.', note or "Two letters never share a word.", KEY
    if kind == 'fits':
        return f'The next letter is {c} again. It needs "{w}", and that\'s what comes. We go on.', note, hold
    if kind == 'stuck':
        there = s[j:j + len(w)]
        what = f'there\'s "{there}"' if there else "the string is over"
        return f'The next letter is {c} again. It needs "{w}", but {what}.', note or ("So the last guess was wrong, and we take it back." if before == 'first' else ''), KEY if note or before == 'first' else STEP
    if kind == 'left':
        return f'The pattern is over, but "{s[j:]}" is left in the string.', note or "That's no match. Both have to end together.", KEY
    if kind == 'back':
        return f"No word works for {c} here. So one of the guesses before it was wrong.", note, hold
    if found:
        return "The pattern and the string end together. The answer is true.", note or f"We found {' and '.join(f'{x} = {v}' for x, v in e['word'].items())}. One answer is enough.", END
    return "There's no word left to try for the first letter. The answer is false.", note, END


def build(pattern, s, subtitle, notes=None):
    sc = Scene('#291 Word Pattern II: guess, go on, take it back', subtitle, height=530)
    notes, seen, before = notes or {}, set(), None
    letters = list(dict.fromkeys(pattern))
    colour = {c: f'region{k}' for k, c in enumerate(letters)}
    legend = [(ACTIVE, 'looking here'), (style('bad')[1], "doesn't fit")]
    for e in trace(pattern, s):
        kind, i, j, w = e['kind'], e['i'], e['j'], e['w']
        placed, look, cuts = 0, {}, []
        for k in range(min(i + (kind in ('give', 'fits')), len(pattern))):         # the part that's covered by words
            piece = e['word'].get(pattern[k], '')
            look.update({x: colour[pattern[k]] for x in range(placed, placed + len(piece))})
            placed += len(piece)
            if 0 < placed < len(s):
                cuts.append(placed)
        if kind in ('stuck', 'taken'):
            look.update({x: 'bad' for x in range(j, min(len(s), j + len(w)))})
        if kind == 'left':
            look.update({x: 'bad' for x in range(j, len(s))})
        found = kind == 'done' and i == len(pattern)
        code = {k: colour[c] if k < i or k == i and kind in ('give', 'fits') else 'bad' if k == i and kind in ('stuck', 'taken') else 'plain' for k, c in enumerate(pattern)}
        note = notes.get((kind, pattern[i] if i < len(pattern) else '', w)) or notes.get(kind, '')
        cap, sub, hold = words(e, pattern, s, note, 'first' if kind == 'stuck' and kind not in seen else before, found)
        seen.add(kind)
        before = kind
        chips = [(f'{c} = {e["word"].get(c, "?")}', colour[c] if c in e['word'] else 'plain') for c in letters]
        sc.frame([ArrayView(list(pattern), code, pointers={'here': i} if i < len(pattern) and kind not in ('start', 'done') else {}, title='pattern', indices=False, cell=44),
                  ArrayView(list(s), look, title='string ', indices=False, cell=44, cuts=cuts),
                  ChipsView(chips, 'what the letters stand for', size=18)],
                 cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for pattern, s, want in SAMPLES:                             # both first attempts pass LeetCode's examples
        assert by_cutting(pattern, s) == first_attempt(pattern, s, share=True) == first_attempt(pattern, s, keep=True) == want
    assert by_cutting(*HARD_SHARED) is False and first_attempt(*HARD_SHARED, share=True) is True
    assert by_cutting(*HARD_FREE) is True and first_attempt(*HARD_FREE, keep=True) is False
    return [
        (build(*HARD_SHARED, 'Hard example: pattern = "abac", s = "bonbon". Answer: false.', NOTES_SHARED),
         "Check only that the same letter always has the same word. All three of LeetCode's examples come out right. Here, b, on, b, on would fit the pattern abac, "
         "but then b and c both stand for \"on\". Two letters can't share a word. You'd return true."),
        (build(*HARD_FREE, 'Hard example: pattern = "aab", s = "tomtomto". Answer: true.', NOTES_FREE),
         "Take a wrong word out of the map, and forget to take it out of the set of used words. All three of LeetCode's examples come out right. "
         "Here, \"to\" is tried for a and given up, and later b needs it. You'd say that it's taken, and return false."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'LeetCode example 1: pattern = "abab", s = "redblueredblue"')
    finish(sc, 291, "Watch b. Its word grows until the next a finds its own word again. That's how each guess gets checked.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
