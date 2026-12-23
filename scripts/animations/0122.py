#!/usr/bin/env python3
"""#122 Best Time to Buy and Sell Stock II: add up every overnight rise.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm line is unchanged. That line is a one-line sum, so the
recorder sits inside a local stand-in for max(), which does what max() does and
notes each night as it goes by.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

PRICES = [7, 1, 5, 3, 6, 4]                       # LeetCode example 1: answer 7
SAMPLES = [(PRICES, 7), ([1, 2, 3, 4, 5], 4), ([7, 6, 4, 3, 1], 0)]

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# 1) Flat stretches. Hunting for valleys and peaks with < and > never gets past two equal prices.
HARD_FLAT = [4, 2, 2, 5, 5, 8, 6]                 # 6
# 2) Three climbs. The solution to #123 (at most two trades) also passes the samples; here it says 7.
HARD_THREE = [1, 4, 2, 5, 3, 6]                   # 9

NOTES_FLAT = {
    ('look', 2): "Not falling, so the dip looks finished. Not rising, so the climb hasn't started. Valley hunters freeze here.",
    ('skip', 4): "A pause in the middle of a climb. It costs nothing, so there's no need to decide whether the climb is over.",
    ('take', 5): "Two rises of 3 with a flat night between them add up to 6, exactly what one hold from 2 to 8 makes.",
    'done': "Buy at 2, sell at 8. Code that hunts for turning points with less-than and greater-than never finishes.",
}
NOTES_THREE = {
    ('skip', 2): "Step out for one night. Holding from the first 1 to the last 6 would sit through both drops and make only 5.",
    ('take', 5): "A third climb. There's no limit on trades, so take it too. Code that stops at two trades would end with 7.",
    'done': "Three trades of 3 each. The two-trade solution to problem 123 says 7, and a single long hold says 5.",
}


class Solution:
    """The notebook's solution, to cross-check the traced run."""
    def maxProfit(self, prices):
        return sum(max(0, prices[i] - prices[i-1]) for i in range(1, len(prices)))


def valley_peak(prices, limit=1000):
    """First attempt: walk down to a valley, then up to a peak, with < and >
    where <= and >= belong. Returns 'stuck' if it stops making progress."""
    i, total, n = 0, 0, len(prices)
    for _ in range(limit):
        if i >= n - 1:
            return total
        while i < n - 1 and prices[i] > prices[i + 1]:
            i += 1
        valley = prices[i]
        while i < n - 1 and prices[i] < prices[i + 1]:
            i += 1
        total += prices[i] - valley
    return 'stuck'


def two_trades(prices):
    """First attempt: reuse #123, which allows at most two trades."""
    buy1 = buy2 = float('-inf')
    sell1 = sell2 = 0
    for p in prices:
        buy1 = max(buy1, -p)
        sell1 = max(sell1, buy1 + p)
        buy2 = max(buy2, sell1 - p)
        sell2 = max(sell2, buy2 + p)
    return sell2


def trace(prices):
    events, taken = [], []
    st = {'i': 0, 'profit': 0}

    def rec(kind, **kw):
        events.append(dict(kind=kind, i=st['i'], profit=st['profit'], taken=list(taken), **kw))

    def max(zero, change):                         # the recorder: behaves like the built-in
        st['i'] += 1
        rec('look', change=change)
        gain = change if change > zero else zero
        st['profit'] += gain
        if gain:
            taken.append(st['i'])
        rec('take' if gain else 'skip', change=change)
        return gain

    def run():
        # ---- the notebook's solution ----
        return sum(max(0, prices[i] - prices[i-1]) for i in range(1, len(prices)))

    rec('start')
    ans = run()
    rec('done', ans=ans)
    assert ans == st['profit'] == Solution().maxProfit(prices)
    return events


def trades(prices, taken):
    """Join neighbouring rising nights (flat nights may sit in between) into (buy day, sell day)."""
    out = []
    for i in taken:
        if out and all(prices[k] == prices[k - 1] for k in range(out[-1][1] + 1, i)):
            out[-1][1] = i
        else:
            out.append([i - 1, i])
    return out


def words(e, prices, notes, seen):
    k, i = e['kind'], e['i']
    if k == 'start':
        return ("Go through the nights one at a time. Each one asks: did the price go up?",
                "If it did, we want to have owned the share that night, so its rise counts.", KEY)
    if k == 'done':
        return (f"Every rise added together: {e['ans']}.", notes.get('done', "In real trades: buy at 1, sell at 5, buy at 3, sell at 6. "
                "That's 4 plus 3."), END)
    a, b, d = prices[i - 1], prices[i], e['change']
    note = notes.get((k, i))
    if k == 'look':
        cap = f"Night {i}: the price goes from {a} to {b}. Do we want this night?"
        return cap, note or '', KEY if note else STEP
    if k == 'take':
        cap = f"Up {d}. Take it: the profit is now {e['profit']}."
        if note:
            return cap, note, KEY
        if not notes and not seen.get('take'):
            seen['take'] = True
            return cap, "We don't have to know whether the climb goes on. If it does, tomorrow's rise is added as well.", KEY
        return cap, '', STEP
    cap = (f"Down {-d}. Skip it: the profit stays at {e['profit']}." if d else
           f"No change. It adds 0, and the profit stays at {e['profit']}.")
    if note:
        return cap, note, KEY
    if not notes and i == 3:
        return cap, "Holding from the 1 all the way to the 6 would sit through this drop and make 5, not 7.", KEY
    return cap, '', STEP


