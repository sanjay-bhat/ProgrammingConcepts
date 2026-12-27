#!/usr/bin/env python3
"""#457 Circular Array Loop: a slow and a fast walker from each start; a path that gets stuck is erased.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The number in a circle is the index. An arrow shows the jump.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, -1, 5, 1, 4]                                 # LeetCode example 3
SAMPLES = [([2, -1, 1, 2, 2], True), ([-1, -2, -3, -4, -5, 6], False), (MAIN, True)]

# Notes are keyed by (kind, start) or by the kind, and hold the frame.
NOTES_MAIN = {
    'start': "From each index, there's exactly one way to go. We have to find a loop that never changes direction.",
    ('stuck', 0): "0 and 1 do jump to each other, but in different directions. That's not a loop here.",
    ('stuck', 2): "A loop needs at least two indices, so jumping onto itself doesn't count.",
    'found': "fast makes two jumps for every one of slow, so inside a loop it always catches up.",
}
# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# 1) Look for any circle with more than one index, and forget the direction. (Here: 2 and 4.)
HARD_WAY = [2, -14, 2, -1, -2, 3, 1]
NOTES_WAY = {
    'start': "Indices 2 and 4 jump to each other. Look at the color of their arrows.",
    ('stuck', 0): "If you forget the direction, you jump between 4 and 2 forever, and you return true. That's wrong.",
    ('stuck', 1): "14 is exactly two laps of 7. So this jump lands where it started.",
    'done': "Only 2 and 4 go round in a circle, and they go in different directions.",
}
# 2) Erase the whole path, together with the index where the direction changed.
HARD_ERASE = [1, -2, 1, -2, 1, -2]
NOTES_ERASE = {
    'start': "The even indices go forward. The odd ones go backward.",
    ('stuck', 0): "Index 1 stopped the walk, but it isn't part of it. It goes the other way, so it has to stay.",
    ('erase', 0): "Only index 0 becomes a zero. If you erase index 1 as well, you break the only loop there is.",
    'found': "The loop runs backward through the odd indices, right where the first walk got stuck.",
}


def any_circle(nums):
    """First attempt: a circle with more than one index, whatever the directions."""
    n = len(nums)
    for s in range(n):
        i, seen = s, []
        while i not in seen:
            seen.append(i)
            i = (i + nums[i]) % n
        if len(seen) - seen.index(i) > 1:
            return True
    return False


def erase_too_much(nums):
    """First attempt: the right walk, but the index where it stops is erased, too."""
    nums, n = nums[:], len(nums)
    for s in range(n):
        if nums[s] == 0:
            continue
        forward, i, path = nums[s] > 0, s, []
        while nums[i] and (nums[i] > 0) == forward and i not in path:
            path.append(i)
            i = (i + nums[i]) % n
        if i in path and i != path[-1]:
            return True
        for j in path + [i]:
            nums[j] = 0
    return False


def loops(nums):
    """The loops, straight from the statement."""
    n, found = len(nums), set()
    for s in range(n):
        seq, i = [s], (s + nums[s]) % n
        while i != s and len(seq) <= n:
            seq.append(i)
            i = (i + nums[i]) % n
        if i == s and len(seq) > 1 and len({nums[j] > 0 for j in seq}) == 1:
            found.add(frozenset(seq))
    return found


def trace(numbers):
    events, st = [], dict(start=None, slow=None, fast=None, path=[])
    nums = numbers[:]

    def rec(kind, **kw):
        events.append(dict(dict(kind=kind, nums=nums[:]) | st | {'path': st['path'][:]}, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def circularArrayLoop(self, nums: list[int]) -> bool:
            n = len(nums)

            def jump(i: int, forward: bool) -> int:
                if i == -1 or nums[i] == 0 or (nums[i] > 0) != forward:
                    return -1
                after = (i + nums[i]) % n
                return -1 if after == i else after

            rec('start')
            for start in range(n):
                st.update(start=start, slow=None, fast=None, path=[])
                if nums[start] == 0:
                    rec('skip')
                    continue
                forward = nums[start] > 0
                rec('begin', forward=forward)
                slow = fast = start
                while fast != -1:
                    was = fast                                                  # display only
                    slow = jump(slow, forward)
                    fast = jump(jump(fast, forward), forward)
                    one = jump(was, forward)                                    # display only
                    st.update(slow=slow, fast=fast)
                    if fast != -1:
                        rec('move', via=one)
                    if fast != -1 and slow == fast:
                        rec('found')
                        return True
                end = was if one == -1 else one                                 # display only
                st.update(slow=None, fast=None)
                rec('stuck', end=end, forward=forward)
                here = start
                after = jump(here, forward)
                while after != -1:
                    nums[here] = 0
                    st['path'].append(here)
                    here = after
                    after = jump(here, forward)
                if st['path']:                                                  # display only
                    rec('erase')
            st.update(start=None)
            rec('done')
            return False

    assert Solution().circularArrayLoop(nums) == bool(loops(numbers))
    return events


def way(x):
    return 'forward' if x > 0 else 'backward'


def words(e, notes, numbers):
    k, s = e['kind'], e['start']
    note = notes.get((k, s), notes.get(k, ''))
    if k == 'start':
        return "Blue arrows jump forward, gold ones jump backward.", note, KEY
    if k == 'done':
        return "Every start has failed, so there's no loop. The answer is false.", note, END
    if k == 'skip':
        return f"Index {s} is erased. An earlier walk came through here and got stuck.", note, 1.0
    x = e['nums'][s]
    if k == 'begin':
        return f"Start at {s}. The number is {x}, so this walk only goes {way(x)}.", note, KEY if note else STEP
    if k == 'move':
        return f"slow makes one jump, to {e['slow']}. fast makes two, over {e['via']} to {e['fast']}.", note, KEY if note else STEP + .4
    if k == 'found':
        return f"Both walkers are on {e['slow']}. They're going round in a loop, so the answer is true.", note, END
    if k == 'erase':
        p = e['path']
        what = f"Index {p[0]} leads" if len(p) == 1 else f"Indices {', '.join(map(str, p[:-1]))} and {p[-1]} lead"
        return f"{what} nowhere. Write 0 there, so no walk tries it again.", note, KEY if note else STEP
    end = e['end']
    y = e['nums'][end]
    if y == 0:
        why = f"The walk runs into {end}, and that's erased already. It's a dead end."
    elif (y > 0) != e['forward']:
        why = f"The walk gets to {end}, and that one goes {way(y)}. So this walk is over."
    elif end == s:
        why = f"Index {end} jumps {abs(y)} {way(y)} and lands on itself. So this walk is over."
    else:
        why = f"The walk gets to {end}, and that one jumps onto itself. So it's over."
    return why, note, KEY if note else STEP + .4


def build(numbers, subtitle, notes):
    n = len(numbers)
    sc = Scene('#457 Circular Array Loop: two walkers', subtitle, height=700, side_width=230)
    at = {str(i): (.5 + .30 * math.sin(2 * math.pi * i / n), .47 - .47 * math.cos(2 * math.pi * i / n)) for i in range(n)}
    legend = [(CURSOR, 'start'), (style('window')[1], 'forward / slow'), (style('gold')[1], 'backward'), (ACTIVE, 'fast'), (style('good')[1], 'loop')]
    loop = next(iter(loops(numbers)), ())
    for e in trace(numbers):
        k, nums, s = e['kind'], e['nums'], e['start']
        cap, sub, hold = words(e, notes, numbers)
        jumps = {i: (i + numbers[i]) % n for i in range(n)}
        edges = [(str(i), str(j)) for i, j in jumps.items() if i != j and nums[i]]
        looks = {(str(i), str(jumps[i])): 'window' if nums[i] > 0 else 'gold' for i in range(n) if nums[i]}
        styles = {str(i): 'muted' if nums[i] == 0 else 'plain' for i in range(n)}
        cells = {i: 'muted' if nums[i] == 0 else 'window' if nums[i] > 0 else 'gold' for i in range(n)}
        labels = {str(i): 'onto itself' for i in range(n) if jumps[i] == i and nums[i]}
        rings = []
        if k == 'found':
            for i in loop:
                styles[str(i)] = 'good'
                looks[str(i), str(jumps[i])] = 'good'
        if s is not None:
            rings = [(str(s), CURSOR)]
        if k in ('move', 'found'):
            slow, fast = str(e['slow']), str(e['fast'])
            if k == 'move':
                styles[slow] = 'window'
                styles[fast] = 'active'
            labels[slow] = 'slow'
            labels[fast] = 'slow and fast' if slow == fast else 'fast'
        if k == 'stuck':
            styles[str(e['end'])] = 'bad'
        rows = [('start', '-' if s is None else s), ('direction', way(nums[s]) if s is not None and nums[s] and k != 'erase' else '-'),
                ('slow', '-' if e['slow'] is None else e['slow'], 'window'), ('fast', '-' if e['fast'] is None else e['fast'], 'active')]
        sc.frame([ArrayView(nums, styles=cells, title='nums', cell=46),
                  GraphView(at, edges, directed=True, styles=styles, edge_styles=looks, labels=labels, rings=rings, height=300, split=True)],
                 cap, sub, hold, side=MapView(rows, 'This walk', ('', 'index')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for a, want in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert any_circle(a) == erase_too_much(a) == want == bool(loops(a))
    assert any_circle(HARD_WAY) and not loops(HARD_WAY)
    assert not erase_too_much(HARD_ERASE) and loops(HARD_ERASE) == {frozenset((1, 3, 5))}
    return [
        (build(HARD_WAY, f'Hard example: circles that don\'t count. nums = {HARD_WAY}. Answer: false.'.replace(', ', ','), NOTES_WAY),
         "Say you only look for a circle with more than one index, and forget that all jumps must go the same way. That passes all three of LeetCode's examples. "
         "Here, you'd return true, and the right answer is false."),
        (build(HARD_ERASE, 'Hard example: the index that must stay. nums = [1,-2,1,-2,1,-2]. Answer: true.', NOTES_ERASE),
         "When a walk gets stuck, its path is erased. If you also erase the index where the direction changed, all three of LeetCode's examples still pass. "
         "Here, that index is part of the only loop, and you'd return false."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'nums = [1,-1,5,1,4]. The number in a circle is the index.', NOTES_MAIN)
    finish(sc, 457, "Watch the first two walks: 0 and 1 jump to each other, but one goes forward and the other backward. The real loop is between 3 and 4.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
