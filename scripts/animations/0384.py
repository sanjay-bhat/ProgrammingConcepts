#!/usr/bin/env python3
"""#384 Shuffle an Array: draw each position from the numbers that are left (Fisher-Yates).

The trace comes from running the notebook's Python class with a recorder added; the algorithm
lines are unchanged. The rolls are seeded or given, so every run gives the same animation.
"""
import itertools
import os
import random as dice
import sys
from collections import Counter
from math import factorial
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# LeetCode's example. With this seed, the two results are the ones in the statement.
MAIN = [1, 2, 3]
MAIN_SEED, MAIN_CALLS, MAIN_WANT = 105, ['shuffle', 'reset', 'shuffle'], [[3, 1, 2], [1, 2, 3], [1, 3, 2]]

# Hard examples (interactive page only).
HARD_ALL = [1, 2, 3]                                            # 1) roll from the whole array: 27 results for 6 orders
HARD_STAY = [4, 7, 1, 9]                                        # 2) a roll that can't be the position itself
STAY_ROLLS = [0, 3, 2, 3]
NOTES_STAY = {
    ('swap', 0): "The 4 stays where it is. That has to be possible, and it's as likely as any other place.",
    ('swap', 2): "The 1 stays, too. A version that must always swap with another position can't do that.",
}


def swapped(a, rolls):
    out = list(a)
    for i, j in enumerate(rolls):
        out[i], out[j] = out[j], out[i]
    return tuple(out)


def results(a, choices):
    """How often each order comes up if every combination of rolls is tried once. choices(i, n) = allowed rolls."""
    n = len(a)
    return Counter(swapped(a, rolls) for rolls in itertools.product(*(choices(i, n) for i in range(n))))


def from_here(i, n):
    return range(i, n)


def from_all(i, n):
    """First attempt 1: any position."""
    return range(n)


def never_itself(i, n):
    """First attempt 2: a later position, never i itself. The last one has nobody to swap with."""
    return range(i + 1, n) if i < n - 1 else [i]


def trace(a, calls, rolls=None):
    """rolls: the rolls to use, one after the other. Without them, they come from the seeded generator."""
    events = []
    st = {'call': 0}
    given = iter(rolls) if rolls else None

    def rec(kind, **kw):
        events.append(dict(kind=kind, **st, **kw))

    class Rolls:
        """Stands in for the random module."""
        def randrange(self, lo, hi):
            j = next(given) if given else dice.randrange(lo, hi)
            assert lo <= j < hi
            return j
    random = Rolls()

    # ---- the notebook's class, with rec() calls added ----
    class Solution:

        def __init__(self, nums: list[int]):
            self.original = nums[:]

        def reset(self) -> list[int]:
            try:
                return self.original[:]
            finally:                                            # display only
                rec('reset', order=self.original[:], i=-1, j=None)

        def shuffle(self) -> list[int]:
            order = self.original[:]
            rec('copy', order=order[:], i=-1, j=None)
            for i in range(len(order)):
                j = random.randrange(i, len(order))
                rec('roll', order=order[:], i=i, j=j)
                order[i], order[j] = order[j], order[i]
                rec('swap', order=order[:], i=i, j=j)
            rec('end', order=order[:], i=len(order), j=None)
            return order

    obj, out = Solution(a), []
    for name in calls:
        st['call'] += 1
        out.append(getattr(obj, name)())
    return events, out


def nice(order):
    return ' '.join(map(str, order))


def words(e, n, seen, notes):
    k, o, i, j = e['kind'], e['order'], e['i'], e['j']
    new = k not in seen
    seen.add(k)
    if k == 'copy':
        if new:
            return "shuffle(): we make a copy of the original, and all of it is in the bag.", "The front will be finished step by step. The rest is the bag.", KEY
        return "shuffle() again: a new copy of the original, and a full bag.", "", STEP
    if k == 'reset':
        return f"reset(): we return a copy of the original, {nice(o)}.", "The shuffle worked on its own copy, so the original never changed.", KEY
    if k == 'end':
        return f"Every position is finished. We return {nice(o)}.", "", KEY
    if k == 'roll':
        if i == n - 1:
            return f"Position {i}: only the {o[i]} is left in the bag, so there's just one choice.", "", STEP
        return f"Position {i}: draw one of the {n - i} numbers in the bag. We roll {j}, so it's the {o[j]}.", "Position " + f"{i} itself counts, too." if new else "", KEY if new else STEP
    note = notes.get((k, i), '')
    if i == j:
        cap = f"The {o[i]} is there already, so it stays. Position {i} is finished."
    else:
        cap = f"Swap: the {o[i]} goes to position {i}, and the {o[j]} takes its place in the bag."
        note = note or (f"Position {i} is finished. Nothing had to move up." if new else '')
    return cap, note, KEY if note else STEP


