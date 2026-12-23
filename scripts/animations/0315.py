#!/usr/bin/env python3
"""#315 Count of Smaller Numbers After Self: right to left, with a count per rank in a Fenwick tree.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [5, 2, 6, 1]                                            # LeetCode example 1
SAMPLES = [MAIN, [-1], [-1, -1]]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (kind, position in nums) and hold the frame.
# 1) Remembering whether a number was there, not how often.
HARD_TWICE = [4, -1, 6, 2, -1, 2, -1, 6]
NOTES_TWICE = {
    ('seen', 4): "This is the second -1. In a set it would disappear. Here the count for rank 1 goes up to 2.",
    ('answer', 3): "Two smaller numbers, and both are -1. A set holds only one of them, so you'd answer 1.",
    ('answer', 0): "2, 2 and three times -1 make 5. A set knows only the values -1 and 2, so you'd answer 2.",
}
# 2) One more than the answer of the next smaller number.
HARD_CHAIN = [6, 8, 2, 5, 1, 3, 7, 4]
NOTES_CHAIN = {
    ('answer', 3): "1, 3 and 4 are smaller. The next smaller number is the 1, and its answer is 0. So 0 + 1 would miss the 3 and the 4.",
    ('answer', 1): "The next smaller number is the 2, and its answer is 1. So you'd say 2. But 5, 3, 7 and 4 are smaller than 8 as well.",
    ('answer', 0): "Every number after it, apart from 8 and 7, is smaller. Going by the next smaller number, you'd answer 2.",
}


def smaller_after(nums):
    """The slow, certain answer."""
    return [sum(x < v for x in nums[i + 1:]) for i, v in enumerate(nums)]


def with_a_set(nums):
    """First attempt 1: a set of the numbers seen so far."""
    return [len({x for x in nums[i + 1:] if x < v}) for i, v in enumerate(nums)]


def next_smaller(nums):
    """First attempt 2: one more than the answer of the next smaller number."""
    out = [0] * len(nums)
    for i in range(len(nums) - 1, -1, -1):
        j = next((j for j in range(i + 1, len(nums)) if nums[j] < nums[i]), None)
        out[i] = 0 if j is None else out[j] + 1
    return out


def trace(nums):
    events = []
    st = {'pos': None, 'read': [], 's': 0}

    def rec(kind, **kw):
        events.append(dict(kind=kind, bit=list(st['bit']), pos=st['pos'], result=list(st['result']), read=list(st['read']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def countSmaller(self, nums):
            st['bit'], st['result'] = [], []
            sorted_unique = sorted(set(nums))
            rank = {v: i + 1 for i, v in enumerate(sorted_unique)}
            n = len(sorted_unique)
            st['bit'] = [0] * (n + 1)
            rec('ranks', rank=rank)
            bit = [0] * (n + 1)
            st['bit'] = bit

            def update(i):
                r = i
                while i <= n:
                    bit[i] += 1
                    rec('write', i=i, r=r)
                    i += i & -i

            def query(i):
                s = 0
                top = i
                while i > 0:
                    s += bit[i]
                    rec('read', i=i, s=s, top=top)
                    st['read'].append(i)
                    i -= i & -i
                return s

            result = []
            st['result'] = result
            st['pos'] = len(nums)
            for v in reversed(nums):
                r = rank[v]
                st['pos'] -= 1
                st['read'] = []
                rec('pick', v=v, r=r)
                result.append(query(r - 1))
                rec('answer', v=v, r=r)
                st['read'] = []
                update(r)
                rec('seen', v=v, r=r)
            st['pos'] = None
            try:                                               # so the last step is tied to the return line
                return result[::-1]
            finally:
                rec('done')

    assert Solution().countSmaller(nums) == smaller_after(nums)
    # 'seen' repeats the picture of the last write, so fold the two into one step
    out = []
    for e in events:
        if e['kind'] == 'seen':
            out[-1]['last'] = True
        else:
            out.append(e)
    return out


def covers(i):
    lo = i - (i & -i) + 1
    return (lo, i)


def ranks(a, b):
    return f'rank {a}' if a == b else f'ranks {a} to {b}'


def people(k):
    return '1 number' if k == 1 else f'{k} numbers'


def words(e, nums, notes):
    k, own, notes = e['kind'], notes is None, notes or {}
    if k == 'ranks':
        return ("Sort the different values and number them from 1. That number is the rank.",
                "The tree keeps count of the ranks seen so far. Each entry adds up one or more ranks.", 2.6 if own else 2.0)
    if k == 'done':
        return (f"Every number has its answer: {smaller_after(nums)}.",
                "The code collects them from right to left, so it turns the list around at the end.", END)
    if k == 'pick':
        v, r = e['v'], e['r']
        first = e['pos'] == len(nums) - 1
        if r == 1:
            return f"{v} has rank 1. No rank is lower, so there's nothing to add up.", "Start at the right end, because everything to the right has to be known." if first and own else '', 2.0 if first and own else 1.0
        return (f"{v} has rank {r}. How many numbers with {ranks(1, r - 1)} have we seen?",
                "Start at the right end, because everything to the right has to be known." if first and own else '', 2.0 if first and own else 1.0)
    if k == 'read':
        lo, hi = covers(e['i'])
        c = e['bit'][e['i']]
        more = f", {e['s']} together" if e['read'] else ''
        rest = "That's all of them." if lo == 1 else f"Next comes entry {lo - 1}."
        return f"Entry {e['i']} counts {ranks(lo, hi)}: {people(c)}{more}. {rest}", '', 1.0
    if k == 'answer':
        note = notes.get(('answer', e['pos']))
        s = e['result'][-1]
        if own and e['pos'] == 0:
            return "So 2 numbers after the 5 are smaller. Its answer is 2.", "They're the 2 and the 1. The 6 has been seen too, but its rank is higher, so it wasn't counted.", KEY
        return (f"So the answer for {e['v']} is {s}." if s else f"No smaller number has been seen. The answer for {e['v']} is 0."), note or '', KEY if note else 1.0
    lo, hi = covers(e['i'])
    note = notes.get(('seen', e['pos'])) if e.get('last') else None
    v = nums[e['pos']]
    if e['i'] == e['r']:
        first = own and e['pos'] == len(nums) - 1
        return (f"Now {v} has been seen too. Add 1 to entry {e['i']}, which counts {ranks(lo, hi)}.",
                note or ("Every other entry that contains this rank has to be told as well." if first else ''), KEY if note else 1.6 if first else 1.0)
    return f"Entry {e['i']} counts {ranks(lo, hi)}, so it gets 1 more as well.", note or '', KEY if note else 0.8


def build(nums, subtitle, notes=None):
    sc = Scene('#315 Count of Smaller Numbers: ask, then remember', subtitle)
    legend = [(ACTIVE, 'this number, this entry'), (style('window')[1], 'ranks it counts'), (style('good')[1], 'answer known')]
    values = sorted(set(nums))
    m = len(values)
    size = 50 if len(nums) > 4 else 56
    for e in trace(nums):
        k, pos = e['kind'], e['pos']
        done = len(e['result'])
        first = len(nums) - done                               # answers are known from here on
        ns = {i: 'muted' for i in range(len(nums)) if pos is not None and i > pos}
        if pos is not None:
            ns[pos] = 'active'
        ans = [''] * first + e['result'][::-1]
        ast = {i: 'good' for i in range(first, len(nums))}
        seen = nums[pos + (0 if k == 'write' else 1):] if pos is not None else (nums if k == 'done' else [])
        rows = [values, [seen.count(v) for v in values], [f'{a}-{b}' if a != b else str(a) for a, b in map(covers, range(1, m + 1))], e['bit'][1:]]
        st = {}
        if k == 'pick':
            st[(0, e['r'] - 1)] = 'active'
        if k in ('read', 'answer'):
            for i in e['read'] + ([e['i']] if k == 'read' else []):
                lo, hi = covers(i)
                st.update({(1, c - 1): 'window' for c in range(lo, hi + 1)})
                st[(3, i - 1)] = 'window'
        if k == 'answer':
            st[(0, e['r'] - 1)] = 'active'
        if k == 'read':
            st[(3, e['i'] - 1)] = 'active'
        if k == 'write':
            lo, hi = covers(e['i'])
            st.update({(1, c - 1): 'window' for c in range(lo, hi + 1)})
            st[(0, e['r'] - 1)] = st[(3, e['i'] - 1)] = 'active'
        table = DPTableView(rows, row_labels=['value', 'seen', 'covers', 'tree'], col_labels=[str(c) for c in range(1, m + 1)],
                            styles=st, max_cell=46, font=17, gap=6)
        cap, sub, hold = words(e, nums, notes)
        sc.frame([ArrayView(nums, styles=ns, title='nums  ', indices=False, cell=size),
                  ArrayView(ans, styles=ast, title='answer', indices=False, cell=size), table],
                 cap, sub, hold, counters={'seen': len(seen)}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums in SAMPLES:                                       # both first attempts pass LeetCode's examples
        assert with_a_set(nums) == next_smaller(nums) == smaller_after(nums)
    assert smaller_after(HARD_TWICE) == [5, 0, 4, 2, 0, 1, 0, 0] and with_a_set(HARD_TWICE) == [2, 0, 2, 1, 0, 1, 0, 0]
    assert smaller_after(HARD_CHAIN) == [5, 6, 1, 3, 0, 0, 1, 0] and next_smaller(HARD_CHAIN) == [2, 2, 1, 1, 0, 0, 1, 0]
    return [
        (build(HARD_TWICE, 'Hard example: the same numbers come up again and again, and some are negative.', NOTES_TWICE),
         "A set of the numbers seen so far passes LeetCode's examples. Here it forgets that -1 was there three times and 2 twice. "
         f"You'd answer {with_a_set(HARD_TWICE)}. The answer is {smaller_after(HARD_TWICE)}."),
        (build(HARD_CHAIN, 'Hard example: the next smaller number doesn\'t know about the ones behind it.', NOTES_CHAIN),
         "Taking the answer of the next smaller number and adding 1 passes LeetCode's examples. It misses every number between the two "
         f"values. You'd answer {next_smaller(HARD_CHAIN)}. The answer is {smaller_after(HARD_CHAIN)}."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f"nums = {MAIN}. Columns are ranks. 'covers' says which ranks an entry of the tree adds up.")
    finish(sc, 315, "Watch the last number, the 5: the 6 has been seen as well, but its rank is higher, so only the 2 and the 1 are counted.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
