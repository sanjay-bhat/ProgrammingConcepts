#!/usr/bin/env python3
"""#188 Best Time to Buy and Sell Stock IV: two balances per trade, updated every day.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The recorder also remembers which days
produced each balance, so the last frame can show the actual trades.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

K, PRICES = 2, [3, 2, 6, 5, 0, 3]                          # LeetCode example 2: answer 7
SAMPLES = [((2, [2, 4, 1]), 2), ((K, PRICES), 7)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# 1) Add the three biggest climbs: 5 + 5 + 5 = 15. Holding through the dip from 6 to 4 joins two climbs: 18.
HARD_JOIN = (3, [2, 7, 1, 6, 4, 9, 3, 8])
# 2) Take the best single trade (1 to 9), then the best of what's left: 8. The answer is 14.
HARD_GRAB = (2, [6, 1, 8, 2, 9, 7])

# Notes are keyed by (day, move) or a kind; they replace the second caption line and hold the frame.
NOTES_JOIN = {
    'start': "There are four climbs, each worth 5, and only three trades.",
    (3, 'sell2'): "Two climbs of 5 so far. The third climb starts at 4.",
    (4, 'buy3'): "Selling at 6 and buying back at 4 is one plan. It would use up the last trade.",
    (5, 'sell2'): "The other plan: hold from 1 to 9, straight through the dip. That's 13 with only two trades used.",
    (6, 'buy3'): "Because a trade was saved, there's one left for the last climb.",
    (7, 'sell3'): "5 + 8 + 5. The three biggest climbs add up to only 15.",
}
NOTES_GRAB = {
    'start': "The best single trade is easy to spot: buy at 1, sell at 9. Is it part of the best plan?",
    (2, 'sell1'): "1 to 8 makes 7. It isn't the best single trade, but remember it.",
    (3, 'buy2'): "The 7 already earned pays for this share, and leaves 5.",
    (4, 'sell1'): "Here's the best single trade, 1 to 9. A plan that grabs it first has no good days left, and ends with 8.",
    (4, 'sell2'): "Two trades of 7 beat one trade of 8. Both balances were kept, so nothing had to be decided early.",
}


def plain_solution(k, prices):
    """The notebook's solution, to cross-check the traced run."""
    n = len(prices)
    if k >= n // 2:
        return sum(max(0, prices[i] - prices[i-1]) for i in range(1, n))
    buy = [float('-inf')] * (k + 1)
    sell = [0] * (k + 1)
    for price in prices:
        for j in range(1, k + 1):
            buy[j] = max(buy[j], sell[j-1] - price)
            sell[j] = max(sell[j], buy[j] + price)
    return sell[k]


def biggest_climbs(k, prices):
    """First attempt: split the chart into climbs and add the k biggest."""
    climbs, cur = [], 0
    for a, b in zip(prices, prices[1:]):
        if b >= a:
            cur += b - a
        else:
            climbs.append(cur)
            cur = 0
    return sum(sorted(climbs + [cur], reverse=True)[:k])


def best_single(prices):
    """(profit, buy day, sell day) of the best single trade."""
    best, low = (0, 0, 0), 0
    for i, p in enumerate(prices):
        if p < prices[low]:
            low = i
        if p - prices[low] > best[0]:
            best = (p - prices[low], low, i)
    return best


def grab_the_best(k, prices):
    """First attempt: take the best single trade, then the best one in the days that are left, and so on."""
    parts, total = [prices], 0
    for _ in range(k):
        part = max(parts, key=lambda q: best_single(q)[0])
        gain, a, b = best_single(part)
        if not gain:
            break
        parts.remove(part)
        parts += [q for q in (part[:a], part[b + 1:]) if q]
        total += gain
        if not parts:
            break
    return total