def build(prices, subtitle, notes=None):
    notes = notes or {}
    sc = Scene('#122 Best Time to Buy and Sell Stock II: take every rise', subtitle, side_width=250)
    legend = [(ACTIVE, 'the night being looked at'), (style('good')[1], 'rise taken'),
              (style('gold')[1], 'buy and sell days, at the end')]
    n, lo, hi = len(prices), min(prices), max(prices)
    pos = {i: (i / (n - 1), (hi - v) / (hi - lo)) for i, v in enumerate(prices)}
    edges = [(i - 1, i) for i in range(1, n)]
    seen = {}
    for e in trace(prices):
        k, i = e['kind'], e['i']
        estyles = {(j - 1, j): 'good' for j in e['taken']}
        labels = {d: f'day {d}' for d in range(n)}
        styles, rings, cells = {}, [], {}
        for j in range(1, n):
            cells[j - 1] = 'good' if j in e['taken'] else ('muted' if j <= i else 'plain')
        if k in ('look', 'take', 'skip'):
            styles = {i - 1: 'active', i: 'active'}
            if k == 'look':
                estyles[(i - 1, i)] = 'active'
                cells[i - 1] = 'active'
        elif k == 'done':
            for a, b in trades(prices, e['taken']):
                styles[a] = styles[b] = 'gold'
                labels[a], labels[b] = 'buy', 'sell'
        changes = [f'{prices[j] - prices[j - 1]:+d}' if prices[j] != prices[j - 1] else '0' for j in range(1, n)]
        shown = [c if j <= i or k == 'done' else '' for j, c in enumerate(changes, 1)]
        rows = []
        if k in ('look', 'take', 'skip'):
            rows = [('yesterday', prices[i - 1], None), ('today', prices[i], None),
                    ('change', changes[i - 1], 'active')]
            if k != 'look':
                rows.append(('added', max(0, e['change']), 'good' if k == 'take' else 'muted'))
        elif k == 'done':
            rows = [(f'trade {t}', f'{prices[b]} - {prices[a]} = {prices[b] - prices[a]}', 'gold')
                    for t, (a, b) in enumerate(trades(prices, e['taken']), 1)]
        cap, sub, hold = words(e, prices, notes, seen)
        graph = GraphView(pos, edges, styles=styles, edge_styles=estyles, labels=labels, rings=rings,
                          text={d: v for d, v in enumerate(prices)}, height=265)
        row = ArrayView(shown, styles=cells, title='change', indices=False, cell=46,
                        pointers={f'night {i}': i - 1} if k in ('look', 'take', 'skip') else {})
        sc.frame([graph, row], cap, sub, hold,
                 side=MapView(rows, 'Trades' if k == 'done' else 'This night', headers=('what', 'value'), empty='(not started)'),
                 counters={'profit': e['profit']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for p, want in SAMPLES:                        # both slips pass all three samples
        assert Solution().maxProfit(p) == valley_peak(p) == two_trades(p) == want
    assert Solution().maxProfit(HARD_FLAT) == 6 and valley_peak(HARD_FLAT) == 'stuck'
    assert Solution().maxProfit(HARD_THREE) == 9 and two_trades(HARD_THREE) == 7
    a = build(HARD_FLAT, f'Hard example: prices = {HARD_FLAT}, with equal prices two days in a row. Answer 6.', NOTES_FLAT)
    b = build(HARD_THREE, f'Hard example: prices = {HARD_THREE}, three separate climbs. Answer 9.', NOTES_THREE)
    return [
        (a, "Two equal prices in a row, twice. Code that hunts for valleys and peaks with less-than and greater-than "
            "passes all three LeetCode samples, then stands on the first flat stretch forever. The answer is 6."),
        (b, "Three separate climbs of 3. The solution to problem 123, which allows two trades, passes every sample here "
            "too, but on this one it says 7. The answer is 9."),
    ]


def main():
    args = cli()
    sc = build(PRICES, f'prices = {PRICES}. Trade as often as you like, holding one share at a time.')
    finish(sc, 122, "Watch the night from 5 to 3: stepping out for that one drop is what makes the total 7 instead of "
                    "the 5 you'd get by holding from 1 to 6.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
