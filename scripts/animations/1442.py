#!/usr/bin/env python3
"""#1442 Count Triplets That Can Form Two Arrays of Equal XOR: if the whole piece is 0, every cut works.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from functools import reduce
from itertools import accumulate
from operator import xor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [2, 3, 1, 6, 7]                                           # LeetCode example 1
SAMPLES = [(MAIN, 4), ([1, 1, 1, 1, 1], 10)]

# Hard example (interactive page only). The first attempt passes both of LeetCode's examples.
# Notes are keyed by (i, k), or by 'start' / 'done', and hold the frame.
# For each prefix value, remember only the first and the last place where it came up.
HARD = [5, 5, 3, 3, 6, 6]
NOTES = {
    'start': "Three pairs in a row. Watch how often the 0 comes up in the lower row.",
    (0, 5): "The first 0 and the last one. If you only remember those two, you'll find this piece.",
    (2, 5): "This piece starts at the second 0 of four. It's neither the first nor the last one before place 6, so it's easy to miss.",
    'done': "Look only at the first and the latest place of each value, and you'd return 11.",
}


def by_cutting(arr):
    """The slow, certain answer: every triplet (i, j, k), with both sides worked out from the start."""
    n = len(arr)
    return [(i, j, k) for i in range(n) for j in range(i + 1, n) for k in range(j, n) if reduce(xor, arr[i:j]) == reduce(xor, arr[j:k + 1])]


def first_and_last(arr):
    """The first attempt: pair each place with the first and the latest earlier place that has the same prefix value."""
    first, last, count = {}, {}, 0
    for x, p in enumerate([0, *accumulate(arr, xor)]):
        if p in last:
            count += sum(x - y - 1 for y in {first[p], last[p]})
        first.setdefault(p, x)
        last[p] = x
    return count


def trace(arr):
    events, st = [], dict(prefix=[], count=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, prefix=list(st['prefix']), count=st['count'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def countTriplets(self, arr: list[int]) -> int:
            prefix = [0] + list(accumulate(arr, xor))
            st['prefix'] = prefix                               # display only
            rec('start')
            for at in range(1, len(prefix)):                    # display only: show the values one by one
                rec('prefix', at=at)
            count = 0
            n = len(arr)
            for i in range(n):
                for k in range(i + 1, n):
                    if prefix[i] == prefix[k + 1]:
                        count += k - i
                        st['count'] = count                     # display only
                        rec('hit', i=i, k=k)
                    else:                                       # display only
                        rec('miss', i=i, k=k)
            try:                                                # so the step is tied to the return line
                return count
            finally:
                rec('done')

    assert Solution().countTriplets(arr) == len(by_cutting(arr))
    return events


def words(e, arr, note, seen):
    k_ = e['kind']
    first = k_ not in seen
    seen.add(k_)
    p = e['prefix']
    if k_ == 'start':
        return ("Take a piece of the array and cut it in two. Count the cuts where both sides have the same XOR.",
                note or "XOR compares two numbers bit by bit. Equal bits give 0, different bits give 1. So equal numbers cancel out.", KEY if note else 3.4)
    if k_ == 'prefix':
        a = e['at']
        return (f"The first {a} number{'' if a == 1 else 's'} together: {p[a - 1]} XOR {arr[a - 1]} is {p[a]}.",
                "Each value builds on the one before, so this row takes a single pass." if a == 1 else "It's 0 again, so these numbers cancel out." if p[a] == 0 else '', 1.8 if a < 4 else 1.4)
    if k_ == 'done':
        return f"All pieces are checked. There are {e['count']} triplets.", note or 'We never had to try the cuts one by one.', END
    i, k = e['i'], e['k']
    if k_ == 'miss':
        return (f"Places {i} to {k}: {p[i]} before them, {p[k + 1]} after them. That's different, so no cut works.",
                "Something is left over, so the two sides can't be equal." if first else '', 2.0 if first else 0.9)
    return (f"Places {i} to {k}: {p[i]} before them, and {p[k + 1]} after them. So this piece cancels out, and {'its only cut works' if k - i == 1 else 'both cuts work' if k - i == 2 else f'all {k - i} cuts work'}.",
            note or ("If everything together is 0, the two sides must be the same. It doesn't matter where you cut." if first else ''), KEY if note or first else 1.8)


def build(arr, subtitle, notes=None):
    n = len(arr)
    bits = max(max(arr), 1).bit_length()
    sc = Scene('#1442 Count Triplets: does the piece cancel out?', subtitle, side_width=270)
    legend = [(ACTIVE, 'the piece i to k'), (style('good')[1], 'cancels out'), (style('window')[1], 'compared')]
    seen = set()
    for e in trace(arr):
        kind, p = e['kind'], e['prefix']
        note = (notes or {}).get((e['i'], e['k']) if 'i' in e else kind, '')
        cells, looks, rows, title, heads = {}, {}, [], 'The bits', ('number', 'bits')
        shown = [v if kind != 'start' or x == 0 else None for x, v in enumerate(p)]
        if kind == 'start':
            looks = {(0, 0): 'good'}
            rows = [('2', '10'), ('3', '11'), ('2 XOR 3', '01, so 1', 'good')] if arr[:2] == [2, 3] else [(arr[0], f'{arr[0]:0{bits}b}'), (arr[1], f'{arr[1]:0{bits}b}'), (f'{arr[0]} XOR {arr[1]}', f'{arr[0] ^ arr[1]:0{bits}b}', 'good')]
        if kind == 'prefix':
            a = e['at']
            shown = [v if x <= a else None for x, v in enumerate(p)]
            cells = {x: 'active' if x == a - 1 else 'window' for x in range(a)}
            looks = {(0, a): 'active', (0, a - 1): 'window'}
            rows = [(f'{p[a - 1]} before', f'{p[a - 1]:0{bits}b}', 'window'), (f'{arr[a - 1]} new', f'{arr[a - 1]:0{bits}b}', 'active'), (f'{p[a]} together', f'{p[a]:0{bits}b}')]
        if kind in ('hit', 'miss'):
            i, k = e['i'], e['k']
            cells = {x: 'good' if kind == 'hit' else 'active' for x in range(i, k + 1)}
            looks = {(0, i): 'good' if kind == 'hit' else 'window', (0, k + 1): 'good' if kind == 'hit' else 'window'}
            title, heads = ('Every cut works', ('cut at', 'left = right')) if kind == 'hit' else ('Not 0', ('', ''))
            if kind == 'hit':
                rows = [(f'j = {j}', f'{reduce(xor, arr[i:j])} = {reduce(xor, arr[j:k + 1])}', 'good') for j in range(i + 1, k + 1)]
            else:
                rows = [('all of it', str(p[i] ^ p[k + 1]))]
        if kind == 'done':
            title, heads = 'All pieces', ('i to k', 'cuts')
            rows = [(f'{f["i"]} to {f["k"]}', str(f['k'] - f['i']), 'good') for f in pieces(arr)]
        cap, sub, hold = words(e, arr, note, seen)
        sc.frame([ArrayView(arr, cells, title='arr', cell=48),
                  DPTableView([shown], row_labels=['XOR'], col_labels=[str(x) for x in range(n + 1)], styles=looks, max_cell=48, gap=5, title='XOR of the first 0, 1, 2, ... numbers')],
                 cap, sub, hold, side=MapView(rows, title, headers=heads, empty=''), counters={'triplets': e['count']}, legend=legend)
    return sc


def pieces(arr):
    """The pieces that cancel out, for the last frame."""
    p = [0, *accumulate(arr, xor)]
    return [dict(i=i, k=k) for i in range(len(arr)) for k in range(i + 1, len(arr)) if p[i] == p[k + 1]]


def hard():
    """A harder input for the interactive page (scripts/motion_build.py)."""
    for arr, want in SAMPLES:                                   # the first attempt passes LeetCode's examples
        assert len(by_cutting(arr)) == first_and_last(arr) == want
    assert len(by_cutting(HARD)) == 14 and first_and_last(HARD) == 11
    return (build(HARD, 'Hard example: arr = [5,5,3,3,6,6]. Answer: 14.', NOTES),
            "To save a loop, remember for each value in the lower row where it came up first and where it came up last, and pair each new place with those two. "
            "That passes both of LeetCode's examples, because no value comes up more than three times there. Here the 0 comes up four times, and you'd return 11, not 14.")


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: arr = [2,3,1,6,7]')
    finish(sc, 1442, "Watch places 0 to 2: the value before them and the value after them are both 0. So the piece cancels out, and both cuts work.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
