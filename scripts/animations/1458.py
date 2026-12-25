#!/usr/bin/env python3
"""#1458 Max Dot Product of Two Subsequences: pair the two last numbers, or leave one of them out.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([2, 1, -2, 5], [3, 0, -6])                               # LeetCode example 1
SAMPLES = [(MAIN, 18), (([3, -2], [2, -6, 7]), 21), (([-1, -1], [1, 1]), -1)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by ('pair' or 'best', i, j) or by 'start' / 'done', and hold the frame.
# 1) Always adding what came before, even if it's negative.
HARD_FRESH = ([2, 4, -1], [-2, -4, 5])
NOTES_FRESH = {
    'start': "The best product is 4 times 5. Is there anything good to put in front of it?",
    ('pair', 2, 3): "If this pair had to take what came before, it'd be 20 minus 4, so only 16.",
    'done': "Always add what came before, and you'd return 16.",
}
# 2) Only building on the diagonal: numbers that are neighbors in both lists.
HARD_GAP = ([6, -6, 5], [-2, 3, 4])
NOTES_GAP = {
    'start': "Two good pairs are 6 with 3, and 5 with 4. The first list has a -6 in between, the second one has nothing.",
    ('best', 2, 2): "The 18 moves down one row. That's the gap in the first list: the -6 is left out.",
    ('pair', 3, 3): "The 18 waits on the diagonal, and only because it was copied down past the -6.",
    'done': "Without gaps, the best you'd find is -6 times -2 plus 5 times 3, so 27.",
}


def by_trying(a, b):
    """The slow, certain answer: every selection from both lists."""
    return max(sum(x * y for x, y in zip(p, q)) for k in range(1, min(len(a), len(b)) + 1)
               for p in itertools.combinations(a, k) for q in itertools.combinations(b, k))


def always_add(a, b):
    """First attempt 1: pair + prev, without the choice to start fresh."""
    low = float('-inf')
    dp = [[low] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            prev = dp[i - 1][j - 1] if dp[i - 1][j - 1] != low else 0
            dp[i][j] = max(a[i - 1] * b[j - 1] + prev, dp[i - 1][j], dp[i][j - 1])
    return dp[-1][-1]


def no_gaps(a, b):
    """First attempt 2: only the diagonal, so the picked numbers are neighbors."""
    dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    best = float('-inf')
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            dp[i][j] = a[i - 1] * b[j - 1] + max(0, dp[i - 1][j - 1])
            best = max(best, dp[i][j])
    return best


def walk_back(dp, a, b):
    """The pairs of a best solution, read from the finished table: [(i, j, sum before)]."""
    i, j, pairs = len(a), len(b), []
    while i and j:
        if dp[i][j] == dp[i - 1][j]:
            i -= 1
        elif dp[i][j] == dp[i][j - 1]:
            j -= 1
        else:
            pairs.append((i, j))
            if dp[i - 1][j - 1] <= 0:
                break
            i, j = i - 1, j - 1
    return pairs[::-1]


def trace(nums1, nums2):
    events = []
    st = dict(dp=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, dp=[row[:] for row in st['dp']], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxDotProduct(self, nums1: list[int], nums2: list[int]) -> int:
            m, n = len(nums1), len(nums2)
            NEG_INF = float('-inf')
            dp = [[NEG_INF] * (n + 1) for _ in range(m + 1)]
            st['dp'] = dp                                       # display only
            rec('start')

            for i in range(1, m + 1):
                for j in range(1, n + 1):
                    pair = nums1[i - 1] * nums2[j - 1]
                    prev = dp[i - 1][j - 1] if dp[i - 1][j - 1] != NEG_INF else 0
                    rec('pair', i=i, j=j, pair=pair, prev=dp[i - 1][j - 1])
                    dp[i][j] = max(
                        pair + max(0, prev),
                        dp[i - 1][j],
                        dp[i][j - 1],
                    )
                    rec('best', i=i, j=j, pair=pair, prev=dp[i - 1][j - 1])

            try:                                                # so the step is tied to the return line
                return dp[m][n]
            finally:
                rec('done')

    assert Solution().maxDotProduct(nums1, nums2) == by_trying(nums1, nums2)
    return events


def words(e, a, b, note):
    k, low = e['kind'], float('-inf')
    if k == 'start':
        return ("Pick as many numbers from one list as from the other, in order. Then multiply and add up.",
                note or "Each cell gets the best sum for the numbers down to its row and up to its column.", KEY)
    if k == 'done':
        pairs = walk_back(e['dp'], a, b)
        told = ', plus '.join(f'{a[i - 1]} times {b[j - 1]}' for i, j in pairs)
        return f"The last corner has the answer: {e['dp'][-1][-1]}. That's {told}.", note or "The numbers in between were left out.", END
    i, j, pair, prev = e['i'], e['j'], e['pair'], e['prev']
    x, y = a[i - 1], b[j - 1]
    if k == 'pair':
        cap = f"Pair {x} with {y}: that's {pair}."
        if prev == low:
            return cap + " There's nothing in front of them.", note or ("So this pair stands alone." if (i, j) == (1, 1) else ''), KEY if note else 1.1
        if prev <= 0:
            return cap + f" The best sum before them is {prev}, so start fresh.", note or "A sum that isn't positive doesn't help. We may simply not use it.", KEY if note or prev < 0 else 1.6
        return cap + f" The best sum before them is {prev}, so together it's {pair + prev}.", note, KEY if note or pair > 0 else 1.5
    got, new = e['dp'][i][j], pair + max(0, 0 if prev == low else prev)
    up, left = e['dp'][i - 1][j], e['dp'][i][j - 1]
    if up == left == low:
        return f"It's the only choice, so write down {got}.", note, KEY if note else 1.1
    if got == new and got > max(up, left):
        rest = f"Without this pair, we'd have {up if left == low else left if up == low or left >= up else up}."
        return f"{rest} So the pair is better: write down {got}.", note, KEY if note else 1.4
    side = 'above' if up >= left else 'the left'
    who = x if up >= left else y
    how = "It makes no difference if we leave" if got == new else "It's better to leave"
    return f"{how} out the {who}. Copy the {got} from {side}.", note, KEY if note else 1.1


def build(case, subtitle, notes=None):
    a, b = case
    low = float('-inf')
    sc = Scene('#1458 Max Dot Product of Two Subsequences', subtitle, side_width=270)
    legend = [(ACTIVE, 'this cell'), (style('window')[1], 'the sum before the pair'), (style('good')[1], 'where the best sum comes from')]
    for e in trace(a, b):
        k = e['kind']
        note = (notes or {}).get((k, e['i'], e['j']) if 'i' in e else k, '')
        looks, rows = {}, []
        if 'i' in e:
            i, j, pair, prev = e['i'], e['j'], e['pair'], e['prev']
            new, up, left = pair + max(0, prev), e['dp'][i - 1][j], e['dp'][i][j - 1]
            looks[i - 1, j - 1] = 'active'
            if prev != low:
                looks[i - 2, j - 2] = 'window'
            shown = lambda v: 'nothing yet' if v == low else str(v)
            rows = [('pair them', f'{pair} + {prev} = {new}' if prev > 0 else str(new)), (f'without {a[i - 1]}', shown(up)), (f'without {b[j - 1]}', shown(left))]
            if k == 'best':
                got = e['dp'][i][j]
                pick = 0 if got == new and got > max(up, left) else 1 if up >= left else 2
                rows[pick] += ('good',)
                looks[i - 1, j - 1] = 'good'
                if pick:
                    looks.pop((i - 2, j - 2), None)
                    looks[(i - 2, j - 1) if pick == 1 else (i - 1, j - 2)] = 'good'
            else:
                rows[0] += ('active',)
        if k == 'done':
            pairs = walk_back(e['dp'], a, b)
            looks = {(i - 1, j - 1): f'region{t}' for t, (i, j) in enumerate(pairs)}
            rows = [(f'{a[i - 1]} x {b[j - 1]}', str(a[i - 1] * b[j - 1]), f'region{t}') for t, (i, j) in enumerate(pairs)]
        shown = [[None if v == low else v for v in row[1:]] for row in e['dp'][1:]]
        if k == 'pair':
            shown[e['i'] - 1][e['j'] - 1] = '?'
        cap, sub, hold = words(e, a, b, note)
        sc.frame([DPTableView(shown, row_labels=[str(x) for x in a], col_labels=[str(y) for y in b], styles=looks, max_cell=66, gap=8,
                              title='Rows: nums1. Columns: nums2.')], cap, sub, hold,
                 side=MapView(rows, 'The pairs' if k == 'done' else 'Three choices', headers=('', ''), empty='(nothing to choose yet)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_trying(*case) == always_add(*case) == no_gaps(*case) == want
    assert by_trying(*HARD_FRESH) == 20 and always_add(*HARD_FRESH) == 16
    assert by_trying(*HARD_GAP) == 38 and no_gaps(*HARD_GAP) == 27
    return [
        (build(HARD_FRESH, 'Hard example: nums1 = [2,4,-1], nums2 = [-2,-4,5]. Answer: 20.', NOTES_FRESH),
         "Pair the two last numbers and add the best sum from before. That passes all three of LeetCode's examples. Here the good pair is 4 with 5, and "
         "everything in front of it is negative. If you have to add it, you return 16. If you may start fresh, it's 20."),
        (build(HARD_GAP, 'Hard example: nums1 = [6,-6,5], nums2 = [-2,3,4]. Answer: 38.', NOTES_GAP),
         "Only build on the pair right before, one step up and one to the left. That passes all three examples too. Here, a number has to be left out in only one "
         "of the lists. Without gaps, you'd return 27. The answer is 38."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums1 = [2,1,-2,5], nums2 = [3,0,-6]')
    finish(sc, 1458, "Watch the -2 meet the -6: their 12 can be added to the 6 that waits one step up and to the left.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
