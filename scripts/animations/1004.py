#!/usr/bin/env python3
"""#1004 Max Consecutive Ones III: nothing gets flipped, the zeros in the window get counted.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 0], 2)                    # LeetCode example 1
SAMPLE2 = ([0, 0, 1, 1, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0, 1, 1, 1, 1], 3)
# Notes are keyed by (kind of step, position of the new number), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    ('fits', 9): "The two zeros in here are the ones to flip. We never had to choose them.",
}

# Hard examples (interactive page only).
# 1) Closing the smallest gaps first. Passes both of LeetCode's examples.
HARD_GAPS = ([1, 0, 1, 0, 0, 0, 1, 1, 1, 0, 0, 1, 1, 1], 2)
NOTES_GAPS = {
    'start': "There's a gap of one zero, a gap of three, and a gap of two. Is it best to close the smallest one first?",
    ('fits', 2): "The smallest gap is closed, but it only joins two single ones.",
    ('gone', 9): "The zero from the smallest gap dropped out long ago. Its flip is free for something better.",
    ('fits', 13): "Both flips go into the gap of two zeros, and that joins two runs of three.",
    'done': "Close the smallest gap first, and you'd have only one flip left for the rest. You'd return 4.",
}
# 2) Emptying the window when there's one zero too many. Passes LeetCode's first example, but not the second.
HARD_EMPTY = ([0, 1, 1, 0, 1, 1, 1], 1)
NOTES_EMPTY = {
    ('over', 3): "It's tempting to empty the window, and begin again at this zero. How much really has to go?",
    ('gone', 3): "Only the oldest zero had to go. The two ones behind it stay, and they'll count.",
    'done': "Empty the window at the second zero, and you'd lose the two ones in front of it. You'd return 4.",
}


def by_every_piece(nums, k):
    """The slow, certain answer: check every piece."""
    return max([j - i for i in range(len(nums)) for j in range(i + 1, len(nums) + 1) if nums[i:j].count(0) <= k], default=0)


def smallest_gaps_first(nums, k):
    """First attempt 1: close the smallest gaps between ones, then put what's left at an end of the longest run."""
    nums, gaps, i = list(nums), [], 0
    while i < len(nums):
        j = i
        while j < len(nums) and nums[j] == nums[i]:
            j += 1
        if nums[i] == 0 and i > 0 and j < len(nums):
            gaps.append((j - i, i, j))
        i = j
    for size, i, j in sorted(gaps):
        if size <= k:
            nums[i:j] = [1] * size
            k -= size
    return min(len(nums), max(len(run) for run in ''.join(map(str, nums)).split('0')) + k)


def empty_the_window(nums, k):
    """First attempt 2: when there's a zero too many, begin again at that zero."""
    left = zeros = longest = 0
    for right, bit in enumerate(nums):
        if bit == 0:
            if zeros == k:
                left, zeros = right, 0
            zeros += 1
        longest = max(longest, right - left + 1)
    return longest


