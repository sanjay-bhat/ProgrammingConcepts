#!/usr/bin/env python3
"""#1230 Toss Strange Coins: one list for the number of heads, updated from the right.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'                                        # LeetCode's two examples ask for 1 head and for 0, which shows too little
MAIN = ([0.5, 0.2, 0.9], 2)
SAMPLES = [(([0.4], 1), 0.4), (([0.5] * 5, 0), 0.03125)]         # LeetCode's examples

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by the kind of step or by (coin, heads), and hold the frame.
# 1) The list updated from left to right.
HARD_ORDER = ([0.5, 0.5, 0.5, 0.5], 3)
NOTES_ORDER = {
    'start': 'These coins are fair. So if something goes wrong here, it has nothing to do with strange coins.',
    (1, 3): 'After one coin, 3 heads are impossible, and the list says so. From left to right, this entry would now be 0.125.',
    (2, 2): "dp[1] still says 0.5, as it did before this coin. It's the last one that gets changed.",
    'done': 'From left to right, each coin counts several times, and you would return 0.3125.',
}
# 2) The formula for equal coins, with the average probability.
HARD_AVERAGE = ([1, 1, 0, 0], 2)
NOTES_AVERAGE = {
    'start': 'Two coins always show heads, and two never do. The average is one half. So do they behave like four fair coins?',
    (2, 2): "After two coins, 2 heads are certain. There's no luck in this at all.",
    (4, 2): 'The last two coins always show tails, so they change nothing.',
    'done': 'The formula for four fair coins would say 6 times 0.0625, and that is 0.375.',
}


def by_listing(prob, target):
    """The slow, certain answer: every combination of heads and tails."""
    return sum(math.prod(p if h else 1 - p for p, h in zip(prob, way))
               for way in itertools.product((0, 1), repeat=len(prob)) if sum(way) == target)


def left_to_right(prob, target):
    dp = [1.0] + [0.0] * target
    for p in prob:
        for j in range(1, target + 1):
            dp[j] = dp[j - 1] * p + dp[j] * (1 - p)
        dp[0] *= 1 - p
    return dp[target]


def with_average(prob, target):
    n, p = len(prob), sum(prob) / len(prob)
    return math.comb(n, target) * p ** target * (1 - p) ** (n - target)


def trace(prob, target):
    events = []
    dp, coin = [], 0

    def rec(kind, **kw):
        events.append(dict(kind=kind, dp=dp[:], coin=coin, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def probabilityOfHeads(self, prob, target):
            nonlocal dp, coin                                    # display only
            dp = [0.0] * (target + 1)
            dp[0] = 1.0
            rec('start')
            for p in prob:
                coin += 1                                        # display only
                rec('coin', p=p)
                for j in range(min(target, len(prob)), 0, -1):
                    old = dp[j - 1], dp[j]                       # display only
                    dp[j] = dp[j - 1] * p + dp[j] * (1 - p)
                    rec('heads', p=p, j=j, old=old)
                old = dp[0]                                      # display only
                dp[0] *= (1 - p)
                rec('none', p=p, j=0, old=(None, old))
            try:                                                 # so the step is tied to the return line
                return dp[target]
            finally:
                rec('done')

    assert abs(Solution().probabilityOfHeads(prob, target) - by_listing(prob, target)) < 1e-12
    return events


def num(x):
    return f'{x:.6g}'


def heads(j):
    return {0: 'no heads', 1: '1 head'}.get(j, f'{j} heads')


def words(e, target, note):
    k = e['kind']
    if k == 'start':
        return ('Before the first toss, no heads is certain. So dp[0] is 1, and everything else is 0.',
                note or f'We want to know how likely exactly {heads(target)} are.', KEY if note else STEP)
    if k == 'done':
        return f"All the coins are tossed. The chance of exactly {heads(target)} is {num(e['dp'][target])}.", note, END
    p, c = e['p'], e['coin']
    if k == 'coin':
        return (f'Coin {c} shows heads with a chance of {num(p)}, and tails with {num(1 - p)}.',
                'We go through the list from right to left.' if c == 1 else '', 1.2)
    if k == 'none':
        return (f'No heads: that takes tails again. {num(e["old"][1])} times {num(1 - p)} is {num(e["dp"][0])}.',
                'This entry comes last, because the one beside it still needed the old value.' if c == 1 else '', 1.2)
    j, (a, b) = e['j'], e['old']
    cap = f'{heads(j).capitalize()}: {heads(j - 1)} before and heads now, or {heads(j)} before and tails now.'
    sub = f'{num(a)} times {num(p)}, plus {num(b)} times {num(1 - p)}. Together, that is {num(e["dp"][j])}.'
    if note:
        return cap, note, KEY
    if c == 2 and j == target:
        sub = f'dp[{j - 1}] still holds its old value, {num(a)}, because we started on the right. The result is {num(e["dp"][j])}.'
    return cap, sub, KEY if c == 2 and j == target or c == 3 and j == target else STEP


def build(run, subtitle, notes=None):
    prob, target = run
    sc = Scene('#1230 Toss Strange Coins: one coin at a time', subtitle, side_width=250)
    legend = [(ACTIVE, 'being updated'), (style('window')[1], 'read for it'), (style('good')[1], 'done for this coin')]
    before = None
    for e in trace(prob, target):
        k, c = e['kind'], e['coin']
        if k in ('start', 'coin'):
            before = e['dp']
        key = (c, e['j']) if 'j' in e else k
        cap, sub, hold = words(e, target, (notes or {}).get(key, ''))
        coins = {i: 'muted' if i < c - 1 or k == 'done' else 'active' if i == c - 1 else 'plain' for i in range(len(prob))}
        looks, links, line = {}, [], ' '
        if 'j' in e:
            j, p = e['j'], e['p']
            looks = {(0, x): 'good' for x in range(j + 1, target + 1)}
            looks[0, j] = 'active'
            if j:
                looks[0, j - 1] = 'window'
                links = [dict(src=(0, j - 1), dst=(0, j), lift=-46, label=f'heads: × {num(p)}')]
                line = f'dp[{j}] = {num(e["old"][0])} × {num(p)} + {num(e["old"][1])} × {num(1 - p)} = {num(e["dp"][j])}'
            else:
                line = f'dp[0] = {num(e["old"][1])} × {num(1 - p)} = {num(e["dp"][0])}'
        if k == 'done':
            looks = {(0, target): 'good'}
        views = [ArrayView([num(p) for p in prob], coins, title='coins', cell=58), TextView([' '], size=8),
                 DPTableView([[num(x) for x in e['dp']]], col_labels=[heads(j) for j in range(target + 1)], styles=looks, links=links,
                             max_cell=88, font=19, gap=34),
                 TextView([line], size=18)]
        rows = [(heads(j), num(x)) for j, x in enumerate(before)]
        sc.frame(views, cap, sub, hold, side=MapView(rows, 'Before this coin', headers=('exactly', 'chance')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for run, want in SAMPLES:                                    # both first attempts pass LeetCode's examples
        for f in (by_listing, left_to_right, with_average):
            assert abs(f(*run) - want) < 1e-9
    assert by_listing(*HARD_ORDER) == 0.25 and left_to_right(*HARD_ORDER) == 0.3125
    assert left_to_right([0.5], 3) == 0.125
    assert by_listing(*HARD_AVERAGE) == 1 and with_average(*HARD_AVERAGE) == 0.375
    return [
        (build(HARD_ORDER, 'Hard example: prob = [0.5, 0.5, 0.5, 0.5], target = 3. Answer: 0.25.', NOTES_ORDER),
         "Update the list from left to right, as you'd write any loop. Both of LeetCode's examples come out right, because they ask for 1 head from a single coin, and for no heads at all. "
         "But each entry then reads a neighbor that this coin has already changed. So the same coin counts several times, and you'd return 0.3125, not 0.25."),
        (build(HARD_AVERAGE, 'Hard example: prob = [1, 1, 0, 0], target = 2. Answer: 1.', NOTES_AVERAGE),
         "Take the average of all the coins, and use the well-known formula for equal ones. That passes both examples, because their coins are all equal. "
         "Here the average is one half, but nothing is left to chance: it's 2 heads every time. The formula says 0.375, and the right answer is 1."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'prob = [0.5, 0.2, 0.9], target = 2: how likely are exactly 2 heads?')
    finish(sc, 1230, "Watch the second coin: 2 heads are computed first, while the entry for 1 head still has its value from before this coin.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
