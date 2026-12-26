#!/usr/bin/env python3
"""#312 Burst Balloons: choose which balloon bursts LAST, so the two sides never touch.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

NUMS = [3, 1, 5, 8]                                       # LeetCode example 1: 167
SAMPLES = [(NUMS, 167), ([1, 5], 10)]

# Notes are keyed by (left, right, last), replace the second caption line and hold the frame.
MAIN_NOTES = {
    (1, 4, 3): "By the time the 5 goes, the 1 is gone. So the 5 really does stand between the 3 and the 8.",
    (0, 4, 1): "The 8 is still standing here, as a wall. Everything cleared so far has been able to use it.",
    (0, 5, 4): "The 8 earns only 8 at the very end. But by staying until last, it made everything before it worth more.",
    'done': "Choosing the last balloon keeps the two sides apart, so each side could be solved on its own.",
}
# Hard examples (interactive page only), each breaking a plausible first attempt.
# 1) Always burst the smallest balloon that has two neighbours. Passes both samples.
HARD1 = [1, 2, 3, 4, 5]
NOTES1 = {
    (3, 5, 4): "Sixty coins for one balloon. The 4 has to go while both the 3 and the 5 are still there.",
    (2, 5, 3): "The 3 goes after the 4. Bursting the smallest one first would do it the other way round.",
    (1, 5, 4): "This is what the smallest-first rule does: clear out the 2 and the 3, then burst the 4 beside the 1.",
    (0, 6, 5): "The 5 stays until the end, and everything else was cleared beside it.",
    'done': "Always bursting the smallest inner balloon starts with the 2 and ends at 48.",
}
# 2) Split at the balloon that bursts FIRST and treat the two sides as separate.
HARD2 = [2, 4, 6, 3, 1]
NOTES2 = {
    (1, 3, 2): "To earn this 48, the 2 and the 6 must both still be standing when the 4 goes.",
    (2, 4, 3): "And to earn this 72, the 4 must still be standing when the 6 goes. We can't have both.",
    (1, 4, 2): "This is what the 4 is worth once the 6 is gone: 2 times 4 times 3. Splitting at the first burst would still count it as 48.",
    (0, 6, 4): "The 3 waits until the end. It earns little, but everything before it was cleared beside a 3 and not beside a 1.",
    'done': "Splitting at the first balloon answers 149. It pays every balloon as if its first neighbours were still there.",
}


def plain_solution(nums):
    """The notebook's solution, to cross-check the traced run."""
    balloons = [1] + nums + [1]
    n = len(balloons)
    best = [[0] * n for _ in range(n)]
    for width in range(2, n):
        for left in range(n - width):
            right = left + width
            for last in range(left + 1, right):
                coins = best[left][last] + balloons[left] * balloons[last] * balloons[right] + best[last][right]
                best[left][right] = max(best[left][right], coins)
    return best[0][n - 1]


def smallest_inner_first(nums):
    """First attempt 1: burst the smallest balloon with two neighbours; at the end, the smaller of the last two."""
    row, total = list(nums), 0
    while row:
        inner = range(1, len(row) - 1) if len(row) > 2 else range(len(row))
        i = min(inner, key=lambda i: row[i])
        total += (row[i - 1] if i else 1) * row[i] * (row[i + 1] if i + 1 < len(row) else 1)
        row.pop(i)
    return total


def split_at_first(nums):
    """First attempt 2: choose the FIRST balloon, then solve its left and its right as if they never touched."""
    b = [1] + nums + [1]

    def go(lo, hi):
        return max((b[k - 1] * b[k] * b[k + 1] + go(lo, k - 1) + go(k + 1, hi) for k in range(lo, hi + 1)), default=0)
    return go(1, len(nums))


def trace(nums):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxCoins(self, nums: list[int]) -> int:
            balloons = [1] + nums + [1]
            n = len(balloons)
            best = [[0] * n for _ in range(n)]
            rec('start', best=[r[:] for r in best], left=0, right=n - 1, last=None)
            for width in range(2, n):
                for left in range(n - width):
                    right = left + width
                    was = None                                 # display only
                    for last in range(left + 1, right):
                        coins = best[left][last] + balloons[left] * balloons[last] * balloons[right] + best[last][right]
                        best[left][right] = max(best[left][right], coins)
                        rec('try', best=[r[:] for r in best], left=left, right=right, last=last, coins=coins, was=was)
                        was = best[left][right]                # display only
            rec('done', best=[r[:] for r in best], left=0, right=n - 1, last=None)
            return best[0][n - 1]

    assert Solution().maxCoins(nums) == plain_solution(nums)
    return events


def best_order(b, best):
    """One best order, read back from the finished table: left side, right side, then the last balloon."""
    def go(l, r):
        if r - l < 2:
            return []
        k = next(k for k in range(l + 1, r) if best[l][k] + b[l] * b[k] * b[r] + best[k][r] == best[l][r])
        return go(l, k) + go(k, r) + [k]
    return go(0, len(b) - 1)


def name(b, i):
    """The extra 1s are called edges, so they can't be mixed up with a real balloon that has a 1 on it."""
    return 'the left edge' if i == 0 else 'the right edge' if i == len(b) - 1 else f'the {b[i]}'


