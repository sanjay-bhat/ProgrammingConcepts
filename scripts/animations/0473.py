#!/usr/bin/env python3
"""#473 Matchsticks to Square: lay one side at a time, and remember what failed.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. A stick that leads nowhere at once gets one step instead of two.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = [5, 8, 4, 6, 5, 4]                              # both LeetCode examples end before the memory is needed
SAMPLES = [([1, 1, 2, 2, 2], True), ([3, 3, 3, 3, 4], False)]
# Notes are keyed by (kind of step, sticks used in the order they were laid), or by the kind, and hold the frame.
NOTES_MAIN = {
    ('dead', (8, 6)): "It would need a 2. So with the 8 and the 6 used, the square can't be finished.",
    ('place', (8, 4, 4)): "Two sides are done. But the 6 and the two 5s are left.",
    ('seen', (8, 4, 4)): "It's the other 4 first this time, but the same sticks are used. So the rest would go the same way.",
    'no': "The 6 has no partner, and we only had to find that out once for each set of sticks.",
}

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# 1) Always lay the longest stick that fits, and never take one back.
HARD_LONGEST = [2, 3, 8, 2, 4, 8, 3, 2]
NOTES_LONGEST = {
    ('place', (8, 8, 4)): "A 3 is the longest stick that fits now. Is it the right one?",
    ('dead', (8, 8, 4, 3)): "It would need a 1, and there isn't one. If you never took a stick back, you'd stop here.",
    ('place', (8, 8, 4, 2, 2)): "The 4 needs both of the shorter sticks. Now the two 3s and a 2 are left, and that's 8.",
    'yes': "If you always lay the longest stick that fits, and leave it there, you'd return false.",
}
# 2) Count how many different sides could be made.
HARD_SHARED = [4, 4, 4, 4, 3, 1]
NOTES_SHARED = {
    ('place', (4, 1)): "Any of the four 4s would make a side of 5 with this 1. But there's only one 1.",
    'no': "If you count the sides that are possible one by one, you find four. But they all need the same 1, and you'd return true.",
}


def by_every_side(sticks):
    """The slow, certain answer: try every side for every stick."""
    side, sides = sum(sticks) / 4, [0] * 4

    def put(i):
        if i == len(sticks):
            return all(s == side for s in sides)
        for k in range(4):
            sides[k] += sticks[i]
            if sides[k] <= side and put(i + 1):
                return True
            sides[k] -= sticks[i]
        return False
    return put(0)


def longest_that_fits(sticks):
    """First attempt 1: fill each side with the longest sticks that fit, without going back."""
    if sum(sticks) % 4:
        return False
    side, left = sum(sticks) // 4, sorted(sticks, reverse=True)
    for _ in range(4):
        length, rest = 0, []
        for stick in left:
            if length + stick <= side:
                length += stick
            else:
                rest.append(stick)
        if length != side:
            return False
        left = rest
    return True


def count_sides(sticks):
    """First attempt 2: are there at least four groups with the right length?"""
    if sum(sticks) % 4:
        return False
    n, side = len(sticks), sum(sticks) // 4
    return sum(sum(sticks[i] for i in range(n) if m >> i & 1) == side for m in range(1 << n)) >= 4


def trace(matchsticks):
    events, path, order, st = [], [], [], dict(calls=0, tried={})

    def rec(kind, **kw):
        events.append(dict(kind=kind, path=list(path), order=list(order), calls=st['calls'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def makesquare(self, matchsticks: list[int]) -> bool:
            total = sum(matchsticks)
            if total % 4 != 0:
                return False
            side = total // 4
            sticks = sorted(matchsticks, reverse=True)
            rec('start', side=side, sticks=sticks, total=total)
            if sticks[0] > side:
                return False
            everything = (1 << len(sticks)) - 1
            dead = set()

            def finish(used, length):
                st['calls'] += 1                                             # display only
                if used == everything:
                    try:                                                     # so this step is tied to the return line
                        return True
                    finally:
                        rec('yes', side=side, sticks=sticks)
                if used in dead:
                    try:                                                     # so this step is tied to the return line
                        return False
                    finally:
                        rec('seen', side=side, sticks=sticks, used=used)
                if path:                                                     # display only
                    rec('place', side=side, sticks=sticks)
                here, tried = st['calls'], []                                # display only
                for i, stick in enumerate(sticks):
                    if used >> i & 1 or length + stick > side:
                        continue
                    path.append(i)                                           # display only
                    tried.append(stick)                                      # display only
                    if finish(used | 1 << i, (length + stick) % side):
                        return True
                    path.pop()                                               # display only
                dead.add(used)
                order.append(used)                                           # display only
                rec('dead' if path else 'no', side=side, sticks=sticks, used=used, leaf=not tried)
                return False

            return finish(0, 0)

    got = Solution().makesquare(list(matchsticks))
    assert got is by_every_side(matchsticks) is (events[-1]['kind'] == 'yes')
    # a stick that leads nowhere at once: one step, not two
    return [e for k, e in enumerate(events) if not (e['kind'] == 'place' and events[k + 1]['kind'] == 'dead' and events[k + 1]['leaf'])]


def say(items):
    items = [str(x) for x in items]
    return items[0] if len(items) == 1 else ', '.join(items[:-1]) + ' and ' + items[-1]


def lay(e):
    """The sides as they lie on the table: lists of stick numbers."""
    sides, length = [[]], 0
    for i in e['path']:
        sides[-1].append(i)
        length += e['sticks'][i]
        if length == e['side']:
            sides.append([])
            length = 0
    return [s for s in sides if s]


def words(e, note):
    kind, side = e['kind'], e['side']
    if kind == 'start':
        return f"All the sticks together are {e['total']} long. So each side has to be {side}.", note or "The sticks are sorted. We lay one side at a time, the longest sticks first.", KEY
    if kind == 'yes':
        return "Every stick is used, and all four sides are the same. So the answer is true.", note, END
    if kind == 'no':
        return "Now every stick has been tried as the first one, and nothing worked. So the answer is false.", note, END
    sticks = [e['sticks'][i] for i in e['path']]
    sides = lay(e)
    last, length = sticks[-1], sum(e['sticks'][i] for i in sides[-1])
    article = 'another' if last in e['sticks'][:e['path'][-1]] else 'an' if last == 8 else 'a'
    on = f"Lay {article} {last} on side {len(sides)}."
    full = f"That's {side}, so this side is done." if length == side else f"It's {length} long now."
    hold = KEY if note else STEP + .3
    if kind == 'place':
        return f"{on} {full}", note, hold
    if kind == 'seen':
        return f"{on} But {say(sticks)} are on the list: this set has failed before. So take the {last} back.", note, hold
    if e['leaf']:
        return f"{on} {full} No other stick fits. So note this set as failed, and take the {last} back.", note, hold
    return f"Nothing worked after this {last}. So note {say(sticks)} as failed, and take the {last} back.", note, KEY if note else QUICK + .6


def build(matchsticks, subtitle, notes=None):
    sc = Scene('#473 Matchsticks to Square: side by side', subtitle, height=700)
    notes, told = notes or {}, set()
    legend = [(style('good')[1], 'full side'), (ACTIVE, 'open side'), (style('bad')[1], 'failed set')]
    for e in trace(matchsticks):
        kind, sticks = e['kind'], e['sticks'] if 'sticks' in e else []
        key = (kind, tuple(sticks[i] for i in e['path'])) if kind in ('place', 'dead', 'seen') else kind
        note = notes.get(key, '') if key not in told else ''
        told.add(key)
        sides = lay(e)
        looks, rows = {}, []
        for s in sides:
            full = sum(sticks[i] for i in s) == e['side']
            looks.update({i: 'good' if full else 'active' for i in s})
        if kind in ('dead', 'seen'):
            looks[e['path'][-1]] = 'bad'
        views = [TextView([], 'The sticks'), ArrayView(sticks, looks, indices=False, cell=50)]
        views.append(TextView([], f"The square, {e['side']} on each side"))
        for k in range(4):
            s = sides[k] if k < len(sides) else []
            views.append(ArrayView([sticks[i] for i in s] or ['·'], {j: looks[i] for j, i in enumerate(s)} or {0: 'muted'}, title=f'side {k + 1}', indices=False, cell=44))
        names = lambda used: ' '.join(str(x) for i, x in enumerate(sticks) if used >> i & 1) or 'none'
        listed = [(names(u), 'failed', 'bad' if kind in ('dead', 'seen', 'no') and u == e['used'] else None) for u in e['order']]
        hit = next((k for k, r in enumerate(listed) if r[2]), None)
        if len(listed) > 8:                                          # the newest ones, and the one we just found again
            listed = listed[-8:] if hit is None or hit >= len(listed) - 8 else [listed[hit]] + listed[-7:]
        cap, sub, hold = words(e, note)
        sc.frame(views, cap, sub, hold, legend=legend, side=MapView(listed, 'Sets that failed', ('sticks used', ''), empty='(none yet)'),
                 counters={'calls': e['calls'], 'failed sets': len(e['order'])})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for sticks, want in SAMPLES:                                 # both first attempts pass LeetCode's examples
        assert longest_that_fits(sticks) is count_sides(sticks) is want
    assert not longest_that_fits(HARD_LONGEST) and by_every_side(HARD_LONGEST)
    assert count_sides(HARD_SHARED) and not by_every_side(HARD_SHARED)
    return [
        (build(HARD_LONGEST, 'Hard example: the longest stick that fits is wrong. matchsticks = [2,3,8,2,4,8,3,2]. Answer: true.', NOTES_LONGEST),
         "Always lay the longest stick that still fits, and leave it there. That passes both of LeetCode's examples. Here, you'd lay a 4 and a 3, and need a 1 "
         "that doesn't exist. You'd return false."),
        (build(HARD_SHARED, 'Hard example: all the sides need the same stick. matchsticks = [4,4,4,4,3,1]. Answer: false.', NOTES_SHARED),
         "Count the groups of sticks that have the right length, and say yes if there are at least four. That passes both of LeetCode's examples. Here, there are "
         "four, but each one needs the only 1. You'd return true."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'matchsticks = [5,8,4,6,5,4]', NOTES_MAIN)
    finish(sc, 473, "Watch the list on the right: when the same sticks are used again in another order, we turn back at once.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
