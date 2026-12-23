#!/usr/bin/env python3
"""#209 Minimum Size Subarray Sum: add on the right, and drop from the left while it's still enough.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (7, [2, 3, 1, 2, 4, 3])                        # LeetCode example 1: 2
SAMPLES = [(MAIN, 2), ((4, [1, 4, 4]), 1), ((11, [1] * 8), 0)]

# Hard examples (interactive page only), each breaking first attempts that pass all three samples.
# Notes are keyed by (kind, left, right), replace the second caption line and hold the frame.
# 1) Waiting for a sum of exactly the target, or growing outwards from the biggest number, gives 3.
HARD_OVER = (12, [10, 1, 1, 2, 6, 7, 3])
NOTES_OVER = {
    ('fit', 0, 2): "This run adds up to exactly 12 and holds the biggest number, so it's easy to stop looking here.",
    ('fit', 4, 5): "The sum is 13, not 12. At least is good enough, and this run is shorter.",
    'done': "Look for exactly 12, or grow outwards from the 10, and you'd return 3.",
}
# 2) Starting the shortest length at len(nums): here the whole array is the answer.
HARD_ALL = (14, [3, 1, 4, 1, 5])
NOTES_ALL = {
    ('fit', 0, 4): "The length is 5, the same as the array. That's why the shortest length has to start higher than 5.",
    ('drop', 1, 4): "One number less, and it's already too small. So 5 really is the answer.",
    'done': "Start the shortest length at 5, and it never changes. You'd think nothing was found, and return 0.",
}


def plain_solution(target, nums):
    """The notebook's solution, to cross-check the traced run."""
    left = total = 0
    min_len = float('inf')
    for right in range(len(nums)):
        total += nums[right]
        while total >= target:
            min_len = min(min_len, right - left + 1)
            total -= nums[left]
            left += 1
    return 0 if min_len == float('inf') else min_len


def exact_sum(target, nums):
    """First attempt 1a: the shortest run that adds up to exactly the target."""
    return min((j - i for i in range(len(nums)) for j in range(i + 1, len(nums) + 1) if sum(nums[i:j]) == target), default=0)


def from_biggest(target, nums):
    """First attempt 1b: start at the biggest number and keep taking the bigger neighbour."""
    lo = hi = nums.index(max(nums))
    total = nums[lo]
    while total < target:
        a = nums[lo - 1] if lo else 0
        b = nums[hi + 1] if hi + 1 < len(nums) else 0
        if not a and not b:
            return 0
        if a >= b:
            lo -= 1
        else:
            hi += 1
        total += max(a, b)
    return hi - lo + 1


def start_at_length(target, nums):
    """First attempt 2: the notebook's loop, but the shortest length starts at len(nums)."""
    left = total = 0
    min_len = len(nums)
    for right in range(len(nums)):
        total += nums[right]
        while total >= target:
            min_len = min(min_len, right - left + 1)
            total -= nums[left]
            left += 1
    return 0 if min_len == len(nums) else min_len


