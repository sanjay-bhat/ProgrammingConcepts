#!/usr/bin/env python3
"""#1425 Constrained Subsequence Sum: the best of the last k sums is always at the front of the line.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([10, -2, -10, -5, 20], 2)                                # LeetCode example 3
SAMPLES = [(([10, 2, -10, 5, 20], 2), 37), (([-1, -2, -3], 1), -1), (MAIN, 23)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind, place), or by 'start' / 'done', and hold the frame.
# 1) Always adding the best earlier sum, even if it's negative.
HARD_FRESH = ([5, -9, -8, 6, 7], 2)
NOTES_FRESH = {
    'start': "After the 5 come two bad numbers in a row. Is it worth crossing them to keep the 5?",
    ('take', 3): "The best sum within reach is minus 3. Better to forget it, and start again with the 6 alone.",
    'done': "Always add the best earlier sum, and the minus 3 comes along. You'd return 10.",
}
# 2) Always walking to the next positive number, or to the least bad one.
HARD_STEP = ([10, -1, -5, -8, 20], 2)
NOTES_STEP = {
    'start': "From the 10, we can go to minus 1 or to minus 5. Minus 1 looks better, doesn't it?",
    ('take', 2): "The best sum comes from the 10 directly. So minus 1 is skipped, although it's the smaller loss.",
    ('take', 4): "From minus 5, the 20 is within reach. From minus 1, it isn't.",
    'done': "Always take the smaller loss, and you'd pay for minus 1 and for minus 5. You'd return 24.",
}


def by_choosing(nums, k):
    """The slow, certain answer: (sum, chosen places) over all allowed choices."""
    return max((sum(nums[x] for x in pick), pick) for size in range(1, len(nums) + 1) for pick in itertools.combinations(range(len(nums)), size)
               if all(b - a <= k for a, b in zip(pick, pick[1:])))


def never_fresh(nums, k):
    """First attempt 1: the best of the last k sums is always added, even if it's negative."""
    dp = []
    for i, v in enumerate(nums):
        dp.append(v + (max(dp[max(0, i - k):]) if i else 0))
    return max(dp)


def small_steps(nums, k):
    """First attempt 2: start at the first positive number. Go on to the next positive one, or else to the least bad one within reach."""
    best, i, total = max(nums), next((x for x, v in enumerate(nums) if v > 0), None), 0
    while i is not None:
        total += nums[i]
        best, total = max(best, total), max(0, total)
        reach = range(i + 1, min(len(nums), i + k + 1))
        i = next((j for j in reach if nums[j] > 0), max(reach, key=lambda j: nums[j], default=None))
    return best


