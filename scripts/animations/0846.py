#!/usr/bin/env python3
"""#846 Hand of Straights: the smallest card that's left must begin a group.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 2, 3, 6, 2, 3, 4, 7, 8], 3)                          # LeetCode example 1
SAMPLES = [(MAIN, True), (([1, 2, 3, 4, 5], 4), False)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, number), or by the kind alone, and hold the frame.
# 1) Checking that each number is part of some straight, without using the cards up.
HARD_ONCE = ([6, 3, 5, 1, 6, 3, 2, 5, 4], 3)
NOTES_ONCE = {
    'start': "Nine cards, and the numbers go from 1 to 6 without a gap. Every number is part of some straight. Is that enough?",
    ('begin', 5): "The other 5 went into 3, 4, 5. This one is left, and it has to begin a new group.",
    'fail': "A card can only be used once. If you only check which numbers there are, you'd return true.",
}
# 2) Beginning a group with the first card in the hand.
HARD_FIRST = ([4, 2, 7, 3, 5, 5, 6, 4, 3], 3)
NOTES_FIRST = {
    'start': "The first card in the hand is a 4. It's tempting to begin with it, and to take 4, 5, 6.",
    ('begin', 2): "The 2 can only be the first card of a group. So one of the 4s has to go here.",
    ('skip', 4): "No group begins at 4 at all. Both of them went into groups that begin with a smaller card.",
    ('begin', 5): "Now 5, 6 and 7 are left, and they fit.",
    'done': "Begin with 4, 5, 6, and the 7 is left without a 6. You'd return false.",
}


def by_trying(hand, size):
    """The slow, certain answer: take away any straight, and try to divide the rest."""
    if not hand:
        return True
    for start in set(hand):
        rest = list(hand)
        try:
            for card in range(start, start + size):
                rest.remove(card)
        except ValueError:
            continue
        if by_trying(rest, size):
            return True
    return False


def only_numbers(hand, size):
    """First attempt 1: is each number part of some straight? The cards are never used up."""
    have = set(hand)
    fits = [set(range(s, s + size)) for s in have if set(range(s, s + size)) <= have]
    return len(hand) % size == 0 and all(any(card in group for group in fits) for card in have)


def first_in_hand(hand, size):
    """First attempt 2: the next card in the hand begins a group."""
    count = Counter(hand)
    for card in hand:
        if count[card]:
            for need in range(card, card + size):
                if not count[need]:
                    return False
                count[need] -= 1
    return len(hand) % size == 0


def trace(hand, groupSize):
    events = []
    st = dict(count={}, groups=[], card=None, need=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, count=dict(st['count']), groups=[list(g) for g in st['groups']],
                           card=st['card'], need=st['need'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def isNStraightHand(self, hand: list[int], groupSize: int) -> bool:
            if len(hand) % groupSize != 0:
                return False

            count = Counter(hand)
            st['count'] = count                                  # display only
            rec('start')

            for card in sorted(count):
                times = count[card]
                st.update(card=card, need=None)                  # display only
                if times == 0:
                    rec('skip')
                    continue
                for need in range(card, card + groupSize):
                    st['need'] = need                            # display only
                    if count[need] < times:
                        try:                                     # so the last step is tied to the return line
                            return False
                        finally:
                            rec('fail', times=times)
                    count[need] -= times
                    if need == card:                             # display only
                        st['groups'] += [[] for _ in range(times)]
                    for group in st['groups'][-times:]:          # display only
                        group.append(need)
                    rec('begin' if need == card else 'take', times=times)
            try:                                                 # so the last step is tied to the return line
                return True
            finally:
                rec('done')

    assert Solution().isNStraightHand(hand, groupSize) == by_trying(hand, groupSize)
    return events


def words(e, size, note, seen):
    kind, card, need = e['kind'], e['card'], e['need']
    if kind == 'start':
        return "Count the cards. Then go through the numbers from small to large.", note or "The row below shows how many of each number are left.", KEY
    if kind == 'done':
        return "Every card is in a group. The answer is true.", note, END
    if kind == 'fail':
        return f"The group that began with {card} needs a {need}, and there's none left. The answer is false.", note, END
    if kind == 'skip':
        return f"There's no {card} left. They're all in earlier groups, so go on.", note, KEY if note else STEP
    if kind == 'begin':
        return (f"{card} is the smallest card that's left. No smaller one can come before it, so it begins a group.",
                note or ("It has no choice. That's why we never have to guess." if 'begin' not in seen else ''),
                KEY if note or 'begin' not in seen else STEP + .3)
    last = need == card + size - 1
    return f"The group needs {'an' if need == 8 else 'a'} {need}. There is one, so take it." + (" The group is full." if last else ''), note, KEY if note else STEP


def build(case, subtitle, notes=None):
    hand, size = case
    events = trace(hand, size)
    sc = Scene('#846 Hand of Straights: the smallest card has no choice', subtitle, height=570)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'taken now'), (style('good')[1], 'full group'), (style('window')[1], 'group in progress'), (style('bad')[1], 'missing')]
    low = min(hand)
    high = max(max(hand), max(e['need'] or 0 for e in events))
    scale = list(range(low, high + 1))
    for e in events:
        kind, card, need, count = e['kind'], e['card'], e['need'], e['count']
        note = notes.get(kind) or notes.get((kind, card), '') if kind != 'take' else ''
        cells = {i: 'plain' if count.get(v, 0) else 'muted' for i, v in enumerate(scale)}
        if kind == 'fail':
            cells[need - low] = 'bad'
        elif kind in ('begin', 'take'):
            cells[need - low] = 'active'
        chips = []
        for g in e['groups']:
            text = ' '.join(map(str, g))
            chips.append((text, 'good') if len(g) == size else (text + ' _' * (size - len(g)), 'bad' if kind == 'fail' else 'window'))
        cap, sub, hold = words(e, size, note, seen)
        seen.add(kind)
        marks = {'card': card - low} if card is not None and kind != 'done' else {}
        sc.frame([ArrayView(scale, cells, title='card', indices=False),
                  ArrayView([count.get(v, 0) for v in scale], cells, pointers=marks, title='left', indices=False),
                  ChipsView(chips, title=f'Groups of {size}', empty='none yet')],
                 cap, sub, hold, legend=legend, counters={'cards left': sum(count.values())})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_trying(*case) == only_numbers(*case) == first_in_hand(*case) == want
    assert not by_trying(*HARD_ONCE) and only_numbers(*HARD_ONCE)
    assert by_trying(*HARD_FIRST) and not first_in_hand(*HARD_FIRST)
    return [
        (build(HARD_ONCE, f'Hard example: hand = {HARD_ONCE[0]}, groups of 3. Answer: false.', NOTES_ONCE),
         "Check that the number of cards fits, and that each number is part of some straight. That passes both of LeetCode's examples. "
         "Here, there's a 7 missing, because each card can only be used once. You'd return true. The right answer is false."),
        (build(HARD_FIRST, f'Hard example: hand = {HARD_FIRST[0]}, groups of 3. Answer: true.', NOTES_FIRST),
         "Begin a group with the first card that's still in the hand. That also passes both of LeetCode's examples, because the first one has its 1 in front. "
         "Here, you'd take 4, 5, 6, get stuck, and return false. The right answer is true."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'LeetCode example 1: hand = {MAIN[0]}, groupSize = {MAIN[1]}')
    finish(sc, 846, "Watch the smallest number that still has cards left. It always begins the next group.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
