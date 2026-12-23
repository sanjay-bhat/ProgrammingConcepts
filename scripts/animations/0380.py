#!/usr/bin/env python3
"""#380 Insert Delete GetRandom O(1): the last value fills the hole, and the map learns its new position.

The trace comes from running the notebook's Python class with a recorder added; the algorithm
lines are unchanged. The random draws are seeded, so every run gives the same animation.
"""
import os
import random
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# LeetCode's example. With this seed the first draw is the 2, as in the statement.
CALLS = [('insert', 1), ('remove', 2), ('insert', 2), ('getRandom',), ('remove', 1), ('insert', 2), ('getRandom',)]
SEED = 0
ANSWERS = [True, False, True, 2, True, False, 2]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's example.
# Notes are keyed by (call number, step) and hold the frame.
# 1) The value that moved keeps its old position in the map.
HARD_MOVED = [('insert', 10), ('insert', 20), ('insert', 30), ('insert', 40), ('remove', 10), ('insert', 50), ('remove', 40), ('getRandom',)]
MOVED_SEED = 1
NOTES_MOVED = {
    (4, 'point'): "This is the line that's easy to forget. Then the map would still say that 40 is at position 3.",
    (5, 'insert'): "Position 3 belongs to the 50 now. A map that still has 40 at position 3 would point at the wrong value.",
    (6, 'look'): "With the old position, 3, you'd take out the 50 here, and the 40 would stay in the row.",
    (7, 'draw'): "Without that one line, position 0 would still hold the 40, and you'd draw a value that was removed.",
}
# 2) Deleting the entry before the position of the last value is written.
HARD_LAST = [('insert', 5), ('insert', 8), ('remove', 8), ('insert', 8), ('remove', 5), ('getRandom',)]
LAST_SEED = 0
NOTES_LAST = {
    (2, 'point'): "It's the 8's own entry. If you had deleted it already, this line would put it straight back.",
    (2, 'forget'): "Delete last, and it stays deleted. That's the reason for this order.",
    (3, 'insert'): "If the 8 were still in the map, you'd return false here, and the 8 would never get into the row.",
}


class RandomizedSet:
    """The notebook's class (comments dropped), to cross-check the traced run."""
    def __init__(self):
        self.nums = []
        self.val_to_idx = {}

    def insert(self, val):
        if val in self.val_to_idx:
            return False
        self.val_to_idx[val] = len(self.nums)
        self.nums.append(val)
        return True

    def remove(self, val):
        if val not in self.val_to_idx:
            return False
        idx = self.val_to_idx[val]
        last = self.nums[-1]
        self.nums[idx] = last
        self.val_to_idx[last] = idx
        self.nums.pop()
        del self.val_to_idx[val]
        return True

    def getRandom(self):
        return random.choice(self.nums)


class OldPosition(RandomizedSet):
    """First attempt 1: the value that moved isn't written into the map."""
    def remove(self, val):
        if val not in self.val_to_idx:
            return False
        idx = self.val_to_idx.pop(val)
        self.nums[idx] = self.nums[-1]
        self.nums.pop()
        return True


class DeleteFirst(RandomizedSet):
    """First attempt 2: the entry is deleted before the last value's position is written."""
    def remove(self, val):
        if val not in self.val_to_idx:
            return False
        idx = self.val_to_idx.pop(val)
        last = self.nums[-1]
        self.nums[idx] = last
        self.val_to_idx[last] = idx
        self.nums.pop()
        return True


def answers(cls, calls, seed):
    random.seed(seed)
    obj = cls()
    return [getattr(obj, name)(*args) for name, *args in calls]


def trace(calls, seed):
    events = []
    st = {'call': 0}

    def rec(kind, obj, **kw):
        events.append(dict(kind=kind, nums=obj.nums[:], where=dict(obj.val_to_idx), **st, **kw))

    # ---- the notebook's class, with rec() calls added ----
    class RandomizedSet:
        def __init__(self):
            self.nums = []
            self.val_to_idx = {}

        def insert(self, val: int) -> bool:
            if val in self.val_to_idx:
                rec('dup', self, val=val)
                return False
            self.val_to_idx[val] = len(self.nums)
            self.nums.append(val)
            rec('insert', self, val=val)
            return True

        def remove(self, val: int) -> bool:
            if val not in self.val_to_idx:
                rec('absent', self, val=val)
                return False
            idx = self.val_to_idx[val]
            rec('look', self, val=val, idx=idx)
            last = self.nums[-1]
            self.nums[idx] = last
            rec('copy', self, val=val, idx=idx, last=last)
            self.val_to_idx[last] = idx
            rec('point', self, val=val, idx=idx, last=last)
            self.nums.pop()
            rec('cut', self, val=val, idx=idx, last=last)
            del self.val_to_idx[val]
            rec('forget', self, val=val, idx=idx, last=last)
            return True

        def getRandom(self) -> int:
            before = random.getstate()
            try:                                        # so the step can show the value on its way out
                return random.choice(self.nums)
            finally:
                random.setstate(before)                 # the same roll once more, for the picture
                rec('draw', self, val=random.choice(self.nums))

    random.seed(seed)
    obj, out = RandomizedSet(), []
    for st['call'], (name, *args) in enumerate(calls):
        out.append(getattr(obj, name)(*args))
    assert out == answers(globals()['RandomizedSet'], calls, seed)
    return events, out


