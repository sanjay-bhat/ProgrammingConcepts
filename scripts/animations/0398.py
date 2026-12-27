#!/usr/bin/env python3
"""#398 Random Pick Index: sort out the positions first, then roll one of them.

The trace comes from running the notebook's Python class with a recorder added;
the algorithm lines are unchanged. The random draws are seeded, so every run
gives the same animation.
"""
import os
import random
import sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# LeetCode's example. With this seed, the draws are 4, 0 and 2, as in the statement.
MAIN = ([1, 2, 3, 3, 3], [3, 1, 3], 35)
MAIN_ANSWER = [4, 0, 2]

# Hard examples (interactive page only). Both first attempts give only allowed answers for LeetCode's example.
# Notes are keyed by (number of the pick, kind of step); they replace the second caption line and hold the frame.
DRAWS = 6000                                          # so many draws at the end, to compare the odds
# 1) Start at a random place, and take the next match.
HARD_NEXT = ([5, 1, 1, 1, 1, 5], [5, 5], 4)
NOTES_NEXT = {
    (1, 'spots'): "You might start at a random place and take the next 5 instead. But five of the six places lead to position 5, and only one to position 0.",
    (2, 'draw'): "The gap between the two doesn't matter, because only the 5s take part in the roll.",
    (2, 'count'): "Starting anywhere and taking the next 5 gives only correct positions, too. But it isn't fair.",
}
# 2) Toss a coin at each match.
HARD_COIN = ([2, 2, 8, 2, 2], [2, 2], 14)
NOTES_COIN = {
    (1, 'spots'): "You might walk through the list and toss a coin at each 2 instead: heads, and you take this one over. But the last 2 then wins half of the time.",
    (2, 'draw'): "Only one roll for all four, so none of them has an advantage.",
    (2, 'count'): "With the coin, the last one wins half of the time, the one before it a quarter, and the first two share the rest.",
}


class Reference:
    """The notebook's class."""
    def __init__(self, nums):
        self.nums = nums
        self.places = {}
        for i, x in enumerate(nums):
            if x not in self.places:
                self.places[x] = []
            self.places[x].append(i)

    def pick(self, target):
        spots = self.places[target]
        return random.choice(spots)


class NextMatch(Reference):
    """First attempt 1: start at a random place, and go right until there's a match."""
    def pick(self, target):
        at = random.randrange(len(self.nums))
        while self.nums[at] != target:
            at = (at + 1) % len(self.nums)
        return at


class CoinToss(Reference):
    """First attempt 2: walk through the list, and take each match over with a chance of 1 in 2."""
    def pick(self, target):
        found = None
        for i, x in enumerate(self.nums):
            if x == target and (found is None or random.random() < 0.5):
                found = i
        return found


def odds(cls, nums, target, seed=1):
    """How often each position comes up in DRAWS draws."""
    random.seed(seed)
    obj = cls(nums)
    got = Counter(obj.pick(target) for _ in range(DRAWS))
    return {i: got[i] for i, x in enumerate(nums) if x == target}


def trace(nums, picks, seed):
    events, out = [], []
    st = {'pick': 0}

    def rec(kind, obj, **kw):
        events.append(dict(kind=kind, places={x: p[:] for x, p in obj.places.items()}, out=out[:], **st, **kw))

    # ---- the notebook's class, with rec() calls added ----
    class Solution:

        def __init__(self, nums: list[int]):
            self.places = {}
            for i, x in enumerate(nums):
                new = x not in self.places                                           # display only
                if x not in self.places:
                    self.places[x] = []
                self.places[x].append(i)
                rec('add', self, i=i, x=x, new=new)

        def pick(self, target: int) -> int:
            spots = self.places[target]
            rec('spots', self, x=target)
            before = random.getstate()                                               # display only
            try:                                                                     # so the step can show the answer on its way out
                return random.choice(spots)
            finally:
                random.setstate(before)                                              # the same roll once more, for the picture
                at = random.choice(range(len(spots)))
                out.append(spots[at])
                rec('draw', self, x=target, at=at)

    random.seed(seed)
    obj, answers = Solution(nums), []
    for st['pick'], target in enumerate(picks, 1):
        answers.append(obj.pick(target))
    random.seed(seed)
    check = Reference(nums)
    assert answers == out == [check.pick(t) for t in picks] and all(nums[i] == t for i, t in zip(out, picks))
    return events, out


def words(e, nums, notes, seen):
    kind, x = e['kind'], e['x']
    note = notes.get((e['pick'], kind), '')
    if kind == 'add':
        i, first = e['i'], 'add' not in seen
        if e['new']:
            return f"Position {i} holds {'an' if x == 8 else 'a'} {x}. There's no list for the {x} yet, so we start one with {i} in it.", \
                "We do this once, before anybody asks for anything." if first else '', KEY if first else STEP
        return f"Position {i} holds another {x}. Its list is there already, so we add {i}.", '', KEY if 'again' not in seen else STEP
    spots = e['places'][x]
    if kind == 'spots':
        return f"pick({x}): the list for the {x} is ready. It has {len(spots)} {'entry' if len(spots) == 1 else 'entries'}.", \
            note or ("We don't have to search through the numbers." if 'spots' not in seen else ''), KEY if note or 'spots' not in seen else STEP
    if len(spots) == 1:
        return f"There's only one entry to choose from, so we return {spots[0]}.", note, KEY
    return f"We roll one of the {len(spots)} entries. It's the one with position {spots[e['at']]}, so we return {spots[e['at']]}.", \
        note or f"Each of them has a chance of 1 in {len(spots)}.", KEY