def words(e, b, notes):
    k = e['kind']
    if k == 'start':
        return ("Put an extra 1 at each edge. Those two never burst.",
                "For every pair of walls, we'll find the most coins from the balloons between them, narrow stretches first.", STEP)
    if k == 'done':
        order = best_order(b, e['best'])
        return (f"The most coins is {e['best'][0][-1]}. Burst the {', the '.join(str(b[x]) for x in order[:-1])}, and last the {b[order[-1]]}.", notes['done'], END)
    l, r, m = e['left'], e['right'], e['last']
    pay = b[l] * b[m] * b[r]
    note = notes.get((l, r, m), '')
    where = f"Between {name(b, l)} and {name(b, r)}"
    if r - l == 2:
        cap = f"{where} there's only the {b[m]}. It earns {b[l]} × {b[m]} × {b[r]} = {pay}."
        return cap, note, KEY if note else 1.0
    a, c = e['best'][l][m], e['best'][m][r]
    parts = [str(x) for x in (a, pay, c) if x] or ['0']
    cap = f"{where}, the {b[m]} last: {' + '.join(parts)}{' = ' + str(e['coins']) if len(parts) > 1 else ' coins'}. "
    cap += ("" if e['was'] is None else f"Better than {e['was']}." if e['coins'] > e['was'] else
            "The same as before." if e['coins'] == e['was'] else f"{e['was']} is still best.")
    return cap.strip(), note, KEY if note else STEP


def build(nums, subtitle, notes):
    evs = trace(nums)
    b = [1] + nums + [1]
    n = len(b)
    sc = Scene('#312 Burst Balloons: which one bursts last?', subtitle, side_width=290, height=680)
    legend = [(style('window')[1], 'walls, still standing'), (ACTIVE, 'bursts last'), (style('good')[1], 'the two sides, already solved')]
    done = set()
    for e in evs:
        k, l, r, m = e['kind'], e['left'], e['right'], e['last']
        if k == 'try':
            done.add((l, r))
        elif k == 'done':
            done |= {(0, n - 1)}
        bs = {x: 'plain' if l < x < r else 'muted' for x in range(n)}
        bs[l] = bs[r] = 'window'
        if m is not None:
            bs[m] = 'active'
        if k == 'done':
            bs = {x: 'good' if 0 < x < n - 1 else 'muted' for x in range(n)}
        cells = [[(e['best'][i][j] if (i, j) in done else '') for j in range(1, n)] for i in range(n - 1)]
        st = {(i, j - 1): 'plain' if (i, j) in done else 'muted' for i in range(n - 1) for j in range(1, n)}
        rings = []
        if k == 'try':
            for i, j in ((l, m), (m, r)):
                if j - i > 1:
                    st[(i, j - 1)] = 'good'
            st[(l, r - 1)] = 'active'
            rings = [((l, r - 1), ACTIVE)]
        elif k == 'done':
            st[(0, n - 2)] = 'good'
        cap, sub, hold = words(e, b, notes)
        if k == 'try':
            rows = [('left side', e['best'][l][m], 'good' if m - l > 1 else None),
                    (f'the {b[m]} itself', f'{b[l]}×{b[m]}×{b[r]} = {b[l] * b[m] * b[r]}', 'active'),
                    ('right side', e['best'][m][r], 'good' if r - m > 1 else None),
                    ('total', e['coins']), ('best so far', e['best'][l][r], 'gold')]
            side = MapView(rows, f'The {b[m]} goes last', headers=('part', 'coins'))
        elif k == 'start':
            side = MapView([], 'Coins', headers=('part', 'coins'), empty='nothing burst yet')
        else:
            row, order, rows = list(range(n)), best_order(b, e['best']), []
            for x in order:
                i = row.index(x)
                p, q = b[row[i - 1]], b[row[i + 1]]
                rows.append((f'burst the {b[x]}', f'{p}×{b[x]}×{q} = {p * b[x] * q}', 'good'))
                row.pop(i)
            side = MapView(rows, 'A best order', headers=('', 'coins'))
        sc.frame([ArrayView(b, styles=bs, title='row', indices=False, cell=46),
                  DPTableView(cells, row_labels=['from edge'] + [f'from {v}' for v in nums], col_labels=[f'to {v}' for v in nums] + ['to edge'],
                              styles=st, rings=rings, max_cell=52)],
                 cap, sub, hold, side=side, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:
        assert plain_solution(nums) == smallest_inner_first(nums) == want        # this shortcut passes both samples
    assert [split_at_first(nums) for nums, _ in SAMPLES] == [98, 10]              # this one passes only the second
    assert plain_solution(HARD1) == 110 and smallest_inner_first(HARD1) == 48
    assert plain_solution(HARD2) == 108 and split_at_first(HARD2) == 149
    return [
        (build(HARD1, f'Hard example: nums = {HARD1}. The smallest balloon isn\'t the one to burst first. Answer 110.', NOTES1),
         "Always bursting the smallest balloon that has two neighbours passes both samples. Here it wastes the 4, which is worth 60 "
         "while it stands between the 3 and the 5, and ends at 48. The answer is 110."),
        (build(HARD2, f'Hard example: nums = {HARD2}. Two balloons need each other as neighbours. Answer 108.', NOTES2),
         "Splitting the row at the balloon that bursts first doesn't work, because the two sides touch afterwards. It answers 149 here, "
         "more than anyone can earn. Splitting at the last one gives the right answer, 108."),
    ]


def main():
    args = cli()
    sc = build(NUMS, 'nums = [3, 1, 5, 8]. Bursting one earns its number times the two beside it. Then the gap closes.', MAIN_NOTES)
    finish(sc, 312, "Watch the last step: the 8 earns almost nothing by itself, but because it waited, everything before it was cleared next to an 8.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
