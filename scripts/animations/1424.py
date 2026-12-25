#!/usr/bin/env python3
"""#1424 Diagonal Traverse II: row plus column is the number of the diagonal.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import defaultdict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]                         # LeetCode example 1
SAMPLES = [(MAIN, [1, 4, 2, 7, 5, 3, 8, 6, 9]),
           ([[1, 2, 3, 4, 5], [6, 7], [8], [9, 10, 11], [12, 13, 14, 15, 16]], [1, 6, 2, 8, 7, 3, 9, 4, 12, 10, 5, 13, 11, 14, 15, 16])]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by ('add', row, column), ('out', diagonal), or by 'start' / 'done', and hold the frame.
# 1) Rows plus columns minus 1 diagonals, with the length of the first row as the number of columns.
HARD_LONG = [[1, 2], [3, 4, 5, 6], [7]]
NOTES_LONG = {
    'start': "The longest row is in the middle this time. How many diagonals are there?",
    ('add', 1, 3): "Three rows, and the first one has 2 numbers. In a full table, that'd be 4 diagonals. But this 6 is on a fifth one.",
    ('out', 4): "This is the diagonal you'd forget. The loop has to go on until the largest number that was used.",
    'done': "With only 4 diagonals, the 6 would be missing, and there'd be no error.",
}
# 2) The largest number of each diagonal first.
HARD_VALUES = [[9, 8, 1], [2], [3, 7, 5]]
NOTES_VALUES = {
    'start': "The numbers don't grow from row to row here. They only tell you what to write down, and not where.",
    ('out', 1): "The 2 comes first, because it's further down. That the 8 is larger doesn't matter.",
    ('out', 2): "There's a gap in the middle of this diagonal. The list doesn't care, because it only has what exists.",
    'done': "Put the larger number first on each diagonal, and you'd get 8 before 2.",
}


def by_walking(nums):
    """The slow, certain answer: for every diagonal, go through all rows from the bottom up."""
    wide = max(len(row) for row in nums)
    return [nums[r][d - r] for d in range(len(nums) + wide - 1) for r in range(len(nums) - 1, -1, -1) if 0 <= d - r < len(nums[r])]


def first_row_wide(nums):
    """First attempt 1: rows + columns - 1 diagonals, where the first row gives the number of columns."""
    lists = defaultdict(list)
    for r, row in enumerate(nums):
        for c, v in enumerate(row):
            lists[r + c].append(v)
    return [v for d in range(len(nums) + len(nums[0]) - 1) for v in reversed(lists[d])]


def largest_first(nums):
    """First attempt 2: sort by diagonal, and on each diagonal from the largest number to the smallest."""
    return [v for _, v in sorted(((r + c, v) for r, row in enumerate(nums) for c, v in enumerate(row)), key=lambda t: (t[0], -t[1]))]


def trace(nums):
    events, st = [], dict(diags={}, result=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, diags={d: list(v) for d, v in st['diags'].items() if v}, result=list(st['result']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findDiagonalOrder(self, nums: list[list[int]]) -> list[int]:
            diags: dict[int, list[int]] = defaultdict(list)
            st['diags'] = diags                                 # display only
            rec('start')
            for r, row in enumerate(nums):
                for c, val in enumerate(row):
                    diags[r + c].append(val)
                    rec('add', r=r, c=c, val=val)
            result = []
            st['result'] = result                               # display only
            for d in range(max(diags) + 1):
                result.extend(reversed(diags[d]))
                rec('out', d=d)
            try:                                                # so the step is tied to the return line
                return result
            finally:
                rec('done')

    assert Solution().findDiagonalOrder(nums) == by_walking(nums)
    return events


def words(e, note):
    k = e['kind']
    if k == 'start':
        return ("Read the numbers along the diagonals. Each diagonal goes from the bottom left to the top right.",
                note or "Row plus column is the same all along a diagonal. So give each diagonal its own list.", KEY if note else 2.6)
    if k == 'done':
        return "Every list is written down, and the result is complete.", note or "Every number was touched twice: once to collect it, and once to write it down.", END
    if k == 'add':
        r, c = e['r'], e['c']
        have = e['diags'][r + c]
        sub = ''
        if len(have) == 2 and r + c == 1:
            sub = f"The {have[0]} was there first, because its row is further up."
        return (f"{e['val']} is in row {r}, column {c}. {r} plus {c} is {r + c}, so it goes into list {r + c}.", note or sub,
                KEY if note else 1.8 if sub or r == 0 else 1.0)
    d = e['d']
    got = list(reversed(e['diags'][d]))
    if len(got) == 1:
        return f"List {d} has only one number: {got[0]}.", note, KEY if note else 1.6
    key = d == 1
    return (f"Write down list {d} from back to front: {', '.join(map(str, got))}.",
            note or ("The lowest row was added last, and it has to come first. So turn the list around." if key else ''), KEY if note or key else 1.7)


def build(nums, subtitle, notes=None):
    wide, total = max(len(row) for row in nums), sum(len(row) for row in nums)
    sc = Scene('#1424 Diagonal Traverse II: one list for each diagonal', subtitle, side_width=250)
    legend = [(ACTIVE, 'now'), (style('good')[1], 'written down')]
    for e in trace(nums):
        k = e['kind']
        note = (notes or {}).get({'add': ('add', e.get('r'), e.get('c')), 'out': ('out', e.get('d'))}.get(k, k), '')
        cells = []
        for r in range(len(nums)):
            row = []
            for c in range(wide):
                if c >= len(nums[r]):
                    row.append({'style': 'muted', 'label': ''})
                    continue
                seen = k in ('out', 'done') or k == 'add' and (r, c) <= (e['r'], e['c'])
                look = 'window' if seen else 'plain'
                if k == 'add' and (r, c) == (e['r'], e['c']) or k == 'out' and r + c == e['d']:
                    look = 'active'
                elif k == 'done' or k == 'out' and r + c < e['d']:
                    look = 'good'
                row.append({'style': look, 'label': str(nums[r][c])})
            cells.append(row)
        rows = []
        for d in sorted(e['diags']):
            now = k == 'add' and d == e['r'] + e['c'] or k == 'out' and d == e['d']
            gone = k == 'done' or k == 'out' and d < e['d']
            rows.append((f'list {d}', ' '.join(map(str, e['diags'][d])), *(['active'] if now else ['good'] if gone else [])))
        out = e['result'] + [None] * (total - len(e['result']))
        cap, sub, hold = words(e, note)
        fresh = len(e['diags'][e['d']]) if k == 'out' else 0
        looks = {x: 'good' for x in range(len(e['result']))} | {x: 'active' for x in range(len(e['result']) - fresh, len(e['result'])) if k == 'out'}
        sc.frame([GridView(cells, bridges=False, cell=38), ArrayView(out, looks, title='result', indices=False, cell=38)],
                 cap, sub, hold, side=MapView(rows, 'The lists', headers=('row + column', 'numbers'), empty='(no lists yet)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_walking(nums) == first_row_wide(nums) == largest_first(nums) == want
    assert by_walking(HARD_LONG) == [1, 3, 2, 7, 4, 5, 6] and first_row_wide(HARD_LONG) == [1, 3, 2, 7, 4, 5]
    assert by_walking(HARD_VALUES) == [9, 2, 8, 3, 1, 7, 5] and largest_first(HARD_VALUES) == [9, 8, 2, 3, 1, 7, 5]
    return [
        (build(HARD_LONG, 'Hard example: nums = [[1,2],[3,4,5,6],[7]]. Answer: [1,3,2,7,4,5,6].', NOTES_LONG),
         "A table has rows plus columns minus 1 diagonals, so go through that many, and take the length of the first row as the number of columns. That passes "
         "both of LeetCode's examples. Here it's 4 diagonals, and the 6 at the end of the long row gets lost."),
        (build(HARD_VALUES, 'Hard example: nums = [[9,8,1],[2],[3,7,5]]. Answer: [9,2,8,3,1,7,5].', NOTES_VALUES),
         "In both of LeetCode's examples, the numbers on each diagonal get smaller. So you could think that the largest one comes first. Here you'd get 9, 8, 2. "
         "But only the position counts, and the 2 is further down than the 8."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = [[1,2,3],[4,5,6],[7,8,9]]')
    finish(sc, 1424, "Watch list 1: the 2 was collected before the 4, but the 4 is written down first, because it's further down.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
