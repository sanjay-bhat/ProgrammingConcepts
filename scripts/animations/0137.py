#!/usr/bin/env python3
"""#137 Single Number II: add up each binary column, keep the remainder mod 3.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. All 32 passes really run. Columns
that behave identically (the long run of high bits) are drawn as one column,
and build() asserts that they are identical.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

NUMS = [0, 1, 0, 1, 0, 1, 99]                    # LeetCode example 2
COLS = [(31, 7), 6, 5, 4, 3, 2, 1, 0]            # a pair is a run of identical columns

# Hard examples (interactive page only). Notes are keyed by (kind, lowest bit of the column),
# or by kind alone, and replace that frame's second caption line (held as a KEY moment).
# 1) The single number is negative. Python code without the last two lines passes both LeetCode
#    samples and returns 4294967292 here. Stopping at the highest bit of max(nums) returns 0.
HARD1 = ([-2, 1, -2, -4, 1, -2, 1], [31, (30, 3), 2, 1, 0], {
    'start': "Three of the values are negative, and a negative number has 1s all the way up to bit 31.",
    ('count', 0): "The biggest number in the list is 1, so code that stops at its highest bit would finish here and return 0.",
    ('count', 1): "The three copies of minus 2 fill this column with exactly three 1s, and they cancel.",
    ('set', 31): "In a 32-bit integer this is the sign bit. Python doesn't know that, so it sees a number above four billion.",
    'sign': "Code without this step passes both LeetCode samples and returns 4294967292 here.",
})
# 2) 3 * sum(different numbers) - sum(all) is twice the answer. That passes both samples, but
#    twice 1073741829 doesn't fit in a 32-bit int, so in C#, Java or Rust it wraps to -1073741819.
HARD2 = ([7, 7, 1073741829, 7], [31, 30, (29, 3), 2, 1, 0], {
    'start': "The arithmetic shortcut is three times the sum of the different numbers, minus the total, halved. Watch bit 30.",
    ('count', 0): "The three 7s and the single number all have this bit, so one of the four 1s survives.",
    ('count', 1): "Only the 7s have this bit. The single number has a 0 here, and the remainder says so.",
    ('set', 30): "This bit is worth over a billion. Doubling the number would push it into bit 31, which is the sign.",
    'done': "In 32-bit integers the shortcut computes twice this, overflows, and returns minus 1073741819.",
})


def trace(nums):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def singleNumber(self, nums: list[int]) -> int:
            result = 0
            rec('start', result=result)
            for bit in range(32):
                total = sum((n >> bit) & 1 for n in nums) % 3
                rec('count', bit=bit, total=total, result=result)
                if total:
                    result |= total << bit
                    rec('set', bit=bit, total=total, result=result)
            if result >= (1 << 31):
                rec('big', result=result)
                result -= (1 << 32)
                rec('sign', result=result)
            try:
                return result
            finally:                                      # recorder only: keeps the return line lit
                rec('done', result=result)

    Solution().singleNumber(nums)
    return events


WORD = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven']


def build(nums, cols, subtitle, notes=None):
    sc = Scene('#137 Single Number II: add up each column of bits', subtitle)
    legend = [(ACTIVE, 'column being counted'), (style('good')[1], 'remainder 1: this bit stays')]
    digit = lambda n, b: (n >> b) & 1
    span = [c if isinstance(c, tuple) else (c, c) for c in cols]
    for hi, lo in span:                                   # a folded column must be uniform
        assert all(digit(n, b) == digit(n, lo) for n in nums for b in range(lo, hi + 1))
    col_of = {b: k for k, (hi, lo) in enumerate(span) for b in range(lo, hi + 1)}
    counts, mods, kept = {}, {}, []
    labels = [f'{hi}-{lo}' if hi != lo else str(lo) for hi, lo in span]
    for e in trace(nums):
        k = e['kind']
        b = e.get('bit')
        if b is not None:
            c = col_of[b]
            hi, lo = span[c]
            if hi != lo and b != (hi if e['kind'] == 'set' or not e['total'] else lo):
                if not (e['total'] and k == 'count' and b == lo):
                    continue                              # one frame stands for the whole run
            name = f'Bit {lo}' if hi == lo else f'Bits {lo} to {hi}'
            ones = sum(digit(n, lo) for n in nums)
            counts[c], mods[c] = ones, e['total']
        styles = {(r, cc): 'plain' if digit(n, span[cc][1]) else 'muted'
                  for r, n in enumerate(nums) for cc in range(len(cols))}
        for cc in counts:
            styles[(len(nums), cc)] = 'window'
            styles[(len(nums) + 1, cc)] = 'good' if mods[cc] else 'muted'
        rings = []
        hold, sub = STEP, ''
        if k == 'start':
            cap = "Write every number in binary. Each column is one bit, worth twice the column to its right."
            sub = "Three copies of a number add either 0 or 3 to a column. That's what makes them cancel."
            hold = KEY
        elif k == 'count':
            for r, n in enumerate(nums):
                if digit(n, lo):
                    styles[(r, c)] = 'active'
            rings = [((len(nums), c), ACTIVE), ((len(nums) + 1, c), ACTIVE)]
            if ones == 0:
                cap = f"{name}: no number has a 1 here, so {'it stays' if hi == lo else 'they stay'} 0."
                hold = 0.9
            else:
                cap = (f"{name}: {WORD[ones]} of the numbers {'has' if ones == 1 else 'have'} a 1 here. "
                       f"{WORD[ones].capitalize()} divided by 3 leaves {e['total']}.")
            if notes is None and b == 0:
                sub = "Three of those 1s come from the three copies of 1. The fourth can only come from 99."
                hold = KEY
            elif notes is None and lo == 7:
                sub = "Every pass still reads the whole list: 32 passes in total."
        elif k == 'set':
            rings = [((len(nums) + 1, c), style('good')[1])]
            kept.append(name)
            what = f"bit {lo}" if hi == lo else f"bits {lo} to {hi}"
            cap = f"The remainder is 1, so switch on {what} in the result. It's now {e['result']}."
            hold = 1.0
        elif k == 'big':
            rings = [((len(nums) + 1, 0), REJECT)]
            cap = f"Bit 31 is on, so the result reads as {e['result']}. That's too big for a 32-bit integer."
            sub = "Bit 31 is the sign: as a 32-bit integer these same bits mean a negative number."
        elif k == 'sign':
            cap = f"Subtract 2 to the power 32, and the same bits read as {e['result']}."
            hold = KEY
        else:
            cap = f"Return {e['result']}. The remainders were its binary digits all along."
            sub = "32 passes over the list and two integers of memory, however long the list is."
            hold = END
            for cc in counts:
                if mods[cc]:
                    styles[(len(nums) + 1, cc)] = 'good'
        if notes:
            note = notes.get((k, span[col_of[b]][1])) if b is not None else notes.get(k)
            if note:
                sub, hold = note, (END if k == 'done' else KEY)
        rows = [[digit(n, lo2) for _, lo2 in span] for n in nums]
        rows.append([counts.get(cc) for cc in range(len(cols))])
        rows.append([mods.get(cc) for cc in range(len(cols))])
        side = [(labels[cc], f'{counts[cc]} mod 3 = {mods[cc]}', 'good' if mods[cc] else None)
                for cc in sorted(counts, reverse=True)]
        sc.frame(TableView(rows, row_labels=[str(n) for n in nums] + ['count', 'mod 3'],
                           col_labels=labels, styles=styles, rings=rings),
                 cap, sub, hold, side=MapView(side, 'Columns so far', headers=('bit', 'remainder')),
                 counters={'result': e['result']}, legend=legend)
    return sc


def no_sign_fix(nums):
    """First attempt: the notebook's code without the last two lines."""
    return sum((sum((n >> b) & 1 for n in nums) % 3) << b for b in range(32))


