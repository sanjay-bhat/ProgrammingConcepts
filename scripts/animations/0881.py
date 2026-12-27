#!/usr/bin/env python3
"""#881 Boats to Save People: place the heaviest person, and take the lightest along if they fit.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([3, 2, 2, 1], 3)                                         # LeetCode example 2
SAMPLES = [(([1, 2], 3), 1), (MAIN, 3), (([3, 5, 3, 4], 5), 4)]

# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# Notes are keyed by (kind of step, boats so far), or by 'start' / 'sorted' / 'done', and hold the frame.
# 1) Pairing neighbours in the sorted list.
HARD_NEIGHBOURS = ([4, 1, 9, 6, 2, 8], 10)
NOTES_NEIGHBOURS = {
    'sorted': "It's tempting to put the first two together, 1 and 2, and go on like that.",
    ('leave', 1): "Only the 1 could do that. If it shared a boat with the 2, the 9 would have to go alone.",
    ('leave', 2): "And the 8 needs the 2.",
    'done': "Pair the neighbours, and it's 1 with 2, 4 with 6, and then the 8 and the 9 alone. That's 4 boats.",
}
# 2) Filling each boat until the weight is used up.
HARD_SEATS = ([1, 3, 1, 4, 1, 2], 6)
NOTES_SEATS = {
    'start': "Everybody together weighs 12, and that's exactly two full boats. But there are six people, and each boat has two seats.",
    ('leave', 1): "Only 5 of 6, and another 1 would fit by weight. But both seats are taken.",
    ('leave', 2): "The same again. There's weight left, but no seat.",
    'done': "Forget the two seats, and you'd put 4, 1 and 1 into one boat, and 3, 2 and 1 into another. You'd return 2.",
}


def by_every_pairing(people, limit):
    """The slow, certain answer: the first person goes alone, or with any partner who fits."""
    if not people:
        return 0
    one, rest = people[0], people[1:]
    options = [by_every_pairing(rest, limit)]
    options += [by_every_pairing(rest[:i] + rest[i + 1:], limit) for i, two in enumerate(rest) if one + two <= limit]
    return 1 + min(options)


def neighbours(people, limit):
    """First attempt 1: go through the sorted list, and put two neighbours together if they fit."""
    order, i, boats = sorted(people), 0, 0
    while i < len(order):
        i += 2 if i + 1 < len(order) and order[i] + order[i + 1] <= limit else 1
        boats += 1
    return boats


def fill_up(people, limit):
    """First attempt 2: heaviest first, then as many light ones as the weight allows."""
    order, boats = sorted(people), 0
    while order:
        weight = order.pop()
        while order and weight + order[0] <= limit:
            weight += order.pop(0)
        boats += 1
    return boats


def trace(given, limit):
    people = list(given)
    events = []
    st = dict(boats=[], group={}, light=None, heavy=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, people=list(people), boats=[list(b) for b in st['boats']], group=dict(st['group']),
                           light=st['light'], heavy=st['heavy'], **kw))

    rec('start')

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numRescueBoats(self, people: list[int], limit: int) -> int:
            people.sort()
            rec('sorted')

            light = 0
            heavy = len(people) - 1
            boats = 0

            while light <= heavy:
                st.update(light=light, heavy=heavy)              # display only
                crew = [heavy]                                   # display only
                if people[light] + people[heavy] <= limit:
                    rec('look', total=people[light] + people[heavy])
                    if light != heavy:                           # display only
                        crew.append(light)
                    light += 1
                else:
                    rec('look', total=people[light] + people[heavy])

                heavy -= 1
                st['boats'].append([people[i] for i in crew])    # display only
                st['group'].update({i: boats for i in crew})     # display only
                boats += 1
                rec('leave', crew=[people[i] for i in crew])
            st.update(light=None, heavy=None)                    # display only
            try:                                                 # so the last step is tied to the return line
                return boats
            finally:
                rec('done')

    assert Solution().numRescueBoats(people, limit) == by_every_pairing(given, limit)
    return events


def words(e, limit, note, seen):
    kind = e['kind']
    first_time = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return (f"Two seats per boat, and at most {limit} in weight. How few boats are enough for everyone?",
                note or "Each number is the weight of one person.", KEY)
    if kind == 'sorted':
        return ("Line them up by weight. The heaviest person is the hardest to place, so we begin on the right.",
                note or "That person needs a boat in any case. The only question is who can come along.", KEY)
    if kind == 'done':
        n = len(e['boats'])
        return f"Everybody has a seat. {n} boat{'s are' if n != 1 else ' is'} enough.", note, END
    people = e['people']
    if kind == 'look':
        a, b = people[e['heavy']], people[e['light']]
        if e['light'] == e['heavy']:
            return f"Only one person is left, with a weight of {a}.", note, KEY if note else 1.6
        return (f"The heaviest one left weighs {a}, the lightest {b}. Together that's {e['total']}.",
                note or ("Always try the lightest one. If they don't fit, nobody does." if first_time else ''), KEY if note or first_time else 1.8)
    crew = e['crew']
    alone = len(crew) == 1
    key = 'alone' if alone else 'pair'
    fresh = key not in seen
    seen.add(key)
    if alone and e['light'] == e['heavy']:
        return f"The {crew[0]} takes the last boat.", note, KEY if note else STEP
    if alone:
        return (f"That's too heavy, so the {crew[0]} goes alone.", note or ("Nobody else would've fit either, so there was no choice here." if fresh else ''), KEY if note or fresh else 1.6)
    return (f"That's within the limit, so the {crew[0]} and the {crew[1]} share a boat.",
            note or ("Whoever could've gone with the heaviest one also fits with the ones who are left. So nobody loses out." if fresh else ''), KEY if note or fresh else 1.6)


def build(case, subtitle, notes=None):
    given, limit = case
    sc = Scene('#881 Boats to Save People: heaviest with lightest', subtitle, height=520)
    legend = [(ACTIVE, 'heaviest and lightest who are left')]
    seen = set()
    for e in trace(given, limit):
        kind = e['kind']
        note = (notes or {}).get(kind if kind in ('start', 'sorted', 'done') else (kind, len(e['boats'])), '')
        looks = {i: f'region{b}' for i, b in e['group'].items()}
        pointers = {}
        if kind == 'look':
            looks[e['light']] = looks[e['heavy']] = 'active'
            pointers = {'light': e['light'], 'heavy': e['heavy']}
        cap, sub, hold = words(e, limit, note, seen)
        boats = [(' + '.join(map(str, crew)), f'region{k}') for k, crew in enumerate(e['boats'])]
        sc.frame([ArrayView(e['people'], styles=looks, pointers=pointers, indices=False), ChipsView(boats, 'Boats')],
                 cap, sub, hold, counters={'limit': limit, 'boats': len(boats)}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_every_pairing(*case) == neighbours(*case) == fill_up(*case) == want
    assert by_every_pairing(*HARD_NEIGHBOURS) == 3 and neighbours(*HARD_NEIGHBOURS) == 4
    assert by_every_pairing(*HARD_SEATS) == 3 and fill_up(*HARD_SEATS) == 2
    return [
        (build(HARD_NEIGHBOURS, 'Hard example: people = [4,1,9,6,2,8], limit = 10. Light ones are precious. Answer: 3.', NOTES_NEIGHBOURS),
         "Sort the people, and put neighbours together. That passes all of LeetCode's examples. Here, the two lightest would share a boat, and "
         "the two heaviest would each go alone. You'd return 4. The right answer is 3."),
        (build(HARD_SEATS, 'Hard example: people = [1,3,1,4,1,2], limit = 6. Room by weight, but no seat. Answer: 3.', NOTES_SEATS),
         "Fill each boat until the weight is used up. That passes all of LeetCode's examples. Here, three people would fit by weight, but there "
         "are only two seats. You'd return 2. The right answer is 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: people = [3,2,2,1], limit = 3')
    finish(sc, 881, "Watch who gets the second seat. It's always the lightest person, because if they don't fit in with the heaviest, nobody does.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
