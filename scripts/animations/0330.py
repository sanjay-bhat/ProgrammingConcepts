#!/usr/bin/env python3
"""#330 Patching Array: keep the first number we can't make, and push it past n.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 5, 10], 20)                                # LeetCode example 2
SAMPLES = [([1, 3], 6, 1), ([1, 5, 10], 20, 2), ([1, 2, 2], 5, 0)]
# Notes are keyed by (kind of step, first missing number before it) or by the kind, and hold the frame.
NOTES_MAIN = {
    'start': "Without any numbers, we can't make anything. So the first number that's missing is 1.",
    ('gap', 2): "The list is sorted, so every later number is too large as well. We need a new one.",
    ('patch', 2): "It has to be 1 or 2, or we'd never get to 2. The 2 brings us further.",
    ('gap', 4): "One new number wasn't enough. So we look at the 5 again after each patch.",
    ('use', 8): "Everything up to 7 worked, and now also 5 more than each of those. The two parts overlap.",
    'done': "We never looked at single sums. The first missing number was enough.",
}

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# 1) Go through the list and add one patch when there's a gap.
HARD_GAP = ([1, 2, 30], 50)
NOTES_GAP = {
    ('gap', 4): "It's a big gap. How many new numbers will it take?",
    ('gap', 8): "If you only add one number per gap, you'd use the 30 now. But then 8 would still be missing.",
    ('use', 32): "Now it fits: everything up to 31 works, so 30 closes up without a gap.",
    'done': "With one patch per gap, you'd believe that you got to 37 with the 30, add a second patch, and return 2.",
}
# 2) Keep the first missing number in 32 bits.
HARD_BITS = ([1, 2, 31, 33], 2147483647)
NOTES_BITS = {
    'start': "The goal is the largest number that fits into 32 bits. Watch the table on the right.",
    ('use', 63): "The list is used up. From here on, it only doubles.",
    ('patch', 1610612736): "With 32 bits, the first missing number would be negative now, and that's still smaller than the goal.",
    'done': "With 32 bits, the next rounds would give minus 2,147,483,648 and then 0. Twice 0 is 0, so the loop would never end.",
}


def by_all_sums(nums, n):
    """The slow, certain answer: mark every sum, and patch the first gap. One bit per number."""
    sums, patches = 1, 0
    for x in nums:
        sums |= sums << x
    for v in range(1, n + 1):
        if not sums >> v & 1:
            sums |= sums << v
            patches += 1
    return patches


def one_per_gap(nums, n):
    """First attempt 1: one patch whenever the next number of the list is too large."""
    missing, patches = 1, 0
    for x in nums:
        if missing > n:
            break
        if x > missing:
            patches += 1
            missing += missing
        missing += x
    while missing <= n:
        patches += 1
        missing += missing
    return patches


def bits32(x):
    return (x + 2 ** 31) % 2 ** 32 - 2 ** 31


def in_32_bits(nums, n, rounds=10000):
    """First attempt 2: the first missing number is a 32-bit number. None means that it doesn't stop."""
    missing, patches, i = 1, 0, 0
    for _ in range(rounds):
        if missing > n:
            return patches
        if i < len(nums) and nums[i] <= missing:
            missing = bits32(missing + nums[i])
            i += 1
        else:
            missing = bits32(missing * 2)
            patches += 1
    return None


