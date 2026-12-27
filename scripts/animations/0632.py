#!/usr/bin/env python3
"""#632 Smallest Range Covering Elements from K Lists: only the smallest number moves.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import heapq
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[4, 10, 15, 24, 26], [0, 9, 12, 20], [5, 18, 22, 30]]    # LeetCode example 1
SAMPLES = [(MAIN, [20, 24]), ([[1, 2, 3], [1, 2, 3], [1, 2, 3]], [1, 1])]
# Notes are keyed by (kind of step, smallest number), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    ('move', 0): "Moving the 4 or the 5 couldn't make the range shorter. The 0 would still be the left end.",
    ('range', 4): "It's just as long, but it starts further right. So we keep the first one.",
    ('end', 20): "Any range further right would leave list 2 out. 22 to 24 is shorter, but it doesn't count.",
}

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# 1) For each number of the first list, take the nearest one from every other list.
HARD_NEAR = [[2, 4, 14, 21], [13, 16], [17, 21]]
NOTES_NEAR = {
    ('range', 13): "These are the numbers nearest to the 14: the 13 just before it, and the 17 behind it. But they pull in two directions.",
    ('range', 14): "The 16 is further away from the 14 than the 13 is. But it lies on the same side as the 17, and that's better.",
    'done': "If you take the nearest number from each list, you never look at 14, 16 and 17 together. You'd return [13,17].",
}
# 2) The largest number starts at 0.
HARD_NEGATIVE = [[-6, -2], [-8, -1], [-3, -1]]
NOTES_NEGATIVE = {
    'start': "All the numbers are below 0. So the largest of them must be found, and we can't start with 0.",
    ('range', -8): "If the largest had started at 0, this would be minus 8 to 0. And 0 isn't in any of the lists.",
    ('range', -6): "It's as long as the first one. The first one started further left, so it stays.",
    'done': "With a largest number that starts at 0, every range ends at 0, and you'd return [-2,0].",
}


def by_every_pair(nums):
    """The slow, certain answer: every pair of numbers as the two ends."""
    values = sorted({n for numbers in nums for n in numbers})
    return list(min((b - a, a, b) for a in values for b in values
                    if a <= b and all(any(a <= n <= b for n in numbers) for numbers in nums))[1:])


def nearest_to_the_first(nums):
    """First attempt 1: for each number of the first list, the nearest one from every other list."""
    best = None
    for n in nums[0]:
        chosen = [n] + [min(numbers, key=lambda x: abs(x - n)) for numbers in nums[1:]]
        now = (max(chosen) - min(chosen), min(chosen), max(chosen))
        best = now if best is None else min(best, now)
    return list(best[1:])


def largest_starts_at_zero(nums):
    """First attempt 2: the same as the solution, but the largest number starts at 0."""
    heap = [(numbers[0], i, 0) for i, numbers in enumerate(nums)]
    heapq.heapify(heap)
    largest, best = max(0, *(numbers[0] for numbers in nums)), [-100000, 100000]
    while True:
        smallest, i, pos = heapq.heappop(heap)
        if largest - smallest < best[1] - best[0]:
            best = [smallest, largest]
        if pos + 1 == len(nums[i]):
            return best
        heapq.heappush(heap, (nums[i][pos + 1], i, pos + 1))
        largest = max(largest, nums[i][pos + 1])


def trace(nums):
    events = []
    st = dict(held={i: 0 for i in range(len(nums))}, best=None, largest=None, smallest=None, at=None)

    def rec(kind, **kw):
        events.append({**st, 'held': dict(st['held']), 'kind': kind, **kw})

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def smallestRange(self, nums: list[list[int]]) -> list[int]:
            heap = [(numbers[0], i, 0) for i, numbers in enumerate(nums)]
            heapq.heapify(heap)
            largest = max(numbers[0] for numbers in nums)
            best = [-100000, 100000]
            st.update(largest=largest)                           # display only
            rec('start')

            while True:
                smallest, i, pos = heapq.heappop(heap)
                st.update(smallest=smallest, at=i)               # display only
                if not largest - smallest < best[1] - best[0]:   # display only
                    rec('range', better=False)
                if largest - smallest < best[1] - best[0]:
                    best = [smallest, largest]
                    st.update(best=tuple(best))                  # display only
                    rec('range', better=True)
                if pos + 1 == len(nums[i]):
                    rec('end')
                    st['at'] = None                              # display only
                    try:                                         # so the last step is tied to the return line
                        return best
                    finally:
                        rec('done')
                number = nums[i][pos + 1]
                heapq.heappush(heap, (number, i, pos + 1))
                grew = number > largest                          # display only
                largest = max(largest, number)
                st['held'][i] = pos + 1                          # display only
                st.update(largest=largest)                       # display only
                rec('move', number=number, grew=grew)

    assert Solution().smallestRange([list(x) for x in nums]) == by_every_pair(nums)
    return events


def say(n):
    return f'minus {-n}' if n < 0 else str(n)


def words(e, nums, note, seen):
    kind, small, big, best = e['kind'], e['smallest'], e['largest'], e['best']
    if kind == 'start':
        return f"We hold one number from each list, first the smallest ones. The largest of them is {say(big)}.", note or "The range has to reach from the smallest number we hold to the largest.", KEY
    if kind == 'done':
        return f"The shortest range goes from {say(best[0])} to {say(best[1])}. That's a length of {best[1] - best[0]}.", note or "We only ever moved the smallest number, because no other move could make the range shorter.", END
    if kind == 'range':
        text = f"The smallest number is {say(small)}, so the range is {say(small)} to {say(big)}, with the length {big - small}. "
        if e['better']:
            return text + ("That's the first one." if 'range' not in seen else "That's the shortest so far."), note, KEY if note or 'range' in seen else STEP + .5
        return text + "That isn't shorter.", note, KEY if note else STEP + .3
    if kind == 'end':
        return f"The {say(small)} was the last number in list {e['at'] + 1}. So we have to stop.", note or "Any range further right would leave this list out.", KEY
    tail = "It's the new largest number." if e['grew'] else ''
    return f"The smallest number moves: list {e['at'] + 1} goes on from {say(small)} to {say(e['number'])}. {tail}".strip(), note, KEY if note else STEP + .3


def build(nums, subtitle, notes=None):
    sc = Scene('#632 Smallest Range: move the smallest', subtitle, height=640)
    notes, seen = notes or {}, set()
    legend = [(style('window')[1], 'held'), (ACTIVE, 'the smallest, it moves'), (style('good')[1], 'best range')]
    lo, hi = min(x[0] for x in nums), max(x[-1] for x in nums)
    for e in trace(nums):
        kind, at, best = e['kind'], e['at'], e['best']
        note = notes.get(kind) or notes.get((kind, e['smallest']), '')
        views = []
        for i, numbers in enumerate(nums):
            here = e['held'][i]
            cells = {j: 'muted' for j in range(here)}
            cells[here] = 'active' if i == at else 'window'
            if kind == 'done':
                cells = {j: 'good' if best[0] <= n <= best[1] else 'muted' for j, n in enumerate(numbers)}
            views.append(ArrayView(numbers, cells, title=f'list {i + 1}', indices=False, cell=46))
        small = min(nums[i][j] for i, j in e['held'].items())
        now = (small, e['largest'], f"{small} to {e['largest']}", 'window')
        bars = [] if kind == 'done' else [now]
        if best:
            bars.append((best[0], best[1], 'best', 'good'))
        views.append(IntervalView(bars, lo=lo, hi=hi))
        cap, sub, hold = words(e, nums, note, seen)
        seen.add(kind)
        sc.frame(views, cap, sub, hold, legend=legend, counters={'largest': e['largest'], 'best length': best[1] - best[0] if best else '-'})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_every_pair(nums) == nearest_to_the_first(nums) == largest_starts_at_zero(nums) == want
    assert by_every_pair(HARD_NEAR) == [14, 17] and nearest_to_the_first(HARD_NEAR) == [13, 17]
    assert by_every_pair(HARD_NEGATIVE) == [-2, -1] and largest_starts_at_zero(HARD_NEGATIVE) == [-2, 0]
    return [
        (build(HARD_NEAR, 'Hard example: nums = [[2,4,14,21],[13,16],[17,21]]. The nearest number is the wrong one. Answer: [14,17].', NOTES_NEAR),
         "For each number of the first list, take the nearest one from every other list. That passes both of LeetCode's examples. Here, the nearest ones lie on "
         "both sides, and that makes the range longer. You'd return [13,17]. The right answer is [14,17]."),
        (build(HARD_NEGATIVE, 'Hard example: nums = [[-6,-2],[-8,-1],[-3,-1]]. Everything is below 0. Answer: [-2,-1].', NOTES_NEGATIVE),
         "Start the largest number at 0. That passes both examples, because they have no negative numbers. Here, every range would end at 0, which isn't in any "
         "list. You'd return [-2,0]. The right answer is [-2,-1]."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = [[4,10,15,24,26],[0,9,12,20],[5,18,22,30]]', NOTES_MAIN)
    finish(sc, 632, "Watch which number moves: it's always the smallest of the three, because only that can make the range shorter.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
