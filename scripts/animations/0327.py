#!/usr/bin/env python3
"""#327 Count of Range Sum: count the pairs of running totals just before each merge.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLES = [(([-2, 5, -1], -2, 2), 3), (([0], 0, 0), 1)]      # LeetCode examples 1 and 2

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, lo, hi, position of the left total) or by kind, replace the second
# caption line and hold the frame.
# 1) Sorting all the totals at once and counting the close pairs, which forgets which came later.
HARD_ORDER = ([5, -7, 3, -2, 6], 1, 3)
NOTES_ORDER = {
    ('across', 0, 6): "These halves are sorted, but the right half still came later. Sort everything at once and you'd lose that.",
    ('count', 0, 3, 0): "The totals 0 and -2 are 2 apart, but the later one is smaller. The sum is -2, so it doesn't count.",
    'done': "Sort all six totals and count the pairs that are 1 to 3 apart, and you'd get 6. Half of those go backwards.",
}
# 2) Keeping the running totals in 32 bits, where they wrap round.
HARD_WIDE = ([2147483647, 2147483647, 2, -7], 0, 5)
NOTES_WIDE = {
    'start': "After three numbers the total is 4,294,967,296. In 32 bits that wraps round to exactly 0.",
    ('count', 0, 5, 0): "In 32 bits, the total after three numbers would be 0 here, and it would look like a sum of 0.",
    'done': "With 32-bit totals you'd get 2, because the first three numbers would seem to add up to 0.",
}


def every_stretch(nums, lower, upper):
    """The definition: add up every stretch."""
    return sum(lower <= sum(nums[a:b]) <= upper for a in range(len(nums)) for b in range(a + 1, len(nums) + 1))


def totals(nums):
    out = [0]
    for x in nums:
        out.append(out[-1] + x)
    return out


def sort_everything(nums, lower, upper):
    """The first attempt that sorts all the totals and counts pairs the right distance apart."""
    p = sorted(totals(nums))
    return sum(lower <= p[b] - p[a] <= upper for a in range(len(p)) for b in range(a + 1, len(p)))


def in_32_bits(nums, lower, upper):
    """The right pairs, with totals that wrap round like a 32-bit int."""
    wrap = lambda x: (x + 2**31) % 2**32 - 2**31
    p = [wrap(x) for x in totals(nums)]
    return sum(lower <= wrap(p[b] - p[a]) <= upper for a in range(len(p)) for b in range(a + 1, len(p)))


def trace(nums, lower, upper):
    events, st = [], {'found': 0}
    prefix, tag = [], []

    def rec(kind, lo=0, hi=0, mid=0, i=None, j=None, k=None):
        events.append(dict(kind=kind, prefix=list(prefix), tag=list(tag), lo=lo, hi=hi, mid=mid, i=i, j=j, k=k, **st))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def countRangeSum(self, nums: list[int], lower: int, upper: int) -> int:
            nonlocal prefix, tag
            prefix = [0] * (len(nums) + 1)
            for i, n in enumerate(nums):
                prefix[i + 1] = prefix[i] + n
            tag = list(range(len(prefix)))                      # display only: how many numbers each total covers
            rec('start')

            def merge_count(lo: int, hi: int) -> int:
                if hi - lo <= 1:
                    return 0
                mid = lo + (hi - lo) // 2
                count = merge_count(lo, mid) + merge_count(mid, hi)
                rec('across', lo, hi, mid)
                j = k = mid
                for i in range(lo, mid):
                    while j < hi and prefix[j] - prefix[i] < lower:
                        j += 1
                    rec('j', lo, hi, mid, i, j)
                    while k < hi and prefix[k] - prefix[i] <= upper:
                        k += 1
                    rec('k', lo, hi, mid, i, j, k)
                    count += k - j
                    st['found'] += k - j                        # display only
                    rec('count', lo, hi, mid, i, j, k)
                tag[lo:hi] = sorted(tag[lo:hi], key=lambda t: (totals(nums)[t], t))   # display only
                prefix[lo:hi] = sorted(prefix[lo:hi])
                rec('merge', lo, hi, mid)
                return count

            try:                                                # so the step is tied to the return line
                return merge_count(0, len(prefix))
            finally:
                rec('done')

    assert Solution().countRangeSum(nums, lower, upper) == every_stretch(nums, lower, upper) == st['found']
    return events


def words(e, nums, lower, upper, notes):
    k, lo, hi, mid, i, p = e['kind'], e['lo'], e['hi'], e['mid'], e['i'], e['prefix']
    top = hi - lo == len(p)
    names = lambda a, b: ', '.join(f'{x:,}' for x in p[a:b])
    note = None
    if notes:
        note = notes.get(k) or notes.get((k, lo, hi)) or notes.get((k, lo, hi, i))
    if k == 'start':
        return (f"Start with the running totals: 0, then each number added on. There are {len(p)} of them.",
                note or "The sum of any stretch is a later total minus an earlier one.", KEY if note else STEP)
    if k == 'across':
        if hi - lo == 2:
            return (f"One total on each side: {names(lo, mid)} on the left, and {names(mid, hi)}, which came later.",
                    note or "A single total is already sorted, so this is where the counting starts.", KEY if note else STEP)
        return (f"Two halves, each sorted: {names(lo, mid)} on the left and {names(mid, hi)} on the right.",
                note or ("Inside a half the order is gone, but everything on the right still came later in the list." if top else
                         "Everything on the right came later in the list."), KEY if note or top else STEP)
    if i is not None:
        x, a, b = p[i], p[i] + lower, p[i] + upper
    if k == 'j':
        j = e['j']
        cap = f"The left total is {x:,}. So we want right totals from {a:,} to {b:,}."
        return (cap, f"j stops at {p[j]:,}, the first one that isn't too small." if j < hi else
                "j goes past the end: all of them are too small.", 1.0)
    if k == 'k':
        kk = e['k']
        return (f"k stops at {p[kk]:,}, the first one that's too big." if kk < hi else "k goes past the end: none of them is too big.",
                "", 0.9)
    if k == 'count':
        c = e['k'] - e['j']
        if c == 0:
            return "j and k are in the same place, so nothing fits.", note or "", KEY if note else 0.9
        if c == 1:
            t, y = sorted((e['tag'][i], e['tag'][e['j']])), p[e['j']]
            part = nums[t[0]:t[1]]
            cap = f"One total is between j and k. The sum is {y:,} minus {x:,}, which is {y - x:,}." if x >= 0 else \
                  f"One total is between j and k: {y:,}. It's {y - x:,} more than {x:,}." if y >= x else \
                  f"One total is between j and k: {y:,}. It's {x - y:,} less than {x:,}."
            sub = "That's the stretch " + ('with just the number ' + f'{part[0]:,}' if len(part) == 1 else ', '.join(f'{v:,}' for v in part)) + ", shown at the top."
        else:
            cap = f"{c} totals are between j and k, so that's {c} more sums that fit."
            sub = "We count the whole group at once, without checking each one."
        big = note or (notes is None and (top or i == 0))
        return cap, note or sub, KEY if big else STEP
    if k == 'merge':
        return (f"Now merge them: {names(lo, hi)}.",
                note or ("Every pair inside this part has been counted, so its order doesn't matter any more." if not top else
                         "Everything has been counted."), 1.0)
    return (f"{e['found']} range sum{'' if e['found'] == 1 else 's'} land{'s' if e['found'] == 1 else ''} between {lower} and {upper}.",
            note or "Each half was sorted first, so whole groups could be counted at once.", END)


def build(nums, lower, upper, subtitle, notes=None):
    n = len(nums) + 1
    wide = max(map(abs, totals(nums))) > 9999
    sc = Scene('#327 Count of Range Sum: count just before you merge', subtitle, side_width=250)
    legend = [(style('window')[1], 'left half'), (style('gold')[1], 'right half (came later)'), (style('good')[1], 'fits')]
    size = 82 if wide else min(66, 520 // (n + 1))
    for e in trace(nums, lower, upper):
        k, lo, hi, mid, i, j, kk = (e[x] for x in ('kind', 'lo', 'hi', 'mid', 'i', 'j', 'k'))
        st, ns, ptr = {}, {}, {}
        if hi:
            st = {q: 'muted' for q in range(n)}
            st |= {q: 'window' for q in range(lo, mid)} | {q: 'gold' for q in range(mid, hi)}
            if k == 'merge':
                st |= {q: 'plain' for q in range(lo, hi)}
        if i is not None:
            st[i] = 'active'
            ptr = {'i': i, 'j': j} | ({'k': kk} if kk is not None else {})
        if k == 'count':
            st |= {q: 'good' for q in range(j, kk)}
            if kk - j == 1:
                a, b = sorted((e['tag'][i], e['tag'][j]))
                ns = {q: 'good' for q in range(a, b)}
        main = [TextView(['nums'], size=14), ArrayView(nums, styles=ns, cell=size - 10 if not wide else 82, indices=False),
                TextView(['Running totals ("after 2" means the first two numbers added up)'], size=14),
                ArrayView(e['prefix'] + ['end'], styles=st | {n: 'muted'}, pointers=ptr, cell=size, indices=False,
                          subs={q: f'after {t}' for q, t in enumerate(e['tag'])}, cuts=[mid] if hi and k != 'merge' else ())]
        rows = [('lower', lower), ('upper', upper)]
        if i is not None:
            x = e['prefix'][i]
            rows += [('left total', f'{x:,}', 'active'), ('want from', f'{x + lower:,}', 'window'), ('up to', f'{x + upper:,}', 'window')]
            if kk is not None:
                rows.append(('k - j', kk - j, 'good' if kk > j else 'bad'))
        cap, sub, hold = words(e, nums, lower, upper, notes)
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Which totals fit?', headers=('name', 'value')),
                 counters={'count': e['found']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for args, want in SAMPLES:                                 # both shortcuts pass both samples
        assert every_stretch(*args) == sort_everything(*args) == in_32_bits(*args) == want
    assert every_stretch(*HARD_ORDER) == 3 and sort_everything(*HARD_ORDER) == 6
    assert every_stretch(*HARD_WIDE) == 1 and in_32_bits(*HARD_WIDE) == 2
    return [
        (build(*HARD_ORDER, 'nums = [5, -7, 3, -2, 6], limits 1 to 3. Hard example: the later total is often the smaller one.', NOTES_ORDER),
         "The totals go up and down, so sorting them all at once mixes up which came first. Doing that passes both samples, but here "
         "it gives 6. The answer is 3."),
        (build(*HARD_WIDE, 'nums = [2147483647, 2147483647, 2, -7], limits 0 to 5. Hard example: totals too big for 32 bits.', NOTES_WIDE),
         "The first three numbers add up to exactly 2 to the power 32. With 32-bit totals that looks like 0 and gets counted, so you'd "
         "get 2. The answer is 1."),
    ]


def main():
    args = cli()
    (nums, lower, upper), _ = SAMPLES[0]
    sc = build(nums, lower, upper, f'nums = {nums}, lower = {lower}, upper = {upper}. How many stretches add up to something in between?')
    finish(sc, 327, "Watch the last merge: both halves are sorted, yet everything on the right still came later. That's the moment to count.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
