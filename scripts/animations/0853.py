#!/usr/bin/env python3
"""#853 Car Fleet: from the front to the back, is this car later than the fleet ahead?

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from fractions import Fraction
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (12, [10, 8, 0, 5, 3], [2, 4, 1, 1, 3])                   # LeetCode example 1
SAMPLES = [(MAIN, 3), ((10, [3], [3]), 1), ((100, [0, 2, 4], [4, 2, 1]), 1)]

# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# Notes are keyed by (kind of step, start of the car), or by the kind alone, and hold the frame.
# 1) Comparing with the car right in front instead of the fleet.
HARD_NEXT = (20, [16, 14, 11, 8, 5, 0], [1, 3, 3, 2, 5, 4])
NOTES_NEXT = {
    'start': "The slowest car is in front. Several cars will get stuck behind it.",
    ('join', 11): "The car right in front would need only 2. But it's stuck in the fleet, so its own time doesn't count any more.",
    ('join', 0): "The car right in front needs only 3, but it's stuck as well. What counts is the fleet, and that needs 6.",
    'done': "Compare each car with the one right in front, and you'd count 4 fleets.",
}
# 2) Dividing whole numbers and dropping the rest.
HARD_WHOLE = (20, [15, 10, 9, 6, 4], [2, 4, 4, 5, 6])
NOTES_WHOLE = {
    'start': "All these cars need between 2 and 3. If you cut off the rest, they all need 2.",
    ('join', 10): "The products say it exactly: 10 x 2 = 20, and 5 x 4 = 20. That isn't later.",
    ('new', 9): "Without the fractions, both would be 2, and this car would join by mistake.",
    ('new', 6): "Only 0.05 later, but later is later. As products: 14 x 4 = 56, and 11 x 5 = 55.",
    'done': "Divide whole numbers and drop the rest, and you'd count 1 fleet.",
}


def by_driving(target, position, speed):
    """The slow, certain answer: always join the next two neighbours that meet, until nobody meets any more."""
    cars = sorted(zip(position, speed), reverse=True)
    while True:
        first = None
        for i in range(len(cars) - 1):
            (ahead, slow), (behind, fast) = cars[i], cars[i + 1]
            if fast > slow:
                time = Fraction(ahead - behind, fast - slow)
                if ahead + slow * time <= target and (first is None or time < first[0]):
                    first = (time, i + 1)
        if first is None:
            return len(cars)
        cars.pop(first[1])                                       # it drives like the car ahead from now on


def next_car(target, position, speed):
    """First attempt 1: compare with the car right in front."""
    times = [Fraction(target - p, s) for p, s in sorted(zip(position, speed), reverse=True)]
    return 1 + sum(b > a for a, b in zip(times, times[1:]))


def whole_numbers(target, position, speed):
    """First attempt 2: the right loop, but the division drops the rest."""
    fleets, last = 0, -1
    for p, s in sorted(zip(position, speed), reverse=True):
        if (target - p) // s > last:
            fleets, last = fleets + 1, (target - p) // s
    return fleets


def trace(target, position, speed):
    events = []
    st = dict(cars=[], i=-1, fleets=0, last=Fraction(0), role=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, i=st['i'], fleets=st['fleets'], last=st['last'], role=list(st['role']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def carFleet(self, target: int, position: list[int], speed: list[int]) -> int:
            cars = sorted(zip(position, speed), reverse=True)
            st['cars'] = cars                                    # display only
            rec('start')

            fleets = 0
            fleet_distance, fleet_speed = 0, 1
            for start, pace in cars:
                distance = target - start
                before = st['last']                              # display only
                st['i'] += 1                                     # display only
                if distance * fleet_speed > fleet_distance * pace:
                    fleets += 1
                    fleet_distance, fleet_speed = distance, pace
                    st.update(fleets=fleets, last=Fraction(distance, pace))  # display only
                    st['role'].append('new')                     # display only
                    rec('new', before=before)
                else:                                            # display only
                    st['role'].append('join')
                    rec('join', before=before)
            try:                                                 # so the last step is tied to the return line
                return fleets
            finally:
                rec('done')

    assert Solution().carFleet(target, position, speed) == by_driving(target, position, speed)
    return st['cars'], events


def show(time):
    """2, 2.5 or about 2.67"""
    text = f'{float(time):.2f}'.rstrip('0').rstrip('.')
    return text if Fraction(text) == time else f'about {text}'


def words(e, cars, target, note, seen):
    kind = e['kind']
    if kind == 'start':
        return "The car closest to the target comes first. When would each car arrive on an empty road?", note or "Each bar is as long as the car's time: distance / speed.", KEY
    if kind == 'done':
        n = e['fleets']
        return f"All the cars are done. {n} fleet{'s arrive' if n != 1 else ' arrives'} at the target.", note, END
    start, pace = cars[e['i']]
    time = Fraction(target - start, pace)
    if kind == 'new':
        if e['fleets'] == 1:
            return f"The front car needs {show(time)}. Nobody is ahead of it, so it's the first fleet.", note or "The line marks its time.", KEY
        return (f"The car at {start} needs {show(time)}. That's later than {show(e['before'])}, so it never catches up. A new fleet.",
                note or ("From now on, its time is the one that counts." if 'later' not in seen else ''), KEY if note or 'later' not in seen else STEP + .3)
    if time == e['before']:
        return (f"The car at {start} needs {show(time)}, too. It catches up exactly at the target, so it joins.",
                note, KEY)
    return (f"The car at {start} needs only {show(time)}, but the fleet ahead needs {show(e['before'])}. It gets stuck and joins.",
            note or ("So it doesn't change anything for the cars behind it." if 'stuck' not in seen else ''), KEY if note or 'stuck' not in seen else STEP + .3)


def build(case, subtitle, notes=None):
    target, position, speed = case
    cars, events = trace(target, position, speed)
    sc = Scene('#853 Car Fleet: later than the fleet ahead?', subtitle, height=350 + 34 * len(cars))
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'this car'), (style('good')[1], 'first car of a fleet'), (style('window')[1], 'joined'), (MUTED, 'not yet looked at')]
    times = [Fraction(target - p, s) for p, s in cars]
    for e in events:
        kind, i = e['kind'], e['i']
        note = notes.get(kind) or (notes.get((kind, cars[i][0]), '') if kind in ('new', 'join') else '')
        bars = []                                                # an equals sign only where the time is exact
        for k, ((p, s), time) in enumerate(zip(cars, times)):
            st = 'plain' if k >= len(e['role']) else 'good' if e['role'][k] == 'new' else 'window'
            if k == i and kind != 'done':
                st = 'active'
            bars.append((0, float(time), f'at {p}: {target - p}/{s} {"= " + show(time) if show(time)[0] != "a" else "≈ " + show(time)[6:]}', st))
        cap, sub, hold = words(e, cars, target, note, seen)
        if kind == 'join' and times[i] < e['before']:
            seen.add('stuck')
        if kind == 'new' and e['fleets'] > 1:
            seen.add('later')
        sc.frame(IntervalView(bars, lo=0, hi=int(max(times)) + (max(times) % 1 > 0), title='Arrival times, front car on top',
                              marker=float(e['last']) if e['fleets'] else None),
                 cap, sub, hold, legend=legend, counters={'fleets': e['fleets']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_driving(*case) == next_car(*case) == whole_numbers(*case) == want
    assert by_driving(*HARD_NEXT) == 2 and next_car(*HARD_NEXT) == 4
    assert by_driving(*HARD_WHOLE) == 3 and whole_numbers(*HARD_WHOLE) == 1
    return [
        (build(HARD_NEXT, 'Hard example: target = 20, six cars, the slowest one in front. Answer: 2.', NOTES_NEXT),
         "Compare each car with the one right in front of it. That passes all of LeetCode's examples. Here, some of those cars are stuck themselves, "
         "so their own times don't count any more. You'd return 4. The right answer is 2."),
        (build(HARD_WHOLE, 'Hard example: target = 20, five cars with almost the same time. Answer: 3.', NOTES_WHOLE),
         "Divide the distance by the speed as whole numbers, so the rest is cut off. That also passes all of LeetCode's examples. "
         "Here, every car would need 2, and you'd return 1. The right answer is 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'LeetCode example 1: target = {MAIN[0]}, position = {MAIN[1]}, speed = {MAIN[2]}')
    finish(sc, 853, "Watch the line. It marks when the last fleet arrives, and only a car whose bar goes past it starts a new fleet.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
