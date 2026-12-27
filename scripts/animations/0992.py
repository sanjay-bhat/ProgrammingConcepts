#!/usr/bin/env python3
"""#992 Subarrays with K Different Integers: the good starts lie between two left edges.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 2, 1, 2, 3], 2)                                      # LeetCode example 1
SAMPLES = [(MAIN, 7), (([1, 2, 1, 3, 4], 3), 3)]
# Notes are keyed by (kind of step, position of the new number), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    ('add', 1): "Begin at the first 1, and you have two kinds. Begin at the 2, and there's only one.",
    ('add', 4): "Further left, the 1 would be a third kind. Further right, the 3 would be alone.",
}

# Hard examples (interactive page only).
# 1) The trick from #1248: one window that remembers its starts. It passes LeetCode's second example, but not the first.
HARD_BACK = ([1, 2, 1, 1, 3, 1], 2)
NOTES_BACK = {
    ('add', 2): "The 1 is back. The start at the first 1 is still good, and now the 2 is a good start as well.",
    ('add', 5): "The 1 is back once more, so three starts are good: from either 1, and from the 3.",
    'done': "With one window that forgets its old starts whenever a number comes back, you'd return 6.",
}
# 2) A guard that doesn't let a window get empty. Passes both of LeetCode's examples.
HARD_ONE = ([5, 5, 5, 2, 2], 1)
NOTES_ONE = {
    'start': "With k = 1, the narrow window must have fewer than one kind. So it can't hold anything at all.",
    ('narrow', 0): "The narrow window is empty now. That looks strange, but it's right: even a single number is already one kind.",
    ('add', 2): "Three equal numbers, and each of them is a good start. The narrow edge has to be behind the end for that.",
    'done': "Always keep at least one number in the window, and one start is missing at each of the five steps. You'd return 4.",
}


def by_every_piece(nums, k):
    """The slow, certain answer: check every piece."""
    return sum(len(set(nums[i:j])) == k for i in range(len(nums)) for j in range(i + 1, len(nums) + 1))


def one_window_with_starts(nums, k):
    """First attempt 1: the solution of #1248, with kinds in place of odd numbers."""
    count, left, starts, total = {}, 0, 0, 0
    for n in nums:
        if n not in count:
            starts = 0
        count[n] = count.get(n, 0) + 1
        while len(count) == k:
            starts += 1
            count[nums[left]] -= 1
            if count[nums[left]] == 0:
                del count[nums[left]]
            left += 1
        total += starts
    return total


def never_empty(nums, k):
    """First attempt 2: at most k, minus at most k - 1, but a window always keeps at least one number."""
    def at_most(limit):
        count, left, total = {}, 0, 0
        for right, n in enumerate(nums):
            count[n] = count.get(n, 0) + 1
            while len(count) > limit and left < right:
                count[nums[left]] -= 1
                if count[nums[left]] == 0:
                    del count[nums[left]]
                left += 1
            total += right - left + 1
        return total
    return at_most(k) - at_most(k - 1)


def trace(nums, k):
    events = []
    st = dict(wide={}, narrow={}, wide_left=0, narrow_left=0, total=0, right=None)

    def rec(kind, **kw):
        events.append({**st, 'wide': dict(st['wide']), 'narrow': dict(st['narrow']), 'kind': kind, **kw})

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def subarraysWithKDistinct(self, nums: list[int], k: int) -> int:
            wide = {}
            narrow = {}
            wide_left = narrow_left = total = 0
            st.update(wide=wide, narrow=narrow)                  # display only
            rec('start')

            for n in nums:
                st['right'] = 0 if st['right'] is None else st['right'] + 1  # display only
                wide[n] = wide.get(n, 0) + 1
                narrow[n] = narrow.get(n, 0) + 1
                rec('in')

                while len(wide) > k:
                    gone = nums[wide_left]
                    wide[gone] -= 1
                    if wide[gone] == 0:
                        del wide[gone]
                    wide_left += 1
                    st['wide_left'] = wide_left                  # display only
                    rec('wide', out=gone, more=len(wide) > k)

                while len(narrow) >= k:
                    gone = nums[narrow_left]
                    narrow[gone] -= 1
                    if narrow[gone] == 0:
                        del narrow[gone]
                    narrow_left += 1
                    st['narrow_left'] = narrow_left              # display only
                    rec('narrow', out=gone, more=len(narrow) >= k)

                total += narrow_left - wide_left
                st['total'] = total                              # display only
                rec('add')
            try:                                                 # so the last step is tied to the return line
                return total
            finally:
                rec('done')

    assert Solution().subarraysWithKDistinct(list(nums), k) == by_every_piece(nums, k)
    return events


def kinds(n):
    return f"{n} kind{'s' if n != 1 else ''}"


def times(n):
    return {1: 'once', 2: 'twice'}.get(n, f'{n} times')