def trace(k, prices):
    n = len(prices)
    table = [[None] * n for _ in range(2 * k)]           # one row per balance, one column per day (display only)
    how = {f'sell{j}': [] for j in range(k + 1)}         # the days behind each balance, for the last frame
    events, st = [], {'day': -1}

    def rec(kind, **kw):
        events.append(dict(kind=kind, day=st['day'], table=[r[:] for r in table], **kw))

    def moved(move, j, new, old, days):                  # display only
        if new > old:
            how[f'{move}{j}'] = days
        table[2 * (j - 1) + (move == 'sell')][st['day']] = max(new, old)

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxProfit(self, k: int, prices: list[int]) -> int:
            n = len(prices)
            if n == 0:
                return 0
            if k >= n // 2:
                rec('short', total=sum(max(0, prices[i] - prices[i-1]) for i in range(1, n)))
                return sum(max(0, prices[i] - prices[i-1]) for i in range(1, n))
            buy = [float('-inf')] * (k + 1)
            sell = [0] * (k + 1)
            rec('start')
            for price in prices:
                st['day'] += 1                                                         # display only
                for j in range(1, k + 1):
                    old = buy[j]                                                       # display only
                    buy[j] = max(buy[j], sell[j-1] - price)
                    moved('buy', j, sell[j-1] - price, old, how[f'sell{j-1}'] + [st['day']])
                    rec('buy', j=j, p=price, old=old, base=sell[j-1], new=sell[j-1] - price)
                    old = sell[j]                                                      # display only
                    sell[j] = max(sell[j], buy[j] + price)
                    moved('sell', j, buy[j] + price, old, how[f'buy{j}'] + [st['day']])
                    rec('sell', j=j, p=price, old=old, base=buy[j], new=buy[j] + price)
            d = how[f'sell{k}']                                                        # display only
            trades = [(d[t], d[t + 1]) for t in range(0, len(d) - 1, 2) if prices[d[t + 1]] > prices[d[t]]]
            try:                                         # so the last step is tied to the return line
                return sell[k]
            finally:
                rec('done', ans=sell[k], trades=trades)

    ans = Solution().maxProfit(k, prices)
    assert ans == plain_solution(k, prices)
    if events[-1]['kind'] == 'done':
        assert ans == sum(prices[b] - prices[a] for a, b in events[-1]['trades'])
    return events


def show(v):
    return '-∞' if v == float('-inf') else v


def words(e, k, prices, notes):
    kind, day = e['kind'], e['day']
    own = notes is None
    notes = notes or {}
    if kind == 'start':
        return (f"{k} trades at most. Keep two balances for each: the most money while holding its share, and after selling it.",
                notes.get('start', "Nothing is decided early. Every balance just keeps the best plan so far."), KEY)
    if kind == 'done':
        parts = ', then '.join(f'{prices[a]} to {prices[b]}' for a, b in e['trades'])
        return (f"The last balance is the answer: {e['ans']}. The trades were {parts}.",
                notes.get('done', f"{2 * k} small updates a day, and {2 * k} numbers in memory."), END)
    j, p, new, old, base = e['j'], e['p'], e['new'], e['old'], e['base']
    move, name = f'{kind}{j}', f'{kind}[{j}]'
    cap = f"Day {day}, price {p}. " if move == 'buy1' else ''
    cap += f"{'Buy share' if kind == 'buy' else 'Sell share'} {j}: {base} {'-' if kind == 'buy' else '+'} {p} = {new}. "
    if old == float('-inf'):
        cap += "The first value, so write it down."
    elif new > old:
        cap += f"Better than {old}."
    else:
        cap += f"{'The same as' if new == old else 'Worse than'} {old}, so {name} stays {old}."
    if (day, move) in notes:
        return cap, notes[(day, move)], KEY
    sub, hold = '', (STEP * 0.85 if new > old else QUICK * 1.3)
    if own:
        if (day, move) == (0, 'buy1'):
            sub, hold = "Buying takes money out of an empty wallet, so the balance goes below zero.", STEP * 1.2
        if (day, move) == (2, 'sell1'):
            sub, hold = "The first profit: bought at 2, sold at 6.", STEP * 1.2
        if (day, move) == (4, 'buy2'):
            sub, hold = "It starts from sell[1], not from 0. The first trade's profit of 4 is still in the wallet.", KEY
        if (day, move) == (5, 'sell2'):
            sub, hold = "4 from the first trade was already inside buy[2], so this one number covers both trades.", KEY
    return cap, sub, hold