def stop_at_highest_bit(nums):
    """First attempt: only look at as many bits as the largest number has."""
    return sum((sum((n >> b) & 1 for n in nums) % 3) << b for b in range(max(nums).bit_length()))


def arithmetic_32bit(nums):
    """First attempt: (3 * sum(set) - sum) / 2, with 32-bit integers that wrap around."""
    twice = (3 * sum(set(nums)) - sum(nums)) & 0xFFFFFFFF
    twice -= (1 << 32) if twice >= (1 << 31) else 0
    return int(twice / 2)


def prove():
    """The first attempts pass both LeetCode samples and get the hard examples wrong."""
    answer = lambda nums: trace(nums)[-1]['result']
    for nums, want in (([2, 2, 3, 2], 3), (NUMS, 99)):
        assert (answer(nums) == no_sign_fix(nums) == stop_at_highest_bit(nums)
                == arithmetic_32bit(nums) == want)
    assert answer(HARD1[0]) == -4
    assert no_sign_fix(HARD1[0]) == 4294967292 and stop_at_highest_bit(HARD1[0]) == 0
    assert answer(HARD2[0]) == 1073741829 and arithmetic_32bit(HARD2[0]) == -1073741819


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(HARD1[0], HARD1[1], f'nums = {HARD1[0]}. Columns 30 to 3 are identical, so they share one.', HARD1[2]),
             "The single number is negative. Python code without the sign fix passes both LeetCode samples and "
             "returns 4294967292 here, and code that stops at the biggest number's highest bit returns 0. The answer is -4."),
            (build(HARD2[0], HARD2[1], f'nums = {HARD2[0]}. Columns 29 to 3 are identical, so they share one.', HARD2[2]),
             "A big single number. Three times the sum of the different numbers, minus the total, halved, passes both "
             "LeetCode samples, but in 32-bit integers it overflows here and returns -1073741819. The answer is 1073741829.")]


def main():
    args = cli()
    sc = build(NUMS, COLS, f'nums = {NUMS}. Every number appears three times except one.')
    finish(sc, 137, "Watch bit 0: four numbers have a 1 there, the three copies cancel, and the one left over "
                    "belongs to 99.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
