#!/usr/bin/env python3
"""#155 Min Stack: a second stack keeps the history of minimums, so the current
minimum is always on its top, and popping brings the previous one back.

The trace comes from running the notebook's Python class with a recorder added;
the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# LeetCode's example: answers -3, 0, -2
CALLS = [('push', -2), ('push', 0), ('push', -3), ('getMin',), ('pop',), ('top',), ('getMin',)]

# Hard examples (interactive page only), each breaking a plausible first attempt.
# 1) `<` instead of `<=` in push: the second 0 isn't recorded, but popping it still
#    removes the only 0 from the min stack. The last getMin says 2. Answer 0.
HARD_TIE = [('push', 2), ('push', 0), ('push', 1), ('push', 0), ('getMin',), ('pop',), ('getMin',)]
# 2) Two variables, the minimum and the one before it, instead of a stack: the first
#    pop of a minimum works, the second has nothing left to go back to. The last
#    getMin says 4. Answer 6.
HARD_HISTORY = [('push', 6), ('push', 4), ('push', 5), ('push', 2), ('pop',), ('getMin',), ('pop',), ('pop',),
                ('getMin',)]


class MinStack:
    """The notebook's class (comments dropped), to cross-check the traced run."""
    def __init__(self):
        self.stack = []
        self.min_stack = []

    def push(self, val: int) -> None:
        self.stack.append(val)
        if not self.min_stack or val <= self.min_stack[-1]:
            self.min_stack.append(val)

    def pop(self) -> None:
        val = self.stack.pop()
        if val == self.min_stack[-1]:
            self.min_stack.pop()

    def top(self) -> int:
        return self.stack[-1]

    def getMin(self) -> int:
        return self.min_stack[-1]


class StrictPush(MinStack):
    """First attempt: record a value only if it's a NEW low."""
    def push(self, val):
        self.stack.append(val)
        if not self.min_stack or val < self.min_stack[-1]:
            self.min_stack.append(val)


class TwoVariables:
    """First attempt: keep the minimum and the previous minimum, no second stack."""
    def __init__(self):
        self.stack, self.low, self.before = [], None, None

    def push(self, val):
        self.stack.append(val)
        if self.low is None or val <= self.low:
            self.low, self.before = val, self.low

    def pop(self):
        if self.stack.pop() == self.low and self.before is not None:
            self.low = self.before

    def top(self):
        return self.stack[-1]

    def getMin(self):
        return self.low


def answers(cls, calls):
    """What top and getMin return, in order."""
    obj = cls()
    out = [getattr(obj, name)(*args) for name, *args in calls]
    return [x for x in out if x is not None]


def trace(calls):
    events = []
    log = []                                            # display only: (call, answer)

    def rec(kind, obj, **kw):
        events.append(dict(kind=kind, stack=obj.stack[:], mins=obj.min_stack[:], log=log[:], **kw))

    # ---- the notebook's class, with rec() calls added ----
    # (try/finally lets rec() run after a `return` line without changing that line)
    class MinStack:
        def __init__(self):
            self.stack = []
            self.min_stack = []

        def push(self, val: int) -> None:
            before = self.min_stack[-1] if self.min_stack else None         # display only
            self.stack.append(val)
            if not self.min_stack or val <= self.min_stack[-1]:
                self.min_stack.append(val)
                rec('low', self, val=val, before=before)
            else:
                rec('not_low', self, val=val, before=before)

        def pop(self) -> None:
            val = self.stack.pop()
            if val == self.min_stack[-1]:
                self.min_stack.pop()
                rec('pop_low', self, val=val)
            else:
                rec('pop_other', self, val=val)

        def top(self) -> int:
            try:
                return self.stack[-1]
            finally:
                log[-1][1] = self.stack[-1]
                rec('top', self, val=self.stack[-1])

        def getMin(self) -> int:
            try:
                return self.min_stack[-1]
            finally:
                log[-1][1] = self.min_stack[-1]
                rec('min', self, val=self.min_stack[-1])

    obj = MinStack()
    out = []
    for name, *args in calls:
        log.append([f"{name}({', '.join(map(str, args))})", ''])
        out.append(getattr(obj, name)(*args))
        events[-1]['log'] = [tuple(x) for x in log]
    assert [x for x in out if x is not None] == answers(globals()['MinStack'], calls)
    return events


class TwoStacks(View):
    """The main stack and the min stack side by side."""

    def __init__(self, left, right):
        self.left, self.right = left, right

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        mid = (x0 + x1) / 2
        self.left.draw(p, (x0, y0, mid - 8, y1))
        self.right.draw(p, (mid + 8, y0, x1, y1))
        self.used = y1 - y0


