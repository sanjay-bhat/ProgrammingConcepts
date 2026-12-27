#!/usr/bin/env python3
"""#946 Validate Stack Sequences: replay the moves on a real stack.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 2, 3, 4, 5], [4, 5, 3, 2, 1])                        # LeetCode example 1
SAMPLES = [(MAIN, True), (([1, 2, 3, 4, 5], [4, 3, 5, 1, 2]), False)]
# Notes are keyed by (kind of step, number), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    ('off', 4): "If we put on the 5 first, it would lie on the 4, and come off before it. So we can't wait.",
}

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# 1) `if` in place of `while`, and a clean-up at the end.
HARD_IF = ([1, 2, 3, 4, 5], [3, 2, 5, 4, 1])
NOTES_IF = {
    ('off', 2): "That's the second one in a row. With an if in place of the while, the 2 would stay, and the 4 would cover it.",
    'done': "Take off only one per step, and the 2 gets covered by the 4 and the 5. You'd return false.",
}
# 2) Checking only what lies below the first number that comes off.
HARD_FIRST = ([1, 2, 3, 4, 5], [2, 5, 3, 4, 1])
NOTES_FIRST = {
    ('off', 2): "Only the 1 lies below the 2, and it comes off last. So a check that only looks at this first number is happy.",
    ('wait', 5): "The 3 lies under the 4 now. The check has to be made for every number that comes off, not only for the first.",
    'done': "Check only the numbers below the first one that comes off, and you'd return true.",
}


def by_every_mix(pushed, popped):
    """The slow, certain answer: try every mix of putting on and taking off."""
    def go(i, j, pile):
        if j == len(popped):
            return True
        return (i < len(pushed) and go(i + 1, j, pile + [pushed[i]])) or bool(pile and pile[-1] == popped[j] and go(i, j + 1, pile[:-1]))
    return go(0, 0, [])


def one_per_step(pushed, popped):
    """First attempt 1: at most one comes off after each push, and the rest at the end."""
    stack, j = [], 0
    for x in pushed:
        stack.append(x)
        if stack[-1] == popped[j]:
            stack.pop()
            j += 1
    while stack and stack[-1] == popped[j]:
        stack.pop()
        j += 1
    return not stack


def only_the_first(pushed, popped):
    """First attempt 2: those pushed before the first one that comes off must come off newest first."""
    below = pushed[:pushed.index(popped[0])]
    return [x for x in popped if x in below] == below[::-1]


def trace(pushed, popped):
    events = []
    st = dict(i=None, j=0, stack=[])

    def rec(kind, **kw):
        events.append({**st, 'stack': list(st['stack']), 'kind': kind, **kw})

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def validateStackSequences(self, pushed: List[int], popped: List[int]) -> bool:
            stack = []
            j = 0
            st['stack'] = stack                                  # display only
            rec('start')

            i = -1                                               # display only
            for x in pushed:
                i += 1                                           # display only
                st['i'] = i                                      # display only
                stack.append(x)
                rec('on', x=x)
                while stack and stack[-1] == popped[j]:
                    gone = stack[-1]                             # display only
                    stack.pop()
                    j += 1
                    st['j'] = j                                  # display only
                    rec('off', x=gone)
                if stack:                                        # display only
                    rec('wait', x=x, last=i == len(pushed) - 1)

            try:                                                 # so the last step is tied to the return line
                return not stack
            finally:
                rec('done', ok=not stack)

    assert Solution().validateStackSequences(list(pushed), list(popped)) == by_every_mix(pushed, popped)
    return events


def words(e, popped, note):
    kind, j, stack = e['kind'], e['j'], e['stack']
    if kind == 'start':
        return f"The first number that has to come off is {popped[0]}. So far, the stack is empty.", note or "We play the moves on a real stack, and see whether it works out.", KEY
    if kind == 'done':
        if e['ok']:
            return "The stack is empty, and every number has come off in the right order. The answer is true.", note or "Each number went on once and came off once.", END
        n = len(stack)
        return f"{n} number{'s are' if n > 1 else ' is'} stuck on the stack. The answer is false.", note, END
    if kind == 'on':
        return f"We put the {e['x']} on the stack.", note, 1.1
    if kind == 'off':
        nxt = f"Next is the {popped[j]}." if j < len(popped) else "That was the last one."
        return f"The {e['x']} is on top, and it's the next one. So it comes off right away. {nxt}", note, KEY if note else 1.8
    if e['last']:
        return f"We need the {popped[j]}, but the {stack[-1]} is on top, and there's nothing left to put on.", note or f"The {popped[j]} is covered, and no move can change that.", KEY
    return f"We need the {popped[j]}, but the {stack[-1]} is on top. All we can do is put on the next number.", note, KEY if note else STEP


def build(case, subtitle, notes=None):
    pushed, popped = case
    n = len(pushed)
    sc = Scene('#946 Validate Stack Sequences: play it through', subtitle, height=560, side_width=230)
    notes = notes or {}
    legend = [(ACTIVE, 'just put on'), (style('window')[1], 'on the stack'), (style('good')[1], 'came off'), (style('bad')[1], 'stuck')]
    for e in trace(pushed, popped):
        kind, i, j, stack = e['kind'], e['i'], e['j'], e['stack']
        note = notes.get(kind) or notes.get((kind, e.get('x')))
        stuck = kind == 'done' and not e['ok']
        cells = {k: 'plain' if i is None or k > i else 'bad' if stuck and x in stack else 'window' if x in stack else 'muted' for k, x in enumerate(pushed)}
        if kind == 'on':
            cells[i] = 'active'
        marks = {k: 'good' if k < j else 'plain' for k in range(n)}
        if (kind == 'wait' and e['last']) or stuck:
            marks[j] = 'bad'
        items = [(str(x), 'active' if kind == 'on' and k == len(stack) - 1 else 'bad' if stuck else 'window') for k, x in enumerate(stack)]
        cap, sub, hold = words(e, popped, note or '')
        sc.frame([ArrayView(pushed, cells, title='pushed', cell=66, indices=False),
                  ArrayView(popped, marks, {'next': j} if j < n else {}, title='popped', cell=66, indices=False)], cap, sub, hold, legend=legend,
                 side=StackView(items, 'Stack', note='top is what comes off', empty='(empty)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_every_mix(*case) == one_per_step(*case) == only_the_first(*case) == want
    assert by_every_mix(*HARD_IF) is True and one_per_step(*HARD_IF) is False
    assert by_every_mix(*HARD_FIRST) is False and only_the_first(*HARD_FIRST) is True
    return [
        (build(HARD_IF, 'Hard example: popped = [3,2,5,4,1]. Two come off in a row in the middle. Answer: true.', NOTES_IF),
         "Take off at most one number after each push, and clean up at the end. That passes both of LeetCode's examples. Here, two numbers have to come off "
         "in a row before the next one goes on. You'd return false. The right answer is true."),
        (build(HARD_FIRST, 'Hard example: popped = [2,5,3,4,1]. The trouble starts later. Answer: false.', NOTES_FIRST),
         "Check only that the numbers below the first one come off newest first. That passes both of LeetCode's examples. Here, the first one is fine, and "
         "the problem comes with the second. You'd return true. The right answer is false."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: pushed = [1,2,3,4,5], popped = [4,5,3,2,1]', NOTES_MAIN)
    finish(sc, 946, "Watch what's on top of the stack, and which number has to come off next. There's never more than one possible move.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
