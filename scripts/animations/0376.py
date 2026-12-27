#!/usr/bin/env python3
"""#376 Wiggle Subsequence: two counters, one for zigzags that end with a step up, one for a step down.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The zigzags under the picture are
built beside the counters by the same steps, and their lengths are checked
against the counters at every step.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 17, 5, 10, 13, 15, 10, 5, 16, 8]               # LeetCode example 2: 7

# Notes are keyed by position or by a kind of step; they replace the second line and hold the frame.
MAIN_NOTES = {
    'start': "One number is a zigzag of 1. It has no last step yet, so it can go on in either direction.",
    1: "A step up has to follow a step down, so it builds on the other counter.",
    4: "up is 4 again, not 5. Down hasn't moved, so the whole climb counts as one step.",
    5: "The same once more. The 15 simply takes the place of the 13, and that's the top we want.",
    7: "The descent works the same way: 5 takes the place of 10.",
    'done': "One walk along the list and two counters.",
}
# Hard examples (interactive page only), each breaking first attempts that pass all three LeetCode examples.
# 1) Flat parts. Looking for a step up directly beside a step down misses the turn at 5, 5 and answers 4.
#    Letting a flat step count as a turn answers 8.
HARD1 = [3, 5, 5, 2, 4, 4, 6, 1]
NOTES1 = {
    'start': "This one has two flat parts: a flat top at 5, 5, and a flat bit in the middle of a climb at 4, 4.",
    2: "No step at all. The counters wait, and the climb from 3 to 5 isn't forgotten.",
    3: "A turn, although the last step before it was flat. Code that only compares two neighbouring steps misses it.",
    5: "Flat again, but this time the path goes on climbing afterwards.",
    6: "Still the same climb, so up gets the same value. A flat part isn't always a turn.",
    'done': "Comparing neighbouring steps answers 4. Letting every flat step count as a turn answers 8.",
}
# 2) Keeping the first number that fits and never swapping it answers 4.
HARD2 = [2, 4, 9, 6, 8, 5, 1, 3]
NOTES2 = {
    'start': "Say you keep 2 and 4, because that's a step up, and stick with them. Watch what happens at the 9.",
    2: "The 9 takes the place of the 4. Without that swap, neither the 6 nor the 5 would be lower than what you kept.",
    3: "Only the swap makes this step down possible, because 6 is lower than 9 but higher than 4.",
    6: "And here the 1 takes the place of the 5.",
    'done': "Never swapping a number you kept answers 4.",
}


def neighbouring_steps(nums):
    """First attempt 1: count the places where one step goes up and the next one down, or the other way round."""
    d = [b - a for a, b in zip(nums, nums[1:])]
    return 2 + sum(x * y < 0 for x, y in zip(d, d[1:]))


def flat_is_a_turn(nums):
    """First attempt 2: the same, with <= so that flat parts aren't missed."""
    d = [b - a for a, b in zip(nums, nums[1:])]
    return 2 + sum(x * y <= 0 for x, y in zip(d, d[1:]))


def never_swaps(nums):
    """First attempt 3: keep every number that continues the zigzag, and never replace one."""
    kept = [nums[0]]
    for x in nums[1:]:
        if x != kept[-1] and (len(kept) == 1 or (x > kept[-1]) != (kept[-1] > kept[-2])):
            kept.append(x)
    return len(kept)


def trace(nums):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def wiggleMaxLength(self, nums: list[int]) -> int:
            up = down = 1
            U, D = [0], [0]                                            # display only: positions of one such zigzag
            rec('start', i=0, up=up, down=down, U=U, D=D)
            for i in range(1, len(nums)):
                was = (up, down)                                       # display only
                if nums[i] > nums[i - 1]:
                    up = down + 1
                    U = D + [i]                                        # display only
                    rec('up', i=i, up=up, down=down, U=U, D=D, was=was[0])
                elif nums[i] < nums[i - 1]:
                    down = up + 1
                    D = U + [i]                                        # display only
                    rec('down', i=i, up=up, down=down, U=U, D=D, was=was[1])
                else:                                                  # display only
                    rec('flat', i=i, up=up, down=down, U=U, D=D)
                for z, size in ((U, up), (D, down)):                   # the zigzags shown are real ones
                    v = [nums[p] for p in z]
                    assert len(z) == size and all(a != b for a, b in zip(v, v[1:]))
                    assert all((a < b) != (b < c) for a, b, c in zip(v, v[1:], v[2:]))
            try:
                return max(up, down)
            finally:                                                   # recorder only
                rec('done', i=None, up=up, down=down, U=U, D=D)

    events.append(Solution().wiggleMaxLength(nums))
    return events


