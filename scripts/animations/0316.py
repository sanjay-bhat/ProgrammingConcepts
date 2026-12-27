#!/usr/bin/env python3
"""#316 Remove Duplicate Letters: a larger letter may step back if it comes again later.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import permutations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 'cbacdcbc'                                                # LeetCode example 2
SAMPLES = [('bcabc', 'abc'), (MAIN, 'acdb')]
# Notes are keyed by (kind of step, position of the letter), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    ('out', 1): "Crossing it out costs us nothing, because we can write down a later c.",
    ('stay', 6): "Without it, the d would be missing in the result. So the b has to go behind it.",
}

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# 1) The check for "already there" comes after the loop that takes letters off.
HARD_LATE = 'acdced'
NOTES_LATE = {
    ('skip', 3): "It's tempting to cross out the d first, because it's larger than c and comes again. But this c doesn't need any room.",
    ('keep', 4): "The d still stands before the e. If it had been crossed out, it could only come back behind the e.",
    'done': "Cross out the d for a c that's already there, and you'd return aced. That comes after acde in a dictionary.",
}
# 2) Asking whether there's more than one copy, not whether another one is still to come.
HARD_COUNT = 'bcbacd'
NOTES_COUNT = {
    ('out', 3): "There's another c at position 4, so this one may go.",
    ('stay', 3): "The string has two b's, but both are behind us. It's not how many there are that counts, but whether one is still to come.",
    'done': "Ask only whether there's more than one copy, and the b gets lost. You'd return acd, with a letter missing.",
}


def by_every_order(s):
    """The slow, certain answer: every order of the letters, in dictionary order. The first one that fits."""
    def fits(p):
        rest = iter(s)
        return all(c in rest for c in p)
    return next(''.join(p) for p in permutations(sorted(set(s))) if fits(p))


def skip_too_late(s):
    """First attempt 1: take letters off first, and check only then whether c is already there."""
    last = {c: i for i, c in enumerate(s)}
    kept = []
    for i, c in enumerate(s):
        while kept and kept[-1] > c and last[kept[-1]] > i:
            kept.pop()
        if c not in kept:
            kept.append(c)
    return ''.join(kept)


def more_than_one(s):
    """First attempt 2: a letter may go if the string has more than one copy of it."""
    kept = []
    for c in s:
        if c in kept:
            continue
        while kept and kept[-1] > c and s.count(kept[-1]) > 1:
            kept.pop()
        kept.append(c)
    return ''.join(kept)


def trace(s):
    events = []
    st = dict(i=None, kept=[], last=None)

    def rec(kind, **kw):
        events.append({**st, 'kept': list(st['kept']), 'kind': kind, **kw})

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def removeDuplicateLetters(self, s: str) -> str:
            rec('start')
            last = {c: i for i, c in enumerate(s)}
            st['last'] = last                                    # display only
            rec('last')

            kept = []
            used = set()
            st['kept'] = kept                                    # display only

            for i, c in enumerate(s):
                st['i'] = i                                      # display only
                rec('look')
                if c in used:
                    rec('skip')
                    continue
                while kept and kept[-1] > c and last[kept[-1]] > i:
                    gone = kept[-1]                              # display only
                    used.remove(kept.pop())
                    rec('out', gone=gone)
                if kept and kept[-1] > c:                        # display only
                    rec('stay')
                kept.append(c)
                used.add(c)
                rec('keep')
            st['i'] = None                                       # display only
            try:                                                 # so the last step is tied to the return line
                return ''.join(kept)
            finally:
                rec('done')

    assert Solution().removeDuplicateLetters(s) == by_every_order(s)
    return events


def words(e, s, note):
    kind, i, kept = e['kind'], e['i'], e['kept']
    if kind == 'start':
        return "Each letter has to stay exactly once. We want the result that comes first in a dictionary.", note or "So small letters should be as far to the front as possible.", KEY
    if kind == 'last':
        return "First, we mark where each letter comes for the last time.", note or "Before that place, we can still give a letter up. After it, we can't.", KEY
    if kind == 'done':
        return f"That was the last letter. The result is {''.join(kept)}.", note or "Every letter is there once, and no other result comes earlier in a dictionary.", END
    c = s[i]
    if kind == 'look':
        if not kept:
            return f"The first letter is {c}. We haven't written down anything yet.", note, 1.2
        return f"The next letter is {c}. The last one we've kept is {kept[-1]}.", note, 1.1
    if kind == 'skip':
        return f"We already have {c}, so we skip this copy.", note, KEY if note else STEP
    if kind == 'out':
        return f"{e['gone']} is larger than {c}, and another {e['gone']} comes later. So we cross it out for now.", note, KEY if note else 1.8
    if kind == 'stay':
        return f"{kept[-1]} is larger than {c}, but there's no other {kept[-1]} later. So it has to stay.", note, KEY if note else 1.8
    if len(kept) == 1:
        return f"Nothing is in front of {c} now. We write it down first.", note, KEY if note else STEP
    why = f"{kept[-2]} is smaller, so it stays. " if kept[-2] < c else ''
    return f"{why}We write down {c} behind the {kept[-2]}.", note, KEY if note else STEP


def build(s, subtitle, notes=None):
    n, slots = len(s), len(set(s))
    sc = Scene('#316 Remove Duplicate Letters: who comes again?', subtitle, height=540)
    notes = notes or {}
    legend = [(ACTIVE, 'this letter'), (style('window')[1], 'kept'), (style('bad')[1], 'crossed out'), (style('gold')[1], 'last copy')]
    for e in trace(s):
        kind, i, kept, last = e['kind'], e['i'], e['kept'], e['last'] or {}
        note = notes.get(kind) or notes.get((kind, i))
        top = {j: 'gold' for j in last.values()}
        top.update({j: 'muted' for j in range(n if kind == 'done' else i or 0)})
        if i is not None:
            top[i] = 'active'
        row = kept + [None] * (slots - len(kept))
        marks = {j: 'window' if j < len(kept) else 'muted' for j in range(slots)}
        if kind == 'keep':
            marks[len(kept) - 1] = 'active'
        if kind == 'skip':
            marks[kept.index(s[i])] = 'good'
        if kind == 'out':
            row[len(kept)], marks[len(kept)] = e['gone'], 'bad'
        if kind == 'done':
            marks = {j: 'good' for j in range(slots)}
        cap, sub, hold = words(e, s, note or '')
        sc.frame([ArrayView(list(s), top, title='s   ', cell=66, subs={j: 'last' for j in last.values()}),
                  ArrayView(row, marks, title='kept', cell=66, indices=False)], cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert by_every_order(s) == skip_too_late(s) == more_than_one(s) == want
    assert by_every_order(HARD_LATE) == 'acde' and skip_too_late(HARD_LATE) == 'aced'
    assert by_every_order(HARD_COUNT) == 'bacd' and more_than_one(HARD_COUNT) == 'acd'
    return [
        (build(HARD_LATE, 'Hard example: s = "acdced". A letter that\'s already there. Answer: "acde".', NOTES_LATE),
         "Cross out the larger letters first, and check only then whether the new letter is already there. That passes both of LeetCode's examples. Here, "
         "the d would leave for a c that nobody needs. You'd return aced. The right answer is acde."),
        (build(HARD_COUNT, 'Hard example: s = "bcbacd". Two copies of b, but both come before the a. Answer: "bacd".', NOTES_COUNT),
         "Let a letter go if the string has more than one copy of it. That passes both of LeetCode's examples. Here, both copies of b are over when the a "
         "comes, and the b gets lost. You'd return acd. The right answer is bacd."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: s = "cbacdcbc"', NOTES_MAIN)
    finish(sc, 316, "Watch the c and the d: the c may go, because it comes again. The d may not, because it's the last one.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