def build(k, prices, subtitle, notes=None):
    sc = Scene('#188 Best Time to Buy and Sell Stock IV: two balances per trade', subtitle, side_width=236)
    legend = [(ACTIVE, 'being worked out'), (style('good')[1], 'improved that day'), (style('window')[1], 'built from this'),
              (style('gold')[1], 'the trades')]
    names = [f'{m}[{j}]' for j in range(1, k + 1) for m in ('buy', 'sell')]
    n, lo, hi = len(prices), min(prices), max(prices)
    pos = {i: (i / (n - 1), (hi - v) / (hi - lo)) for i, v in enumerate(prices)}
    edges = [(i - 1, i) for i in range(1, n)]
    improved = set()
    for e in trace(k, prices):
        kind, day = e['kind'], e['day']
        nodes, estyles, labels = {}, {}, {i: f'day {i}' for i in range(n)}
        arrows, cells, rows = [], {c: 'good' for c in improved}, []
        if kind in ('buy', 'sell'):
            r = 2 * (e['j'] - 1) + (kind == 'sell')
            nodes = {i: 'muted' for i in range(day)}
            nodes[day] = 'active'
            cells[(r, day)] = 'active'
            if e['new'] > e['old']:
                improved.add((r, day))
            if r:
                cells[(r - 1, day)] = 'window'
                arrows = [((r - 1, day), (r, day))]
            sign = '-' if kind == 'buy' else '+'
            rows = [('before today', show(e['old']), None),
                    ('built from', f'{names[r - 1]} = {e["base"]}' if r else 'sell[0] = 0', 'window'),
                    ('using today', f'{e["base"]} {sign} {e["p"]} = {e["new"]}', 'active'),
                    (names[r], e['table'][r][day], 'good' if e['new'] > e['old'] else None)]
        elif kind == 'start':
            rows = [(m, '-∞' if m[0] == 'b' else 0, None) for m in ['sell[0]'] + names]
        elif kind == 'done':
            cells = {(2 * k - 1, n - 1): 'gold'}
            for a, b in e['trades']:
                nodes[a] = nodes[b] = 'gold'
                labels[a], labels[b] = 'buy', 'sell'
                estyles.update({(i - 1, i): 'gold' for i in range(a + 1, b + 1)})
            rows = [(f'trade {t}', f'{prices[b]} - {prices[a]} = {prices[b] - prices[a]}', 'gold')
                    for t, (a, b) in enumerate(e['trades'], 1)] + [('total', e['ans'], 'good')]
        cap, sub, hold = words(e, k, prices, notes)
        graph = GraphView(pos, edges, styles=nodes, edge_styles=estyles, labels=labels,
                          text={i: v for i, v in enumerate(prices)}, height=172 if k < 3 else 112)
        table = TableView([[('' if v is None else show(v)) for v in r] for r in e['table']], row_labels=names,
                          col_labels=[f'd{i}' for i in range(n)], styles=cells, arrows=arrows)
        best = [v for v in e['table'][-1] if v is not None]
        sc.frame([graph, table], cap, sub, hold,
                 side=MapView(rows, {'done': 'The trades', 'start': 'Before day 0'}.get(kind, 'This move'), headers=('what', 'money'),
                              empty='(wallet at 0)'),
                 counters={'best so far': best[-1] if best else 0}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for (k, p), want in SAMPLES:                               # both first attempts pass both samples
        assert plain_solution(k, p) == biggest_climbs(k, p) == grab_the_best(k, p) == want
    assert plain_solution(*HARD_JOIN) == 18 and biggest_climbs(*HARD_JOIN) == 15
    assert plain_solution(*HARD_GRAB) == 14 and grab_the_best(*HARD_GRAB) == 8
    return [
        (build(*HARD_JOIN, f'Hard example: k = 3, prices = {HARD_JOIN[1]}. Four climbs, three trades. Answer 18.', NOTES_JOIN),
         "Four climbs of 5, and only three trades. Adding the three biggest climbs passes both of LeetCode's examples, and here "
         "it says 15. Holding through the dip from 6 to 4 joins two climbs into one trade, and the answer is 18."),
        (build(*HARD_GRAB, f'Hard example: k = 2, prices = {HARD_GRAB[1]}. The best single trade is a trap. Answer 14.', NOTES_GRAB),
         "Taking the best single trade first, and then the best of what's left, also passes both examples. Here it grabs 1 to 9 "
         "and is stuck with 8. Two trades of 7 make 14."),
    ]


def main():
    args = cli()
    sc = build(K, PRICES, f'k = {K}, prices = {PRICES}')
    finish(sc, 188, "Watch day 4: the second share is bought with the first trade's profit still in the wallet. "
                    "That one step connects each trade to the one before.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
