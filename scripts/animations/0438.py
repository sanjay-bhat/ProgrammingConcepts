#!/usr/bin/env python3
"""#438 Find All Anagrams in a String: a frame as long as p, and one number for what's still missing.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('cbaebabacd', 'abc')                                     # LeetCode example 1
SAMPLES = [(MAIN, [0, 6]), (('abab', 'ab'), [0, 1, 2])]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, position of the new letter), or by the kind alone, and hold the frame.
# 1) Adding up the letters (a = 1, b = 2, ...) and comparing the sums.
HARD_SUM = ('bbdabeacd', 'abe')
NOTES_SUM = {
    'start': "With a as 1, b as 2 and e as 5, these letters add up to 8. Is it enough to look for windows that add up to 8?",
    ('in', 2): "The first window is bbd. It adds up to 2 + 2 + 4 = 8 as well. But it has no a and no e, so two letters are missing.",
    ('out', 8): "The last window, acd, adds up to 1 + 3 + 4 = 8 again. And two letters are missing again.",
    'done': "Compare the sums, and you'd also report 0 and 6. Different letters can add up to the same number, so the letters have to be counted.",
}
# 2) Emptying the window as soon as a letter is one too many.
HARD_RESTART = ('abacbca', 'abc')
NOTES_RESTART = {
    ('in', 2): "It's tempting to empty the window and begin again at this a. But the b in the middle is still useful.",
    ('found', 3): "This window begins at the b. Empty the window at the second a, and that b would be gone.",
    'done': "Empty the window whenever a letter is one too many, and you'd only find the start at 2. Two of the three would be lost.",
}


def by_sorting(s, p):
    """The slow, certain answer: sort every piece."""
    return [i for i in range(len(s) - len(p) + 1) if sorted(s[i:i + len(p)]) == sorted(p)]


def same_sum(s, p):
    """First attempt 1: compare the sums of the letters."""
    return [i for i in range(len(s) - len(p) + 1) if sum(map(ord, s[i:i + len(p)])) == sum(map(ord, p))]


def begin_again(s, p):
    """First attempt 2: if a letter doesn't fit, start with an empty window at that letter."""
    left, starts = list(p), []
    for i, letter in enumerate(s):
        if letter not in left:
            left = list(p)
        if letter in left:
            left.remove(letter)
        if not left:
            starts.append(i - len(p) + 1)
            left.append(s[i - len(p) + 1])                       # move on by one letter
    return starts


