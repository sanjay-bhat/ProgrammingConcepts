#!/usr/bin/env python3
"""#381 Insert Delete GetRandom O(1) - Duplicates allowed: each copy knows its line in the list of positions.

The trace comes from running the notebook's Python class with a recorder added; the algorithm
lines are unchanged. The random draws are seeded, so every run gives the same animation.
"""
import os
import random
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403


def calls(text):
    """'insert 1, getRandom' -> [('insert', 1), ('getRandom',)]"""
    return [(w[0], *map(int, w[1:])) for w in (c.split() for c in text.split(','))]


# LeetCode's example. With this seed, the draws are 2 and then 1, as in the statement.
MAIN = calls('insert 1, insert 1, insert 2, getRandom, remove 1, getRandom')
MAIN_SEED = 6
MAIN_ANSWER = [True, False, True, 2, True, 1]

# Hard examples (interactive page only). All the first attempts pass LeetCode's example.
# Notes are keyed by (number of the call, kind of step), and hold the frame.
# 1) Filling a hole that's the end itself, and not correcting the line of the copy that moved.
HARD_MOVED = calls('insert 4, insert 4, insert 7, remove 7, insert 7, remove 4, insert 9, remove 7, getRandom')
MOVED_SEED = 0
NOTES_MOVED = {
    (4, 'end'): "If you filled the hole without asking, the 7 would come back, or the program would crash.",
    (6, 'line'): "Forget this line, and the list still says that the 7 is at position 2.",
    (7, 'insert'): "Position 2 belongs to the 9 now. A wrong line for the 7 would point at the 9.",
    (8, 'hole'): "With the old position, 2, the 9 would go, and the 7 would stay.",
    (9, 'draw'): "If the 9 had gone instead of the 7, we'd draw a 7 here, a number that was removed.",
}
# 2) Thinking that the last copy is always in the last line of its list.
HARD_LINE = calls('insert 3, insert 5, insert 7, insert 5, insert 7, remove 5, remove 5, remove 3, insert 8, insert 9, remove 7, remove 7, getRandom')
LINE_SEED = 0
NOTES_LINE = {
    (7, 'line'): "The positions of the 7 aren't in order any more. That's allowed, but it has a consequence.",
    (8, 'last'): "This 7 is the last one in the row. But its position is in line 0, and not in the last line.",
    (8, 'line'): "If you had changed the last line instead, line 0 would still say 2, and that's wrong from now on.",
    (12, 'hole'): "With the wrong line, the hole would be position 2, and a different number would go.",
    (13, 'draw'): "Both 7s are gone, so only the 8 and the 9 can come up. The wrong line would leave a 7 in the row.",
}


class Reference:
    """The notebook's class (comments dropped), with switches for the first attempts."""
    always_fill = forget_line = last_line = False

    def __init__(self):
        self.nums, self.places = [], {}

    def insert(self, val):
        spots = self.places.setdefault(val, [])
        self.nums.append((val, len(spots)))
        spots.append(len(self.nums) - 1)
        return len(spots) == 1

    def remove(self, val):
        if val not in self.places:
            return False
        spots = self.places[val]
        hole = spots.pop()
        if not spots:
            del self.places[val]
        last = self.nums.pop()
        if self.always_fill or hole < len(self.nums):
            self.nums[hole] = last
            other, line = last
            if not self.forget_line:
                self.places[other][-1 if self.last_line else line] = hole
        return True

    def getRandom(self):
        return random.choice(self.nums)[0]


class AlwaysFills(Reference):
    """First attempt 1a: the end fills the hole, even if it's the hole itself."""
    always_fill = True


class ForgetsLine(Reference):
    """First attempt 1b: the copy that moved keeps its old position in the map."""
    forget_line = True


class LastLine(Reference):
    """First attempt 2: the new position goes into the last line of the list."""
    last_line = True


def answers(cls, todo, seed):
    random.seed(seed)
    obj, out = cls(), []
    for name, *args in todo:
        try:
            out.append(getattr(obj, name)(*args))
        except IndexError:
            return out + ['crash']
    return out


