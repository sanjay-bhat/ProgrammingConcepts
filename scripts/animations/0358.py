#!/usr/bin/env python3
"""#358 Rearrange String k Distance Apart: most copies first, then into the waiting line.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import collections
import heapq
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('aaadbbcc', 2)                                           # LeetCode example 3
SAMPLES = [('aabbcc', 3), ('aaabc', 3), ('aaadbbcc', 2)]

# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# Notes are keyed by (kind of step, place in the result), or by the kind alone, and hold the frame.
# 1) Taking the first allowed letter of the alphabet.
HARD_ORDER = ('aabbccc', 2)
NOTES_ORDER = {
    'start': "There are more cs than anything else, but they come last in the alphabet.",
    ('take', 0): "In alphabetical order, we'd take a now. But the cs need separators, and a is one of them.",
    ('take', 1): "c isn't in the pile, so it can't be chosen. That's how the rule is kept.",
    ('take', 2): "b and c both have 2 copies left now. Either one would be fine.",
    'done': "Taking the first allowed letter gives a b a b c. Then two cs are left, and nothing to put between them.",
}
# 2) The most frequent letter on every k-th place, and then the others in any order.
HARD_STEPS = ('aaabcccd', 3)
NOTES_STEPS = {
    'start': "Two letters have three copies: a and c. And there's no place to spare: 2 times 3, plus 2, is 8.",
    ('take', 1): "c is just as frequent as a. It has to go right behind it, not somewhere after b.",
    ('back', 2): "a was used at place 0. The next place is 3, and that's exactly 3 further.",
    ('take', 5): "b and d are the ones that fill up the rounds. They have only one copy, so it doesn't matter where they go.",
    'done': "If you put a on every third place, and then go on with b, c, d, two cs end up at places 2 and 4. That's too close.",
}


def far_enough(word, k):
    return all(word[i] not in word[max(0, i - k + 1):i] for i in range(len(word)))


def possible(s, k):
    """The slow, certain answer: try all orders, as far as they keep the rule."""
    def go(left, word):
        return not left or any(go(left.replace(x, '', 1), word + x) for x in sorted(set(left)) if x not in word[max(0, len(word) - k + 1):])
    return go(s, '')


def first_allowed(s, k):
    """First attempt 1: for each place, the first letter of the alphabet that's allowed."""
    left, word = s, ''
    while left:
        fits = [x for x in sorted(set(left)) if x not in word[max(0, len(word) - k + 1):]]
        if not fits:
            return ''
        word, left = word + fits[0], left.replace(fits[0], '', 1)
    return word


def every_kth(s, k):
    """First attempt 2: the most frequent letter on places 0, k, 2k, ..., and then the others in alphabetical order."""
    count = collections.Counter(s)
    most = max(count.values())
    if (most - 1) * k + list(count.values()).count(most) > len(s):
        return ''
    first = min(x for x in count if count[x] == most)
    places = [i for start in range(k) for i in range(start, len(s), k)]
    letters = first * most + ''.join(sorted(s.replace(first, '')))
    word = [''] * len(s)
    for i, x in zip(places, letters):
        word[i] = x
    return ''.join(word)


def trace(s, k):
    events = []
    st = dict(ready=[], waiting=[], result='')

    def rec(kind, **kw):
        events.append(dict(kind=kind, **st, **kw))

    def look(ready, waiting, result):                            # what the picture shows
        st.update(ready=[(x, -c) for c, x in sorted(ready)], waiting=[(x, -c) for c, x in waiting], result=''.join(result))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def rearrangeString(self, s: str, k: int) -> str:
            ready = [(-count, letter) for letter, count in collections.Counter(s).items()]
            look(ready, [], [])                                  # display only
            rec('start')
            heapq.heapify(ready)
            waiting = collections.deque()
            result = []

            while ready:
                minus_left, letter = heapq.heappop(ready)
                result.append(letter)

                waiting.append((minus_left + 1, letter))
                look(ready, waiting, result)                     # display only
                rec('take', letter=letter, had=-minus_left)
                if len(waiting) >= k:
                    minus_left, letter = waiting.popleft()
                    if minus_left < 0:
                        heapq.heappush(ready, (minus_left, letter))
                    look(ready, waiting, result)                 # display only
                    rec('back', letter=letter, left=-minus_left)
            try:                                                 # so the last step is tied to the return line
                return ''.join(result) if len(result) == len(s) else ''
            finally:
                rec('done', ok=len(result) == len(s))

    got = Solution().rearrangeString(s, k)
    assert (got != '') == possible(s, k)
    assert not got or (far_enough(got, k) and sorted(got) == sorted(s))
    return events


