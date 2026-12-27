#!/usr/bin/env python3
"""#379 Design Phone Directory: a stack of the free numbers, and one flag for each number.

The trace comes from running the notebook's Python class with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403


def calls(text):
    """'get, check 2' -> [('get',), ('check', 2)]"""
    return [(w[0], *map(int, w[1:])) for w in (c.split() for c in text.split(','))]


MAIN = (3, calls('get, get, check 2, get, check 2, release 2, check 2'))        # LeetCode's only example
MAIN_ANSWER = [0, 1, True, 2, False, None, True]

# Hard examples (interactive page only). All three first attempts pass LeetCode's example.
# Notes are keyed by (number of the call, kind of step), or by the kind alone, and hold the frame.
# 1) Putting a number on the stack that's there already.
HARD_TWICE = (3, calls('get, get, release 0, release 0, release 2, get, get, get'))
NOTES_TWICE = {
    (4, 'already'): "The 0 is on the stack already. If we put it there again, two people would get it.",
    (5, 'already'): "Nobody ever had the 2, so there's nothing to take back.",
    (8, 'none'): "Three numbers, and three people have one. Without the flag, somebody would now get a number that's taken.",
    'done': "No number went out twice. The flag took care of that.",
}
# 2) A counter instead of the stack: it only goes up, or it goes down again with each release.
HARD_COUNT = (3, calls('get, get, get, release 0, get, release 1, release 2, get, get'))
NOTES_COUNT = {
    (3, 'get'): "A counter would be at 3 now. What should it do when somebody brings a number back?",
    (5, 'get'): "A counter that only goes up would say -1 here. And if it had gone back to 2, we'd give out the 2 again, and that one is taken.",
    (7, 'release'): "The numbers come back in any order. The stack remembers which ones they are.",
    'done': "It isn't enough to know how many numbers are free. We have to know which ones.",
}


class NoFlagCheck:
    """First attempt 1: every release goes on the stack."""
    def __init__(self, n):
        self.free, self.is_free = list(range(n - 1, -1, -1)), [True] * n

    def get(self):
        if not self.free:
            return -1
        number = self.free.pop()
        self.is_free[number] = False
        return number

    def check(self, number):
        return self.is_free[number]

    def release(self, number):
        self.is_free[number] = True
        self.free.append(number)


class OnlyUp:
    """First attempt 2a: a counter for the next number, and what comes back isn't used again."""
    down = 0

    def __init__(self, n):
        self.n, self.next, self.is_free = n, 0, [True] * n

    def get(self):
        if self.next == self.n:
            return -1
        self.next += 1
        self.is_free[self.next - 1] = False
        return self.next - 1

    def check(self, number):
        return self.is_free[number]

    def release(self, number):
        self.is_free[number] = True
        self.next -= self.down


class DownAgain(OnlyUp):
    """First attempt 2b: the counter goes down by one with each release."""
    down = 1


def answers(cls, problem):
    n, todo = problem
    obj = cls(n)
    return [getattr(obj, name)(*args) for name, *args in todo]


def is_right(problem, out):
    """The rules, without any stack: get gives a number that nobody has, and -1 only if there's none."""
    n, todo = problem
    used = set()
    for (name, *args), a in zip(todo, out):
        if name == 'get':
            if a == -1:
                if len(used) < n:
                    return False
            elif a in used:
                return False
            else:
                used.add(a)
        elif name == 'check':
            if a != (args[0] not in used):
                return False
        else:
            used.discard(args[0])
    return True


def trace(problem):
    n, todo = problem
    events = []
    st = dict(number=0, calls=[])

    def rec(kind, d, number=None):
        events.append(dict(kind=kind, x=number, free=list(d.free), is_free=list(d.is_free), number=st['number'],
                           calls=[tuple(c) for c in st['calls']]))

    def answered(value):
        st['calls'][-1][1] = {None: '', True: 'true', False: 'false'}[value] if value is None or isinstance(value, bool) else str(value)

    # ---- the notebook's class, with rec() calls added ----
    class PhoneDirectory:

        def __init__(self, maxNumbers: int):
            self.free = list(range(maxNumbers - 1, -1, -1))
            self.is_free = [True] * maxNumbers
            rec('start', self)

        def get(self) -> int:
            if not self.free:
                answered(-1)                                        # display only
                rec('none', self)
                return -1
            number = self.free.pop()
            self.is_free[number] = False
            answered(number)                                        # display only
            rec('get', self, number)
            return number

        def check(self, number: int) -> bool:
            try:                                                    # so the step is tied to the return line
                return self.is_free[number]
            finally:
                answered(self.is_free[number])
                rec('check', self, number)

        def release(self, number: int) -> None:
            if not self.is_free[number]:
                self.is_free[number] = True
                self.free.append(number)
                answered(None)                                      # display only
                rec('release', self, number)
            else:                                                   # display only
                answered(None)
                rec('already', self, number)

    d, out = PhoneDirectory(n), []
    for i, (name, *args) in enumerate(todo, 1):
        st['number'] = i
        st['calls'].append([name + (f' {args[0]}' if args else ''), '...'])
        out.append(getattr(d, name)(*args))
    assert is_right(problem, out)
    events.append(dict(events[-1], kind='done', x=None))
    return events, out