def trace(nums, k):
    events, st = [], dict(dp=[], dq=(), ans=None, i=-1)

    def rec(kind, **kw):
        events.append(dict(kind=kind, i=st['i'], dp=list(st['dp']), dq=list(st['dq']), ans=st['ans'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def constrainedSubsetSum(self, nums: list[int], k: int) -> int:
            n = len(nums)
            dp = [0] * n
            dq: deque[int] = deque()
            ans = float('-inf')
            st.update(dp=dp, dq=dq)                             # display only
            rec('start')

            for i in range(n):
                st['i'] = i                                     # display only
                while dq and i - dq[0] > k:
                    gone = dq[0]                                # display only
                    dq.popleft()
                    rec('expire', gone=gone)

                front = dq[0] if dq else None                   # display only
                dp[i] = nums[i] + (max(0, dp[dq[0]]) if dq else 0)
                rec('take', front=front)
                ans = max(ans, dp[i])
                st['ans'] = ans                                 # display only

                while dq and dp[dq[-1]] <= dp[i]:
                    gone = dq[-1]                               # display only
                    dq.pop()
                    rec('drop', gone=gone)
                dq.append(i)
                rec('push')

            try:                                                # so the step is tied to the return line
                return ans
            finally:
                rec('done')

    assert Solution().constrainedSubsetSum(nums, k) == by_choosing(nums, k)[0]
    return events


def say(v):
    return str(v) if v >= 0 else f'minus {-v}'


def words(e, nums, k, note, seen):
    kind, i, dp = e['kind'], e['i'], e['dp']
    first = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return (f"Pick numbers with the largest sum. From one to the next, you may go at most {k} place{'' if k == 1 else 's'}.",
                note or "For each place, find the best sum that ends exactly there.", KEY if note else 2.6)
    if kind == 'done':
        pick = [nums[x] for x in by_choosing(nums, k)[1]]
        return f"The largest of all these sums is {say(e['ans'])}: {', '.join(say(v) for v in pick)}.", note or "Two losses were worth it, because they led to the 20.", END
    if kind == 'expire':
        g = e['gone']
        return (f"The sum at place {g} is {i - g} places away now. That's too far, so it leaves at the front.", note, KEY if note or first else 1.7)
    if kind == 'take':
        f = e['front']
        if f is None:
            return f"Place {i}: nothing comes before it, so the sum is {say(nums[i])}.", note, KEY if note else 1.7
        if dp[f] <= 0:
            return (f"Place {i}: the best sum within reach is {say(dp[f])}. Don't add it. Start again, with {say(nums[i])}.", note, KEY if note else 2.0)
        return (f"Place {i}: the best sum within reach is {dp[f]}, at the front. {dp[f]} {'plus' if nums[i] >= 0 else 'minus'} {abs(nums[i])} is {say(dp[i])}.",
                note, KEY if note else 1.8)
    if kind == 'drop':
        g = e['gone']
        return (f"The sum at place {g} is {say(dp[g])}. That's not more than {say(dp[i])}, so remove it from the back.",
                note or ("The new one is at least as good, and it stays within reach longer. The old one can never win again." if first else ''), KEY if note or first else 1.6)
    n_ = len(e['dq'])
    return (f"Put {say(dp[i])} at the back." + (' It could be the best one later, when the front is gone.' if n_ > 1 else ' Now it\'s the only one, so it\'s also the best.'), note, KEY if note else 1.4)


def build(case, subtitle, notes=None):
    nums, k = case
    n = len(nums)
    sc = Scene('#1425 Constrained Subsequence Sum', subtitle, side_width=250)
    legend = [(ACTIVE, 'this place'), (style('window')[1], 'waiting in the line'), (style('good')[1], 'best within reach'), (style('bad')[1], 'removed')]
    seen = set()
    for e in trace(*case):
        kind, i, dp, dq = e['kind'], e['i'], e['dp'], e['dq']
        note = (notes or {}).get(kind if kind in ('start', 'done') else (kind, i), '')
        known = i if kind == 'expire' else i + 1
        cells = {x: 'muted' for x in range(max(0, i - k))} if kind != 'start' else {}
        looks = {(0, x): 'window' for x in dq}
        if kind == 'done':
            pick = by_choosing(nums, k)[1]
            cells = {x: 'good' if x in pick else 'muted' for x in range(n)}
            looks = {(0, dp.index(e['ans'])): 'good'}
        elif kind != 'start':
            cells[i] = 'active'
            if known > i:
                looks[(0, i)] = 'active'
        rows = [[f'place {x}', dp[x], 'window'] for x in dq]
        if kind == 'take' and rows:
            rows[0][2] = 'good' if dp[dq[0]] > 0 else 'muted'
            looks[(0, dq[0])] = rows[0][2]
        if kind == 'push':
            rows[-1][2] = 'active'
        if kind in ('expire', 'drop'):
            looks[(0, e['gone'])] = 'bad'
            rows = [[f"place {e['gone']}", dp[e['gone']], 'bad']] + rows if kind == 'expire' else rows + [[f"place {e['gone']}", dp[e['gone']], 'bad']]
        cap, sub, hold = words(e, nums, k, note, seen)
        sc.frame([ArrayView(nums, cells, title='nums', cell=52),
                  DPTableView([[v if x < known else None for x, v in enumerate(dp)]], row_labels=['sums'], col_labels=[str(x) for x in range(n)], styles=looks, max_cell=52, gap=5, title='The best sum that ends exactly here')],
                 cap, sub, hold, side=MapView([tuple(r) for r in rows], 'The line, front first', headers=('where', 'sum'), empty='(empty)'),
                 counters={'best': '-' if e['ans'] is None else e['ans']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_choosing(*case)[0] == never_fresh(*case) == small_steps(*case) == want
    assert by_choosing(*HARD_FRESH)[0] == 13 and never_fresh(*HARD_FRESH) == 10
    assert by_choosing(*HARD_STEP)[0] == 25 and small_steps(*HARD_STEP) == 24
    return [
        (build(HARD_FRESH, 'Hard example: nums = [5,-9,-8,6,7], k = 2. Answer: 13.', NOTES_FRESH),
         "Add the best of the last k sums to each number, always. That passes all three of LeetCode's examples, because no sum there ever gets worth throwing away. "
         "Here, the way from 5 to 6 costs more than the 5 brings in. You'd return 10. It's better to start again at the 6, and get 13."),
        (build(HARD_STEP, 'Hard example: nums = [10,-1,-5,-8,20], k = 2. Answer: 25.', NOTES_STEP),
         "Go to the next positive number, and if there's none within reach, to the least bad one. That passes all three examples too. Here it goes to minus 1 first, "
         "and then it still has to pay for minus 5. You'd return 24. Going from the 10 straight to minus 5 gives 25."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 3: nums = [10,-2,-10,-5,20], k = 2')
    finish(sc, 1425, "Watch how the line gets shorter at both ends: too far away at the front, no longer useful at the back. The best sum is always first.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