def words(e, nums, notes):
    k, i, up, down = e['kind'], e['i'], e['up'], e['down']
    if k == 'start':
        return "Start with the first number. Both counters are 1.", notes['start'], KEY
    if k == 'done':
        return f"The larger counter is {max(up, down)}, and that's the answer.", notes['done'], END
    note = notes.get(i)
    a, b = nums[i - 1], nums[i]
    if k == 'flat':
        cap = f"{a} and {b} are equal. That's no step, so neither counter moves."
    elif k == 'up':
        cap = f"From {a} up to {b}: up = down + 1 = {up}."
    else:
        cap = f"From {a} down to {b}: down = up + 1 = {down}."
    return cap, note or '', KEY if note else STEP


def build(nums, subtitle, notes):
    sc = Scene('#376 Wiggle Subsequence: a long climb is one step', subtitle, height=640)
    legend = [(ACTIVE, 'number we are at'), (style('good')[1], 'step up'), (style('window')[1], 'step down')]
    n, lo, hi = len(nums), min(nums), max(nums)
    pos = {str(p): (p / (n - 1), 1 - (v - lo) / (hi - lo)) for p, v in enumerate(nums)}
    names = {str(p): str(v) for p, v in enumerate(nums)}
    edges = [(str(p), str(p + 1)) for p in range(n - 1)]
    *events, _ = trace(nums)
    for e in events:
        k, i = e['kind'], e['i']
        at = n - 1 if i is None else i
        paint = {}
        for p in range(at):
            if nums[p + 1] != nums[p]:
                paint[(str(p), str(p + 1))] = 'good' if nums[p + 1] > nums[p] else 'window'
        grown = {'up': e['U'], 'down': e['D']}.get(k, [])
        if k == 'done':
            grown = e['U'] if e['up'] >= e['down'] else e['D']
        st = {str(p): 'muted' for p in range(at + 1, n)}
        st.update({str(p): 'good' for p in grown})
        if i is not None:
            st[str(i)] = 'active'
        graph = GraphView(pos, edges, styles=st, edge_styles=paint, text=names, height=215,
                          rings=[(str(i), ACTIVE)] if i is not None else ())

        def chips(z, title, on):
            return ChipsView([(str(nums[p]), 'active' if p == i and on else 'good' if on or (k == 'done' and z is grown) else None)
                              for p in z], title=title)
        cap, sub, hold = words(e, nums, notes)
        sc.frame([graph, chips(e['U'], f"up = {e['up']}, last step goes up", k == 'up'),
                  chips(e['D'], f"down = {e['down']}, last step goes down", k == 'down')],
                 cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    solve = lambda a: trace(a)[-1]
    for wrong in (neighbouring_steps, flat_is_a_turn, never_swaps):         # they all pass LeetCode's three examples
        assert wrong([1, 7, 4, 9, 2, 5]) == 6 and wrong(MAIN) == 7 and wrong([1, 2, 3, 4, 5, 6, 7, 8, 9]) == 2
    assert solve(MAIN) == 7
    assert solve(HARD1) == 5 and neighbouring_steps(HARD1) == 4 and flat_is_a_turn(HARD1) == 8
    assert solve(HARD2) == 6 and never_swaps(HARD2) == 4
    return [
        (build(HARD1, 'Hard example: [3, 5, 5, 2, 4, 4, 6, 1]. A flat top and a flat bit inside a climb. Answer 5.', NOTES1),
         "Two flat parts. One is the top of a hill and the other is in the middle of a climb. Comparing neighbouring steps "
         "answers 4, and counting every flat step as a turn answers 8. The answer is 5."),
        (build(HARD2, 'Hard example: [2, 4, 9, 6, 8, 5, 1, 3]. The number you kept first is not the best one. Answer 6.', NOTES2),
         "The climb goes on after the first step up. Keeping 2 and 4 for good leaves nothing lower for a long time, "
         "and that answers 4. Swapping the 4 for the 9 gives 6."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'Cross out numbers so that the rest goes up, down, up, down. How many can stay?', MAIN_NOTES)
    finish(sc, 376, "Watch the climb 5, 10, 13, 15: up is set to 4 three times, so the whole climb counts as one step.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
