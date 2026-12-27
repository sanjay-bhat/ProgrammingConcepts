#!/usr/bin/env python3
"""#527 Word Abbreviation: group the words that can clash, sort each group, compare neighbours.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ['like', 'god', 'internal', 'me', 'internet', 'interval', 'intension', 'face', 'intrusion']   # LeetCode example 1
SAMPLES = [(MAIN, ['l2e', 'god', 'internal', 'me', 'i6t', 'interval', 'inte4n', 'f2e', 'intr4n']),
           (['aa', 'aaa'], ['aa', 'aaa'])]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, word), or by the kind alone, and hold the frame.
# 1) One number of letters for the whole group.
HARD_WHOLE = ['window', 'winnow', 'willow', 'wallow']
NOTES_WHOLE = {
    'start': "All four have six letters, start with w and end with w. So they can all clash.",
    ('word', 'wallow'): "It differs from everybody at its second letter. So it can stop there.",
    'done': "Give the whole group the same number of letters, and all four words would stay as they are.",
}
# 2) Grouping only by the first and the last letter.
HARD_LENGTH = ['stream', 'steam', 'system']
NOTES_LENGTH = {
    'start': "All three start with s and end with m. But look at the lengths.",
    ('group', 'steam'): "It starts like stream. But the number in the short form gives the length away, so they can't clash.",
    'done': "Forget the length, and stream and steam would clash. You'd return str2m and steam.",
}


def short(word, show):
    hidden = len(word) - show - 1
    return word if hidden <= 1 else word[:show] + str(hidden) + word[-1]


def in_rounds(words):
    """The slow, certain answer: exactly what the task says, round by round."""
    show = [1] * len(words)
    while True:
        forms = [short(w, k) for w, k in zip(words, show)]
        count = Counter(forms)
        if max(count.values()) == 1:
            return forms
        show = [k + (count[f] > 1) for k, f in zip(show, forms)]


def shared(a, b):
    return len(os.path.commonprefix([a, b]))


def same_for_all(words):
    """First attempt 1: every word of a group shows as many letters as the closest pair needs."""
    out = []
    for w in words:
        group = [o for o in words if (len(o), o[0], o[-1]) == (len(w), w[0], w[-1])]
        out.append(short(w, 1 + max((shared(a, b) for a in group for b in group if a != b), default=0)))
    return out


def no_length(words):
    """First attempt 2: words clash if they start and end alike, whatever their length."""
    return [short(w, 1 + max((shared(w, o) for o in words if o != w and o[0] == w[0] and o[-1] == w[-1]), default=0)) for w in words]


def trace(words):
    events = []
    st = dict(groups={}, show={}, answer=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, groups={k: list(v) for k, v in st['groups'].items()}, show=dict(st['show']), answer=list(st['answer']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def wordsAbbreviation(self, words: list[str]) -> list[str]:
            groups = defaultdict(list)
            st['groups'] = groups                                # display only
            rec('start')
            for word in words:
                groups[len(word), word[0], word[-1]].append(word)
                rec('group', word=word)

            show = {}
            st['show'] = show                                    # display only
            for group in groups.values():
                group.sort()
                if len(group) > 1:                               # display only
                    rec('sort', group=list(group))
                for word in group:
                    show[word] = 1
                if len(group) == 1:                              # display only
                    rec('alone', word=word, group=list(group))
                for one, two in zip(group, group[1:]):
                    same = 0
                    while one[same] == two[same]:
                        same += 1
                    rec('pair', one=one, two=two, same=same, group=list(group))
                    show[one] = max(show[one], same + 1)
                    show[two] = max(show[two], same + 1)
                    rec('need', one=one, two=two, same=same, group=list(group))

            answer = []
            st['answer'] = answer                                # display only
            for word in words:
                hidden = len(word) - show[word] - 1
                if hidden <= 1:
                    answer.append(word)
                    rec('stay', word=word, hidden=hidden)
                else:
                    answer.append(word[:show[word]] + str(hidden) + word[-1])
                    rec('word', word=word, hidden=hidden)
            try:                                                 # so the last step is tied to the return line
                return answer
            finally:
                rec('done')

    assert Solution().wordsAbbreviation(list(words)) == in_rounds(words)
    return events


def listed(d):
    return d[0] if len(d) == 1 else ', '.join(d[:-1]) + ' and ' + d[-1]


def letters(n):
    return 'one letter' if n == 1 else f'{n} letters'


def words_for(e, notes, seen):
    k, w = e['kind'], e.get('word', '')
    note = notes.get((k, w), notes.get(k, ''))
    if k == 'start':
        return "A short form is the first letter, the number of letters left out, and the last letter.", note or "Which words can get the same one? Only words with the same length, first letter and last letter.", KEY
    if k == 'group':
        mates = e['groups'][len(w), w[0], w[-1]]
        cap = f"The word {w} has {len(w)} letters, starts with {w[0]} and ends with {w[-1]}."
        if len(mates) > 1:
            return f"{cap} It joins {listed(mates[:-1])}.", note or ("With one letter in front, they'd have the same short form." if 'join' not in seen else ''), KEY
        return f"{cap} That's a new group.", note, KEY if note else QUICK * 1.8
    if k == 'alone':
        return f"The word {w} is alone in its group. One letter in front is enough.", '', QUICK * 1.8
    if k == 'sort':
        return f"There are {len(e['group'])} words in this group. We sort them by the alphabet.", "Now the words that start most alike are next to each other.", STEP
    if k == 'pair':
        a, b, n = e['one'], e['two'], e['same']
        return f"The words {a} and {b} share {letters(n)} at the front.", f"Then it's {a[n]} against {b[n]}.", STEP
    if k == 'need':
        a, b, n = e['one'], e['two'], e['same']
        more = [x for x in (a, b) if e['show'][x] > n + 1]
        tail = f" The word {more[0]} needs {e['show'][more[0]]} already, so that stays." if more else ''
        return f"To tell them apart, both have to show at least {n + 1} letters.{tail}", note, KEY
    if k == 'stay':
        h = e['hidden']
        if h == 1:
            return f"With {letters(e['show'][w])} in front, {w} would hide only one letter. That saves nothing, so the word stays.", note or ("The number takes up as much room as the letter." if 'stay' not in seen else ''), KEY if 'stay' not in seen or note else STEP
        return f"With {letters(e['show'][w])} in front, there's nothing left to hide in {w}. So the word stays.", note, STEP
    if k == 'word':
        s = e['show'][w]
        return f"The word {w} shows {letters(s)} in front and hides {e['hidden']}. That makes {e['answer'][-1]}.", note, KEY if note or s > 1 else STEP
    return "All the short forms are different, and they're in the order of the input. That's the answer.", note, END


def build(words, subtitle, notes=None):
    sc = Scene('#527 Word Abbreviation: who can clash?', subtitle, width=900, height=max(550, 358 + 37 * len(words)), side_width=310)
    legend = [(style('good')[1], 'shown'), (ACTIVE, 'first difference, or looking here'), (style('muted')[1], 'hidden')]
    seen = set()
    for e in trace(words):
        k = e['kind']
        cap, sub, hold = words_for(e, notes or {}, seen)
        seen.add('join' if 'It joins' in cap else k)
        main = []
        w = e.get('word')
        cell = 40
        if k in ('start', 'done'):
            got = e['answer']
            main = [MapView([(x, got[i] if got else '', None if not got else 'good' if got[i] != x else 'muted') for i, x in enumerate(words)],
                            'All the words', headers=('word', 'short form') if got else ('word', ''))]
        elif k == 'group':
            main = [ArrayView(list(w), {0: 'active', len(w) - 1: 'active'}, title='word', indices=False, cell=cell)]
        elif k in ('stay', 'word'):
            s = e['show'][w]
            looks = {i: 'good' if i < s or i == len(w) - 1 else 'muted' for i in range(len(w))}
            if k == 'stay':
                looks = {i: 'plain' if i != s or e['hidden'] < 1 else 'active' for i in range(len(w))}
            a = e['answer'][-1]
            res = {i: 'active' if c.isdigit() else 'good' for i, c in enumerate(a)}
            main = [ArrayView(list(w), looks, title='word', indices=False, cell=cell), ArrayView(list(a), res, title='short', indices=False, cell=cell)]
        else:
            for x in e['group']:
                looks = {}
                if k in ('pair', 'need') and x in (e['one'], e['two']):
                    looks = {i: 'good' for i in range(e['same'])} | {e['same']: 'active' if k == 'pair' else 'good'}
                if k == 'alone':
                    looks = {0: 'good'}
                main.append(ArrayView(list(x), looks, title='     ', indices=False, cell=cell))
        if k in ('start', 'group', 'done') and not e['show']:
            rows = [(f'{n} {a}..{b}', ', '.join(v), 'active' if w in v else None) for (n, a, b), v in e['groups'].items()]
            side = MapView(rows, 'Groups', headers=('length, ends', 'words'))
        elif k in ('sort', 'alone', 'pair', 'need'):
            now = {w} if k == 'alone' else {e['one'], e['two']} if k == 'need' else set()
            side = MapView([(x, e['show'].get(x, ''), 'active' if x in now else None) for x in words], 'Letters in front', headers=('word', 'letters'))
        else:
            n = len(e['answer'])
            side = MapView([(x, e['answer'][i] if i < n else '', 'active' if i == n - 1 and k != 'done' else 'good' if i < n and e['answer'][i] != x else 'muted' if i < n else None)
                            for i, x in enumerate(words)], 'Answer', headers=('word', 'short form'))
        if k == 'done':
            side = MapView([(x, e['show'][x], None) for x in words], 'Letters in front', headers=('word', 'letters'))
        sc.frame(main, cap, sub, hold, side=side, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert in_rounds(case) == same_for_all(case) == no_length(case) == want
    assert (in_rounds(HARD_WHOLE), same_for_all(HARD_WHOLE)) == (['window', 'winnow', 'wil2w', 'wa3w'], HARD_WHOLE)
    assert (in_rounds(HARD_LENGTH), no_length(HARD_LENGTH)) == (['st3m', 's3m', 'sy3m'], ['str2m', 'steam', 'sy3m'])
    return [
        (build(HARD_WHOLE, 'Hard example: window, winnow, willow, wallow. Answer: window, winnow, wil2w, wa3w.', NOTES_WHOLE),
         "Look for the longest beginning that two words of a group share, and use that number for the whole group. That passes both of LeetCode's examples. "
         "Here, window and winnow need four letters. With four, willow and wallow couldn't be shortened either, although three and two are enough for them."),
        (build(HARD_LENGTH, 'Hard example: stream, steam, system. Answer: st3m, s3m, sy3m.', NOTES_LENGTH),
         "Group the words only by their first and last letter. That passes both of LeetCode's examples too. "
         "Here, steam would clash with stream, although they aren't equally long, and you'd return str2m and steam."),
    ]


def main():
    args = cli()
    sc = build(MAIN, "LeetCode example 1, with nine words")
    finish(sc, 527, "Watch internet. It starts like four other words, but it ends with a t, so it never clashes with any of them.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
