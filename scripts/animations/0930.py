#!/usr/bin/env python3
"""#930 Binary Subarrays With Sum: count "at most goal" and take away "at most goal - 1".

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 0, 1, 0, 1], 2)                                      # LeetCode example 1
EXAMPLE_2 = ([0, 0, 0, 0, 0], 0)
# Notes are keyed by (kind of step, number of the walk, position), or by 'start' / 'done', and hold the frame.
NOTES_MAIN = {
    ('count', 0, 2): "They start at position 0, 1 or 2. All three have at most two 1s, and that's all we ask here.",
    ('count', 1, 2): "In the first walk, there were 3 pieces here. The one that's missing now has exactly two 1s.",
}
# Hard examples (interactive page only).
# 1) The window from #1248, with a goal of 0. Passes both of LeetCode's examples.
HARD_ZERO = ([0, 0, 1, 0, 1, 0, 0, 0], 0)
NOTES_ZERO = {
    ('shrink', 0, 2): "With at most 0 ones, a 1 can't stay. The window ends up empty, and it starts again behind the 1.",
    ('count', 0, 3): "The method from problem 1248 doesn't get this far. It waits until there are as many 1s as the goal, and that never happens again.",
    'done': "Copy the window from problem 1248, and you'd return 3: only the 0s in front of the first 1.",
}
# 2) Adding 1 for each window with the right sum.
HARD_ONE = ([0, 0, 1, 0, 1, 0, 0], 2)
NOTES_ONE = {
    ('count', 0, 4): "The sum is 2 here. A plain window would count one piece. But the 0s in front can be in or not.",
    ('count', 1, 4): "5 in the first walk, 2 in this one. So 3 pieces with exactly two 1s end here, not just one.",
    'done': "Add 1 whenever the window's sum is right, and you'd return 3.",
}


def by_every_piece(nums, goal):
    """The slow, certain answer: check every piece."""
    return sum(sum(nums[i:j]) == goal for i in range(len(nums)) for j in range(i + 1, len(nums) + 1))


def from_1248(nums, goal):
    """First attempt 1: count the good starts, as in #1248 (kept inside the list, or it would crash for a goal of 0)."""
    left = ones = starts = total = 0
    for right, num in enumerate(nums):
        if num == 1:
            ones += 1
            starts = 0
        while ones == goal and left <= right:
            starts += 1
            ones -= nums[left]
            left += 1
        total += starts
    return total


def one_per_window(nums, goal):
    """First attempt 2: a normal window that adds 1 whenever its sum is right."""
    left = ones = total = 0
    for num in nums:
        ones += num
        while ones > goal:
            ones -= nums[left]
            left += 1
        total += ones == goal
    return total


