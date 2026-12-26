#!/usr/bin/env python3
"""#787 Cheapest Flights Within K Stops: every round allows one more flight.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import heapq
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

FAR = float('inf')
MAIN = (4, [[0, 1, 100], [1, 2, 100], [2, 0, 100], [1, 3, 600], [2, 3, 200]], 0, 3, 1)       # LeetCode example 1
SMALL = [[0, 1, 100], [1, 2, 100], [0, 2, 500]]
SAMPLES = [(MAIN, 700), ((3, SMALL, 0, 2, 1), 200), ((3, SMALL, 0, 2, 0), 500)]
SPOT_MAIN = {0: (0.1, 0.5), 1: (0.5, 0.0), 2: (0.5, 1.0), 3: (0.9, 0.5)}
# Notes are keyed by (round, flight), or by a word, and hold the frame.
NOTES_MAIN = {
    (1, (1, 2)): "City 1 got its price a moment ago, in this very round. Using it now would put two flights into one round.",
    (2, (2, 3)): "City 2 got its price a moment ago. If we used it, we'd get 400, but that trip has three flights.",
}

# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# 1) Dijkstra that closes a city after its cheapest visit.
HARD_CLOSED = (5, [[0, 1, 1], [1, 2, 1], [2, 3, 1], [3, 4, 1], [0, 2, 5], [0, 4, 100]], 0, 4, 2)
SPOT_CLOSED = {0: (0.05, 0.95), 1: (0.25, 0.0), 2: (0.5, 0.4), 3: (0.75, 0.0), 4: (0.95, 0.95)}
NOTES_CLOSED = {
    'start': "All the cheap flights together would be four. But two stops only allow three.",
    (1, (0, 2)): "That's a high price for city 2. But it only takes one flight, and that will matter.",
    (2, (1, 2)): "Now city 2 costs 2. But the trip for 5 isn't forgotten: the copy for this round still has it.",
    (2, (2, 3)): "This price comes from the trip for 5. The cheaper one to city 2 isn't ready before the next round.",
    (3, (2, 3)): "City 3 gets cheaper once more. But there's no fourth flight, so that doesn't help us.",
    (3, (3, 4)): "The copy still has the 6 for city 3. That's the trip through the expensive flight, and it gets there in time.",
    'done': "Close city 2 once you've found the price 2, and the 5 is thrown away. Then only the direct flight for 100 is left.",
}
# 2) Starting each round with an empty list: exactly k stops, and not at most k.
HARD_EXACT = (4, [[0, 1, 100], [1, 3, 100], [1, 2, 100], [2, 3, 300], [0, 3, 900]], 0, 3, 2)
SPOT_EXACT = {0: (0.05, 0.9), 1: (0.35, 0.1), 2: (0.7, 0.1), 3: (0.95, 0.9)}
NOTES_EXACT = {
    'start': "Two stops are allowed. That doesn't mean that we have to make two.",
    (2, (1, 3)): "That's a trip with one stop, and there's still one round to go.",
    (3, 'round'): "The new round begins with the old prices, not with an empty list. So the 200 is still there.",
    (3, (2, 3)): "With exactly two stops, you'd pay 500. The shorter trip is better, and it was never thrown away.",
    'done': "Begin each round with an empty list, and only trips with exactly two stops are left. You'd return 500.",
}


def by_every_route(n, flights, src, dst, k):
    """The slow, certain answer: follow every route with at most k + 1 flights."""
    best = 0 if src == dst else FAR
    if k >= 0:
        for start, end, price in flights:
            if start == src:
                rest = by_every_route(n, flights, end, dst, k - 1)
                if rest >= 0:
                    best = min(best, price + rest)
    return best if best < FAR else -1


def closes_cities(n, flights, src, dst, k):
    """First attempt 1: Dijkstra. A city is closed after its first, cheapest visit."""
    heap, closed = [(0, src, 0)], set()
    while heap:
        price, city, used = heapq.heappop(heap)
        if city == dst:
            return price
        if city in closed or used > k:
            continue
        closed.add(city)
        for start, end, ticket in flights:
            if start == city:
                heapq.heappush(heap, (price + ticket, end, used + 1))
    return -1


def exactly_k(n, flights, src, dst, k):
    """First attempt 2: the right rounds, but each one begins with an empty list."""
    prices = [FAR] * n
    prices[src] = 0
    for _ in range(k + 1):
        fresh = [FAR] * n
        for start, end, price in flights:
            fresh[end] = min(fresh[end], prices[start] + price)
        prices = fresh
    return prices[dst] if prices[dst] < FAR else -1


def trace(n, flights, src, dst, k):
    events = []
    st = dict(now=[], before=None, round=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, now=list(st['now']), before=st['before'] and list(st['before']), round=st['round'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findCheapestPrice(self, n: int, flights: list[list[int]], src: int, dst: int, k: int) -> int:
            no_way = float('inf')
            cheapest = [no_way] * n
            cheapest[src] = 0
            st['now'] = cheapest                                 # display only
            rec('start')

            for _ in range(k + 1):
                st['round'] += 1                                 # display only
                before = cheapest[:]
                st['before'] = before                            # display only
                rec('round')
                for start, end, price in flights:
                    if before[start] + price < cheapest[end]:
                        old = cheapest[end]                      # display only
                        cheapest[end] = before[start] + price
                        rec('better', flight=(start, end), price=price, old=old)
                    else:                                        # display only
                        rec('skip' if before[start] == no_way else 'worse', flight=(start, end), price=price)
            st['before'] = None                                  # display only
            try:                                                 # so the last step is tied to the return line
                return cheapest[dst] if cheapest[dst] < no_way else -1
            finally:
                rec('done', answer=cheapest[dst])

    assert Solution().findCheapestPrice(n, flights, src, dst, k) == by_every_route(n, flights, src, dst, k)
    return events


NUMBER = ['no', 'one', 'two', 'three', 'four']


def words(e, case, note, seen):
    n, flights, src, dst, k = case
    kind, i = e['kind'], e['round']
    if kind == 'start':
        sub = f"{NUMBER[k].capitalize()} stop{'s' if k > 1 else ''} on the way: that's {NUMBER[k + 1]} flights at most, so there will be {NUMBER[k + 1]} rounds."
        return f"We start in city {src}, and that costs nothing. There's no way yet to the others.", note or sub, KEY
    if kind == 'round':
        return (f"Round {i} of {k + 1}: trips with at most {NUMBER[i]} flight{'s' if i > 1 else ''}. First, copy the prices.",
                note or ("Every flight in this round starts from a price in the copy." if i == 1 else ''), KEY if note or i == 1 else STEP)
    if kind == 'done':
        return (f"That was the last round. The cheapest trip to city {dst} costs {e['answer']}.",
                note or "The trip for 400 would've needed a third round, and a third flight.", END)
    a, b = e['flight']
    if kind == 'skip':
        return (f"The flight from {a} to {b}. Before this round, there was no way to city {a}. So we can't take it yet.", note, KEY if note else 0.9)
    base, total = e['before'][a], e['before'][a] + e['price']
    how = f"The flight from {a} to {b} costs {e['price']}." if not base else f"The flight from {a} to {b}: {base} plus {e['price']} is {total}."
    if kind == 'better':
        rest = f"Now there's a way to city {b}." if e['old'] == FAR else f"That's cheaper than {e['old']}."
        return f"{how} {rest}", note, KEY if note else STEP
    have = e['now'][b]
    rest = f"We have that price already." if have == total else f"But city {b} only costs {have} already."
    if b == src:
        rest = "But we don't need to fly back to the start."
    return f"{how} {rest}", note, KEY if note else 0.9


def build(case, spots, subtitle, notes=None):
    n, flights, src, dst, k = case
    sc = Scene('#787 Cheapest Flights Within K Stops: one more flight per round', subtitle, height=670)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'this flight'), (style('good')[1], 'new best price')]
    show = lambda row: ['–' if v == FAR else v for v in row]
    for e in trace(*case):
        kind = e['kind']
        note = notes.get(kind) or notes.get((e['round'], e.get('flight', kind)), '')
        nodes = {c: 'window' for c, v in enumerate(e['now']) if v < FAR}
        lines, cells, rings = {}, {}, []
        rows, names = [show(e['now'])], ['now']
        if e['before']:
            rows, names = [show(e['before']), show(e['now'])], ['before', 'now']
            cells = {(0, c): 'muted' for c in range(n) if e['before'][c] == FAR}
        last = len(rows) - 1
        cells.update({(last, c): 'muted' for c in range(n) if e['now'][c] == FAR})
        if 'flight' in e:
            a, b = e['flight']
            lines[(a, b)] = 'active'
            cells[(0, a)] = 'active'
            rings = [(a, ACTIVE)]
            if kind == 'better':
                cells[(1, b)] = nodes[b] = 'good'
        if kind == 'round':
            cells.update({(0, c): 'window' for c in range(n) if e['before'][c] < FAR})
        if kind == 'done':
            cells[(0, dst)] = nodes[dst] = 'good'
        cap, sub, hold = words(e, case, note, seen)
        seen.add(kind)
        sc.frame([GraphView(spots, [(a, b, str(p)) for a, b, p in flights], directed=True, styles=nodes, edge_styles=lines, rings=rings, height=230),
                  TableView(rows, row_labels=names, col_labels=[f'city {c}' for c in range(n)], styles=cells)],
                 cap, sub, hold, legend=legend, counters={'round': f"{e['round']} of {k + 1}"})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_every_route(*case) == closes_cities(*case) == exactly_k(*case) == want
    assert by_every_route(*HARD_CLOSED) == 7 and closes_cities(*HARD_CLOSED) == 100
    assert by_every_route(*HARD_EXACT) == 200 and exactly_k(*HARD_EXACT) == 500
    return [
        (build(HARD_CLOSED, SPOT_CLOSED, 'Hard example: flights = [[0,1,1],[1,2,1],[2,3,1],[3,4,1],[0,2,5],[0,4,100]], from 0 to 4, k = 2. Answer: 7.', NOTES_CLOSED),
         "Use Dijkstra, and close each city after its cheapest visit. That passes all of LeetCode's examples. Here, the cheapest way to city 2 uses "
         "too many flights. The better one is thrown away, and you'd return 100. The right answer is 7."),
        (build(HARD_EXACT, SPOT_EXACT, 'Hard example: flights = [[0,1,100],[1,3,100],[1,2,100],[2,3,300],[0,3,900]], from 0 to 3, k = 2. Answer: 200.', NOTES_EXACT),
         "Begin each round with an empty list in place of a copy. That also passes all of LeetCode's examples. But then you only find trips with exactly "
         "two stops, and you'd return 500. At most two stops are allowed, and one is enough. The right answer is 200."),
    ]


def main():
    args = cli()
    sc = build(MAIN, SPOT_MAIN, 'LeetCode example 1: flights = [[0,1,100],[1,2,100],[2,0,100],[1,3,600],[2,3,200]], from 0 to 3, k = 1', NOTES_MAIN)
    finish(sc, 787, "Watch the flight from 2 to 3 in the second round. City 2 has a price by then, but it's too new to be used, and that's what keeps the wrong answer out.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
