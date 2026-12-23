#!/usr/bin/env python3
"""#134 Gas Station: one lap, and every failed trip rules out all the stations on it.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The lap in the last frame is driven
separately, as a check on the answer.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

GAS, COST = [1, 2, 3, 4, 5], [3, 4, 5, 1, 2]          # LeetCode example 1: answer 3
SAMPLES = [((GAS, COST), 3), (([2, 3, 4], [3, 4, 3]), -1)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# 1) Starting at the station with the biggest gain picks 4, which runs dry leaving station 0. Answer 1.
HARD_BIGGEST = ([1, 5, 6, 2, 7, 1], [5, 4, 3, 4, 2, 4])
# 2) Starting at the first station that covers its own road picks 0, which fails at station 1. Answer 4.
HARD_FIRST = ([3, 1, 5, 2, 7, 3], [2, 4, 3, 6, 2, 4])

# Notes replace the second caption line and hold the frame as a key moment. Keys: (kind, station).
NOTES_BIGGEST = {
    ('drive', 3): "This station loses gas, but the trip saved up enough on the way here to get through it.",
    ('drive', 4): "The biggest gain of all is here. It looks like the place to start, but the current trip is doing fine, so nothing changes.",
    'done': "Starting at station 4, the biggest gain, you'd have 2 left at station 0 and need 4 more than it gives you.",
}
NOTES_FIRST = {
    ('drive', 0): "Station 0 covers its own road. That's only one road, and it says nothing about the next one.",
    ('reset', 3): "Station 3 wasn't where this trip began, but we reached it with 2 in the tank and still failed. Starting there with nothing is worse.",
    'done': "Station 0 was the first one able to reach its neighbour, and that trip died one stop later.",
}


class Solution:
    """The notebook's solution, to cross-check the traced run."""
    def canCompleteCircuit(self, gas: list[int], cost: list[int]) -> int:
        total_gas = total_cost = tank = start = 0
        for i in range(len(gas)):
            total_gas += gas[i]
            total_cost += cost[i]
            tank += gas[i] - cost[i]
            if tank < 0:
                start = i + 1
                tank = 0
        return start if total_gas >= total_cost else -1


def lap(gas, cost, start):
    """Drive the whole circle from start; the tank after each road (stops when it runs out)."""
    tank, seen = 0, []
    for step in range(len(gas)):
        at = (start + step) % len(gas)
        tank += gas[at] - cost[at]
        seen.append(tank)
        if tank < 0:
            break
    return seen


def biggest_gain(gas, cost):
    """First attempt: if there's enough gas overall, start at the biggest gain."""
    gains = [g - c for g, c in zip(gas, cost)]
    return gains.index(max(gains)) if sum(gains) >= 0 else -1


def first_that_can(gas, cost):
    """First attempt: if there's enough gas overall, start at the first station that covers its own road."""
    gains = [g - c for g, c in zip(gas, cost)]
    return next(i for i, v in enumerate(gains) if v >= 0) if sum(gains) >= 0 else -1


def trace(gas, cost):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, tank=tank, start=start, total_gas=total_gas, total_cost=total_cost, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    total_gas = total_cost = tank = start = 0
    rec('start')
    for i in range(len(gas)):
        total_gas += gas[i]
        total_cost += cost[i]
        before = tank                                          # display only
        tank += gas[i] - cost[i]
        rec('drive', i=i, before=before)
        if tank < 0:
            began = start                                      # display only
            start = i + 1
            tank = 0
            rec('reset', i=i, began=began)
    rec('totals')
    ans = start if total_gas >= total_cost else -1
    rec('done', ans=ans)
    works = [s for s in range(len(gas)) if min(lap(gas, cost, s)) >= 0]
    assert ans == Solution().canCompleteCircuit(gas, cost) and works == ([ans] if ans >= 0 else [])
    return events


def words(e, gas, cost, notes):
    k, n = e['kind'], len(gas)
    if k == 'start':
        return ("Orange tags are gas to pick up, and the number on each road is what it costs. Start at station 0 with an empty tank.",
                "The gain at each station is what you pick up minus what the next road uses.", STEP)
    if k == 'drive':
        i, left = e['i'], e['tank']
        cap = f"Station {i}: pick up {gas[i]}, then pay {cost[i]} for the road. "
        cap += f"{e['before']} + {gas[i]} - {cost[i]} leaves {left}." if left >= 0 else f"That's {-left} short, so the trip fails here."
        note = notes.get((k, i))
        if note:
            return cap, note, KEY
        if not notes and i == n - 1:
            return cap, "The list ends here, but the circle doesn't: the drive from 0 back to 3 is still ahead, and it loses 6 in all.", KEY
        return cap, '', STEP
    if k == 'reset':
        i, began = e['i'], e['began']
        out = f"Station {i} is ruled out" if began == i else f"Stations {began} to {i} are all ruled out" if i - began > 1 else f"Stations {began} and {i} are both ruled out"
        cap = f"{out}. Move the start to station {e['start']}, with an empty tank."
        note = notes.get((k, i))
        if note:
            return cap, note, KEY
        if not notes and i == 0:
            return cap, "The trip restarts at the next station. We never go back to one that has failed.", STEP
        return cap, '', STEP
    if k == 'totals':
        return (f"The loop is over and the start is {e['start']}. Is there enough gas for the whole circle? "
                f"{e['total_gas']} gas, {e['total_cost']} cost.",
                "Every trip before this one ended short. If the totals still balance, this trip saved enough to cover them.", KEY)
    seen = lap(gas, cost, e['ans'])
    return (f"Yes, so the answer is station {e['ans']}. Drive it to check: the tank reads {', '.join(map(str, seen))}.",
            notes.get('done', "It never drops below zero, and arriving home with an empty tank is allowed."), END)


