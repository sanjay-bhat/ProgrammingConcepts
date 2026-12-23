#!/usr/bin/env python3
"""#123 Best Time to Buy and Sell Stock III: one wallet, four moves, four running balances.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The recorder also remembers which days
produced each balance, so the last frame can show the actual trades.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

PRICES = [3, 3, 5, 0, 0, 3, 1, 4]                 # LeetCode example 1: answer 6
SAMPLES = [(PRICES, 6), ([1, 2, 3, 4, 5], 4), ([7, 6, 4, 3, 1], 0)]
MOVES = ['buy1', 'sell1', 'buy2', 'sell2']

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# 1) Add the two biggest climbs: 5 + 7 = 12. Holding through a dip joins two climbs: 6 + 7 = 13.
HARD_JOIN = [1, 4, 2, 7, 2, 9]
# 2) Take the best single trade (1 to 9), then the best of what's left (4 to 5): 9. The answer is 11.
HARD_SPLIT = [4, 5, 1, 6, 3, 9, 8]

NOTES_JOIN = {
    (2, 'buy2'): "Selling at 4 and buying back at 2 is one plan. The code notes it, but doesn't commit to it.",
    (3, 'sell1'): "The other plan: one hold from 1 to 7, straight through the dip. It uses up only one trade.",
    (4, 'buy2'): "Now the two plans meet. The long hold leaves 6 in the wallet, so it's the better way to pay for this share.",
    (5, 'sell2'): "6 from the long hold plus 7 from this climb. The two biggest climbs on their own add up to only 12.",
}
NOTES_SPLIT = {
    (3, 'sell1'): "1 to 6 makes 5. It isn't the best single trade in this list, but remember it.",
    (4, 'buy2'): "The 5 already earned pays for this share and leaves 2. That's the balance that will win.",
    (5, 'sell1'): "This is the best single trade, 1 to 9. A plan that grabs it first has only 4 to 5 left over, and ends with 9.",
    (5, 'sell2'): "Two smaller trades, 5 and 6, beat the best single trade plus its leftovers.",
}


class Solution:
    """The notebook's solution, to cross-check the traced run."""
    def maxProfit(self, prices):
        buy1 = buy2 = float('-inf')
        sell1 = sell2 = 0
        for p in prices:
            buy1  = max(buy1,  -p)
            sell1 = max(sell1, buy1 + p)
            buy2  = max(buy2,  sell1 - p)
            sell2 = max(sell2, buy2 + p)
        return sell2


def two_biggest_climbs(prices):
    """First attempt: split the chart into climbs and add the two biggest."""
    climbs, cur = [], 0
    for a, b in zip(prices, prices[1:]):
        if b >= a:
            cur += b - a
        else:
            climbs.append(cur)
            cur = 0
    return sum(sorted(climbs + [cur])[-2:])


def best_single(prices):
    """(profit, buy day, sell day) of the best single trade."""
    best, low = (0, 0, 0), 0
    for i, p in enumerate(prices):
        if p < prices[low]:
            low = i
        if p - prices[low] > best[0]:
            best = (p - prices[low], low, i)
    return best


def best_then_leftovers(prices):
    """First attempt: take the best single trade, then the best one in the days on either side."""
    gain, a, b = best_single(prices)
    left, right = prices[:a], prices[b + 1:]
    return gain + max(best_single(left)[0] if left else 0, best_single(right)[0] if right else 0)


