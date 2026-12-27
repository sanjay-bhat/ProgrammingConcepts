#!/usr/bin/env python3
"""#402 Remove K Digits: a smaller digit pushes out the larger ones that stand right before it.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('1432219', 3)                                            # LeetCode example 1
SAMPLES = [(MAIN, '1219'), (('10200', 1), '200'), (('10', 2), '0')]
# Notes are keyed by (kind of step, position of the digit, digit removed), (kind, position) or the kind alone, and hold the frame.
NOTES_MAIN = {
    ('out', 2, '4'): "A 3 in second place beats a 4 in second place, whatever comes after it.",
    ('keep', 4): "Equal digits both stay. Removing one wouldn't make the front any smaller.",
}

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# 1) `if` in place of `while`: a digit pushes out only one other.
HARD_IF = ('235617', 3)
NOTES_IF = {
    'start': "Up to the 6, the digits only go up, so they all look fine. Then a 1 comes.",
    ('out', 4, '5'): "With an if in place of the while, only the 6 would've gone. But the 5 stands in the way of the 1, too.",
    ('out', 4, '3'): "That was the last removal. The 2 is larger than 1 as well, but it has to stay.",
    'done': "Push out only one digit per step, and you'd keep 2, 3, 5 and return 235.",
}
# 2) Forgetting the removals that are left after the last digit.
HARD_REST = ('112358', 3)
NOTES_REST = {
    'start': "Here, no digit is followed by a smaller one. So nothing gets pushed out on the way.",
    ('keep', 1): "It's equal, not smaller. If equal digits were pushed out, you'd lose a 1 here.",
    'cut': "The digits never go down here, so the largest ones are at the end. That's why it's the end that gets cut.",
    'done': "Forget the cut, and you'd return all six digits, although three had to go.",
}


def by_every_choice(num, k):
    """The slow, certain answer: try every choice of digits to keep."""
    return str(min(int(''.join(c) or '0') for c in combinations(num, len(num) - k)))


def one_per_step(num, k):
    """First attempt 1: `if` in place of `while`."""
    kept = []
    for digit in num:
        if k and kept and kept[-1] > digit:
            kept.pop()
            k -= 1
        kept.append(digit)
    if k:
        kept = kept[:-k]
    return ''.join(kept).lstrip('0') or '0'


def no_cut(num, k):
    """First attempt 2: the removals that are left get forgotten."""
    kept = []
    for digit in num:
        while k and kept and kept[-1] > digit:
            kept.pop()
            k -= 1
        kept.append(digit)
    return ''.join(kept).lstrip('0') or '0'


def trace(num, k):
    events = []
    st = dict(i=None)

    def rec(kind, kept, k, **kw):
        events.append(dict(kind=kind, i=st['i'], kept=list(kept), k=k, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def removeKdigits(self, num: str, k: int) -> str:
            kept = []
            rec('start', kept, k)

            i = -1                                               # display only
            for digit in num:
                i += 1                                           # display only
                st['i'] = i                                      # display only
                rec('look', kept, k)
                while k and kept and kept[-1] > digit:
                    gone = kept[-1]                              # display only
                    kept.pop()
                    k -= 1
                    rec('out', kept, k, gone=gone)
                kept.append(digit)
                rec('keep', kept, k)

            st['i'] = None                                       # display only
            if k:
                gone = kept[-k:]                                 # display only
                kept = kept[:-k]
                rec('cut', kept, 0, gone=gone)

            try:                                                 # so the last step is tied to the return line
                return ''.join(kept).lstrip('0') or '0'
            finally:
                rec('done', kept, 0, answer=''.join(kept).lstrip('0') or '0')

    assert Solution().removeKdigits(num, k) == by_every_choice(num, k)
    return events


def left(k):
    return 'No removals are left.' if k == 0 else f"{k} removal{'s are' if k > 1 else ' is'} left."


def words(e, num, note):
    kind, i, kept, k = e['kind'], e['i'], e['kept'], e['k']
    if kind == 'start':
        return (f"We have to remove {k} digits, and make the rest as small as possible.",
                note or "The result always has the same length. So the digits at the front decide.", KEY)
    if kind == 'done':
        zeros = "There are no zeros at the front, so this is the answer" if kept and kept[0] != '0' else "Without the zeros at the front, the answer is"
        return f"{zeros}: {e['answer']}.", note or "Each digit was added once, and removed at most once.", END
    if kind == 'cut':
        n = len(e['gone'])
        return f"That was the last digit, but {n} removal{'s are' if n > 1 else ' is'} left. So we cut {n} from the end.", note, KEY
    d = num[i]
    if kind == 'look':
        if not kept:
            return f"The first digit is {d}.", note, 1.0
        return f"The next digit is {d}. The last one we've kept is {kept[-1]}.", note, 1.2
    if kind == 'out':
        return f"The {e['gone']} is larger than {d}, so it goes, and the {d} can move forward. {left(k)}", note, KEY if note else 1.8
    if len(kept) == 1:
        why = "Nothing is in front of it."
    elif kept[-2] > d:
        why = f"The {kept[-2]} before it is larger, but no removals are left."
    elif kept[-2] == d:
        why = f"The {kept[-2]} before it is equal, so it stays."
    else:
        why = f"The {kept[-2]} before it is smaller, so it stays."
    return f"{why} We keep the {d}.", note, KEY if note else STEP


def build(case, subtitle, notes=None):
    num, k = case
    n = len(num)
    sc = Scene('#402 Remove K Digits: small digits to the front', subtitle, height=520)
    notes = notes or {}
    legend = [(ACTIVE, 'this digit'), (style('window')[1], 'kept'), (style('bad')[1], 'removed now')]
    size = 70
    for e in trace(num, k):
        kind, i, kept = e['kind'], e['i'], e['kept']
        note = notes.get((kind, i, e.get('gone'))) if kind == 'out' else notes.get(kind) or notes.get((kind, i))
        top = {j: 'muted' for j in range(n if kind in ('cut', 'done') else i or 0)}
        if i is not None:
            top[i] = 'active'
        row = kept + [None] * (n - len(kept))
        marks = {j: 'window' for j in range(len(kept))} | {j: 'muted' for j in range(len(kept), n)}
        if kind == 'keep':
            marks[len(kept) - 1] = 'active'
        if kind == 'out':
            row[len(kept)], marks[len(kept)] = e['gone'], 'bad'
        if kind == 'cut':
            for j, g in enumerate(e['gone'], len(kept)):
                row[j], marks[j] = g, 'bad'
        if kind == 'done':
            marks.update({j: 'good' for j in range(len(kept))})
        cap, sub, hold = words(e, num, note or '')
        sc.frame([ArrayView(list(num), top, title='num ', cell=size), ArrayView(row, marks, title='kept', cell=size, indices=False)],
                 cap, sub, hold, legend=legend, counters={'removals left': e['k']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_every_choice(*case) == one_per_step(*case) == no_cut(*case) == want
    assert by_every_choice(*HARD_IF) == '217' and one_per_step(*HARD_IF) == '235'
    assert by_every_choice(*HARD_REST) == '112' and no_cut(*HARD_REST) == '112358'
    return [
        (build(HARD_IF, 'Hard example: num = "235617", k = 3. One digit pushes out three. Answer: "217".', NOTES_IF),
         "Write if in place of while, so that each digit pushes out at most one other. That passes all three of LeetCode's examples. Here, "
         "the 1 has to push out three digits, and you'd return 235. The right answer is 217."),
        (build(HARD_REST, 'Hard example: num = "112358", k = 3. The digits never go down. Answer: "112".', NOTES_REST),
         "Remove a digit only when a smaller one follows, and stop there. That passes all three of LeetCode's examples. Here, no smaller one "
         "ever follows, and you'd return 112358. The right answer is 112."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: num = "1432219", k = 3', NOTES_MAIN)
    finish(sc, 402, "Watch the last kept digit whenever a smaller one arrives: it goes, and the smaller one moves forward.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