def trace(nums, n):
    events, have = [], []

    def rec(kind, missing, patches, i, **kw):
        events.append(dict(kind=kind, missing=missing, patches=patches, i=i, have=list(have), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minPatches(self, nums: list[int], n: int) -> int:
            missing = 1
            patches = i = 0
            rec('start', missing, patches, i, old=1)
            while missing <= n:
                old = missing                                            # display only
                if i < len(nums) and nums[i] <= missing:
                    have.append((nums[i], False))                        # display only
                    missing += nums[i]
                    i += 1
                    rec('use', missing, patches, i, old=old)
                else:
                    rec('gap', missing, patches, i, old=old)
                    have.append((missing, True))                         # display only
                    missing += missing
                    patches += 1
                    rec('patch', missing, patches, i, old=old)
            try:                                                         # so this step is tied to the return line
                return patches
            finally:
                rec('done', missing, patches, i, old=missing)

    got = Solution().minPatches(nums, n)
    assert n > 10 ** 6 or got == by_all_sums(nums, n)
    return events


def words(e, nums, n, note):
    kind, old, now = e['kind'], e['old'], e['missing']
    if kind == 'start':
        return f"We want to make every number from 1 to {n:,}. The first one that's missing is 1.", note, KEY
    if kind == 'done':
        return f"{now:,} is past the goal, so everything up to {n:,} works. We added {e['patches']} numbers.", note, END
    if kind == 'use':
        x = nums[e['i'] - 1]
        return f"The next number in the list is {x}, and that's not larger than {old:,}. Use it: now 1 to {now - 1:,} works.", note, KEY if note else STEP + .4
    if kind == 'gap':
        return (f"{old:,} is missing, and the next number in the list is {nums[e['i']]}. That's too large to help." if e['i'] < len(nums)
                else f"{old:,} is missing, and the list is used up."), note, KEY if note else STEP
    return f"Add {old:,} ourselves. Now 1 to {now - 1:,} works.", note, KEY if note else STEP


def build(nums, n, subtitle, notes=None):
    sc = Scene('#330 Patching Array: the first missing number', subtitle, height=660, side_width=290)
    notes, big = notes or {}, n > 1000
    legend = [(style('good')[1], 'works'), (style('window')[1], 'new in this step'), (ACTIVE, 'first one missing'), (style('gold')[1], 'number we added')]
    for e in trace(nums, n):
        kind, now, old, i = e['kind'], e['missing'], e['old'], e['i']
        if big and kind == 'gap' and i == len(nums):                      # the list is used up: one step for each doubling
            continue
        look = {t: 'good' for t in range(i)}
        if kind == 'gap' and i < len(nums):
            look[i] = 'bad'
        if kind == 'use':
            look[i - 1] = 'window'
        views = [ArrayView(nums, look, title='nums', indices=False, cell=48, pointers={'next': i} if i < len(nums) and kind != 'done' else None)]
        views.append(ChipsView([(f'{x:,}', 'gold' if p else 'good') for x, p in e['have']], 'The numbers we have', size=16, max_rows=3 if big else None))
        side = [('works', f'1 to {now - 1:,}' if now > 1 else 'nothing'), ('first missing', f'{now:,}', 'active' if kind != 'done' else 'good'), ('patches', str(e['patches']))]
        if big:
            far = math.log2(now)
            views.append(IntervalView([(0, far, '', 'good' if kind == 'done' else 'window')], 0, 33, 'How many doublings we are away from 1', marker=31))
            side = [('goal', f'{n:,}'), side[1], ('in 32 bits', f'{bits32(now):,}', 'bad' if bits32(now) != now else None), side[2]]
        else:
            wide = 10
            rows = math.ceil(n / wide)
            cells = [[r * wide + c + 1 if r * wide + c + 1 <= n else None for c in range(wide)] for r in range(rows)]
            tint = {}
            for r in range(rows):
                for c in range(wide):
                    v = cells[r][c]
                    tint[r, c] = 'muted' if v is None else 'active' if v == now else 'window' if old <= v < now and kind in ('use', 'patch') else 'good' if v < now else 'plain'
            views.append(TableView(cells, styles=tint, title=f'Every number from 1 to {n}'))
        cap, sub, hold = words(e, nums, n, notes.get((kind, old) if kind in ('use', 'gap', 'patch') else kind, ''))
        sc.frame(views, cap, sub, hold, legend=legend, side=MapView(side, 'So far', ('', '')), counters={'patches': e['patches']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, n, want in SAMPLES:                                # both first attempts pass LeetCode's examples
        assert one_per_gap(nums, n) == in_32_bits(nums, n) == by_all_sums(nums, n) == want
    assert one_per_gap(*HARD_GAP) == 2 and by_all_sums(*HARD_GAP) == 3
    assert in_32_bits(*HARD_BITS) is None and trace(*HARD_BITS)[-1]['patches'] == 28
    return [
        (build(*HARD_GAP, 'Hard example: a big gap. nums = [1,2,30], n = 50. Answer: 3.', NOTES_GAP),
         "Go through the list, and add one number whenever the next one is too large. That passes all three of LeetCode's examples. But the gap between 2 and 30 needs three. You'd return 2."),
        (build(*HARD_BITS, 'Hard example: the largest goal. nums = [1,2,31,33], n = 2147483647. Answer: 28.', NOTES_BITS),
         "The goal fits into 32 bits, so use 32 bits for everything. That passes all three of LeetCode's examples. Here, the first missing number turns negative, then 0, and the loop never ends."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'nums = [1,5,10], n = 20', NOTES_MAIN)
    finish(sc, 330, "Watch the orange number: it's the first one that's missing. A number from the list that isn't larger pushes it forward. If there's none, we add the orange number itself.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
