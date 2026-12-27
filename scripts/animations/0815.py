#!/usr/bin/env python3
"""#815 Bus Routes: one ride reaches every stop of a line, and one round is one ride.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import defaultdict, deque
from itertools import permutations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([[1, 2, 7], [3, 6, 7]], 1, 6)                            # LeetCode example 1
SAMPLES = [(MAIN, 2), (([[7, 12], [4, 5, 15], [6], [15, 19], [9, 12, 13]], 15, 12), -1)]
SPOT_MAIN = {1: (0.05, 0.1), 2: (0.05, 0.9), 'b0': (0.27, 0.5), 7: (0.5, 0.5), 'b1': (0.73, 0.5), 3: (0.95, 0.1), 6: (0.95, 0.9)}

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, bus, stop or round), or by the kind alone, and hold the frame.
# 1) Following one trip to its end.
HARD_LONG = ([[1, 2], [2, 3], [3, 4, 9], [1, 7], [7, 9]], 1, 9)
SPOT_LONG = {1: (0.02, 0.5), 'b0': (0.17, 0.08), 2: (0.34, 0.08), 'b1': (0.5, 0.08), 3: (0.66, 0.08), 'b2': (0.82, 0.08), 4: (0.98, 0.08),
             'b3': (0.25, 0.95), 7: (0.5, 0.95), 'b4': (0.75, 0.95), 9: (0.98, 0.6)}
NOTES_LONG = {
    'start': "Two ways lead to stop 9. The one along the top comes first in the list.",
    ('board', 3): "We could follow bus 0 further now. But then we'd be using up a second ride before the first round is finished.",
    ('round', 2): "Both ways have moved on by one ride. Neither of them is ahead.",
    ('done', 4): "Follow the first trip to its end, and you'd ride along the top and return 3.",
}
# 2) One more for every bus, and not for every round.
HARD_HUB = ([[5, 1], [5, 2, 1], [5, 3, 4], [2, 3], [4, 8, 9]], 5, 9)
SPOT_HUB = {5: (0.02, 0.5), 'b0': (0.2, 0.05), 'b1': (0.22, 0.42), 'b2': (0.2, 0.95), 1: (0.45, 0.05), 2: (0.48, 0.42), 3: (0.48, 0.7), 4: (0.5, 1.0),
            'b3': (0.68, 0.56), 'b4': (0.76, 1.0), 8: (0.98, 0.68), 9: (0.98, 1.0)}
NOTES_HUB = {
    'start': "Three buses stop at 5. You'll only get on one of them, but we don't know yet which one is right.",
    ('board', 1): "This is still round 1. It's another choice for the first ride, not a second ride.",
    ('board', 2): "The third bus of the same round. The number of rides stays at 1.",
    ('board', 3): "Both of its stops are known already, so this ride brings nothing new.",
    ('done', 4): "Five buses have been tried by now. Add 1 for each of them, and you'd return 5. But the trip only needs two: bus 2 and bus 4.",
}


def by_orders(routes, source, target):
    """The slow, certain answer: try all orders of one bus, two buses, and so on."""
    if source == target:
        return 0
    for k in range(1, len(routes) + 1):
        for order in permutations(routes, k):
            here = {source}
            for line in order:
                here = set(line) if here & set(line) else set()
            if target in here:
                return k
    return -1


def one_trip(routes, source, target):
    """First attempt 1: follow a trip as far as it goes, and return as soon as you arrive."""
    taken = set()

    def go(stop, rides):
        if stop == target:
            return rides
        for bus, route in enumerate(routes):
            if stop in route and bus not in taken:
                taken.add(bus)
                for other in route:
                    found = go(other, rides + 1)
                    if found >= 0:
                        return found
        return -1

    return go(source, 0)


def every_bus(routes, source, target):
    """First attempt 2: the search in rounds, but with one more ride for each bus."""
    queue, taken, rides = deque([source]), set(), 0
    while queue:
        stop = queue.popleft()
        for bus, route in enumerate(routes):
            if stop in route and bus not in taken:
                taken.add(bus)
                rides += 1
                if target in route:
                    return rides
                queue.extend(route)
    return -1


def trace(routes, source, target):
    events, cost = [], {source: 0}                               # cost: rides to each stop, for the drawing
    st = dict(queue=deque(), rides=0, taken=[], left=0, stop=None, bus=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, queue=list(st['queue']), rides=st['rides'], taken=list(st['taken']), left=st['left'],
                           stop=st['stop'], bus=st['bus'], cost=dict(cost), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numBusesToDestination(self, routes: list[list[int]], source: int, target: int) -> int:
            if source == target:
                return 0

            buses_at = defaultdict(list)
            for bus, route in enumerate(routes):
                for stop in route:
                    buses_at[stop].append(bus)

            queue = deque([source])
            seen = {source}
            taken = [False] * len(routes)
            rides = 0
            st.update(queue=queue, taken=taken)                  # display only
            rec('start')

            while queue:
                rides += 1
                st.update(rides=rides, left=len(queue), stop=None, bus=None)   # display only
                rec('round')
                for _ in range(len(queue)):
                    stop = queue.popleft()
                    st.update(stop=stop, bus=None, left=st['left'] - 1)        # display only
                    if all(taken[b] for b in buses_at[stop]):    # display only
                        rec('nothing', buses=list(buses_at[stop]))
                    for bus in buses_at[stop]:
                        if taken[bus]:
                            continue
                        taken[bus] = True
                        st['bus'] = bus                          # display only
                        rec('board')
                        for nxt in routes[bus]:
                            if nxt == target:
                                cost[nxt] = rides                # display only
                                try:                             # so the last step is tied to the return line
                                    return rides
                                finally:
                                    rec('done', new=nxt, answer=rides)
                            if nxt not in seen:
                                seen.add(nxt)
                                queue.append(nxt)
                                cost[nxt] = rides                # display only
                                rec('reach', new=nxt)
            st.update(stop=None, bus=None)                       # display only
            try:                                                 # so the last step is tied to the return line
                return -1
            finally:
                rec('empty')

    assert Solution().numBusesToDestination(routes, source, target) == by_orders(routes, source, target)
    return events


def words(e, routes, source, target, note, seen):
    kind, first = e['kind'], e['kind'] not in seen
    if kind == 'start':
        return (f"We're at stop {source}, and we want to get to stop {target}. So far, we've taken no bus.",
                note or "The gold circles are the buses. Get on at one stop, and you can get off at every stop it's connected to.", KEY)
    if kind == 'round':
        k = e['left']
        return (f"Ride number {e['rides']}. {'One stop is' if k == 1 else f'{k} stops are'} waiting: {', '.join(map(str, e['queue'][:k]))}.",
                note or ("The number goes up once for the whole round, however many buses we try in it." if first else ''), KEY if note or first else STEP)
    if kind == 'nothing':
        bs = e['buses']
        return (f"Stop {e['stop']}: {'bus ' + str(bs[0]) + ' stops here' if len(bs) == 1 else 'buses ' + ' and '.join(map(str, bs)) + ' stop here'}, but we've ridden {'it' if len(bs) == 1 else 'them'} already.",
                note or ("Without that mark, we'd read the whole line again, once for each of its stops." if first else ''), KEY if first else STEP)
    if kind == 'board':
        return f"Stop {e['stop']}: get on bus {e['bus']}, and mark it as taken.", note or ("One ride is enough for any of its stops." if first else ''), KEY if note else STEP
    if kind == 'reach':
        return (f"Bus {e['bus']} goes to stop {e['new']}. That's {e['rides']} ride{'s' if e['rides'] > 1 else ''} from the start, and the stop joins the queue.", note, STEP if first else 0.9)
    if kind == 'done':
        return (f"Bus {e['bus']} goes to stop {e['new']}, and that's the target. The answer is {e['answer']}.",
                note or "It couldn't be cheaper, or we would have met it in an earlier round.", END)
    return "The queue is empty, and the target never came up. The answer is -1.", note, END


def build(case, spots, subtitle, notes=None, height=250):
    routes, source, target = case
    sc = Scene('#815 Bus Routes: one round is one ride', subtitle, height=300 + height, side_width=210)
    notes, seen = notes or {}, set()
    f = lambda v: v if isinstance(v, str) else f's{v}'
    links = [(f(stop), f'b{bus}') for bus, route in enumerate(routes) for stop in route]
    legend = [(style('gold')[1], 'bus'), (ACTIVE, 'happening now'), (CURSOR, 'target')]
    for e in trace(*case):
        kind = e['kind']
        note = notes.get(kind) or notes.get((kind, e['bus'] if e['bus'] is not None else e['rides']), '')
        styles = {f(x): f"region{e['cost'][x]}" if x in e['cost'] else 'plain' for r in routes for x in r}
        styles.update({f'b{b}': 'gold' for b in range(len(routes))})
        hot = {}
        for b, used in enumerate(e['taken']):
            if used:
                hot.update({(f(x), f'b{b}'): 'gold' for x in routes[b] if x in e['cost']})
        rings = [(f(target), CURSOR)]
        if e['stop'] is not None:
            rings.append((f(e['stop']), ACTIVE))
        if e['bus'] is not None:
            rings.append((f"b{e['bus']}", ACTIVE))
            hot[f(e['stop']), f"b{e['bus']}"] = 'active'
        if 'new' in e:
            rings.append((f(e['new']), ACTIVE))
            hot[f(e['new']), f"b{e['bus']}"] = 'active'
        if kind == 'round':
            rings += [(f(x), ACTIVE) for x in e['queue']]
        labels = {f(x): f"{c} ride{'' if c == 1 else 's'}" for x, c in e['cost'].items()}
        text = {f(v): v.replace('b', 'bus ') if isinstance(v, str) else v for v in spots}
        items = [(f'stop {x}', 'active' if i < e['left'] else f"region{e['cost'][x]}") for i, x in enumerate(e['queue'])]
        cap, sub, hold = words(e, routes, source, target, note, seen)
        seen.add(kind)
        sc.frame(GraphView({f(v): p for v, p in spots.items()}, links, styles=styles, edge_styles=hot, rings=rings, labels=labels, text=text, height=height),
                 cap, sub, hold, legend=legend, counters={'rides': e['rides']}, side=StackView(items[::-1], 'Queue', note='front on top', empty='(empty)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_orders(*case) == one_trip(*case) == every_bus(*case) == want
    assert by_orders(*HARD_LONG) == 2 and one_trip(*HARD_LONG) == 3
    assert by_orders(*HARD_HUB) == 2 and every_bus(*HARD_HUB) == 5
    return [
        (build(HARD_LONG, SPOT_LONG, 'Hard example: routes = [[1,2],[2,3],[3,4,9],[1,7],[7,9]], from 1 to 9. Answer: 2.', NOTES_LONG),
         "Follow one trip to its end, and return as soon as you arrive. That passes both of LeetCode's examples, because there's never more than one way to go. "
         "Here, the first trip you'd find takes 3 buses. The other one takes 2, and that's the answer."),
        (build(HARD_HUB, SPOT_HUB, 'Hard example: routes = [[5,1],[5,2,1],[5,3,4],[2,3],[4,8,9]], from 5 to 9. Answer: 2.', NOTES_HUB, 330),
         "Search in rounds, but add 1 each time you get on a bus. That passes both of LeetCode's examples, too. Here, three buses leave from the first stop, "
         "and you'd count all of them and return 5. They're three choices for the same ride, so the answer is 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, SPOT_MAIN, 'LeetCode example 1: routes = [[1,2,7],[3,6,7]], from stop 1 to stop 6')
    finish(sc, 815, "Watch what one ride does: it reaches every stop of the line at once. The number of rides only goes up when a new round begins.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