def build(case, subtitle, notes=None, rival=None):
    nums, picks, seed = case
    sc = Scene('#398 Random Pick Index: a list of positions for each number', subtitle, side_width=250)
    events, out = trace(*case)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'this step'), (style('window')[1], 'can come up'), (style('good')[1], 'came up')]

    def side(places, book):
        return MapView([(str(x), ', '.join(map(str, p)), book.get(x)) for x, p in places.items()], 'places', headers=('number', 'its positions'))

    for n, e in enumerate(events):
        kind, x = e['kind'], e['x']
        cap, sub, hold = words(e, nums, notes, seen)
        seen.add(kind)
        if kind == 'add' and not e['new']:
            seen.add('again')
        looks = {}
        if kind == 'add':
            looks = {i: 'muted' for i in range(e['i'] + 1, len(nums))} | {e['i']: 'active'}
        else:
            looks = {i: 'window' if v == x else 'muted' for i, v in enumerate(nums)}
            if kind == 'draw':
                looks[e['out'][-1]] = 'good'
        view = [ArrayView(nums, looks, title='nums', cell=70)]
        log = [(f"pick({t}) → {e['out'][j]}" if j < len(e['out']) else f'pick({t})',
                'active' if j == e['pick'] - 1 else 'plain' if j < e['pick'] else 'muted') for j, t in enumerate(picks)]
        view.append(ChipsView(log, title='Calls'))
        last = n == len(events) - 1 and not rival
        if last:
            sub = 'Filling the map takes O(n) time, once. After that, each pick is O(1). The map holds each position once, O(n).'
        sc.frame(view, cap, sub, END if last else hold, side=side(e['places'], {x: 'active' if kind == 'add' else 'good' if kind == 'draw' else 'window'}), legend=legend)
    if rival:
        cls, name = rival
        x = picks[0]
        ours, theirs = odds(Reference, nums, x), odds(cls, nums, x)
        table = TableView([list(ours.values()), list(theirs.values())], ['our roll', name], [f'pos {i}' for i in ours],
                          {(r, c): 'good' if r == 0 else 'bad' for r in range(2) for c in range(len(ours))},
                          title=f'How often each position came up, in {DRAWS:,} calls of pick({x})')
        view = [ArrayView(nums, {i: 'window' if v == x else 'muted' for i, v in enumerate(nums)}, title='nums', cell=70), table]
        sc.frame(view, f"We call pick({x}) {DRAWS:,} more times and count. With our roll, each position comes up about {DRAWS // len(ours):,} times.",
                 notes[(len(picks), 'count')], END, side=side(events[-1]['places'], {x: 'good'}), legend=legend[1:])
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    nums, picks, _ = MAIN
    for cls in (Reference, NextMatch, CoinToss):            # only allowed answers for LeetCode's example, whatever the seed
        for seed in range(200):
            random.seed(seed)
            obj = cls(nums)
            assert all(nums[obj.pick(t)] == t for t in picks)
    # the exact odds: 1 in 6 against 5 in 6, and 1, 1, 2 and 4 in 8. The draws have to be close to that.
    for cls, case, parts in ((Reference, HARD_NEXT, (1, 1)), (NextMatch, HARD_NEXT, (1, 5)),
                             (Reference, HARD_COIN, (1, 1, 1, 1)), (CoinToss, HARD_COIN, (1, 1, 2, 4))):
        got = odds(cls, case[0], case[1][0])
        assert all(abs(g - DRAWS * p / sum(parts)) < 150 for g, p in zip(got.values(), parts)), got
    return [
        (build(HARD_NEXT, 'Hard example: two positions, far apart. Each needs the same chance.', NOTES_NEXT, (NextMatch, 'next 5')),
         "It's tempting to start at a random place and take the next 5. For LeetCode's example, that gives only allowed answers. "
         "But here, position 5 would come up five times as often as position 0. The last step counts it."),
        (build(HARD_COIN, 'Hard example: four positions, and a coin would prefer the last one.', NOTES_COIN, (CoinToss, 'coin')),
         "Walk through the list and toss a coin at each match, and you never return a wrong position. But the last 2 comes up "
         "half of the time, and it should be a quarter. The last step counts it."),
    ]


def main():
    args = cli()
    assert trace(*MAIN)[1] == MAIN_ANSWER
    sc = build(MAIN, 'The positions are written down first. Then come three picks: 3, 1 and 3 again.')
    finish(sc, 398, "Watch the list for the 3: once it's there, each pick only rolls one of its entries.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
