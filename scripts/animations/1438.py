#!/usr/bin/env python3
"""#1438 Longest Subarray with Absolute Diff <= Limit: two lines that know the largest and the smallest.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([10, 1, 2, 4, 7, 2], 5)                                  # LeetCode example 2
SAMPLES = [(([8, 2, 4, 7], 4), 2), (MAIN, 4), (([4, 2, 2, 2, 4, 4, 2, 2], 0), 3)]
# Notes are keyed by (kind of step, position of the new number), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    ('move', 4): "The 2 was already waiting behind the 1. So we know the new smallest number without searching.",
}

# Hard examples (interactive page only).
# 1) Comparing the new number only with the first one. Passes all three of LeetCode's examples.
HARD_FIRST = ([5, 7, 3, 6, 2, 8], 4)
NOTES_FIRST = {
    ('over', 4): "The 2 is only 3 away from the first number, 5. But the 7 is in the window too, and that's 5 away.",
    ('move', 4): "The 7 is gone, and the 6 takes over as the largest. 6 minus 2 is 4.",
    'done': "Compare each number only with the first one in the window, and all six would seem to fit. You'd return 6.",
}
# 2) Values in the lines, and equal ones sent away. Passes LeetCode's first two examples, but not the third.
HARD_EQUAL = ([2, 2, 6, 6], 1)
NOTES_EQUAL = {
    ('lows', 1): "One 2 now stands for both. That's fine, as long as we know which one: it's the 2 at position 1.",
    ('move', 2): "The first 2 has left the window earlier, and the entry stayed, because it belongs to position 1. Now that one leaves, too.",
    'done': "Store only the value 2, and the entry goes when the first 2 leaves. The second is forgotten, and you'd return 3.",
}


def by_every_piece(nums, limit):
    """The slow, certain answer: compare every pair in every piece."""
    return max(j - i for i in range(len(nums)) for j in range(i + 1, len(nums) + 1)
               if all(abs(x - y) <= limit for x in nums[i:j] for y in nums[i:j]))


def only_the_first(nums, limit):
    """First attempt 1: compare the new number with the first one in the window."""
    left = longest = 0
    for right, n in enumerate(nums):
        while abs(n - nums[left]) > limit:
            left += 1
        longest = max(longest, right - left + 1)
    return longest


def values_in_the_lines(nums, limit):
    """First attempt 2: the lines hold values, and a front leaves when a number with that value leaves the window."""
    highs, lows = deque(), deque()
    left = longest = 0
    for right, n in enumerate(nums):
        while highs and highs[-1] <= n:
            highs.pop()
        highs.append(n)
        while lows and lows[-1] >= n:
            lows.pop()
        lows.append(n)
        while highs and lows and highs[0] - lows[0] > limit:
            if highs[0] == nums[left]:
                highs.popleft()
            if lows[0] == nums[left]:
                lows.popleft()
            left += 1
        longest = max(longest, right - left + 1)
    return longest


def trace(nums, limit):
    events = []
    st = dict(highs=(), lows=(), left=0, longest=0, right=None, where=None)

    def rec(kind, **kw):
        events.append({**st, 'highs': list(st['highs']), 'lows': list(st['lows']), 'kind': kind, **kw})

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def longestSubarray(self, nums: list[int], limit: int) -> int:
            highs = deque()
            lows = deque()
            left = longest = 0
            st.update(highs=highs, lows=lows)                    # display only
            rec('start')

            for right, n in enumerate(nums):
                st['right'] = right                              # display only
                sent = []                                        # display only
                while highs and nums[highs[-1]] <= n:
                    sent.insert(0, nums[highs[-1]])              # display only
                    highs.pop()
                highs.append(right)
                rec('highs', sent=sent)
                sent = []                                        # display only
                while lows and nums[lows[-1]] >= n:
                    sent.insert(0, nums[lows[-1]])               # display only
                    lows.pop()
                lows.append(right)
                rec('lows', sent=sent)

                if nums[highs[0]] - nums[lows[0]] > limit:       # display only
                    rec('over')
                while nums[highs[0]] - nums[lows[0]] > limit:
                    left += 1
                    if highs[0] < left:
                        highs.popleft()
                    if lows[0] < left:
                        lows.popleft()
                    st['left'] = left                            # display only
                    rec('move', out=nums[left - 1], more=nums[highs[0]] - nums[lows[0]] > limit)

                better = right - left + 1 > longest              # display only
                longest = max(longest, right - left + 1)
                if better:                                       # display only
                    st.update(longest=longest, where=(left, right))  # display only
                rec('fits', new=better)
            try:                                                 # so the last step is tied to the return line
                return longest
            finally:
                rec('done')

    assert Solution().longestSubarray(list(nums), limit) == by_every_piece(nums, limit)
    return events


def listed(xs):
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and the ' + xs[-1]


def words(e, nums, limit, note, seen):
    kind, right = e['kind'], e['right']
    big, small = (nums[e['highs'][0]], nums[e['lows'][0]]) if e['highs'] and e['lows'] else (None, None)
    if kind == 'start':
        return (f"The largest and the smallest number in the window may be at most {limit} apart.",
                note or "Two lines will always tell us those two. They're still empty.", KEY)
    if kind == 'done':
        return f"That's the whole list. The longest allowed piece has {e['longest']} number{'s' if e['longest'] > 1 else ''}.", note or "Each number joined both lines once, and left each of them at most once.", END
    n = nums[right]
    if kind == 'highs':
        if e['sent']:
            first = 'sent' not in seen
            seen.add('sent')
            return (f"{n} comes in. In the line for the largest, it sends away the {listed(e['sent'])}.",
                    note or ("The new number is at least as large and stays longer, so they can never be the largest again." if first else ''), KEY if note or first else STEP)
        if len(e['highs']) == 1:
            return f"{n} comes in. It's the first in the line for the largest.", note, STEP
        first = 'wait' not in seen
        seen.add('wait')
        return (f"{n} comes in. It joins the line for the largest, behind the {nums[e['highs'][-2]]}.",
                note or ("It's smaller, but it could take over when those in front have left." if first else ''), KEY if note else STEP)
    if kind == 'lows':
        if e['sent']:
            return f"In the line for the smallest, {n} sends away the {listed(e['sent'])}.", note, KEY if note else STEP
        if len(e['lows']) == 1:
            return f"It's the first in the line for the smallest, too.", note, STEP
        return f"In the line for the smallest, {n} waits behind the {nums[e['lows'][-2]]}.", note, KEY if note else STEP
    if kind == 'over':
        return f"The largest is {big} and the smallest is {small}. That's {big - small} apart, and only {limit} is allowed.", note, KEY
    if kind == 'move':
        tail = "That's still too much." if e['more'] else "That's allowed again."
        return f"The {e['out']} leaves the window. Now it's {big} minus {small}, which is {big - small}. {tail}", note, KEY if note else STEP
    size = right - e['left'] + 1
    return (f"{big} minus {small} is {big - small}, so the window is allowed. It has {size} number{'s' if size > 1 else ''}. "
            + ("That's the longest so far." if e['new'] else f"The longest is still {e['longest']}."), note, KEY if note else STEP)


def build(case, subtitle, notes=None):
    nums, limit = case
    sc = Scene('#1438 Longest Subarray with Absolute Diff ≤ Limit', subtitle, height=600)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'new number'), (style('window')[1], 'window'), (style('good')[1], 'largest and smallest now'), (style('bad')[1], 'too far apart')]
    for e in trace(nums, limit):
        kind, left, right = e['kind'], e['left'], e['right']
        note = notes.get(kind) or notes.get((kind, right), '')
        if kind == 'move' and e['more']:
            note = ''                                            # the note belongs to the last one that leaves
        cells, span, marks = {i: 'muted' for i in range(left)}, None, {}
        front = 'bad' if kind == 'over' or (kind == 'move' and e['more']) else 'good'
        if right is not None and kind != 'done':
            cells.update({i: 'window' for i in range(left, right + 1)})
            cells[right] = 'active'
            if kind in ('over', 'move', 'fits'):
                cells[e['highs'][0]] = cells[e['lows'][0]] = front
            span, marks = (left, right), {'left': left, 'right': right}
        if kind == 'done':
            lo, hi = span = e['where']
            cells = {i: 'good' if lo <= i <= hi else 'muted' for i in range(len(nums))}
        views = [ArrayView(nums, cells, pointers=marks, window=span)]
        if kind != 'done':
            for name, line in (('Could be the largest', e['highs']), ('Could be the smallest', e['lows'])):
                items = [(f'{nums[i]} at {i}', front if j == 0 and kind in ('over', 'move', 'fits') else 'active' if i == right else 'plain') for j, i in enumerate(line)]
                views.append(QueueView(items, title=name))
        cap, sub, hold = words(e, nums, limit, note, seen)
        seen.add(kind)
        sc.frame(views, cap, sub, hold, legend=legend, counters={'limit': limit, 'longest': e['longest']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # the first attempt passes all of LeetCode's examples
        assert by_every_piece(*case) == only_the_first(*case) == want
    assert [values_in_the_lines(*case) for case, _ in SAMPLES] == [2, 4, 4]  # and the second only the first two
    assert by_every_piece(*HARD_FIRST) == 4 and only_the_first(*HARD_FIRST) == 6
    assert by_every_piece(*HARD_EQUAL) == 2 and values_in_the_lines(*HARD_EQUAL) == 3
    return [
        (build(HARD_FIRST, 'Hard example: nums = [5,7,3,6,2,8], limit = 4. All of them are close to the 5. Answer: 4.', NOTES_FIRST),
         "Compare each new number only with the first one in the window. That passes all three of LeetCode's examples. Here, every number is close to the 5, but "
         "not to every other one. You'd return 6. The right answer is 4."),
        (build(HARD_EQUAL, 'Hard example: nums = [2,2,6,6], limit = 1. Equal numbers in the lines. Answer: 2.', NOTES_EQUAL),
         "Keep values in the lines, and not positions. LeetCode's first two examples come out right that way. Here, one entry stands for two equal numbers, and it "
         "goes when the first one leaves. You'd return 3. The right answer is 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: nums = [10,1,2,4,7,2], limit = 5', NOTES_MAIN)
    finish(sc, 1438, "Watch the 7 come in: the 1 has to leave, and the 2 is already waiting to take over as the smallest number.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