def trace(s, p):
    events = []
    st = dict(need={}, missing=0, right=None, left=0, starts=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, need=dict(st['need']), missing=st['missing'], right=st['right'], left=st['left'],
                           starts=list(st['starts']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findAnagrams(self, s: str, p: str) -> list[int]:
            need = Counter(p)
            st['need'] = need                                    # display only
            missing = len(p)
            st['missing'] = missing                              # display only
            starts = []
            st['starts'] = starts                                # display only
            rec('start')

            for right, letter in enumerate(s):
                helps = need[letter] > 0                         # display only
                if need[letter] > 0:
                    missing -= 1
                need[letter] -= 1
                st.update(missing=missing, right=right)          # display only
                rec('in', helps=helps)

                if right >= len(p):
                    gone = s[right - len(p)]
                    need[gone] += 1
                    st['left'] += 1                              # display only
                    if need[gone] <= 0:                          # display only
                        rec('out', gone=gone, missed=False)
                    if need[gone] > 0:
                        missing += 1
                        st['missing'] = missing                  # display only
                        rec('out', gone=gone, missed=True)

                if missing == 0:
                    starts.append(right - len(p) + 1)
                    rec('found')
            try:                                                 # so the last step is tied to the return line
                return starts
            finally:
                rec('done')

    assert Solution().findAnagrams(s, p) == by_sorting(s, p)
    return events


def letters(n):
    return 'nothing is missing' if n == 0 else f"{n} letter{'s are' if n > 1 else ' is'} missing"


def listed(xs):
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1] if xs else 'no position at all'


def words(e, s, p, note, seen):
    kind, right = e['kind'], e['right']
    if kind == 'start':
        return (f"We need the letters of {p}, in any order. So {letters(e['missing'])}.",
                note or f"A window of {len(p)} letters will move over the string.", KEY)
    if kind == 'found':
        piece = s[e['left']:right + 1]
        return (f"{piece} has exactly the letters of {p}. It begins at {e['left']}, so {e['left']} goes into the answer.",
                note or ("We don't jump ahead, because the next one may overlap it." if 'found' not in seen else ''), KEY)
    if kind == 'done':
        return f"That's the whole string. The answer is {listed(e['starts'])}.", note or "Each letter came in once and left at most once.", END
    if kind == 'in':
        ch = s[right]
        if e['helps']:
            return (f"{ch} comes in. We still need one, so it helps. Now {letters(e['missing'])}.", note,
                    KEY if note or 'helps' not in seen else STEP)
        spare = -e['need'][ch]
        why = f"We don't need any {ch}" if ch not in p else "We have enough of them"
        return f"{ch} comes in. {why}, so that's {spare} too many. Still, {letters(e['missing'])}.", note, KEY if note else STEP
    gone, new = e['gone'], e['gone'] == s[right]
    if e['missed']:
        return (f"The window is one too long, so the oldest letter leaves. We needed that {gone}, so {letters(e['missing'])} now.", note,
                KEY if note or 'missed' not in seen else STEP)
    if new:
        return (f"The window is one too long, so the oldest letter leaves. It's another {gone}, so nobody misses it.", note,
                KEY if note or 'spare' not in seen else STEP)
    return (f"The window is one too long, so the oldest letter leaves. That {gone} was one too many, so nobody misses it.",
            note, KEY if note or 'spare' not in seen else STEP)


def build(case, subtitle, notes=None):
    s, p = case
    sc = Scene('#438 Find All Anagrams in a String: what is still missing?', subtitle, height=540)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'new letter'), (style('window')[1], 'window'), (style('good')[1], 'an anagram'), (style('bad')[1], 'too many')]
    for e in trace(s, p):
        kind, left, right = e['kind'], e['left'], e['right']
        note = notes.get(kind) or notes.get((kind, right), '')
        cells = {i: 'muted' for i in range(left)}
        span = None
        if right is not None and kind != 'done':
            span = (left, right)
            cells.update({i: 'good' if kind == 'found' else 'window' for i in range(left, right + 1)})
            if kind != 'found':
                cells[right] = 'active'
        if kind == 'done':
            cells = {i: 'good' if any(b <= i < b + len(p) for b in e['starts']) else 'muted' for i in range(len(s))}
        chips = []
        for ch in sorted(e['need']):
            n = e['need'][ch]
            if ch in p or n:
                chips.append((f'{ch}: need {n}' if n > 0 else f'{ch}: complete' if n == 0 else f'{ch}: {-n} too many',
                              'plain' if n > 0 else 'good' if n == 0 else 'bad'))
        cap, sub, hold = words(e, s, p, note, seen)
        seen.add(kind)
        if kind == 'in' and e['helps']:
            seen.add('helps')
        if kind == 'out':
            seen.add('missed' if e['missed'] else 'spare')
        starts = [(str(b), 'good') for b in e['starts']]
        sc.frame([ArrayView(list(s), cells, window=span), ChipsView(chips, title=f'The list for {p}'),
                  ChipsView(starts, title='Starts found')],
                 cap, sub, hold, legend=legend, counters={'missing': e['missing']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_sorting(*case) == same_sum(*case) == begin_again(*case) == want
    assert by_sorting(*HARD_SUM) == [3, 4] and same_sum(*HARD_SUM) == [0, 3, 4, 6]
    assert by_sorting(*HARD_RESTART) == [1, 2, 4] and begin_again(*HARD_RESTART) == [2]
    return [
        (build(HARD_SUM, 'Hard example: s = "bbdabeacd", p = "abe". Same sum, other letters. Answer: 3 and 4.', NOTES_SUM),
         "Give each letter a number, add them up, and look for windows with the same sum as p. That passes both of LeetCode's examples. Here, bbd and acd "
         "add up to the same number as abe, so you'd return 0, 3, 4 and 6. The right answer is 3 and 4."),
        (build(HARD_RESTART, 'Hard example: s = "abacbca", p = "abc". Three places that overlap. Answer: 1, 2 and 4.', NOTES_RESTART),
         "Empty the window when a letter is one too many, and begin again there. That also passes both of LeetCode's examples. Here, you'd throw away letters "
         "that belong to the next anagram, and return only 2. The right answer is 1, 2 and 4."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: s = "cbaebabacd", p = "abc"')
    finish(sc, 438, "Watch the number of missing letters. Each time it gets to 0, the window is an anagram, and its first position goes into the answer.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
