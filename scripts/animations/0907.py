#!/usr/bin/env python3
"""#907 Sum of Subarray Minimums: add up the pieces by where they end, and keep equal minimums in groups.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [3, 1, 2, 4]                                              # LeetCode example 1
SAMPLES = [(MAIN, 17), ([11, 81, 94, 43, 3], 444)]
# Notes are keyed by (kind of step, position, value of the group), (kind, position) or the kind alone, and hold the frame.
NOTES_MAIN = {
    ('drop', 1, 3): "The piece 3, 1 has 1 as its smallest number now. The 3 doesn't matter any more.",
    ('join', 1): "Both pieces that end here have the same smallest number. So they're one group from now on.",
}

# Hard examples (interactive page only).
# 1) Counting for each number how far it rules, with "larger or equal" on both sides. Passes both of LeetCode's examples.
HARD_EQUAL = [3, 5, 3, 4]
NOTES_EQUAL = {
    'start': "The 3 is there twice. A piece that holds both of them must still count only once.",
    ('drop', 2, 3): "It's equal, so nothing changes for these pieces. They only join the group of the new 3.",
    ('sum', 2): "The piece 3, 5, 3 is one of these three, and it adds 3 only once. It ends here, and nowhere else.",
    'done': "Ask each 3 how many pieces it rules, and both claim 3, 5, 3 and also 3, 5, 3, 4. You'd get 39.",
}
# 2) Counting a group as one start when it's taken off. Passes LeetCode's first example, but not the second.
HARD_GROUPS = [4, 6, 5, 7, 2]
NOTES_GROUPS = {
    ('join', 2): "This group stands for two starts: the 6 and the 5 itself. We have to remember that number.",
    ('drop', 4, 5): "One entry, but two starts. Add 1 here, and you lose a piece.",
    ('join', 4): "All five pieces that end here have 2 as their smallest number.",
    'done': "Count each group as one start, and the last row would only have four 2s. You'd get 57.",
}


def by_every_piece(arr):
    """The slow, certain answer: the smallest number of every piece."""
    return sum(min(arr[i:j]) for i in range(len(arr)) for j in range(i + 1, len(arr) + 1))


def both_sides_equal(arr):
    """First attempt 1: how far does each number rule? With 'larger or equal' on both sides."""
    total = 0
    for i, x in enumerate(arr):
        left = right = i
        while left > 0 and arr[left - 1] >= x:
            left -= 1
        while right < len(arr) - 1 and arr[right + 1] >= x:
            right += 1
        total += x * (i - left + 1) * (right - i + 1)
    return total


def group_is_one(arr):
    """First attempt 2: every group that's taken off adds 1 to the count."""
    groups = []
    ending_here = total = 0
    for x in arr:
        starts = 1
        while groups and groups[-1][0] >= x:
            value, count = groups.pop()
            ending_here -= value * count
            starts += 1
        groups.append((x, starts))
        ending_here += x * starts
        total += ending_here
    return total


def trace(arr):
    events = []
    st = dict(i=None, groups=[], ending=0, total=0, starts=0)

    def rec(kind, **kw):
        events.append({**st, 'groups': list(st['groups']), 'kind': kind, **kw})

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def sumSubarrayMins(self, arr: list[int]) -> int:
            groups = []
            ending_here = total = 0
            st['groups'] = groups                                # display only
            rec('start')

            i = -1                                               # display only
            for x in arr:
                starts = 1
                i += 1                                           # display only
                st.update(i=i, starts=starts)                    # display only
                rec('look')
                while groups and groups[-1][0] >= x:
                    value, count = groups.pop()
                    ending_here -= value * count
                    starts += count
                    st.update(ending=ending_here, starts=starts)  # display only
                    rec('drop', value=value, count=count)
                groups.append((x, starts))
                rec('join')
                ending_here += x * starts
                st['ending'] = ending_here                       # display only

                total += ending_here
                st['total'] = total                              # display only
                rec('sum')
            try:                                                 # so the last step is tied to the return line
                return total % (10**9 + 7)
            finally:
                rec('done')

    assert Solution().sumSubarrayMins(list(arr)) == by_every_piece(arr)
    return events


def starts_text(n):
    return f"{n} start{'s' if n != 1 else ''}"


def row_of(e, arr):
    """The smallest number for each starting point, read from the groups. Open starts wait for the new number."""
    row, marks = [], {}
    for k, (value, count) in enumerate(e['groups']):
        for _ in range(count):
            row.append(value)
            marks[len(row) - 1] = 'active' if e['kind'] in ('join', 'sum') and k == len(e['groups']) - 1 else 'window'
    if e['kind'] in ('look', 'drop'):
        for j in range(e['starts']):
            row.append(arr[e['i']])
            marks[len(row) - 1] = 'bad' if e['kind'] == 'drop' and j < e['count'] else 'active'
    for j in range(len(row), len(arr)):
        marks[j] = 'muted'
    return row + [None] * (len(arr) - len(row)), marks


