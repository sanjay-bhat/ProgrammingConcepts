#!/usr/bin/env python3
"""#320 Generalized Abbreviation: each letter goes or stays, and the count waits until a letter stays.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 'word'                                                    # LeetCode example 1
SAMPLES = [(MAIN, 16), ('a', 2)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by the result that is finished, or by the kind of step, and hold the frame.
# 1) Writing the count as a single character: '0' + 10 isn't a digit any more.
#    The whole run is far too long to watch, so only the way to four of the 4,096 results is recorded.
HARD_LONG = 'abcdefghijkl'
FOLLOW = ['g' * 12, 'g' * 11 + 's', 'g' * 10 + 'sg', 's' + 'g' * 11]          # g = goes, s = stays
NOTES_LONG = {
    'start': "The word has 12 letters, so a count can have two digits. We follow four of the 4,096 results.",
    '12': "Written as a single character, 12 would be a '<'. It's the 12th character after the 0.",
    '10k1': "Two numbers, and only the first one has two digits.",
    'done': "The words of LeetCode's examples have at most four letters. So a count with two digits never appears there.",
}
# 2) Skipping equal letters, as in the problem 'Subsets II', out of fear of duplicates.
HARD_EQUAL = 'aab'
NOTES_EQUAL = {
    'start': "The two a's are equal. Do we have to watch out for equal results?",
    '1a1': "Whoever skips equal letters never gets here, because the first a went and the second one stays.",
    'a1b': "It looks like 1ab, but it's another result: here, the second a is cut out.",
    'done': "Skip equal letters, and 1a1 and 1ab would be missing. You'd get 6 results.",
}


def by_patterns(word):
    """The slow, certain answer: a number stands for each way to set the switches."""
    out = []
    for bits in range(2 ** len(word)):
        text, gone = '', 0
        for i, c in enumerate(word):
            if bits >> i & 1:
                text, gone = text + (str(gone) if gone else '') + c, 0
            else:
                gone += 1
        out.append(text + (str(gone) if gone else ''))
    return out


def one_character(word):
    """First attempt 1: the count is written as one character, '0' plus the count."""
    out = []

    def go(i, text, gone):
        number = chr(ord('0') + gone) if gone else ''
        if i == len(word):
            return out.append(text + number)
        go(i + 1, text, gone + 1)
        go(i + 1, text + number + word[i], 0)
    go(0, '', 0)
    return out


def skip_equal(word):
    """First attempt 2: after an equal letter that went, this one may not stay."""
    out = []

    def go(i, text, gone):
        number = str(gone) if gone else ''
        if i == len(word):
            return out.append(text + number)
        go(i + 1, text, gone + 1)
        if not (i and gone and word[i] == word[i - 1]):
            go(i + 1, text + number + word[i], 0)
    go(0, '', 0)
    return out


def trace(word, follow=None):
    events, picks, shown = [], [], []
    st = dict(total=0)

    def rec(kind, text='', skipped=0):
        way = ''.join(picks)
        if follow and not any(f.startswith(way) for f in follow):
            return
        if kind == 'result':
            shown.append(text)
        events.append(dict(kind=kind, way=way, text=text, skipped=skipped, shown=shown[:], total=st['total']))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def generateAbbreviations(self, word):
            result = []

            def go(i, text, skipped):
                if i:                                            # display only: the call that brought us here
                    rec('goes' if picks[-1] == 'g' else 'stays', text, skipped)
                number = str(skipped) if skipped else ""
                if i == len(word):
                    result.append(text + number)
                    st['total'] = len(result)                    # display only
                    rec('result', text + number, 0)
                    return

                picks.append('g')                                # display only
                go(i + 1, text, skipped + 1)
                picks[-1] = 's'                                  # display only
                go(i + 1, text + number + word[i], 0)
                picks.pop()                                      # display only

            rec('start')
            go(0, "", 0)
            try:                                                 # so the last step is tied to the return line
                return result
            finally:
                rec('done')

    result = Solution().generateAbbreviations(word)
    assert sorted(result) == sorted(by_patterns(word)) and len(set(result)) == len(result)
    return events


def words(e, word, note, seen, before):
    k, i, sk = e['kind'], len(e['way']) - 1, e['skipped']
    c = word[i] if i >= 0 else ''
    if word.count(c) == 2 and c:                                 # tell equal letters apart
        c = f"{'first' if word.index(c) == i else 'second'} {c}"
    if k == 'start':
        return f"We go through {word}, letter by letter. Each one goes or stays.", note or "While letters go, we only count them.", KEY
    if k == 'goes':
        return (f"Now the {c} goes. The count is {sk}, and we don't write it yet.",
                "The next letter might go, too. Then it's part of the same number." if k not in seen else '', KEY if k not in seen else 0.7 if len(word) > 9 else STEP)
    if k == 'stays':
        number = e['text'][:-1]
        had = before['way'].startswith(e['way'][:-1] + 'g')      # we have just tried the other choice
        lead = f"Back to the {c}. This time, it stays." if had else f"The {c} stays."
        digits = ''
        for ch in reversed(number):
            if not ch.isdigit():
                break
            digits = ch + digits
        if digits:
            return f"{lead} So write the count, {digits}, and then the {c}.", "Now the number is complete, and we count from 0 again." if 'number' not in seen else '', KEY if 'number' not in seen else STEP
        return f"{lead} The count is 0, so we only write the {c}.", "A 0 would mean that something was cut out here." if 'zero' not in seen else '', KEY if 'zero' not in seen else STEP
    if k == 'result':
        t = e['text']
        return (f"The word is over. The result is {t}.", note or ("If letters went at the end, their count is written now." if k not in seen else ''), KEY if note or k not in seen else 0.9)
    return f"All the choices are tried. {word} has {e['total']:,} abbreviations.", note or "Each letter doubles the number of results.", END


def build(word, subtitle, notes=None, follow=None):
    long = len(word) > 9
    sc = Scene('#320 Generalized Abbreviation: does this letter go or stay?', subtitle, width=900, height=590, side_width=230)
    notes, seen, before = notes or {}, set(), None
    legend = [(style('good')[1], 'stays'), (style('gold')[1], 'goes'), (ACTIVE, 'this letter')]
    for e in trace(word, follow):
        k = e['kind']
        cap, sub, hold = words(e, word, notes.get(e['text'] if k == 'result' else k, ''), seen, before)
        seen.add(k)
        if k == 'stays':
            seen.add('number' if any(ch.isdigit() for ch in e['text'][-2:-1]) else 'zero')
        before = e
        looks = {i: 'good' if p == 's' else 'gold' for i, p in enumerate(e['way'])}
        at = {} if k not in ('goes', 'stays') else {('goes' if k == 'goes' else 'stays'): len(e['way']) - 1}
        calls = [(f"{word[i]} {'goes' if p == 'g' else 'stays'}", 'gold' if p == 'g' else 'good') for i, p in enumerate(e['way'])]
        chips = [(s, 'active' if k == 'result' and j == len(e['shown']) - 1 else 'good') for j, s in enumerate(e['shown'])]
        sc.frame([ArrayView(list(word), looks, at, title='word', indices=False, cell=None if long else 52),
                  TextView([f"text so far:  {e['text'] or '(nothing)'}", f"count:        {e['skipped']}"], size=18),
                  ChipsView(chips, title='Results' if not follow else 'The results that we follow')],
                 cap, sub, hold, side=StackView(calls, 'Choices', note='the last one on top', empty='(none yet)'), legend=legend, counters={'results': f"{e['total']:,}"})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for word, n in SAMPLES:
        assert len(by_patterns(word)) == n and sorted(by_patterns(word)) == sorted(one_character(word)) == sorted(skip_equal(word))
    right, wrong = by_patterns(HARD_LONG), one_character(HARD_LONG)
    assert len(right) == 4096 and '12' in right and '12' not in wrong and '<' in wrong and ':k1' in wrong
    right, wrong = by_patterns(HARD_EQUAL), skip_equal(HARD_EQUAL)
    assert len(right) == 8 and set(right) - set(wrong) == {'1a1', '1ab'}
    return [
        (build(HARD_LONG, 'Hard example: 12 letters. Four of the 4,096 results: 12, 11l, 10k1 and a11.', NOTES_LONG, FOLLOW),
         "Write the count as a single character, the 0 plus the count. That passes both of LeetCode's examples, and works up to 9. "
         "But for 12 letters, you'd get a '<' where the answer is 12, and ':k1' where it's 10k1."),
        (build(HARD_EQUAL, 'Hard example: two equal letters. All 8 results are different.', NOTES_EQUAL),
         "Skip a letter if the same one went just before, as you'd do to avoid equal subsets. Both of LeetCode's examples have only different letters, so that passes. "
         "But here, 1a1 and 1ab would be missing. The answer has 8 results, not 6."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: word = "word"')
    finish(sc, 320, "Watch the count while letters go. It's only written when a letter stays, or when the word is over.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
