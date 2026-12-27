#!/usr/bin/env python3
"""#453 Minimum Moves to Equal Array Elements: count the blocks above the smallest number.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. Each number is a column of blocks. The main example first
shows one real move beside its twin: raising all but one, and lowering that one.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = [2, 1, 4]
SAMPLES = [([1, 2, 3], 3), ([1, 1, 1], 0)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by the place in the list, or by a kind of step.
# 1) Raising every number to the largest one.
HARD_UP = [2, 5, 5]
NOTES_UP = {
    'start': "Only the 2 is too low, and only by 3. So are three moves enough?",
    'smallest': "You can't raise the 2 alone. One of the fives always goes up with it.",
    'done': "Raising everyone to the largest number would give 3. In the real game, they all meet at 8, not at 5.",
}
# 2) Taking the first number as the smallest one.
HARD_ORDER = [4, 6, 1, 3]
NOTES_ORDER = {
    'start': "In both of LeetCode's examples, the first number is the smallest one. Here, it isn't.",
    'smallest': "The 4 at the front has to come down as well. We only know that after looking at every number.",
    0: "If you took the 4 as the smallest, this would be 0.",
    'done': "Measured from the first number, you'd get 0 + 2 − 3 − 1, and that's −2 moves.",
}


def play(nums):
    """The slow, certain answer: play the real moves, and always leave out the largest number."""
    nums, moves = list(nums), 0
    while min(nums) != max(nums):
        stays = nums.index(max(nums))
        nums = [x + (i != stays) for i, x in enumerate(nums)]
        moves += 1
    return moves


def up_to_largest(nums):
    """First attempt 1: raise every number to the largest one."""
    return sum(max(nums) - x for x in nums)


def from_first(nums):
    """First attempt 2: take the first number as the smallest."""
    return sum(x - nums[0] for x in nums)


def trace(nums, twin):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minMoves(self, nums: list[int]) -> int:
            rec('start')
            if twin:                                             # display only: one move and its twin
                rec('raise')
                rec('lower')
            smallest = min(nums)
            rec('smallest', smallest=smallest, moves=0)

            moves = 0
            i = -1                                               # display only
            for x in nums:
                i += 1                                           # display only
                moves += x - smallest
                rec('add', smallest=smallest, moves=moves, i=i)
            try:                                                 # so the last step is tied to the return line
                return moves
            finally:
                rec('done', smallest=smallest, moves=moves)

    assert Solution().minMoves(nums) == play(nums)
    return events


def listed(values):
    return ', '.join(map(str, values))


def words(e, nums, notes):
    k, top = e['kind'], max(nums)
    others = [x for x in nums if x != top]
    if k == 'start':
        return (f"The numbers are {listed(nums)}. In one move, all but one of them go up by 1.",
                notes.get(k) or "How many moves until they're all equal? Each block is 1.", KEY)
    if k == 'raise':
        return (f"Let's try a move. The {top} stays, and the {' and the '.join(map(str, others))} go up.",
                f"Now it's {listed([x + (x != top) for x in nums])}. The {top} has come one block closer to the others.", KEY)
    if k == 'lower':
        return (f"Go back, and take one block away from the {top}. It gives the same steps between the columns.",
                f"It's {listed([x - (x == top) for x in nums])}, just one lower everywhere. So we can count this kind of move.", KEY)
    low = e['smallest']
    if k == 'smallest':
        return (f"Now nobody goes up any more, so all of them have to come down to the smallest number, {low}.",
                notes.get(k) or "Everything above the arrow has to go. Each gold block is one move.", KEY)
    if k == 'add':
        x = nums[e['i']]
        note = notes.get(e['i'], '')
        if x == low:
            return f"The {x} is the smallest number. It doesn't have to move.", note, KEY if note else STEP
        d = x - low
        return f"The {x} is {d} above the smallest: plus {d}. That makes {e['moves']}.", note, KEY if note else STEP
    return (f"Every number is counted. The answer is {e['moves']}.",
            notes.get(k) or f"In the real game, they go up and all meet at {low + e['moves']}. The number of moves is the same.", END)


def build(nums, subtitle, notes=None, twin=False):
    n, high = len(nums), max(nums)
    sc = Scene('#453 Minimum Moves: how much is above the smallest?', subtitle, side_width=230, height=max(290 + 50 * high, 500))
    legend = [(style('window')[1], 'can stay'), (style('gold')[1], 'has to go'), (ACTIVE, 'we count these'), (style('good')[1], 'counted' if not twin else 'added, or counted')]
    for e in trace(nums, twin):
        k, low, i = e['kind'], e.get('smallest'), e.get('i', n if e['kind'] == 'done' else -1)
        now = [x + (x != high) if k == 'raise' else x - (x == high) if k == 'lower' else x for x in nums]
        values, looks = [['' for _ in nums] for _ in range(high)], {}
        for c, x in enumerate(nums):
            for b in range(1, high + 1):                         # b: the height of this block
                look = 'window' if b <= now[c] else 'muted'
                if k == 'raise' and b == x + 1 and b <= now[c]:
                    look, values[high - b][c] = 'good', '+1'
                if k == 'lower' and b == high and x == high:
                    look, values[high - b][c] = 'bad', '−1'
                if low is not None and low < b <= x:
                    look = 'good' if c < i else 'active' if c == i else 'gold'
                    values[high - b][c] = str(b - low)
                looks[high - b, c] = look
        rows = []
        if low is not None:
            rows = [(str(x), str(x - low) if c <= i else '?', 'active' if c == i else 'good' if c < i else 'plain') for c, x in enumerate(nums)]
        cap, sub, hold = words(e, nums, notes or {})
        sc.frame(DPTableView(values, row_labels=[f'{b} ←' if b == low else f'{b}  ' for b in range(high, 0, -1)], col_labels=[str(x) for x in now],
                             styles=looks, max_cell=46, gap=6), cap, sub, hold, legend=legend,
                 side=MapView(rows, 'Above the smallest', headers=('number', 'moves')), counters={'moves': e['moves']} if 'moves' in e else None)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert play(nums) == up_to_largest(nums) == from_first(nums) == want
    assert play(HARD_UP) == 6 and up_to_largest(HARD_UP) == 3
    assert play(HARD_ORDER) == 10 and from_first(HARD_ORDER) == -2
    return [
        (build(HARD_UP, 'Hard example: nums = [2, 5, 5]. Only the 2 is too low. Answer: 6.', NOTES_UP),
         "Raise every number to the largest one, and count the steps. For 1, 2, 3 that gives 3, and it's right by chance. Here, only the 2 is missing 3, so "
         "you'd say 3. But a move can't raise the 2 alone. One of the fives always goes up, too. The answer is 6."),
        (build(HARD_ORDER, 'Hard example: nums = [4, 6, 1, 3]. The smallest number is in the middle. Answer: 10.', NOTES_ORDER),
         "Measure the distances from the first number, because the examples are sorted. Here, the 1 is in the middle of the list. You'd get −2 moves, and there's "
         "no such thing. The answer is 10."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'nums = [2, 1, 4]. In one move, all but one go up by 1.', twin=True)
    finish(sc, 453, "Watch the second and the third picture. Raising two columns and lowering the other one give the same steps. After that, we only count blocks.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
