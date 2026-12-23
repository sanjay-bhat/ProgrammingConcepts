#!/usr/bin/env python3
"""#477 Total Hamming Distance: the numbers written in binary, counted column by column.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLES = [([4, 14, 2], 6), ([4, 14, 4], 4)]        # LeetCode's examples
SAMPLE = SAMPLES[0][0]

# Hard example (interactive page only). It breaks three first attempts that pass both samples.
# Notes are keyed by (bit, kind) or by kind, replace the second caption line and hold the frame.
FIVE = [402, 211, 152, 210, 456]
NOTES_FIVE = {
    (1, 'add'): "It's 3 times 2, not 3 plus 2 and not 4. Every 1 forms a pair with every 0.",
    (2, 'add'): "Nobody is different here. A column of nothing but zeros adds nothing.",
    (7, 'add'): "And a column of nothing but ones adds nothing either.",
    (8, 'count'): "This is the ninth column. Stop after eight and you never see it.",
    'done': "Count 4 for each mixed column and you get 24. Count only the bigger side and you get 20. Stop after eight columns and you get 26.",
}


def every_pair(nums):
    """The definition: compare every pair, and count the places where they differ."""
    return sum(bin(a ^ b).count('1') for a, b in combinations(nums, 2))


def columns(nums, worth, bits=32):
    counts = [sum((x >> bit) & 1 for x in nums) for bit in range(bits)]
    return sum(worth(ones, len(nums) - ones) for ones in counts)


def flat_rate(nums):
    """First attempt: every mixed column is worth n - 1, as it is in both samples."""
    return columns(nums, lambda ones, zeros: ones + zeros - 1 if ones and zeros else 0)


def bigger_side(nums):
    """First attempt: every number on the bigger side has one partner."""
    return columns(nums, lambda ones, zeros: max(ones, zeros) if ones and zeros else 0)


def one_byte(nums):
    """First attempt: the right rule, but only for eight columns."""
    return columns(nums, lambda ones, zeros: ones * zeros, 8)


def trace(nums):
    events = []
    width = max(nums).bit_length()

    def rec(kind, bit=None, **kw):
        if bit is None or bit < width or (bit == 31 and kind == 'add'):         # the empty columns become one step
            events.append(dict(kind='rest' if bit == 31 else kind, bit=bit, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def totalHammingDistance(self, nums: list[int]) -> int:
            n = len(nums)
            total = 0
            rec('start', total=total)
            for bit in range(32):
                ones = sum((num >> bit) & 1 for num in nums)
                rec('count', bit, ones=ones, total=total)
                total += ones * (n - ones)
                rec('add', bit, ones=ones, total=total)
            try:                                                     # so the step is tied to the return line
                return total
            finally:
                rec('done', total=total)

    assert Solution().totalHammingDistance(nums) == every_pair(nums)
    return events


some = lambda k, what: f"no {what}s" if k == 0 else f"{k} {what}{'s' if k > 1 else ''}"


def words(e, nums, notes):
    k, bit, n = e['kind'], e['bit'], len(nums)
    note = (notes or {}).get((bit, k)) or (notes or {}).get(k)
    if k == 'start':
        return ("Write the numbers in binary, one below the other.",
                "For every pair, we want to know in how many places they differ. Don't go through the pairs. Go through the columns.", STEP)
    if k == 'count':
        ones = e['ones']
        return (f"The column for {1 << bit} has {some(ones, 'one')} and {some(n - ones, 'zero')}.",
                note or ("How many pairs are different here?" if 0 < ones < n else "All of them are the same here."), KEY if note else STEP)
    if k == 'add':
        ones, zeros = e['ones'], n - e['ones']
        if not ones or not zeros:
            return "No pair differs in this column, so it adds 0.", note or "", KEY if note else 1.2
        return (f"{ones} times {zeros} is {ones * zeros}, so {ones * zeros} pairs differ here.",
                note or "Every 1 forms a pair with every 0. Two that are the same aren't counted.",
                KEY if note or (notes is None and bit == 1) else STEP)
    if k == 'rest':
        return "The code looks at 32 columns, but the rest are all zeros.", "So they add nothing.", STEP
    return f"The total is {e['total']}.", note or "We never compared two numbers. We only counted ones.", END


def build(nums, subtitle, notes=None):
    n, width = len(nums), max(nums).bit_length()
    sc = Scene('#477 Total Hamming Distance', subtitle, side_width=230)
    legend = [(ACTIVE, 'a one in this column'), (style('window')[1], 'a zero in this column')]
    rows = []
    for e in trace(nums):
        k, bit = e['kind'], e['bit']
        st = {}
        for r, x in enumerate(nums):
            for c in range(width):
                b = width - 1 - c
                one = (x >> b) & 1
                if k in ('count', 'add') and b == bit:
                    st[r, c] = 'active' if one else 'window'
                elif k not in ('start', 'done') and (k == 'rest' or b < bit):
                    st[r, c] = 'muted'
        if k == 'add':
            rows.append((str(1 << bit), f"{e['ones']} x {n - e['ones']} = {e['ones'] * (n - e['ones'])}"))
        shown = [(*row, 'active' if k == 'add' and i == len(rows) - 1 else None) for i, row in enumerate(rows)]
        if k == 'count':
            shown.append((str(1 << bit), f"{e['ones']} x {n - e['ones']} = ?", 'active'))
        cap, sub, hold = words(e, nums, notes)
        sc.frame(TableView([[(x >> (width - 1 - c)) & 1 for c in range(width)] for x in nums], row_labels=nums,
                           col_labels=[1 << (width - 1 - c) for c in range(width)], styles=st),
                 cap, sub, hold, side=MapView(shown, 'Pairs that differ', headers=('column', 'pairs'), empty='(nothing yet)'),
                 counters={'total': e['total']}, legend=legend)
    return sc


def hard():
    """Harder input for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                  # all three slips pass both samples
        assert every_pair(nums) == flat_rate(nums) == bigger_side(nums) == one_byte(nums) == want
    assert (every_pair(FIVE), flat_rate(FIVE), bigger_side(FIVE), one_byte(FIVE)) == (32, 24, 20, 26)
    return [(build(FIVE, 'Hard example: five numbers, so the columns split in different ways.', NOTES_FIVE),
             "With three numbers, as in LeetCode's examples, every mixed column is worth 2. So several wrong rules give the right answer. With five "
             "numbers they don't. The answer is 32.")]


def main():
    args = cli()
    sc = build(SAMPLE, 'In how many places do the numbers differ, added up over all pairs?')
    finish(sc, 477, "Watch the column for 2: two ones and one zero make two pairs that differ, and no pair was ever compared.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