def words(e, nums, k, note, seen):
    kind = e['kind']
    if kind == 'start':
        return (f"We use two windows with the same end. The wide one may have {kinds(k)}, the narrow one {f'only {k - 1}' if k > 1 else 'none'}.",
                note or "A kind is one of the different numbers.", KEY)
    if kind == 'done':
        return f"That's the whole list. {e['total']} pieces have exactly {kinds(k)}.", note or "Neither edge ever went back to the left.", END
    if kind == 'in':
        tail = "That's one too many." if len(e['wide']) > k else "That's allowed."
        return f"{nums[e['right']]} comes into both windows. The wide window has {kinds(len(e['wide']))}. {tail}", note, KEY if note or len(e['wide']) > k else STEP
    if kind == 'wide':
        out, tail = e['out'], "But that's not enough yet." if e['more'] else f"Now it's {kinds(k)} again."
        why = f"There's another {out} in it." if out in e['wide'] else f"It was the last {out}."
        return f"The wide window drops a {out}. {why} {tail}", note, KEY if note or 'wide' not in seen else STEP
    if kind == 'narrow':
        out, tail = e['out'], "It still has too many." if e['more'] else f"Now it has fewer than {k}." if e['narrow'] else "Now it's empty."
        why = f"There's another {out} in it." if out in e['narrow'] else f"It was the last {out}."
        return f"The narrow window drops a {out}. {why} {tail}", note, KEY if note or 'narrow' not in seen else STEP
    new = e['narrow_left'] - e['wide_left']
    if not new:
        return "Both edges are at the same place, so there's no good start. Add nothing.", note, KEY if note else STEP
    return f"There {'are' if new > 1 else 'is'} {new} start{'s' if new > 1 else ''} between the two edges. Add {new}.", note, KEY if note or 'add' not in seen else STEP


def build(case, subtitle, notes=None):
    nums, k = case
    sc = Scene('#992 Subarrays with K Different Integers: two left edges', subtitle, height=610)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'the end'), (style('good')[1], 'exactly k kinds from here'), (style('window')[1], 'too few kinds'), (style('muted')[1], 'too many kinds')]
    for e in trace(nums, k):
        kind, lo, hi, right = e['kind'], e['wide_left'], e['narrow_left'], e['right']
        note = notes.get(kind) or notes.get((kind, right), '')
        if kind in ('wide', 'narrow') and e['more']:
            note = ''                                            # the note belongs to the last one that leaves
        cells, marks = {}, {}
        if right is not None and kind != 'done':
            cells = {i: 'muted' for i in range(lo)}
            cells[right] = 'active'
            if kind == 'add':                                    # only now are both edges where they belong
                cells.update({i: 'window' for i in range(hi, right)})
                cells.update({i: 'good' for i in range(lo, hi)})
            marks = {'wide': lo, 'narrow': hi, 'end': right}
        views = [ArrayView(nums, cells, pointers=marks)]
        if kind != 'done':
            for name, table, limit in (('Wide window', e['wide'], k), ('Narrow window', e['narrow'], k - 1)):
                chips = [(f'{n}: {times(c)}', 'bad' if len(table) > limit else 'plain') for n, c in table.items()]
                views.append(ChipsView(chips, title=f'{name}: {len(table)} of at most {limit}', empty='(empty)'))
        cap, sub, hold = words(e, nums, k, note, seen)
        if kind != 'add' or hi > lo:
            seen.add(kind)
        sc.frame(views, cap, sub, hold, legend=legend, counters={'total': e['total']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # the guard passes LeetCode's examples
        assert by_every_piece(*case) == never_empty(*case) == want
    assert one_window_with_starts(*SAMPLES[1][0]) == 3 and one_window_with_starts(*MAIN) == 4
    assert by_every_piece(*HARD_BACK) == 10 and one_window_with_starts(*HARD_BACK) == 6
    assert by_every_piece(*HARD_ONE) == 9 and never_empty(*HARD_ONE) == 4
    return [
        (build(HARD_BACK, 'Hard example: nums = [1,2,1,1,3,1], k = 2. The 1 keeps coming back. Answer: 10.', NOTES_BACK),
         "Take the solution of #1248, one window that remembers its good starts, and count kinds in place of odd numbers. That's right for LeetCode's second "
         "example. But a number that has left can come back, and then you'd return 6. The right answer is 10."),
        (build(HARD_ONE, 'Hard example: nums = [5,5,5,2,2], k = 1. The narrow window has to be empty. Answer: 9.', NOTES_ONE),
         "Make sure that a window always keeps at least one number. It looks like a sensible guard, and it passes both of LeetCode's examples. But with k = 1, "
         "the narrow window has to be empty. You'd return 4, and the right answer is 9."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = [1,2,1,2,3], k = 2', NOTES_MAIN)
    finish(sc, 992, "Watch the two edges, wide and narrow. If you begin anywhere between them, you have exactly k kinds, so their distance is what gets added.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
