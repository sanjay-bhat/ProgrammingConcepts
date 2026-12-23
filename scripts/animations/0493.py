#!/usr/bin/env python3
"""#493 Reverse Pairs: right to left, with the doubles of the numbers seen so far in a Fenwick tree.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 3, 2, 3, 1]                                         # LeetCode example 1
SAMPLES = [MAIN, [2, 4, 3, 5, 1]]
NOTES_MAIN = {
    ('put', 4): "Its double goes in, not the 1 itself. So later we only have to ask what's smaller.",
    ('answer', 3): "The 2 stands for the last 1. Being above its double means being more than twice as large.",
    ('answer', 2): "There is a 2 in there, but it isn't smaller than 2. Exactly twice doesn't count.",
}

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (kind, position in nums) and hold the frame.
# 1) Halving instead of doubling, with the rounding of C#, Go and Rust.
HARD_HALF = [4, 0, -2, 1, 0, -1]
NOTES_HALF = {
    ('answer', 4): "If you halve instead, (0 - 1) / 2 is cut to 0 in most languages. That's harmless here, because -1 is a pair anyway.",
    ('answer', 2): "Half of -3 is cut to -1. So with halving, you'd count the last -1 here. But -2 isn't more than -2.",
    ('answer', 1): "With halving, you'd ask for numbers up to 0, and count the other 0 as well. But 0 isn't more than twice 0.",
}
# 2) Looking only at smaller numbers.
HARD_RISING = [-5, -4, -3, -3, 2]
NOTES_RISING = {
    ('put', 3): "The double of a negative number is further down, not further up.",
    ('answer', 2): "Two equal numbers, and still a pair: -3 is more than -6. Looking only at smaller numbers, you'd miss it.",
    ('answer', 1): "Both numbers behind it that count are larger than -4. Even so, -4 is more than twice each of them.",
    ('answer', 0): "It's the smallest number of all, and it still has three pairs.",
}


def brute(nums):
    """The slow, certain answer."""
    return sum(nums[i] > 2 * nums[j] for i in range(len(nums)) for j in range(i + 1, len(nums)))


def halving(nums):
    """First attempt 1: right <= (left - 1) / 2, where the division cuts towards 0 as in C#, Go and Rust."""
    return sum(nums[j] <= int((nums[i] - 1) / 2) for i in range(len(nums)) for j in range(i + 1, len(nums)))


def smaller_only(nums):
    """First attempt 2: only a smaller number can be the right half of a pair."""
    return sum(nums[j] < nums[i] and nums[i] > 2 * nums[j] for i in range(len(nums)) for j in range(i + 1, len(nums)))