def trace(target, nums):
    events = []
    st = {'best': None}

    def rec(kind, **kw):
        events.append(dict(kind=kind, left=left, right=right, total=total, min_len=min_len, best=st['best'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    right = -1                                             # display only: nothing added yet
    left = 0
    total = 0
    min_len = float('inf')
    rec('start')
    for right in range(len(nums)):
        total += nums[right]
        rec('add')
        while total >= target:
            old = min_len                                  # display only
            min_len = min(min_len, right - left + 1)
            if min_len < old:
                st['best'] = (left, right)
            rec('fit', better=min_len < old)
            total -= nums[left]
            left += 1
            rec('drop', gone=nums[left - 1])
    answer = 0 if min_len == float('inf') else min_len
    rec('done', answer=answer)
    assert answer == plain_solution(target, nums)
    return events


def words(e, target, nums, notes, seen):
    k, lo, hi, t = e['kind'], e['left'], e['right'], e['total']
    own = notes is None
    note = (notes or {}).get('done' if k == 'done' else (k, lo, hi))
    enough = t >= target
    if k == 'start':
        return (f"Grow a window to the right until its sum is at least {target}.",
                "Then make it as short as we can before growing it again.", STEP)
    if k == 'add':
        return (f"Add the {nums[hi]}. The sum is {t}, " + ("which is enough." if enough else f"still less than {target}."),
                note or '', KEY if note else 1.0)
    if k == 'fit':
        n = hi - lo + 1
        cap = f"This window is {n} long and adds up to {t}. " + ("That's the shortest so far." if e['better'] else f"The shortest is still {e['min_len']}.")
        if own and 'fit' not in seen:
            seen.add('fit')
            return cap, "Longer windows starting here can't beat it, so we're finished with this start.", KEY
        return cap, note or '', KEY if note else 1.1
    if k == 'drop':
        cap = f"Drop the {e['gone']} from the left. The sum is {t}, " + ("and that's still enough!" if enough else "so go back to adding.")
        if own and enough and 'again' not in seen:
            seen.add('again')
            return cap, "One new number on the right can push out several on the left. That's why it's a while, not an if.", KEY
        return cap, note or '', KEY if note else 1.0
    a, b = e['best']
    return (f"Every number has been added. The shortest run is {' plus '.join(map(str, nums[a:b + 1]))}, so the answer is {e['answer']}.",
            note or "Each number went in once and came out at most once: O(n) time.", END)


def build(target, nums, subtitle, notes=None):
    sc = Scene('#209 Minimum Size Subarray Sum: grow, then shrink', subtitle, side_width=250)
    legend = [(style('window')[1], 'window'), (ACTIVE, 'just added'), (style('bad')[1], 'just dropped'), (style('good')[1], 'big enough')]
    seen = set()
    for e in trace(target, nums):
        k, lo, hi = e['kind'], e['left'], e['right']
        st = {i: 'muted' for i in range(lo)}
        ptr, win = {}, None
        if k == 'done':
            a, b = e['best']
            st = {i: 'good' if a <= i <= b else 'muted' for i in range(len(nums))}
            win = (a, b)
        elif k != 'start':
            st.update({i: 'good' if k == 'fit' else 'window' for i in range(lo, hi + 1)})
            if k == 'add':
                st[hi] = 'active'
            if k == 'drop':
                st[lo - 1] = 'bad'
            win, ptr = (lo, hi), {'left': lo, 'right': hi}
        view = ArrayView(nums, st, pointers=ptr, window=win, title='nums', cell=62)
        enough = e['total'] >= target
        best = '-' if e['best'] is None else e['min_len']
        side = [('target', target), ('sum', e['total'], 'good' if enough else 'window')]
        if k == 'fit':
            side.append(('length', hi - lo + 1, 'active'))
        side.append(('shortest', best, 'good' if k == 'done' or e.get('better') else None))
        cap, sub, hold = words(e, target, nums, notes, seen)
        sc.frame([view], cap, sub, hold, side=MapView(side if k != 'done' else [('shortest', e['answer'], 'good')], 'What we remember', headers=('name', 'value')),
                 counters={'shortest': best}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for (t, a), want in SAMPLES:                               # all three shortcuts pass all three samples
        assert plain_solution(t, a) == exact_sum(t, a) == from_biggest(t, a) == start_at_length(t, a) == want
    assert plain_solution(*HARD_OVER) == 2 and exact_sum(*HARD_OVER) == from_biggest(*HARD_OVER) == 3
    assert plain_solution(*HARD_ALL) == 5 and start_at_length(*HARD_ALL) == 0
    return [
        (build(*HARD_OVER, f'Hard example: target = {HARD_OVER[0]}, nums = {HARD_OVER[1]}. The shortest run goes over the target. Answer 2.', NOTES_OVER),
         "The shortest run adds up to 13, one over the target. Looking for exactly the target, or growing outwards from the biggest "
         "number, passes all three samples and gives 3 here. The answer is 2."),
        (build(*HARD_ALL, f'Hard example: target = {HARD_ALL[0]}, nums = {HARD_ALL[1]}. The whole array is needed. Answer 5.', NOTES_ALL),
         "The whole array is needed. If the shortest length starts at the length of the array, all three samples pass, but here "
         "it can't tell 5 from nothing found, and returns 0. The answer is 5."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, f'target = {MAIN[0]}, nums = {MAIN[1]}. Find the shortest run that adds up to at least {MAIN[0]}.')
    finish(sc, 209, "Watch what happens after the 4 arrives: dropping the 3 still leaves enough, so the window shrinks twice in a row.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