def in_the_bag(todo, out):
    """The rules, with nothing but a plain list: the flags are right, and only numbers in the bag are drawn."""
    bag = []
    for (name, *args), a in zip(todo, out):
        if name == 'insert':
            if a != (args[0] not in bag):
                return False
            bag.append(args[0])
        elif name == 'remove':
            if a != (args[0] in bag):
                return False
            if a:
                bag.remove(args[0])
        elif a not in bag:
            return False
    return True


def trace(todo, seed):
    events = []
    st = {'call': 0}

    def rec(kind, obj, val, **kw):
        events.append(dict(kind=kind, val=val, nums=obj.nums[:], places={v: p[:] for v, p in obj.places.items()}, **st, **kw))

    # ---- the notebook's class, with rec() calls added ----
    class RandomizedCollection:

        def __init__(self):
            self.nums = []
            self.places = {}

        def insert(self, val: int) -> bool:
            if val not in self.places:
                self.places[val] = []
            spots = self.places[val]
            self.nums.append((val, len(spots)))
            spots.append(len(self.nums) - 1)
            rec('insert', self, val, new=len(spots) == 1)
            return len(spots) == 1

        def remove(self, val: int) -> bool:
            if val not in self.places:
                return False
            spots = self.places[val]
            hole = spots.pop()
            rec('hole', self, val, hole=hole)
            if not spots:
                del self.places[val]
            last = self.nums.pop()
            rec('last', self, val, hole=hole, last=last)
            if hole < len(self.nums):
                self.nums[hole] = last
                other, line = last
                self.places[other][line] = hole
                rec('line', self, val, hole=hole, last=last)
            else:                                                   # display only
                rec('end', self, val, hole=hole, last=last)
            return True

        def getRandom(self) -> int:
            before = random.getstate()
            try:                                                    # so the step can show the number on its way out
                return random.choice(self.nums)[0]
            finally:
                random.setstate(before)                             # the same roll once more, for the picture
                at = random.choice(range(len(self.nums)))
                rec('draw', self, self.nums[at][0], at=at)

    random.seed(seed)
    obj, out = RandomizedCollection(), []
    for st['call'], (name, *args) in enumerate(todo, 1):
        out.append(getattr(obj, name)(*args))
    assert out == answers(Reference, todo, seed) and in_the_bag(todo, out)
    return events, out


def words(e, note, seen):
    k, v, n = e['kind'], e['val'], len(e['nums'])
    new = k not in seen
    if k == 'insert':
        line = len(e['places'][v]) - 1
        cap = f"insert({v}): it goes to position {n - 1}. We write that into line {line} of the list for the {v}."
        if e['new']:
            sub = f"It's the first {v}, so we return true." + (" The copy itself remembers its line." if new else "")
        else:
            sub = f"There was a {v} already, so we return false. But the copy goes in."
        return cap, note or sub, KEY if note or new else STEP
    if k == 'hole':
        sub = "Any copy would do. The last one on the list is the easiest to take off." if new else ""
        return f"remove({v}): the last position on its list is {e['hole']}. We take it off, and that's the hole.", note or sub, KEY if note or new else STEP
    if k == 'last':
        x, line = e['last']
        return f"Now we take the last number off the row. It's {'an' if x == 8 else 'a'} {x}, and it says line {line}.", note or "", KEY if note else STEP
    if k == 'line':
        x, line = e['last']
        cap = f"The {x} fills the hole at position {e['hole']}. So we write {e['hole']} into line {line} of its list."
        return cap, note or ("Nobody else has moved, and there was nothing to search for." if new else "We return true."), KEY if note or new else STEP
    if k == 'end':
        return "That was the hole itself. So it's gone already, and there's nothing to fill.", note or "We return true.", KEY
    same = sum(x == v for x, _ in e['nums'])
    chance = f"The {v} has {same} of {n} positions, so that's its chance." if n > 1 else ""
    return f"getRandom(): we roll a position from 0 to {n - 1}. It's {e['at']}, so we return {v}.", note or chance, KEY


