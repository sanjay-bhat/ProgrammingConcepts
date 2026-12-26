#!/usr/bin/env python3
"""#287 Find the Duplicate Number: every number is an arrow, and the loop begins at the duplicate.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

NUMS = [1, 3, 4, 2, 2]                                    # LeetCode example 1: 2
SAMPLES = [(NUMS, 2), ([3, 1, 3, 4, 2], 3), ([3, 3, 3, 3, 3], 3)]

# Notes are keyed by (kind, how many of that kind so far), replace the second caption line and hold the frame.
MAIN_NOTES = {
    ('start', 1): "Position 0 says 1, so its arrow goes to 1. Two positions say 2, so two arrows go to 2.",
    ('move', 4): "They meet at 4, but 4 is in the array only once. The meeting place isn't the answer yet.",
    ('done', 1): "Two arrows lead to 2: one from the way in, one from the loop. Two arrows means the number is there twice.",
}
# Hard examples (interactive page only), each breaking a plausible first attempt.
# 1) Add everything up and subtract 1 + 2 + ... + n. Passes samples 1 and 2; three copies break it.
HARD1 = [2, 4, 5, 7, 8, 3, 4, 4, 6]
NOTES1 = {
    ('start', 1): "Three arrows lead to 4. No arrow leads to 1, because there's no 1 in the array.",
    ('move', 5): "slow enters the loop here. fast has been going round for a while, and now it can catch up.",
    ('move', 6): "fast has taken 12 steps and slow 6. The extra 6 are two full laps of a loop of three, so they land together.",
    ('done', 1): "Adding up gives 43 - 36 = 7. That only works with exactly two copies, and here there are three.",
}
# 2) Return the place where slow and fast meet.
HARD2 = [3, 5, 8, 7, 6, 6, 2, 1, 4]
NOTES2 = {
    ('start', 1): "The way in is five steps long, and the loop has four positions.",
    ('move', 5): "slow has reached the 6, where the loop begins, but fast is somewhere else in the loop.",
    ('move', 8): "Stopping here would answer 4, and 4 is in the array only once.",
    ('done', 1): "The meeting place was 4. The second walk is what turns it into the right answer.",
}


def plain_solution(nums):
    """The notebook's solution, to cross-check the traced run."""
    slow = fast = 0
    while True:
        slow = nums[slow]
        fast = nums[nums[fast]]
        if slow == fast:
            break
    walker = 0
    while walker != slow:
        walker = nums[walker]
        slow = nums[slow]
    return walker


def by_sum(nums):
    """First attempt 1: total minus 1 + 2 + ... + n."""
    n = len(nums) - 1
    return sum(nums) - n * (n + 1) // 2


def meeting_place(nums):
    """First attempt 2: return the position where slow and fast meet."""
    slow, fast = nums[0], nums[nums[0]]
    while slow != fast:
        slow, fast = nums[slow], nums[nums[fast]]
    return slow


def trace(nums):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findDuplicate(self, nums: list[int]) -> int:
            slow = fast = 0
            rec('start', slow=slow, fast=fast, walker=None)
            while True:
                slow = nums[slow]
                via = nums[fast]                           # display only
                fast = nums[nums[fast]]
                rec('move', slow=slow, fast=fast, walker=None, via=via)
                if slow == fast:
                    break
            walker = 0
            rec('restart', slow=slow, fast=None, walker=walker)
            while walker != slow:
                walker = nums[walker]
                slow = nums[slow]
                rec('step', slow=slow, fast=None, walker=walker)
            rec('done', slow=slow, fast=None, walker=walker)
            return walker

    assert Solution().findDuplicate(nums) == plain_solution(nums)
    return events


def layout(nums):
    """The way in runs left to right; the loop is a ring entered at its left side; unvisited positions sit below."""
    path, x = [], 0
    while x not in path:
        path.append(x)
        x = nums[x]
    e = path.index(x)
    ring = path[e:]
    r = 0.12 if len(ring) == 2 else 0.17
    cx = 1 - r
    left = cx - r
    at = {v: (i * left / e, 0.5) for i, v in enumerate(path[:e])}
    for j, v in enumerate(ring):
        a = math.pi + 2 * math.pi * j / max(4, len(ring)) if len(ring) > 2 else math.pi * (1 + j)
        at[v] = (cx + r * math.cos(a), 0.5 + 2.3 * r * math.sin(a))
    for j, v in enumerate(i for i in range(len(nums)) if i not in path):
        at[v] = (left - 0.13 - 0.13 * j, 0.95)
    return at, len(ring)


