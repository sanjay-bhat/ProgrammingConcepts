#!/usr/bin/env python3
"""#1094 Car Pooling: note where the number changes, then drive along the road once and add up.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([[2, 1, 5], [3, 3, 7]], 4)                               # LeetCode example 1
SAMPLES = [(*MAIN, False), ([[2, 1, 5], [3, 3, 7]], 5, True)]

# Hard examples (interactive page only). All first attempts pass LeetCode's two examples.
# Notes are keyed by the kilometer, or by 'start' / 'marked' / 'done', and hold the frame.
# 1) Going through the trips in the order of the list, or adding up all the passengers.
HARD_ORDER = ([[4, 6, 9], [2, 1, 4], [3, 2, 5]], 5)
NOTES_ORDER = {
    'start': "The first trip in the list is the last one on the road. And all three together would be 9 people.",
    'marked': "The marks stand where they belong on the road. The order of the list is gone.",
    2: "That's the fullest moment, and it's exactly 5. The 4 people of trip A aren't here yet.",
    6: "Trip A starts here, when everyone else is out. In the list, it came first.",
    'done': "Go through the list instead of the road, and you'd have trips A and B in the car together. You'd say no.",
}
# 2) Letting people get out one kilometer too late.
HARD_HANDOVER = ([[3, 2, 5], [2, 5, 8], [2, 5, 9], [1, 0, 5]], 4)
NOTES_HANDOVER = {
    'start': "At kilometer 5, two trips end and two begin. Do they ever sit in the car together?",
    5: "Four get out and four get in, so the box says 0. Nobody meets, and the car stays at 4.",
    'done': "Write the minus one box later, and at kilometer 5 you'd count 8 people. You'd say no, and it works.",
}
NAMES = 'ABCDEFG'


def by_counting(trips, capacity):
    """The slow, certain answer: look into the car at each kilometer."""
    return all(sum(p for p, a, b in trips if a <= x < b) <= capacity for x in range(1001))


def all_together(trips, capacity):
    """First attempt 1a: add up all passengers."""
    return sum(p for p, _, _ in trips) <= capacity


def list_order(trips, capacity):
    """First attempt 1b: take the trips as they come, and let people out who have arrived."""
    car = []
    for p, a, b in trips:
        car = [(q, to) for q, to in car if to > a] + [(p, b)]
        if sum(q for q, _ in car) > capacity:
            return False
    return True


def one_too_late(trips, capacity):
    """First attempt 2: people get out one kilometer after their stop."""
    return by_counting([[p, a, b + 1] for p, a, b in trips], capacity)


def trace(trips, capacity):
    events = []
    end = max(b for _, _, b in trips)

    def rec(kind, diff, at=None, t=None, current=0):
        events.append(dict(kind=kind, diff=diff[:end + 1], at=at, t=t, current=current))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def carPooling(self, trips, capacity: int) -> bool:
            diff = [0] * 1001
            rec('start', diff)
            t = 0
            for num, frm, to in trips:
                diff[frm] += num
                rec('in', diff, frm, t)
                diff[to] -= num
                rec('out', diff, to, t)
                t += 1

            current = 0
            rec('marked', diff)
            x = 0
            for delta in diff:
                current += delta
                if x <= end:
                    rec('go', diff, x, current=current)
                if current > capacity:
                    try:                                         # so the step is tied to the return line
                        return False
                    finally:
                        rec('full', diff, x, current=current)
                x += 1
            try:
                return True
            finally:
                rec('done', diff, current=current)

    assert Solution().carPooling(trips, capacity) == by_counting(trips, capacity)
    return events


def people(k):
    return 'one person' if k == 1 else f'{k} people'


def words(e, trips, capacity, notes, seen):
    k, x, cur = e['kind'], e['at'], e['current']
    note = (notes or {}).get(x if k == 'go' else k, '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return (f"The car has {capacity} seats. Is it ever too full?",
                note or "Give each kilometer a box. It'll say how the number of people in the car changes there.", KEY if note else 2.8)
    if k == 'in':
        num = trips[e['t']][0]
        return (f"Trip {NAMES[e['t']]}: {people(num)} {'gets' if num == 1 else 'get'} in at kilometer {x}. Write plus {num} there.",
                "Only the two ends of the trip matter. The kilometers in between stay as they are." if first else '', 2.6 if first else 1.6)
    if k == 'out':
        num = trips[e['t']][0]
        return (f"They get out at kilometer {x}. Write minus {num} there.",
                "From this kilometer on, their seats are free again." if first else '', 2.4 if first else 1.6)
    if k == 'marked':
        return ("All changes are written down. Now drive along the road once, and add them up.",
                note or f"Will there ever be more than {capacity} people in the car?", KEY)
    if k == 'full':
        return (f"{cur} people, but only {capacity} seats. The answer is false.",
                note or "One place where it doesn't work is enough. The rest of the road doesn't matter.", END)
    if k == 'done':
        return ("The last people are out. It was never too full, so the answer is true.",
                note or "The boxes up to 1000 are all 0, so nothing changes there.", END)
    d = e['diff'][x]
    if d == 0 and not note:
        return f"Kilometer {x}: nothing changes. " + ('The car is empty.' if not cur else f"There {'is' if cur == 1 else 'are'} still {people(cur)} in the car."), '', 0.9
    if d == 0:
        return f"Kilometer {x}: plus {sum(p for p, a, b in trips if a == x)}, minus {sum(p for p, a, b in trips if b == x)}. There are still {people(cur)} in the car.", note, KEY
    sign = 'plus' if d > 0 else 'minus'
    now = "Now the car is empty." if cur == 0 else f"Now there {'is' if cur == 1 else 'are'} {people(cur)} in the car."
    hint = f"That's all {capacity} seats, but not more." if cur == capacity else "That's too many!" if cur > capacity else ''
    return f"Kilometer {x}: {sign} {abs(d)}. {now}", note or hint, KEY if note or cur > capacity else STEP


def build(trips, capacity, subtitle, notes=None):
    sc = Scene('#1094 Car Pooling: how full is the car?', subtitle)
    end = max(b for _, _, b in trips)
    seen = set()
    legend = [(ACTIVE, 'looked at now'), (style('good')[1], 'people get in'), (style('gold')[1], 'people get out')]
    for e in trace(trips, capacity):
        k, x = e['kind'], e['at']
        drive = k in ('go', 'full', 'done')
        inside = [t for t, (p, a, b) in enumerate(trips) if k in ('go', 'full') and a <= x < b]
        bars = [(a, b, f'{NAMES[t]}: {p}', 'active' if t == e['t'] else f'region{t + 1}' if t in inside or not drive else 'muted') for t, (p, a, b) in enumerate(trips)]
        seats = [t for t in inside for _ in range(trips[t][0])]
        assert len(seats) == e['current']
        row = [NAMES[t] for t in seats] + [None] * (capacity - len(seats))
        row_st = {i: 'bad' if i >= capacity else f'region{t + 1}' for i, t in enumerate(seats)}
        st = {i: 'good' if v > 0 else 'gold' if v < 0 else 'plain' for i, v in enumerate(e['diff'])}
        if drive and k != 'done':
            st.update({i: 'muted' for i in range(x)})
        if x is not None:
            st[x] = 'bad' if k == 'full' else 'active'
        cap, sub, hold = words(e, trips, capacity, notes, seen)
        sc.frame([IntervalView(bars, 0, end, title='The trips, on the road from west to east', marker=x if k in ('go', 'full') else None),
                  ArrayView([f'+{v}' if v > 0 else v for v in e['diff']], st, title='change', cell=52),
                  ArrayView(row, row_st, title=' seats', indices=False, cell=36)],
                 cap, sub, hold, counters={'in the car': e['current']} if drive or k == 'marked' else None, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for trips, cap, want in SAMPLES:                            # all first attempts pass LeetCode's examples
        assert by_counting(trips, cap) == all_together(trips, cap) == list_order(trips, cap) == one_too_late(trips, cap) == want
    assert by_counting(*HARD_ORDER) and not list_order(*HARD_ORDER) and not all_together(*HARD_ORDER)
    assert by_counting(*HARD_HANDOVER) and not one_too_late(*HARD_HANDOVER)
    return [
        (build(*HARD_ORDER, 'Hard example: trips = [[4,6,9],[2,1,4],[3,2,5]], capacity = 5. The list isn\'t in the order of the road. Answer: true.', NOTES_ORDER),
         "Go through the trips as they come in the list, and let people out who have arrived. That passes both of LeetCode's examples, and so does adding up all "
         "the passengers. Here, both say false. But the first trip in the list only starts when everyone else is out, so the answer is true."),
        (build(*HARD_HANDOVER, 'Hard example: trips = [[3,2,5],[2,5,8],[2,5,9],[1,0,5]], capacity = 4. Everyone changes at kilometer 5. Answer: true.', NOTES_HANDOVER),
         "Do people still sit in the car at the place where they get out? If you write the minus one box further, both of LeetCode's examples come out right anyway. "
         "Here, you'd count 8 people at kilometer 5 and say false. The seats are free before the next people get in, so the answer is true."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'LeetCode example 1: trips = [[2,1,5],[3,3,7]], capacity = 4')
    finish(sc, 1094, "Watch the drive along the road: only the marked kilometers change the number of people, and at kilometer 3 it gets too high.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
