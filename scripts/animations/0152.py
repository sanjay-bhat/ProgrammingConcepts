#!/usr/bin/env python3
"""#152 Maximum Product Subarray: carry the biggest AND the smallest product
ending here, because a negative number turns one into the other.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The input is LeetCode's example 1,
[2,3,-2,4], with a -1 on the end so the stored minimum gets its payoff.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'          # the input isn't one of LeetCode's examples, or adds to one

NUMS = [2, 3, -2, 4, -1]   # LeetCode example 1 plus a trailing -1

# Hard examples (interactive page only). Notes are keyed by (kind, position) or 'init' /
# 'done' and replace that frame's second caption line, or both lines if it's a pair (held
# as a KEY moment).
# 1) Three negatives, and the best run starts after the first one. Tracking only the
#    biggest gives 10, multiplying from the left end gives 20, and using the new max_p to
#    work out min_p gives 480. All three pass LeetCode's samples. Answer: 24 (-2 x -4 x 3).
HARD1 = [2, -5, -2, -4, 3]
HARD1_NOTES = {
    'init': ("Start at 2: the biggest and the smallest product ending here are both just 2.",
             "There are three negatives, so the whole array multiplies to a negative number. One of them has to be left out."),
    ('update', 2): "The -10 from the bottom row became 20. Multiplying from the left end can't do better than this 20.",
    ('update', 3): "This run leaves the first two numbers behind. Extending the 20 instead would have given -80.",
    ('update', 4): "The best run is -2, -4, 3. It doesn't start at the left end, and it needed the smallest value kept at -2.",
    'done': ("maxProduct returns 24: the run -2 × -4 × 3.",
             "Tracking only the biggest gives 10, and multiplying from the left end only gives 20."),
}
# 2) The best run is walled in by a zero on each side. Multiplying from the left and from
#    the right without restarting after a zero passes both samples and says 5. Answer: 24.
HARD2 = [2, 0, -3, 4, -2, 0, 5]
HARD2_NOTES = {
    'init': ("Start at 2: the biggest and the smallest product ending here are both just 2.",
             "The best run in this array has a zero on each side of it."),
    ('update', 1): "A zero wipes out both products. If you only ever multiply, everything after this stays 0.",
    ('update', 2): "The smallest is -3 alone, a fresh start. That's how the search gets going again after a zero.",
    ('update', 4): "The -12 flipped into 24. This run sits between two zeros, so it can't be reached by multiplying from either end.",
    ('update', 5): "Another zero wipes both products, but the best is kept separately, so 24 is safe.",
    'done': ("maxProduct returns 24: the run -3 × 4 × -2, between the two zeros.",
             "Multiplying from each end without starting again after a zero would have said 5."),
}


def trace(nums):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def maxProduct(self, nums) -> int:
            max_p = min_p = result = nums[0]
            rec('init', i=0, mx=max_p, mn=min_p, res=result)
            for i, n in enumerate(nums[1:], 1):
                old_mx, old_mn = max_p, min_p
                if n < 0:
                    max_p, min_p = min_p, max_p
                    rec('swap', i=i, n=n, mx=max_p, mn=min_p, res=result)
                max_p = max(n, max_p * n)
                min_p = min(n, min_p * n)
                result = max(result, max_p)
                rec('update', i=i, n=n, mx=max_p, mn=min_p, res=result,
                    old_mx=old_mx, old_mn=old_mn)
            rec('done', res=result)
            return result

    Solution().maxProduct(nums)
    return events


def src(e, val):
    """Which earlier value produced `val`: 'alone', 'max' or 'min'."""
    n = e['n']
    if val == e['old_mx'] * n and val != n:
        return 'max'
    if val == e['old_mn'] * n and val != n:
        return 'min'
    return 'alone'


def words(e, seen, notes=None):
    k = e['kind']
    if notes is None:
        return _words(e)
    if k == 'update':
        n, mx, mn = e['n'], e['mx'], e['mn']
        name = {'alone': f'{n} alone', 'max': f"{e['old_mx']} × {n}", 'min': f"{e['old_mn']} × {n}"}
        cap = f"Biggest = {name[src(e, mx)]} = {mx}; smallest = {name[src(e, mn)]} = {mn}. Best = {e['res']}."
        sub, hold = "", STEP
        if n == 0:
            cap = f"Times 0, both products become 0. Best = {e['res']}."
    else:
        cap, sub, hold = _words(e)
        if k == 'swap' and 'swap' in seen:                 # explained once is enough
            sub, hold = "", STEP
    seen.add(k)
    note = notes.get((k, e['i']) if k in ('swap', 'update') else k)
    if note:
        cap, sub = note if isinstance(note, tuple) else (cap, note)
        hold = END if k == 'done' else KEY
    return cap, sub, hold


def _words(e):
    k = e['kind']
    if k == 'init':
        return ("Start at 2: the biggest and the smallest product ending here are both just 2.",
                "Top row: biggest product of a run ending at this box. Bottom row: smallest.", KEY)
    if k == 'swap':
        return (f"{e['n']} is negative, so swap the two before multiplying.",
                "Times a negative, the biggest becomes the smallest and the smallest becomes the biggest.", KEY)
    if k == 'done':
        return (f"maxProduct returns {e['res']}: the whole array, 2 × 3 × -2 × 4 × -1.",
                "The -48 we kept in the bottom row is what made 48 possible.", END)
    n, mx, mn = e['n'], e['mx'], e['mn']
    sm, sn = src(e, mx), src(e, mn)
    name = {'alone': f'{n} alone', 'max': f"{e['old_mx']} × {n}", 'min': f"{e['old_mn']} × {n}"}
    i = e['i']
    if i == 4:
        return (f"Biggest = {name[sm]} = {mx}. The smallest, -48, flipped into the biggest.",
                f"Best jumps to {e['res']}. Tracking only the biggest would have thrown -48 away.", KEY)
    if i == 2:
        return (f"Biggest = {name[sm]} = {mx}; smallest = {name[sn]} = {mn}.",
                "Starting fresh at -2 beats -6. The -12 looks useless, but we keep it.", KEY)
    if i == 3:
        return (f"Biggest = {name[sm]} = {mx}; smallest = {name[sn]} = {mn}.",
                "The smallest keeps growing in size. One more negative would make it huge.", STEP)
    return (f"Biggest = {name[sm]} = {mx}; smallest = {name[sn]} = {mn}. Best = {e['res']}.",
            "Each box is the number alone, or it times one of the two boxes on its left.", STEP)


def build(NUMS, notes=None):
    seen = set()
    n = len(NUMS)
    sc = Scene('#152 Max Product Subarray: keep the biggest AND the smallest',
               'Columns are positions. Each box only looks at the column to its left.')
    legend = [(ACTIVE, 'just computed'), (style('good')[1], 'filled'), (style('window')[1], 'swapped')]
    MX, NU, MN = 0, 1, 2
    hi, lo = [None] * n, [None] * n
    for e in trace(NUMS):
        k = e['kind']
        styles, links, rings = {}, [], []
        if 'i' in e:
            i = e['i']
            hi[i], lo[i] = e['mx'], e['mn']
        for c in range(n):
            if hi[c] is not None:
                styles[(MX, c)] = styles[(MN, c)] = 'good'
        if k == 'init':
            rings = [((MX, 0), ACTIVE), ((MN, 0), ACTIVE)]
        if k == 'swap':
            i = e['i']
            hi[i] = lo[i] = None
            styles.pop((MX, i), None); styles.pop((MN, i), None)
            styles[(MX, i - 1)] = styles[(MN, i - 1)] = 'window'
            styles[(NU, i)] = 'active'
            rings = [((MX, i - 1), style('window')[1]), ((MN, i - 1), style('window')[1])]
        if k == 'update':
            i = e['i']
            styles[(NU, i)] = 'active'
            rings = [((MX, i), ACTIVE), ((MN, i), ACTIVE)]
            for row, val in ((MX, e['mx']), (MN, e['mn'])):
                s = src(e, val)
                if s == 'alone':
                    links.append(dict(src=(NU, i), dst=(row, i)))
                else:
                    r0 = MX if s == 'max' else MN
                    links.append(dict(src=(r0, i - 1), dst=(row, i)))
        if k == 'done':
            rings = [((MX, hi.index(e['res'])), style('good')[1])]
        vals = [[('' if v is None else v) for v in hi], NUMS,
                [('' if v is None else v) for v in lo]]
        # the swap frame shows the swapped pair in the previous column
        if k == 'swap':
            i = e['i']
            vals[MX][i - 1], vals[MN][i - 1] = e['mx'], e['mn']
        table = DPTableView(vals, row_labels=['biggest', 'nums', 'smallest'],
                            col_labels=[f'i={c}' for c in range(n)],
                            styles=styles, rings=rings, links=links, max_cell=84)
        rows = []
        if k != 'done':
            rows = [('max_p', str(e['mx'])), ('min_p', str(e['mn'])), ('result', str(e['res']), 'good')]
            if k == 'swap':
                rows = [('max_p', f"{e['mx']}  (was min)", 'window'), ('min_p', f"{e['mn']}  (was max)", 'window'),
                        ('result', str(e['res']), 'good')]
        else:
            rows = [('result', str(e['res']), 'good')]
        cap, sub, hold = words(e, seen, notes)
        sc.frame([table], cap, sub, hold, side=MapView(rows, 'Variables', headers=('name', 'value')),
                 counters={'best': e['res']}, legend=legend)
    return sc


def biggest_only(nums):
    """First attempt: carry only the biggest product ending here."""
    cur = best = nums[0]
    for n in nums[1:]:
        cur = max(n, cur * n)
        best = max(best, cur)
    return best


def from_left(nums, restart=True):
    """First attempt: multiply along from the left end (starting again after a zero, or not)."""
    best, run = nums[0], 1
    for n in nums:
        run *= n
        best = max(best, run)
        if run == 0 and restart:
            run = 1
    return best


def new_max_in_min(nums):
    """First attempt: no swap, and min_p is worked out from the max_p that was just changed."""
    max_p = min_p = best = nums[0]
    for n in nums[1:]:
        max_p = max(n, max_p * n, min_p * n)
        min_p = min(n, max_p * n, min_p * n)
        best = max(best, max_p)
    return best


def prove():
    """The first attempts pass LeetCode's samples and get the hard examples wrong."""
    answer = lambda nums: trace(nums)[-1]['res']
    both_ends = lambda nums: max(from_left(nums, False), from_left(nums[::-1], False))
    for nums, ans in (([2, 3, -2, 4], 6), ([-2, 0, -1], 0)):
        assert answer(nums) == biggest_only(nums) == from_left(nums) == new_max_in_min(nums) == both_ends(nums) == ans
    assert answer(HARD1) == 24
    assert (biggest_only(HARD1), from_left(HARD1), new_max_in_min(HARD1)) == (10, 20, 480)
    assert answer(HARD2) == 24 and both_ends(HARD2) == 5


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(HARD1, HARD1_NOTES),
             "Three negatives, so one has to be left out. Tracking only the biggest product passes both LeetCode "
             "samples and gives 10 here, and multiplying from the left end gives 20. The answer is 24."),
            (build(HARD2, HARD2_NOTES),
             "The best run sits between two zeros. Multiply from the left and from the right without starting again "
             "after a zero and both LeetCode samples pass, but here you get 5. The answer is 24.")]


def main():
    args = cli()
    sc = build(NUMS)
    finish(sc, 152, "Watch the -48 in the bottom row: it looks like the worst product so far, "
                    "and one more negative turns it into the answer, 48.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