def times(k):
    return f"{k} step{'s' * (k != 1)}"


def build(nums, subtitle, notes):
    at, loop = layout(nums)
    edges = [(i, v) for i, v in enumerate(nums)]
    sc = Scene('#287 Find the Duplicate Number: follow the arrows', subtitle, side_width=250, height=590)
    legend = [(style('window')[1], 'slow'), (ACTIVE, 'fast'), (style('gold')[1], 'new walker'), (style('good')[1], 'together')]
    count, steps, meeting = {}, 0, None
    for e in trace(nums):
        k, s, f, w = e['kind'], e['slow'], e['fast'], e['walker']
        count[k] = c = count.get(k, 0) + 1
        sub, hold = '', STEP
        other, tag, look = (f, 'fast', 'active') if w is None else (w, 'walker', 'gold')
        if k == 'start':
            cap = "Read every number as an arrow: position i points at position nums[i]. Both walkers start at 0."
        elif k == 'move':
            steps = c
            cap = f"slow goes to {s}. fast takes two steps: {e['via']}, then {f}."
            if s == f:
                cap += " They meet."
                meeting = s
        elif k == 'restart':
            steps = 0
            laps = count['move'] // loop
            cap = "Now a new walker starts at 0. It and slow take one step at a time."
            sub = (f"slow has taken {times(count['move'])}, and the loop has {loop} positions: exactly "
                   f"{laps} lap{'s' * (laps != 1)}. That's why this works.")
            hold = KEY
        elif k == 'step':
            steps = c
            cap = f"The walker goes to {w}, slow goes to {s}." + (" Together." if w == s else '')
        else:
            cap = f"They first meet at {w}, where the loop begins. The duplicate is {w}."
        if (k, c) in notes:
            sub, hold = notes[(k, c)], KEY
        if k == 'done':
            hold = END
        same = s == other
        styles = {s: 'good'} if same else {s: 'window', other: look}
        labels = {s: 'both'} if same else {s: 'slow', other: tag}
        cells, es = dict(styles), {}
        if k == 'done':
            cells = {i: 'good' for i, v in enumerate(nums) if v == w}
            es = {(i, w): 'good' for i in cells}
            labels = {}
        rows = [('slow at', s, 'window')]
        rows.append((f'{tag} at', other, look))
        rows.append(('rounds', steps))
        if meeting is not None:
            rows.append(('met at', meeting))
        rings = [(meeting, ACTIVE)] if k in ('restart', 'step') and not same else []
        sc.frame([ArrayView(nums, styles=cells, title='nums', cell=46),
                  GraphView(at, edges, directed=True, split=True, styles=styles, edge_styles=es, labels=labels, rings=rings, height=270)],
                 cap, sub, hold, side=MapView(rows, 'Part 1: catch up' if w is None else 'Part 2: find the start', headers=('', '')),
                 legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert [plain_solution(n) for n, _ in SAMPLES] == [want for _, want in SAMPLES]
    assert [by_sum(n) for n, _ in SAMPLES] == [2, 3, 5]                 # passes the first two samples only
    assert [meeting_place(n) for n, _ in SAMPLES] == [4, 2, 3]          # passes the third sample only
    assert plain_solution(HARD1) == 4 and by_sum(HARD1) == 7
    assert plain_solution(HARD2) == 6 and meeting_place(HARD2) == 4
    return [
        (build(HARD1, f'Hard example: nums = {HARD1}. Three copies of one number. Answer 4.', NOTES1),
         "Adding everything up and subtracting 1 + 2 + ... + 8 answers 7 here, a number that's in the array once. It passes the first two "
         "samples, because they have exactly two copies. With three copies another number is missing, and the sum is off. The answer is 4."),
        (build(HARD2, f'Hard example: nums = {HARD2}. A long way in, then a loop. Answer 6.', NOTES2),
         "Returning the place where slow and fast meet answers 4 here. They meet somewhere in the loop, not always where it begins. "
         "The second walk finds the beginning, and that's the duplicate, 6."),
    ]


def main():
    args = cli()
    sc = build(NUMS, 'nums = [1, 3, 4, 2, 2]. One number is there more than once. No changing the array, no extra list.', MAIN_NOTES)
    finish(sc, 287, "Watch where the first two walkers meet: at 4, which isn't the answer. The second walk, from 0 again, is what leads to the duplicate.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