def build(a, calls, subtitle, rolls=None, notes=None, brief=False, rival=None, tally=False):
    """brief: only the swaps. rival: (counts, caption, sub, title) for a last frame. tally: count the results on the side."""
    n = len(a)
    sc = Scene('#384 Shuffle an Array: draw from what is left', subtitle, side_width=270, height=650 if n > 3 else 590)
    legend = [(style('good')[1], 'finished'), (style('window')[1], 'the bag'), (ACTIVE, 'drawn')]
    events, out = trace(a, calls, rolls)
    seen, came = set(), Counter()
    every = list(itertools.permutations(a))

    def panel(e):
        if tally:
            return MapView([(nice(p), came[p] or '', *(['good'] if came[p] else [])) for p in every], 'How often it came up', headers=('order', 'times'))
        k, i, o = e['kind'], e['i'], e['order']
        fixed = 0 if k in ('copy', 'roll') and i <= 0 else i if k == 'roll' else i + 1
        if k == 'reset':
            return MapView([('original', nice(a), 'good')], 'We keep', headers=('', ''))
        if n == 3:
            live = [p for p in every if list(p[:fixed]) == o[:fixed]] if k != 'end' else [tuple(o)]
            return MapView([(nice(p), 'possible' if p in live else '-', 'good' if p in live else 'muted') for p in every], f'Orders left: {len(live)}', headers=('order', ''))
        fixed = min(fixed, n)
        rows = [('in the bag', n - fixed), ('orders left', factorial(n - fixed), 'good')]
        return MapView(rows, 'Right now', headers=('', ''))

    for e in events:
        k, i, j, o = e['kind'], e['i'], e['j'], e['order']
        if k == 'end':
            came[tuple(o)] += 1
        cap, sub, hold = words(e, n, seen, notes or {})
        if brief and k == 'copy':
            continue
        if brief and k == 'roll':
            continue
        if brief and k == 'swap':
            if i == n - 1:
                continue
            cap = f"Run {e['call']}: position {i}, roll {j}. " + (f"The {o[i]} stays." if i == j else f"The {o[i]} goes to position {i}.")
            sub, hold = '', 1.0
        if brief and k == 'end':
            cap = f"Run {e['call']} gives {nice(o)}."
            sub, hold = ("One choice of three, then one of two: there are six runs, and we try them all." if e['call'] == 1 else ''), KEY if e['call'] in (1, 6) else STEP
        look = {p: 'good' if p < i or (p == i and k == 'swap') or k in ('end', 'reset') else 'window' for p in range(n)}
        ptr = {}
        if k == 'roll':
            look[j] = 'active'
            ptr = {'i': i, 'j': j}
        elif k == 'swap':
            ptr = {'i': i, 'j': j}
        last = e is events[-1] and not rival
        sc.frame([ArrayView(list(a), styles={p: 'plain' for p in range(n)}, cell=54, title='original'),
                  ArrayView(o, styles=look, pointers=ptr, cell=54, title='shuffled')], cap, sub, END if last else hold, side=panel(e), legend=legend)
    if rival:
        right = results(a, from_here)
        counts, cap, sub, title, show = rival
        text = [f"{'order':<{2 * n - 1}}   right   wrong"] + [f"{nice(p):<{max(5, 2 * n - 1)}}   {right[p]:>5}   {counts[p]:>5}" for p in show]
        sc.frame([ArrayView(list(a), styles={p: 'plain' for p in range(n)}, cell=54, title='original'), TextView(text, title=title, size=17)], cap, sub, END,
                 side=MapView([('right', f'{sum(right.values())} runs', 'good'), ('', f'{len(right)} orders', 'good'), ('wrong', f'{sum(counts.values())} runs'), ('', f'{len(counts)} orders')], 'All rolls, once each', headers=('', '')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for n in range(1, 7):
        fair = results(range(n), from_here)
        assert len(fair) == factorial(n) and set(fair.values()) == {1}
    uneven, moved = results(HARD_ALL, from_all), results(HARD_STAY, never_itself)
    assert sum(uneven.values()) == 27 and sorted(uneven.values()) == [4, 4, 4, 5, 5, 5]
    want = swapped(HARD_STAY, STAY_ROLLS)
    assert want == (4, 9, 1, 7) and results(HARD_STAY, from_here)[want] == 1
    assert len(moved) == 6 and all(x != y for p in moved for x, y in zip(p, HARD_STAY))
    every = [r for rolls in itertools.product(range(3), range(1, 3), [2]) for r in rolls]
    show = sorted(moved) + [want, tuple(HARD_STAY)]
    return [
        (build(HARD_ALL, ['shuffle'] * 6, 'Hard example: all possible rolls for 1, 2, 3. Is every order equally likely?', every, brief=True, tally=True,
               rival=(uneven, "Six runs, six orders, each one once. That's fair.",
                      "If j comes from the whole array, there are 27 runs. Some orders come up 4 times and some 5 times.", 'How often each order comes up', sorted(uneven))),
         "Rolling from the whole array each time looks like even better mixing. But that makes 27 runs for 6 orders, and 27 can't be divided by 6. "
         "So here, we try every possible roll once and count."),
        (build(HARD_STAY, ['shuffle'], 'Hard example: 4, 7, 1, 9 with the rolls 0, 3, 2, 3. Two numbers stay in place.', STAY_ROLLS, NOTES_STAY,
               rival=(moved, "All 24 orders come up once each. This one and the original are at the bottom.",
                      "If the roll can never be the position itself, only 6 orders are left, and every number has to move.", 'How often each order comes up', show)),
         "It's tempting to always swap with another position, so that something happens. Then only 6 of the 24 orders are possible, and this result never comes up."),
    ]


def main():
    args = cli()
    dice.seed(MAIN_SEED)
    assert trace(MAIN, MAIN_CALLS)[1] == MAIN_WANT
    dice.seed(MAIN_SEED)
    sc = build(MAIN, MAIN_CALLS, 'The array 1, 2, 3: shuffle, reset, shuffle')
    finish(sc, 384, "Watch the orders on the right: each draw leaves an equal share of them, 6, then 2, then 1.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
