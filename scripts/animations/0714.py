#!/usr/bin/env python3
"""#714 Best Time to Buy and Sell Stock with Transaction Fee: one running total without a share, one with.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The best plan at the end is read back from the recorded totals.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 3, 2, 8, 4, 9], 2)                                   # LeetCode example 1
SAMPLES = [(MAIN, 8), (([1, 3, 7, 5, 10, 3], 3), 6)]
FREE, HOLD = 1, 2                                                # rows of the table

# Notes are keyed by (total, day), or by 'done'. They replace the second caption line and hold the frame.
NOTES_MAIN = {
    ('free', 1): "A gain of 2, and a fee of 2. Selling here is worth nothing.",
    ('holding', 2): "The dip is only 1, and a new trade costs 2. So we sit it out.",
    ('free', 3): "The share from day 0 was worth keeping through the dip.",
    ('holding', 4): "The 5 from the first trade is used to buy again. The fee is paid already.",
    'done': "Two trades, and each of them paid the fee once.",
}
# Hard examples (interactive page only).
# 1) Selling as soon as there's a gain after the fee. Passes LeetCode's first example, but not the second.
HARD_EARLY = ([1, 6, 5, 12, 3, 9], 2)
NOTES_EARLY = {
    ('free', 1): "It's tempting to take these 3 and be done. We note them down, but we don't have to decide yet.",
    ('holding', 2): "Selling on day 1 and buying again now leaves us worse off than simply keeping the first share.",
    ('free', 3): "One long trade makes 9. Selling at 6 and buying again at 5 would've made 3 and then 5, so only 8.",
    'done': "Sell at the first gain each time, and you'd pay a third fee for nothing. You'd make 12.",
}
# 2) Holding on through every dip that's smaller than the fee. Passes both of LeetCode's examples.
HARD_DIP = ([5, 6, 2, 9, 7, 13], 5)
NOTES_DIP = {
    ('holding', 2): "The dip from 6 to 2 is smaller than the fee. But we can still forget the first share and start again, cheaper.",
    ('free', 3): "Bought at 2, not at 5. That's what makes this sale worth it.",
    ('holding', 4): "This dip is smaller than the fee too. This time, keeping the share is right.",
    'done': "The rule 'keep the share if the dip is smaller than the fee' would stay with the share that cost 5. You'd make 3.",
}


def by_all_trades(prices, fee):
    """The slow, certain answer: every way to choose pairs of buying and selling days."""
    n, best = len(prices), [0] * (len(prices) + 1)
    for d in range(n - 1, -1, -1):
        best[d] = max([best[d + 1]] + [prices[s] - prices[d] - fee + best[s + 1] for s in range(d + 1, n)])
    return best[0]


def first_gain(prices, fee):
    """First attempt 1: sell as soon as the gain is larger than the fee, then start again."""
    low, made = prices[0], 0
    for price in prices[1:]:
        if price - low > fee:
            made += price - low - fee
            low = price
        low = min(low, price)
    return made


def dips_against_the_fee(prices, fee):
    """First attempt 2: join two rises if the dip between them is smaller than the fee. Then take the trades that pay."""
    rises, i, n = [], 0, len(prices)
    while i < n - 1:
        j = i
        while j < n - 1 and prices[j + 1] > prices[j]:
            j += 1
        if j > i:
            if rises and rises[-1][1] - prices[i] < fee:
                rises[-1][1] = prices[j]
            else:
                rises.append([prices[i], prices[j]])
        i = max(j, i + 1)
    return sum(max(0, b - a - fee) for a, b in rises)


def trace(prices, fee):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxProfit(self, prices: list[int], fee: int) -> int:
            holding = -prices[0]
            free = 0
            day, old = 0, None                                   # display only
            rec('start', day=0, now=(free, holding), old=None)
            for day in range(1, len(prices)):
                price = prices[day]
                old = (free, holding)                            # display only
                free = max(free, holding + price - fee)
                rec('free', day=day, now=(free, None), old=old)
                holding = max(holding, free - price)
                rec('holding', day=day, now=(free, holding), old=old)
            try:                                                 # so the last step is tied to the return line
                return free
            finally:
                rec('done', day=day, now=(free, holding), old=old)

    assert Solution().maxProfit(list(prices), fee) == by_all_trades(prices, fee)
    return events


def best_plan(prices, fee, totals):
    """[(day, row)] of one best plan, walking back through the recorded totals."""
    d, row, out = len(prices) - 1, FREE, []
    while d >= 0:
        out.append((d, row))
        if d:
            before = totals[d - 1]
            if row == FREE and totals[d][0] != before[0]:
                row = HOLD
            elif row == HOLD and totals[d][1] != before[1]:
                row = FREE
        d -= 1
    return out[::-1]


def deals(prices, plan):
    out, own = [], False
    for d, row in plan:
        if (row == HOLD) != own:
            own = not own
            out.append(f"{'buy' if own else 'sell'} at {prices[d]}")
    return ', '.join(out)


def money(v):
    return f'minus {-v}' if v < 0 else str(v)


def words(e, prices, fee, notes):
    k, d = e['kind'], e['day']
    p = prices[d]
    note = notes.get(k if k == 'done' else (k, d), '')
    if k == 'start':
        return (f"The first evening: buy the share, and we're at {money(-p)}. Do nothing, and we're at 0.",
                "We keep two totals from now on, one without a share and one with a share.", KEY)
    free, holding = e['old']
    if k == 'free':
        sale = holding + p - fee
        cap = f"Day {d}, free: stay at {money(free)}, or sell for {p} and pay the fee: {money(holding)} plus {p} minus {fee} is {money(sale)}. "
        cap += "Selling is better." if sale > free else "Both are the same." if sale == free else "Staying is better."
    else:
        now = e['now'][0]
        cap = f"Day {d}, holding: keep the share at {money(holding)}, or buy one with the {money(now)}: that leaves {money(now - p)}. "
        cap += "Buying is better." if now - p > holding else "Both are the same." if now - p == holding else "Keeping it is better."
    return cap, note, KEY if note else STEP


def build(case, subtitle, notes):
    prices, fee = case
    n = len(prices)
    evs = trace(prices, fee)
    totals = {e['day']: e['now'] for e in evs if e['kind'] in ('start', 'holding')}
    sc = Scene('#714 Stock with Transaction Fee: with or without a share?', subtitle, side_width=290, height=560)
    legend = [(ACTIVE, 'total being worked out'), (style('good')[1], 'where the money comes from, or the best plan')]
    grey, green = '#a3abb8', style('good')[1]
    for e in evs:
        k, d = e['kind'], e['day']
        grid = [list(prices), [None] * n, [None] * n]
        for x, t in totals.items():
            if x < d:
                grid[1][x], grid[2][x] = t
        grid[1][d], grid[2][d] = e['now']
        st = {(r, c): 'plain' if v is not None and r else 'muted' for r, row in enumerate(grid) for c, v in enumerate(row)}
        st[(0, d)] = 'active'
        links, p = [], prices[d]
        if k == 'start':
            rows = [('do nothing', 0), ('buy a share', -p)]
        elif k == 'done':
            plan = best_plan(prices, fee, totals)
            st[(0, d)] = 'muted'
            st.update({(r, x): 'good' for x, r in plan})
            links = [dict(src=(r1, x1), dst=(r2, x2), color=green) for (x1, r1), (x2, r2) in zip(plan, plan[1:])]
            rows = [('free', e['now'][0], 'good')]
        else:
            free, holding = e['old']
            row = FREE if k == 'free' else HOLD
            st[(row, d)] = 'active'
            if k == 'free':
                opts = [((FREE, d - 1), free, 'stay free', free), ((HOLD, d - 1), holding + p - fee, 'sell today', f'{holding} + {p} - {fee} = {holding + p - fee}')]
            else:
                now = e['now'][0]
                opts = [((HOLD, d - 1), holding, 'keep it', holding), ((FREE, d), now - p, 'buy today', f'{now} - {p} = {now - p}')]
            won = max(opts, key=lambda o: o[1])
            for o in sorted(opts, key=lambda o: o is won):
                links.append(dict(src=o[0], dst=(row, d), color=green if o is won else grey))
            st[won[0]] = 'good'
            rows = [(o[2], o[3], 'good' if o is won else None) for o in opts]
        if k == 'done':
            cap = f"The most we can make is {e['now'][0]}: {deals(prices, plan)}."
            sub, hold = notes['done'], END
        else:
            cap, sub, hold = words(e, prices, fee, notes)
        table = DPTableView(grid, row_labels=['price', 'free', 'holding'], col_labels=[f'day {c}' for c in range(n)],
                            styles=st, links=links, max_cell=62, gap=20)
        sc.frame([table], cap, sub, hold, legend=legend, counters={'fee': fee},
                 side=MapView(rows, 'The first evening' if k == 'start' else 'The last evening' if k == 'done' else f'{k.capitalize()}, day {d}', headers=('how', 'money')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert [by_all_trades(*c) for c, _ in SAMPLES] == [w for _, w in SAMPLES] == [dips_against_the_fee(*c) for c, _ in SAMPLES]
    assert [first_gain(*c) for c, _ in SAMPLES] == [8, 5]         # the first attempt passes only the first example
    assert by_all_trades(*HARD_EARLY) == 13 and first_gain(*HARD_EARLY) == 12
    assert by_all_trades(*HARD_DIP) == 6 and dips_against_the_fee(*HARD_DIP) == 3
    return [
        (build(HARD_EARLY, 'Hard example: prices = [1,6,5,12,3,9], fee = 2. The first gain comes too early. Answer: 13.', NOTES_EARLY),
         "Sell as soon as a gain is larger than the fee, and start again. That gives the right answer in LeetCode's first example. Here, you'd sell at 6 "
         "and pay one fee too many. You'd make 12. The right answer is 13."),
        (build(HARD_DIP, 'Hard example: prices = [5,6,2,9,7,13], fee = 5. Two dips, both smaller than the fee. Answer: 6.', NOTES_DIP),
         "Keep the share through every dip that's smaller than the fee. That passes both of LeetCode's examples. Here, it keeps you on a share that was "
         "too expensive, and you'd make 3. The right answer is 6."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: prices = [1,3,2,8,4,9]. Each finished trade costs a fee of 2.', NOTES_MAIN)
    finish(sc, 714, "Watch day 4: the 5 from the first sale pays for the next share, and the old plan of holding on is dropped.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
