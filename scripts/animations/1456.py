#!/usr/bin/env python3
"""#1456 Maximum Number of Vowels in a Substring of Given Length: one letter in, one letter out.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import groupby
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('abciiidef', 3)                                          # LeetCode example 1
SAMPLES = [(MAIN, 3), (('aeiou', 2), 2), (('leetcode', 3), 2)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind of step, position of the new letter), or by the kind alone, and hold the frame.
# 1) Cutting the string into blocks of k letters.
HARD_BLOCKS = ('bcraeiuxt', 4)
NOTES_BLOCKS = {
    'start': "Cut into blocks of four, it's bcra, eiux and t. Is it enough to count those?",
    ('in', 3): "This is the first block, bcra. It has 1 vowel.",
    ('best', 6): "aeiu begins in the first block, and ends in the second. No block shows it.",
    'done': "Look at the blocks only, and the best one is eiux. You'd return 3.",
}
# 2) Looking for the longest run of vowels.
HARD_RUN = ('eeestrkabecido', 7)
NOTES_RUN = {
    'start': "There are three e in a row at the start. No other vowels stand together.",
    ('best', 2): "That's the longest run of vowels in the string. But the window can hold seven letters, not three.",
    ('best', 13): "a, e, i and o, and each of them stands alone. The window doesn't mind what's between them.",
    'done': "Look for the longest run of vowels, and you'd find eee. You'd return 3.",
}


def by_every_piece(s, k):
    """The slow, certain answer: count every piece."""
    return max(sum(ch in 'aeiou' for ch in s[i:i + k]) for i in range(len(s) - k + 1))


def in_blocks(s, k):
    """First attempt 1: cut the string into blocks of k letters."""
    return max(sum(ch in 'aeiou' for ch in s[i:i + k]) for i in range(0, len(s), k))


def longest_run(s, k):
    """First attempt 2: the longest run of vowels, but at most k."""
    return min(k, max((len(list(run)) for is_vowel, run in groupby(s, lambda ch: ch in 'aeiou') if is_vowel), default=0))


def trace(s, k):
    events = []
    st = dict(right=None, count=0, best=0, left=0, where=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxVowels(self, s: str, k: int) -> int:
            vowels = 'aeiou'
            count = best = 0
            rec('start')

            for right, letter in enumerate(s):
                st['right'] = right                              # display only
                if letter in vowels:
                    count += 1
                    st['count'] = count                          # display only
                rec('in', vowel=letter in vowels)

                if right >= k:                                   # display only
                    st['left'] = right - k + 1                   # display only
                if right >= k and s[right - k] in vowels:
                    count -= 1
                    st['count'] = count                          # display only
                if right >= k:                                   # display only
                    rec('out', gone=s[right - k])

                better = count > best                            # display only
                best = max(best, count)
                if better:                                       # display only
                    st.update(best=best, where=(st['left'], right))  # display only
                    rec('best')
            try:                                                 # so the last step is tied to the return line
                return best
            finally:
                rec('done')

    assert Solution().maxVowels(s, k) == by_every_piece(s, k)
    return events


def vowels_in(n):
    return 'no vowels' if n == 0 else f"{n} vowel{'s' if n > 1 else ''}"


def words(e, s, k, note, seen):
    kind, right = e['kind'], e['right']
    if kind == 'start':
        return f"The window will always have {k} letters. How many of them can be vowels?", note or "We count the vowels only once, and then correct the count.", KEY
    if kind == 'done':
        return f"That's the whole string. The most vowels in {k} letters is {e['best']}.", note or "Each letter came in once and left at most once.", END
    if kind == 'best':
        return (f"{vowels_in(e['count']).capitalize()} is a new best." if e['count'] == 1 else f"{vowels_in(e['count'])} are a new best.",
                note or (f"The window isn't full yet. That's all right: the first full one has these letters, too." if right < k - 1 and 'early' not in seen else ''),
                KEY if note else STEP)
    if kind == 'in':
        ch = s[right]
        if e['vowel']:
            return f"{ch} comes in. It's a vowel, so the count goes up to {e['count']}.", note, KEY if note else STEP
        return f"{ch} comes in. It isn't a vowel, so the count stays at {e['count']}.", note, KEY if note else 0.9
    gone = e['gone']
    lead = f"The window is one too long, so the first letter leaves. {gone}"
    first = 'yes' if gone in 'aeiou' else 'no'
    if gone in 'aeiou':
        return f"{lead} was a vowel, so the count goes down to {e['count']}.", note, KEY if note or first not in seen else STEP
    return f"{lead} wasn't a vowel, so the count stays at {e['count']}.", note, KEY if note else STEP


def build(case, subtitle, notes=None):
    s, k = case
    sc = Scene('#1456 Maximum Number of Vowels: one letter in, one letter out', subtitle, height=420)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'new letter'), (style('gold')[1], 'vowel in the window'), (style('window')[1], 'other letter in the window'), (style('good')[1], 'best window')]
    for e in trace(s, k):
        kind, left, right = e['kind'], e['left'], e['right']
        note = notes.get(kind) or notes.get((kind, right), '')
        cells, span = {i: 'muted' for i in range(left)}, None
        if right is not None and kind != 'done':
            cells.update({i: 'gold' if s[i] in 'aeiou' else 'window' for i in range(left, right + 1)})
            if kind == 'in':
                cells[right] = 'active'
            span = (left, right)
        if kind == 'done':
            lo, hi = span = e['where']
            cells = {i: ('good' if s[i] in 'aeiou' else 'window') if lo <= i <= hi else 'muted' for i in range(len(s))}
        cap, sub, hold = words(e, s, k, note, seen)
        seen.add(kind)
        if kind == 'best':
            seen.add('early')
        if kind == 'out':
            seen.add('yes' if e['gone'] in 'aeiou' else 'no')
        sc.frame(ArrayView(list(s), cells, window=span), cap, sub, hold, legend=legend, counters={'vowels': e['count'], 'best': e['best']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_every_piece(*case) == in_blocks(*case) == longest_run(*case) == want
    assert by_every_piece(*HARD_BLOCKS) == 4 and in_blocks(*HARD_BLOCKS) == 3
    assert by_every_piece(*HARD_RUN) == 4 and longest_run(*HARD_RUN) == 3
    return [
        (build(HARD_BLOCKS, 'Hard example: s = "bcraeiuxt", k = 4. The best window lies across two blocks. Answer: 4.', NOTES_BLOCKS),
         "Cut the string into blocks of k letters, and count each block. That passes all three of LeetCode's examples. Here, the best window begins in one "
         "block and ends in the next, so you'd return 3. The right answer is 4."),
        (build(HARD_RUN, 'Hard example: s = "eeestrkabecido", k = 7. Four vowels, none of them together. Answer: 4.', NOTES_RUN),
         "Look for the longest run of vowels. That passes all three of LeetCode's examples, too. Here, the longest run is eee, and you'd return 3. But the "
         "last seven letters have four vowels, with other letters between them. The right answer is 4."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: s = "abciiidef", k = 3')
    finish(sc, 1456, "Watch the count when the window moves: only the letter that comes in and the letter that leaves can change it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
