#!/usr/bin/env python3
"""#1027 Longest Arithmetic Subsequence: one small table per place, from step to length.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [9, 4, 7, 2, 10]                                          # LeetCode example 2
SAMPLES = [([3, 6, 9, 12], 4), (MAIN, 3), ([20, 1, 15, 3, 10, 5, 8], 4)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (i, j) or 'start' / 'done', and hold the frame.
# 1) One table for the whole list: it forgets where a row ends.
HARD_ONE_TABLE = [1, 3, 10, 12, 20, 22]
NOTES_ONE_TABLE = {
    'start': "The step +2 comes up three times here: 1 and 3, 10 and 12, 20 and 22. Do they belong together?",
    (3, 2): "The step +2 was there before, between 1 and 3. But that row doesn't end at the 10, so it can't be continued here.",
    (5, 4): "Again +2, and again the row before ended somewhere else. With one table for all, this would be length 4 now.",
    'done': "Three pairs with the same step aren't one row. One table for the whole list would answer 4.",
}
# 2) Jumping through a set of the values: it forgets the order.
HARD_SET = [2, 10, 6, 8, 4, 0]
NOTES_SET = {
    'start': "In a set, you'd find 0, 2, 4, 6, 8 and 10. That looks like a perfect row with six values. But look at the order.",
    (3, 2): "From 6 to 8, the step is +2. The 10 would be next, but it's already behind us.",
    (4, 3): "From 8 to 4, the step is -4. Going down is fine as well.",
    (5, 4): "This is the longest row that's really there, and it goes down, not up.",
    'done': "The row is 8, 4, 0. In a set, the order is gone, and you'd answer 6.",
}


def by_reading_on(nums):
    """The slow, certain answer: take every first pair and read on from there."""
    best = 2
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            step, last, length = nums[j] - nums[i], nums[j], 2
            for v in nums[j+1:]:
                if v == last + step:
                    last, length = v, length + 1
            best = max(best, length)
    return best


def one_table(nums):
    """First attempt 1: one table for the whole list, from step to length."""
    table = {}
    for i in range(len(nums)):
        for j in range(i):
            d = nums[i] - nums[j]
            table[d] = table.get(d, 1) + 1
    return max(table.values())


def with_a_set(nums):
    """First attempt 2: take every pair and jump on through a set of the values."""
    values, best = set(nums), 2
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            step, last, length = nums[j] - nums[i], nums[j], 2
            while step and last + step in values:
                last, length = last + step, length + 1
            best = max(best, length)
    return best


def trace(nums):
    events = []
    rows = [{} for _ in nums]                                    # recorder only: the places that make up each row
    top = {'row': []}

    def rec(kind, dp=(), best=2, **kw):
        events.append(dict(kind=kind, dp=[dict(t) for t in dp], best=best, top=list(top['row']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def longestArithSeqLength(self, nums):
            n = len(nums)
            dp = [{} for _ in range(n)]
            best = 2
            rec('start', dp, best)
            for i in range(1, n):
                for j in range(i):
                    d = nums[i] - nums[j]
                    found = d in dp[j]
                    row = rows[j].get(d, [j]) + [i]
                    cur = dp[j].get(d, 1) + 1
                    if len(row) > len(rows[i].get(d, [])):
                        rows[i][d] = row
                    if cur > best or not top['row']:
                        top['row'] = row
                    rec('pair', dp, max(best, cur), i=i, j=j, d=d, cur=cur, found=found, row=row, old=dp[i].get(d))
                    if cur > dp[i].get(d, 0):
                        dp[i][d] = cur
                    if cur > best:
                        best = cur
            rec('done', dp, best)
            return best

    assert Solution().longestArithSeqLength(nums) == by_reading_on(nums)
    return events


def step(d):
    return f'{d:+d}' if d else '0'


def words(e, nums, note):
    k = e['kind']
    if k == 'start':
        return ("Each value gets a small table: which rows end here, with which step, and how long are they?",
                note or "Then every new value looks back at all the earlier ones.", KEY)
    if k == 'pair':
        a, b, s = nums[e['j']], nums[e['i']], step(e['d'])
        if e['found']:
            row = ', '.join(str(nums[x]) for x in e['row'][:-1])
            return (f"From {a} to {b}, the step is {s}. A row with that step ends at the {a}: {row}. With the {b}, it's {e['cur']} long.",
                    note or "It's in the table already, so nothing has to be counted again.", KEY)
        return (f"From {a} to {b}, the step is {s}. No row with that step ends at the {a}, so they start one: length 2.", note, KEY if note else 1.5)
    row = ', '.join(str(nums[x]) for x in e['top'])
    return f"All pairs are done. The longest row has {e['best']} values.", note or f"It's {row}. Each pair was looked at once.", END


def build(nums, subtitle, notes=None):
    sc = Scene('#1027 Longest Arithmetic Subsequence: ends here, with this step', subtitle, side_width=270)
    legend = [(ACTIVE, 'new value'), (style('window')[1], 'earlier value'), (style('good')[1], 'row found')]
    for e in trace(nums):
        k = e['kind']
        note = (notes or {}).get((e['i'], e['j']) if k == 'pair' else k, '')
        styles, ptr = {}, {}
        chips = lambda t, hit=None, st=None: [(f'{step(d)}: {n}', st if d == hit else 'plain') for d, n in t.items()]
        if k == 'pair':
            i, j, d = e['i'], e['j'], e['d']
            if e['found']:
                styles.update({x: 'good' for x in e['row']})
            styles[j] = 'good' if e['found'] else 'window'
            styles[i] = 'active'
            ptr = {'j': j, 'i': i}
            new = dict(e['dp'][i])
            new[d] = max(e['cur'], new.get(d, 0))
            main = [ArrayView(nums, styles=styles, pointers=ptr, title='nums', cell=54),
                    ChipsView(chips(e['dp'][j], d, 'good'), title=f'Rows that end at the {nums[j]} (step: length)', empty='(nothing before it)' if j == 0 else '(none)'),
                    ChipsView(chips(new, d, 'active'), title=f'Rows that end at the {nums[i]} (step: length)')]
        else:
            if k == 'done':
                styles = {x: 'good' for x in e['top']}
            main = [ArrayView(nums, styles=styles, title='nums', cell=54)]
        side = []
        for x, t in enumerate(e['dp']):
            t = dict(t)
            if k == 'pair' and x == e['i']:
                t[e['d']] = max(e['cur'], t.get(e['d'], 0))
            if t:
                n = max(t.values())
                side.append((f'{nums[x]}', f'{n}, step {step(max((d for d in t), key=lambda d: t[d]))}' if n > 2 else f'{n}', 'good' if n == e['best'] > 2 else None))
        cap, sub, hold = words(e, nums, note)
        sc.frame(main, cap, sub, hold, side=MapView(side, 'Longest row', headers=('ends at', 'length'), empty='(no pairs yet)'),
                 counters={'best': e['best']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert one_table(nums) == with_a_set(nums) == by_reading_on(nums) == want
    assert by_reading_on(HARD_ONE_TABLE) == 2 and one_table(HARD_ONE_TABLE) == 4
    assert by_reading_on(HARD_SET) == 3 and with_a_set(HARD_SET) == 6
    return [
        (build(HARD_ONE_TABLE, f'Hard example: nums = {HARD_ONE_TABLE}. The same step in three separate places. Answer: 2.', NOTES_ONE_TABLE),
         "Count how often each step comes up in the whole list, and all three of LeetCode's examples come out right. Here, the step +2 comes up three "
         "times, and you'd answer 4. But those pairs don't hang together, so no row is longer than 2."),
        (build(HARD_SET, f'Hard example: nums = {HARD_SET}. All even numbers from 0 to 10, but out of order. Answer: 3.', NOTES_SET),
         "Put the values into a set and jump from one to the next, and all three examples pass as well. Here you'd find a row of 6. But a set doesn't "
         "know which value came first. In the order of the list, the longest row is 8, 4, 0."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'nums = {MAIN}. Leave out what you like, but keep the order.')
    finish(sc, 1027, "Watch the 10 look back at the 7: the table of the 7 already knows a row with step +3, so the 10 only has to add one.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