def words(e, arr, note):
    kind, i = e['kind'], e['i']
    if kind == 'start':
        return "We go through the list, and at each number, we look at all the pieces that end there.", note or "There's one piece for each place where it can start. The second row will show the smallest number of each.", KEY
    if kind == 'done':
        return f"Every piece has been counted once, at the place where it ends. The total is {e['total']}.", note or "Each number made one group, and each group was taken off at most once.", END
    x = arr[i]
    if kind == 'look':
        if i == 0:
            return f"The first number is {x}. Only one piece ends here: the {x} alone.", note, STEP
        return f"The next number is {x}. A new piece starts here, and all the others get longer by one.", note, 1.6
    if kind == 'drop':
        v, c = e['value'], e['count']
        what = 'joins the new number' if v == x else f"drops to {x}"
        return f"The smallest number {v}, with {starts_text(c)}, isn't smaller than {x}. So it {what}.", note, KEY if note else 1.8
    if kind == 'join':
        n = e['starts']
        if len(e['groups']) > 1 and n == 1:
            return f"The {e['groups'][-2][0]} is smaller than {x}, so nothing changes for the older pieces. The {x} gets its own group.", note, KEY if note else STEP
        return f"{x} is now the smallest number for {starts_text(n)}. That's a group on the stack.", note, KEY if note else STEP
    row = [str(v) for v, c in e['groups'] for _ in range(c)]
    how = f"{' plus '.join(row)} is {e['ending']}" if len(row) > 1 else f"That's {e['ending']}"
    return f"{how} for all the pieces that end here. The total is {e['total']}.", note, KEY if note else 1.8


def build(arr, subtitle, notes=None):
    sc = Scene('#907 Sum of Subarray Minimums', subtitle, height=560, side_width=250)
    notes = notes or {}
    legend = [(ACTIVE, 'new number'), (style('window')[1], 'unchanged'), (style('bad')[1], 'just dropped')]
    for e in trace(arr):
        kind, i = e['kind'], e['i']
        note = notes.get((kind, i, e['value'])) if kind == 'drop' else notes.get(kind) or notes.get((kind, i))
        cells = {} if i is None else {j: 'plain' for j in range(i)} | {i: 'active'} | {j: 'muted' for j in range(i + 1, len(arr))}
        if kind == 'done':
            cells = {j: 'good' for j in range(len(arr))}
        row, marks = row_of(e, arr)
        items = [(f'{v}: {starts_text(c)}', 'active' if kind in ('join', 'sum') and k == len(e['groups']) - 1 else 'window') for k, (v, c) in enumerate(e['groups'])]
        cap, sub, hold = words(e, arr, note or '')
        sc.frame([ArrayView(arr, cells, title='arr     ', cell=66),
                  ArrayView(row, marks, title='smallest', cell=66)], cap, sub, hold, legend=legend,
                 side=StackView(items, 'Groups', note='newest on top', empty='(none)'), counters={'sum here': e['ending'], 'total': e['total']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for arr, want in SAMPLES:                                    # the first attempt passes both of LeetCode's examples
        assert by_every_piece(arr) == both_sides_equal(arr) == want
    assert [group_is_one(arr) for arr, _ in SAMPLES] == [17, 438]  # and the second only the first
    assert by_every_piece(HARD_EQUAL) == 33 and both_sides_equal(HARD_EQUAL) == 39
    assert by_every_piece(HARD_GROUPS) == 59 and group_is_one(HARD_GROUPS) == 57
    return [
        (build(HARD_EQUAL, 'Hard example: arr = [3,5,3,4]. Two equal numbers. Answer: 33.', NOTES_EQUAL),
         "Count for each number how far it reaches to both sides until something smaller comes. That passes both of LeetCode's examples. Here, the two 3s "
         "both claim the pieces they're in together, and you'd get 39. The right answer is 33."),
        (build(HARD_GROUPS, 'Hard example: arr = [4,6,5,7,2]. A group that stands for two starts. Answer: 59.', NOTES_GROUPS),
         "Add 1 for each group you take off, and not its count. That passes LeetCode's first example. Here, one of the groups stands for two starts, "
         "and you'd get 57. The right answer is 59."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: arr = [3,1,2,4]', NOTES_MAIN)
    finish(sc, 907, "Watch the 1 come in: the piece that starts at the 3 has a new smallest number, and joins the 1 in one group.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