def words(e, n, notes, seen):
    k, x, free = e['kind'], e['x'], e['free']
    note = notes.get((e['number'], k)) or notes.get(k)
    new = k not in seen
    if k == 'start':
        return (f"All {n} numbers are free. They're on the stack, with the 0 on top.",
                "Each number also has a flag, so that we can look it up without searching the stack.", KEY)
    if k == 'get':
        sub = note or ("There's nothing to search for. And its flag says now that it's taken." if new else
                       "That was the last one. The stack is empty." if not free else "")
        return f"get: take the number on top of the stack. It's the {x}.", sub, KEY if new or note else STEP
    if k == 'none':
        return "get: the stack is empty, so nobody can get a number. Return -1.", note or "", KEY
    if k == 'check':
        yes = e['is_free'][x]
        return (f"check {x}: its flag says that it's {'free' if yes else 'taken'}. Return {'true' if yes else 'false'}.",
                note or ("One look at one flag. We don't touch the stack." if new else ""), KEY if new or note else STEP)
    if k == 'release':
        return f"release {x}: it was taken, so it goes back on the stack, and its flag says free.", note or "The next get will take it, since it's on top.", KEY
    if k == 'already':
        return f"release {x}: its flag says that it's free already. So we do nothing.", note or "", KEY
    return "All the calls are done. Each of them took the same few steps.", note or "No search, no matter how many numbers there are.", END


def build(problem, subtitle, notes=None):
    n, todo = problem
    notes, seen = notes or {}, set()
    sc = Scene('#379 Design Phone Directory: a stack of free numbers', subtitle, height=560, side_width=210)
    legend = [(style('good')[1], 'free'), (style('muted')[1], 'taken'), (ACTIVE, 'this call')]
    for e in trace(problem)[0]:
        k, x = e['kind'], e['x']
        cap, sub, hold = words(e, n, notes, seen)
        seen.add(k)
        looks = {i: 'active' if i == x else 'good' if f else 'muted' for i, f in enumerate(e['is_free'])}
        flags = {i: 'free' if f else 'taken' for i, f in enumerate(e['is_free'])}
        last = len(e['calls']) - 1
        chips = [(f'{c} → {a}' if a else c, 'active' if i == last and k != 'done' else 'plain') for i, (c, a) in enumerate(e['calls'])]
        pile = [(str(v), 'good') for v in e['free']]
        sc.frame([ArrayView(list(range(n)), styles=looks, subs=flags, indices=False, cell=74, title='numbers'), ChipsView(chips, 'Calls', empty='(none yet)')],
                 cap, sub, hold, side=StackView(pile, 'Free numbers', note='the top one goes out next', empty='(empty)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert trace(MAIN)[1] == MAIN_ANSWER
    assert all(answers(c, MAIN) == MAIN_ANSWER for c in (NoFlagCheck, OnlyUp, DownAgain))    # all of them pass LeetCode's example
    assert trace(HARD_TWICE)[1] == [0, 1, None, None, None, 0, 2, -1]
    assert answers(NoFlagCheck, HARD_TWICE) == [0, 1, None, None, None, 2, 0, 0]
    assert trace(HARD_COUNT)[1] == [0, 1, 2, None, 0, None, None, 2, 1]
    assert answers(OnlyUp, HARD_COUNT)[4] == -1 and answers(DownAgain, HARD_COUNT)[4] == 2
    assert not is_right(HARD_TWICE, answers(NoFlagCheck, HARD_TWICE))
    assert not any(is_right(HARD_COUNT, answers(c, HARD_COUNT)) for c in (OnlyUp, DownAgain))
    return [
        (build(HARD_TWICE, 'Hard example: numbers are released that are free already. PhoneDirectory(3)', NOTES_TWICE),
         "Put every released number on the stack, and LeetCode's example still passes. Here, the 0 is released twice, and the 2 was never "
         "given out. Without a look at the flag, two people would end up with the 0."),
        (build(HARD_COUNT, 'Hard example: the numbers come back in another order. PhoneDirectory(3)', NOTES_COUNT),
         "Why not just count up? That passes LeetCode's example. But the numbers that come back would never go out again. And if the counter "
         "goes down by one with each release, it gives out a number that somebody still has."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'PhoneDirectory(3): the numbers 0, 1 and 2')
    finish(sc, 379, "Watch the stack on the right. The number on top is always the next one to go out, so there's nothing to search for.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
