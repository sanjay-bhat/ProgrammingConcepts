#!/usr/bin/env python3
"""#702 Search in a Sorted Array of Unknown Size: double until it's far enough, then halve.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

FAR = 2 ** 31 - 1                                             # what the reader says past the end
SECRET = ([-1, 0, 3, 5, 9, 12], 9)                            # LeetCode example 1
SAMPLES = [(SECRET, 4), (([-1, 0, 3, 5, 9, 12], 2), -1)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, position) or by kind, replace the second caption line and hold the frame.
# 1) Giving up as soon as a jump lands past the end.
HARD_PAST = ([-7, -2, 1, 4, 6, 8], 8)
NOTES_PAST = {
    ('stop', 8): "Nothing there, but that doesn't mean the target is missing. We haven't looked between 4 and 8.",
    ('large', 6): "Past the end again. Infinity is larger than the target, so go left. No special rule needed.",
    'done': "Give up when a jump lands past the end, and you'd return -1, although the 8 is in position 5.",
}
# 2) Starting the second part right behind the last fence, although nobody has looked at position 0.
HARD_FIRST = ([-4, 0, 5, 6, 9, 11, 15, 20], -4)
NOTES_FIRST = {
    ('stop', 1): "One jump was enough. But we've never looked at position 0, so it has to stay in the range.",
    'done': "Search from 1 on, because position 0 seems to be behind you, and you'd return -1.",
}


class ArrayReader:
    """LeetCode's reader: one value at a time, and a huge number past the end."""

    def __init__(self, secret):
        self.secret = secret

    def get(self, index):
        assert index >= 0
        return self.secret[index] if index < len(self.secret) else FAR


def look_up(secret, target):
    """The definition, with the whole array in view."""
    return secret.index(target) if target in secret else -1


def halve(reader, target, lo, hi):
    while lo <= hi:
        mid = (lo + hi) // 2
        val = reader.get(mid)
        if val == target:
            return mid
        lo, hi = (mid + 1, hi) if val < target else (lo, mid - 1)
    return -1


def give_up_past_the_end(secret, target):
    """The first attempt that returns -1 when a jump lands past the end."""
    reader, lo, hi = ArrayReader(secret), 0, 1
    while reader.get(hi) < target:
        lo, hi = hi, hi * 2
        if reader.get(hi) == FAR:
            return -1
    return halve(reader, target, lo, hi)


