#!/usr/bin/env python3
"""#259 3Sum Smaller: when the largest partner fits, every partner below it fits too.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The code only counts. The list of
triples on the right is there so the count can be checked by eye.
"""
import os
import sys
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([-2, 0, 1, 3], 2)                                       # LeetCode example 1
SAMPLES = [(MAIN, 2), (([], 0), 0), (([0], 0), 0)]

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# Notes are keyed by (kind, i, lo, hi) as they were at the comparison, or 'sort' / 'done', and hold the frame.
# 1) The habit from 3Sum: skip a first number that's the same as the one before.
HARD_TWICE = ([2, -1, 0, -1, 2], 2)
NOTES_TWICE = {
    'sort': "There are two -1s and two 2s. For this problem, they're different elements with the same value.",
    ('fits', 1, 2, 4): "The first number is -1 again. In 3Sum you'd skip it, but here it stands at another position, so its triples count.",
    'done': "Skip the second -1, as you would in 3Sum, and you'd answer 5.",
}
# 2) Not sorting, because the statement says i < j < k.
HARD_ORDER = ([4, -2, 1, -1, 3], 3)
NOTES_ORDER = {
    'sort': "The positions must be in rising order, but that only stops you counting a triple twice. Sorting is fine.",
    ('fits', 0, 1, 4): "The -2 and the -1 were at positions 1 and 3. Which one came first doesn't change the sum.",
    'done': "Leave the list unsorted, and moving a pointer no longer tells you anything. You'd answer 5.",
}


def every_triple(nums, target):
    """The slow, certain answer."""
    return sum(sum(t) < target for t in combinations(nums, 3))


def skip_repeats(nums, target):
    """First attempt 1: the notebook's code plus 3Sum's 'skip the same first number'."""
    nums, count = sorted(nums), 0
    for i in range(len(nums) - 2):
        if i and nums[i] == nums[i - 1]:
            continue
        count += sweep(nums, i, target)
    return count


def unsorted(nums, target):
    """First attempt 2: the notebook's code without the sort."""
    return sum(sweep(nums, i, target) for i in range(len(nums) - 2))


def sweep(nums, i, target):
    count, lo, hi = 0, i + 1, len(nums) - 1
    while lo < hi:
        if nums[i] + nums[lo] + nums[hi] < target:
            count += hi - lo
            lo += 1
        else:
            hi -= 1
    return count


