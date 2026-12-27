#!/usr/bin/env python3
"""#372 Super Pow: each digit of the exponent takes the old result to the power of 10, times a^digit.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged, except that the long one is written in three steps. LeetCode's
examples end after one or two interesting digits, so the main example is a longer one.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = (2, [1, 2, 3])
SAMPLES = [((2, [3]), 8), ((2, [1, 0]), 1024), ((1, [4, 3, 3, 8, 5, 2]), 1)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind of step, number of digits read), and hold the frame.
HARD_LARGE = (2147483647, [2, 0])                               # 1) a isn't shrunk first, in a 32-bit language
NOTES_LARGE = {
    ('shrink', 0): "Without this line, C# would soon multiply 932 by 2147483647. That doesn't fit into 32 bits, and turns negative.",
    ('digit', 1): "932 times 932 is 868624, and that's no problem for any type. We take the rest, 911.",
    ('done', 2): "The version that forgets to shrink a gives 1198 here. It gets its numbers wrong and doesn't say so.",
}
HARD_EXPONENT = (2, [1, 3, 3, 7])                               # 2) taking the rest of the exponent
NOTES_EXPONENT = {
    ('start', 0): "It's tempting to say that 1337 leaves no rest, so the exponent is 0. Then the answer would be 1.",
    ('join', 3): "The exponent is 133 now, and it's only ever used through its digits. We never take a rest of it.",
    ('done', 4): "Taking the rest of the exponent gives 1. You may only do that with the numbers you multiply.",
}


def certain(a, b):
    """Python's integers have any length, so the exponent can be put together."""
    return pow(a, int(''.join(map(str, b))), 1337)


def in_32_bits(a, b):
    """First attempt 1, as C# would run it with int: a isn't shrunk before the first multiplication."""
    def wrap(x):
        return (x + 2 ** 31) % 2 ** 32 - 2 ** 31

    def rest(x):
        return int(math.fmod(x, 1337))                          # in C#, the rest of a negative number is negative

    def power(x, times):
        result = 1
        for _ in range(times):
            result = rest(wrap(result * x))
        return result
    result = 1
    for digit in b:
        result = rest(wrap(power(result, 10) * power(a, digit)))
    return result


def rest_of_exponent(a, b):
    """First attempt 2: the exponent is reduced by 1337 as well."""
    e = 0
    for digit in b:
        e = (e * 10 + digit) % 1337
    return a ** e % 1337