def show(x):
    return str(x).lower() if isinstance(x, bool) else str(x)


def build(todo, seed, subtitle, notes=None):
    sc = Scene('#381 GetRandom With Duplicates: a link both ways', subtitle, side_width=250, height=600)
    legend = [(style('bad')[1], 'has to go'), (style('good')[1], 'the last one, moving'), (ACTIVE, 'this call')]
    events, out = trace(todo, seed)
    notes, seen, size = notes or {}, set(), 74
    for i, e in enumerate(events):
        k, v = e['kind'], e['val']
        cap, sub, hold = words(e, notes.get((e['call'], k), ''), seen)
        seen.add(k)
        row, looks, ptr, book = list(e['nums']), {}, {}, {}
        if k == 'insert':
            looks[len(row) - 1] = 'active'
            book[v] = 'active'
        elif k == 'draw':
            looks[e['at']] = 'active'
        else:
            if k == 'last':
                row.append(e['last'])                               # still shown, on its way out
            if e['hole'] < len(row):
                looks[e['hole']] = 'bad'
                ptr['hole'] = e['hole']
            if k == 'hole':
                book[v] = 'bad'
            elif k == 'last' and e['hole'] < len(row) - 1:
                looks[len(row) - 1] = 'good'
            elif k == 'line':
                looks[e['hole']] = book[e['last'][0]] = 'good'
        lines = [(str(x), str(p), book.get(x)) for x, p in e['places'].items()]
        done = i + 1 == len(events) or events[i + 1]['call'] != e['call']
        log = []
        for j in range(e['call']):
            name, *args = todo[j]
            now = j == e['call'] - 1
            log.append((f"{name}({', '.join(map(str, args))})" + ('' if now and not done else f' → {show(out[j])}'), 'active' if now else 'plain'))
        sc.frame([ArrayView([x for x, _ in row], styles=looks, subs={j: f'line {line}' for j, (_, line) in enumerate(row)}, pointers=ptr, cell=size, title='nums'),
                  ChipsView(log, title='Calls', max_rows=4)],
                 cap, sub, END if i == len(events) - 1 else hold,
                 side=MapView(lines, 'places', headers=('number', 'its positions')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    firsts = (AlwaysFills, ForgetsLine, LastLine)
    assert all(answers(c, MAIN, MAIN_SEED) == MAIN_ANSWER for c in (Reference, *firsts))      # all of them pass LeetCode's example
    assert answers(Reference, HARD_MOVED, MOVED_SEED) == [True, False, True, True, True, True, True, True, 9]
    assert answers(AlwaysFills, HARD_MOVED, MOVED_SEED)[3:] == ['crash']
    assert answers(ForgetsLine, HARD_MOVED, MOVED_SEED)[-1] == 7
    good, bad = (answers(c, HARD_LINE, LINE_SEED) for c in (Reference, LastLine))
    assert good[:-1] == bad[:-1] and good[-1] in (8, 9) and bad[-1] == 7
    return [
        (build(HARD_MOVED, MOVED_SEED, 'Hard example: the end is the hole, and later a number that has moved has to go', NOTES_MOVED),
         "Two slips that LeetCode's example doesn't notice. If the end always fills the hole, the first remove crashes. And if the 7 keeps "
         "its old position after it has moved, the 9 is removed in its place, and the draw gives a 7."),
        (build(HARD_LINE, LINE_SEED, 'Hard example: two 7s, and the last one in the row is in the first line of its list', NOTES_LINE),
         "It's tempting to think that the last 7 in the row is also in the last line of its list. After a few moves, that's wrong. "
         "Correct the last line instead of the right one, and a 7 stays in the bag after both were removed."),
    ]


def main():
    args = cli()
    assert answers(Reference, MAIN, MAIN_SEED) == MAIN_ANSWER
    sc = build(MAIN, MAIN_SEED, 'insert 1, 1 and 2, draw, remove one 1, and draw again')
    finish(sc, 381, "Watch remove(1): the 2 fills the hole, and because it knows its line, its new position is written down in one step.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
