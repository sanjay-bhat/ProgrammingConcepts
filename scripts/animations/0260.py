#!/usr/bin/env python3
"""#260 Single Number III: XOR everything, find a bit where the two differ, and split the list by it.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The notebook passes operator.xor to
reduce(). Here, xor is a function that does the same and records each step.
"""
import os
import sys
from functools import reduce
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 2, 1, 3, 2, 5]                                        # LeetCode example 1
SAMPLES = [(MAIN, {3, 5}), ([-1, 0], {-1, 0}), ([0, 1], {0, 1})]
LOW = -2 ** 31

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# Notes are keyed by event kind, or by (kind, number), and hold the frame.
# 1) x & (x - 1) in place of x & -x. It removes the lowest 1 and keeps all the others.
HARD_TRICK = [6, 10, 3, 6, 13, 3]
NOTES_TRICK = {
    'all': "The two single numbers differ in three places. We only need one of them.",
    'diff': "The other trick, x & (x - 1), removes this 1 and keeps the rest. Then 10 and 13 land in the same group.",
    'done': "With the wrong trick, both single numbers stay together, and you'd answer 7 and 0.",
}
# 2) (n & diff) > 0 in a 32-bit language: when only the sign bit differs, the result is negative.
HARD_SIGN = [5, 7, LOW + 7, 5]
NOTES_SIGN = {
    'start': "The second and third numbers have the same digits, except for the very first one. That one is the minus sign.",
    'diff': "Python sees a big positive number here. In a 32-bit integer, this same bit means minus 2147483648.",
    'split': "Test for greater than 0 in C# or Rust, and this group stays empty. The test has to be: not equal to 0.",
    'done': "With greater than 0, a 32-bit language would answer 0 and minus 2147483648.",
}


def single(nums):
    """The slow, certain answer."""
    return {n for n in nums if nums.count(n) == 1}


def wrap(n):
    """n as a signed 32-bit integer."""
    n &= 0xFFFFFFFF
    return n - (1 << 32) if n >> 31 else n


def split_by(nums, diff, belongs):
    x = a = 0
    for n in nums:
        x ^= n
    for n in nums:
        if belongs(wrap(n & diff(x))):
            a ^= n
    return {a, x ^ a}


def wrong_trick(nums):
    """First attempt 1: x & (x - 1) removes the lowest 1. It doesn't keep it."""
    return split_by(nums, lambda x: x & (x - 1), lambda v: v != 0)


def above_zero(nums):
    """First attempt 2: the test 'greater than 0', in a language with 32-bit integers."""
    return split_by(nums, lambda x: x & -x, lambda v: v > 0)


def trace(nums):
    events = []
    st = {'phase': 1, 'xor_all': None, 'diff': None, 'a': None, 'seen': 0}

    def rec(kind, **kw):
        events.append(dict(kind=kind, **st, **kw))

    def xor(p, q):                                             # operator.xor, with a recorder
        r = p ^ q
        st['seen'] += 1
        rec('step', p=p, q=q, r=r)
        return r

    class Numbers(list):                                       # says when the solution starts reading the list
        def __iter__(self):
            rec('start' if st['phase'] == 1 else 'split')
            return super().__iter__()

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def singleNumber(self, nums: list[int]) -> list[int]:
            xor_all = reduce(xor, nums)
            st['xor_all'] = xor_all
            rec('all')
            diff = xor_all & (-xor_all)
            st['diff'] = diff
            rec('diff')
            st.update(phase=2, seen=0)
            a = reduce(xor, (n for n in nums if n & diff))
            st['a'] = a
            rec('a')
            try:                                               # so the step is tied to the return line
                return [a, xor_all ^ a]
            finally:
                rec('done', answer=[a, xor_all ^ a])

    got = Solution().singleNumber(Numbers(nums))
    assert set(got) == single(nums) and len(got) == 2
    return events


def columns(nums):
    """The bit columns to draw. A long run of identical columns shares one."""
    if min(nums) >= 0:
        return [(b, b) for b in range(max(nums).bit_length() - 1, -1, -1)]
    top = max(n & 0x7FFFFFFF for n in nums).bit_length()
    return [(31, 31), (30, top)] + [(b, b) for b in range(top - 1, -1, -1)]


def words(e, nums, cols, notes):
    k, own = e['kind'], notes is None
    note = (notes or {}).get(k)
    if k == 'start':
        return ("Write every number in binary, and XOR them all together, one by one.",
                note or "XOR compares two digits: 0 if they're the same, 1 if they're different.", STEP if own else KEY)
    if k == 'step':
        q, r = e['q'], e['r']
        if e['seen'] == 1:
            who = "The first two" if e['phase'] == 1 else "The first two with a 1 there"
            return f"{who}: {e['p']} XOR {q} gives {r}.", '', STEP
        if e['phase'] == 1:
            at = e['seen']
            again = q in nums[:at]
            tail = f" This is the second {q}, so it switches back what the first one did." if again and own else ''
            return f"XOR in the {q}. That gives {r}.{tail}", '', STEP if tail else 1.2
        return f"XOR in the next one with a 1 there, {q}. That gives {r}.", '', 1.2
    if k == 'all':
        x, y = single(nums)
        return (f"Every pair has cancelled out. What's left, {e['xor_all']}, is {x} XOR {y}.",
                note or "We can't read the two numbers from it. But every 1 in it marks a place where they differ.", KEY)
    if k == 'diff':
        b = next(lo for _, lo in cols if (e['diff'] >> lo) & 1)
        return (f"Keep only the lowest 1. It's in column {b}, so the two single numbers differ there.",
                note or "One of them has a 1 in this column, and the other has a 0.", KEY)
    if k == 'split':
        return ("Split the list by that column: the numbers with a 1 there, and the numbers with a 0.",
                note or "Two equal numbers have equal digits, so a pair always lands in the same group.", KEY)
    if k == 'a':
        return (f"In that group, only {e['a']} is left. That's the first single number.",
                "The pairs in the group have cancelled out, just as before.", STEP)
    a, b = e['answer']
    return (f"Take {a} out of the first result, and the other one is left: {b}. The answer is {a} and {b}.",
            note or "Two walks through the list and three variables: O(n) time, O(1) memory.", END)


