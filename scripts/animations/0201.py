#!/usr/bin/env python3
"""#201 Bitwise AND of Numbers Range: drop the last bit of both ends until they match.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

RANGE = (5, 7)                                        # LeetCode example 1: 4
SAMPLES = [((5, 7), 4), ((0, 0), 0), ((1, 2147483647), 0)]

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# Notes are keyed by (kind, shifts so far), replace the second caption line and hold the frame.
# 1) Working from how far apart the ends are: 23 and 24 are neighbours, but a carry changes 4 bits.
HARD_CARRY = (23, 24)
NOTES_CARRY = {
    'start': "The two numbers are only one apart. It's tempting to say that only the last bit can change.",
    ('drop', 1): "They're still different. Adding 1 to 23 made a carry run all the way up to the bit worth 8.",
    ('check', 3): "Three bits have gone, and one difference is left, right at the top of the carry.",
    'done': "Drop one bit because the numbers are one apart, and you'd return 22.",
}
# 2) ANDing every number but stopping at 0: bit 30 is on in the whole range, so 0 never comes.
HARD_WIDE = (1073741824, 2147483647)
NOTES_WIDE = {
    'start': "There are over a billion numbers in this range, and every one of them has bit 30 switched on.",
    ('drop', 30): "Thirty shifts, however many numbers there are in between.",
    'done': "A loop that ANDs every number and stops at 0 never gets to stop here. It would need a billion steps.",
}


def plain_solution(left, right):
    """The notebook's solution, to cross-check the traced run."""
    shift = 0
    while left != right:
        left >>= 1
        right >>= 1
        shift += 1
    return left << shift


def by_distance(left, right):
    """First attempt 1: clear as many low bits as it takes to write right - left."""
    k = (right - left).bit_length()
    return left >> k << k


def and_until_zero(left, right, limit=100_000):
    """First attempt 2: AND every number, stopping early at 0. None = still running after `limit` steps."""
    result = left
    for step, x in enumerate(range(left, right + 1)):
        if step == limit:
            return None
        result &= x
        if result == 0:
            break
    return result


def trace(left, right):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def rangeBitwiseAnd(self, left: int, right: int) -> int:
            shift = 0
            rec('start', left=left, right=right, shift=shift)
            while left != right:
                rec('check', left=left, right=right, shift=shift)
                left >>= 1
                right >>= 1
                shift += 1
                rec('drop', left=left, right=right, shift=shift)
            rec('equal', left=left, right=right, shift=shift)
            try:                                           # so the step is tied to the return line
                return left << shift
            finally:
                rec('done', left=left, right=right, shift=shift, answer=left << shift)

    assert Solution().rangeBitwiseAnd(left, right) == plain_solution(left, right)
    return events