def copies(c):
    return ('no copies', '1 copy')[c] if c < 2 else f'{c} copies'


def words(e, s, k, notes, seen):
    kind, at = e['kind'], len(e['result']) - 1
    note = notes.get((kind, at)) or notes.get(kind, '')
    first = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return (f"Lay out the letters of {s} so that equal ones are at least {k} places apart.", note or
                "All letters are ready now. The one with the most copies is always on top of the pile.", KEY)
    if kind == 'take':
        x, had = e['letter'], e['had']
        why = f"Of the letters that are ready, {x} has the most copies left: {had}. It goes to place {at}." if had > 1 else f"The top letter is {x}, with 1 copy. It goes to place {at}."
        more = "It needs the most room. Now it has to wait in line, so it can't be chosen again yet." if first else (
            "It's used up now. It goes into the line all the same, to mark the filled place." if had == 1 and 'used' not in seen else "")
        if had == 1:
            seen.add('used')
        return (why, note or more, KEY if note or more else STEP)
    if kind == 'back':
        x = e['letter']
        if e['left']:
            return (f"{x} has waited long enough. It's back in the pile, with {'1 copy' if e['left'] == 1 else copies(e['left'])} left.",
                    note or (f"The next place is {k} away from its last one, so it's allowed." if first else ""), KEY if note or first else STEP)
        return (f"{x} leaves the line. It has no copies left, so it doesn't go back.", note, KEY if note else QUICK * 2)
    if e['ok']:
        return (f"The pile is empty, and all {len(s)} letters are placed: {e['result']}.", note or f"No two equal letters are closer than {k} places.", END)
    return ("The pile is empty, but the word isn't complete. So it's impossible.", note, END)


def build(case, subtitle, notes=None):
    s, k = case
    sc = Scene('#358 Rearrange String k Distance Apart', subtitle, side_width=230)
    colour = {x: f'region{(3, 1, 0, 4)[i]}' for i, x in enumerate(sorted(set(s)))}
    legend = [(ACTIVE, 'just placed'), (REJECT, 'has to wait')]
    seen = set()
    for e in trace(s, k):
        kind, r = e['kind'], e['result']
        looks = {i: colour[r[i]] if i < len(r) else 'muted' for i in range(len(s))}
        if kind == 'take':
            looks[len(r) - 1] = 'active'
        row = ArrayView([r[i] if i < len(r) else '' for i in range(len(s))], looks)
        line = QueueView([(f'{x} ×{c}', 'bad' if c else 'muted') for x, c in e['waiting']], 'Waiting line', empty='(nobody has to wait)')
        pile = [(x, str(c), 'active' if kind == 'back' and x == e['letter'] else colour[x]) for x, c in e['ready']]
        cap, sub, hold = words(e, s, k, notes or {}, seen)
        sc.frame([row, line], cap, sub, hold, legend=legend, counters={'k': k},
                 side=MapView(pile, 'Ready (a heap)', headers=('letter', 'copies left'), empty='(empty)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, k in SAMPLES:                                         # both first attempts pass LeetCode's examples
        for way in (first_allowed, every_kth):
            got = way(s, k)
            assert (got != '') == possible(s, k) and (not got or far_enough(got, k))
    assert possible(*HARD_ORDER) and first_allowed(*HARD_ORDER) == ''
    assert possible(*HARD_STEPS) and every_kth(*HARD_STEPS) == 'abcacdac' and not far_enough('abcacdac', 3)
    return [
        (build(HARD_ORDER, 'Hard example: s = aabbccc, k = 2. One right answer: cabcabc.', NOTES_ORDER),
         "For each place, take the first letter of the alphabet that's allowed. That passes all three of LeetCode's examples. Here, it uses up a and b too "
         "early, gets stuck after a b a b c, and says that there's no solution. But there is one."),
        (build(HARD_STEPS, 'Hard example: s = aaabcccd, k = 3. One right answer: acbacdac.', NOTES_STEPS),
         "There's a well-known trick for k = 2: put the most frequent letter on every second place, and then all the others in any order. With every third place, "
         "it passes LeetCode's examples as well. Here, it gives abcacdac, and two cs are only 2 places apart. All letters have to go in order of their copies."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 3: s = aaadbbcc, k = 2. The numbers show how many copies are left.')
    finish(sc, 358, "Watch the letter a. It has the most copies, so it always goes first, but after each turn it has to stand in the waiting line.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
