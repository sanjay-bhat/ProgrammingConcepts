#!/usr/bin/env python3
"""#1371 Find the Longest Substring Containing Vowels in Even Counts: five light switches, one per vowel.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 'eleetminicoworoep'                                       # LeetCode example 1
SAMPLES = [(MAIN, 13), ('leetcodeisgreat', 5), ('bcbcbc', 6)]
VOWELS = 'aeiou'

# Hard examples (interactive page only). Notes are keyed by index or by 'start' / 'done', and hold the frame.
# 1) Remembering the odd vowels as a list, in the order they came. This passes all three of LeetCode's examples.
HARD_ORDER = 'automatization'
NOTES_ORDER = {
    'start': "Which vowels are odd? You might keep them in a list, in the order they came. Let's see where that goes wrong.",
    1: "Remember this pattern: a and u are on. The a was first, and the u came second.",
    13: "A list would say 'u, a' now, and it said 'a, u' before. Switches don't care about the order, so we find the pattern again.",
    'done': "Compare lists in the order of the letters, and you'd return 1.",
}
# 2) Giving the vowels the numbers 1 to 5, and not 1, 2, 4, 8, 16.
HARD_BITS = 'beautiful'
NOTES_BITS = {
    'start': "The five switches are worth 1, 2, 4, 8 and 16. Would 1, 2, 3, 4 and 5 do as well?",
    5: "With 1 to 5, a and e together would be worth the same as i: 1 plus 2 is 3. Then a, e and i would cancel each other out.",
    'done': "With the numbers 1 to 5, you'd think that the whole word is fine, and return 9.",
}


def by_counting(s):
    """The slow, certain answer: count the vowels in every substring."""
    return max([j - i for i in range(len(s)) for j in range(i + 1, len(s) + 1)
                if all(s[i:j].count(v) % 2 == 0 for v in VOWELS)], default=0)


def with_state(s, state, step):
    """The notebook's idea with another kind of state."""
    first, best = {state: -1}, 0
    for i, ch in enumerate(s):
        state = step(state, ch)
        best = max(best, i - first.setdefault(state, i))
    return best


def in_order(s):
    """First attempt 1: the odd vowels as a tuple, in the order they came."""
    return with_state(s, (), lambda st, ch: st if ch not in VOWELS else tuple(c for c in st if c != ch) if ch in st else st + (ch,))


def one_to_five(s):
    """First attempt 2: the vowels are worth 1, 2, 3, 4, 5."""
    return with_state(s, 0, lambda st, ch: st ^ (VOWELS.find(ch) + 1))


def trace(s):
    events = []

    def rec(kind, i, state, max_len, first_seen, prev=None, old=0):
        events.append(dict(kind=kind, i=i, state=state, best=max_len, seen=dict(first_seen), prev=prev, old=old))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findTheLongestSubstring(self, s: str) -> int:
            vowel_bit = {'a': 0, 'e': 1, 'i': 2, 'o': 3, 'u': 4}
            first_seen = {0: -1}
            state = 0
            max_len = 0
            rec('start', None, state, max_len, first_seen)
            for i, ch in enumerate(s):
                if ch in vowel_bit:
                    state ^= 1 << vowel_bit[ch]
                if state in first_seen:
                    old = max_len                               # display only
                    max_len = max(max_len, i - first_seen[state])
                    rec('match', i, state, max_len, first_seen, first_seen[state], old)
                else:
                    first_seen[state] = i
                    rec('new', i, state, max_len, first_seen)
            try:                                                # so the step is tied to the return line
                return max_len
            finally:
                rec('done', None, state, max_len, first_seen)

    assert Solution().findTheLongestSubstring(s) == by_counting(s)
    return events


on = lambda state: [v for b, v in enumerate(VOWELS) if state >> b & 1]
listed = lambda state: ' '.join(on(state)) or 'all off'
letters = lambda k: f"{k} letter{'' if k == 1 else 's'}"