def build(left, right, bits, subtitle, notes=None, middle=()):
    """bits: columns to draw, highest first; a (hi, lo) pair folds a run where each number has one repeated digit."""
    sc = Scene('#201 Bitwise AND of a Range: keep the shared front', subtitle, side_width=250)
    legend = [(style('window')[1], 'still being compared'), (ACTIVE, 'just dropped'), (style('muted')[1], 'dropped'), (style('good')[1], 'survives')]
    span = [b if isinstance(b, tuple) else (b, b) for b in bits]
    rows = [left, *middle, right]
    digit = lambda x, b: x >> b & 1
    for hi, lo in span:
        assert all(digit(x, b) == digit(x, lo) for x in rows for b in range(lo, hi + 1))
    names = [f'{hi}-{lo}' if hi != lo else str(lo) for hi, lo in span]
    own = notes is None
    notes = notes or {}
    for e in trace(left, right):
        k, s = e['kind'], e['shift']
        inside = next(((hi, lo) for hi, lo in span if hi != lo and lo < s <= hi), None)
        if k in ('check', 'drop') and inside:
            continue                                      # one frame stands for the whole folded run
        fold = next(((hi, lo) for hi, lo in span if hi != lo and k == 'drop' and s == hi + 1), None)
        gone = [c for c, (hi, lo) in enumerate(span) if lo < s]
        st = {}
        for r in range(len(rows)):
            for c in range(len(span)):
                st[(r, c)] = 'muted' if c in gone else 'window' if r in (0, len(rows) - 1) else 'plain'
        cols = [[digit(x, lo) for hi, lo in span] for x in rows]
        labels = [f'left {left}'] + [str(x) for x in middle] + [f'right {right}']
        if left > 99999:
            labels = ['left'] + ['right']
        note, hold, sub = notes.get('start' if k == 'start' else 'done' if k == 'done' else (k, s)), STEP, ''
        if k == 'start':
            cap = f"Write {left} and {right} in binary. A bit survives only if it's 1 in every number from one to the other."
            sub = "Look for the front part that both ends share."
        elif k == 'check':
            cap = f"{e['left']} and {e['right']} are different, so there's still a bit that changes somewhere in the range."
            if left > 99999:
                cap = "The two are different, so there's still a bit that changes somewhere in the range."
            hold = 1.1
        elif k == 'drop':
            for r in range(len(rows)):
                st[(r, len(span) - len(gone))] = 'active'
            if fold:
                cap = f"The next {fold[0] - fold[1] + 1} shifts all go the same way: 0 on the left, 1 on the right. Drop them all."
            else:
                a, b = digit(left, s - 1), digit(right, s - 1)
                cap = (f"Drop the last bit of both. It was {a} in both of them, but it still has to go." if a == b
                       else f"Drop the last bit of both. It was {a} in one and {b} in the other.")
            if own and s == 1:
                sub = "Both ends have a 1 here, but the 6 in between has a 0. That's enough to lose the bit."
                hold = KEY
            elif own:
                sub = "Now nothing is left but the front part."
        elif k == 'equal':
            cap = f"Both are {e['left']} now, so the loop stops. This is the front part they share."
            sub = f"We dropped {s} bits to get here."
        else:
            cap = f"Put {s} zeros back on the end: {e['left']} becomes {e['answer']}."
            sub, hold = "The dropped bits come back as zeros, because each was 0 somewhere in the range.", END
            cols.append([digit(e['answer'], lo) for hi, lo in span])
            labels.append('answer')
            for c in range(len(span)):
                st[(len(rows), c)] = 'gold' if c in gone else 'good'
        if note:
            sub, hold = note, END if k == 'done' else KEY
        side = [('left', e['left'], 'window'), ('right', e['right'], 'window'), ('shift', s, 'active' if k == 'drop' else None)]
        if k == 'done':
            side.append((f'{e["left"]} << {s}', e['answer'], 'good'))
        sc.frame(DPTableView(cols, row_labels=labels, col_labels=names, styles=st, max_cell=74), cap, sub, hold,
                 side=MapView(side, 'Variables', headers=('name', 'value')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for (a, b), want in SAMPLES:                               # both shortcuts pass all three samples
        assert plain_solution(a, b) == by_distance(a, b) == and_until_zero(a, b) == want
    assert plain_solution(*HARD_CARRY) == 16 and by_distance(*HARD_CARRY) == 22
    assert plain_solution(*HARD_WIDE) == 1073741824 and and_until_zero(*HARD_WIDE) is None
    return [
        (build(*HARD_CARRY, [4, 3, 2, 1, 0], 'Hard example: left = 23, right = 24. Neighbours, but four bits change. Answer 16.', NOTES_CARRY),
         "23 and 24 are only one apart, but going from one to the other changes four bits. Deciding how many bits to clear from "
         "the distance passes all three samples and gives 22 here. The answer is 16."),
        (build(*HARD_WIDE, [30, (29, 2), 1, 0], 'Hard example: left = 1073741824, right = 2147483647. Bits 29 to 2 share a column. Answer 1073741824.', NOTES_WIDE),
         "Over a billion numbers, all with bit 30 on. ANDing every number and stopping at 0 is quick on all three samples, but here "
         "0 never comes and it needs a billion steps. Shifting needs 30."),
    ]


def main():
    args = cli()
    sc = build(*RANGE, [3, 2, 1, 0], 'left = 5, right = 7. AND every number from 5 to 7.', middle=(6,))
    finish(sc, 201, "Watch the last bit: 5 and 7 both have a 1 there, and it's still lost, because the 6 in between has a 0.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
