#!/usr/bin/env python3
"""#322 Coin Change: the fewest coins for an amount is one last coin on top of a smaller answer.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

COINS, AMOUNT = [1, 2, 5], 11                             # LeetCode example 1: 3
SAMPLES = [(COINS, AMOUNT, 3), ([2], 3, -1), ([1], 0, 0)]
MAIN_NOTES = {
    'start': "Every other amount starts with a ×, which means nobody has found a way to pay it yet.",
    (5, 5): "A 5 leaves nothing to pay, and paying nothing took 0 coins. One coin beats three.",
    (11, 1): "Paying 10 took two 5s, and we already know that's the best way. So 11 is three coins, unless the 2 or the 5 can beat it.",
    'done': "Every box was built from a finished box to its left, plus one coin.",
}

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# Notes are keyed by (amount, coin), replace the second caption line and hold the frame.
# 1) Taking the biggest coin that fits: 6 + 1 + 1 + 1 + 1 instead of 5 + 5.
HARD1 = ([1, 5, 6], 10)
NOTES1 = {
    'start': "Taking the biggest coin first would pay 10 with a 6 and four 1s. Let's see what the table finds.",
    (6, 6): "A single 6 is the best way to pay 6. That's what makes the 6 so tempting later on.",
    (10, 5): "A 5 leaves 5, and that costs a single coin. So two coins are enough.",
    (10, 6): "Here's the trap. A 6 leaves 4, and 4 can only be paid with 1s. That makes five coins.",
    'done': "Biggest coin first answers 5. The biggest coin isn't in the best answer at all.",
}
# 2) Taking the biggest and backing up when stuck, then trusting the first way that works: 6 + 5 + 2 + 2.
HARD2 = ([2, 5, 6], 15)
NOTES2 = {
    'start': "There's no 1-coin here, so some amounts can't be paid. Two 6s and a 2 would leave a 1 with nothing to cover it.",
    (3, 2): "A 2 leaves 1, and 1 is still a ×. Adding a coin to an amount nobody can pay doesn't help.",
    (10, 5): "Two 5s. Biggest first would start with a 6 and need three coins.",
    (15, 5): "Three 5s. This is the only way to pay 15 with three coins.",
    (15, 6): "Starting from the biggest coin and backing up when stuck stops at 6, 5, 2 and 2. That's this route, one coin too many.",
    'done': "The first way that works isn't always the shortest. Backing up from the biggest coin answers 4.",
}


def plain_solution(coins, amount):
    """The notebook's solution, to cross-check the traced run."""
    impossible = amount + 1
    dp = [impossible] * (amount + 1)
    dp[0] = 0
    for a in range(1, amount + 1):
        for coin in coins:
            if coin <= a:
                dp[a] = min(dp[a], dp[a - coin] + 1)
    return dp[amount] if dp[amount] != impossible else -1


def biggest_first(coins, amount):
    """First attempt 1: keep taking the biggest coin that fits."""
    used = 0
    for coin in sorted(coins, reverse=True):
        used += amount // coin
        amount %= coin
    return used if amount == 0 else -1