def trace(nums):
    events = []
    st = {'pos': len(nums), 'read': [], 'bit': [], 'count': 0, 'inside': []}

    def rec(kind, **kw):
        events.append(dict(kind=kind, bit=list(st['bit']), pos=st['pos'], count=st['count'], read=list(st['read']),
                           inside=list(st['inside']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def reversePairs(self, nums):
            all_vals = sorted(set(nums) | {2 * x for x in nums})
            rank = {v: i + 1 for i, v in enumerate(all_vals)}
            st['bit'] = [0] * (len(rank) + 1)
            rec('ranks')
            n = len(all_vals)
            bit = [0] * (n + 1)
            st['bit'] = bit

            def update(i):
                r = i
                st['inside'].append(r)
                while i <= n:
                    bit[i] += 1
                    rec('write', i=i, r=r)
                    i += i & -i

            def query(i):
                s = 0
                while i > 0:
                    s += bit[i]
                    rec('read', i=i, s=s)
                    st['read'].append(i)
                    i -= i & -i
                return s

            count = 0
            for v in reversed(nums):
                st['pos'] -= 1
                st['read'] = []
                rec('pick', v=v, r=rank[v])
                count += query(rank[v] - 1)
                rec('answer', v=v, r=rank[v], found=count - st['count'], total=count)
                st['count'] = count
                st['read'] = []
                update(rank[2 * v])
            st['pos'] = None
            try:                                               # so the last step is tied to the return line
                return count
            finally:
                rec('done')

    got = Solution().reversePairs(nums)
    assert got == brute(nums)
    return events, got


def covers(i):
    return i - (i & -i) + 1, i


def span(i):
    a, b = covers(i)
    return f'rank {a}' if a == b else f'ranks {a} to {b}'


def words(e, nums, notes, first):
    k, pos = e['kind'], e['pos']
    if k == 'ranks':
        return ("Sort the numbers and their doubles together, and number them from 1. That number is the rank.",
                "'in' will count the doubles we've put in. The tree keeps sums of that row, so we can add up quickly.", 2.6 if first else 2.0)
    if k == 'done':
        return (f"Every number had its turn. There {'is 1 reverse pair' if e['count'] == 1 else 'are ' + str(e['count']) + ' reverse pairs'}.",
                "Each number needed one sum and one update, and both take only a few steps.", END)
    v = nums[pos]
    if k == 'pick':
        ask = f"Next is {v}" if pos < len(nums) - 1 else f"Start at the right end, with {v}"
        if e['r'] == 1:
            return f"{ask}. It's the smallest value there is, so nothing can be below it.", '', 1.3
        if not e['inside']:
            return f"{ask}. The collection of doubles is still empty.", '', 1.8
        return f"{ask}. How many of the doubles in the collection are smaller than {v}?", '', 1.4
    if k == 'read':
        lo, _ = covers(e['i'])
        rest = "That's all of them." if lo == 1 else f"Rank {lo - 1} and below are still missing, so read entry {lo - 1} next."
        return f"Entry {e['i']} covers {span(e['i'])} and holds {e['bit'][e['i']]}. {rest}", '', 1.0
    if k == 'answer':
        f = e['found']
        cap = {0: f"So {v} makes no pair.", 1: f"So {v} makes 1 pair. That's {e['total']} in all."}.get(f, f"So {v} makes {f} pairs. That's {e['total']} in all.")
        note = notes.get(('answer', pos), '')
        return cap, note, KEY if note else 1.2
    note = notes.get(('put', pos), '') if e['i'] == e['r'] else ''
    if e['i'] == e['r']:
        return f"Put in the double of {v}, which is {2 * v}. It has rank {e['r']}, so entry {e['i']} goes up by 1.", note, KEY if note else 1.2
    return f"Entry {e['i']} covers {span(e['i'])}, so it goes up by 1 as well.", '', 0.8


def build(nums, subtitle, notes, first=False):
    sc = Scene('#493 Reverse Pairs: how many doubles are smaller?', subtitle)
    legend = [(ACTIVE, 'this number, this entry'), (style('window')[1], 'ranks being added up'), (style('good')[1], 'smaller doubles found')]
    values = sorted(set(nums) | {2 * x for x in nums})
    m = len(values)
    events, _ = trace(nums)
    for e in events:
        k, pos = e['kind'], e['pos']
        ns = {i: 'muted' for i in range(len(nums)) if pos is not None and i > pos}
        if pos is not None and pos < len(nums):
            ns[pos] = 'active'
        inside = [e['inside'].count(c + 1) for c in range(m)]
        rows = [values, inside, [f'{a}-{b}' if a != b else str(a) for a, b in map(covers, range(1, m + 1))], e['bit'][1:]]
        st = {}
        if k == 'pick':
            st[(0, e['r'] - 1)] = 'active'
        if k in ('read', 'answer'):
            st[(0, values.index(nums[pos]))] = 'active'
            for i in e['read'] + ([e['i']] if k == 'read' else []):
                lo, hi = covers(i)
                for c in range(lo, hi + 1):
                    st[(1, c - 1)] = 'good' if inside[c - 1] else 'window'
                st[(3, i - 1)] = 'window'
        if k == 'read':
            st[(3, e['i'] - 1)] = 'active'
        if k == 'write':
            st[(0, e['r'] - 1)] = st[(1, e['r'] - 1)] = st[(3, e['i'] - 1)] = 'active'
        table = DPTableView(rows, row_labels=['value', 'in', 'covers', 'tree'], col_labels=[str(c) for c in range(1, m + 1)],
                            styles=st, max_cell=56, font=17, gap=6)
        cap, sub, hold = words(e, nums, notes, first)
        sc.frame([ArrayView(nums, styles=ns, title='nums ', cell=56), table], cap, sub, hold,
                 counters={'pairs': e['total'] if k == 'answer' else e['count']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums in SAMPLES:                                       # both first attempts pass LeetCode's examples
        assert halving(nums) == smaller_only(nums) == brute(nums)
    assert (brute(HARD_HALF), halving(HARD_HALF)) == (10, 12)
    assert (brute(HARD_RISING), smaller_only(HARD_RISING)) == (6, 0)
    return [
        (build(HARD_HALF, f'Hard example: nums = {HARD_HALF}. Zeros and negative numbers, where halving goes wrong.', NOTES_HALF),
         "To stay clear of large numbers, you might check whether the right number is at most (left - 1) / 2. That passes LeetCode's "
         "examples. But C#, Go and Rust cut the result towards 0, and then the two zeros count as a pair. You'd answer 12. The answer is 10."),
        (build(HARD_RISING, f'Hard example: nums = {HARD_RISING}. The numbers only go up, and there are still pairs.', NOTES_RISING),
         "It's tempting to look only at smaller numbers further right, and LeetCode's examples agree. Here the array is already in rising "
         "order, so you'd answer 0. But twice a negative number is smaller than the number itself. The answer is 6."),
    ]


def main():
    args = cli()
    assert trace(MAIN)[1] == 2
    sc = build(MAIN, f'nums = {MAIN}. A pair needs a left number that is more than twice the right one.', NOTES_MAIN, first=True)
    finish(sc, 493, "Watch the 2 in the middle: a 2 is already in the collection, but it isn't smaller, and exactly twice doesn't count.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
