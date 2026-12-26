#!/usr/bin/env python3
"""#518 Coin Change II: bring out one kind of coin at a time, so every handful is counted once.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The handfuls in the side panel are
built beside the counts by the same steps, and their number is checked against
the count at every step.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

AMOUNT, COINS = 5, [1, 2, 5]                              # LeetCode example 1: 4

# Notes are keyed by ('coin', coin) or (coin, amount), replace the second caption line and hold the frame.
MAIN_NOTES = {
    'start': "Putting nothing down is the one way to pay nothing. Every other count grows out of this 1.",
    (2, 3): "One new way: take the way to pay 1 and add a 2. Nobody will ever put a 1 on top of that 2, so it can't be counted twice.",
    (2, 4): "The box for 2 was updated a moment ago, so it already knows about the 2s. That's how two 2s get in.",
    'done': "One walk along the list for each kind of coin.",
}
# Hard examples (interactive page only), each breaking a plausible first attempt.
# 1) The loops the other way round, as in #322: amounts outside, coins inside. It counts every order.
HARD1 = (7, [1, 3, 4])
NOTES1 = {
    'start': "With the two loops swapped, this example answers 15. Watch why the coins have to take turns.",
    (3, 7): "The new ones are 3+1+1+1+1 and 3+3+1. The first could be laid out in five different orders, and it's counted once.",
    (4, 7): "4+3 is new. There's no 3+4, because the 3s had their turn before any 4 was out.",
    'done': "Swapping the loops answers 15, because it counts 3+4 and 4+3 as two different ways.",
}
# 2) The inner loop downwards, as in #416: each kind of coin is used at most once.
HARD2 = (10, [2, 3, 5])
NOTES2 = {
    'start': "Walk the amounts downwards, as you would for number 416, and this example answers 1.",
    (2, 4): "Going up, the box for 2 has just been filled, so a second 2 can go on top. Going down, it would still be 0.",
    (3, 6): "Two 3s, for the same reason. The box for 3 was finished one moment earlier.",
    (5, 10): "Two ways arrive at once: 5+5, and 5 on top of 3+2. Going down, only the second one would be there.",
    'done': "Walking down answers 1. The only way it can see is 5+3+2, with no coin used twice.",
}


def plain_solution(amount, coins):
    """The notebook's solution, to cross-check the traced run."""
    ways = [0] * (amount + 1)
    ways[0] = 1
    for coin in coins:
        for a in range(coin, amount + 1):
            ways[a] += ways[a - coin]
    return ways[amount]


def loops_swapped(amount, coins):
    """First attempt 1: for every amount, try every coin as the last one. Counts orders."""
    ways = [1] + [0] * amount
    for a in range(1, amount + 1):
        for coin in coins:
            if coin <= a:
                ways[a] += ways[a - coin]
    return ways[amount]


def walk_down(amount, coins):
    """First attempt 2: the amounts from the top down. Each kind of coin is used at most once."""
    ways = [1] + [0] * amount
    for coin in coins:
        for a in range(amount, coin - 1, -1):
            ways[a] += ways[a - coin]
    return ways[amount]


def trace(amount, coins):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def change(self, amount: int, coins: list[int]) -> int:
            ways = [0] * (amount + 1)
            ways[0] = 1
            hands = [[()]] + [[] for _ in range(amount)]           # display only: the handfuls themselves
            rec('start', ways=ways[:], a=0, coin=None, hands=[()], new=0)
            for coin in coins:
                rec('coin', ways=ways[:], a=None, coin=coin, hands=[], new=0)
                for a in range(coin, amount + 1):
                    was = ways[a]                                  # display only
                    ways[a] += ways[a - coin]
                    fresh = [(coin,) + h for h in hands[a - coin]]   # display only
                    hands[a] = hands[a] + fresh                    # display only
                    assert len(hands[a]) == ways[a]                # the panel never disagrees with the count
                    rec('add', ways=ways[:], a=a, coin=coin, was=was, hands=hands[a][:], new=len(fresh))
            rec('done', ways=ways[:], a=amount, coin=None, hands=hands[amount][:], new=0)
            return ways[amount]

    assert Solution().change(amount, coins) == plain_solution(amount, coins)
    return events


def n_ways(k):
    return f"{k} way{'' if k == 1 else 's'}"


