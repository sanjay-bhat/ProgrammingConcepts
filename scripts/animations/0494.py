#!/usr/bin/env python3
"""#494 Target Sum: pick the numbers that get a plus, and count the ways per sum in one array.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from itertools import product
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 1, 1, 1, 1], 3)                                    # LeetCode example 1
SAMPLES = [MAIN, ([1], 1)]
# Notes are keyed by (position in nums, j) or (position, 'pick') and hold the frame.
NOTES_MAIN = {
    (0, 1): "Take the 1, and you're at 1. The way to 0 was to pick nothing.",
    (1, 2): "Sum 1 still has its old value here. That's why we go from right to left.",
    (4, 4): "The old way takes the first four. The 4 new ones take three of them, and then this 1.",
}

# Hard examples (interactive page only), each breaking a named first attempt.
# 1) Skipping the zeros, because they don't change the sum.
HARD_ZERO = ([0, 1, 2, 0, 3], 0)
NOTES_ZERO = {
    (0, 'pick'): "It's tempting to skip it. But plus 0 and minus 0 are two different expressions.",
    (0, 0): "Pick nothing, or pick the 0. Both give the sum 0.",
    (3, 3): "Every way so far now exists twice, once with a plus before this 0 and once with a minus.",
    (4, 3): "Without the zeros, there would be only 2 ways: the 3 alone, and 1 with 2. Each of the two zeros doubles that.",
}
# 2) Going through the array from left to right.
HARD_UP = ([2, 1, 3, 2], 2)
NOTES_UP = {
    (0, 4): "From left to right, sum 2 would already contain this 2. Then sum 4 would be 1, with the same 2 taken twice.",
    (1, 5): "Sum 4 is still 0, so nothing is added. From left to right, there would already be mistakes in here.",
    (3, 4): "This 2 on top of the other 2. Now it's right, because there really are two of them.",
    (3, 5): "The 2 new ways are the first 2 with the 1, and the 3 alone. From left to right, you'd end up with 9 in this cell.",
}


def brute(nums, target):
    """The slow, certain answer: try every combination of signs."""
    return sum(sum(s * x for s, x in zip(signs, nums)) == target for signs in product((1, -1), repeat=len(nums)))


def subset_ways(nums, target, order):
    total = sum(nums)
    if (total + target) % 2 or total + target < 0:
        return 0
    s = (total + target) // 2
    dp = [1] + [0] * s
    for n in nums:
        for j in order(n, s):
            dp[j] += dp[j - n]
    return dp[s]


def skip_zeros(nums, target):
    """First attempt 1: zeros don't change the sum, so leave them out."""
    return brute([n for n in nums if n], target)


def left_to_right(nums, target):
    """First attempt 2: the same array, updated in the other direction."""
    return subset_ways(nums, target, lambda n, s: range(n, s + 1))


