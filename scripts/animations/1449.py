#!/usr/bin/env python3
"""#1449 Form Largest Integer With Digits That Add up to Target: first the length, then the digits.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from functools import lru_cache
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([4, 3, 2, 5, 6, 7, 2, 5, 5], 9)                          # LeetCode example 1
SAMPLES = [(MAIN, '7772'), (([7, 6, 5, 5, 5, 6, 8, 7, 8], 12), '85'), (([2, 4, 6, 2, 4, 6, 4, 4, 4], 5), '0')]

# Hard example (interactive page only). The first attempt passes all three of LeetCode's examples.
# Notes are keyed by (kind, amount), or by 'start' / 'done', and hold the frame.
# Buy the cheapest digit that still works out, again and again, and sort the digits at the end.
HARD = ([9, 5, 9, 9, 3, 9, 4, 9, 9], 8)
NOTES = {
    'start': "Cheap digits make a long number. So should we simply buy the cheapest one, digit 5, whenever we can?",
    ('fill', 8): "Two digits either way. The digit 5 is the cheapest, but it forces a 2 next to it.",
    ('pick', 8): "A 7 costs more than a 5. But two of them fit exactly.",
    'done': "Buy the cheapest digit first, and you'd get a 5 and a 2. You'd return 52.",
}


def by_trying(cost, target):
    """The slow, certain answer: compare all numbers that cost exactly the target, as numbers."""
    @lru_cache(None)
    def best(left):
        if left == 0:
            return ''
        found = [str(d + 1) + rest for d in range(9) if cost[d] <= left for rest in [best(left - cost[d])] if rest is not None]
        return max(found, key=int, default=None)
    return best(target) or '0'


def cheapest_first(cost, target):
    """The first attempt: the cheapest digit that still lets us hit the target, again and again. Sorted at the end."""
    @lru_cache(None)
    def possible(left):
        return left == 0 or any(c <= left and possible(left - c) for c in cost)
    if not possible(target):
        return '0'
    out = []
    while target:
        d = min((d for d in range(9) if cost[d] <= target and possible(target - cost[d])), key=lambda d: (cost[d], -d))
        out.append(str(d + 1))
        target -= cost[d]
    return ''.join(sorted(out, reverse=True))


def trace(cost, target):
    events, st = [], dict(dp=[], number='')

    def rec(kind, **kw):
        events.append(dict(kind=kind, dp=list(st['dp']), number=st['number'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def largestNumber(self, cost: list[int], target: int) -> str:
            NEG_INF = float('-inf')
            dp = [NEG_INF] * (target + 1)
            dp[0] = 0
            st['dp'] = dp                                       # display only
            rec('start')

            for t in range(1, target + 1):
                for d in range(9):
                    if cost[d] <= t and dp[t - cost[d]] != NEG_INF:
                        dp[t] = max(dp[t], dp[t - cost[d]] + 1)
                rec('fill', t=t)

            if dp[target] < 0:
                return "0"

            result = []
            remaining = target
            while remaining > 0:
                for d in range(8, -1, -1):
                    if cost[d] <= remaining and dp[remaining - cost[d]] == dp[remaining] - 1:
                        result.append(str(d + 1))
                        st['number'] = ''.join(result)          # display only
                        rec('pick', t=remaining, d=d)
                        remaining -= cost[d]
                        break

            try:                                                # so the step is tied to the return line
                return ''.join(result)
            finally:
                rec('done')

    assert Solution().largestNumber(cost, target) == by_trying(cost, target)
    return events


NO = float('-inf')


def digits(v):
    return f"{v} digit{'' if v == 1 else 's'}"


def words(e, cost, target, note, seen):
    kind, dp = e['kind'], e['dp']
    first = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return (f"Each digit has a price. Paint the largest number that costs exactly {target}.",
                note or "A longer number is always larger. So first find out how many digits we can get.", KEY if note else 3.0)
    if kind == 'done':
        return f"Nothing is left, so the number is finished: {e['number']}.", note or "First the length, then the largest digits. In that order.", END
    t = e['t']
    if kind == 'fill':
        if dp[t] == NO:
            return f"Exactly {t}: no digit works out, so it's impossible.", note or ("Mark it with a dash. Impossible isn't the same as 0 digits." if 'no' not in seen and not seen.add('no') else ''), KEY if note else 1.9
        c = min((c for c in cost if c <= t and dp[t - c] == dp[t] - 1))
        rest = f"With {t - c} left, we know the best: {digits(dp[t - c])}." if t - c else "Then nothing is left."
        return (f"Exactly {t}: pay {c} for one digit. {rest} So {dp[t]} in all.",
                note or ("That's the length of our number. Now find out which digits." if t == target else ''), KEY if note or t == target else 1.7)
    d = e['d']
    left = t - cost[d]
    bigger = [x for x in range(8, d, -1) if cost[x] <= t]
    if bigger:
        x = bigger[0]
        l2 = t - cost[x]
        if l2 == 0:
            why = f"A {x + 1} would use up everything, and the number would be too short. "
        else:
            why = f"A {x + 1} would leave {l2}, and that's {'impossible' if dp[l2] == NO else 'only ' + digits(dp[l2]) + ' more'}. "
    else:
        why = f"A {d + 1} is the largest we can afford. "
    then = f"{'It' if not bigger else f'A {d + 1}'} leaves {left}, enough for {digits(dp[left])}." if left else f"{'It' if not bigger else f'A {d + 1}'} fits exactly."
    return (f"{t} left, {digits(dp[t])} to go. {why}{then}",
            note or ("Go through the digits from 9 down, and take the first one that keeps the full length." if first else ''), KEY if note or first else 2.0)


def build(case, subtitle, notes=None):
    cost, target = case
    sc = Scene('#1449 Largest Integer That Costs Exactly the Target', subtitle, side_width=280)
    legend = [(ACTIVE, 'this amount'), (style('window')[1], 'can come before it'), (style('good')[1], 'chosen'), (style('muted')[1], 'too expensive')]
    seen = set()
    for e in trace(*case):
        kind, dp = e['kind'], e['dp']
        note = (notes or {}).get((kind, e['t']) if 't' in e else kind, '')
        prices, looks, rows, title, heads = {}, {(0, 0): 'good'} if kind == 'start' else {}, [], 'Known so far', ('', '')
        known = e['t'] if kind == 'fill' else 0 if kind == 'start' else target
        if kind == 'start':
            rows = [('cost 0', '0 digits', 'good')]
        if 't' in e:
            t = e['t']
            prices = {(0, d): 'muted' for d in range(9) if cost[d] > t}
            looks[(0, t)] = 'active'
        if kind == 'fill':
            title, heads = f'Exactly {t}', ('one digit', 'length')
            for c in sorted({c for c in cost if c <= t}):
                if dp[t - c] != NO:
                    same = ', '.join(str(d + 1) for d in range(9) if cost[d] == c)
                    best = dp[t - c] == dp[t] - 1
                    rows.append((same, f'{dp[t - c]} + 1 = {dp[t - c] + 1}', 'good' if best else 'muted'))
                    looks[(0, t - c)] = 'window'
                    if best:
                        prices.update({(0, d): 'good' for d in range(9) if cost[d] == c})
            rows = rows or [('none', 'impossible', 'bad')]
        if kind == 'pick':
            title, heads = f'From 9 down: need {dp[t] - 1} more', ('digit', 'then')
            for d in range(8, e['d'] - 1, -1):
                if cost[d] <= t:
                    v = dp[t - cost[d]]
                    rows.append((str(d + 1), 'impossible' if v == NO else f'{v} more', 'good' if d == e['d'] else 'muted'))
            prices[(0, e['d'])] = 'good'
            looks[(0, t - cost[e['d']])] = 'good'
        if kind == 'done':
            title, heads = 'The receipt', ('digit', 'costs')
            rows = [(ch, str(cost[int(ch) - 1]), 'good') for ch in e['number']] + [('together', str(target))]
            prices = {(0, int(ch) - 1): 'good' for ch in e['number']}
        cap, sub, hold = words(e, cost, target, note, seen)
        sc.frame([DPTableView([cost], row_labels=['cost'], col_labels=[str(d) for d in range(1, 10)], styles=prices, max_cell=44, gap=5, title='What each digit costs'),
                  DPTableView([['-' if v == NO else v for v in dp[:known + 1]] + [None] * (target - known)], row_labels=['most'], col_labels=[str(x) for x in range(target + 1)],
                              styles=looks, max_cell=44, gap=5, title='The most digits for exactly 0, 1, 2, ...')],
                 cap, sub, hold, side=MapView(rows, title, headers=heads, empty=''), counters={'number': e['number'] or '-'}, legend=legend)
    return sc


def hard():
    """A harder input for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # the first attempt passes LeetCode's examples
        assert by_trying(*case) == cheapest_first(*case) == want
    assert by_trying(*HARD) == '77' and cheapest_first(*HARD) == '52'
    return (build(HARD, 'Hard example: digits 5, 7 and 2 cost 3, 4 and 5, all others 9. Target 8. Answer: 77.', NOTES),
            "Buy the cheapest digit that still works out, again and again, and sort the digits at the end. That passes all three of LeetCode's examples. "
            "Here, the 5 is the cheapest, and after it only a 2 fits. You'd return 52. Two 7s cost just as much together, and 77 is larger.")


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: cost = [4,3,2,5,6,7,2,5,5], target = 9')
    finish(sc, 1449, "Watch the first pick: a 9 is affordable, but it would make the number shorter. The 7 is the largest digit that keeps all four places.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