def words(e, notes):
    k, a, coin = e['kind'], e['a'], e['coin']
    if k == 'start':
        return "There is 1 way to pay 0, so the first box starts at 1.", notes['start'], STEP
    if k == 'coin':
        return f"Bring out the {coin}s. Walk up the amounts, starting from {coin}.", notes.get((k, coin), ''), 1.0
    if k == 'done':
        return f"There are {n_ways(e['ways'][a])} to pay {a}.", notes['done'], END
    left = a - coin
    got = e['ways'][a] - e['was']
    if not got:
        return f"Amount {a}: a {coin} leaves {left}, which can't be paid yet. Nothing to add.", '', QUICK * 2
    cap = (f"Amount {a}: a {coin} leaves {left}, which has {n_ways(got)}. "
           + (f"{e['was']} plus {got} is {e['ways'][a]}." if e['was'] else f"So {a} has {got} now."))
    note = notes.get((coin, a))
    return cap, note or '', KEY if note else (1.0 if coin == 1 else STEP)


def build(amount, coins, subtitle, notes):
    sc = Scene('#518 Coin Change II: the coins take turns', subtitle, side_width=300, height=520)
    legend = [(ACTIVE, 'amount being updated'), (style('window')[1], 'ways to pay the rest'), (style('good')[1], 'new ways, or the answer')]
    out = []
    for e in trace(amount, coins):
        k, a = e['kind'], e['a']
        if e['coin'] is not None and e['coin'] not in out:
            out.append(e['coin'])
        st = {(0, c): 'plain' if v else 'muted' for c, v in enumerate(e['ways'])}
        links, rings = [], []
        if k == 'start':
            st[(0, 0)] = 'good'
        elif k == 'add':
            left, got = a - e['coin'], e['ways'][a] - e['was']
            st[(0, left)] = 'window' if got else 'bad'
            st[(0, a)] = 'active'
            rings = [((0, a), ACTIVE)]
            links = [dict(src=(0, left), dst=(0, a), lift=-44, label=f'+{got}', cross=not got, color=style('good')[1])]
        elif k == 'done':
            st[(0, a)] = 'good'
        cap, sub, hold = words(e, notes)
        table = DPTableView([e['ways']], row_labels=['ways'], col_labels=[str(c) for c in range(amount + 1)],
                            styles=st, links=links, rings=rings, max_cell=62, gap=6)
        chips = ChipsView([(str(c), 'active' if c == e['coin'] else 'good' if c in out else 'muted') for c in coins],
                          title='coins brought out', size=17)
        old = len(e['hands']) - e['new']
        rows = [('+'.join(map(str, h)) or 'nothing', 'new' if i >= old and k == 'add' else 'had it' if k == 'add' else '',
                 'good' if (i >= old and k == 'add') or k == 'done' else None) for i, h in enumerate(e['hands'])]
        title = f'Ways to pay {a}' if a is not None else 'Ways'
        sc.frame([table, chips], cap, sub, hold,
                 side=MapView(rows, title, headers=('coins', ''), empty=f"bringing out the {e['coin']}s" if k == 'coin' else 'none yet'),
                 legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for amount, coins, want in ((AMOUNT, COINS, 4), (3, [2], 0), (10, [10], 1)):
        assert plain_solution(amount, coins) == want
    for wrong in (loops_swapped, walk_down):                    # both pass samples 2 and 3 and fail sample 1
        assert wrong(3, [2]) == 0 and wrong(10, [10]) == 1
    assert loops_swapped(AMOUNT, COINS) == 9 and walk_down(AMOUNT, COINS) == 1
    assert plain_solution(*HARD1) == 5 and loops_swapped(*HARD1) == 15
    assert plain_solution(*HARD2) == 4 and walk_down(*HARD2) == 1
    return [
        (build(*HARD1, 'Hard example: amount 7, coins 1, 3 and 4. The same coins in another order is not a new way. Answer 5.', NOTES1),
         "The two loops can't be swapped. With amounts on the outside, as in Coin Change, every order of the same coins is "
         "counted and this answers 15. The answer is 5."),
        (build(*HARD2, 'Hard example: amount 10, coins 2, 3 and 5. The best-hidden ways use a coin twice. Answer 4.', NOTES2),
         "The direction of the inner loop matters. Walking from the top amount down uses each kind of coin at most once, "
         "so this answers 1. The answer is 4."),
    ]


def main():
    args = cli()
    sc = build(AMOUNT, COINS, 'amount = 5, coins = [1, 2, 5]. Count the handfuls, not the orders.', MAIN_NOTES)
    finish(sc, 518, "Watch the 2s come out: each new way is a finished way to pay two less, with a 2 on top, so 2+1 is counted and 1+2 never is.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