def back_up_when_stuck(coins, amount):
    """First attempt 2: biggest first, give a coin back when stuck, stop at the first way that works."""
    coins = sorted(coins, reverse=True)

    def go(i, left):
        if left == 0:
            return 0
        if i == len(coins):
            return -1
        for k in range(left // coins[i], -1, -1):
            rest = go(i + 1, left - k * coins[i])
            if rest >= 0:
                return rest + k
        return -1
    return go(0, amount)


def trace(coins, amount):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def coinChange(self, coins: list[int], amount: int) -> int:
            impossible = amount + 1
            dp = [impossible] * (amount + 1)
            dp[0] = 0
            rec('start', dp=dp[:], a=0, tried=[])
            for a in range(1, amount + 1):
                tried = []                                    # display only
                for coin in coins:
                    if coin <= a:
                        before = dp[a]                        # display only
                        dp[a] = min(dp[a], dp[a - coin] + 1)
                        tried.append((coin, dp[a - coin]))    # display only
                        rec('try', dp=dp[:], a=a, coin=coin, before=before, tried=tried[:])
                if not tried:                                 # display only
                    rec('none', dp=dp[:], a=a, tried=[])
            try:                                              # so the step is tied to the return line
                return dp[amount] if dp[amount] != impossible else -1
            finally:
                rec('done', dp=dp[:], a=amount, tried=[], ans=dp[amount] if dp[amount] != impossible else -1)

    assert Solution().coinChange(coins, amount) == plain_solution(coins, amount)
    return events


def coins_used(coins, dp, amount):
    out = []
    while amount:
        coin = next(c for c in sorted(coins, reverse=True) if c <= amount and dp[amount - c] + 1 == dp[amount])
        out.append(coin)
        amount -= coin
    return out


def count(k):
    return f"{k} coin{'' if k == 1 else 's'}"


def words(e, bad):
    k, a = e['kind'], e['a']
    if k == 'start':
        return "Paying 0 takes 0 coins. That's the one answer we know for free.", STEP
    if k == 'none':
        return f"Amount {a}: every coin is too big, so it can't be paid. It keeps its ×.", STEP
    coin, left, best = e['coin'], a - e['coin'], e['dp'][a]
    if e['dp'][left] == bad:
        return f"Amount {a}, last coin {coin}: that leaves {left}, and {left} can't be paid.", QUICK * 2
    total = e['dp'][left] + 1
    cap = f"Amount {a}, last coin {coin}: that leaves {left}, so {e['dp'][left]} plus 1 is {count(total)}."
    if e['before'] == bad:
        return cap + " It's the first way we've found.", 1.0
    if best < e['before']:
        return cap + f" That beats {e['before']}.", STEP
    return cap + (f" No better than {best}." if total > best else " That's a tie."), QUICK * 2


def build(coins, amount, subtitle, notes):
    sc = Scene('#322 Coin Change: one last coin on a smaller answer', subtitle, side_width=250, height=500)
    legend = [(ACTIVE, 'amount being paid'), (style('window')[1], "what's left before the last coin"),
              (style('good')[1], 'new best, or part of the answer')]
    bad = amount + 1
    for e in trace(coins, amount):
        k, a, dp = e['kind'], e['a'], e['dp']
        row = ['×' if v == bad else v for v in dp]
        st = {(0, c): 'muted' if dp[c] == bad else 'plain' for c in range(amount + 1)}
        links = []
        if k == 'start':
            st[(0, 0)] = 'good'
            cap, hold = words(e, bad)
        elif k == 'done':
            c = amount
            if e['ans'] >= 0:
                used = coins_used(coins, dp, amount)
                st[(0, 0)] = 'good'
                for coin in used:
                    st[(0, c)] = 'good'
                    links.append(dict(src=(0, c - coin), dst=(0, c), lift=-44, label=f'+{coin}', color=style('good')[1]))
                    c -= coin
                cap = f"The answer is {count(e['ans'])}: {' + '.join(map(str, used))} makes {amount}."
            else:
                st[(0, amount)] = 'bad'
                cap = f"{amount} can't be paid, so the answer is minus 1."
            hold = END
        else:
            st[(0, a)] = 'active'
            cap, hold = words(e, bad)
            if k == 'try':
                left = a - e['coin']
                dead = dp[left] == bad
                better = dp[a] < e['before']
                st[(0, left)] = 'bad' if dead else 'window'
                if better:
                    st[(0, a)] = 'good'
                links = [dict(src=(0, left), dst=(0, a), lift=-44, label=f"+{e['coin']}", cross=dead,
                              color=style('good')[1] if better else ACTIVE)]
        note = notes.get(k if k in ('start', 'done') else (a, e.get('coin')), '')
        if note and k == 'try':
            hold = KEY
        table = DPTableView([row], row_labels=['dp'], col_labels=[str(c) for c in range(amount + 1)],
                            styles=st, links=links, max_cell=54, rings=[((0, a), ACTIVE)] if k in ('try', 'none') else [])
        rows = []
        for coin in coins:
            hit = [left for c, left in e['tried'] if c == coin]
            if k in ('start', 'done'):
                rows.append((coin, 'any number'))
            elif coin > a:
                rows.append((coin, 'too big', 'muted'))
            elif not hit:
                rows.append((coin, 'next'))
            elif hit[0] == bad:
                rows.append((coin, "can't", 'bad'))
            else:
                rows.append((coin, f'{hit[0]} + 1 = {hit[0] + 1}', 'good' if hit[0] + 1 == dp[a] else None))
        sc.frame([table], cap, note, hold,
                 side=MapView(rows, 'The coins' if k in ('start', 'done') else f'Paying {a}', headers=('last coin', 'coins used')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for coins, amount, want in SAMPLES:                    # both shortcuts pass all three samples
        assert plain_solution(coins, amount) == biggest_first(coins, amount) == back_up_when_stuck(coins, amount) == want
    assert plain_solution(*HARD1) == 2 and biggest_first(*HARD1) == 5
    assert plain_solution(*HARD2) == 3 and back_up_when_stuck(*HARD2) == 4 and biggest_first(*HARD2) == -1
    return [
        (build(*HARD1, 'Hard example: coins 1, 5 and 6, amount 10. The biggest coin is a trap. Answer 2.', NOTES1),
         "The biggest coin is a trap. Taking the biggest coin that fits passes all three samples, but here it pays with a 6 "
         "and four 1s, five coins. The answer is 2."),
        (build(*HARD2, 'Hard example: coins 2, 5 and 6, amount 15. Some amounts can\'t be paid at all. Answer 3.', NOTES2),
         "Biggest first gets stuck here, and giving coins back until something works finds 6, 5, 2 and 2. "
         "That passes all three samples too, but it's one coin too many. The answer is 3."),
    ]


def main():
    args = cli()
    sc = build(COINS, AMOUNT, 'coins = [1, 2, 5], amount = 11. Use each coin as often as you like, and as few coins as you can.', MAIN_NOTES)
    finish(sc, 322, "Watch amount 11: it never thinks about the whole payment, only about three finished boxes to its left, 10, 9 and 6.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