def skip_the_fence(secret, target):
    """The first attempt that starts right behind the last jump, because that one was too small."""
    reader, hi = ArrayReader(secret), 1
    while reader.get(hi) < target:
        hi *= 2
    return halve(reader, target, hi // 2 + 1, hi)


def trace(secret, target):
    events, reads = [], []

    def rec(kind, lo, hi, at=None, inside=None):
        events.append(dict(kind=kind, lo=lo, hi=hi, at=at, inside=inside or (lo, hi), reads=list(reads)))

    class Watched(ArrayReader):
        def get(self, index):
            reads.append((index, super().get(index)))           # display only
            return reads[-1][1]

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def search(self, reader, target: int) -> int:
            lo, hi = 0, 1
            rec('start', lo, hi)
            while reader.get(hi) < target:
                rec('jump', lo, hi, hi)
                lo, hi = hi, hi * 2
            rec('stop', lo, hi, hi)
            while lo <= hi:
                mid = lo + (hi - lo) // 2
                val = reader.get(mid)
                rec('middle', lo, hi, mid)
                was = (lo, hi)                                  # display only
                if val == target:
                    try:                                        # so the step is tied to the return line
                        return mid
                    finally:
                        rec('done', lo, hi, mid)
                if val < target:
                    lo = mid + 1
                    rec('small', lo, hi, mid, was)
                else:
                    hi = mid - 1
                    rec('large', lo, hi, mid, was)
            try:
                return -1
            finally:
                rec('done', lo, hi)

    assert Solution().search(Watched(secret), target) == look_up(secret, target)
    return events


def words(e, target, notes):
    kind, lo, hi, at = e['kind'], e['lo'], e['hi'], e['at']
    note = (notes or {}).get(kind if kind == 'done' else (kind, at))
    val = dict(e['reads']).get(at)
    says = 'infinity, because that\'s past the end' if val == FAR else val
    if kind == 'start':
        return (f"We can't see the array, and nobody tells us where it ends. Where is the {target}?",
                "We can only ask for one position at a time. For a binary search, we first need a right end.", STEP)
    if kind == 'jump':
        return (f"Position {at} says {says}. That's less than {target}, so the target is further right.",
                f"Jump twice as far, to position {at * 2}.", STEP)
    if kind == 'stop':
        first = f"Position {at} says {says}. That isn't less than {target}, so we stop jumping."
        return first, note or f"Now we have two ends. If the {target} is there at all, it's between position {lo} and {hi}.", KEY
    if kind == 'middle':
        ask = f"The middle of {lo} and {hi} is {at}." if lo < hi else f"So we ask for position {at}."
        return f"{ask} It says {says}.", "From here on, it's a normal binary search.", 1.1
    if kind in ('small', 'large'):
        side = 'right' if kind == 'small' else 'left'
        left = f"What's left goes from {lo} to {hi}." if lo < hi else f"Only position {lo} is left." if lo == hi else "Nothing is left."
        return f"That's {'less' if kind == 'small' else 'more'} than {target}, so go {side}.", note or left, KEY if note else 1.1
    if at is None:
        return f"The {target} isn't in the array, so the answer is -1.", note or "We never found out how long it is, and we didn't need to.", END
    return (f"That's our target. The answer is {at}, after {len(e['reads'])} reads.",
            note or "We never found out how long the array is, and we didn't need to.", END)


def build(problem, subtitle, notes=None):
    secret, target = problem
    events = trace(secret, target)
    size = max(8, max(p for p, _ in events[-1]['reads']) + 2)
    show = lambda v: '∞' if v == FAR else v
    sc = Scene('#702 Search in a Sorted Array of Unknown Size', subtitle, side_width=230)
    legend = [(ACTIVE, 'looking here'), (style('window')[1], 'the target can be here'), (style('muted')[1], 'ruled out')]
    for e in events:
        kind, lo, hi, at, known = e['kind'], e['lo'], e['hi'], e['at'], dict(e['reads'])
        st = {}
        for i in range(size):
            if kind == 'done':
                st[i] = 'good' if i == at else 'muted'
            elif i == at and kind in ('jump', 'stop', 'middle'):
                st[i] = 'active'
            elif kind == 'start':
                st[i] = 'plain'
            elif kind == 'jump':
                st[i] = 'muted' if i in known or 0 < i < at else 'plain'
            else:
                st[i] = 'window' if lo <= i <= hi else 'muted'
        ends = {'hi': hi} if kind in ('start', 'jump') else {'lo': lo, 'hi': hi} if kind != 'done' and lo <= hi else {}
        if kind == 'middle':
            ends['mid'] = at
        cap, sub, hold = words(e, target, notes)
        rows = [(f'position {p}', show(v), *(['active'] if k == len(e['reads']) - 1 and kind != 'done' else ['good'] if kind == 'done' and p == at and k == len(e['reads']) - 1 else []))
                for k, (p, v) in enumerate(e['reads'])]
        sc.frame([TextView(['the hidden array (? = not looked at yet)'], size=15),
                  ArrayView([show(known[i]) if i in known else '?' for i in range(size)], styles=st, pointers=ends,
                            window=(lo, hi) if kind not in ('start', 'jump', 'done') else None, cell=min(62, 560 // size - 6))],
                 cap, sub, hold, side=MapView(rows, 'What we asked', headers=('', 'answer'), empty='(nothing yet)'),
                 counters={'reads': len(e['reads']), 'target': target}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for args, want in SAMPLES:                                 # both first attempts pass both samples
        assert look_up(*args) == give_up_past_the_end(*args) == skip_the_fence(*args) == want
    assert look_up(*HARD_PAST) == 5 and give_up_past_the_end(*HARD_PAST) == -1
    assert look_up(*HARD_FIRST) == 0 and skip_the_fence(*HARD_FIRST) == -1
    return [
        (build(HARD_PAST, 'Find the 8. Hard example: the last jump lands past the end.', NOTES_PAST),
         "The last jump goes past the end, but the target is in the gap before it. Giving up there passes both samples, but here it "
         "gives -1. The answer is 5."),
        (build(HARD_FIRST, 'Find the -4. Hard example: the target is the very first value.', NOTES_FIRST),
         "The first jump goes to position 1, so nobody has looked at position 0. Starting the search right behind the last jump that was "
         "too small, at position 1 here, passes both samples and gives -1. The answer is 0."),
    ]


def main():
    args = cli()
    sc = build(SECRET, 'Find the 9 in a sorted array that we can\'t see. (It\'s [-1,0,3,5,9,12], but the code doesn\'t know that.)')
    finish(sc, 702, "Watch position 4: the 9 there isn't less than the target, so now there's a right end, and a binary search can start.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
