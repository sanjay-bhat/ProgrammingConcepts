#!/usr/bin/env python3
"""#309 Best Time to Buy and Sell Stock with Cooldown: one running total for each situation.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The best plan shown at the end is read
back from the recorded totals.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

PRICES = [1, 2, 3, 0, 2]                                  # LeetCode example 1: 3
SAMPLES = [(PRICES, 3), ([1], 0)]
FREE, HOLD, SOLD = 1, 2, 3                                # rows of the table

# Notes are keyed by (situation, day), replace the second caption line and hold the frame.
MAIN_NOTES = {
    ('free', 2): "Yesterday's sale has had its rest day. That 1 may be spent from tomorrow on.",
    ('holding', 3): "Yesterday's sale made 2, but that money is still resting. Only the 1 in the free row can buy today.",
    'done': "Nobody ever checked for the cooldown. There's simply no arrow from sold to holding.",
}
# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# 1) Adding up every rise, then giving up the cheapest day at each clash.
HARD1 = [2, 7, 1, 6, 1, 8]
NOTES1 = {
    ('sold', 3): "This share was bought on day 2, while the first sale's 5 was still resting. So that 5 isn't in this total.",
    ('holding', 4): "The 5 from the first trade has been waiting in the free row since day 2. The middle trade is skipped, and nothing had to be undone.",
    ('sold', 5): "The first rise and the last one, 5 plus 7.",
    'done': "Adding up all three rises and repairing each clash on its own ends at 7. Dropping the middle trade fixes both at once.",
}
# 2) Returning only the last day's sold total.
HARD2 = [1, 4, 2, 7, 5, 3]
NOTES2 = {
    ('holding', 2): "Buying at 2 looks tempting, but the 3 from yesterday's sale is resting. It's better to have held on since day 0.",
    ('sold', 3): "Bought at 1, sold at 7, straight through the dip. This is the best sale there is.",
    ('free', 4): "The 6 moves into the free row, and it stays there whatever the price does next.",
    ('sold', 5): "The last day's sale is worth only 2. Returning this number would forget the 6.",
    'done': "Returning only the sold total answers 2. The best sale was two days before the end.",
}


def plain_solution(prices):
    """The notebook's solution, to cross-check the traced run."""
    holding = -prices[0]
    sold = 0
    free = 0
    for price in prices[1:]:
        sold_before = sold
        sold = holding + price
        holding = max(holding, free - price)
        free = max(free, sold_before)
    return max(sold, free)


def repaired_rises(p):
    """First attempt 1: collect every rise. Where a sale is right next to the following buy, give up the
    cheapest of three things: the last day of the first rise, the first day of the second, or the dip between them."""
    rises, i = [], 0
    while i < len(p) - 1:
        j = i
        while j < len(p) - 1 and p[j + 1] > p[j]:
            j += 1
        if j > i:
            rises.append((i, j))
        i = max(j, i + 1)
    total = sum(p[j] - p[i] for i, j in rises)
    for (_, b), (c, _) in zip(rises, rises[1:]):
        if c == b + 1:
            total -= min(p[b] - p[b - 1], p[c + 1] - p[c], p[b] - p[c])
    return total


def last_sold_only(prices):
    """First attempt 2: the same three totals, but returning only `sold`."""
    holding, sold, free = -prices[0], 0, 0
    for price in prices[1:]:
        sold, holding, free = holding + price, max(holding, free - price), max(free, sold)
    return sold


def trace(prices):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxProfit(self, prices: list[int]) -> int:
            holding = -prices[0]
            sold = 0
            free = 0
            day, old = 0, None                                # display only
            rec('start', day=0, now=(free, holding, sold), old=None)
            for price in prices[1:]:
                day += 1                                      # display only
                old = (free, holding, sold)                   # display only
                sold_before = sold
                sold = holding + price
                rec('sold', day=day, now=(None, None, sold), old=old)
                holding = max(holding, free - price)
                rec('holding', day=day, now=(None, holding, sold), old=old)
                free = max(free, sold_before)
                rec('free', day=day, now=(free, holding, sold), old=old)
            rec('done', day=day, now=(free, holding, sold), old=old)
            return max(sold, free)

    assert Solution().maxProfit(prices) == plain_solution(prices)
    return events


def best_plan(prices, totals):
    """[(day, row)] of one best plan, walking back through the recorded totals."""
    d = len(prices) - 1
    row = SOLD if totals[d][2] > totals[d][0] else FREE
    out = [(d, row)]
    while d:
        free, holding, _ = totals[d]
        pf, ph, _ = totals[d - 1]
        row = HOLD if row == SOLD else (HOLD if holding == ph else FREE) if row == HOLD else (FREE if free == pf else SOLD)
        d -= 1
        out.append((d, row))
    return out[::-1]


def deals(prices, plan):
    """'buy at 1, sell at 2, ...' for the closing caption."""
    out, own = [], False
    for d, row in plan:
        if row == HOLD and not own:
            out.append(f'buy at {prices[d]}')
        if row == SOLD and own:
            out.append(f'sell at {prices[d]}')
        own = row == HOLD
    return ', '.join(out)


def money(v):
    return f'minus {-v}' if v < 0 else str(v)


