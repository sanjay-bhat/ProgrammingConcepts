#!/usr/bin/env python3
"""#475 Heaters: houses and heaters on one street, and the two heaters around each house.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from bisect import bisect_left
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLES = [(([1, 2, 3], [2]), 1), (([1, 2, 3, 4], [1, 4]), 1), (([1, 5], [2]), 3)]      # LeetCode's examples
SAMPLE = SAMPLES[1][0]

# Hard examples (interactive page only), each breaking first attempts that pass all three samples.
# Notes are keyed by (house, kind) or by kind, replace the second caption line and hold the frame.
# 1) Heaters in the wrong order, and a stretch of street without any houses.
EMPTY_STRETCH = ([12, 3, 1, 4, 11], [13, 10, 2])
NOTES_EMPTY = {
    'sorted': "They weren't in order. Skip this line and the search ends up in the wrong place for almost every house.",
    (4, 'radius'): "The heaters at 2 and 10 are 8 apart. But nobody lives in the middle, so nobody needs a radius of 4.",
    'done': "Search without sorting and you get 12. Take half of the widest gap between heaters and you get 4.",
}
# 2) Two heaters at the same place.
SAME_PLACE = ([2, 7, 11, 13, 5], [4, 10, 4])
NOTES_SAME = {
    'sorted': "Two heaters stand at the same place. A pointer that only moves on to a closer heater gets stuck here.",
    (7, 'radius'): "It's a tie. Either heater will do, because only the distance counts.",
    (13, 'place'): "The search doesn't care about the double heater. It goes straight to the right place.",
    'done': "Get stuck at the double heater and you measure 13 from 4. That gives 9.",
}


def compare_all(houses, heaters):
    """The definition: the nearest heater for each house, and then the worst of those distances."""
    return max(min(abs(house - heater) for heater in heaters) for house in houses)


def without_sorting(houses, heaters):
    """First attempt: search the heaters as they come."""
    worst = 0
    for house in houses:
        pos = bisect_left(heaters, house)
        worst = max(worst, min([abs(house - h) for h in heaters[max(pos - 1, 0):pos + 1]]))
    return worst


def half_the_gap(houses, heaters):
    """First attempt: half of the widest gap between heaters, and what's left at both ends."""
    t = sorted(heaters)
    return max(t[0] - min(houses), max(houses) - t[-1], 0, *[(b - a) // 2 for a, b in zip(t, t[1:])])


def stuck_pointer(houses, heaters):
    """First attempt: walk along both sorted lists, and move on only if the next heater is closer (< instead of <=)."""
    t, i, worst = sorted(heaters), 0, 0
    for house in sorted(houses):
        while i + 1 < len(t) and abs(t[i + 1] - house) < abs(t[i] - house):
            i += 1
        worst = max(worst, abs(t[i] - house))
    return worst


def trace(houses, heaters):
    events = []
    heaters = list(heaters)

    def rec(kind, **kw):
        events.append(dict(kind=kind, heaters=list(heaters), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findRadius(self, houses: list[int], heaters: list[int]) -> int:
            rec('start', radius=None)
            heaters.sort()
            rec('sorted', radius=None)
            radius = 0

            for house in houses:
                pos = bisect_left(heaters, house)
                rec('place', house=house, pos=pos, radius=radius)

                dist_right = heaters[pos] - house if pos < len(heaters) else float('inf')
                dist_left  = house - heaters[pos - 1] if pos > 0 else float('inf')
                before = radius                                      # display only
                radius = max(radius, min(dist_left, dist_right))
                rec('radius', house=house, pos=pos, radius=radius, before=before, left=dist_left, right=dist_right)

            try:                                                     # so the step is tied to the return line
                return radius
            finally:
                rec('done', radius=radius)

    assert Solution().findRadius(houses, heaters) == compare_all(houses, heaters)
    return events


def words(e, notes):
    k = e['kind']
    house = e.get('house')
    note = (notes or {}).get((house, k)) or (notes or {}).get(k)
    if k == 'start':
        return ("Every heater warms the same distance to both sides. How far does it have to be?",
                "Every house has to be warm. We want the smallest radius that does it.", STEP)
    if k == 'sorted':
        return "Sort the heaters.", note or "Now we can find the place of a house among them with a short search.", KEY if note else STEP
    if k == 'place':
        t, pos = e['heaters'], e['pos']
        if pos == len(t):
            cap, sub = f"House {house} is past the last heater, at {t[-1]}.", "So there's only one heater to measure."
        elif t[pos] == house:
            cap, sub = f"House {house} has a heater right next to it.", "The distance is 0, so it needs nothing."
        elif pos == 0:
            cap, sub = f"House {house} is before the first heater, at {t[0]}.", "So there's only one heater to measure."
        else:
            cap, sub = f"House {house} is between the heaters at {t[pos - 1]} and {t[pos]}.", "One of these two is the nearest. All the others are further away."
        return cap, note or sub, KEY if note or (notes is None and house == 2) else STEP
    if k == 'radius':
        l, r, best = e['left'], e['right'], min(e['left'], e['right'])
        if best == 0:
            cap = f"House {house} is 0 away from its heater."
        elif float('inf') in (l, r):
            cap = f"House {house} is {best} away from its nearest heater."
        else:
            cap = f"It's {l} to the left and {r} to the right. The nearest heater is {best} away."
        sub = f"That's more than {e['before']}, so the radius grows to {best}." if best > e['before'] else f"A radius of {e['radius']} is enough for that, so it stays."
        return cap, note or sub, KEY if note else STEP
    return f"The answer is {e['radius']}.", note or "The house that's worst off decides. No other house is further from its nearest heater.", END


def build(problem, subtitle, notes=None):
    houses, heaters = problem
    end = max(houses + heaters)
    street = range(1, end + 1)
    sc = Scene('#475 Heaters', subtitle, side_width=220)
    legend = [(ACTIVE, 'this house'), (style('gold')[1], 'heaters around it'), (style('good')[1], 'nearest'), (style('window')[1], 'warm')]
    size = 50 if end <= 8 else 37
    need = {}
    for e in trace(houses, heaters):
        k, house, t = e['kind'], e.get('house'), e['heaters']
        around, near = [], []
        if house is not None:
            around = [p for p in (e['pos'] - 1, e['pos']) if 0 <= p < len(t)]
            if k == 'place' and e['pos'] < len(t) and t[e['pos']] == house:
                around = [e['pos']]
            if k == 'radius':
                near = [p for p in around if abs(t[p] - house) == min(e['left'], e['right'])]
                need[house] = min(e['left'], e['right'])
        look = lambda p: 'good' if p in near else 'gold' if p in around else 'plain'
        warm = {x for x in street if k == 'done' and any(abs(x - h) <= e['radius'] for h in t)}
        homes = {x - 1: 'active' if x == house else 'window' if x in warm else 'plain' if x in houses else 'muted' for x in street}
        heat = {x - 1: 'muted' for x in street}
        for x in warm:
            heat[x - 1] = 'window'
        for p, x in enumerate(t):
            heat[x - 1] = max(heat[x - 1], look(p), key=['muted', 'window', 'plain', 'gold', 'good'].index)
        count = {x: t.count(x) for x in t}
        main = [ArrayView([x if x in houses else '' for x in street], styles=homes, title='houses\u00a0', indices=False, cell=size),
                ArrayView([x if x in t else '' for x in street], styles=heat, title='heaters', indices=False, cell=size,
                          subs={x - 1: f'x{c}' for x, c in count.items() if c > 1}),
                ArrayView(t, styles={p: look(p) for p in range(len(t))}, title='sorted\u00a0' if k != 'start' else 'given\u00a0\u00a0', indices=False, cell=size)]
        rows = [(f'house {h}', need.get(h, '?'), 'active' if h == house else None if h in need else 'muted') for h in houses]
        cap, sub, hold = words(e, notes)
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Nearest heater', headers=('house', 'distance')),
                 counters={'radius': e['radius']} if e['radius'] is not None else None, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for problem, want in SAMPLES:                               # all three slips pass all three samples
        assert all(f(*problem) == want for f in (compare_all, without_sorting, half_the_gap, stuck_pointer))
    assert compare_all(*EMPTY_STRETCH) == 2 and without_sorting(*EMPTY_STRETCH) == 12 and half_the_gap(*EMPTY_STRETCH) == 4
    assert compare_all(*SAME_PLACE) == 3 and stuck_pointer(*SAME_PLACE) == 9
    return [
        (build(EMPTY_STRETCH, "Hard example: the heaters aren't in order, and part of the street is empty.", NOTES_EMPTY),
         "The heaters come in the wrong order, and nobody lives in the widest gap between them. Without sorting you get 12, and from the "
         "gaps alone you get 4. The answer is 2."),
        (build(SAME_PLACE, 'Hard example: two heaters stand at the same place.', NOTES_SAME),
         "Two heaters share a place. If you walk along both lists and only move on to a closer heater, you're stuck there and get 9. "
         "The answer is 3."),
    ]


def main():
    args = cli()
    sc = build(SAMPLE, 'Find the smallest radius that keeps every house warm.')
    finish(sc, 475, "Watch house 2: it's between two heaters, and only those two can be the nearest.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