def trace(nums, k):
    events = []
    st = dict(left=0, zeros=0, longest=0, right=None, best=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def longestOnes(self, nums: list[int], k: int) -> int:
            left = zeros = longest = 0
            rec('start')

            for right, bit in enumerate(nums):
                st['right'] = right                              # display only
                if bit == 0:
                    zeros += 1
                    st['zeros'] = zeros                          # display only
                    if zeros > k:                                # display only
                        rec('over')

                while zeros > k:
                    if nums[left] == 0:
                        zeros -= 1
                    left += 1
                    st.update(left=left, zeros=zeros)            # display only
                    rec('gone' if zeros <= k else 'drop', out=nums[left - 1])

                grew = right - left + 1 > longest                # display only
                if grew:                                         # display only
                    st['best'] = (left, right)                   # display only
                longest = max(longest, right - left + 1)
                st['longest'] = longest                          # display only
                rec('fits', new=grew)
            try:                                                 # so the last step is tied to the return line
                return longest
            finally:
                rec('done')

    assert Solution().longestOnes(list(nums), k) == by_every_piece(nums, k)
    return events


def zeros_in(n):
    return 'no zeros' if n == 0 else f"{n} zero{'s' if n > 1 else ''}"


def words(e, nums, k, note, seen):
    kind, size = e['kind'], (e['right'] or 0) - e['left'] + 1
    if kind == 'start':
        return (f"We may flip {k} zero{'s' if k != 1 else ''}. So we look for the longest piece with at most {k}.",
                note or "Nothing gets flipped. We only count the zeros in the window.", KEY)
    if kind == 'done':
        return f"That's the whole list. The longest piece with at most {k} zero{'s' if k != 1 else ''} has {e['longest']} numbers.", note or "Each number came in once and left at most once.", END
    if kind == 'over':
        return (f"A 0 comes in, and now the window has {zeros_in(e['zeros'])}. We may only flip {k}, so that's one too many.",
                note, KEY if note or 'over' not in seen else STEP)
    if kind == 'drop':
        return "A 1 leaves on the left. That doesn't change the number of zeros, so we go on.", note, KEY if note else QUICK * 2
    if kind == 'gone':
        return f"A 0 leaves on the left. Now there are {k} again, and the window is allowed.", note, KEY if note or 'gone' not in seen else STEP
    bit = nums[e['right']]
    lead = 'It has' if e['after'] else f"A {bit} comes in. The window has"
    tail = f"That's the longest so far." if e['new'] else f"The longest is still {e['longest']}."
    return f"{lead} {zeros_in(e['zeros'])} and {size} number{'s' if size != 1 else ''}. {tail}", note, KEY if note else STEP if e['new'] or bit == 0 else 0.9


def build(case, subtitle, notes=None):
    nums, k = case
    sc = Scene('#1004 Max Consecutive Ones III: count the zeros in the window', subtitle, height=430)
    notes, seen, before = notes or {}, set(), None
    legend = [(ACTIVE, 'new number'), (style('window')[1], 'ones in the window'), (style('gold')[1], 'zeros we would flip'), (style('good')[1], 'the answer')]
    for e in trace(nums, k):
        kind, left, right = e['kind'], e['left'], e['right']
        note = notes.get(kind) or notes.get((kind, right), '')
        cells, span, marks = {i: 'muted' for i in range(left)}, None, {}
        if right is not None and kind != 'done':
            cells.update({i: 'gold' if nums[i] == 0 else 'window' for i in range(left, right + 1)})
            if kind in ('fits', 'over') and before != 'gone':
                cells[right] = 'bad' if kind == 'over' else 'active'
            span, marks = (left, right), {'left': left, 'right': right}
        if kind == 'done':
            lo, hi = span = e['best']
            cells = {i: ('gold' if nums[i] == 0 else 'good') if lo <= i <= hi else 'muted' for i in range(len(nums))}
        e['after'] = before == 'gone'
        cap, sub, hold = words(e, nums, k, note, seen)
        seen.add(kind)
        before = kind
        sc.frame(ArrayView(nums, cells, pointers=marks, window=span), cap, sub, hold, legend=legend,
                 counters={'zeros': f"{e['zeros']} of {k}", 'longest': e['longest']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert by_every_piece(*MAIN) == smallest_gaps_first(*MAIN) == empty_the_window(*MAIN) == 6
    assert by_every_piece(*SAMPLE2) == smallest_gaps_first(*SAMPLE2) == 10 and empty_the_window(*SAMPLE2) == 8
    assert by_every_piece(*HARD_GAPS) == 8 and smallest_gaps_first(*HARD_GAPS) == 4
    assert by_every_piece(*HARD_EMPTY) == 6 and empty_the_window(*HARD_EMPTY) == 4
    return [
        (build(HARD_GAPS, 'Hard example: gaps of one, three and two zeros, k = 2. Answer: 8.', NOTES_GAPS),
         "Close the smallest gaps between the ones first, as long as there are flips left. That passes both of LeetCode's examples. Here, the smallest gap "
         "lies between two single ones, and you'd return 4. The right answer is 8."),
        (build(HARD_EMPTY, 'Hard example: nums = [0,1,1,0,1,1,1], k = 1. Which zero has to go? Answer: 6.', NOTES_EMPTY),
         "Empty the window when there's one zero too many, and begin again at that zero. LeetCode's first example comes out right that way. Here, you'd "
         "throw away two ones that still fit, and return 4. The right answer is 6."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = [1,1,1,0,0,0,1,1,1,1,0], k = 2', NOTES_MAIN)
    finish(sc, 1004, "Watch what happens at the third zero: the left edge moves on until one zero has dropped out, and then the window is allowed again.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
