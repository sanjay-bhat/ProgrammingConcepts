#!/usr/bin/env python3
"""#862 Shortest Subarray with Sum at Least K: a line of starts whose sums only go up.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([2, -1, 2], 3)                                           # LeetCode example 3
MAIN_TAB = 'LeetCode example'
SAMPLES = [(([1], 1), 1), (([1, 2], 4), -1), (MAIN, 3)]
# Notes are keyed by (kind of step, how many numbers we've added), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    'start': "The first sum is 0, because nothing has been added yet. A piece can start right there.",
    ('back', 2): "The new start is later, so its pieces are shorter. And its sum is smaller, so there's more left after subtracting.",
    ('front', 3): "We don't need this start any more. With a later end, its piece would only get longer.",
}

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# 1) A plain sliding window.
HARD_WINDOW = ([6, -6, 5, 3, 5], 8)
NOTES_WINDOW = {
    ('back', 2): "The 6 and the minus 6 cancel each other out. A piece that starts behind them is just as good, and shorter.",
    ('front', 4): "A window that only looks at its own sum has all four numbers here. It drops the 6, sees only 2, and stops.",
    'done': "Dropping the minus 6 would have made the sum larger again, but a window doesn't expect that. It would return 4.",
}
# 2) Nothing is ever removed at the back.
HARD_BLOCKED = ([6, -3, 6, 2], 7)
NOTES_BLOCKED = {
    ('back', 2): "If you leave the 6 in the line, it stands in front of the 3, although it's the worse start of the two.",
    ('front', 4): "With the 6 still at the front, you'd see 11 minus 6, which is only 5, and stop looking. The 3 behind it would never get its turn.",
    'done': "Without the removal at the back, you'd miss the last piece, and return 3.",
}


def by_every_piece(nums, k):
    """The slow, certain answer: add up every piece."""
    n = len(nums)
    return min((j - i for i in range(n) for j in range(i + 1, n + 1) if sum(nums[i:j]) >= k), default=-1)


def sliding_window(nums, k):
    """First attempt 1: make the window shorter from the left as long as its sum is at least k."""
    left = total = 0
    best = len(nums) + 1
    for right, x in enumerate(nums):
        total += x
        while left <= right and total >= k:
            best = min(best, right - left + 1)
            total -= nums[left]
            left += 1
    return best if best <= len(nums) else -1


def never_from_the_back(nums, k):
    """First attempt 2: the line of starts, but useless ones are left in it."""
    starts, total, best = deque([(0, 0)]), 0, len(nums) + 1
    for end, x in enumerate(nums, 1):
        total += x
        while starts and total - starts[0][1] >= k:
            best = min(best, end - starts.popleft()[0])
        starts.append((end, total))
    return best if best <= len(nums) else -1


def trace(nums, k):
    events = []
    st = dict(starts=(), total=0, end=0, best=None, sums=(0,), where=None)

    def rec(kind, **kw):
        events.append({**st, 'starts': list(st['starts']), 'kind': kind, **kw})

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def shortestSubarray(self, nums: List[int], k: int) -> int:
            n = len(nums)
            best = n + 1
            starts = deque([(0, 0)])
            st['starts'] = starts                                # display only
            rec('start')
            total = 0

            for end, x in enumerate(nums, 1):
                total += x
                st.update(total=total, end=end, sums=st['sums'] + (total,))   # display only
                rec('add', x=x)
                worked = False                                   # display only
                while starts and total - starts[0][1] >= k:
                    best = min(best, end - starts[0][0])
                    front = starts[0]                            # display only
                    better = st['best'] is None or best < st['best']   # display only
                    if better:                                   # display only
                        st.update(best=best, where=(front[0], end))    # display only
                    starts.popleft()
                    rec('front', gone=front, better=better)
                    worked = True                                # display only
                if starts and not worked:                        # display only
                    rec('no', front=starts[0])
                gone = []                                        # display only
                while starts and starts[-1][1] >= total:
                    gone.insert(0, starts[-1])                   # display only
                    starts.pop()
                if gone:                                         # display only
                    rec('back', gone=gone)
                starts.append((end, total))
                if end < n:                                      # display only
                    rec('join')
            try:                                                 # so the last step is tied to the return line
                return best if best <= n else -1
            finally:
                rec('done')

    assert Solution().shortestSubarray(list(nums), k) == by_every_piece(nums, k)
    return events


def say(n):
    return f'minus {-n}' if n < 0 else str(n)


def words(e, nums, k, note, seen):
    kind, total, end = e['kind'], e['total'], e['end']
    if kind == 'start':
        return f"We look for two sums with a difference of at least {k}, as close together as possible.", note or "The first sum is 0, before anything has been added.", KEY
    if kind == 'done':
        best = e['best']
        return (f"That's the end. {'No piece adds up to ' + str(k) + '.' if best is None else f'The shortest piece has {best} numbers.'}",
                note or "Each start joined the line once, and left it at most once.", END)
    if kind == 'add':
        return f"Add {say(e['x'])}. The sum is {say(total)} now.", note, KEY if note else STEP
    if kind == 'no':
        s = e['front'][1]
        text = f"The front of the line has {say(s)}. {total} minus {say(s)} is {say(total - s)}, and that's less than {k}."
        first = 'no' not in seen and len(e['starts']) > 1
        return text, note or ("The front has the smallest sum. If it doesn't work, no other start does." if first else ''), KEY if note else STEP + .3
    if kind == 'front':
        pos, s = e['gone']
        size = end - pos
        tail = 'the shortest so far' if e['better'] else 'no improvement'
        return f"{total} minus the front's {say(s)} is {total - s}, so that's enough. The piece has the length {size}, {tail}.", note, KEY if note or e['better'] else STEP + .5
    if kind == 'back':
        sums = [say(s) for _, s in e['gone']]
        who = f"The start with {sums[0]} leaves" if len(sums) == 1 else f"The starts with {' and '.join(sums)} leave"
        return f"{who} at the back. The new sum, {say(total)}, is later and isn't larger.", note, KEY
    return f"The new sum joins at the back: the next piece could start here.", note, KEY if note else STEP


def build(case, subtitle, notes=None):
    nums, k = case
    sc = Scene('#862 Shortest Subarray with Sum at Least K', subtitle, height=580)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'this step'), (style('window')[1], 'waiting as a start'), (style('good')[1], 'enough'), (style('bad')[1], 'thrown out')]
    for e in trace(nums, k):
        kind, end = e['kind'], e['end']
        note = notes.get(kind) or notes.get((kind, end), '')
        shown = [str(s) for s in e['sums']] + [''] * (len(nums) - end)
        waiting = {p for p, _ in e['starts']}
        marks = {i: 'window' if i in waiting else 'muted' for i in range(end)}
        marks.update({i: 'muted' for i in range(end + 1, len(nums) + 1)})
        marks[end] = 'active'
        cells, window = {}, None
        items = [(f'{s} at {p}', 'active' if p == end else 'window') for p, s in e['starts']]
        if end and kind != 'done':
            cells[end - 1] = 'active'
        if kind == 'front':
            p, s = e['gone']
            cells = {i: 'good' for i in range(p, end)}
            window = (p, end - 1)
            marks[p] = marks[end] = 'good'
        if kind == 'no':
            items[0] = (items[0][0], 'active')
        if kind == 'back':
            marks.update({p: 'bad' for p, _ in e['gone']})
        if kind == 'done':
            marks = {i: 'muted' for i in range(len(nums) + 1)}
            if e['where']:
                p, q = e['where']
                cells, window = {i: 'good' for i in range(p, q)}, (p, q - 1)
                marks[p] = marks[q] = 'good'
        views = [ArrayView(nums, cells, window=window, title='nums', indices=False, cell=50),
                 ArrayView(shown, marks, title='sums', cell=50),
                 QueueView(items, title='Starts: sum at position')]
        cap, sub, hold = words(e, nums, k, note, seen)
        seen.add(kind)
        sc.frame(views, cap, sub, hold, legend=legend, counters={'k': k, 'sum': e['total'], 'shortest': e['best'] or '-'})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_every_piece(*case) == sliding_window(*case) == never_from_the_back(*case) == want
    assert by_every_piece(*HARD_WINDOW) == 2 and sliding_window(*HARD_WINDOW) == 4
    assert by_every_piece(*HARD_BLOCKED) == 2 and never_from_the_back(*HARD_BLOCKED) == 3
    return [
        (build(HARD_WINDOW, 'Hard example: nums = [6,-6,5,3,5], k = 8. A negative number in the window. Answer: 2.', NOTES_WINDOW),
         "Use a plain sliding window, and make it shorter as long as its sum is at least k. That passes all three of LeetCode's examples. Here, a negative number "
         "hides behind the first one, and the window stops too early. You'd return 4. The right answer is 2."),
        (build(HARD_BLOCKED, 'Hard example: nums = [6,-3,6,2], k = 7. A useless start blocks a good one. Answer: 2.', NOTES_BLOCKED),
         "Keep all the starts in the line, and only remove those that have worked. That passes all three examples, too. Here, a start with a large sum stands in "
         "front of a better one. You'd return 3. The right answer is 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 3: nums = [2,-1,2], k = 3', NOTES_MAIN)
    finish(sc, 862, "Watch the start with the sum 2: as soon as a smaller sum comes after it, it can't win any more, and it has to leave.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