def trace(nums, target):
    events, triples, given = [], [], list(nums)

    def rec(kind, **kw):
        events.append(dict(kind=kind, nums=list(nums), given=given, triples=list(triples), **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def threeSumSmaller(self, nums: list[int], target: int) -> int:
            nums.sort()
            rec('sort', count=0)
            count = 0
            for i in range(len(nums) - 2):
                lo, hi = i + 1, len(nums) - 1
                rec('fix', count=count, i=i, lo=lo, hi=hi)
                while lo < hi:
                    if nums[i] + nums[lo] + nums[hi] < target:
                        count += hi - lo
                        triples.extend((nums[i], nums[lo], nums[k]) for k in range(lo + 1, hi + 1))
                        rec('fits', count=count, i=i, lo=lo, hi=hi)
                        lo += 1
                    else:
                        hi -= 1
                        rec('big', count=count, i=i, lo=lo, hi=hi + 1)
            try:                                               # so the step is tied to the return line
                return count
            finally:
                rec('done', count=count)

    assert Solution().threeSumSmaller(nums, target) == every_triple(given, target) == len(triples)
    return events


def add(xs):
    return ' + '.join(f'({x})' if x < 0 and j else str(x) for j, x in enumerate(xs))


class Panel(View):
    """A titled panel in the side area."""

    def __init__(self, title, inner):
        self.title, self.inner = title, inner

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        p.box(box, PANEL, PANEL_BORDER, 2, 12)
        p.text((x0 + 16, y0 + 14), self.title, 'bold', 18)
        self.inner.draw(p, (x0 + 16, y0 + 50, x1 - 16, y1 - 12))
        self.used = y1 - y0


def words(e, target, notes, seen):
    k, own = e['kind'], notes is None
    ns = e['nums']
    if k == 'sort':
        same = ns == e['given']
        return ("Sort the numbers first." + (" These already are." if same else ''),
                (notes or {}).get('sort') or "In a sorted list, moving right makes a sum bigger and moving left makes it smaller.", STEP if own else KEY)
    if k == 'done':
        n = e['count']
        return (f"There's nothing left to try. {n} triples add up to less than {target}.",
                (notes or {}).get('done') or "Sorting plus one walk per first number: O(n²), and not the O(n³) of trying every triple.", END)
    i, lo, hi = e['i'], e['lo'], e['hi']
    if k == 'fix':
        return (f"Take {ns[i]} as the first number. lo starts right after it, and hi starts at the end.", '', STEP * 0.8)
    total = ns[i] + ns[lo] + ns[hi]
    note = (notes or {}).get((k, i, lo, hi))
    if k == 'fits':
        m = hi - lo
        first = own and 'fits' not in seen
        seen.add('fits')
        if m == 1:
            return f"The sum is {total}, less than {target}. The only partner left is hi itself, so count 1.", note or '', KEY if note else STEP
        return (f"The sum is {total}, less than {target}. So count {m} at once: {ns[lo]} works with {'both' if m == 2 else f'all {m}'} numbers up to hi.",
                note or (f"If the biggest partner, {ns[hi]}, isn't too much, the smaller ones aren't either." if first else ''), KEY if note or first else STEP)
    first = own and 'big' not in seen
    seen.add('big')
    return (f"The sum is {total}, and that isn't less than {target}. Move hi to the left.",
            note or (f"Even the smallest partner left, {ns[lo]}, is too much for the {ns[hi]}. So the {ns[hi]} is out." if first else ''), KEY if note else STEP)


def build(nums, target, subtitle, notes=None):
    sc = Scene('#259 3Sum Smaller: count many at once', subtitle, side_width=250)
    legend = [(ACTIVE, 'the three being added'), (style('good')[1], 'partners counted at once'), (style('muted')[1], 'out of play')]
    seen = set()
    for e in trace(list(nums), target):
        k, ns = e['kind'], e['nums']
        cap, sub, hold = words(e, target, notes, seen)
        if k == 'sort':
            views = [ArrayView(e['given'], title='as given', cell=54), ArrayView(ns, {j: 'good' for j in range(len(ns))}, title='sorted  ', cell=54)]
        elif k == 'done':
            views = [ArrayView(ns, {j: 'muted' for j in range(len(ns))}, title='sorted  ', cell=54), TextView([f"{e['count']} triples in total"], size=20)]
        else:
            i, lo, hi = e['i'], e['lo'], e['hi']
            st = {j: 'muted' for j in range(len(ns)) if j < i or j > hi or i < j < lo}
            if k == 'fits':
                st.update({j: 'good' for j in range(lo + 1, hi)})
            st.update({i: 'active', lo: 'active', hi: 'active'} if k != 'fix' else {i: 'active'})
            total = ns[i] + ns[lo] + ns[hi]
            line = f"{add([ns[i], ns[lo], ns[hi]])} = {total}" + ('' if k == 'fix' else f"  {'<' if total < target else '≥'}  {target}")
            more = f"hi - lo = {hi} - {lo} = {hi - lo} partners" if k == 'fits' else ' '
            views = [ArrayView(ns, st, pointers={'i': i, 'lo': lo, 'hi': hi}, title='sorted  ', cell=54), TextView([line if k != 'fix' else ' ', more], size=20)]
        new = e['hi'] - e['lo'] if k == 'fits' else 0
        chips = [(', '.join(map(str, t)), 'active' if j >= len(e['triples']) - new else 'good') for j, t in enumerate(e['triples'])]
        sc.frame(views, cap, sub, hold, side=Panel('Triples counted', ChipsView(chips, size=14)),
                 counters={'count': e['count']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for (nums, t), want in SAMPLES:                            # both first attempts pass all three samples
        assert every_triple(nums, t) == skip_repeats(nums, t) == unsorted(nums, t) == want
    assert every_triple(*HARD_TWICE) == 7 and skip_repeats(*HARD_TWICE) == 5
    assert every_triple(*HARD_ORDER) == 4 and unsorted(*HARD_ORDER) == 5
    return [
        (build(*HARD_TWICE, 'Hard example: nums = [2,-1,0,-1,2], target = 2. Two pairs of equal numbers. Answer 7.', NOTES_TWICE),
         "The same value appears at two positions. Skipping a repeated first number, as you do in 3Sum, passes all three samples, but "
         "here it answers 5. Every position counts, so the answer is 7."),
        (build(*HARD_ORDER, 'Hard example: nums = [4,-2,1,-1,3], target = 3. The list is out of order. Answer 4.', NOTES_ORDER),
         "The list isn't sorted. LeetCode's example already is, so forgetting to sort, or not daring to because of i < j < k, passes "
         "all three samples. Here it answers 5. The answer is 4."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'nums = [-2,0,1,3], target = 2. How many triples add up to less than 2?')
    finish(sc, 259, "Watch the first comparison: the sum with the biggest partner is small enough, so two triples are counted without looking at the second one.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
