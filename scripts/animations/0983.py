#!/usr/bin/env python3
"""#983 Minimum Cost For Tickets: walk through the calendar, and ask which pass ends today.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The passes at the end are read back from the recorded costs.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 4, 6, 7, 8, 20], [2, 7, 15])                         # LeetCode example 1
SAMPLES = [(MAIN, 11), (([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 30, 31], [2, 7, 15]), 17)]
LENGTHS = (1, 7, 30)
NAMES = ('1 day', '7 days', '30 days')

# Notes are keyed by the day, or by the kind of step, and hold the frame.
NOTES_MAIN = {
    4: "A single pass is still cheaper. The two of them so far cost 4 together.",
    7: "A week that ends today starts on day 1. So nothing has to be paid before it, and four single passes are replaced by one.",
    8: "Seven days back is right above in the calendar: day 1. Both ways cost the same.",
    'done': "We never had to guess on which day a pass should start.",
}
# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# 1) On each uncovered day, buying the pass with the lowest price per travel day.
HARD_DEAL = ([1, 4, 5, 6, 7, 8, 9, 10], [2, 7, 15])
NOTES_DEAL = {
    7: "The week from day 1 to day 7 looks like a good deal: five travel days for 7.",
    8: "Look at the 9 for the week. That one starts on day 2, and leaves only day 1 for a single pass.",
    10: "The week from day 4 to day 10 covers seven travel days, and only day 1 needs its own pass.",
    'done': "Buy the best deal on day 1, and you'd pay 7 for the first week and 6 for the three days after it. That's 13.",
}
# 2) Treating a single remaining travel day as a 1-day pass.
HARD_CHEAP_WEEK = ([1, 5, 6, 9, 16], [5, 3, 20])
NOTES_CHEAP_WEEK = {
    1: "A week costs less than a single day here. So it's worth buying even for one trip.",
    9: "The week from day 3 to day 9 is enough here. Only day 1 needs another one.",
    16: "Only one trip is left, but the week is still the cheaper pass.",
    'done': "Give the last trip a 1-day pass without looking at the prices, and you'd pay 11.",
}


def by_all_passes(days, costs):
    """The slow, certain answer: on the first uncovered day, try all three passes."""
    if not days:
        return 0
    return min(p + by_all_passes([d for d in days if d >= days[0] + k], costs) for k, p in zip(LENGTHS, costs))


def best_deal(days, costs):
    """First attempt 1: on the first uncovered day, buy the pass with the lowest price per travel day."""
    paid = 0
    while days:
        price, k = min((p / sum(d < days[0] + k for d in days), k) for k, p in zip(LENGTHS, costs))
        paid += costs[LENGTHS.index(k)]
        days = [d for d in days if d >= days[0] + k]
    return paid


def single_day_at_the_end(days, costs):
    """First attempt 2: try all passes, but if only one travel day is left, take the 1-day pass."""
    if not days:
        return 0
    if len(days) == 1:
        return costs[0]
    return min(p + single_day_at_the_end([d for d in days if d >= days[0] + k], costs) for k, p in zip(LENGTHS, costs))


def trace(days, costs):
    events = []
    st = dict(cost=[], upto=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, cost=st['cost'][:st['upto'] + 1], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def mincostTickets(self, days: list[int], costs: list[int]) -> int:
            last = days[-1]
            travel = [False] * (last + 1)
            for day in days:
                travel[day] = True

            cost = [0] * (last + 1)
            st['cost'] = cost                                    # display only
            rec('start', day=0)
            for day in range(1, last + 1):
                st['upto'] = day                                 # display only
                if not travel[day]:
                    cost[day] = cost[day - 1]
                    rec('rest', day=day)
                    continue
                one = cost[day - 1] + costs[0]
                week = cost[max(0, day - 7)] + costs[1]
                month = cost[max(0, day - 30)] + costs[2]
                cost[day] = min(one, week, month)
                rec('trip', day=day, ways=(one, week, month))
            try:                                                 # so the last step is tied to the return line
                return cost[last]
            finally:
                rec('done', day=last)

    assert Solution().mincostTickets(list(days), list(costs)) == by_all_passes(days, costs)
    return events


def bought(days, costs, cost):
    """[(first day, last day, which pass)] of one cheapest choice, read back from the costs."""
    out, d = [], len(cost) - 1
    while d > 0:
        if d not in days:
            d -= 1
            continue
        k = next(k for k in range(3) if cost[max(0, d - LENGTHS[k])] + costs[k] == cost[d])
        out.append((max(1, d - LENGTHS[k] + 1), d, k))
        d -= LENGTHS[k]
    return out[::-1]


def words(e, days, costs, note):
    k, d = e['kind'], e['day']
    if k == 'start':
        return ("Blue days are travel days. Before day 1, we've paid nothing.", note or "Each box will hold the least we can pay up to that day.", KEY)
    if k == 'rest':
        return f"Day {d}: no travel, so the cost stays at {e['cost'][d]}.", note, KEY if note else 0.5
    if k == 'trip':
        a, b, c = e['ways']
        best = min(e['ways'])
        won = [n for n, w in zip(('the 1-day pass', 'the week', 'the month'), e['ways']) if w == best]
        tail = f"{won[0][0].upper() + won[0][1:]} is cheapest." if len(won) == 1 else f"{won[0][0].upper() + won[0][1:]} and {won[1]} cost the same."
        return f"Day {d}: we'd have paid {a} with a 1-day pass, {b} with a week, {c} with a month. {tail}", note, KEY if note else STEP
    parts = [f"{('a 1-day pass', 'a week', 'a month')[p]} {'for' if a == b else 'up to'} day {b}" for a, b, p in bought(days, costs, e['cost'])]
    return f"The least we can pay is {e['cost'][-1]}: {', '.join(parts[:-1])} and {parts[-1]}.", note, END


def build(case, subtitle, notes):
    days, costs = case
    last, green, grey = days[-1], style('good')[1], '#a3abb8'
    rows_n = last // 7 + 1
    at = lambda d: (d // 7, d % 7)
    sc = Scene('#983 Minimum Cost For Tickets: which pass ends today?', subtitle, side_width=275, height=600)
    for e in trace(days, costs):
        k, d, cost = e['kind'], e['day'], e['cost']
        note = notes.get(k) or notes.get(d if k in ('trip', 'rest') else None, '')
        grid = [[None] * 7 for _ in range(rows_n)]
        for x, v in enumerate(cost):
            grid[x // 7][x % 7] = v
        st = {(r, c): 'window' if 7 * r + c in days else 'muted' for r in range(rows_n) for c in range(7)}
        st[(0, 0)] = 'plain'
        links, title = [], 'Prices'
        legend = [(ACTIVE, 'today'), (style('window')[1], 'travel day'), (style('gold')[1], 'looked back at'), (green, 'cheapest way')]
        rows = [(n, p) for n, p in zip(NAMES, costs)]
        cells = {i: 'muted' if x < d or k == 'done' else 'window' for i, x in enumerate(days)}
        if k == 'rest':
            st[at(d)] = 'active'
        elif k == 'trip':
            cells[days.index(d)] = 'active'
            best = min(e['ways'])
            rows = [(NAMES[i], f"{e['ways'][i] - costs[i]} + {costs[i]} = {e['ways'][i]}", 'good' if e['ways'][i] == best else None) for i in range(3)]
            title = f'A pass ends on day {d}'
            for i in (2, 1, 0):
                src = max(0, d - LENGTHS[i])
                good = e['ways'][i] == best
                if st[at(src)] != 'good':
                    st[at(src)] = 'good' if good else 'gold'
                if src % 7 + 1 == d % 7 and src // 7 == d // 7 or src + 7 == d:      # only between neighbours, so no arrow crosses a number
                    links.append(dict(src=at(src), dst=at(d), color=green if good else grey))
            st[at(d)] = 'active'
        elif k == 'done':
            buys = bought(days, costs, cost)
            colours = ['region1', 'region0', 'region2', 'region3', 'region4']
            for j, (a, b, p) in enumerate(buys):
                st.update({at(x): colours[j % 5] for x in range(a, b + 1)})
                cells.update({i: colours[j % 5] for i, x in enumerate(days) if a <= x <= b})
            for x in range(1, last + 1):
                if not any(a <= x <= b for a, b, _ in buys):
                    st[at(x)] = 'muted'
            rows = [(f'day {a}' if a == b else f'day {a} to {b}', costs[p], colours[j % 5]) for j, (a, b, p) in enumerate(buys)] + [('together', cost[-1], 'good')]
            title, legend = 'What we buy', [(INK, 'one colour for each pass')]
        cap, sub, hold = words(e, days, costs, note)
        calendar = DPTableView(grid, row_labels=[f'day {7 * r}' for r in range(rows_n)], col_labels=[f'+{c}' for c in range(7)], styles=st, links=links, max_cell=54, gap=18)
        sc.frame([ArrayView(days, cells, title='days', indices=False, cell=44), calendar], cap, sub, hold, legend=legend, side=MapView(rows, title, headers=('pass', 'cost')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_all_passes(*case) == best_deal(*case) == single_day_at_the_end(*case) == want
    assert by_all_passes(*HARD_DEAL) == 9 and best_deal(*HARD_DEAL) == 13
    assert by_all_passes(*HARD_CHEAP_WEEK) == 9 and single_day_at_the_end(*HARD_CHEAP_WEEK) == 11
    return [
        (build(HARD_DEAL, 'Hard example: days = [1,4,5,6,7,8,9,10], costs = [2,7,15]. The week shouldn\'t start on day 1. Answer: 9.', NOTES_DEAL),
         "On each uncovered day, buy the pass with the lowest price per travel day. That passes both of LeetCode's examples. Here, it starts the week "
         "three days too early, and you'd pay 13. The right answer is 9."),
        (build(HARD_CHEAP_WEEK, 'Hard example: days = [1,5,6,9,16], costs = [5,3,20]. A week costs less than a day. Answer: 9.', NOTES_CHEAP_WEEK),
         "If only one trip is left, take a 1-day pass. That sounds obvious, and it passes both of LeetCode's examples. Here, a week is cheaper than a single day, "
         "and you'd pay 11. The right answer is 9."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: days = [1,4,6,7,8,20]. Passes for 1, 7 and 30 days cost 2, 7 and 15.', NOTES_MAIN)
    finish(sc, 983, "Watch day 7: a week that ends there replaces all the single passes before it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
