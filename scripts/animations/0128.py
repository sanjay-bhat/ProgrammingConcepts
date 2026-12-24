#!/usr/bin/env python3
"""#128 Longest Consecutive Sequence: only the first number of a run counts the run.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [100, 4, 200, 1, 3, 2]                                    # LeetCode example 1
SAMPLES = [(MAIN, 4), ([0, 3, 7, 2, 5, 8, 4, 6, 0, 1], 9), ([1, 0, 1, 2], 3)]

# Hard examples (interactive page only). The first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind of step, number), or by the kind alone, and hold the frame.
# 1) Looping over the list and not over the set: the right answer, but the same run is counted again and again.
HARD_COPIES = [2, 1, 1, 6, 1, 1, 3, 1, 5, 4, 1]
NOTES_COPIES = {
    'start': "The 1 is in the list six times. How often should its run be counted?",
    ('begin', 1): "The set has only one 1 left, so this run is counted once. Going through the list, you'd do it six times.",
    ('skip', 2): "The run has been counted already. One look is enough to know that.",
    'done': "Going through the list takes 47 look-ups. With 50,000 copies of the 1, it would be billions.",
}
# 2) Counting up from the smallest number until there's a gap.
HARD_SPREAD = [-10 ** 9, 7, 5, 10 ** 9, 0, 6, 4, -1]
NOTES_SPREAD = {
    'start': "The smallest number has no neighbor at all. The longest run is somewhere in the middle.",
    ('begin', 4): "4 isn't the smallest number, but it's the first one of its run. That's what counts.",
    ('best', -10 ** 9): "Start only at the smallest number, and this would be the end of it: 1.",
    'done': "We never went through the numbers in the gaps. There are almost two billion of them.",
}


def by_sorting(nums):
    """The certain answer: sort, and measure the runs."""
    best = length = 0
    last = None
    for x in sorted(set(nums)):
        length = length + 1 if last is not None and x == last + 1 else 1
        best, last = max(best, length), x
    return best


def loop_over_list(nums):
    """First attempt 1: the start check is there, but the loop goes over the list. Returns (answer, look-ups)."""
    s, best, looks = set(nums), 0, 0
    for n in nums:
        looks += 1
        if n - 1 not in s:
            length = 1
            looks += 1
            while n + length in s:
                length += 1
                looks += 1
            best = max(best, length)
    return best, looks


def from_smallest(nums):
    """First attempt 2: count up from the smallest number, until one is missing."""
    s, n = set(nums), min(nums)
    while n in s:
        n += 1
    return n - min(nums)


def trace(nums):
    events = []
    want = by_sorting(nums)
    st = dict(best=0, looks=0, runs=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, best=st['best'], looks=st['looks'], runs=list(st['runs']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def longestConsecutive(self, nums):
            num_set = set(nums)
            best = 0
            rec('start')
            for n in num_set:
                st['looks'] += 1                                 # display only
                if n - 1 not in num_set:
                    rec('begin', n=n, cur=n, length=1)
                    cur, length = n, 1
                    while cur + 1 in num_set:
                        cur += 1
                        length += 1
                        st['looks'] += 1                         # display only
                        rec('more', n=n, cur=cur, length=length)
                    st['looks'] += 1                             # display only: the look-up that ended the loop
                    st['runs'].append((n, cur, length))
                    better = length > best                       # display only
                    st['best'] = max(st['best'], length)
                    best = max(best, length)
                    rec('best', n=n, cur=cur, length=length, better=better)
                else:                                            # display only
                    rec('skip', n=n)
            rec('done')
            return best

    assert Solution().longestConsecutive(nums) == want
    return events


def big(x):
    """Readable text for the very large numbers."""
    for near in (-10 ** 9, 10 ** 9):
        if abs(x - near) <= 1:
            return {0: '', 1: 'the number after ', -1: 'the number before '}[x - near] + ('-' if near < 0 else '') + '1 billion'
    return str(x)


def cap1(s):
    return s[0].upper() + s[1:]


def words(e, nums, note, first_skip):
    k = e['kind']
    if k == 'start':
        gone = len(nums) - len(set(nums))
        return ("Put all the numbers into a set. It answers at once whether a number is there.",
                note or (f"{gone} copies are gone now." if gone else "Below, the set is drawn in order of size, so you can see the runs. The code doesn't sort anything."), KEY)
    if k == 'done':
        n, cur, length = max(e['runs'], key=lambda r: r[2])
        return f"The longest run goes from {big(n)} to {big(cur)}, so the answer is {e['best']}. It took {e['looks']} look-ups.", note or "Each run was counted once, by its first number.", END
    n = e['n']
    if k == 'begin':
        return f"{big(n)}: is {big(n - 1)} in the set? No. So a run starts here, and we count it.", note, KEY if note or n == min(nums) else STEP
    if k == 'skip':
        return (f"{big(n)}: is {big(n - 1)} in the set? Yes. So the run doesn't start here, and we skip it.",
                note or ("Its first number has done the counting, or will do it." if first_skip else ''), KEY if note or first_skip else 1.0)
    if k == 'more':
        return f"{big(e['cur'])} is in the set too. The run is {e['length']} long.", note, STEP if e['length'] < 4 else 1.0
    return (f"{cap1(big(e['cur'] + 1))} isn't there. The run that starts at {big(n)} is {e['length']} long.",
            note or ("That's the longest so far." if e['better'] else f"The best is still {e['best']}."), KEY if note else STEP)


def build(nums, subtitle, notes=None):
    sc = Scene('#128 Longest Consecutive Sequence: count from the first number only', subtitle, side_width=250)
    notes = notes or {}
    line = []                                                    # the set in order of size, None for a gap
    for x in sorted(set(nums)):
        if line and x != line[-1] + 1:
            line.append(None)
        line.append(x)
    at = {x: i for i, x in enumerate(line) if x is not None}
    short = lambda x: {10 ** 9: '10^9', -10 ** 9: '-10^9'}.get(x, x)
    legend = [(ACTIVE, 'this number'), (style('good')[1], 'counted'), (style('muted')[1], 'gap')]
    first = True
    for e in trace(nums):
        k, n = e['kind'], e.get('n')
        note = notes.get((k, n), notes.get(k, ''))
        cells = {i: 'muted' for i, x in enumerate(line) if x is None}
        window = None
        if k in ('begin', 'more', 'best'):
            cells.update({i: 'good' for i in range(at[n], at[e['cur']] + 1)})
            window = (at[n], at[e['cur']]) if k == 'best' else None
        if k in ('begin', 'more'):
            cells[at[e['cur']]] = 'active'
        if k == 'skip':
            cells[at[n]], cells[at[n - 1]] = 'active', 'window'
        if k == 'done':
            a, b, _ = max(e['runs'], key=lambda r: r[2])
            cells.update({i: 'good' for i in range(at[a], at[b] + 1)})
            window = (at[a], at[b])
        rows = [(f'from {short(a)}', f'{length} long', *(['good'] if length == e['best'] else [])) for a, b, length in e['runs']]
        cap, sub, hold = words(e, nums, note, k == 'skip' and first)
        first = first and k != 'skip'
        sc.frame([ArrayView([short(x) for x in nums], {i: 'active' for i, x in enumerate(nums) if x == n}, title='nums', cell=44 if len(nums) > 8 else None),
                  ArrayView(['…' if x is None else short(x) for x in line], cells, {'n' if k == 'skip' else 'start': at[n]} if n is not None else {}, window=window, title='set ', indices=False,
                            cell=44 if len(line) > 8 else None)],
                 cap, sub, hold, side=MapView(rows, 'Runs', headers=('starts', 'length'), empty='(none yet)'),
                 legend=legend, counters={'look-ups': e['looks'], 'best': e['best']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                   # the first attempts pass LeetCode's examples
        assert by_sorting(nums) == loop_over_list(nums)[0] == from_smallest(nums) == want
    assert by_sorting(HARD_COPIES) == 6 and loop_over_list(HARD_COPIES) == (6, 47)
    assert trace(HARD_COPIES)[-1]['looks'] == 12
    assert loop_over_list([1] * 50000 + list(range(2, 201)))[1] > 10 ** 7       # and that's a run of only 200
    assert by_sorting(HARD_SPREAD) == 4 and from_smallest(HARD_SPREAD) == 1
    return [
        (build(HARD_COPIES, 'Hard example: nums = [2,1,1,6,1,1,3,1,5,4,1]. The 1 is there six times. Answer: 6.', NOTES_COPIES),
         "Build the set, but then go through the list. That gives the right answer for everything, and it's still a trap. Each copy of the 1 counts "
         "the whole run again: 47 look-ups here, and not 12. With 50,000 copies in front of a run of 50,000, you'd need 2.5 billion."),
        (build(HARD_SPREAD, 'Hard example: a lonely number at each end. Answer: 4.', NOTES_SPREAD),
         "Take the smallest number, and count up until one is missing. That passes all three of LeetCode's examples. Here the smallest number stands alone, "
         "so you'd return 1. The longest run is 4, 5, 6, 7. Every number without a neighbor below it can be the start of the longest run."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = [100,4,200,1,3,2]')
    finish(sc, 128, "Watch what happens at 2, 3 and 4: one look each, and they're skipped, because 1 has counted the run for them.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