def words(e, s, notes, final, told):
    k, i = e['kind'], e['i']
    note = (notes or {}).get(k if i is None else i, '')
    if k == 'start':
        return ("Five switches, one for each vowel. At the start, all of them are off.",
                note or "Every vowel flips its own switch. On means that we've seen this vowel an odd number of times.", KEY)
    if k == 'done':
        return (f"The longest good piece has {letters(e['best'])}.", note or "Between two equal patterns, every switch was flipped an even number of times.", END)
    ch = s[i]
    head = f"Letter {ch}: " + (f"flip its switch {'on' if ch in on(e['state']) else 'off'}." if ch in VOWELS else "no vowel, so no switch changes.")
    if k == 'new':
        first = 'new' not in told
        told.add('new')
        return head + " This pattern is new.", note or ("Write down where we first saw it." if first else ''), KEY if note else 1.8 if first else 1.0
    n, better = i - e['prev'], e['best'] > e['old']
    since = 'at the very start' if e['prev'] < 0 else f"after letter {e['prev']}"
    first = better and 'match' not in told and n > 1
    if first:
        told.add('match')
    return (f"{head} We had this pattern {since}.",
            note or (f"So the {letters(n)} since then have every vowel an even number of times." + (' A new record.' if better and not first else '') if better else
                     f"That's {letters(n)} since then, and we've had {e['best']} already."),
            KEY if note or first or better and e['best'] == final and n > 1 else 1.8 if better else 1.1)


def build(s, subtitle, notes=None):
    sc = Scene('#1371 Vowels in Even Counts', subtitle, side_width=210)
    events, told, best = trace(s), set(), None
    for e in events:
        k, i = e['kind'], e['i']
        if k == 'match' and e['best'] > e['old']:
            best = (e['prev'] + 1, i)
        look = {}
        if k == 'match':
            look.update({c: 'window' for c in range(e['prev'] + 1, i + 1)})
        if k == 'done' and best:
            look.update({c: 'good' for c in range(best[0], best[1] + 1)})
        if i is not None:
            look[i] = 'active'
        cap, sub, hold = words(e, s, notes, events[-1]['best'], told)
        flips = [[1 if v in on(e['state']) else 0 for v in VOWELS]]
        fst = {(0, b): 'gold' if x else 'plain' for b, x in enumerate(flips[0])}
        ring = [((0, VOWELS.index(s[i])), ACTIVE)] if i is not None and s[i] in VOWELS else []
        rows = [(listed(p), 'the start' if x < 0 else f'letter {x}', *(['good'] if k in ('match', 'new') and p == e['state'] else [])) for p, x in e['seen'].items()]
        if len(rows) > 7:                                       # keep the row we talk about in sight
            at = next(j for j, p in enumerate(e['seen']) if p == e['state'])
            rows = rows[max(0, min(at, len(rows) - 7)):][:7]
        sc.frame([ArrayView(list(s), look, cell=None if len(s) > 14 else 38), TableView([['on' if x else 'off' for x in flips[0]]], col_labels=list(VOWELS), styles=fst, rings=ring, title='switches')],
                 cap, sub, hold, side=MapView(rows, 'First seen', ('on', 'after')), counters={'longest': e['best']},
                 legend=[(ACTIVE, 'this letter'), (style('window')[1], 'since the same pattern')])
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                     # attempt 1 passes LeetCode's examples; attempt 2 fails the second one
        assert by_counting(s) == in_order(s) == want
    assert [one_to_five(s) for s, _ in SAMPLES] == [13, 7, 6]
    assert by_counting(HARD_ORDER) == 12 and in_order(HARD_ORDER) == 1
    assert by_counting(HARD_BITS) == 1 and one_to_five(HARD_BITS) == 9
    return [
        (build(HARD_ORDER, 'Hard example: s = "automatization". Answer: 12.', NOTES_ORDER),
         "Keep the odd vowels in a list, and compare the lists. All three of LeetCode's examples pass. But a list has an order: 'a, u' and 'u, a' look different, "
         "although the same vowels are odd. For \"automatization\", you'd return 1, and the answer is 12."),
        (build(HARD_BITS, 'Hard example: s = "beautiful". Answer: 1.', NOTES_BITS),
         "Give the vowels the numbers 1 to 5, and combine them with XOR. Then a and e together look like i, because 1 plus 2 is 3. You'd say that all 9 letters of "
         "\"beautiful\" are fine, although a, e and i are in there only once. No piece with a vowel works here, so the answer is 1."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: s = "eleetminicoworoep"')
    finish(sc, 1371, "Watch what happens when a pattern of switches comes up a second time. Everything between the two moments is a good piece.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