def build(nums, subtitle, notes=None):
    sc = Scene('#260 Single Number III: split the list in two', subtitle, side_width=270)
    legend = [(ACTIVE, 'being XORed in'), (style('region0')[1], 'has a 1 in the chosen column'), (style('region1')[1], 'has a 0 there')]
    cols = columns(nums)
    for hi, lo in cols:                                        # a shared column has to be uniform
        assert all(((n >> b) & 1) == ((n >> lo) & 1) for n in nums for b in range(lo, hi + 1))
    labels = [str(lo) if hi == lo else f'{hi}-{lo}' for hi, lo in cols]
    run, group = None, []
    for e in trace(nums):
        k = e['kind']
        if e['phase'] == 2:
            group = [r for r, n in enumerate(nums) if n & e['diff']]
        if k == 'split':
            run = None
        if k == 'step':
            run = e['r']
        shown = {'all': e['xor_all'], 'diff': e['diff'], 'a': e['a'], 'done': e['a'], 'start': None}.get(k, run)
        name = {'diff': 'lowest 1', 'split': 'XOR of the group', 'a': 'XOR of the group', 'done': 'XOR of the group'}.get(k, 'XOR of the group' if e['phase'] == 2 else 'XOR so far')
        rows = [[(n >> lo) & 1 for _, lo in cols] for n in nums]
        rows.append([None if shown is None else (shown >> lo) & 1 for _, lo in cols])
        st = {}
        for r, n in enumerate(nums):
            for c, (_, lo) in enumerate(cols):
                st[(r, c)] = ('region0' if r in group else 'region1') if e['phase'] == 2 else 'plain' if (n >> lo) & 1 else 'muted'
        last = len(nums)
        for c, (_, lo) in enumerate(cols):
            st[(last, c)] = 'gold' if shown is not None and (shown >> lo) & 1 else 'muted'
        if k == 'step':
            now = [e['seen']] if e['phase'] == 1 else [group[e['seen']]]
            if e['seen'] == 1:
                now.append(0 if e['phase'] == 1 else group[0])
            for r in now:
                for c in range(len(cols)):
                    st[(r, c)] = 'active'
        rings = []
        if e['diff'] is not None:
            c = next(c for c, (_, lo) in enumerate(cols) if (e['diff'] >> lo) & 1)
            rings = [((r, c), ACTIVE) for r in range(last + (k == 'diff'))]
        pad = max(len(str(n)) for n in nums + [0])
        side = []
        if e['xor_all'] is not None:
            side.append(('xor_all', str(e['xor_all'])))
        if e['diff'] is not None:
            side.append(('diff', str(e['diff'])))
        if e['a'] is not None:
            side.append(('a', str(e['a']), 'good'))
        if k == 'done':
            side.append(('xor_all ^ a', str(e['answer'][1]), 'good'))
        cap, sub, hold = words(e, nums, cols, notes)
        sc.frame(DPTableView(rows, row_labels=[str(n).rjust(pad) for n in nums] + [name], col_labels=labels, styles=st, rings=rings, max_cell=46, font=17),
                 cap, sub, hold, side=MapView(side, 'Variables', headers=('name', 'value'), empty='(none yet)'), legend=legend if e['phase'] == 2 else legend[:1])
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                 # both first attempts pass all three samples
        assert single(nums) == wrong_trick(nums) == above_zero(nums) == want
    assert single(HARD_TRICK) == {10, 13} and wrong_trick(HARD_TRICK) == {7, 0}
    assert single(HARD_SIGN) == {7, LOW + 7} and above_zero(HARD_SIGN) == {0, LOW}
    return [
        (build(HARD_TRICK, f'Hard example: nums = {HARD_TRICK}. The two single numbers differ in three places. Answer 13 and 10.', NOTES_TRICK),
         "The two single numbers differ in three places. x & (x - 1) looks a lot like x & -x, and it passes all three samples, but it "
         "removes the lowest 1 where you wanted to keep it. Here it answers 7 and 0. The answer is 13 and 10."),
        (build(HARD_SIGN, f'Hard example: nums = {HARD_SIGN}. Columns 30 to 3 are all 0, so they share one.', NOTES_SIGN),
         "The two single numbers differ only in the sign. Testing whether the bit is greater than 0 passes all three samples, but in "
         "a 32-bit language the sign bit counts as negative, so it answers 0 and -2147483648. The answer is -2147483641 and 7."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'nums = {MAIN}. Every number appears twice, except two of them.')
    finish(sc, 260, "Watch column 1 after everything has been XORed: 3 and 5 differ there, so splitting the list by that column puts them in different groups.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