def build(calls, subtitle, notes=None):
    notes = notes or {}
    sc = Scene('#155 Min Stack: keep the history of minimums', subtitle)
    legend = [(style('good')[1], 'just added'), (style('window')[1], 'the answer to this call')]
    seen = set()
    events = trace(calls)
    for i, e in enumerate(events):
        k = e['kind']
        main, mins = [str(v) for v in e['stack']], [str(v) for v in e['mins']]
        if k in ('low', 'not_low'):
            main[-1] = (main[-1], 'good')
        if k == 'low':
            mins[-1] = (mins[-1], 'good')
        if k == 'top':
            main[-1] = (main[-1], 'window')
        if k == 'min':
            mins[-1] = (mins[-1], 'window')
        rows = [(c, a if a != '' else '-', 'active' if j == i else None) for j, (c, a) in enumerate(e['log'])]
        cap, sub, hold = words(e, k not in seen)
        seen.add(k)
        if i in notes:
            sub, hold = notes[i], KEY
        if i == len(events) - 1:
            hold = END
        sc.frame(TwoStacks(StackView(main, title='stack', note='every value'),
                           StackView(mins, title='min_stack', note='top = current minimum')),
                 cap, sub, hold, side=MapView(rows, 'Calls', headers=('call', 'returns')), legend=legend)
    return sc


def words(e, first):
    k, v = e['kind'], e['val']
    if k == 'low':
        if e['before'] is None:
            return (f"push({v}): the first value is also the first minimum.", "It goes on both stacks.", STEP * 1.4)
        if v == e['before']:
            return (f"push({v}): it ties with the minimum, so it goes on both stacks.",
                    "Each copy needs its own entry, because each one will be popped.", KEY)
        return (f"push({v}): lower than {e['before']}, so it goes on both stacks.",
                f"The {e['before']} stays underneath. It's the minimum again once the {v} has gone.", KEY)
    if k == 'not_low':
        return (f"push({v}): higher than the minimum, {e['before']}. It goes on the main stack only.",
                f"It can never be the minimum: the {e['before']} is below it, and leaves later.", KEY if first else STEP)
    if k == 'pop_low':
        now = e['mins'][-1] if e['mins'] else None
        return (f"pop() removes {v}, which was the minimum. Pop the min stack as well.",
                f"The minimum is {now} again. Nobody had to search for it." if now is not None else "Both are empty.", KEY)
    if k == 'pop_other':
        return (f"pop() removes {v}. It wasn't the minimum, so the min stack stays as it is.", "", STEP)
    if k == 'top':
        return (f"top() returns {v}: the top of the main stack.", "", STEP)
    return (f"getMin() returns {v}: the top of the min stack.", "One look, however many values there are.", STEP * 1.3)


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for cls in (MinStack, StrictPush, TwoVariables):    # both first attempts pass LeetCode's example
        assert answers(cls, CALLS) == [-3, 0, -2]
    assert answers(MinStack, HARD_TIE) == [0, 0] and answers(StrictPush, HARD_TIE) == [0, 2]
    assert answers(MinStack, HARD_HISTORY) == [4, 6] and answers(TwoVariables, HARD_HISTORY) == [4, 4]
    tie = build(HARD_TIE, 'push 2, 0, 1, 0, then pop. The minimum is still 0.', {
        3: "With < instead of <=, this second 0 wouldn't be recorded.",
        5: "One 0 is left on each stack. With <, this pop would have removed the only 0 on the min stack.",
        6: "The version with < says 2 here, although there's still a 0 in the stack.",
    })
    history = build(HARD_HISTORY, 'push 6, 4, 5, 2, then pop three times. The minimum goes from 2 to 4 to 6.', {
        3: "The min stack holds 6, 4, 2. Two variables would hold 2 and 4, and the 6 would be forgotten.",
        7: "The 6 is needed now. Two variables have nothing left to go back to.",
        8: "Two variables still say 4, which has left the stack.",
    })
    return [
        (tie, "The minimum is pushed twice. If push only records a NEW low, the first pop of a 0 also throws away the "
              "entry for the other 0, and getMin says 2; the answer is 0."),
        (history, "The minimum goes back twice. Keeping it and the previous one in two variables passes LeetCode's "
                  "example, and says 4 at the end here; the answer is 6."),
    ]


def main():
    args = cli()
    sc = build(CALLS, 'push -2, 0, -3, then getMin, pop, top, getMin.')
    finish(sc, 155, "Watch the pop: the -3 leaves both stacks, and the previous minimum, -2, is already waiting on top "
                    "of the min stack.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