def trace(nums, goal):
    events = []
    st = dict(walk=-1, most=None, left=0, ones=0, total=0, right=None, ends=[[], []], totals=[None, None])

    def rec(kind, **kw):
        events.append(dict(kind=kind, **{k: v for k, v in st.items() if k not in ('ends', 'totals')},
                           ends=[x[:] for x in st['ends']], totals=st['totals'][:], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numSubarraysWithSum(self, nums: list[int], goal: int) -> int:
            rec('start')
            try:                                                 # so the last step is tied to the return line
                return self.at_most(nums, goal) - self.at_most(nums, goal - 1)
            finally:
                rec('done')

        def at_most(self, nums: list[int], most: int) -> int:
            st.update(walk=st['walk'] + 1, most=most, left=0, ones=0, total=0, right=None)  # display only
            if most < 0:
                st['totals'][st['walk']] = 0                     # display only
                rec('none')
                return 0

            left = ones = total = 0
            rec('walk')
            for right in range(len(nums)):
                ones += nums[right]
                st.update(right=right, ones=ones)                # display only
                rec('enter')
                gone = 0                                         # display only
                while ones > most:
                    ones -= nums[left]
                    left += 1
                    gone += 1                                    # display only
                    st.update(left=left, ones=ones)              # display only
                if gone:                                         # display only
                    rec('shrink', gone=gone)
                total += right - left + 1
                st['ends'][st['walk']].append(right - left + 1)  # display only
                st['total'] = total                              # display only
                rec('count', add=right - left + 1)
            st['totals'][st['walk']] = total                     # display only
            return total

    assert Solution().numSubarraysWithSum(nums, goal) == by_every_piece(nums, goal)
    return events


def many(n):
    return 'no 1s' if n == 0 else 'one 1' if n == 1 else f'{n} ones'


def words(e, nums, goal, note, seen):
    kind = e['kind']
    first_time = kind not in seen
    seen.add(kind)
    exact = f'exactly {many(goal)}' if goal else 'no 1s at all'
    if kind == 'start':
        return (f"Count the pieces with {exact}. That's hard to count directly, so we count two easier things.",
                note or f"The pieces with at most {goal} ones, minus those with {'fewer than that' if goal else 'at most minus 1'}.", KEY)
    if kind == 'walk':
        return (f"Walk {e['walk'] + 1}: count the pieces with at most {e['most']} one{'s' if e['most'] != 1 else ''}.",
                note or ('For each number, how many of these pieces end there?' if e['walk'] == 0 else 'The same walk again, with one 1 less.'), STEP if e['walk'] == 0 else 2.0)
    if kind == 'none':
        return "Walk 2 would be about pieces with at most minus 1 ones. There are none, so it's 0 right away.", note or "Without this check, the window would shrink until it runs off the list.", KEY
    if kind == 'done':
        a, b = e['totals']
        return f"{a} pieces minus {b} pieces. So {a - b} pieces have {exact}.", note or "What's left has at most that many, and not fewer.", END
    right, most = e['right'], e['most']
    if kind == 'enter':
        if e['ones'] > most:
            return f"A {nums[right]} comes in at position {right}. That makes {e['ones']} one{'s' if e['ones'] != 1 else ''}, and at most {most} {'is' if most == 1 else 'are'} allowed.", note, STEP
        return f"A {nums[right]} comes in at position {right}. The window has {many(e['ones'])}, and that's fine.", note, 1.0
    if kind == 'shrink':
        g = e['gone']
        what = 'The first number leaves' if g == 1 else f'The first {g} numbers leave'
        tail = 'The window is empty now.' if e['left'] > right else f"The window starts at position {e['left']}."
        return f"{what}, until it fits again. {tail}", note, KEY if note else 1.8
    a = e['add']
    if a == 0:
        return "The window is empty, so no piece ends here.", note, KEY if note else 1.4
    return (f"The window has {a} number{'s' if a > 1 else ''}. Each start in it is good, so {a} piece{'s end' if a > 1 else ' ends'} here.",
            note or ("The length of the window is the number of pieces." if first_time else ''), KEY if note else 2.0 if first_time else 1.2)


def build(case, subtitle, notes=None):
    nums, goal = case
    n = len(nums)
    sc = Scene('#930 Binary Subarrays With Sum: ask an easier question twice', subtitle, height=540)
    legend = [(ACTIVE, 'the end'), (style('window')[1], 'the window'), (style('gold')[1], 'pieces that end here'), (style('good')[1], 'exactly the goal')]
    seen = set()
    for e in trace(nums, goal):
        kind, w, left, right = e['kind'], e['walk'], e['left'], e['right']
        note = (notes or {}).get(kind if kind in ('start', 'done') else (kind, w, right), '')
        done = kind == 'done'
        rows = [list(nums)] + [x + [None] * (n - len(x)) for x in e['ends']]
        looks = {(r, c): 'muted' for r in (1, 2) for c in range(n)}
        for r in (1, 2):
            for c in range(len(e['ends'][r - 1])):
                looks[(r, c)] = 'gold'
        if right is not None and not done:
            for c in range(n):
                looks[(0, c)] = 'muted' if c < left else 'window' if c < right else 'plain'
            looks[(0, right)] = 'active'
            if kind == 'count':
                looks[(w + 1, right)] = 'active'
        labels = ['number', f'at most {goal}', f'at most {goal - 1}']
        if done:
            second = e['ends'][1] or [0] * n
            rows[2] = second
            diff = [a - b for a, b in zip(e['ends'][0], second)]
            rows.append(diff)
            labels.append(f'exactly {goal}')
            looks.update({(3, c): 'good' if d else 'muted' for c, d in enumerate(diff)})
        table = DPTableView(rows, row_labels=labels, col_labels=[str(j) for j in range(n)], styles=looks, max_cell=58, font=20)
        counters = {'goal': goal}
        if done:
            counters['pieces'] = e['totals'][0] - e['totals'][1]
        elif w >= 0:
            if w == 1:
                counters['walk 1'] = e['totals'][0]
            counters[f'walk {w + 1}'] = e['total']
        cap, sub, hold = words(e, nums, goal, note, seen)
        sc.frame(table, cap, sub, hold, counters=counters, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in ((MAIN, 4), (EXAMPLE_2, 15)):              # the first attempt passes both of LeetCode's examples
        assert by_every_piece(*case) == from_1248(*case) == want
    assert one_per_window(*MAIN) == 3
    assert by_every_piece(*HARD_ZERO) == 10 and from_1248(*HARD_ZERO) == 3
    assert by_every_piece(*HARD_ONE) == 9 and one_per_window(*HARD_ONE) == 3
    return [
        (build(HARD_ZERO, 'Hard example: nums = [0,0,1,0,1,0,0,0], goal = 0. Pieces with nothing but 0s. Answer: 10.', NOTES_ZERO),
         "Take the window from problem 1248 and read 'odd' as '1'. That passes both of LeetCode's examples here. But the goal can be 0, and that method stops "
         "counting for good at the first 1. You'd return 3. The right answer is 10."),
        (build(HARD_ONE, 'Hard example: nums = [0,0,1,0,1,0,0], goal = 2. 0s at both ends. Answer: 9.', NOTES_ONE),
         "Use a plain window, and add 1 whenever its sum is right. That misses all the pieces that only differ by the 0s in front. You'd return 3. "
         "The right answer is 9."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = [1,0,1,0,1], goal = 2', NOTES_MAIN)
    finish(sc, 930, "Watch position 2 in both walks: 3 pieces end there with at most two 1s, and 2 with at most one. The difference is the piece with exactly two.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
