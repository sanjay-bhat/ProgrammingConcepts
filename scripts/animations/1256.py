#!/usr/bin/env python3
"""#1256 Encode Number: add 1, write it in binary, and drop the first digit.

The trace comes from running the notebook's Python solution with a recorder added; the algorithm line is
unchanged. `bin` is a stand-in that does the same as the built-in one and reports each digit. The steps
through the lengths are only there to show why the line is right.
"""
import builtins
import os
import sys
from itertools import count, product
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 23                                                        # LeetCode example 1
SAMPLES = [(23, '1000'), (107, '101100')]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by the kind of step, and hold the frame.
# 1) Taking the place in the group as a plain number, so the zeros in front get lost.
HARD_ZEROS = 17
NOTES_ZEROS = {
    'start': 'This one is close to the beginning of its group. There, the codes begin with zeros.',
    'drop': 'The zeros after the first digit stay. As a plain number, 0010 would be 2, and in binary that is written 10.',
    'done': "Write the place in the group as a plain number, and you'd return 10, with only two digits.",
}
# 2) Looking for the length with num itself, and not with num + 1.
HARD_FIRST = 15
NOTES_FIRST = {
    'start': 'The largest power of two that fits into 15 is 8. So do three more digits come after it?',
    'plus': "With the 1 added, 15 becomes 16, a new power of two. That's why the group begins exactly here.",
    'done': "Look for the length with 15 itself, and you're in the group before. You'd return 1000.",
}


def by_counting(num):
    """The slow, certain answer: write down all codes, short ones first, until it's num's turn."""
    n = 0
    for length in count():
        for code in product('01', repeat=length):
            if n == num:
                return ''.join(code)
            n += 1


def plain_number(num):
    """First attempt 1: the right group and the right place in it, but no zeros in front."""
    length = (num + 1).bit_length() - 1
    return format(num + 1 - 2 ** length, 'b')


def without_plus_one(num):
    """First attempt 2: the length comes from num, and not from num + 1."""
    length = max(num.bit_length() - 1, 0)
    return format(num - (2 ** length - 1), f'0{length}b')


def trace(num):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    def bin(x):
        rec('plus', x=x)
        left, digits = x, ''
        for p in reversed(range(x.bit_length())):
            fits = left >= 2 ** p
            rec('digit', x=x, power=2 ** p, fits=fits, before=left, digits=digits + '01'[fits])
            digits += '01'[fits]
            left -= 2 ** p * fits
        assert builtins.bin(x) == '0b' + digits
        return builtins.bin(x)

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def encode(self, num: int) -> str:
            rec('start')
            for length in range((num + 1).bit_length()):         # display only
                rec('group', length=length, first=2 ** length - 1, last=2 ** (length + 1) - 2)
            try:
                return bin(num + 1)[3:]
            finally:
                digits = builtins.bin(num + 1)[2:]
                rec('drop', x=num + 1, digits=digits)
                rec('done', x=num + 1, digits=digits)

    assert Solution().encode(num) == by_counting(num)
    return events


