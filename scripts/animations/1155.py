#!/usr/bin/env python3
"""#1155 Number of Dice Rolls With Target Sum: add one die at a time, and pass the ways on to larger sums.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import product
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MOD = 10**9 + 7
MAIN = (2, 6, 7)                                                 # LeetCode example 2
SAMPLES = [((1, 6, 3), 1), (MAIN, 6)]

# Hard example (interactive page only). The first attempt passes LeetCode's first two examples.
# Notes are keyed by (kind, die, sum) and hold the frame.
# It stops as soon as the target is reached, even if some dice haven't been rolled.
HARD = (3, 3, 5)
NOTES = {
    ('start',): "The question that matters here: two dice can already make 5. Does that count? It doesn't.",
    ('row', 2): "With two dice, there are 2 ways to make 5: 2 + 3 and 3 + 2. But the third die hasn't been rolled yet.",
    ('drop', 3, 5): "The smallest face is 1, so the third die always adds something. These 2 ways end up above 5, and they're gone.",
    ('done',): "Stop as soon as you reach 5, and you'd count the 2 ways with two dice as well. That makes 8.",
}


def by_rolling(n, k, target):
    """The slow, certain answer: roll everything there is."""
    return sum(sum(roll) == target for roll in product(range(1, k + 1), repeat=n)) % MOD


def stop_at_target(n, k, target):
    """The first attempt: reaching the target is enough, no matter how many dice are left."""
    if target == 0:
        return 1
    if n == 0:
        return 0
    return sum(stop_at_target(n - 1, k, target - f) for f in range(1, min(k, target) + 1)) % MOD


def trace(n, k, target):
    events = []
    want = by_rolling(n, k, target)
    st = dict(rows=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, rows=[r[:] for r in st['rows']], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numRollsToTarget(self, n, k, target):
            MOD = 10**9 + 7
            dp = [0] * (target + 1)
            dp[0] = 1
            st['rows'].append(dp)                               # display only
            rec('start')
            for _ in range(n):
                die = len(st['rows'])                           # display only
                nxt = [0] * (target + 1)
                st['rows'].append(nxt)                          # display only
                for s in range(target + 1):
                    if not dp[s]: continue
                    to = []                                     # display only
                    for f in range(1, k + 1):
                        if s + f <= target:
                            nxt[s + f] = (nxt[s + f] + dp[s]) % MOD
                            to.append(s + f)                    # display only
                            rec('push', die=die, s=s, f=f, ways=dp[s], to=list(to), last=f == k or s + f == target)
                    if not to:                                  # display only
                        rec('drop', die=die, s=s, ways=dp[s])
                dp = nxt
                if die < n:                                     # display only
                    rec('row', die=die)
            try:                                                # so the step is tied to the return line
                return dp[target]
            finally:
                rec('done')

    assert Solution().numRollsToTarget(n, k, target) == want
    return events


def ways(x):
    return f'{x} way' + ('' if x == 1 else 's')


def dice(x):
    return ('No dice', 'One die', 'Two dice', 'Three dice')[x]


def words(e, n, k, target):
    kind = e['kind']
    if kind == 'start':
        return ("Before the first roll, the sum is 0, and there's one way to have that: roll nothing.",
                f"Each row is one more die. The faces go from 1 to {k}, and we want {target} after {n} dice.", KEY)
    if kind == 'done':
        return (f"{'Both' if n == 2 else f'All {n}'} dice are rolled. There are {ways(e['rows'][-1][target])} to get {target}.",
                "We never wrote down a single full roll. We only counted, one die at a time.", END)
    die = e['die']
    if kind == 'row':
        row = e['rows'][-1]
        got = [s for s in range(target + 1) if row[s]]
        return (f"{dice(die)}: every sum from {got[0]} to {got[-1]} has its count. Now this row is all we need.",
                "The new row starts with zeros again, because every die must be rolled." if die == 1 else '', KEY if die == 1 else STEP)
    s, w = e['s'], e['ways']
    if kind == 'drop':
        return f"The {ways(w)} to have {s} can't go on. Any face would take the sum past {target}.", '', KEY
    here = 'Start from 0' if die == 1 else f"There {'is' if w == 1 else 'are'} {ways(w)} to have {s} so far"
    if not e['last'] or len(e['to']) == 1:
        x = e['to'][-1]
        return (f"{here}. Roll a {e['f']}, and the sum is {x}. Now {x} has {ways(e['rows'][-1][x])}.",
                f"And that's the target. After {s}, only a {e['f']} can do it." if x == target and die == n else '', 1.2)
    a, b = e['to'][0], e['to'][-1]
    return (f"{here}. The next die takes it to {f'{a} or {b}' if b == a + 1 else f'any sum from {a} to {b}'}, so each of them gets {w} more.",
            f"One of them is the target. {target} has {ways(e['rows'][-1][target])} now." if b == target and die == n else
            '' if b < target or e['f'] == k else f"Larger faces would go past {target}, so we leave them out.", 1.7)


def build(run, subtitle, notes=None, one_by_one=()):
    n, k, target = run
    sc = Scene('#1155 Number of Dice Rolls With Target Sum', subtitle, side_width=250)
    legend = [(ACTIVE, 'passes its ways on'), (style('window')[1], 'gets them'), (style('good')[1], 'the target')]
    into = []
    for e in trace(*run):
        kind = e['kind']
        if kind == 'push' and e['s'] + e['f'] == target and e['die'] == n:
            into.append((f"{e['s']} + {e['f']}", ways(e['ways'])))
        if kind == 'push' and not e['last'] and (e['die'], e['s']) not in one_by_one:
            continue                                            # show all faces from this sum in one frame
        rows = e['rows'] + [[None] * (target + 1)] * (n + 1 - len(e['rows']))
        now = len(e['rows']) - 1
        looks = {(r, c): 'muted' for r in range(max(0, now - 1)) for c in range(target + 1)}
        arrows = []
        if kind in ('push', 'drop'):
            looks[now - 1, e['s']] = 'active' if kind == 'push' else 'bad'
        if kind == 'push':
            show = e['to'] if e['last'] or (e['die'], e['s']) not in one_by_one else e['to'][-1:]
            arrows = [((now - 1, e['s']), (now, x)) for x in show]
            looks.update({(now, x): 'good' if x == target and now == n else 'window' for x in show})
        if kind == 'row':
            looks.update({(now, c): 'window' for c in range(target + 1) if e['rows'][now][c]})
        if kind == 'done':
            looks[now, target] = 'good'
        cap, sub, hold = words(e, n, k, target)
        note = (notes or {}).get((kind, *[e[x] for x in ('die', 's') if x in e]))
        if note:
            sub, hold = note, max(hold, KEY)
        table = TableView(rows, row_labels=[f'{d} dice' if d != 1 else '1 die' for d in range(n + 1)],
                          col_labels=[str(c) for c in range(target + 1)], styles=looks, arrows=arrows, title='Ways to have each sum')
        sc.frame([table], cap, sub, hold, legend=legend,
                 side=MapView([(*r, 'good') for r in into] if kind == 'done' else into, f'Reaching {target}', headers=('sum + last die', 'adds'), empty='(not yet)'))
    return sc


def hard():
    """A harder input for the interactive page (scripts/motion_build.py)."""
    for x, want in SAMPLES:                                     # the first attempt passes these two
        assert by_rolling(*x) == stop_at_target(*x) == want
    assert by_rolling(*HARD) == 6 and stop_at_target(*HARD) == 8
    return (build(HARD, 'Hard example: n = 3, k = 3, target = 5. Two dice can get there too early. Answer: 6.', NOTES),
            "Subtract each face from the target, and count one way as soon as nothing is left. That passes LeetCode's first two examples. "
            "But here two dice can make 5, while the third is still in your hand. You'd count those 2 ways as well, and return 8. All the dice have to be rolled, so it's 6.")


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: n = 2, k = 6, target = 7', one_by_one={(1, 0), (2, 1)})
    finish(sc, 1155, "Watch the second die: each sum in the row above hands its number of ways down to the sums it can reach.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
