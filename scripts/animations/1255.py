#!/usr/bin/env python3
"""#1255 Maximum Score Words Formed by Letters: try every set of words, and check it against the letters.

The trace comes from running the notebook's Python solution with a recorder added; the algorithm lines are
unchanged.
"""
import os
import sys
from collections import Counter
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403


def points(**given):
    return [given.get(chr(ord('a') + i), 0) for i in range(26)]


MAIN = (['dog', 'cat', 'dad', 'good'], list('aacdddgoo'), points(a=1, c=9, d=5, g=3, o=2))     # LeetCode example 1
SAMPLES = [(MAIN, 23), ((['xxxz', 'ax', 'bx', 'cx'], list('zabcxxx'), points(a=4, b=4, c=4, x=5, z=10)), 27),
           ((['leetcode'], list('letcod'), points(l=1, e=1, t=1, c=1, o=1, d=1)), 0)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by the mask, or by 'start' / 'done', and hold the frame.
# 1) Try each word as the first one, and then take whatever still fits, in the given order.
HARD_ORDER = (['ab', 'ac', 'ad'], list('aabcd'), points(a=1, b=1, c=5, d=5))
NOTES_ORDER = {
    'start': 'Every word needs an a, and there are only two of them. So two words at most. But which two?',
    3: 'Begin with either of these words, and take what fits, in the given order. You always end up here.',
    6: "Both good words, and the cheap one left out. You only find this set if you're ready to skip a word that would fit.",
    'done': "Begin with any word and take whatever fits, and ab always gets in. You'd return 8.",
}
# 2) Keeping the words in a set, or in a map from the word to its score. The same word can be there twice.
HARD_TWICE = (['go', 'go', 'ox'], list('ggoox'), points(g=3, o=2, x=1))
NOTES_TWICE = {
    'start': 'The word go is there twice. So you may form it twice, if there are enough letters.',
    3: 'Two different positions, so two different words, although they look the same.',
    'done': "Put the words into a set first, and one go disappears. You'd return 8.",
}


def by_trying(words, letters, score):
    """The slow, certain answer: cross out the letters one by one, for every choice of words."""
    best = 0
    for size in range(len(words) + 1):
        for chosen in combinations(range(len(words)), size):
            pool, total = list(letters), 0
            for c in ''.join(words[i] for i in chosen):
                if c not in pool:
                    break
                pool.remove(c)
                total += score[ord(c) - ord('a')]
            else:
                best = max(best, total)
    return best


def take_what_fits(words, letters, score):
    """First attempt 1: each word gets to be the first one once. Then go through the others, and take what fits."""
    best = 0
    for first in range(len(words)):
        have, total = Counter(letters), 0
        for w in [words[first]] + words[:first] + words[first + 1:]:
            need = Counter(w)
            if need <= have:
                have -= need
                total += sum(score[ord(c) - ord('a')] for c in w)
        best = max(best, total)
    return best


def no_twins(words, letters, score):
    """First attempt 2: the right idea, but every word only once."""
    return by_trying(sorted(set(words)), letters, score)


def trace(words, letters, score):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxScoreWords(self, words: list[str], letters: list[str], score: list[int]) -> int:
            from collections import Counter
            avail = Counter(letters)
            w = len(words)
            best = 0
            rec('start', best=0)

            for mask in range(1 << w):
                used: dict[str, int] = Counter()
                total = 0
                for i in range(w):
                    if mask & (1 << i):
                        for c in words[i]:
                            used[c] += 1
                            total += score[ord(c) - ord('a')]

                before = best                                    # display only
                if all(used[c] <= avail[c] for c in used):
                    best = max(best, total)
                over = {c: n for c, n in used.items() if n > avail[c]}    # display only
                rec('set', mask=mask, used=dict(used), total=total, over=over, before=before, best=best)

            try:
                return best
            finally:
                rec('done', best=best)

    assert Solution().maxScoreWords(words, letters, score) == by_trying(words, letters, score) == events[-1]['best']
    return events


def listed(xs):
    xs = [str(x) for x in xs]
    return ' and '.join([', '.join(xs[:-1]), xs[-1]] if len(xs) > 1 else xs)


def say(e, words, have, notes, seen):
    k = e['kind']
    note = notes.get(e['mask'] if k == 'set' else k, '')
    if k == 'start':
        return (f"There are {len(words)} words. Each one is either in or out, so there are {1 << len(words)} sets. Try them all.",
                note or 'A set is allowed if there are enough letters for all its words together.', KEY)
    if k == 'done':
        return f"All {1 << len(words)} sets are done. The best score is {e['best']}.", note or 'Nothing was guessed. Every set had its turn.', END
    chosen = [w for i, w in enumerate(words) if e['mask'] >> i & 1]
    if not chosen:
        return 'Begin with the empty set. No words, so no points. It always fits.', "That's why the answer is never below 0.", 2.2
    first = 'fit' not in seen if not e['over'] else 'over' not in seen
    seen.add('over' if e['over'] else 'fit')
    names = listed(chosen)
    if e['over']:
        c = next(iter(e['over']))
        n = have.get(c, 0)
        why = f'needs the letter {c}, but there is none' if not n else f"needs the letter {c} {e['used'][c]} times, but there {'is only one' if n == 1 else f'are only {n}'}"
        return (f"The set {names} {why}.",
                note or ("Not allowed, so its score doesn't count, however high it is." if first else ''), KEY if note or first else 1.4)
    if e['best'] > e['before']:
        return (f"The set {names} fits, and gives {e['total']} points. That's the best so far.",
                note or ('Count the letters that all the words need together, and compare with what we have.' if first else ''), KEY if note or first else 1.9)
    return f"The set {names} fits, but {e['total']} points are not more than {e['best']}.", note, KEY if note else 1.5


def build(words, letters, score, subtitle, notes=None):
    sc = Scene('#1255 Maximum Score Words Formed by Letters', subtitle, side_width=215)
    legend = [(ACTIVE, 'in the set'), (style('good')[1], 'enough letters, or the best'), (REJECT, 'not enough')]
    have = Counter(letters)
    abc = sorted(set(letters) | set(''.join(words)))
    value = lambda w: sum(score[ord(c) - ord('a')] for c in w)
    fits, seen, winner = [], set(), 0
    for e in trace(words, letters, score):
        k = e['kind']
        inside = [i for i in range(len(words)) if k == 'set' and e['mask'] >> i & 1]
        used = e.get('used', {})
        if k == 'set' and e['best'] > e['before']:
            winner = e['mask']
        if k == 'done':
            inside = [i for i in range(len(words)) if winner >> i & 1]
        if k == 'set' and not e['over']:
            fits.append(('+'.join(words[i] for i in inside) or 'none', e['total']))
        top = e['best'] if k != 'start' else None
        side = [(n, v, *(['good'] if v == top and (k == 'done' or i == len(fits) - 1) else [])) for i, (n, v) in enumerate(fits)]
        rows = [[score[ord(c) - ord('a')] for c in abc], [have.get(c, 0) for c in abc], [used.get(c, 0) if k == 'set' else None for c in abc]]
        looks = {(2, j): 'bad' if c in e['over'] else 'good' for j, c in enumerate(abc) if c in used} if k == 'set' else {}
        cap, sub, hold = say(e, words, have, notes or {}, seen)
        sc.frame([ArrayView(words, {i: 'good' if k == 'done' else 'active' for i in inside}, title='words', cell=82, indices=True, subs={i: f'{value(w)} points' for i, w in enumerate(words)}),
                  DPTableView(rows, row_labels=['points', 'we have', 'needed'], col_labels=abc, styles=looks, max_cell=50, font=18, gap=6, title='Letters')],
                 cap, sub, hold, side=MapView(side, 'Sets that fit', headers=('words', 'points'), empty='(none yet)'),
                 counters={'mask': e['mask'] if k == 'set' else '-', 'best': e['best']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert take_what_fits(*case) == no_twins(*case) == by_trying(*case) == want
    assert by_trying(*HARD_ORDER) == 12 and take_what_fits(*HARD_ORDER) == 8
    assert by_trying(*HARD_TWICE) == 10 and no_twins(*HARD_TWICE) == 8
    return [
        (build(*HARD_ORDER, 'Hard example: words = ["ab","ac","ad"], letters = a,a,b,c,d. Answer: 12.', NOTES_ORDER),
         "Let each word be the first one once, and then take whatever still fits, in the given order. That passes all of LeetCode's examples. Here, ab always fits, "
         "so it's always taken, and uses up an a. You'd return 8. The best set leaves out a word that would fit."),
        (build(*HARD_TWICE, 'Hard example: words = ["go","go","ox"], letters = g,g,o,o,x. Answer: 10.', NOTES_TWICE),
         "Put the words into a set, or into a map from the word to its score. In LeetCode's examples, all the words are different, so nothing goes wrong. Here, go is there twice, "
         "and there are enough letters for both. With only one go, you'd return 8."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'LeetCode example 1: letters = a,a,c,d,d,d,g,o,o', {12: "Three d's are needed, and there are exactly three."})
    finish(sc, 1255, "Watch the set dad and good: it's allowed because there are exactly three d's. Together with dog, it would need four.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