def build(case, subtitle, notes=None):
    notes = notes or {}
    gas, cost = case
    n = len(gas)
    sc = Scene('#134 Gas Station: rule out whole trips at once', subtitle, side_width=250)
    legend = [(ACTIVE, 'here now'), (style('window')[1], 'this trip'), (style('bad')[1], 'ran out'), (style('muted')[1], 'ruled out'),
              (style('good')[1], 'full lap')]
    turn = math.pi / n if n % 2 == 0 else 0           # keeps every road clear of the tag under a station
    spot = {i: (0.5 + 0.36 * math.sin(2 * math.pi * i / n + turn), 0.5 - 0.5 * math.cos(2 * math.pi * i / n + turn))
            for i in range(n)}
    roads = [(i, (i + 1) % n, f'-{cost[i]}') for i in range(n)]
    gains = [g - c for g, c in zip(gas, cost)]
    for e in trace(gas, cost):
        k = e['kind']
        i = e.get('i', n - 1)
        begin = e['began'] if k == 'reset' else e['start']
        nodes = {s: 'muted' for s in range(begin)}
        estyles, rings = {}, []
        if k == 'start':
            nodes[0], rings = 'active', [(0, ACTIVE)]
        elif k == 'drive':
            short = e['tank'] < 0
            nodes.update({s: 'window' for s in range(begin, i)})
            nodes[i] = 'bad' if short else 'active'
            estyles = {(s, (s + 1) % n): 'window' for s in range(begin, i)}
            estyles[(i, (i + 1) % n)] = 'bad' if short else 'active'
            rings = [(i, REJECT if short else ACTIVE)]
        elif k == 'reset':
            nodes.update({s: 'bad' for s in range(begin, i + 1)})
            if e['start'] < n:
                nodes[e['start']], rings = 'active', [(e['start'], ACTIVE)]
        elif k == 'totals':
            nodes.update({s: 'window' for s in range(begin, n)})
            estyles = {(s, (s + 1) % n): 'window' for s in range(begin, n)}
        else:
            nodes = {s: 'good' for s in range(n)}
            estyles = {(a, b): 'good' for a, b, _ in roads}
            rings = [(e['ans'], style('good')[1])]
        ring = GraphView(spot, roads, directed=True, styles=nodes, edge_styles=estyles, rings=rings,
                         labels={s: f'+{gas[s]}' for s in range(n)}, height=290)
        row = ArrayView([f'{v:+d}' for v in gains], styles=nodes, title='gain', cell=46)
        rows = []
        if k == 'drive':
            rows = [('tank before', e['before'], None), ('pick up', f'+{gas[i]}', None), ('road', f'-{cost[i]}', None),
                    ('tank now', e['tank'], 'bad' if e['tank'] < 0 else 'active')]
        elif k == 'reset':
            rows = [('new start', e['start'], 'active'), ('tank now', 0, None)]
        elif k == 'done':
            seen, at = lap(gas, cost, e['ans']), e['ans']
            rows = [(f'after {(at + t) % n}', v, 'good') for t, v in enumerate(seen)]
        if k != 'done':
            rows += [('total gas', e['total_gas'], 'window' if k == 'totals' else None),
                     ('total cost', e['total_cost'], 'window' if k == 'totals' else None)]
        cap, sub, hold = words(e, gas, cost, notes)
        sc.frame([ring, row], cap, sub, hold,
                 side=MapView(rows, 'The lap from the answer' if k == 'done' else 'Gas so far', headers=('what', 'amount')),
                 counters={'start': e['start']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for (g, c), want in SAMPLES:                      # both shortcuts pass both samples
        assert Solution().canCompleteCircuit(g, c) == biggest_gain(g, c) == first_that_can(g, c) == want
    assert Solution().canCompleteCircuit(*HARD_BIGGEST) == 1 and biggest_gain(*HARD_BIGGEST) == 4
    assert Solution().canCompleteCircuit(*HARD_FIRST) == 4 and first_that_can(*HARD_FIRST) == 0
    assert min(lap(*HARD_BIGGEST, 4)) < 0 and min(lap(*HARD_FIRST, 0)) < 0
    return [
        (build(HARD_BIGGEST, 'Hard example: the biggest gain is at station 4, and it is the wrong start. Answer 1.', NOTES_BIGGEST),
         "Starting at the station with the biggest gain passes both LeetCode samples. Here that's station 4, and the trip runs "
         "dry on the way out of station 0. The answer is station 1."),
        (build(HARD_FIRST, 'Hard example: station 0 can reach its neighbour, and still fails. Answer 4.', NOTES_FIRST),
         "Starting at the first station that covers its own road also passes both samples. Here that's station 0, and it fails "
         "one stop later. The answer is station 4, after two failed trips that rule out two stations each."),
    ]


def main():
    args = cli()
    sc = build((GAS, COST), 'gas = [1, 2, 3, 4, 5], cost = [3, 4, 5, 1, 2]')
    finish(sc, 134, "The key moment is the last station: the loop stops with 6 in the tank, and the three roads it never drove "
                    "lose exactly 6. That's what comparing the totals checks.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