def trace(prices):
    n = len(prices)
    table = [[None] * n for _ in range(4)]
    how = {m: [] for m in MOVES}                    # days behind each balance, for the last frame
    events, st = [], {'day': 0}

    def rec(kind, **kw):
        events.append(dict(kind=kind, day=st['day'], table=[r[:] for r in table], **kw))

    def note(move, new, old, value, days):          # recorder only
        if new > old:
            how[move] = days
        table[MOVES.index(move)][st['day']] = value

    # ---- the notebook's solution, with rec() calls added ----
    buy1 = buy2 = float('-inf')
    sell1 = sell2 = 0
    rec('start')
    for p in prices:
        old = buy1
        buy1  = max(buy1,  -p)
        note('buy1', -p, old, buy1, [st['day']])
        rec('buy1', p=p, new=-p, old=old, base=0)
        old = sell1
        sell1 = max(sell1, buy1 + p)
        note('sell1', buy1 + p, old, sell1, how['buy1'] + [st['day']])
        rec('sell1', p=p, new=buy1 + p, old=old, base=buy1)
        old = buy2
        buy2  = max(buy2,  sell1 - p)
        note('buy2', sell1 - p, old, buy2, how['sell1'] + [st['day']])
        rec('buy2', p=p, new=sell1 - p, old=old, base=sell1)
        old = sell2
        sell2 = max(sell2, buy2 + p)
        note('sell2', buy2 + p, old, sell2, how['buy2'] + [st['day']])
        rec('sell2', p=p, new=buy2 + p, old=old, base=buy2)
        st['day'] += 1
    d = how['sell2']
    trades = [(d[k], d[k + 1]) for k in range(0, len(d) - 1, 2) if prices[d[k + 1]] > prices[d[k]]]
    rec('done', ans=sell2, trades=trades)
    assert sell2 == Solution().maxProfit(prices) == sum(prices[b] - prices[a] for a, b in trades)
    return events


def signed(v):
    return f'({v})' if v < 0 else str(v)


def show(v):
    return '-∞' if v == float('-inf') else v


def words(e, prices, notes):
    k, day = e['kind'], e['day']
    if k == 'start':
        return ("One wallet, starting at 0. Four moves in order: buy, sell, buy again, sell again.",
                "Each row will hold the most money we could have right after that move, using the days so far.", KEY)
    if k == 'done':
        parts = ', then '.join(f'buy at {prices[a]} and sell at {prices[b]}' for a, b in e['trades'])
        return (f"The last box is the answer: {e['ans']}. " + parts[0].upper() + parts[1:] + '.',
                notes.get('done', "Four comparisons a day and four numbers in memory, however long the list is."), END)
    p, new, old, base = e['p'], e['new'], e['old'], e['base']
    better = new > old
    name = {'buy1': 'First buy', 'sell1': 'First sell', 'buy2': 'Second buy', 'sell2': 'Second sell'}[k]
    if k == 'buy1':
        cap = f"Day {day}, price {p}. {name}: we'd be at {new}. "
    else:
        cap = f"{name}: {base} {'+' if k == 'sell1' or k == 'sell2' else '-'} {p} = {new}. "
    if old == float('-inf'):
        cap += "It's the first time, so write it down."
    elif better:
        cap += f"Better than {old}, so {k} = {new}."
    elif new == old:
        cap += f"The same as before, so {k} stays {old}."
    else:
        cap += f"Worse than {old}, so {k} stays {old}."
    sub, hold = '', (STEP if better else QUICK * 2)
    if notes:
        if (day, k) in notes:
            return cap, notes[(day, k)], KEY
        return cap, sub, hold
    if (day, k) == (0, 'buy1'):
        sub, hold = "Buying puts us in debt. The cheaper the share, the smaller the debt.", STEP
    if (day, k) == (0, 'sell1'):
        sub, hold = "Bought and sold on the same day. That's allowed, and it's worth nothing.", STEP
    if (day, k) == (2, 'sell1'):
        sub = "The debt of 3 plus today's 5. The first profit."
    if (day, k) == (3, 'buy2'):
        sub, hold = "It starts from sell1, not from 0. We own a second share and still have the first 2 in the wallet.", KEY
    if (day, k) == (6, 'buy2'):
        sub, hold = "A tie: 3 earned and 1 spent, or 2 earned and nothing spent. Both plans leave the wallet at 2.", KEY
    if (day, k) == (7, 'sell2'):
        sub, hold = "The first trade's profit was already inside buy2, so this one number covers both trades.", KEY
    return cap, sub, hold


