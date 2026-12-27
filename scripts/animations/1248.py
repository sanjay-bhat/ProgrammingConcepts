#!/usr/bin/env python3
"""#1248 Count Number of Nice Subarrays: how many starts are good for this end?

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([2, 2, 2, 1, 2, 2, 1, 2, 2, 2], 2)                       # LeetCode example 3
SAMPLES = [(([1, 1, 2, 1, 1], 3), 2), (([2, 4, 6], 1), 0)]       # LeetCode examples 1 and 2
# Notes are keyed by (kind of step, position of the new number), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    ('add', 7): "The even number may be in or not. The starts are the same as before.",
}

# Hard examples (interactive page only). Both first attempts pass LeetCode's first two examples, and fail the third.
# 1) A normal window, and 1 for each step where it has k odd numbers.
HARD_ONE = ([2, 4, 1, 6, 3, 8, 5], 2)
NOTES_ONE = {
    ('add', 4): "A normal window would see one piece here, and add 1. But you can begin at the 2, at the 4 or at the 1.",
    ('odd', 6): "From the old starts, there would now be three odd numbers. So we begin to count again, but only from the left edge on.",
    'done': "Add 1 for each window with two odd numbers, and you'd return 3.",
}
# 2) Counting only when an odd number comes in.
HARD_ENDS = ([1, 2, 4, 3, 6], 1)
NOTES_ENDS = {
    ('add', 1): "An even number came in, and there's a new nice piece all the same: 1 and 2.",
    ('add', 4): "Three pieces end at the 6. If you only add something for odd numbers, all three are missed.",
    'done': "Add the starts only when an odd number comes in, and you'd return 4.",
}


def by_every_piece(nums, k):
    """The slow, certain answer: check every piece."""
    return sum(sum(n % 2 for n in nums[i:j]) == k for i in range(len(nums)) for j in range(i + 1, len(nums) + 1))


def one_per_window(nums, k):
    """First attempt 1: a normal window that adds 1 whenever it has k odd numbers."""
    left = odds = total = 0
    for n in nums:
        odds += n % 2
        while odds > k:
            odds -= nums[left] % 2
            left += 1
        total += odds == k
    return total


def only_odd_ends(nums, k):
    """First attempt 2: count the starts, but only when an odd number comes in."""
    left = odds = total = 0
    for n in nums:
        if n % 2 == 1:
            odds += 1
            starts = 0
            while odds == k:
                starts += 1
                odds -= nums[left] % 2
                left += 1
            total += starts
    return total


def trace(nums, k):
    events = []
    st = dict(left=0, odds=0, starts=0, total=0, right=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numberOfSubarrays(self, nums: list[int], k: int) -> int:
            left = odds = 0
            starts = 0
            total = 0
            rec('start')

            for n in nums:
                st['right'] = 0 if st['right'] is None else st['right'] + 1  # display only
                if n % 2 == 1:
                    odds += 1
                    had = starts                                 # display only
                    starts = 0
                    st.update(odds=odds, starts=starts)          # display only
                    rec('odd', had=had)

                while odds == k:
                    starts += 1
                    if nums[left] % 2 == 1:
                        odds -= 1
                    left += 1
                    st.update(left=left, odds=odds, starts=starts)  # display only
                    rec('move', out=nums[left - 1])

                total += starts
                st['total'] = total                              # display only
                rec('add')
            try:                                                 # so the last step is tied to the return line
                return total
            finally:
                rec('done')

    assert Solution().numberOfSubarrays(list(nums), k) == by_every_piece(nums, k)
    return events


def odd(n):
    return f"{n} odd number{'s' if n != 1 else ''}"


def words(e, nums, k, note, seen):
    kind, right = e['kind'], e['right']
    n = nums[right] if right is not None else None
    if kind == 'start':
        return f"A nice piece has exactly {odd(k)}. For each number, we ask how many nice pieces end there.", note or "So we count the starts that are good for that end.", KEY
    if kind == 'done':
        return f"That's the whole list. There are {e['total']} nice pieces.", note or "One pass, and the left edge never went back.", END
    if kind == 'odd':
        tail = 'So the left edge has to move.' if e['odds'] == k else "That's not enough yet."
        return f"{n} comes in, and it's odd. The window has {odd(e['odds'])} now. {tail}", note or ('The old starts would now have one odd number too many, so they no longer count.' if e['had'] else ''), KEY if note or e['odds'] == k else STEP
    if kind == 'move':
        i = e['left'] - 1
        if e['out'] % 2:
            return f"Position {i} is a good start, too. It's odd, so when it leaves, there aren't enough odd numbers any more. Stop here.", note, KEY
        return f"Position {i} is a good start. It's even, so it leaves, and we try the next one.", note, STEP
    s = e['starts']
    lead = '' if n % 2 else f"{n} comes in, and it's even. " + ("The starts stay the same. " if s else '')
    if s:
        return f"{lead}There {'are' if s > 1 else 'is'} {s} good start{'s' if s > 1 else ''}, so {s} nice piece{'s end' if s > 1 else ' ends'} here. Add {s}.", note, KEY if note or 'add' not in seen else STEP
    return f"{lead}No good starts yet, so there's nothing to add.", note, KEY if note else STEP if 'none' not in seen else 0.9


def build(case, subtitle, notes=None):
    nums, k = case
    sc = Scene('#1248 Count Number of Nice Subarrays: count the good starts', subtitle, height=520)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'the end'), (style('good')[1], 'a good start'), (style('window')[1], 'behind the left edge'), (style('muted')[1], 'no longer a good start')]
    marked = {i: 'odd' for i, n in enumerate(nums) if n % 2}
    for e in trace(nums, k):
        kind, left, right, starts = e['kind'], e['left'], e['right'], e['starts']
        note = notes.get(kind) or notes.get((kind, right), '')
        cells, marks = {i: 'muted' for i in range(left - starts)}, {}
        if right is not None and kind != 'done':
            cells.update({i: 'window' for i in range(left, right + 1)})
            cells[right] = 'active'
            cells.update({i: 'good' for i in range(left - starts, left)})
            marks = {'left': left, 'end': right}
        if kind == 'done':
            cells = {}
        views = [ArrayView(nums, cells, pointers=marks, subs=marked)]
        if kind != 'done':
            views.append(ChipsView([(f'from {i}', 'good') for i in range(left - starts, left)], title='Good starts for this end', empty='(none)'))
        cap, sub, hold = words(e, nums, k, note, seen)
        if kind == 'add':
            seen.add('add' if starts else 'none')
        sc.frame(views, cap, sub, hold, legend=legend, counters={'odd': f"{e['odds']} of {k}", 'starts': starts, 'total': e['total']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's first two examples
        assert by_every_piece(*case) == one_per_window(*case) == only_odd_ends(*case) == want
    assert by_every_piece(*MAIN) == 16 and one_per_window(*MAIN) == only_odd_ends(*MAIN) == 4
    assert by_every_piece(*HARD_ONE) == 8 and one_per_window(*HARD_ONE) == 3
    assert by_every_piece(*HARD_ENDS) == 9 and only_odd_ends(*HARD_ENDS) == 4
    return [
        (build(HARD_ONE, 'Hard example: nums = [2,4,1,6,3,8,5], k = 2. Even numbers in front, and a third odd one. Answer: 8.', NOTES_ONE),
         "Use a normal window, and add 1 whenever it has k odd numbers. LeetCode's first two examples come out right that way. Here, there are several starts "
         "for the same end, and you'd return 3. The right answer is 8."),
        (build(HARD_ENDS, 'Hard example: nums = [1,2,4,3,6], k = 1. Pieces that end with an even number. Answer: 9.', NOTES_ENDS),
         "Count the good starts, but only when an odd number comes in. That's also right for LeetCode's first two examples. Here, most of the pieces end with an "
         "even number, and you'd return 4. The right answer is 9."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 3: nums = [2,2,2,1,2,2,1,2,2,2], k = 2', NOTES_MAIN)
    finish(sc, 1248, "Watch the good starts when the second odd number comes in: there are four of them, and they stay good for every even number after it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
