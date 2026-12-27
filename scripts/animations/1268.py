#!/usr/bin/env python3
"""#1268 Search Suggestions System: sort once, then narrow the range of matches with each letter.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import bisect
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (['mobile', 'mouse', 'moneypot', 'monitor', 'mousepad'], 'mouse')      # LeetCode example 1
SAMPLES = [MAIN, (['havana'], 'havana')]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, position of the letter), or by 'start' / 'sorted' / 'done', and hold the frame.
# 1) Finding the start of the matches, and taking three words from there.
HARD_BEHIND = (['cow', 'care', 'dog', 'cap', 'cat', 'car'], 'care')
NOTES_BEHIND = {
    'sorted': "This time, there are words behind the matches as well. In LeetCode's example, the matches were at the very end.",
    ('suggest', 2): "Look only for the start and take three from there, and you'd suggest cat as well.",
    ('suggest', 3): "And here, you'd suggest care, cat and cow, although only one of them fits.",
    'done': "The lower end has to move, too. Or you check each of the three words before you suggest it.",
}
# 2) Checking the newest letter against all the words again.
HARD_LETTER = (['bat', 'cat', 'car', 'bar', 'cab'], 'cars')
NOTES_LETTER = {
    'start': "All of these words have an a in second place. That's a trap.",
    ('suggest', 1): "Look for an a in second place in the whole list, and bar and bat would be back.",
    ('suggest', 3): "Nothing is left. The list for this letter is empty, but it has to be in the answer.",
    'done': "Check only the newest letter, in all the words, and you'd suggest bar and bat after c, a.",
}


def by_filter(products, word):
    """The slow, certain answer: filter and sort everything for each letter."""
    return [sorted(p for p in products if p.startswith(word[:i]))[:3] for i in range(1, len(word) + 1)]


def three_from_start(products, word):
    """First attempt 1: find the start with a binary search, and take the next three."""
    order = sorted(products)
    starts = [bisect.bisect_left(order, word[:i]) for i in range(1, len(word) + 1)]
    return [order[at:at + 3] for at in starts]


def newest_letter(products, word):
    """First attempt 2: look for the newest letter at its place, in all the words."""
    order = sorted(products)
    return [[p for p in order if len(p) > i and p[i] == letter][:3] for i, letter in enumerate(word)]


def trace(given, typed):
    products = list(given)
    events = []
    st = dict(start=0, end=len(products), i=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, products=list(products), **{**st, **kw}))

    rec('start')

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def suggestedProducts(self, products: list[str], searchWord: str) -> list[list[str]]:
            products.sort()

            start = 0
            end = len(products)
            rec('sorted')
            result = []

            for i, letter in enumerate(searchWord):
                st['i'] = i                                      # display only
                rec('type', letter=letter)
                while start < end and (len(products[start]) <= i or products[start][i] != letter):
                    start += 1
                    st['start'] = start                          # display only
                    rec('drop', letter=letter, gone=start - 1)
                while start < end and (len(products[end - 1]) <= i or products[end - 1][i] != letter):
                    end -= 1
                    st['end'] = end                              # display only
                    rec('drop', letter=letter, gone=end)

                result.append(products[start:min(start + 3, end)])
                rec('suggest', shown=result[-1], letter=letter)
            try:                                                 # so the last step is tied to the return line
                return result
            finally:
                rec('done', shown=result[-1])

    assert Solution().suggestedProducts(products, typed) == by_filter(given, typed)
    return events


def listed(words):
    return words[0] if len(words) == 1 else ', '.join(words[:-1]) + ' and ' + words[-1]


ORDINAL = ['first', 'second', 'third', 'fourth', 'fifth', 'sixth']


def text(e, typed, note, seen):
    kind = e['kind']
    first_time = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return (f"Somebody types {typed}, letter by letter. After each letter, suggest up to three products that begin like that.",
                note or "If there are more than three, the first ones in alphabetical order win.", KEY)
    if kind == 'sorted':
        return ("Sort the products once. Now all the words with the same beginning stand next to each other.",
                note or "So the matches are always one range, and we only need to remember where it starts and ends.", KEY)
    if kind == 'done':
        return f"The word is complete. We've got {len(typed)} lists of suggestions, one per letter.", note, END
    i, letter = e['i'], e['letter']
    if kind == 'type':
        return (f"The {'first' if i == 0 else 'next'} letter is {letter}. Do the words at both ends of the range have it in {ORDINAL[i]} place?",
                note or ("Everything in the range has the earlier letters already, so we only look at the newest one." if i == 1 else ''), KEY if note or i == 1 else 1.6)
    if kind == 'drop':
        word = e['products'][e['gone']]
        why = f"has no {ORDINAL[i]} letter" if len(word) <= i else f"has {'an' if word[i] in 'aefhilmnorsx' else 'a'} {word[i]} there"
        return f"{word.capitalize()} {why}, so it drops out.", note or ("It'll never come back. More letters can only rule words out." if first_time else ''), KEY if note or first_time else 1.2
    shown = e['shown']
    left = e['end'] - e['start']
    if not shown:
        return f"No product begins with {typed[:i + 1]}.", note, KEY
    if left > 3:
        cap = f"{left} words begin with {typed[:i + 1]}. Suggest the first three of them."
    else:
        cap = f"Only {listed(shown)} {'is' if left == 1 else 'are'} left. Suggest {'it' if left == 1 else 'them'}." if left < 3 else f"Exactly three are left: {listed(shown)}."
    return cap, note or ("They're the first three in alphabetical order, because the range is sorted." if first_time else ''), KEY if note or first_time else 1.8


def build(case, subtitle, notes=None):
    given, typed = case
    n, wide = len(given), max(map(len, given))
    sc = Scene('#1268 Search Suggestions: narrow the range', subtitle, height=440 + 40 * n)
    legend = [(ACTIVE, 'newest letter'), (style('window')[1], 'typed before'), (style('good')[1], 'suggested')]
    seen, shown = set(), []
    for e in trace(given, typed):
        kind, i = e['kind'], e['i']
        note = (notes or {}).get(kind if i is None or kind == 'done' else (kind, i), '')
        shown = e.get('shown', shown if kind == 'start' else [])
        looks, cells, labels = {}, [], []
        for r, word in enumerate(e['products']):
            cells.append([word[c] if c < len(word) else None for c in range(wide)])
            inside = e['start'] <= r < e['end']
            labels.append('start' if inside and r == e['start'] and kind != 'start' else 'last' if inside and r == e['end'] - 1 and kind != 'start' else ' ')
            for c in range(wide):
                look = 'plain' if inside and c < len(word) else 'muted'
                if inside and i is not None and c < len(word):
                    if kind in ('suggest', 'done') and word in shown:
                        look = 'good'
                    elif c < i:
                        look = 'window'
                    elif c == i and kind != 'done':
                        look = 'active'
                if kind == 'drop' and r == e['gone'] and (c == i or (len(word) <= i and c < len(word))):
                    look = 'bad'
                looks[(r, c)] = look
        cap, sub, hold = text(e, typed, note, seen)
        so_far = '' if i is None else typed[:i + 1]
        chips = ChipsView([(w, 'good') for w in shown], f'Suggestions after {so_far}' if so_far else 'Suggestions', empty='(none yet)' if kind != 'suggest' else '(none)')
        sc.frame([DPTableView(cells, row_labels=labels, styles=looks, max_cell=42), chips], cap, sub, hold, counters={'typed': so_far or '-'}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case in SAMPLES:                                         # both first attempts pass LeetCode's examples
        assert by_filter(*case) == three_from_start(*case) == newest_letter(*case)
    assert by_filter(*HARD_BEHIND)[2:] == [['car', 'care'], ['care']] and three_from_start(*HARD_BEHIND)[2:] == [['car', 'care', 'cat'], ['care', 'cat', 'cow']]
    assert by_filter(*HARD_LETTER)[1:] == [['cab', 'car', 'cat'], ['car'], []] and newest_letter(*HARD_LETTER)[1:3] == [['bar', 'bat', 'cab'], ['bar', 'car']]
    return [
        (build(HARD_BEHIND, 'Hard example: cow, care, dog, cap, cat, car. Typed: care. Other words come after the matches.', NOTES_BEHIND),
         "Find where the matches begin, and take the next three words. That passes both of LeetCode's examples, because nothing comes after the "
         "matches there. Here, after car you'd also suggest cat. Only car and care are right."),
        (build(HARD_LETTER, 'Hard example: bat, cat, car, bar, cab. Typed: cars. The same letters in the same places.', NOTES_LETTER),
         "Look only at the newest letter, but in all the words. That passes both of LeetCode's examples. Here, after c, a you'd suggest bar and "
         "bat, because they have an a in second place, too. The right suggestions are cab, car and cat."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: mobile, mouse, moneypot, monitor, mousepad. Typed: mouse.')
    finish(sc, 1268, "Watch the letter u. The first three words drop out one after the other, and the range that's left is the answer from then on.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