def trace(a, b):
    events = []
    st = {'i': 0}                                               # digits read so far, display only
    first = a

    def rec(kind, a, result, **kw):
        events.append(dict(kind=kind, a=a, result=result, first=first, **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        MOD = 1337

        def superPow(self, a, b):
            rec('start', a, None)
            a %= self.MOD
            rec('shrink', a, None)
            result = 1
            rec('one', a, result)
            for digit in b:
                st['i'] += 1
                tenth = self.power(result, 10)
                rec('tenth', a, result, tenth=tenth)
                small = self.power(a, digit)
                rec('digit', a, result, tenth=tenth, small=small, digit=digit)
                old = result                                    # display only
                result = tenth * small % self.MOD
                rec('join', a, result, tenth=tenth, small=small, old=old)
            try:                                                # so the last step shows the line that returns
                return result
            finally:
                rec('done', a, result)

        def power(self, x, times):
            result = 1
            for _ in range(times):
                result = result * x % self.MOD
            return result

    assert Solution().superPow(a, b) == certain(a, b)
    return events


def read(b, i):
    return int(''.join(map(str, b[:i]))) if i else 0


def words(e, b, notes, seen):
    k, i, a = e['kind'], e['i'], e['a']
    note = notes.get((k, i), '')
    new = k not in seen
    seen.add(k)
    if k == 'start':
        return "The exponent is given in digits. We read them one at a time, from the left.", note or "It could have 2,000 digits, so we never put them together.", KEY
    if k == 'shrink':
        if e['first'] == a:
            return f"First, a is replaced by its rest after dividing by 1337. {a} is small already.", note, STEP
        return f"First, a is replaced by its rest after dividing by 1337. {e['first']} becomes {a}.", note, KEY
    if k == 'one':
        return "Before the first digit, the exponent is 0. So the result starts at 1.", "", STEP
    old, new_e = read(b, i - 1), read(b, i)
    if k == 'tenth':
        if i > 1:
            cap = f"Another digit makes the exponent {old} ten times as large. So raise {e['result']} to the power of 10: {e['tenth']}."
        else:
            cap = "Raise the result to the power of 10. It's 1, so it stays 1."
        return cap, note or ("Ten multiplications, and we take the rest after each one." if i > 1 and 'big' not in seen and not seen.add('big') else ""), KEY if note or i == 2 else STEP
    if k == 'digit':
        d = e['digit']
        times = {0: "The digit is 0, so there's nothing to multiply. Any number to the power of 0 is 1."}.get(d, f"The digit is {d}, so the exponent also grows by {d}. {a} to the power of {d} gives {e['small']}.")
        return times, note, KEY if note else STEP
    if k == 'join':
        p = e['tenth'] * e['small']
        cap = f"{e['tenth']} times {e['small']} is {p}. " + (f"The rest is {e['result']}." if p >= 1337 else "That's below 1337, so it stays.")
        return cap, note or f"That's {a} to the power of {new_e}, without its multiples of 1337.", KEY if note or new else STEP
    return f"There are no more digits. The answer is {e['result']}.", note or f"The {len(b)} digits took {10 * len(b) + sum(b) + len(b)} multiplications, and not one of the numbers was large.", END


def build(a, b, subtitle, notes=None):
    sc = Scene('#372 Super Pow: one digit of the exponent at a time', subtitle, side_width=290, height=490)
    legend = [(ACTIVE, 'digit being read'), (style('window')[1], 'to the power of 10'), (style('gold')[1], 'to the power of the digit'), (style('good')[1], 'result')]
    seen = set()
    for e in trace(a, b):
        k, i = e['kind'], e['i']
        cap, sub, hold = words(e, b, notes or {}, seen)
        looks = {j: 'good' for j in range(i)}
        if i and k != 'done':
            looks[i - 1] = 'active' if k != 'join' else 'good'
        have = i if k in ('join', 'done') else i - 1
        rows = [('a', e['a'])]
        if e['result'] is not None:
            rows.append(('result', e['result'], 'good'))
        if k in ('digit', 'tenth', 'join'):
            rows.append(('result^10' if k != 'join' else f"{e['old']}^10", e['tenth'], 'window'))
        if k in ('digit', 'join'):
            rows.append((f'a^{b[i - 1]}', e['small'], 'gold'))
        lines = [f'exponent so far: {read(b, max(have, 0))}'] if k not in ('start', 'shrink') else ['exponent so far: nothing read yet']
        if e['result'] is not None:
            lines.append((f"{e['a']}^{read(b, max(have, 0))} leaves the rest {e['result']}", 'good'))
        sc.frame([ArrayView(b, styles=looks, pointers={'digit': i - 1} if i and k != 'done' else {}, title='b', cell=58), TextView(lines, size=19)],
                 cap, sub, hold, side=MapView(rows, 'Numbers', headers=('', 'value')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for args, want in SAMPLES:
        assert in_32_bits(*args) == rest_of_exponent(*args) == certain(*args) == want
    assert certain(*HARD_LARGE) == LARGE[0] and in_32_bits(*HARD_LARGE) == LARGE[1]
    assert certain(*HARD_EXPONENT) == 319 and rest_of_exponent(*HARD_EXPONENT) == 1
    return [
        (build(*HARD_LARGE, 'Hard example: a = 2147483647, the largest one allowed, and b = [2, 0]', NOTES_LARGE),
         "LeetCode's examples only have 1 and 2 for a. With the largest a, 932 times a doesn't fit into a 32-bit integer any more, "
         f"unless you shrink a before. In C#, you'd get {LARGE[1]} and no warning. The answer is {LARGE[0]}."),
        (build(*HARD_EXPONENT, 'Hard example: a = 2, b = [1, 3, 3, 7]', NOTES_EXPONENT),
         "Since only the rest matters, it's tempting to take the rest of the exponent, too. That passes LeetCode's examples. But 1337 would "
         "turn into 0, and the answer into 1. The right answer is 319."),
    ]


LARGE = (603, 1198)                                             # right answer, 32-bit answer


def main():
    args = cli()
    sc = build(*MAIN, 'a = 2, b = [1, 2, 3], so we want 2^123 and its rest after dividing by 1337')
    finish(sc, 372, "Watch the second digit: the exponent goes from 1 to 12, so the old result is raised to the power of 10 and multiplied by 2 squared.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
