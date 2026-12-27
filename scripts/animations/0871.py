#!/usr/bin/env python3
"""#871 Minimum Number of Refueling Stops: note every station, and decide when the tank is empty.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import heapq
import os
import sys
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (100, 10, [[10, 60], [20, 30], [30, 30], [60, 40]])       # LeetCode example 3
MAIN_TAB = 'LeetCode example'
SAMPLES = [((1, 1, []), 0), ((100, 1, [[10, 100]]), -1), (MAIN, 2)]
# Notes are keyed by (kind of step, stops so far), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    'start': "We don't know yet if we'll need a station. So we decide only when the tank is empty.",
    ('stop', 1): "We were at that station, so we could have stopped there. We just say so afterwards.",
    ('note', 1): "Three stations, and we haven't decided on any of them. They're only in our notes.",
    ('stop', 2): "Any of the three would have been one stop. The largest one gets us the farthest.",
}

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# 1) Always stopping at the last station within reach.
HARD_LAST = (90, 10, [[10, 60], [40, 30], [60, 40], [70, 10]])
NOTES_LAST = {
    ('note', 1): "The last one we can get to is at mile 70. It has only 10 liters.",
    ('stop', 2): "The 40 liters from mile 60 get us past the target. From the last station, we'd have got to mile 80, and no further.",
    'done': "If you always stop at the last station within reach, you're stranded at mile 80, and you'd return -1.",
}
# 2) Forgetting the stations before the one that was chosen.
HARD_FORGET = (90, 40, [[20, 20], [40, 30], [70, 10], [80, 20]])
NOTES_FORGET = {
    ('stop', 1): "The 20 stays in the notes. Its station is behind us, but we could still have stopped there, too.",
    ('stop', 2): "This one is from mile 20, long before our first choice. It gets us exactly to mile 90.",
    'done': "If you only look at the stations behind your last choice, you'd stop at miles 40, 70 and 80. You'd return 3.",
}


def by_every_selection(target, start_fuel, stations):
    """The slow, certain answer: drive with every selection of stops, the smallest selections first."""
    for size in range(len(stations) + 1):
        for chosen in combinations(stations, size):
            reach = start_fuel
            for position, fuel in chosen:
                if position > reach:
                    break
                reach += fuel
            else:
                if reach >= target:
                    return size
    return -1


def next_choice(target, start_fuel, stations, choose):
    """Both first attempts: of the stations behind the last choice and within reach, take one, and forget those before it."""
    reach, stops, at = start_fuel, 0, -1
    while reach < target:
        can = [i for i in range(at + 1, len(stations)) if stations[i][0] <= reach]
        if not can:
            return -1
        at = choose(can)
        reach += stations[at][1]
        stops += 1
    return stops


def last_in_reach(target, start_fuel, stations):
    """First attempt 1."""
    return next_choice(target, start_fuel, stations, max)


def largest_ahead(target, start_fuel, stations):
    """First attempt 2."""
    return next_choice(target, start_fuel, stations, lambda can: max(can, key=lambda i: stations[i][1]))


def trace(target, start_fuel, stations):
    events = []
    st = dict(reach=start_fuel, stops=0, waiting=(), used=())    # waiting, used: numbers of the stations

    def rec(kind, **kw):
        events.append({**st, 'kind': kind, **kw})

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minRefuelStops(self, target: int, startFuel: int, stations: list[list[int]]) -> int:
            passed = []
            reach = startFuel
            i = stops = 0
            rec('start')

            while reach < target:
                new = ()                                         # display only
                while i < len(stations) and stations[i][0] <= reach:
                    heapq.heappush(passed, -stations[i][1])
                    new += (i,)                                  # display only
                    i += 1
                st['waiting'] += new                             # display only
                rec('note' if new else 'nothing', new=new)
                if not passed:
                    try:                                         # so the last step is tied to the return line
                        return -1
                    finally:
                        rec('stuck')
                best = max(st['waiting'], key=lambda j: stations[j][1])   # display only
                assert stations[best][1] == -passed[0]           # display only
                before = reach                                   # display only
                reach -= heapq.heappop(passed)
                st.update(reach=reach, stops=stops + 1, used=st['used'] + (best,), waiting=tuple(j for j in st['waiting'] if j != best))   # display only
                rec('stop', at=best, before=before)
                stops += 1
            try:                                                 # so the last step is tied to the return line
                return stops
            finally:
                rec('done')

    assert Solution().minRefuelStops(target, start_fuel, stations) == by_every_selection(target, start_fuel, stations)
    return events


def words(e, target, stations, note):
    kind, reach, stops = e['kind'], e['reach'], e['stops']
    if kind == 'start':
        return f"We want to get to mile {target}. With the {reach} liters in the tank, we get to mile {reach}.", note or "We drive on, and decide only when the tank is empty.", KEY
    if kind == 'note':
        fuel = [str(stations[j][1]) for j in e['new']]
        many = f"one station, with {fuel[0]} liters" if len(fuel) == 1 else f"{len(fuel)} stations, with {', '.join(fuel[:-1])} and {fuel[-1]} liters"
        return f"We drive to mile {reach}. On the way there's {many}. We only write that down.".replace("there's 2", "there are 2").replace("there's 3", "there are 3"), note, KEY if note else STEP + .5
    if kind == 'nothing':
        return f"We drive to mile {reach}. There was no new station on the way.", note, STEP + .3
    if kind == 'stuck':
        return "The tank is empty, and there's nothing in our notes. We can't get any further, so the answer is -1.", note, END
    if kind == 'stop':
        position, fuel = stations[e['at']]
        return (f"The tank is empty at mile {e['before']}. The most we've passed is {fuel} liters, at mile {position}. With that, we get to mile {reach}.",
                note, KEY if note else STEP + .8)
    return f"Mile {reach} is {'exactly the target' if reach == target else 'past the target'}. It took {stops} stops.", note or "We never had to guess. We only decided when we knew what we'd passed.", END


def build(case, subtitle, notes=None):
    target, start_fuel, stations = case
    sc = Scene('#871 Refueling Stops: decide afterwards', subtitle, height=640)
    notes = notes or {}
    legend = [(ACTIVE, 'line: the target'), (style('window')[1], 'passed, in our notes'), (style('good')[1], 'a stop')]
    events = trace(*case)
    hi = max(target, max(e['reach'] for e in events))
    for e in events:
        kind = e['kind']
        note = notes.get(kind) or notes.get((kind, e['stops']), '')
        styles = {}
        for j in range(len(stations)):
            s = 'good' if j in e['used'] else 'window' if j in e['waiting'] else 'plain'
            if j in e.get('new', ()) or (kind == 'stop' and j == e['at']):
                s = 'active'
            styles[0, j] = styles[1, j] = s
        table = DPTableView([[str(p) for p, _ in stations], [str(x) for _, x in stations]], row_labels=['mile', 'liters'], styles=styles, max_cell=62, font=19, gap=8)
        road = IntervalView([(0, e['reach'], f"we get to mile {e['reach']}" if e['reach'] > hi / 4 else str(e['reach']), 'good' if e['reach'] >= target else 'window')],
                            lo=0, hi=hi, marker=target, title='How far the fuel gets us')
        waiting = sorted(e['waiting'], key=lambda j: -stations[j][1])
        items = [(str(stations[j][1]), 'active' if j in e.get('new', ()) else 'window') for j in waiting]
        cap, sub, hold = words(e, target, stations, note)
        sc.frame([table, QueueView(items, title='Passed and not used, largest first'), road], cap, sub, hold, legend=legend,
                 counters={'target': target, 'stops': e['stops']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_every_selection(*case) == last_in_reach(*case) == largest_ahead(*case) == want
    assert by_every_selection(*HARD_LAST) == 2 and last_in_reach(*HARD_LAST) == -1
    assert by_every_selection(*HARD_FORGET) == 2 and largest_ahead(*HARD_FORGET) == 3
    return [
        (build(HARD_LAST, 'Hard example: target = 90, startFuel = 10, stations = [[10,60],[40,30],[60,40],[70,10]]. Answer: 2.', NOTES_LAST),
         "Always stop at the last station you can reach. That passes all three of LeetCode's examples. Here, the last one has too little fuel, and you're stranded "
         "at mile 80. You'd return -1. The right answer is 2."),
        (build(HARD_FORGET, 'Hard example: target = 90, startFuel = 40, stations = [[20,20],[40,30],[70,10],[80,20]]. Answer: 2.', NOTES_FORGET),
         "Take the largest station within reach, and go on from there. That passes all three examples, too. Here, you'd need one that lies before your first choice. "
         "You'd return 3. The right answer is 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 3: target = 100, startFuel = 10, stations = [[10,60],[20,30],[30,30],[60,40]]', NOTES_MAIN)
    finish(sc, 871, "Watch the notes: we never decide at a station. Only when the tank is empty do we pick the largest one we've passed.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