def words(e, prices, notes):
    k, d = e['kind'], e['day']
    p = prices[d]
    note = notes.get(k if k == 'done' else (k, d), '')
    if k == 'start':
        return (f"Day 0: buy the share and we're at {money(-p)}. Do nothing and we're at 0.",
                "Three rows, because what we may do tomorrow depends on which one we're in tonight.", STEP)
    free, holding, sold = e['old']
    if k == 'sold':
        cap = f"Day {d}, sold: we held a share at {money(holding)}. Selling it for {p} makes {money(holding + p)}."
    elif k == 'holding':
        buy = free - p
        cap = f"Day {d}, holding: keep the share at {money(holding)}, or buy with free money, {money(free)} minus {p}. "
        cap += "Buy." if buy > holding else "Both are the same." if buy == holding else "Keep."
    else:
        cap = f"Day {d}, free: stay free with {money(free)}, or finish resting after yesterday's sale with {money(sold)}. "
        cap += (f"Take the {sold}." if sold > free else "Both are the same." if sold == free else "Stay free.")
    return cap, note, KEY if note else 1.1


def build(prices, subtitle, notes):
    n = len(prices)
    evs = trace(prices)
    totals = {e['day']: e['now'] for e in evs if e['kind'] in ('start', 'free')}
    sc = Scene('#309 Stock with Cooldown: holding, sold or free?', subtitle, side_width=280)
    legend = [(ACTIVE, 'total being worked out'), (style('good')[1], 'where the money comes from, or the best plan')]
    for e in evs:
        k, d = e['kind'], e['day']
        grid = [list(prices), [None] * n, [None] * n, [None] * n]
        for x, t in totals.items():
            if x < d:
                for r in range(3):
                    grid[r + 1][x] = t[r]
        for r in range(3):
            grid[r + 1][d] = e['now'][r]
        st = {(r, c): 'plain' if v is not None and r else 'muted' for r, row in enumerate(grid) for c, v in enumerate(row)}
        st[(0, d)] = 'active'
        links, rows = [], []
        grey, green = '#a3abb8', style('good')[1]
        p = prices[d]
        if k == 'start':
            rows = [('hold a share', -p), ('do nothing', 0)]
        elif k == 'done':
            plan = best_plan(prices, totals)
            st[(0, d)] = 'muted'
            for x, r in plan:
                st[(r, x)] = 'good'
            links = [dict(src=(r1, x1), dst=(r2, x2), color=green) for (x1, r1), (x2, r2) in zip(plan, plan[1:])]
            free, holding, sold = e['now']
            rows = [('sold today', sold, 'good' if sold > free else None), ('free', free, 'good' if free >= sold else None)]
        else:
            free, holding, sold = e['old']
            row = dict(free=FREE, holding=HOLD, sold=SOLD)[k]
            st[(row, d)] = 'active'
            if k == 'sold':
                opts = [(HOLD, holding + p, 'sell it', f'{holding} + {p} = {holding + p}')]
            elif k == 'holding':
                opts = [(HOLD, holding, 'keep it', holding), (FREE, free - p, 'buy today', f'{free} - {p} = {free - p}')]
            else:
                opts = [(FREE, free, 'stay free', free), (SOLD, sold, 'done resting', sold)]
            best = max(o[1] for o in opts)
            won = next(o for o in opts if o[1] == best)
            for o in sorted(opts, key=lambda o: o is won):
                links.append(dict(src=(o[0], d - 1), dst=(row, d), color=green if o is won else grey))
            st[(won[0], d - 1)] = 'good'
            rows = [(o[2], o[3], 'good' if o is won else None) for o in opts]
        if k == 'done':
            ans = max(e['now'][0], e['now'][2])
            cap, sub, hold = f"The most we can make is {ans}: {deals(prices, plan)}.", notes['done'], END
        else:
            cap, sub, hold = words(e, prices, notes)
        table = DPTableView(grid, row_labels=['price', 'free', 'holding', 'sold'], col_labels=[f'day {c}' for c in range(n)],
                            styles=st, links=links, max_cell=54, gap=22 if n < 6 else 18)
        sc.frame([table], cap, sub, hold, legend=legend,
                 side=MapView(rows, f'Day {d}' if k == 'start' else 'The last evening' if k == 'done' else f'{k.capitalize()}, day {d}', headers=('how', 'money')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for prices, want in SAMPLES:                               # both shortcuts pass both samples
        assert plain_solution(prices) == repaired_rises(prices) == last_sold_only(prices) == want
    assert plain_solution(HARD1) == 12 and repaired_rises(HARD1) == 7
    assert plain_solution(HARD2) == 6 and last_sold_only(HARD2) == 2
    return [
        (build(HARD1, f'Hard example: prices = {HARD1}. Three rises, and each one is in the way of the next. Answer 12.', NOTES1),
         "Three rises, each too close to the next. Collecting them all and repairing one clash at a time passes both samples, but "
         "here it ends at 7. Skipping the middle trade fixes both clashes, and the answer is 12."),
        (build(HARD2, f'Hard example: prices = {HARD2}. The best sale isn\'t on the last day. Answer 6.', NOTES2),
         "Returning only the total for having sold today passes both samples, because both can end on a sale. Here the price falls at "
         "the end and that gives 2. The answer is 6, from a sale two days earlier."),
    ]


def main():
    args = cli()
    sc = build(PRICES, 'prices = [1, 2, 3, 0, 2]. After a sale we have to sit out one day before buying again.', MAIN_NOTES)
    finish(sc, 309, "Watch day 3, when the share costs 0: yesterday's sale made 2, but only the money in the free row is allowed to buy.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