def words(e, num, notes, seen):
    k = e['kind']
    note = notes.get(k, '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return (f'The small table is given. It goes on like that. What does {num} turn into?', note or 'Look at the lengths: first the empty code, then all with one digit, then all with two.', KEY)
    if k == 'group':
        n, a, b = e['length'], e['first'], e['last']
        what = {0: 'The empty code: only the number 0.', 1: 'One digit: the numbers 1 and 2.'}.get(n, f'{NAMES.get(n)} digits: the numbers from {a} to {b}.')
        if b >= num:
            return what + f' So {num} is in here.', f'With 1 added, they go from {a + 1} to {b + 1}. That is every number with {n + 1} binary digits.', KEY
        return what, 'Look at the third row: the first number of each group, plus 1. Those are the powers of two.' if n == 3 else '', KEY if n == 3 else 1.4
    if k == 'plus':
        return f'So add 1: {num} becomes {e["x"]}. Write that in binary.', note or 'In binary, each digit stands for a power of two: 1, 2, 4, 8, 16 and so on.', KEY
    if k == 'digit':
        p, left = e['power'], e['before']
        if e['fits']:
            rest = left - p
            return f"{p} fits into {left}. Write 1, and {rest or 'nothing'} is left.", '', STEP
        return f"{p} doesn't fit into {left}. Write 0." if left else f'Nothing is left, so the digit for {p} is 0.', '', 1.0
    code = e['digits'][1:]
    if k == 'drop':
        return 'Drop the first digit. It is always 1, so it says nothing about the place in the group.', note or f'The other {len(code)} digits count from the beginning of the group, starting with all zeros.', KEY
    return f"The answer is {' '.join(code)}.", note or 'The neighbors on the right show it: from one number to the next, the code counts up by 1.', END


NAMES = {2: 'Two', 3: 'Three', 4: 'Four', 5: 'Five', 6: 'Six'}


def build(num, subtitle, notes=None):
    sc = Scene('#1256 Encode Number', subtitle, side_width=215)
    legend = [(ACTIVE, 'looked at now'), (style('window')[1], 'digits of num + 1'), (style('good')[1], 'the answer')]
    size, seen, known = (num + 1).bit_length(), set(), -1
    for e in trace(num):
        k = e['kind']
        if k == 'group':
            known = e['length']
        on = range(known + 1)
        rows = [[2 ** n - 1 if n in on else None for n in range(size)], [2 ** (n + 1) - 2 if n in on else None for n in range(size)],
                [2 ** n if n in on else None for n in range(size)]]
        looks = {(r, known): 'active' if k == 'group' else 'window' for r in range(3)} if known >= 0 and (k == 'group' or known == size - 1) else {}
        digits = e.get('digits', '')
        cells = [digits[i] if i < len(digits) else None for i in range(size)]
        tones = {i: 'window' for i in range(len(digits))}
        if k == 'digit':
            tones[len(digits) - 1] = 'active'
        if k in ('drop', 'done'):
            tones = {i: 'good' if i else 'muted' for i in range(size)}
        if k == 'done':
            cells[0] = None
        near = range(8) if k != 'done' else range(max(0, num - 4), num + 4)
        side = [(n, by_counting(n) or '(empty)', *(['good'] if k == 'done' and n == num else [])) for n in near]
        cap, sub, hold = words(e, num, notes or {}, seen)
        sc.frame([DPTableView(rows, row_labels=['first num', 'last num', 'first + 1'], col_labels=list(range(size)), styles=looks, max_cell=48, font=18, gap=6, title='Digits in the code'),
                  TextView([], f'{num} + 1 in binary'),
                  ArrayView(cells, tones, indices=False, subs={i: 2 ** (size - 1 - i) for i in range(size)}, cell=58)],
                 cap, sub, hold, side=MapView(side, 'Given' if k != 'done' else 'Neighbors', headers=('num', 'code')),
                 counters={'num': num, **({'num + 1': num + 1} if 'x' in e else {})}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for num, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert plain_number(num) == without_plus_one(num) == by_counting(num) == want
    assert by_counting(HARD_ZEROS) == '0010' and plain_number(HARD_ZEROS) == '10'
    assert by_counting(HARD_FIRST) == '0000' and without_plus_one(HARD_FIRST) == '1000'
    return [
        (build(HARD_ZEROS, 'Hard example: num = 17. The code begins with zeros. Answer: "0010".', NOTES_ZEROS),
         "Find the right group, work out the place in it, and write that place in binary. In both of LeetCode's examples, the code begins with a 1, so it comes out right. "
         "Here, it's place 2, and in binary that's 10. The two zeros in front are missing."),
        (build(HARD_FIRST, 'Hard example: num = 15, the first number with four digits. Answer: "0000".', NOTES_FIRST),
         "Look for the largest power of two in num, and not in num + 1, to find the length. That passes both of LeetCode's examples. But at the first number of a group, it's one group too "
         "early. For 15, you'd return 1000, and that's the code of 23."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: num = 23')
    finish(sc, 1256, "Watch the third row of the table: 1, 2, 4, 8, 16. As soon as you add 1, every group begins at a power of two.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
