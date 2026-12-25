#!/usr/bin/env python3
"""#1404 Steps to Reduce a Binary Number to One: scan from the right, and remember the carry.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The real number is worked out next to it, step by step, to
show that the scan counts the same steps.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = '1101'                                                    # LeetCode example 1
SAMPLES = [(MAIN, 6), ('10', 1), ('1', 0)]
WIDE = 11                                                        # bits per line in the picture

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by the index of a bit, or by 'start' / 'done', and hold the frame.
# 1) A carry that only changes the next bit.
HARD_RUN = '101111'
NOTES_RUN = {
    'start': "Four 1s in a row at the end. Adding 1 will turn all of them over, and not only the next one.",
    4: "If you just write a 1 here, nothing changes, because it's a 1 already. But the carry has to go on.",
    'done': "Let the carry change only the next bit, and each 1 would cost two steps. You'd return 10.",
}
# 2) Python's / instead of //.
HARD_FLOAT = '1' + '0' * 53 + '1'
NOTES_FLOAT = {
    'start': "55 bits: a one, then 53 zeros, then a one. That's 2 to the power of 54, plus 1.",
    53: "A decimal number in Python only has 53 exact bits. So the 1 at the end got lost in the first halving.",
    'done': "Halve with a single slash in Python, and you'd return 55. No error, just the wrong number.",
}


def by_steps(s):
    """The slow, certain answer: do every step with a whole number of any size. Returns all numbers on the way."""
    way = [int(s, 2)]
    while way[-1] > 1:
        way.append(way[-1] // 2 if way[-1] % 2 == 0 else way[-1] + 1)
    return way


def only_the_next(s):
    """First attempt 1: after an odd bit, write a 1 into the next bit, and don't look if there was one."""
    bits, steps = list(s), 0
    while len(bits) > 1:
        if bits.pop() == '1':
            steps, bits[-1] = steps + 2, '1'
        else:
            steps += 1
    return steps


def with_slash(s):
    """First attempt 2: a real number, but halved with / (so it becomes a decimal number)."""
    n, steps = int(s, 2), 0
    while n > 1:
        n = n / 2 if n % 2 == 0 else n + 1
        steps += 1
    return steps


def trace(s):
    events, way = [], by_steps(s)

    def rec(kind, steps, carry, **kw):
        events.append(dict(kind=kind, steps=steps, carry=carry, way=way[:steps + 1], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numSteps(self, s: str) -> int:
            steps = 0
            carry = 0
            rec('start', steps, carry)
            for i in range(len(s) - 1, 0, -1):
                had = carry
                bit = int(s[i]) + carry
                if bit % 2 == 1:
                    steps += 2
                    carry = 1
                    rec('odd', steps, carry, i=i, had=had)
                else:
                    steps += 1
                    rec('even', steps, carry, i=i, had=had)
            try:                                                 # so the step is tied to the return line
                return steps + carry
            finally:
                rec('done', steps + carry, carry)

    assert Solution().numSteps(s) == len(way) - 1
    return events


def words(e, s, note, seen):
    k = e['kind']
    if k == 'start':
        return f"How many steps from {f'{e['way'][0]:,}' if len(s) > 20 else e['way'][0]} down to 1?", note or "In binary, the last bit says if a number is odd or even. So we go from right to left.", KEY
    if k == 'done':
        if e['carry']:
            return f"The first bit is a 1, and there's a carry. That's one zero in binary, so halve once more: {e['steps']} steps.", note or "If there were no carry here, we'd be at 1 already.", END
        return f"Only the first 1 is left. That's {e['steps']} steps.", note, END
    i, b, had = e['i'], s[e['i']], e['had']
    first = (k, b, had) not in seen
    seen.add((k, b, had))
    if k == 'odd' and not had:
        return "The bit is 1, so the number is odd. Add 1, then halve: two steps.", note or "Adding 1 to a 1 gives 0 and a carry. The bit is gone, but the carry isn't.", KEY
    if k == 'odd':
        return "The bit is 0, but with the carry it's 1. Odd again: two steps.", note or ("We add 1 once more, so there's a new carry." if first else ''), KEY if note else 2.2 if first else 0.5
    if had:
        return "The bit is 1, and with the carry that's 2. Even: just one step.", note or ("2 is one zero in binary. So the carry goes on to the next bit." if first else ''), KEY if first or note else 1.3
    return "The bit is 0 and there's no carry. Even: one step.", note, KEY if note else 1.4


def build(s, subtitle, notes=None):
    n = len(s)
    sc = Scene('#1404 Steps to One: scan from the right, remember the carry', subtitle)
    legend = [(ACTIVE, 'this bit'), (style('gold')[1], 'carry goes here'), (style('muted')[1], 'cut off')]
    wide, seen = min(n, WIDE), set()
    lines = (n + wide - 1) // wide
    for e in trace(s):
        k = e['kind']
        i = e.get('i', n if k == 'start' else 0)
        marks = {divmod(j, wide): 'muted' for j in range(i, n)} if k != 'start' else {}
        if k in ('odd', 'even'):
            marks[divmod(i, wide)] = 'active'
            if e['carry']:
                marks[divmod(i - 1, wide)] = 'gold'
        elif k == 'done':
            marks[0, 0] = 'good'
        bits = [[s[r * wide + c] if r * wide + c < n else None for c in range(wide)] for r in range(lines)]
        way = [f'{x:,}' if n > 20 else str(x) for x in e['way']]
        cap, sub, hold = words(e, s, (notes or {}).get(e.get('i', k), ''), seen)
        views = [DPTableView(bits, styles=marks, max_cell=62 if n < 8 else 46, font=22, gap=6),
                 ChipsView([(x, 'good' if j == len(way) - 1 else 'plain') for j, x in enumerate(way)] if n <= 20 else [(way[-1], 'good')], title='The number itself' if n <= 20 else 'The number is now', size=17)]
        sc.frame(views, cap, sub, hold, counters={'carry': e['carry'], 'steps': e['steps']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert only_the_next(s) == with_slash(s) == want
    assert len(by_steps(HARD_RUN)) - 1 == 8 and only_the_next(HARD_RUN) == 10
    assert len(by_steps(HARD_FLOAT)) - 1 == 109 and with_slash(HARD_FLOAT) == 55
    return [
        (build(HARD_RUN, 'Hard example: s = "101111", that\'s 47. Answer: 8.', NOTES_RUN),
         "After an odd bit, write a 1 into the next bit and go on. That passes all three of LeetCode's examples, even 1101, because two mistakes cancel each other there. "
         "Here, it returns 10 instead of 8. If the next bit is a 1 already, the carry has to move on."),
        (build(HARD_FLOAT, 'Hard example: s = "1" + "0" * 53 + "1", 55 bits. Answer: 109.', NOTES_FLOAT),
         "In Python, turn the string into a number and do the steps for real, with n / 2. That passes LeetCode's examples too. But a single slash gives a decimal number, "
         "and it only has 53 exact bits. Here, you'd return 55 instead of 109. With a double slash, it works."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: s = "1101", that\'s 13')
    finish(sc, 1404, "Watch the third step. A 1 with a carry is even, so it only costs one step. But the carry doesn't disappear, it moves on.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