def build(prices, subtitle, notes=None):
    notes = notes or {}
    sc = Scene('#123 Best Time to Buy and Sell Stock III: four balances', subtitle, side_width=240)
    legend = [(ACTIVE, 'being worked out'), (style('good')[1], 'improved that day'), (style('window')[1], 'built from this'),
              (style('gold')[1], 'the trades')]
    n, lo, hi = len(prices), min(prices), max(prices)
    pos = {i: (i / (n - 1), (hi - v) / (hi - lo)) for i, v in enumerate(prices)}
    edges = [(i - 1, i) for i in range(1, n)]
    improved = set()
    for e in trace(prices):
        k, day = e['kind'], e['day']
        nodes, estyles, labels = {}, {}, {i: f'day {i}' for i in range(n)}
        rings, arrows, cells, rows = [], [], {c: 'good' for c in improved}, []
        if k in MOVES:
            r = MOVES.index(k)
            nodes = {i: 'muted' for i in range(day)}
            nodes[day] = 'active'
            cells[(r, day)] = 'active'
            if e['new'] > e['old']:
                improved.add((r, day))
            if r:
                cells[(r - 1, day)] = 'window'
                arrows = [((r - 1, day), (r, day))]
            sign = '-' if k.startswith('buy') else '+'
            rows = [('before today', show(e['old']), None),
                    ('built from', f'{MOVES[r - 1]} = {e["base"]}' if r else 'empty wallet', 'window'),
                    ('using today', f'{e["base"]} {sign} {e["p"]} = {e["new"]}', 'active'),
                    (k, e['table'][r][day], 'good' if e['new'] > e['old'] else None)]
        elif k == 'done':
            cells[(3, n - 1)] = 'gold'
            for a, b in e['trades']:
                nodes[a] = nodes[b] = 'gold'
                labels[a], labels[b] = 'buy', 'sell'
                estyles.update({(i - 1, i): 'gold' for i in range(a + 1, b + 1)})
            rows = [(f'trade {t}', f'{prices[b]} - {prices[a]} = {prices[b] - prices[a]}', 'gold')
                    for t, (a, b) in enumerate(e['trades'], 1)] + [('total', e['ans'], 'good')]
        cap, sub, hold = words(e, prices, notes)
        graph = GraphView(pos, edges, styles=nodes, edge_styles=estyles, labels=labels, rings=rings,
                          text={i: v for i, v in enumerate(prices)}, height=172)
        table = TableView([[('' if v is None else show(v)) for v in r] for r in e['table']], row_labels=MOVES,
                          col_labels=[f'd{i}' for i in range(n)], styles=cells, arrows=arrows)
        best = [v for v in e['table'][3] if v is not None]
        sc.frame([graph, table], cap, sub, hold,
                 side=MapView(rows, 'The trades' if k == 'done' else 'This move', headers=('what', 'money'),
                              empty='(wallet at 0)'),
                 counters={'best so far': best[-1] if best else 0}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for p, want in SAMPLES:                         # both slips pass all three samples
        assert Solution().maxProfit(p) == two_biggest_climbs(p) == best_then_leftovers(p) == want
    assert Solution().maxProfit(HARD_JOIN) == 13 and two_biggest_climbs(HARD_JOIN) == 12
    assert Solution().maxProfit(HARD_SPLIT) == 11 and best_then_leftovers(HARD_SPLIT) == 9
    a = build(HARD_JOIN, f'Hard example: prices = {HARD_JOIN}. Is it worth holding through a dip? Answer 13.', NOTES_JOIN)
    b = build(HARD_SPLIT, f'Hard example: prices = {HARD_SPLIT}. The best single trade is a trap. Answer 11.', NOTES_SPLIT)
    return [
        (a, "Adding the two biggest climbs passes all three LeetCode samples, and here it says 12. Holding through the "
            "small dip turns two climbs into one trade, and the answer is 13."),
        (b, "Taking the best single trade and then the best of the leftover days also passes every sample. Here it says 9, "
            "because the best single trade covers the days both good trades needed. The answer is 11."),
    ]


def main():
    args = cli()
    sc = build(PRICES, f'prices = {PRICES}. At most two trades, and the first must end before the second begins.')
    finish(sc, 123, "Watch day 3: the second share is bought with the first trade's profit already in the wallet. "
                    "That one step is what ties the two trades together.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