def words(e, note, seen):
    k, v, n = e['kind'], e['val'], len(e['nums'])
    first = k not in seen
    seen.add(k)
    if k == 'insert':
        cap = f"insert({v}): it goes to the end, position {n - 1}. Write that in the map. True."
        sub, hold = ("The row holds the values without gaps. The map says where each one is." if first else ''), (2.2 if first else 1.0)
    elif k == 'dup':
        cap, sub, hold = f"insert({v}): the map already has {v}, so nothing changes. False.", "One look in the map. The row isn't searched.", 1.8
    elif k == 'absent':
        cap, sub, hold = f"remove({v}): the map doesn't have {v}, so nothing changes. False.", '', 1.5
    elif k == 'look':
        cap, sub, hold = f"remove({v}): the map says it's at position {e['idx']}.", "Taking it out leaves a hole. Who should fill it?" if n > 1 else '', KEY if first else 1.3
    elif k == 'copy':
        if e['last'] == v:
            cap, sub, hold = f"{v} is the last value itself, so it's copied onto itself.", "Nothing changes, and nothing breaks.", 1.6
        else:
            cap, sub, hold = f"Copy the last value, {e['last']}, into position {e['idx']}.", "Nobody else has to move, however long the row is.", 2.2 if first else 1.3
    elif k == 'point':
        cap, sub, hold = f"Write it in the map: {e['last']} is at position {e['idx']}.", "It has moved, so its old position is wrong now." if e['last'] != v else '', KEY if first else 1.4
    elif k == 'cut':
        cap, sub, hold = "Cut off the end of the row.", '', 1.0
    elif k == 'forget':
        cap, sub, hold = f"Delete {v} from the map. True.", "Row and map agree again.", 1.3
    else:
        cap = f"getRandom(): roll a position from 0 to {n - 1}, and read what's there: {v}." if n > 1 else f"getRandom(): there's only one value left, {v}."
        sub, hold = "No gaps, so every roll hits a value, and each has the same chance." if n > 1 else '', 1.8
    return cap, note or sub, KEY if note else hold


def show(x):
    return {True: 'true', False: 'false'}.get(x, str(x)) if isinstance(x, bool) else str(x)


def build(calls, seed, subtitle, notes=None):
    sc = Scene('#380 Insert Delete GetRandom O(1): fill the hole with the last value', subtitle)
    legend = [(style('bad')[1], 'the value to remove'), (style('good')[1], 'the last value, moving'), (ACTIVE, 'this call')]
    events, out = trace(calls, seed)
    seen, size = set(), 72
    for i, e in enumerate(events):
        k, v, nums = e['kind'], e['val'], e['nums']
        st, ms, sub, ptr = {}, {}, {}, {}
        if k in ('look', 'copy', 'point', 'cut', 'forget'):
            at = e['idx']
            ms[v] = 'bad'
            if k == 'look':
                st[at] = 'bad'
            else:
                if at < len(nums):
                    st[at] = 'good'
                if k in ('copy', 'point'):
                    st[len(nums) - 1] = 'muted'
                if k != 'copy' and e['last'] != v:
                    ms[e['last']] = 'good'
            if at < len(nums):
                ptr['idx'] = at
        elif k in ('insert', 'dup', 'draw'):
            st[nums.index(v)] = ms[v] = 'active' if k != 'draw' else 'window'
        rows = [(str(x), f'position {p}', ms.get(x)) for x, p in e['where'].items()]
        done = i + 1 == len(events) or events[i + 1]['call'] != e['call']
        log = []
        for j in range(e['call'] + 1):
            name, *args = calls[j]
            s = f"{name}({', '.join(map(str, args))})"
            log.append((s + (f' = {show(out[j])}' if j < e['call'] or done else ''), 'active' if j == e['call'] else 'plain'))
        cap, sub, hold = words(e, (notes or {}).get((e['call'], k)), seen)
        if i == len(events) - 1:
            hold = END
        sc.frame([ArrayView(nums, styles=st, pointers=ptr, title='nums', cell=size), ChipsView(log, title='Calls so far', max_rows=4)],
                 cap, sub, hold, side=MapView(rows, 'val_to_idx', headers=('value', 'where it is')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for cls in (RandomizedSet, OldPosition, DeleteFirst):       # both first attempts pass LeetCode's example
        assert answers(cls, CALLS, SEED) == ANSWERS
    assert answers(RandomizedSet, HARD_MOVED, MOVED_SEED) == [True] * 7 + [50]
    assert answers(OldPosition, HARD_MOVED, MOVED_SEED) == [True] * 7 + [40]
    assert answers(RandomizedSet, HARD_LAST, LAST_SEED) == [True] * 5 + [8]
    assert answers(DeleteFirst, HARD_LAST[:4], LAST_SEED) == [True, True, True, False]
    return [
        (build(HARD_MOVED, MOVED_SEED, 'Hard example: the value that moved gets removed later. The draw gives 50.', NOTES_MOVED),
         "The 40 moves to position 0, and later it's the 40 that has to go. If the map still has its old position, the 50 is thrown out "
         "instead. Then the draw at position 0 gives 40, a value that was removed. The right set gives 50 for the same roll."),
        (build(HARD_LAST, LAST_SEED, 'Hard example: remove the value at the end, then insert it again. That has to return true.', NOTES_LAST),
         "The 8 is the last value in the row, so it fills its own place. If you delete it from the map first, the next line writes it back. "
         "Then insert(8) returns false, although the 8 isn't in the row. The answer is true."),
    ]


def main():
    args = cli()
    assert answers(RandomizedSet, CALLS, SEED) == ANSWERS
    sc = build(CALLS, SEED, 'insert 1, remove 2, insert 2, getRandom, remove 1, insert 2, getRandom')
    finish(sc, 380, "Watch remove(1): the last value, 2, takes its place, and the map has to learn that the 2 has moved.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