def trace(nums, target):
    events = []
    st = {'dp': [], 'old': [], 'pos': -1}

    def rec(kind, **kw):
        events.append(dict(kind=kind, dp=list(st['dp']), old=list(st['old']), pos=st['pos'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findTargetSumWays(self, nums, target):
            total = sum(nums)
            if (total + target) % 2 != 0 or total + target < 0:
                return 0
            s = (total + target) // 2
            st['dp'] = st['old'] = [None] * (s + 1)
            rec('split', total=total, s=s)
            dp = [0] * (s + 1)
            dp[0] = 1
            st['dp'] = dp
            st['old'] = dp[:]
            rec('empty', s=s)
            for n in nums:
                st['pos'] += 1
                st['old'] = dp[:]
                rec('pick', n=n, s=s)
                for j in range(s, n - 1, -1):
                    dp[j] += dp[j - n]
                    rec('add', n=n, j=j, s=s)
            try:                                               # so the last step is tied to the return line
                return dp[s]
            finally:
                rec('done', s=s)

    got = Solution().findTargetSumWays(nums, target)
    assert got == brute(nums, target)
    return events, got


def ways(k):
    return '1 way' if k == 1 else f'{k} ways'


def words(e, nums, target, notes):
    k = e['kind']
    if k == 'split':
        return (f"The numbers add up to {e['total']}. So the ones with a plus have to add up to ({e['total']} + {target}) / 2 = {e['s']}.",
                "Everybody else gets a minus. So we only count the ways to pick numbers with that sum.", KEY)
    if k == 'empty':
        return "Before the first number, there's one way to get the sum 0: pick nothing.", "Each cell holds the number of ways to get that sum.", 2.0
    if k == 'done':
        return f"The plus group needs {e['s']}, and there {'is' if e['dp'][-1] == 1 else 'are'} {ways(e['dp'][-1])} to get it. That's the answer.", "One row of cells, updated once for each number.", END
    n = e['n']
    if k == 'pick':
        note = notes.get((e['pos'], 'pick'), '')
        skipped = f" Sums below {n} can't use it." if n > 1 else ''
        if n > e['s']:
            return f"The next number is {n}. It's too large for the plus group.", note, KEY if note else 1.4
        return f"The next number is {n}. Update the sums from {e['s']} down to {n}.{skipped if len(nums) < 5 or n > 1 else ''}", note, KEY if note else 1.2
    j = e['j']
    note = notes.get((e['pos'], j), '')
    a, b = e['old'][j], e['old'][j - n]
    if n == 0:
        cap = f"Sum {j}: {ways(a)} with a minus before the 0, and {ways(a)} with a plus. That's {a + b}." if a else f"Sum {j}: there's still no way to get it, and the 0 doesn't change that."
    elif b == 0:
        cap = f"Sum {j}: there's no way to get {j - n} yet, so nothing is added. It stays at {a}."
    else:
        cap = f"Sum {j}: {ways(a) if a else 'no way'} without this {n}, and {ways(b)} from {j - n} by taking it. That's {a + b}."
    return cap, note, KEY if note else (0.9 if b else 0.6)


def build(case, subtitle, notes):
    nums, target = case
    sc = Scene('#494 Target Sum: which numbers get the plus?', subtitle)
    legend = [(ACTIVE, 'this number, this sum'), (style('window')[1], 'the cell we read'), (style('good')[1], 'updated for this number')]
    events, _ = trace(nums, target)
    for e in events:
        k, pos = e['kind'], e['pos']
        ns = {i: 'muted' for i in range(len(nums)) if i < pos or k == 'done'}
        if 0 <= pos and k != 'done':
            ns[pos] = 'active'
        s = e['s']
        st, links = {}, []
        if k in ('pick', 'add'):
            for c in range(s + 1):
                if k == 'pick' or c < e['j']:
                    st[(1, c)] = 'muted'
                elif c > e['j']:
                    st[(1, c)] = 'good'
        if k == 'add':
            st[(1, e['j'])] = 'active'
            st[(0, e['j'] - e['n'])] = 'window'
            links = [dict(src=(0, e['j'] - e['n']), dst=(1, e['j']))]
        if k == 'done':
            st[(1, s)] = 'good'
        if k == 'split':
            st[(0, s)] = st[(1, s)] = 'window'
        table = DPTableView([e['old'], e['dp']], row_labels=['before', 'now'], col_labels=[f'{c}' for c in range(s + 1)],
                            styles=st, links=links, max_cell=74, font=24, gap=16, title='Number of ways to get each sum')
        cap, sub, hold = words(e, nums, target, notes)
        sc.frame([ArrayView(nums, styles=ns, title='nums  ', indices=False, cell=62), table], cap, sub, hold,
                 counters={'plus group': s}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case in SAMPLES:                                       # skipping zeros passes LeetCode's examples
        assert skip_zeros(*case) == brute(*case)
    assert (brute(*HARD_ZERO), skip_zeros(*HARD_ZERO)) == (8, 2)
    assert (brute(*HARD_UP), left_to_right(*HARD_UP)) == (3, 9)
    assert left_to_right(*MAIN) == 70
    return [
        (build(HARD_ZERO, f'Hard example: nums = {HARD_ZERO[0]}, target = {HARD_ZERO[1]}. Two zeros that look harmless.', NOTES_ZERO),
         "A zero doesn't change the sum, so it's tempting to leave it out, and LeetCode's examples don't have any. But plus 0 and minus 0 are "
         "two different expressions. Without the zeros you'd answer 2. The answer is 8."),
        (build(HARD_UP, f'Hard example: nums = {HARD_UP[0]}, target = {HARD_UP[1]}. The direction of the update matters.', NOTES_UP),
         "If you update the sums from left to right, the cell you read may already contain the number you're adding, and the same number gets "
         "taken twice or more. You'd answer 9. From right to left, the answer is 3."),
    ]


def main():
    args = cli()
    assert trace(*MAIN)[1] == 5
    sc = build(MAIN, f'nums = {MAIN[0]}, target = {MAIN[1]}. Give every number a plus or a minus.', NOTES_MAIN)
    finish(sc, 494, "Watch the second 1: sum 2 reads sum 1, which still has its old value. That's why the update goes from right to left.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
